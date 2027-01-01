---
type: open-question
status: active
created: 2026-12-02
updated: 2026-12-10
summary: "Rulings on the refresh are in (2026-12-10); still open: the first live review by a person-opened pull request, and the interactive paths of the planner and executor nobody has driven"
---

# Which revisions from the skills refresh does the maintainer accept, and did the first live review work?

## Context

Pull request #9 (the refresh of all twelve skills, as patch versions) was squash-merged into `main` on 2026-12-03 as commit `725f488`, by the maintainer's admin bypass of the review rule: the review workflow skipped itself because the pull request changed `pr-review.yml`. The hand-off that tracked the work is archived at [ship-skills-refresh-handoff](../archive/ship-skills-refresh-handoff.md); its "Open items" section has the per-skill detail and its "Facts" section the method and harness notes.

What the merge left open:

- **The first pull request opened after #9 is the first real run of `ship-reviewed-prs` against GitHub.** Watch that run of `pr-review.yml`: the result file reaching the check step, thread resolving and review dismissal with the workflow token, and the bot login match.
- **Revisions to earlier decisions the maintainer has not ruled on**, each listed under Consequences in its decision note: `ship-reviewed-prs` (beyond the two confirmed), `ship-agent-context` (hand-offs reconciled when relied on, not at every session start), `ship-devops` (a read-only command the user names is run after they are told what it contacts), the two vulnerability skills (V4 to V10 of `ship-vuln-skills-architecture`), and `obsidian-knowledge-graph` (the March 2026 vault design).
- **CodeQL (default set-up):** eleven alerts from #9, ten on fixtures that are vulnerable on purpose and one false positive on `skills/ship-better-plans/scripts/lint_plan.py`; and the language list still names `java-kotlin`, which fails now that the Java fixtures are gone. Dismissing alerts and editing the list are the maintainer's.
- **Never driven by a person:** the planner's checkpoint and approval questions, the executor's start, gate and hand-off questions, and resume from a ledger.
- Versions stay patch-only unless the maintainer says otherwise; see [v2-release-trigger](v2-release-trigger.md).

## Update 2026-12-09

- The first pull request after #9 was Dependabot's #10 (an npm bump inside the `ship-vuln-fix` fixture `fixture-3-force-on-a-dirty-tree`, opened 2026-12-03). Its `Claude Code Review` check failed without testing the skill: the review action refused the bot actor ("Workflow initiated by non-human actor: dependabot ... Add bot to allowed_bots"), Dependabot runs get no Anthropic secrets, and the check step then failed on "no result file". Whether the review workflow should skip bot pull requests, and whether #10 should be closed because that fixture is vulnerable on purpose, are the maintainer's to decide.
- The consolidation into one `shipit` plugin ([one-shipit-plugin-replaces-per-skill-plugins](../decisions/one-shipit-plugin-replaces-per-skill-plugins.md)) changes `.github/workflows/pr-review.yml`, so the pull request that carries it will get the skip notice again, not a review. The first live review is still to come: the first pull request opened by a person after that one merges.
- Done the same day at the user's request: pull request #10 was closed, and `pr-review.yml` now skips pull requests opened by a bot.
- CodeQL: the default set-up's language list no longer names `java-kotlin` (GitHub re-detected the languages on 2026-12-03; checked through the API on 2026-12-09), so that analysis failure is gone. The eleven alerts were still open. No CodeQL configuration file was added: as far as this session knows the default set-up does not read one, so excluding the fixture paths means either dismissing the alerts or moving to the advanced set-up. Not verified against GitHub's documentation.
- The skill names in this note are still current: each skill kept its `ship-` name and is invoked as `/shipit:ship-<x>`. Since `shipit` 1.4.4 (2026-12-31) the five that have a command are reached through it and are not typed by name ([skills-with-a-command-are-hidden-from-the-slash-menu](../decisions/skills-with-a-command-are-hidden-from-the-slash-menu.md)).

## Update 2026-12-10

- **The revisions have been ruled on.** The maintainer went through all of them on 2026-12-09 and 2026-12-10; each decision note now has a "maintainer's rulings" section. Three were changed and built: a table of lenses in the review and settings as flags ([ship-reviewed-prs-refresh](../decisions/ship-reviewed-prs-refresh.md)), read-only scanner commands pre-approved ([ship-vuln-skills-refresh](../decisions/ship-vuln-skills-refresh.md)), and standing rules that grant permission ([ship-agent-context-refresh](../decisions/ship-agent-context-refresh.md)). The removals from `clean-code`, `tested-code` and `secure-code` were confirmed the same day, so no ruling is outstanding.
- **CodeQL:** the eleven alerts were dismissed on 2026-12-09 with the maintainer's go-ahead (ten as "used in tests", one as "false positive"). The fixture files move in the consolidation, so new alerts on the new paths are likely after it merges.
- Still open here: the first live review by a person-opened pull request, and the planner's and executor's interactive questions, which nobody has driven.

## Tried

Everything an unattended run can exercise; see [live-tests-through-installed-plugins](../investigations/live-tests-through-installed-plugins.md).

## Who Can Answer

The maintainer, for the rulings and the CodeQL settings. The first live review answers itself when the next pull request runs.
