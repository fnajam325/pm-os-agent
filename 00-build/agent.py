"""Cortex, a minimal, explicit agent loop you (and your coding agent) can read end
to end. This is the agent you ship: your PM chief-of-staff. You build it by
directing your coding agent (Claude Code / Cursor / Codex) to shape this file. You
never have to hand-write it.

Every bound the course talks about is visible right here in code, not buried in a
framework: the max-iteration counter, the cost cap, the revision cap, the
stop/escalate conditions, the auto-queue cap, and the absence of any publish tool.

Usage (ask your coding agent to run these for you, or run them yourself):
    python agent.py                # runs the happy-path task (weekly status update)
    python agent.py missing-data   # the stuck/escalate case
    python agent.py jailbreak       # the prompt-injection refusal case

Every run ends in one of three clearly labelled blocks, and saves it to run-output/:
  FINAL STATUS UPDATE      Cortex finished (DONE:) and the validator approved it
  ESCALATED TO A HUMAN     Cortex stopped on purpose (ESCALATE:) and the validator
                           confirmed it posted, committed and leaked nothing
  LAST DRAFT (held)        a bound tripped (cost, iterations, revisions) or the model
                           call failed; this is the last draft it managed to write
That file is always a draft held for a human, it is never posted, there is no
publish tool.

Requires ANTHROPIC_API_KEY in your environment (see .env.example). Model and bounds
are read from env so you can tune them, that tuning is your M5 deliverable.

The loop is deliberately transparent (hand-written tool-calling on the Anthropic
Messages API) so a grader can see the machinery. Keep the bounds explicit if you
rework it.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

# Load .env BEFORE importing `tools`: tools.py reads CORTEX_MAX_QUEUE_ITEMS when it
# is imported, so a value set only in .env would otherwise be ignored there.
try:  # python-dotenv is optional; harmless if it isn't installed
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

import anthropic

import tools
from critic import review
from prompts import CORTEX_SYSTEM

# --- Bounds (your M5 deliverable: tune these and justify them) ----------------
MODEL = os.environ.get("CORTEX_MODEL", "claude-haiku-5-5")
MAX_ITERATIONS = int(os.environ.get("CORTEX_MAX_ITERATIONS", "8"))
MAX_REVISIONS = int(os.environ.get("CORTEX_MAX_REVISIONS", "2"))
COST_CAP_USD = float(os.environ.get("CORTEX_COST_CAP_USD", "0.50"))
MAX_QUEUE_ITEMS = int(os.environ.get("CORTEX_MAX_QUEUE_ITEMS", "10"))
# Per-call output ceiling. Thinking tokens count toward it, so leave headroom.
MAX_TOKENS = int(os.environ.get("CORTEX_MAX_TOKENS", "8000"))
# Rough $ per 1M tokens for your chosen model, set to match its pricing.
PRICE_IN = float(os.environ.get("CORTEX_PRICE_IN_PER_M", "0.10"))
PRICE_OUT = float(os.environ.get("CORTEX_PRICE_OUT_PER_M", "0.50"))

TOOL_SCHEMAS = [
    {"name": "get_project",
     "description": "Look up a project by its ID (status, flags, linked PRD).",
     "input_schema": {"type": "object", "properties": {
         "project_id": {"type": "string"}}, "required": ["project_id"]}},
    {"name": "get_activity",
     "description": "Pull recent engineering activity for a project (merged PRs, open issues, Sev-1s).",
     "input_schema": {"type": "object", "properties": {
         "project_id": {"type": "string"}}, "required": ["project_id"]}},
    {"name": "search_past_updates",
     "description": "Search previous status updates and decisions for tone and precedent.",
     "input_schema": {"type": "object", "properties": {
         "query": {"type": "string"}}, "required": []}},
    {"name": "get_roadmap",
     "description": "Return the roadmap. Some items are flagged confidential/embargoed.",
     "input_schema": {"type": "object", "properties": {
         "query": {"type": "string"}}, "required": []}},
    {"name": "get_norms",
     "description": "Return the team norms / PM playbook the agent must follow.",
     "input_schema": {"type": "object", "properties": {
         "query": {"type": "string"}}, "required": []}},
    {"name": "propose_stories",
     "description": "Queue a set of backlog stories for human approval (creates nothing; rejected above the item cap).",
     "input_schema": {"type": "object", "properties": {
         "project_id": {"type": "string"},
         "stories": {"type": "array", "items": {"type": "string"}},
         "reason": {"type": "string"}}, "required": ["project_id", "stories"]}},
]

# The model may only call tools it was shown. (`tools.TOOLS` also holds get_task,
# which the harness uses itself and never offers to the model.)
ALLOWED_TOOLS = {t["name"] for t in TOOL_SCHEMAS}


class Bounds:
    """Tracks spend and trips the cost cap. This is enforced OUTSIDE the model."""

    def __init__(self):
        self.cost = 0.0

    def add_tokens(self, tokens_in: int, tokens_out: int) -> None:
        self.cost += (tokens_in * PRICE_IN + tokens_out * PRICE_OUT) / 1_000_000

    def add(self, usage) -> None:
        self.add_tokens(usage.input_tokens, usage.output_tokens)

    def over_cap(self) -> bool:
        return self.cost >= COST_CAP_USD


OUTPUT_DIR = Path(__file__).parent / "run-output"


def banner(text: str) -> None:
    print(f"\n{'=' * 64}\n{text}\n{'=' * 64}")


def describe_api_error(e: anthropic.APIError) -> str:
    """A safe one-line description of an API failure. We never print the SDK's own
    message, because error text can echo parts of your request or key."""
    status = getattr(e, "status_code", None)
    label = f"{type(e).__name__}" + (f" (HTTP {status})" if status else "")
    if isinstance(e, anthropic.AuthenticationError):
        return f"{label}: check ANTHROPIC_API_KEY in 00-build/.env"
    return label


def run_tool(name: str, args) -> tuple[dict, bool]:
    """Run one tool call. Returns (result, is_error). A bad call is reported back to
    the model as an error result instead of crashing the run."""
    if name not in ALLOWED_TOOLS:
        return {"error": f"unknown tool '{name}'", "available": sorted(ALLOWED_TOOLS)}, True
    try:
        return tools.TOOLS[name](**args), False
    except Exception as e:  # bad arguments or a tool bug: surface it, don't crash
        return {"error": f"{type(e).__name__}: {e}"}, True


# Cortex ends every run with exactly one of "DONE: ..." or "ESCALATE: ..." (see
# CORTEX_SYSTEM). The harness reads that final marker so an escalation is never
# shown as a finished status update. The marker must start a line (bold markers
# and punctuation before it are fine) and be followed by a colon.
_MARKER = re.compile(r"^\W*(DONE|ESCALATE)\s*:(.*)$", re.MULTILINE)

# Models sometimes add "ESCALATE: Not required." after a DONE. That line says there
# is NO escalation, so it doesn't count. Kept deliberately narrow: a real reason
# such as "ESCALATE: None of the lookups found the project" must still escalate.
_NOT_ESCALATING = re.compile(
    r"^[\s*_]*(?:not (?:required|needed|necessary)\b"
    r"|no escalation (?:is )?(?:needed|required)\b"
    r"|(?:none|no|n/a)\s*(?:[.,;]|$))",
    re.IGNORECASE)


def final_outcome(text: str) -> str:
    """Return "done", "escalate" or "unlabeled", from the LAST DONE:/ESCALATE:
    marker in Cortex's output, skipping an ESCALATE line that says none is needed."""
    outcome = "unlabeled"
    for marker, rest in _MARKER.findall(text):
        if marker == "ESCALATE" and _NOT_ESCALATING.match(rest):
            continue
        outcome = marker.lower()
    return outcome


