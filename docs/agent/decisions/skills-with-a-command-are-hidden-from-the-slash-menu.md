---
type: decision
status: active
created: 2026-12-31
updated: 2026-12-31
summary: "A shipit skill that has a command sets user-invocable: false (1.4.4): the / menu lists the command only, Claude still loads the skill, a typed skill name is refused, and a files-only install has no typed name for those…"
paths: [skills/*/SKILL.md, plugins/shipit/commands/*]
---

# A shipit skill that has a command is hidden from the slash menu

## Context

In the interactive `/` menu, five `shipit` skills appeared twice: once as the command that loads them and once under the skill's own name (`/shipit:handoff` beside `/shipit:ship-handoff`). The maintainer noticed it on 2026-12-31 ("why are there 2 handoff skills that show up?") and asked for "a single slash command for each", unless that would cause flakiness.

Claude Code lists every plugin skill in the menu unless its frontmatter sets `user-invocable: false`. The commands exist because a headless prompt once resolved only to commands ([plugin-without-commands-runs-silently](../scars/plugin-without-commands-runs-silently.md)), and because they carry the argument rules: `ultra`, `solo`, the `notes` subcommands, the review flags.

## Decision

The maintainer chose this on 2026-12-31, after the tests below: "Okay lets do that then".

- `ship-agent-context`, `ship-better-plans`, `ship-execute`, `ship-handoff` and `ship-reviewed-prs` set `user-invocable: false`. The menu lists the six commands and the seven skills that have no command: 13 entries where there were 18.
- `ship-handoff` keeps two commands, `/shipit:handoff` and `/shipit:pickup`. They are two jobs, and a hand-off prints a `/shipit:pickup` line to paste.
- It ships as `shipit` 1.4.4, a patch, in line with the patch-only practice.

Decided by the agent while doing it, not confirmed by the maintainer:

- The line sits directly under `name:` in each `SKILL.md`.
- `skills/ship-handoff/SKILL.md` lost three words elsewhere ("that" twice, "the" once) to stay under the 12,000 bytes its plan set. It is 11,996 bytes.
- `CONTRIBUTING.md` states the convention for a later skill that gets a command. The validator does not enforce it.

## What the tests showed

Run on 2026-12-31 with Claude Code 2.1.358 unless said otherwise: the plugin loaded from disk with `--plugin-dir`, the user's settings left out, only the Skill tool pre-approved, each run in its own copy of a two-file fixture repository. About 140 headless sessions, about 11 dollars.

- **The menu itself**, read off an emulated terminal with nothing submitted: the five skill entries are gone under every filter tried, and the six commands and the seven other skills remain. The `slash_commands` list in a session's `init` event shows the same.
- **The model's prompt is unchanged.** The same question was 24,226 input tokens with and without the line, and the second run was read entirely from the first run's prompt cache, which needs identical text. So what makes a skill load from a plain request does not move. The `skills` list in the `init` event does drop the five; that list is not what the model reads.
- **Loading**, counted as a Skill call followed by the skill's text. With the line, the six commands loaded their skill in 37 of 37 runs (Sonnet 18, Haiku 6, Fable 6, and 7 on Claude Code 2.1.345, the version the review workflow installed on 2026-12-27), and four plain requests loaded the right skill in 22 of 22. Without the line, on Sonnet: 18 of 18 and 12 of 12. A subagent loaded a hidden skill in 2 of 2. On this branch itself: 6 of 6 and 4 of 4.
- **A typed hidden name** (`/shipit:ship-execute`) is answered without a model call: the harness says the skill can only be invoked by Claude and not directly by users, and names the skill.
- **An installed copy**, from a scratch marketplace installed into a throwaway configuration directory, lists the same commands and gives the same answer to a typed name. A model run through it was not possible: that directory has no login.
- **A plain request sometimes loads the command first and the skill second**: 4 of 12 Sonnet runs without the line, 3 of 12 with it. It costs one turn and the skill still loads.

## Alternatives considered

- **Leave both entries.** Turned down by the maintainer: the pair reads as two skills.
- **Remove the commands and keep the skills.** A typed skill name does load its skill headless now (5 of 5), so the first reason for commands has gone. Rejected all the same: the entries would be the long `ship-` names the maintainer kept on 2026-12-10 ([one-shipit-plugin-replaces-per-skill-plugins](one-shipit-plugin-replaces-per-skill-plugins.md)), `handoff` and `pickup` would become one entry, the argument rules in the command files would have to move into the skills, and every consumer's `/shipit:review-pr` prompt would break.
- **Also hide the commands from the model**, with `disable-model-invocation: true` on the six command files. It passed 18 of 18, removed the detour through a command (0 of 12) and took 332 tokens out of each session. Not done: it is a second change, and whether a plugin's command files honour that key is not documented. The maintainer was told it is there for later.
- **One command for `ship-handoff`**, with the pick-up as an argument. Not done: they are different jobs, and the pasted line names `/shipit:pickup`.
- **Hide the skills only in the plugin's copy.** Not possible while the plugin's `SKILL.md` is a symlink to the file under `skills/`.

## What it costs

- **A files-only install loses the typed name for the five.** `npx skills add` brings no commands, and `/ship-better-plans` typed there gets the same refusal (checked on a project-level copy). Asking in words still loads the skill (checked, 1 of 1). The README's note on those installs says so. This was found while building, after the maintainer's yes, and was reported to them with the branch, before anything was pushed.
- Anyone who typed `/shipit:ship-execute` and the like now uses the command.

## Not tested

- The GitHub Action, which installs the plugin through the marketplace and runs through the SDK. The pull request that carries this change is reviewed by its own copy of the plugin, so that run is the test. A review has to be posted for it to count: the job is green when nothing is.
- A model run through a marketplace-installed copy.
- Cursor, where `SKILL.md` is copied in as a rules file.
- Each cell is one to three samples.

## What would change this

- Claude Code changes what `user-invocable: false` does, or stops listing a hidden skill to the model. The commands would then fail to load their skills. One headless run of a command shows it: after the Skill call the transcript has "Base directory for this skill".
- Files-only installs of the five turn out to matter more than the plugin's menu.
- A way appears to hide a skill for one plugin only, or to give a skill a short alias. The commands and the flag could then both go.

## Related

- [plugin-command-discovery](../patterns/plugin-command-discovery.md): how a plugin's commands are named and resolved.
- [plugin-command-named-like-its-skill-shadows-it](../scars/plugin-command-named-like-its-skill-shadows-it.md): why a command never shares a skill's name.
- [live-tests-through-installed-plugins](../investigations/live-tests-through-installed-plugins.md): the headless method these runs reuse.
