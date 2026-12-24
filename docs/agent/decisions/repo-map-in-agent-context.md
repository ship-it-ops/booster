---
type: decision
status: active
created: 2026-12-23
updated: 2026-12-23
summary: "Where things live goes in MAP.md beside the index: one line per path, written by agents, checked against git; problems are warnings, nothing is stamped, and a session that moves files fixes those lines"
paths: [skills/ship-agent-context/*]
---

# The repo map is one curated file checked against git, and the one exception to recording only what the code cannot tell you

## Context

The notes in `docs/agent/` deliberately leave out what the code shows (C5 in [ship-agent-context-refresh](ship-agent-context-refresh.md)), so every session searched again for where things live. On 2026-12-21 the user asked for a map built by a full sweep when the folder is set up, in their words "a file that lives beside the manifest", that later sessions use instead of searching and that is "maintained by agents". The plan that builds it is [repo-map-for-agent-context](../plans/repo-map-for-agent-context.md); it was reviewed at full depth and approved on 2026-12-23.

## Decision

- **One curated file, `MAP.md` in `docs/agent/`.** Every list item is a repository path and what it is; `path#symbol` names a function or class; there are no line numbers. Agents write the words, and `skills/ship-agent-context/scripts/agent_context.py` supplies and checks the structure. The user chose this shape at the checkpoint on 2026-12-21, from three the planner laid out.
- **A named exception to C5.** The map records what the code shows, on purpose, to save the search. Where things live goes in the map as one line and never in a note; everything else about what to write is unchanged.
- **The session-start digest prints the top level, within 900 characters**, and only for paths git confirms. The user chose this at the checkpoint. The map is read with a plain read or grep and must never need the skill loaded, so its upkeep rule is written in the file's own header and in the digest.
- **Nothing is stored that the tree shows.** No stamps, dates, counters or commit ids. Freshness is the map's claims compared with git and the working tree at the moment the map is printed or checked.
- **Map problems are warnings.** `check` never fails because of the map, apart from the credential check that covers every file in the folder.
- **One upkeep command, `check MAP.md`.** It prints the map's warnings and the files the current work added, removed or renamed.
- **Who may fix a line when nobody is present.** The user's choice at approval on 2026-12-23: a session that itself adds, moves, renames or deletes files fixes the map lines for those paths in the same change. Nothing else in the map is edited without a person, and nothing at all where the digest says the session is unattended. This amends the skill's rule that unattended sessions never write, for the map only.
- **Order and version.** The user's choices at approval: this work is built before the hand-off skill plan that another session drafted from the same commit, and it ships as `shipit` 1.4.2, following the patch-only practice.

## Alternatives considered

- **A script-generated tree with extracted symbol names**: never stale and free to maintain, but it carries no meaning. It cannot say which of two places is the source of truth or where a change goes, and a name is one search away already.
- **One note per area**, as a new kind of note: reuses the existing commands, but there is no single page to read, and it brings back the split index that C4 removed.
- **A dead path as an error in `check`**: an independent challenge showed that two pull requests, each clean, could then turn the default branch red.
- **A commit id or date stored per entry**: pull requests here are squash-merged and CI checks out one commit, so a recorded commit does not survive and history is not there to compare with.
- **A separate status command**: the review found it repeated `check` and compared against the wrong commit.
- **The whole map in the digest, or in `CLAUDE.md`**: every session would pay for all of it, and this skill never edits that file.
- **No edits to the map without a person**: offered to the user at approval and not chosen, because most file moves happen in task agents, where the map would go stale.

## What would change this

- The measurement in the plan's last task shows no saving on lookups, or that agents do not fix the lines they break.
- A repository whose map outgrows one file, or whose top level does not fit the digest's budget.
- Evidence that map text steered an agent despite the filters and the branch mark. The plan's second open question, about the review job reading the digest from a pull request's own checkout, is the place to start.
- A wish to make map problems fail CI, which the plan lists as a non-goal.
