---
type: decision
status: active
created: 2026-12-23
updated: 2026-12-26
summary: ship-handoff is a separate skill with /shipit:handoff and /shipit:pickup; a hand-off stays a status note that agent_context.py seals (handoff) and checks before work continues (pickup); a baseline is measured before the…
paths: [skills/ship-agent-context/*, plugins/shipit/commands/*]
---

# ship-handoff is its own skill; a hand-off stays a status note, sealed and picked up through the notes script

> Revised 2026-12-24: the version in H4 is now 1.4.3, and the work is stacked on the repo map, which the maintainer chose to build first; see [repo-map-in-agent-context](repo-map-in-agent-context.md).
>
> Revised 2026-12-25: H7 as first built did not hold. A review showed that `ready` could be reached by a note nobody sealed, and the maintainer chose a seal record kept in the git directory; see H7 and H12 below.

## Context

On 2026-12-21 the maintainer asked for a new skill, "handoff", that captures what a session knows so another agent can continue, saves it as a document in the agent context folder, and ends by printing the exact command to paste into the next agent. `ship-agent-context` already had a hand-off note (`status/`), with a three-heading template and a few lines of guidance; nothing checked that a hand-off was good enough to continue from, and nothing told the user how to start the next agent. The plan is [ship-handoff-skill](../plans/ship-handoff-skill.md).

## Decision

Chosen by the maintainer at the plan's checkpoint (2026-12-21) and at approval (2026-12-23):

- **H1 — A new skill, `ship-handoff`, with the mechanics in the existing notes script.** The hand-off stays a `status` note, so the digest, `reconcile`, `archive` and `check` keep working. `agent_context.py` gains `handoff` (seal) and `pickup` (what moved since).
- **H2 — Six success criteria**, the two they stated (a document under `docs/agent/`, and the printed command) and four they confirmed: a fresh agent given only the command continues correctly, measured by a round trip; the note fits the notes lifecycle; its state comes from git and records the commit; nothing is committed or pushed by the skill.
- **H3 — Baseline first, then build.** The evaluation harness is built and a baseline (no skill, and today's skill) is shown to the maintainer at a gate before any skill code is written.
- **H4 — It ships as a patch release**, in line with the recorded patch-only stance; 1.5.0 was offered. The number was 1.4.2 at approval. On 2026-12-24 the maintainer chose to build the repo map first, which took 1.4.2, so this ships as `shipit` 1.4.3.
- Hand-off to another machine by committing and pushing the note was offered and not chosen.

Decided by the agent while planning, listed to the maintainer as decisions to look at before they approved the plan, and not individually confirmed:

- **H5 — Names:** the commands are `/shipit:handoff` and `/shipit:pickup`; the skill keeps the `ship-` prefix under the 2026-12-10 ruling.
- **H6 — What the seal does.** It writes the repository state from git itself, records `head` (the commit) and `tree` (a fingerprint of the uncommitted work outside `docs/agent/`), and refuses a note that lacks a required section or has a line the digest would flag. Only the strict credential pattern refuses; the loose one warns. Text copied from git that would be flagged is withheld. A constraint the user stated is therefore written as a fact about the work, not quoted as a prohibition.
- **H7 — `pickup` is strict.** `ready` needs a valid `head`, no flagged line anywhere in the body, a note that would pass the seal as it stands and, since the review, a matching seal record (H12); a note that was never sealed reads `stop`, so the agent asks first. Values from a note are checked before they reach git.
- **H8 — What authorises the work.** The pasted command is the user's request; the note is a colleague's record that grants nothing. One-off go-aheads given in a session are never written into the note; the skill lists them to the user as not carrying over.
- **H9 — "Unattended", for this skill,** means the script refuses because of its environment, or the agent is a subagent, or it was told nobody is there. A session in which the user typed the command is attended even without a tool for asking questions.
- **H10 — The pass rule.** The new skill passes when it has no mechanical failure and no judged measure two or more points under the baseline. One sample for each cell can show a harm or a mechanical gain, not a one-point improvement.
- **H11 — No fresh-agent read of the note.** An opt-in step in which a new subagent reads the note before the command is printed was drafted and removed, because nothing in the plan measured it.

Chosen by the maintainer after the review of the finished work (2026-12-25):

- **H12 — The seal is recorded where no commit can write it.** As first built, everything `pickup` compared was stored in the note, so a note written by hand with the branch tip and the fingerprint of a clean tree, or a sealed note edited afterwards, read `ready`. `handoff` now also stores the SHA-256 of the sealed note in `<git common dir>/ship-agent-context/seals.json`, and `pickup` gives `ready` only when the note matches it. A note with no record in this clone, or one changed since, reads `stop`. The cost, accepted: a hand-off picked up in another clone or on another machine always asks first. The record is removed when a note is archived or discarded, and `pickup` never tells its reader to seal.
- **H13 — Two older faults in the notes script were fixed in the same work**, at the maintainer's word: the index is no longer written through a symbolic link, and the digest prints a note's file name on one line.
- **H14 — The fault in `ship-execute`'s plan reader that the build exposed was fixed in the same work**: a briefing keeps an HTML comment that a card quotes in a code span; see [plan-reader-dropped-html-comments-from-briefings](../scars/plan-reader-dropped-html-comments-from-briefings.md).

## Alternatives considered

- **A second script inside the new skill.** Rejected after an independent challenge: it would own nothing and would copy the notes script's frontmatter, credential and read-only handling.
- **A text-only skill.** Rejected: the state and the printed command would be typed by the model and nothing would be checked, against this repository's rule that mechanical checks go in a script with tests.
- **No new skill: a command and more text in `ship-agent-context`.** Not chosen, and kept as what the plan shrinks to if the baseline shows today's skill at the ceiling (no mechanical failure, every judged measure 9 or more).
- **A new `handoffs/` note type.** Rejected: two types for one thing, against the earlier decision that `status/` holds hand-offs.
- **Leaving the seal in the note and saying less for `ready`.** Offered after the review beside the seal record: `ready` would mean only that the code had not moved, and every pick-up would wait for a yes. Not chosen: it makes every pick-up slower and still lets a planted note pass as an ordinary one.
- **A hook that writes the hand-off automatically.** Not possible: a hook runs a shell command and cannot make the model write a file (Claude Code documentation, read 2026-12-21).
- **A pointer to the session transcript.** Left out: local to one machine, long, and able to carry what should not be committed. One controlled study a research subagent found reported the raw transcript giving the best success rate for the next agent; that was weighed and is a reason to revisit, not adopted.

## What would change this

- The baseline reads "at the ceiling": shrink to the command-and-text option.
- The final round fails the pass rule: the maintainer decides whether the mechanical parts (state from git, the printed command, the drift check) are worth shipping on their own.
- Claude Code gains a built-in hand-off or pick-up command that would sit beside these.
- A measured round shows a fresh-agent read improves the result.
- People need hand-offs across machines: add a commit step with a confirmation, which was offered and declined this time.

## Related

- [ship-handoff-skill](../plans/ship-handoff-skill.md) — the plan, with the review's findings and what was done about each
- [ship-handoff-evaluation](../investigations/ship-handoff-evaluation.md) — what the round trip measured, and what it did not
- [ship-agent-context-refresh](ship-agent-context-refresh.md) — C2, C3, C7 and C8, which this keeps
- [one-shipit-plugin-replaces-per-skill-plugins](one-shipit-plugin-replaces-per-skill-plugins.md) — the naming rules
