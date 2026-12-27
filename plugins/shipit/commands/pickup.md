---
description: Continue the work that a hand-off note under docs/agent/status/ describes, after checking the note against the repository.
argument-hint: "[path/to/hand-off.md]"
allowed-tools: Skill, Read, Grep, Glob, AskUserQuestion, Bash(python3 *ship-agent-context/scripts/agent_context.py*), Bash(git status --porcelain*)
---

Continue handed-off work using the `ship-handoff` skill. Load the skill with the Skill tool first and follow its procedure for picking a hand-off up.

Arguments: $ARGUMENTS

- The argument is the hand-off note. With none, the skill finds the hand-off for the current branch.
