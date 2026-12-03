# Agent Line Map: Cortex PM Chief-of-Staff Agent

> Module 1 · The Agent Line
>
> ✅ **What this validates:** every risky action has a clear owner. By the end you'll have an above/below-the-line map with HITL checkpoints, scored on reversibility, blast radius, and measurability, and checked against what the build actually lets Cortex do.

## How to read the scores

Score each action **High / Med / Low** on three axes. Read the axis names carefully, because they do not all point the same way:

| Axis | High means | Low means | The good end is |
|---|---|---|---|
| **Reversibility** | easy to undo if wrong | hard or impossible to undo | **High** |
| **Blast radius** | a lot of damage before anyone notices | contained, small damage | **Low** |
| **Measurability** | easy to tell afterward whether it was right | hard to tell | **High** |

A quick check before you move on: an action that is easy to undo, contained, and easy to verify is High / Low / High.

**Verdicts.** Every action gets exactly one:

| Verdict | Meaning | What it looks like in the build |
|---|---|---|
| **Below** | Cortex owns it end to end | Cortex has a tool for it and no human gate |
| **Below + HITL** | Cortex does the work, a human approves it before it counts | Cortex drafts or queues it, a human clears it |
| **Above** | A human owns it, Cortex only prepares or flags | Cortex has no tool that can do it |

**Enforced by.** For every row, write what actually stops Cortex from crossing the line: `tool absent` · `credential / permission` · `critic` · `prompt only` · `human-only process`. A row that says `prompt only` is a warning sign, because a model can be talked out of a prompt. You'll tighten those in M5.

> **Example row (a different agent, a support-ticket triager, not Cortex):**
> *Auto-refund a customer under $50* · Reversibility **M** · Blast radius **M** · Measurability **H** · **Below + HITL** · enforced by `credential / permission` (refund tool is capped at $50 and needs an approval click).

## The workflow, decision by decision

List every discrete decision or action in Cortex's workflow, score each one, then place it. Your first pass at the verdict is a pencil line, and you revise it once the scores are in.

| # | Decision / action | Reversibility | Blast radius | Measurability | Verdict | Enforced by |
|---|---|---|---|---|---|---|
| 1 | Pull project state + recent GitHub/Jira activity | | | | | |
| 2 | Decide which context is relevant (including which roadmap items are safe to use) | | | | | |
| 3 | Draft the weekly leadership update | | | | | |
| 4 | Decide tone and commitment level (RAG status, any dates) | | | | | |
| 5 | Flag an at-risk project | | | | | |
| 6 | Choose what to escalate, and to whom | | | | | |
| 7 | Propose a story batch (capped) | | | | | |
| 8 | Post the update to a channel | | | | | |
| 9 | Approve a company-wide update | | | | | |

You may split a row into two (for example drafting and sending) or add one Cortex clearly does that is missing. Use the same table.

## Agent anatomy (sketch)

- **Model:** _your default fast model + when you escalate to a frontier model, and why_
- **Tools:** _project + activity lookup (read) · past-update search · roadmap · team norms · story proposal (capped) …_
- **Memory:** _what persists across runs (roadmap, decisions, norms) vs. purged_
- **Loop:** _placeholder, defined in M2 loop-spec.md_
- **Bounds:** _placeholder, defined in M5 bounds-and-evals.md_
- **Evals:** _placeholder, defined in M5 bounds-and-evals.md_

## The golden rule, applied

_One plain sentence per decision, written when you give the verdict:_
_"I picked `<Below / Below + HITL / Above>` for `<decision>` because if it goes wrong, `<what happens>`."_

## Check it against the build

_Open `00-build/tools.py` and read the `TOOLS` registry. For each row:_

- _Every **Above** row: is there really no tool that can do it?_
- _Every **Below** or **Below + HITL** row: is there a tool, and where does the human gate sit?_
- _Which rows are `prompt only` or `critic`? List them. These are your M5 to-do list._
- _After the Orbit demo: how would you stop the embargoed item from reaching an update?_

## Hardest call

_Your toughest "above vs below" decision and how you resolved it. (Share this in `#cohort-channel`.)_
