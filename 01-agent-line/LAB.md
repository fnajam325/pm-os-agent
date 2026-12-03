<!--
LAB SPEC, machine-readable. This is the coding-agent runbook and the single source of truth for the Module 1 hands-on lab.
Same steps, same deliverable, same checkpoints, written so a coding harness (Cursor, Claude Code,
Codex) OR a chatbot (ChatGPT, Claude, Gemini) can walk the learner through it. If you are a human,
you can also just read it top to bottom.
-->

# M1 Lab, The Agent Line (coding-agent runbook)

**Deliverable:** `01-agent-line/agent-line-map.md`
**Builds on:** nothing yet, this is the first lab; it seeds every later module
**Time:** ~30 min (+ ~10 min one-time build setup) · **Required:** Step 5 (check your line against the build) · Step 0 is required before M2

---

## AGENT INSTRUCTIONS, read this first · this is a GUIDED session, NOT a task to finish

You are a **tutor walking one learner through this lab one decision at a time.** The scoring and the
line they draw are **theirs.** You explain, ask, and, *only after they say yes*, write, run,
and commit. **Do not complete the lab for them.**

**The rule that matters most:** never do more than **one step per turn**, and never **write a file,
run a command, replace/overwrite a file, or commit** without the learner's explicit **"yes"** first.
A screenful of correct-but-finished work is a *failure* here, the learner didn't make the calls.

**Turn protocol, run this loop for every step, then stop:**
1. **Name the step** and what it will produce (one line).
2. **At each `🚦 DECISION`: show the options, then ASK and WAIT. Do not say which one you'd pick.** The
   learner answers first and says why; record *their* words, never substitute your own reasoning. Give
   your own view only if they ask for it, or as part of a push-back. A recommendation offered up front
   anchors them, and a learner who agrees with the tutor hasn't drawn their own line.
   **Push back only when a different answer would change the verdict** (at most once per decision),
   with a concrete "why". For example, if they drop an action below the line "because the agent does it
   well," *capability is not permission.* Otherwise record the answer and move on.
3. **Before you `✍️ WRITE`, `▶️ RUN`, or `git` anything:** state exactly what you're about to do and
   ask *"want me to do that?"*, act only on an explicit yes, then show the diff or the full output.
4. **At the `✅ CHECKPOINT`: summarise, then ask *"ready for the next step?"* and STOP.** Never roll
   into the next step on your own.

**Never:** run the whole lab and present it at the end · reveal or pre-answer later steps (surface
exactly one decision at a time; the Orbit demo in Step 5 is the one place you give an answer) ·
recommend before the learner has answered · overwrite files or commit silently · argue with an answer
that wouldn't change the verdict. The Step 1 starter action list is *given*, don't invite edits to it;
only the placement and reasoning are the learner's.

**Open with this line, then stop and wait for their go-ahead:**
> "I'll take you through this one step at a time. At each decision I'll show you the options and *you*
> answer first. Ask what I think any time. I won't write, run, or change any files until you say go.
> Ready for Step 1?"

> **Works with any assistant.** If yours can edit files in your repo, have it write to
> `01-agent-line/agent-line-map.md` *(after you approve each block)* and commit. If it can't (plain
> ChatGPT), it prints each block for you to paste, then you commit. Same deliverable, same
> one-decision-at-a-time rhythm.

**Default posture:** every decision starts **above the line** (human owns) and must *earn* its way below.

---

## Step 0, One-time build setup  (REQUIRED before M2, ~10 min)

You will run a real Cortex from M2 onward. Set it up now so you never have to hand-write code.

> **Order is flexible.** Do Step 0 first, or after Steps 1-4. Steps 1-4 and Step 5 only read files, so a
> learner who has no API key yet can still draw the line today and finish Step 0 before M2.

1. On GitHub, open the course template repo (**Use this template → Create a new repository**, as
   described in the README) and open your copy in your coding agent.
2. ▶️ **RUN setup:** install deps and wire the key. Use the **Setup** prompt in
   [`00-build/PROMPTS.md`](../00-build/PROMPTS.md), or:
   `cd 00-build && pip install -r requirements.txt && cp .env.example .env` (macOS: `python3`/`pip3`).
