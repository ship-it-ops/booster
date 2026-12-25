---
description: Hand the current work to another agent by writing a checked hand-off note under docs/agent/status/ and printing the command to paste into the next agent.
argument-hint: "[what the next agent should do]"
allowed-tools: Skill, Read, Write(docs/agent/**), Edit(docs/agent/**), Grep, Glob, AskUserQuestion, Bash(python3 *ship-agent-context/scripts/agent_context.py*), Bash(git status --porcelain*)
---

Hand the current work to the next agent using the `ship-handoff` skill. Load the skill with the Skill tool first and follow its procedure for writing a hand-off.

Arguments: $ARGUMENTS

- The arguments say what the next agent should do. With none, the hand-off covers everything that is left.
