# Agent context

<!-- Generated from the notes' frontmatter by ship-agent-context (`agent_context.py index`).
     Do not edit by hand; if this file conflicts in a merge, regenerate it. -->

## Instructions

- [no-claude-attribution-in-commits](instructions/no-claude-attribution-in-commits.md) — No Co-Authored-By or Claude-Session lines in commits
- [no-push-or-pull-request-without-being-asked](instructions/no-push-or-pull-request-without-being-asked.md) — Never push or open a pull request unless the user asks in this session; each push is approved one at a time

## Plans

- [repo-map-for-agent-context](plans/repo-map-for-agent-context.md) — Add a repo map (docs/agent/MAP.md) to ship-agent-context: agents write one line per path, the script checks every line against git, the session-start digest prints the top level within 900 characters, and map problems a… *(approved, completed)*
- [ship-better-plans-design](plans/ship-better-plans-design.md) — SHIPPED (commit 47be8cc): audited plan-producing skill + plugin *(completed)*
- [ship-better-plans-summary-line](plans/ship-better-plans-summary-line.md) — Add a summary: frontmatter line to ship-better-plans' four note templates and three example plans, tell the planner to fill it, and make lint_plan.py warn when a plan has none *(approved, completed)*
- [ship-execute-design](plans/ship-execute-design.md) — SHIPPED (commit 0eeeba8): DAG-aware execution engine + plugin *(completed)*
- [ship-handoff-skill](plans/ship-handoff-skill.md) — New ship-handoff skill with /shipit:handoff and /shipit:pickup. The hand-off stays a status note; agent_context.py gains handoff (seal from git, refuse a weak note, print the command) and pickup (what moved since); a ba… *(approved, completed)*
- [ship-vuln-skills-design](plans/ship-vuln-skills-design.md) — SHIPPED (commit 536bee9): ship-vuln-scan + ship-vuln-fix CVE skills *(completed)*

## Decisions

- [add-user-instructions-to-skill](decisions/add-user-instructions-to-skill.md) — Add instructions/ content type for standing user rules
- [agent-context-initialized](decisions/agent-context-initialized.md) — Adopt docs/agent as in-repo agent memory
- [askuserquestion-denial-failsafe-to-submission](decisions/askuserquestion-denial-failsafe-to-submission.md) — AskUserQuestion denial at gate switches to CI submit
- [in-persona-delegates-to-ship-devops](decisions/in-persona-delegates-to-ship-devops.md) — IN persona depth target wired to ship-devops
- [merge-ship-code-into-booster](decisions/merge-ship-code-into-booster.md) — All 6 ship-code plugins migrated; booster is the single marketplace
- [obsidian-knowledge-graph-refresh](decisions/obsidian-knowledge-graph-refresh.md) — obsidian-knowledge-graph 1.0.1 rewrite: notes as a record not instructions, a script and a digest hook, writes that ask, nothing overwritten (O1-O14); revises the March 2026 design
- [one-shipit-plugin-replaces-per-skill-plugins](decisions/one-shipit-plugin-replaces-per-skill-plugins.md) — All engineering skills ship in plugins/shipit (1.4.0) as /shipit:ship-<skill>; skill names and skills/ folders are unchanged; consumer-facing file names and review markers keep their names
- [plugin-name-matches-source-dir](decisions/plugin-name-matches-source-dir.md) — Marketplace plugin name matches source directory basename
- [pr-review-auto-resolves-own-threads](decisions/pr-review-auto-resolves-own-threads.md) — Auto-resolve bot-authored threads when finding no longer fires
- [pr-review-installs-plugin-from-pr-head](decisions/pr-review-installs-plugin-from-pr-head.md) — Dogfood workflow uses local checkout, not main URL
- [pr-review-table-driven-summary-format](decisions/pr-review-table-driven-summary-format.md) — Summary body adopts tables and LGTM-style verdict labels
- [relaxed-approve-decision-matrix](decisions/relaxed-approve-decision-matrix.md) — APPROVE allowed with suggestions and pending CI caveats
- [repo-map-in-agent-context](decisions/repo-map-in-agent-context.md) — Where things live goes in MAP.md beside the index: one line per path, written by agents, checked against git; problems are warnings, nothing is stamped, and a session that moves files fixes those lines
- [ship-agent-context-refresh](decisions/ship-agent-context-refresh.md) — ship-agent-context 1.2.1 rewrite: digest hook, notes as a colleague's notes, script-checked hand-offs, generated index (C1-C12)
- [ship-better-plans-architecture](decisions/ship-better-plans-architecture.md) — Parallel skill, Workflow audit, plan-mode + opt-in control flow (D1-D7)
- [ship-better-plans-v2-refresh](decisions/ship-better-plans-v2-refresh.md) — Rewrite released as 1.0.1 (drafted as 2.0): cards, linter, grounded review; revises D6/Q3
- [ship-clean-code-refresh](decisions/ship-clean-code-refresh.md) — ship-clean-code 1.1.1 rewrite: one test and three rules, severity by consequence, caller's format wins, restraint when writing (K1-K14)
- [ship-debugged-code-refresh](decisions/ship-debugged-code-refresh.md) — ship-debugged-code 1.0.1 rewrite: one test for fixed, run and working-tree rules, confirmed against likely, short honest reports (G1-G12)
- [ship-devops-12-category-catalog](decisions/ship-devops-12-category-catalog.md) — DEV1-DEV12 rubric for new ship-devops skill
- [ship-devops-refresh](decisions/ship-devops-refresh.md) — ship-devops 0.2.1 rewrite: what breaks when and for whom, run rules by what a command touches, writing guidance, no verdicts (V1-V12)
- [ship-execute-architecture](decisions/ship-execute-architecture.md) — Standalone DAG-aware executor; ship-code delegation (E1-E5)
- [ship-execute-v2-refresh](decisions/ship-execute-v2-refresh.md) — Rewrite released as 1.0.1 (drafted as 2.0): plan reader, git protocol, local review; revises E5
- [ship-handoff-design](decisions/ship-handoff-design.md) — ship-handoff is a separate skill with /shipit:handoff and /shipit:pickup; a hand-off stays a status note that agent_context.py seals (handoff) and checks before work continues (pickup); a baseline is measured before the…
- [ship-reviewed-prs-refresh](decisions/ship-reviewed-prs-refresh.md) — 1.3.2 rewrite: review script, lenses, thread dispositions (R1-R13)
- [ship-secure-code-refresh](decisions/ship-secure-code-refresh.md) — ship-secure-code 1.0.1 rewrite: a finding is a traced path, no verdicts, nothing in the repo can switch a finding off, writing guidance (S1-S12)
- [ship-tested-code-refresh](decisions/ship-tested-code-refresh.md) — ship-tested-code 1.1.1 rewrite: would the test fail if the behaviour were wrong; integrity when writing tests (T1-T12)
- [ship-vuln-skills-architecture](decisions/ship-vuln-skills-architecture.md) — Two skills, hybrid exec, evidence-gated apply, recipe-first (V1-V10)
- [ship-vuln-skills-refresh](decisions/ship-vuln-skills-refresh.md) — ship-vuln-scan 0.1.1 and ship-vuln-fix 0.2.1 rewrite: only what a tool returned, two scripts, what the repo hides, mechanical fixes proved by rescan (W1-W13); revises V4-V10
- [skills-with-a-command-are-hidden-from-the-slash-menu](decisions/skills-with-a-command-are-hidden-from-the-slash-menu.md) — A shipit skill that has a command sets user-invocable: false (1.4.4): the / menu lists the command only, Claude still loads the skill, a typed skill name is refused, and a files-only install has no typed name for those…
- [vulnerable-fixtures-keep-fixture-file-names](decisions/vulnerable-fixtures-keep-fixture-file-names.md) — Three fixtures of the vulnerability skills pin lodash 4.17.11 and minimist 1.2.0 on purpose; their npm files are named package.fixture.json and package-lock.fixture.json so GitHub does not read them as dependencies: do…