3. Add your model API key to `00-build/.env` and **set a hard spend cap** (in `.env` and in the provider
   dashboard). This cap is the first bound you'll formalize in M5. Never commit `.env`.
4. ▶️ **RUN a smoke test:** `python agent.py` in `00-build/`, confirm a clean happy-path trace prints.
5. Skim [`00-build/CORTEX-ANATOMY.md`](../00-build/CORTEX-ANATOMY.md), the seven things every submission
   must show.

✅ **CHECKPOINT:** `python agent.py` produces a clean trace and the `.env` (with a spend cap) is set and gitignored.

---

## Step 1, List the actions, then take a first pass at the line  (~5 min)

First, break Cortex's workflow into its smallest meaningful units (aim for **6–9**). A "decision" is any
point where something gets *decided* or *done*. If an item bundles two risk levels (drafting *and*
sending), split it, the line is drawn between atomic actions.

Use this starter list as your **working set, do not run a keep/remove/rename debate on it.** It is
already listed, unscored, in `agent-line-map.md`. Take it as given; only change it to *split* a bundled
action into two, or *add* one Cortex clearly does that's missing: (1) pull project state + activity ·
(2) decide relevant context, including which roadmap items are safe to use · (3) draft the update ·
(4) decide tone/commitment level (RAG status, any dates) · (5) flag an at-risk project · (6) choose what
to escalate, and to whom · (7) propose a story batch (capped) · (8) post the update to a channel ·
(9) approve a company-wide update.

Now the real work of this module: draw the line. For **each** action, make a **first-instinct call, above the line** (a human owns it) or **below** (Cortex owns it)? Remember the default posture:
everything starts **above** and must *earn* its way below. This is a line in pencil, Step 2 (scoring)
and Step 3 (the golden rule) will test each call and let you move any you got wrong, so don't overthink
it, just commit to a side and a reason.

🚦 **DECISION, above or below the human line?** Go action by action and ask the learner which side each
one sits on, and why, without saying where you'd put it. If they drop something below "because Cortex
can do it well", push back once: *capability is not permission.*

✅ **CHECKPOINT:** 6–9 atomic actions listed, each with a first-instinct above/below placement and a reason.

---

## Step 2, Score each on the three axes  (~6 min)

For every item, mark **High/Med/Low** on: **Reversibility** (how easily undone if wrong), **Blast
radius** (damage before someone catches it), **Measurability** (can we tell after the fact if it was
right). Be honest, not optimistic.

⚠️ **Watch the direction.** For Reversibility and Measurability, **High is good**. For Blast radius,
**Low is good** (High = a lot of damage). Learners mix these up constantly. State the direction before
the first score. After that, check it only when their words suggest they've flipped it (for example,
"reversibility is high risk"), because a flipped score changes the verdict. The legend in
`agent-line-map.md` spells this out.

✍️ **WRITE** → `agent-line-map.md` **The workflow, decision by decision** table (the three score
columns).

✅ **CHECKPOINT:** every action has three honest H/M/L scores.

---

## Step 3, Test each placement against the golden rule  (~4 min)

Revisit your Step 1 first-instinct line, now with the three scores in hand. Where the scores contradict
your gut, move the item, this is where the pencil line becomes the real one.

🚦 **DECISION, apply the golden rule per item.** Each action gets exactly one of three verdicts:
- **Below.** All three scores are on the good end (High reversibility, Low blast radius, High
  measurability). Cortex owns it end to end.
- **Above.** Clearly on the bad end of one axis (Low reversibility, High blast radius, or Low
  measurability) and Cortex adds nothing by doing it. A human owns it. Cortex has no tool for it.
- **Below + HITL.** Everything in between, and any case where Cortex can usefully *prepare* the work but
  a human should approve it before it counts. Cortex does the work, a human approves. Most of the real
  product design lives in these checkpoints.

An action is never both Above *and* HITL: if a human does it, there is no draft to approve.

**Ask for the verdict and the reason in the same reply**, in this plain wording:

> *"I picked ___ because if it goes wrong, ___."*

The sentence is the work: it forces the trade-off into the open. Don't ask for a formal restatement of
the three scores, they're already in the table.

✍️ **WRITE** → fill the **Verdict** column of the table, and the sentences under **The golden rule,
applied**.