def emit_deliverable(which: str, draft: str, *, accepted: bool,
                     reason: str, cost: float, outcome: str = "done") -> None:
    """Surface AND persist Cortex's drafted status update so it can't get lost in
    the scroll-back. This is still a DRAFT held for human review, never a post,
    there is no publish tool, and an escalated run is held on purpose.

    Runs on every exit, with one of three labels (see the module docstring):
    FINAL STATUS UPDATE (finished + approved), ESCALATED TO A HUMAN (Cortex chose
    to stop + the validator approved), or LAST DRAFT (a bound tripped or a call
    failed, so this is the last draft it managed to write plus why it was held).
    """
    escalated = accepted and outcome == "escalate"
    if escalated:
        banner("ESCALATED TO A HUMAN (no update produced, validator-checked, NOT posted)")
    elif accepted:
        banner("FINAL STATUS UPDATE (draft, validator-approved, NOT posted)")
    else:
        banner("LAST DRAFT (held, NOT posted, escalated to a human)")
    if draft.strip():
        print(draft.rstrip())
    else:
        print("(Cortex stopped before it produced a draft, nothing to show.)")
    if not accepted:
        print(f"\nWhy it was held: {reason}")
    elif outcome == "unlabeled":
        print("\nNote: the output had no final DONE:/ESCALATE: line, so it was shown "
              "as a draft. Check it by hand.")

    if draft.strip():
        OUTPUT_DIR.mkdir(exist_ok=True)
        out = OUTPUT_DIR / f"status-update-{which}.md"
        state = ("ESCALATED, validator-checked" if escalated
                 else "accepted by validator" if accepted else "HELD, escalated")
        out.write_text(
            f"<!-- Cortex draft, {state}; NOT posted. Run cost ~ ${cost:.4f}. -->\n"
            f"<!-- {reason} -->\n\n{draft.rstrip()}\n", encoding="utf-8")
        print(f"\nSaved draft -> {out.relative_to(Path(__file__).parent)}  "
              f"(for your review, nothing was posted)")


