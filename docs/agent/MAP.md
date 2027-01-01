# Repo map

<!-- Where things live in this repository. Locations, not rules: where this file and the code differ, the code is right.
     Every list item is a backticked path, then what it is. When you move, rename, add or delete what a line names,
     fix that line in the same change. If you had to search for a place this file did not give you, add one line for it
     when you are already changing files; otherwise say so in your answer. "agent_context.py check MAP.md" lists stale lines. -->

## Layout

- `skills/` — source of truth for every skill, one directory each
- `plugins/` — the two installable plugins; skills are symlinked in
- `docs/` — user guides, and this repository's own agent notes
- `scripts/` — the validators CI runs on skills, plugins and links
- `.github/` — CI: validation, unit tests, the dogfooded PR review
- `.claude-plugin/` — the marketplace manifest that lists both plugins
- `templates/` — SKILL.md starting points for a new skill
- `examples/` — setup guides for Claude Code and Cursor

## skills/

- `skills/README.md` — the table of every skill; the root `README.md` and the descriptions in `plugins/shipit/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` list them too
- `skills/*/SKILL.md` — a skill's entry point: frontmatter (`name` equal to the directory, `description`, `allowed-tools`), then the instructions
- `skills/*/tests/fixture-*/` — hand-run cases: an `input.*` and an `expected-output.md` checklist, run as the `tests/README.md` beside them says; no CI job runs them
- `skills/ship-better-plans/templates/plan.md` — the plan format (`plan_format: 2`): `lint_plan.py` lints it and ship-execute's `plan_tasks.py` reads it; CI runs both over `examples/example-plan-*.md`
- `skills/ship-better-plans/scripts/lint_plan.py#REQUIRED_SECTIONS` — the plan linter: sections, traceability, task cards, parallel safety, cited paths
- `skills/ship-better-plans/workflows/audit.workflow.js` — the plan review, run through the Workflow tool in mode `light`, `standard`, `ultra` or `recheck`
- `skills/ship-execute/scripts/plan_tasks.py#RULES` — the plan reader and run ledger (kept under `.git/ship-execute/`); `brief` builds a task agent's briefing, which ends with `RULES`
- `skills/ship-execute/workflows/execute.workflow.js` — runs one wave of independent tasks, each in its own worktree, from the JSON that `plan_tasks.py wave` prints
- `skills/ship-reviewed-prs/scripts/review_pr.py#decide` — gathers a pull request, checks a drafted review and posts it through `gh`; `decide` works out the verdict
- `skills/ship-reviewed-prs/examples/pr-review.yml` — the CI workflow offered to users; `.github/workflows/pr-review.yml` is this repository's own variant
- `skills/ship-vuln-scan/scripts/vuln_scan.py#RUNNERS` — inventory, scan results, lock-file diffs, OSV lookups; `RUNNERS` is the one read-only command line per scanner
- `skills/ship-vuln-fix/scripts/fix_check.py#lockdiff` — has its own copy of `vuln_scan.py`'s readers; a test in `test_vuln_scan.py` fails when the lock-file reader differs
- `skills/obsidian-knowledge-graph/scripts/vault.py#FOLDERS` — the notes script for `<vault>/_ai/`; `FOLDERS` maps a note type to its folder
- `skills/ship-*-code/` — clean, tested, debugged, secure: text-only skills with no script; `lang-*.md` holds the per-language notes
- `skills/ship-devops/` — text-only like those four, with notes per platform: `ci-github-actions.md`, `container-docker.md`, `k8s.md`, `iac-terraform.md`
- `skills/ship-handoff/` — a text-only skill that writes and picks up hand-offs through the notes script's `handoff` and `pickup` commands

## skills/ship-agent-context/

- `skills/ship-agent-context/scripts/agent_context.py#main` — the `docs/agent/` notes script, one self-contained file: each command is a `cmd_NAME` handler registered in `main`
- `skills/ship-agent-context/scripts/agent_context.py#build_digest` — what the shipit session-start hook prints, through the `digest` command
- `skills/ship-agent-context/scripts/agent_context.py#KINDS` — the note types: folder, type and index heading of each
- `skills/ship-agent-context/scripts/agent_context.py#parse_map` — the repo-map code starts here: `claim_state` judges one line, `map_warnings` feeds `check`, `map_digest` the digest
- `skills/ship-agent-context/tests/test_agent_context.py#Base` — runs the script in scratch repositories built by `build_fixtures.py`, with `fake_gh.py` standing in for `gh`
- `skills/ship-agent-context/reference.md` — the format of each note type and, under `Repo map`, the grammar this file follows

## plugins/

- `plugins/shipit/` — the plugin that wraps the twelve `ship-*` skills: seven typed as `/shipit:<skill>`, five reached through the commands
- `plugins/shipit/skills/` — a real directory per skill, holding one symlink per top-level entry of `skills/<skill>/`; a new entry in a skill needs its symlink here
- `plugins/shipit/commands/` — `/shipit:plan`, `build`, `review-pr`, `notes`, `handoff` and `pickup`: short prompts that hand over to a skill
- `plugins/shipit/hooks/hooks.json` — the SessionStart hook, which runs `agent_context.py digest`
- `plugins/obsidian-knowledge-graph/` — the second plugin, same layout: wraps the one skill of that name; its hook runs `vault.py digest`
- `plugins/*/.claude-plugin/plugin.json` — a plugin's name and version; `.claude-plugin/marketplace.json` repeats both, and the validator fails when they differ

## docs/

- `docs/agent/` — this repository's own notes, read and written with `agent_context.py`; `MANIFEST.md` is generated by its `index` command, and CI runs its `check`
- `docs/agent/plans/` — implementation plans, written by ship-better-plans and built by ship-execute
- `docs/agent/references/refresh-eval/` — the evaluation workflows and fixture repositories behind the `*-refresh-audit` investigations; not notes, so the script does not index them
- `docs/references/` — one standalone file, a clean-code rule catalogue; no skill or guide links to it

## scripts/

- `scripts/validate-skills.py#main` — `main` lists every check: skill frontmatter, plugin symlinks, marketplace entries, hooks, fixtures, tool policy
- `scripts/validate-skills.py#VALID_FRONTMATTER_KEYS` — the only keys a `SKILL.md` frontmatter may use
- `scripts/validate-skills.py#READ_ONLY_REVIEW_SKILLS` — the five text-only skills whose `allowed-tools` may hold only `Read`, `Grep` and `Glob`
- `scripts/check-skill-links.py` — fails on a relative link in any `.md` under `skills/` that does not resolve

## .github/

- `.github/workflows/validate.yml` — on pull requests and pushes to `main`: both validators, markdownlint (rules in `.markdownlint-cli2.yaml`), JSON and YAML parsing, and in its `plan-lint` job each skill's unit tests, one step per suite, and the hand-off evaluation harness's two self-checks; a separate job, `notes-py39`, runs the notes tests under Python 3.9
- `.github/workflows/pr-review.yml` — reviews pull requests with `/shipit:review-pr`, the plugin installed from the pull request's own checkout