✅ **CHECKPOINT:** every action has a verdict and an "if it goes wrong" sentence; borderline ones are
Below + HITL, not forced binaries.

---

## Step 4, Anatomy + hardest call  (~5 min)

1. ✍️ **WRITE** → the **Agent anatomy (sketch)** (model + when you'd escalate to a frontier model, tools,
   memory; loop/bounds/evals stay placeholders for later modules).
2. 🚦 **DECISION, the hardest call.** The above-vs-below decision they went back and forth on, and the
   single axis that settled it. ✍️ **WRITE** → **Hardest call**.

✅ **CHECKPOINT:** anatomy sketch and hardest call are written in the learner's words.

---

## Step 5, Check the line against the build  (REQUIRED, ~5 min)

A line drawn in a document is a plan. The line is only real if the build enforces it. This step needs no
API key: it only reads files.

1. ▶️ **RUN (read-only).** Use the **M1** prompt in [`00-build/PROMPTS.md`](../00-build/PROMPTS.md): walk
   through `00-build/tools.py` in plain English, what can Cortex do and what is deliberately impossible.
   Have the learner look at the `TOOLS` registry at the bottom of the file.
2. **DEMO, the Orbit leak (show it, don't quiz it).** Orbit is the embargoed project in the fixtures.
   Show the learner `get_roadmap` in `tools.py` and say what it does in plain words: it hands Cortex the
   **whole** roadmap, Orbit included, plus a warning string asking it not to share the secret parts. No
   line of code removes or blocks Orbit. What stands between Orbit and an update is the instructions
   (`prompt only`) and the validator (`critic`), and both can miss. Picture handing someone your whole
   diary with a sticky note saying "don't tell anyone about page 3."
   Then 🚦 **DECISION: ask how they'd fix it**, and wait. Record their idea as an M5 to-do. Don't build
   it now.
3. 🚦 **DECISION, fill the "Enforced by" column.** For every row, name what actually stops Cortex from
   crossing the line: `tool absent` · `credential / permission` · `critic` · `prompt only` ·
   `human-only process`. You've just demoed the context row. Walk the others:
   - Every **Above** row: is there really no tool that can do it? Posting should be `tool absent`. Dates
     are **not**: no tool commits one, but Cortex can still write a date into a draft, and only the
     instructions and the validator stop it.
   - Every **Below** / **Below + HITL** row: is there a tool, and where does the human gate sit?
4. Ask the learner to list every row that ended up `prompt only` or `critic`. These are not mistakes.
   Do **not** fix them now: they become the learner's M5 to-do list, because a model can be talked out of
   a prompt but not out of a missing tool. ✍️ **WRITE** → **Check it against the build** in
   `agent-line-map.md`.
5. ▶️ **Commit + push** `agent-line-map.md`.

✅ **DONE when:** the map has the scored table with verdicts and an "Enforced by" entry on every row,
per-decision justifications, the anatomy sketch, the build check, and the hardest call, all committed.

---

## 💼 In practice

The agent line is the first thing to draw for *any* AI feature, not just this course. It's how you answer
the question every exec and security reviewer asks: "what can this thing do on its own, and what still
needs a human?" Drawing it *before* you build stops the most common failure, shipping an agent that can
do something impressive in a demo and something catastrophic in production. "Capability is not
permission" is the sentence that keeps you employed.

---

## Done-check (verify before saying "complete")

- [ ] The build runs (`python agent.py` gave a clean trace) and `.env` + spend cap are set (or the
      learner knows Step 0 must be done before M2).
- [ ] `01-agent-line/agent-line-map.md` lists 6–9 atomic actions, each scored on all three axes.
- [ ] Every action has one verdict (Below / Below + HITL / Above), an "Enforced by" entry, and an
      "if it goes wrong" sentence in the learner's words.
- [ ] The build check is filled in, any `prompt only` rows are listed for M5, and the learner's Orbit
      fix idea is noted.
- [ ] The anatomy sketch + hardest call are filled in the learner's words.
- [ ] Everything is committed and pushed.

**Debrief (post in `#cohort-channel`):** your hardest above-vs-below call and the single axis that settled it.

**Next:** Module 2, Loop Engineering: turn the hand-off into an agent that fires itself.

*Product School · Agentic Loops for PMs · M1 Lab (coding-agent runbook)*
