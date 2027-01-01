---
type: decision
status: active
created: 2026-12-09
updated: 2026-12-10
summary: All engineering skills ship in plugins/shipit (1.4.0) as /shipit:ship-<skill>; skill names and skills/ folders are unchanged; consumer-facing file names and review markers keep their names
paths: [plugins/shipit/*, .claude-plugin/marketplace.json, scripts/validate-skills.py, skills/*/SKILL.md]
---

# One shipit plugin replaces the eleven per-skill plugins; skills keep their ship- names

> Revised 2026-12-31: the names stand, but since `shipit` 1.4.4 the five skills that have a command (`ship-agent-context`, `ship-better-plans`, `ship-execute`, `ship-handoff`, `ship-reviewed-prs`) are hidden from the `/` menu and reached through the command; a typed `/shipit:ship-execute` is refused. The other seven are typed as before ([skills-with-a-command-are-hidden-from-the-slash-menu](skills-with-a-command-are-hidden-from-the-slash-menu.md)).

## Context

Claude Code addresses a plugin skill as `/<plugin>:<skill>`, and the prefix is always the `name` in the plugin's `plugin.json`. Each `ship-*` skill had its own plugin with the same name, so every skill was typed twice (`/ship-clean-code:ship-clean-code`). The maintainer asked on 2026-12-09 why, and then: "lets go ahead and consolidate into 1 plugin then and we will make the updates across all the repos that use it afterwards."

Checked against the Claude Code documentation the same day (skills and plugins-reference pages): there is no alias, no `plugin.json` setting and no marketplace field that drops or shortens the prefix; `name:` in a plugin's `SKILL.md` only sets the part after the colon. The bare `/<skill>` form is documented for a plugin skill that sets `name:` "unless another command already uses that name", and a headless run on 2026-10-22 reached `ship-execute` that way, but it is not something a CI prompt can rely on (see [bare-slash-command-unknown-in-action](../scars/bare-slash-command-unknown-in-action.md)).

## Decision

The maintainer chose each of these on 2026-12-09:

- **One plugin, named `shipit`.** `ship` was offered and turned down: Claude Code has a built-in `/ship` command that would sit beside it.
- **Skills keep their `ship-` names**, in the plugin and in `skills/`: `ship-agent-context`, `ship-better-plans`, `ship-execute`, `ship-clean-code`, `ship-tested-code`, `ship-debugged-code`, `ship-secure-code`, `ship-devops`, `ship-reviewed-prs`, `ship-vuln-scan`, `ship-vuln-fix`. So `/shipit:ship-clean-code`. On 2026-12-09 the maintainer first chose to drop the prefix (`/shipit:clean-code`), and the change was built that way; on 2026-12-10, before anything was merged, they reversed it: "I changed my mind on the naming!!!! I want to keep the ship prefix for the skill names". The folders, the `name:` of each skill and the way skills refer to each other are therefore as they were on `main`.
- **`obsidian-knowledge-graph` stays its own plugin.** It is not part of the family and has its own session-start hook.
- **The plugin starts at 1.4.0**, one minor above the highest version it replaces (`ship-reviewed-prs` 1.3.2). Not 2.0.0.

Decided by the agent while doing it, not confirmed by the maintainer:

- The old plugins are removed outright, with no stub plugins left behind. The maintainer said the consuming repositories will be updated afterwards.
- Commands: `/shipit:plan` (was `ship-plan`), `/shipit:build`, `/shipit:review-pr`, `/shipit:notes`.
- Skill text refers to a sibling by its plain name, `ship-<skill>`, as before; the two places that explain how a plugin's skills are listed give `shipit:ship-clean-code` as the example.
- Marketplace `metadata.version` moves from 1.3.3 to 1.4.0.
- `skills/` stays the source of truth and `plugins/shipit/skills/<skill>/` holds per-entry symlinks, as before. With one plugin the split could be flattened; that was left for a separate change.

## What keeps its old name, and why

These are read from or written to other repositories, or identify state that already exists, so renaming them would break things silently:

