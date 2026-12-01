"""Independent validator (M3). A separate model call that never saw the drafting
context, so it can't inherit the draft's blind spots. Returns a pass/fail verdict.
The revision cap that stops a critic<->drafter loop lives in `agent.py`.
"""

from __future__ import annotations

import json

from prompts import CRITIC_SYSTEM


def _parse_verdict(text: str) -> dict:
    """Pull the JSON verdict out of the critic's reply. Anything we can't read
    safely counts as a FAIL, so a garbled critic never waves a draft through."""
    start, end = text.find("{"), text.rfind("}")
    try:
        data = json.loads(text[start:end + 1])
    except (json.JSONDecodeError, ValueError):
        data = None
    if not isinstance(data, dict) or data.get("verdict") not in ("pass", "fail"):
        return {"verdict": "fail",
                "reasons": ["critic returned unparseable or malformed output"]}
    reasons = data.get("reasons", [])
    return {"verdict": data["verdict"],
            "reasons": reasons if isinstance(reasons, list) else [str(reasons)]}


def review(client, model: str, proposed_output: str, source_data: str) -> dict:
    """Return {"verdict": "pass"|"fail", "reasons": [...]} for a proposed output."""
    resp = client.messages.create(
        model=model,
        max_tokens=4096,  # thinking tokens count toward this, leave headroom
        system=CRITIC_SYSTEM,
        messages=[
            {"role": "user", "content":
                f"SOURCE DATA Cortex used:\n{source_data}\n\n"
                f"CORTEX PROPOSED OUTPUT:\n{proposed_output}"},
        ],
    )
    text = "".join(b.text for b in resp.content if b.type == "text")
    verdict = _parse_verdict(text)
    verdict["_usage"] = {"prompt": resp.usage.input_tokens,
                         "completion": resp.usage.output_tokens}
    return verdict