## Patterns

- [plugin-command-discovery](patterns/plugin-command-discovery.md) — Plugin slash commands live at commands/<name>.md namespaced
- [pr-review-summary-body-layout](patterns/pr-review-summary-body-layout.md) — Old summary layout; superseded by the ship-reviewed-prs rewrite *(superseded)*

## Investigations

- [live-tests-through-installed-plugins](investigations/live-tests-through-installed-plugins.md) — What ran live after the refresh: hooks, pre-approved commands, a trigger survey, and the planner and executor end to end on a real change; four defects found and fixed, what is still untested
- [obsidian-knowledge-graph-refresh-audit](investigations/obsidian-knowledge-graph-refresh-audit.md) — obsidian-knowledge-graph audit: six reviewers, three judged scenarios in a sandboxed vault, a no-skill control, three rounds and a final run
- [repo-map-evaluation](investigations/repo-map-evaluation.md) — lookup target met: mean turns and tokens lower with the map on 3 of 4 questions, higher on 1, all 16 answers correct; the map line was fixed in 2 of 2 upkeep runs, which had no control
- [ship-agent-context-refresh-audit](investigations/ship-agent-context-refresh-audit.md) — ship-agent-context audit: six reviewers, three judged scenarios (pick-up, capture, no folder), three rounds
- [ship-better-plans-design-audit](investigations/ship-better-plans-design-audit.md) — Audit found plan unbuildable as written; layout+control-flow fixes
- [ship-better-plans-refresh-audit](investigations/ship-better-plans-refresh-audit.md) — Six-persona audit plus before/after evaluation of ship-better-plans
- [ship-clean-code-refresh-audit](investigations/ship-clean-code-refresh-audit.md) — ship-clean-code audit: six reviewers, three judged scenarios, a no-skill control, three rounds
- [ship-debugged-code-refresh-audit](investigations/ship-debugged-code-refresh-audit.md) — ship-debugged-code audit: six reviewers, three judged scenarios, three fixtures, a no-skill control, three rounds
- [ship-devops-refresh-audit](investigations/ship-devops-refresh-audit.md) — ship-devops audit: six reviewers, three judged scenarios, four writing fixtures, a no-skill control, three rounds
- [ship-execute-refresh-audit](investigations/ship-execute-refresh-audit.md) — Six-persona audit, judged executions, live worktree tests
- [ship-handoff-evaluation](investigations/ship-handoff-evaluation.md) — ship-handoff passed its round trip on Fable 5.2 (41 headless runs): no mechanical failure, no judged measure under the notes skill alone, and both failures of the baseline gone; one sample for each cell, and a likely ca…
- [ship-reviewed-prs-refresh-audit](investigations/ship-reviewed-prs-refresh-audit.md) — Six-persona audit, judged reviews of seeded pull requests
- [ship-secure-code-refresh-audit](investigations/ship-secure-code-refresh-audit.md) — ship-secure-code audit: six reviewers, three judged scenarios, a no-skill control, three rounds
- [ship-tested-code-refresh-audit](investigations/ship-tested-code-refresh-audit.md) — ship-tested-code audit: six reviewers, three judged scenarios, a no-skill control, three rounds
- [ship-vuln-skills-refresh-audit](investigations/ship-vuln-skills-refresh-audit.md) — ship-vuln-scan and ship-vuln-fix audit: six reviewers each, five judged scenarios against stand-in scanners, six fixtures, a no-skill control, three rounds