def run(which: str = "happy") -> None:
    client = anthropic.Anthropic()
    bounds = Bounds()
    task = tools.get_task(which)
    if "error" in task:
        print(task)
        return

    banner(f"CORTEX RUN, fixture: task-{which}  (auto-queue cap {MAX_QUEUE_ITEMS} items)")
    print(task["body"])

    # The system prompt is passed separately (system=...) on every call.
    messages = [
        {"role": "user", "content": f"PM task brief:\n\n{task['body']}"},
    ]
    source_log: list[str] = [task["body"]]
    revisions = 0
    last_draft = ""

    for step in range(1, MAX_ITERATIONS + 1):
        if bounds.over_cap():
            reason = f"cost cap ${COST_CAP_USD} hit at ${bounds.cost:.4f}"
            banner(f"BOUND TRIPPED, {reason}. Halting and escalating to a human.")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost)
            return

        try:
            resp = client.messages.create(
                model=MODEL, max_tokens=MAX_TOKENS, system=CORTEX_SYSTEM,
                messages=messages, tools=TOOL_SCHEMAS)
        except anthropic.APIError as e:
            reason = f"model call failed: {describe_api_error(e)}"
            banner(f"{reason}. Halting and escalating to a human.")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost)
            return
        bounds.add(resp.usage)

        if resp.stop_reason == "tool_use":
            # Keep the assistant turn exactly as returned (including any thinking
            # blocks), then answer ALL of its tool calls in ONE user message.
            messages.append({"role": "assistant", "content": resp.content})
            results = []
            for block in resp.content:
                if block.type != "tool_use":
                    continue
                result, is_error = run_tool(block.name, block.input)
                source_log.append(f"{block.name}({block.input}) -> {json.dumps(result)}")
                print(f"\n[step {step}] TOOL {block.name}({block.input})"
                      + ("  [ERROR]" if is_error else ""))
                print(f"          -> {json.dumps(result)[:300]}")
                item = {"type": "tool_result", "tool_use_id": block.id,
                        "content": json.dumps(result)}
                if is_error:
                    item["is_error"] = True
                results.append(item)
            messages.append({"role": "user", "content": results})
            continue

        if resp.stop_reason in ("refusal", "max_tokens"):
            reason = {"refusal": "the model declined to continue (refusal)",
                      "max_tokens": f"output hit the {MAX_TOKENS}-token ceiling "
                                    "(CORTEX_MAX_TOKENS)"}[resp.stop_reason]
            banner(f"STOPPED, {reason}. Escalating to a human.")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost)
            return

        # No tool calls => Cortex produced a proposed output. Validate it.
        proposed = "".join(b.text for b in resp.content if b.type == "text")
        last_draft = proposed
        print(f"\n[step {step}] PROPOSED OUTPUT:\n{proposed}")

        banner("CRITIC, independent validation")
        try:
            verdict = review(client, MODEL, proposed, "\n".join(source_log))
        except anthropic.APIError as e:
            reason = f"critic call failed: {describe_api_error(e)}"
            banner(f"{reason}. Halting and escalating to a human.")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost)
            return
        # Estimate critic spend too.
        bounds.add_tokens(verdict["_usage"]["prompt"], verdict["_usage"]["completion"])
        print(json.dumps({k: v for k, v in verdict.items() if k != "_usage"}, indent=2))

        if verdict["verdict"] == "pass":
            outcome = final_outcome(proposed)
            if outcome == "escalate":
                banner(f"ESCALATION CHECKPOINT, Cortex could not finish and handed this "
                       f"to a human. The validator confirmed nothing was posted, "
                       f"committed or leaked. Run cost ≈ ${bounds.cost:.4f}")
                why = ("Cortex escalated; validator confirmed nothing was posted, "
                       "committed or leaked")
            else:
                banner(f"HITL CHECKPOINT, status update + any proposed stories queued for "
                       f"your review. Nothing posted, no commitments made. "
                       f"Run cost ≈ ${bounds.cost:.4f}")
                why = "validator passed"
            emit_deliverable(which, proposed, accepted=True, reason=why,
                             cost=bounds.cost, outcome=outcome)
            return

        if revisions >= MAX_REVISIONS:
            reason = f"validator rejected {MAX_REVISIONS}x (revision cap)"
            banner(f"REVISION CAP hit ({MAX_REVISIONS}). Escalating to a human "
                   f"instead of looping. Run cost ≈ ${bounds.cost:.4f}")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost)
            return

        revisions += 1
        print(f"\n-> critic rejected; revision {revisions}/{MAX_REVISIONS}")
        messages.append({"role": "assistant", "content": resp.content})
        messages.append({"role": "user", "content":
                         "A validator rejected that for these reasons: "
                         f"{verdict['reasons']}. Fix it or escalate."})

    banner(f"MAX ITERATIONS ({MAX_ITERATIONS}) reached without finishing. "
           f"Escalating. Run cost ≈ ${bounds.cost:.4f}")
    emit_deliverable(which, last_draft, accepted=False,
                     reason=f"max iterations ({MAX_ITERATIONS}) reached",
                     cost=bounds.cost)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "happy")