- `.claude/ship-reviewed-prs.json`, the team settings file read from a pull request's base branch.
- The review markers `<!-- ship-reviewed-prs:review ... -->` and `<!-- ship-reviewed-prs:finding -->`, and the lines "Posted by ship-reviewed-prs" and "Resolved by ship-reviewed-prs": `review_pr.py` recognises its own earlier reviews and threads by them.
- The run ledger directory `<git-common-dir>/ship-execute/` and the `ship/<plan>` execution branches.
- The header line of a generated `docs/agent/MANIFEST.md`. `check` compares the whole file, so a new header would fail the check in every repository until its index was rebuilt.
- The legacy override file names the skills still detect and report (`.claude/ship-*-overrides.md`, `ship-vuln-scan.overrides.md`).
- The Workflow names `ship-better-plans-audit` and `ship-execute-wave`.

In `review_pr.py` the pattern that marks a pull request as changing the reviewer is `*reviewed-prs*`, widened from `*ship-reviewed-prs*` while the prefix was dropped and left that way: it still matches `skills/ship-reviewed-prs/` and the settings file, and is only broader than it needs to be. `plugins/shipit/*` was added beside it.

## Alternatives Considered

- **Rely on the bare `/ship-clean-code` form.** Needs no change, but it is not the documented form for a plugin skill without caveats and does not work in a headless prompt.
- **Keep eleven plugins and shorten each skill's `name:`** (`/ship-clean-code:review`). Less disruptive, still two names to remember for each skill.
- **One plugin with the prefix dropped from the skills** (`/shipit:clean-code`). Chosen first, built, then reversed by the maintainer before merge (see Decision). The rename touched every cross-reference between skills; keeping the names leaves the skills' own text almost as it was.

## Consequences

- **Breaking for every consumer.** `ship-<skill>@booster` no longer exists; installs become `shipit@booster`, and a workflow that runs the reviewer needs `plugins: 'shipit@booster'` and `prompt: '/shipit:review-pr <number> --non-interactive'`. The repositories that use these plugins had not been updated when this was written.
- Installing `shipit` brings every skill and the `docs/agent/` session-start hook. The hook prints nothing where there is no `docs/agent/`.
- Skills can no longer be versioned or installed one at a time through the marketplace. A manual install of one skill still works (`npx skills add ship-it-ops/booster --skill ship-clean-code`).
- A command and a skill of the plugin share one namespace, so the shadowing in [plugin-command-named-like-its-skill-shadows-it](../scars/plugin-command-named-like-its-skill-shadows-it.md) can now happen between any command and any skill. `scripts/validate-skills.py` rejects it.
- Notes written before 2026-12-09 use the old names in their text. Their `paths` and links were repointed; their wording was left as written. Old name to new: `ship-<x>` the plugin is `shipit`; `ship-<x>` the skill is still `ship-<x>`, invoked as `/shipit:ship-<x>`; `skills/ship-<x>/` is unchanged; `plugins/ship-<x>/` is `plugins/shipit/`. Notes written on 2026-12-09 and 2026-12-10 while the prefix was dropped were corrected to the final names.
- Tested: the validator, the link check, markdown lint and the seven unit-test suites pass at the final state (2026-12-10), and a headless `claude -p --plugin-dir plugins` session run after the naming reversal registered all eleven skills as `shipit:ship-<name>` and the four commands, with the hook's digest arriving. Tested only before the reversal, on 2026-12-09, while the skills had short names: an install from the marketplace into a throwaway configuration directory, and headless runs of `/shipit:notes`, `/shipit:build`, `/shipit:plan` and a direct skill call. Not tested at all: the review workflow, and the scanners other than npm and pnpm against the real tools.

## Revisit Triggers

- Claude Code adds a supported alias or a way to expose a plugin skill without the prefix.
- A skill needs its own release cadence or should not be installed with the rest.

## Related

- [plugin-name-matches-source-dir](plugin-name-matches-source-dir.md): still holds; `shipit` is both the directory and the manifest name.
- [plugin-command-discovery](../patterns/plugin-command-discovery.md)
- [v2-release-trigger](../open-questions/v2-release-trigger.md)
