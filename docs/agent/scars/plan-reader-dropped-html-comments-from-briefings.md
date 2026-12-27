---
type: scar
status: active
created: 2026-12-26
updated: 2026-12-26
summary: "If a plan card must quote an HTML comment and the installed ship-execute is older than shipit 1.4.3, name the comment in words or point at the code that holds it: the plan reader removed every HTML comment from a briefi…"
paths: [skills/ship-execute/scripts/plan_tasks.py]
---

# A task briefing lost the HTML comments its card quoted

## What happened

On 2026-12-24, during the build of [ship-handoff-skill](../plans/ship-handoff-skill.md), a card told its task agent to put a placeholder between two marker lines, and gave the markers in backticks: `<!-- state:begin -->` and `<!-- state:end -->`. The briefing that `plan_tasks.py brief` wrote for that agent had two empty pairs of backticks in their place. `strip_comments` removed every HTML comment from a card's fields and from the conventions block, because the plan template's guidance is written as comments; it did not tell a quoted comment from a template one. The agent noticed the blanks and recovered the markers from a file an earlier task had committed. Two later cards leaned on the same markers far more, and were rewritten to name them in words before they were dispatched.

Fixed in `shipit` 1.4.3: the reader keeps a comment that sits inside a code span or a fenced block, and a code span no longer runs across a blank line. A stray backtick in the same paragraph as a quoted comment can still pair with it.

## Tripwire

If you are about to write a plan card that quotes an HTML comment, or you are dispatching one with a `ship-execute` older than 1.4.3, read the briefing (`plan_tasks.py brief <task>`) and look for empty pairs of backticks before you send it.

## Do not

Do not assume a briefing carries the card word for word. On an older reader, name a marker in words and point at the code or template that holds it; and whatever the version, a run in flight keeps the reader it was started with, since the installed plugin does not change until it is updated.
