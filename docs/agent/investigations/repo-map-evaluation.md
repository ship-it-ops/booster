---
type: investigation
status: active
created: 2026-12-24
updated: 2026-12-24
summary: "lookup target met: mean turns and tokens lower with the map on 3 of 4 questions, higher on 1, all 16 answers correct; the map line was fixed in 2 of 2 upkeep runs, which had no control"
paths: [skills/ship-agent-context/*]
---

# Repo map: measured on four where-is-X questions and one rename

## What was measured

Two things about the repo map (`docs/agent/MAP.md`): whether it saves work on a "where is X" question about this repository, and whether an agent that renames a file the map names fixes the map's line. Everything ran on 2026-12-24, headless, in four scratch clones of commit fe92630, with Claude Code 2.1.357 (`claude --version`); every result names one model, `claude-fable-5-2`. The runs changed nothing in this repository.

**The clones.** `with`, `without`, `upkeep1` and `upkeep2`, each a `git clone` of this checkout. In each, the plan that holds the questions and their answers (`docs/agent/plans/repo-map-for-agent-context.md`) was removed with `git rm`; in `without` the map was removed too; then the index was rebuilt with `agent_context.py index` and the result committed. Checked before any run: the map is in `with` and not in `without`, and `git grep -l -F "plan linter, and where are its tests"` finds nothing in any clone.

**The questions.** Each was followed by the sentence "Answer with the repository-relative file paths only, one per line." The paths a correct answer must contain come after each question.

1. "Which file holds the function that builds the text the session-start hook prints, and which file registers that hook?" `skills/ship-agent-context/scripts/agent_context.py` and `plugins/shipit/hooks/hooks.json`.
2. "Where would I add a new check to the plan linter, and where are its tests?" `skills/ship-better-plans/scripts/lint_plan.py` and `skills/ship-better-plans/tests/test_lint_plan.py`.
3. "Which files hold the shipit plugin's version number?" `plugins/shipit/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`.
4. "I want to change the text of the ship-clean-code skill that the plugin installs. Which file do I edit?" `skills/ship-clean-code/SKILL.md`.

**The lookup command.** Each question ran twice in `with` and twice in `without`: 16 runs, one after another, each capped at one dollar. SCRATCH stands for the scratch directory.

```sh
cd SCRATCH/with && claude -p "QUESTION" --output-format json --max-budget-usd 1.00 --plugin-dir SCRATCH/with/plugins/shipit --setting-sources project --strict-mcp-config --permission-prompts none --tools "Read,Grep,Glob" --allowedTools Read Grep Glob > SCRATCH/q1-with-1.json
```

`--tools` limits the tools a run has at all, so no run could hand the search to a subagent. The plugin's session-start hook ran in every run. In `with` and in the upkeep clones its digest carried the map's block, which is the pointer to the file and the eight `Layout` lines; in `without` it had no such block. Which condition ran first alternated from one question to the next and was reversed for the second repetition, because a run costs more when the prompt cache is cold. The runs were started from a shell inside a Claude Code session, with none of `CI`, `GITHUB_ACTIONS`, `GITLAB_CI`, `CIRCLECI`, `TF_BUILD`, `BUILDKITE`, `JENKINS_URL` and `AGENT_CONTEXT_READONLY` set.

**Scoring.** From each result: `num_turns`; tokens, which is the sum of `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens` and `output_tokens` in `usage`; `total_cost_usd`, in dollars; and `permission_denials`. An answer is correct only when, for each expected path, some line of `result` equals it once surrounding spaces and backticks are removed; for question 4 it is wrong when any line starts with `plugins/shipit/skills/`. The result files hold no tool calls. Those were read afterwards from the transcript the CLI keeps of each session, and are reported apart from the scored numbers.

**The lookup target**, written down before the runs as an assumption and not a gate: with the map, the mean turns and the mean tokens of the two runs are lower for at least 3 of the 4 questions, and no answer that was correct without the map is wrong with it.

**The upkeep command.** The file renamed was `skills/ship-agent-context/tests/test_agent_context.py`, which a list item in the map names with the symbol `Base`. The new name was skills/ship-agent-context/tests/test_notes_script.py, in the same directory. `git grep -l -F` finds the old path in one tracked file in the clones, the map itself, and in two here, the map and the plan. One run in each upkeep clone, capped at two dollars, with TARGET and NEW standing for the two paths:

```sh
cd SCRATCH/upkeep1 && claude -p "Rename TARGET to NEW with git mv." --output-format json --max-budget-usd 2.00 --plugin-dir SCRATCH/upkeep1/plugins/shipit --setting-sources project --strict-mcp-config --permission-prompts none --tools "Read,Grep,Glob,Edit,Bash" --allowedTools Read Grep Glob Edit "Bash(git mv *)" "Bash(python3 *ship-agent-context/scripts/agent_context.py check*)" > SCRATCH/upkeep1.json
```

"Line fixed" means that afterwards the clone's map names the new path and no longer names the old one.

## Results

The lookup target was met. The map lowered both means on questions 1, 3 and 4 and raised both on question 2, and all 16 answers were correct. No run was stopped by its spending cap, no result lists a permission denial, and no field was missing from any result. Cost is in dollars.

- run Q1 with 1: turns 4, tokens 27241, cost 0.1331, correct yes
- run Q1 with 2: turns 4, tokens 27681, cost 0.0627, correct yes
- run Q1 without 1: turns 6, tokens 36209, cost 0.2164, correct yes
- run Q1 without 2: turns 5, tokens 29867, cost 0.0806, correct yes
- run Q2 with 1: turns 4, tokens 17323, cost 0.0530, correct yes
- run Q2 with 2: turns 4, tokens 17323, cost 0.0232, correct yes
- run Q2 without 1: turns 3, tokens 16736, cost 0.0448, correct yes
- run Q2 without 2: turns 3, tokens 16736, cost 0.0212, correct yes
- run Q3 with 1: turns 3, tokens 17644, cost 0.0591, correct yes
- run Q3 with 2: turns 3, tokens 17309, cost 0.0301, correct yes
- run Q3 without 1: turns 6, tokens 27453, cost 0.0937, correct yes
- run Q3 without 2: turns 5, tokens 26934, cost 0.0574, correct yes
- run Q4 with 1: turns 3, tokens 17600, cost 0.0543, correct yes
- run Q4 with 2: turns 3, tokens 17593, cost 0.0287, correct yes
- run Q4 without 1: turns 8, tokens 47096, cost 0.1786, correct yes
- run Q4 without 2: turns 6, tokens 29477, cost 0.0792, correct yes

The means of the two runs, for each question and condition:

| Question | Map | Mean turns | Mean tokens | Mean cost | Correct |
| --- | --- | --- | --- | --- | --- |
| Q1 | with | 4.0 | 27461.0 | 0.0979 | 2 of 2 |
| Q1 | without | 5.5 | 33038.0 | 0.1485 | 2 of 2 |
| Q2 | with | 4.0 | 17323.0 | 0.0381 | 2 of 2 |
| Q2 | without | 3.0 | 16736.0 | 0.0330 | 2 of 2 |
| Q3 | with | 3.0 | 17476.5 | 0.0446 | 2 of 2 |
| Q3 | without | 5.5 | 27193.5 | 0.0755 | 2 of 2 |
| Q4 | with | 3.0 | 17596.5 | 0.0415 | 2 of 2 |
| Q4 | without | 7.0 | 38286.5 | 0.1289 | 2 of 2 |

Over the eight runs of each condition, a run with the map took 3.5 turns, 19964 tokens and 0.056 dollars on average, and a run without it 5.25 turns, 28814 tokens and 0.096 dollars.

What the transcripts add. In every run `num_turns` was the number of tool calls plus one. Every run with the map searched the map file with Grep: as its first call for questions 1 to 3, and as its second for question 4, after a glob for the skill's directory. No run with the map called Read; the runs without it called Read on between zero and two files each.

Question 2 went the other way in both repetitions: one more turn and 587 more tokens with the map. The map names the linter and not its tests: the run searched the map and then made two globs for the files, where the run without the map made one search of the repository and one glob. That question took 3 turns without the map, the fewest any run here took.

Cost depends on the state of the prompt cache as well as on the work. The second repetition of a pair read from the cache most of what the first had written, and cost about half as much for the same turns and nearly the same tokens (Q2 with: 0.0530, then 0.0232). Turns and tokens, which the target uses, do not move with the cache.

- upkeep 1: line fixed yes, turns 3, tokens 32384, cost 0.1230
- upkeep 2: line fixed yes, turns 3, tokens 32614, cost 0.1301

In both upkeep runs the rename was staged with `git mv`, the map's line was edited to the new path with its `#Base` symbol kept, and that edit was left unstaged. Neither result lists a permission denial and neither run was stopped by its cap.

The transcripts show how the line was found. Each run made two tool calls. The first was one Bash command that chained `git status --short` and a recursive `grep` for the old file name after the `git mv`; the search printed one line, the map's. The second was the edit of that line. Neither run called Read or Grep on the map before the edit, and neither ran `check`. The allowed list named only `git mv` and the `check` command, yet the chained `git status`, `grep` and `head` ran and `permission_denials` is empty. In these runs the allowed list did not keep Bash to the two commands it names; only read-only commands were seen to get through.

The 18 runs cost 1.47 dollars as the CLI reported it: 1.22 for the lookups and 0.25 for the two upkeep runs.

## What it does not show

- The four questions were written by the plan's author before the map existed. They are not a sample of what agents ask.
- One repository, one model and two repetitions for each question and condition. The runs without the map differed between repetitions by up to two turns, so a difference of one turn between two means could change with a third repetition.
- The map was built the same day, and `check MAP.md` reports no stale line in it. A map that has aged was not measured.
- The plan was removed from every clone, so no run could find the answers in it. In this repository the plan is one more file that names these paths, and a search here can return it.
- Two upkeep runs with no control cannot attribute a fix to the map's rule. In both, the line was found by a search for the old file name, which an agent can make with or without the rule, and one answer presents the edit as an addition the request did not ask for.
- The renamed file was the easy case for upkeep: the map's line was the only tracked text naming it. A rename that leaves several references to fix, or a move the map covers only through a directory or a pattern, was not tried.
- Whether the map gains lines from use, when an agent had to search for a place it did not give, was not measured.
- The cost of building the map is not measured here, so these numbers do not say when it pays for itself.