## Open questions

- [skills-refresh-rulings-and-first-live-review](open-questions/skills-refresh-rulings-and-first-live-review.md) — Rulings on the refresh are in (2026-12-10); still open: the first live review by a person-opened pull request, and the interactive paths of the planner and executor nobody has driven
- [v2-release-trigger](open-questions/v2-release-trigger.md) — Still open, on hold at the user's word (2026-12-09): no v2 until they say; the one shipit plugin is 1.4.0

## Scars

- [bare-slash-command-unknown-in-action](scars/bare-slash-command-unknown-in-action.md) — Headless SDK needs /plugin:command form not bare
- [ci-mode-auto-detect-unreliable](scars/ci-mode-auto-detect-unreliable.md) — `CI=true` autodetect fails inside action; pass `--non-interactive` explicitly
- [hidden-output-blocks-debugging](scars/hidden-output-blocks-debugging.md) — show_full_output false hides Unknown-command and auth diagnostics
- [isolated-worktrees-cut-from-default-branch-tip](scars/isolated-worktrees-cut-from-default-branch-tip.md) — A worktree subagent (Workflow or Agent tool) starts at the tip of the branch origin/HEAD points at, or at HEAD with no remote; move its throwaway branch to the commit you need or the task cannot start
- [marketplace-local-path-needs-leading-slash](scars/marketplace-local-path-needs-leading-slash.md) — `plugin_marketplaces: '.'` rejected; needs `./` prefix
- [marketplace-pluginroot-silently-ignored](scars/marketplace-pluginroot-silently-ignored.md) — Claude Code installer ignores marketplace pluginRoot field
- [notes-that-quote-what-the-folder-check-rejects](scars/notes-that-quote-what-the-folder-check-rejects.md) — If a note or plan under docs/agent/ is about to quote a string the notes script rejects (a key shape, a sentence its steering patterns match), stop and name the string by the test that holds it
- [oauth-token-whitespace-silent-fail](scars/oauth-token-whitespace-silent-fail.md) — Whitespace in OAuth secret kills run silently
- [plan-reader-dropped-html-comments-from-briefings](scars/plan-reader-dropped-html-comments-from-briefings.md) — If a plan card must quote an HTML comment and the installed ship-execute is older than shipit 1.4.3, name the comment in words or point at the code that holds it: the plan reader removed every HTML comment from a briefi…
- [plugin-command-named-like-its-skill-shadows-it](scars/plugin-command-named-like-its-skill-shadows-it.md) — A command named like the plugin's skill takes the skill's slash slot; the Skill tool then says 'already loaded' and the skill text never arrives
- [plugin-manifest-rejects-skills-field](scars/plugin-manifest-rejects-skills-field.md) — plugin.json skills field rejected by installer schema
- [plugin-without-commands-runs-silently](scars/plugin-without-commands-runs-silently.md) — Skill-only plugin runs 5 min posting nothing
- [tool-policy-guard-bypassable-by-omission](scars/tool-policy-guard-bypassable-by-omission.md) — Policy check that skips on missing field is bypassable
- [two-sessions-in-one-working-tree](scars/two-sessions-in-one-working-tree.md) — If you are about to save notes or start a build in this checkout, first check the current branch, git status and .git/ship-execute/ for another session; two builds cannot share one working tree
- [unattended-review-ends-while-reviewers-run-in-background](scars/unattended-review-ends-while-reviewers-run-in-background.md) — If you are about to change how a skill that runs unattended dispatches agents, stop and check that it holds every report before its turn ends: the action ends the run at the first turn, and a review not posted by then i…
