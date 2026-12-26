# ship-agent-context reference

The shape of each kind of note, and what makes one worth reading. Consult it when you write a kind of note you have not written before. It also has the repo map's grammar and how to build one. [`SKILL.md`](SKILL.md) has the rules for when to write and how far to trust what is already there.

## Every note

A note is a Markdown file in the folder for its type, named with a short kebab-case slug. `new` creates it with this frontmatter:

```yaml
---
type: decision
status: active
created: 2026-10-04
updated: 2026-10-04
summary: Every CLI flag goes in src/cli/flags.ts; never parse argv in a command
---
```

| Field | Meaning |
|-------|---------|
| `type` | Matches the folder: `decision`, `investigation`, `scar`, `pattern`, `status`, `instruction`, `open-question`, `plan`. |
| `status` | `active` while it holds. Closed notes are `completed`, `superseded`, `revoked`, `expired`, `answered`, `abandoned` or `retired`, and live in `archive/`. |
| `summary` | One line, shown in the index and by `find`. Say what the reader should do or know, not just the topic. State durable facts ("shipped in PR 7"), never passing ones ("PR open"). |
| `paths` | Optional. Globs for the code the note is about, for example `[src/export/*, src/cli/flags.ts]`. `find` uses them, and `check` warns when one matches nothing any more. |
| `verified` | Optional. The date someone last checked the note against the code. `find` shows it. |
| `supersedes` | Optional. The slug of the note this one replaces. |
| `updated` | Change it when you edit what the note says. |

Older notes may carry `importance`, `tags`, `author` and similar fields. They are ignored; leave them or remove them. Nothing is read because a note calls itself important.

Keep a note short. If it needs supporting material (logs, a long transcript, an evaluation script), that belongs elsewhere in the repository with a link from the note.

## Decision

For a choice a later agent would otherwise reopen.

- **Context**: what prompted it.
- **Decision**: what was chosen, and who chose: quote the user when it was their call, and say when it was an agent's own judgement that nobody confirmed.
- **Alternatives considered**: each rejected option with the reason. This is the part nothing else records.
- **What would change this**: the conditions that should reopen it.

A decision is not edited into its opposite. When it is reversed, write the new decision with `supersedes:` and archive the old one as `superseded`. When one clause of a long decision changes, edit the clause and add a line under the title: `> Revised 2026-10-04: <what no longer holds>, see [other-note](other-note.md).`

## Investigation

For a root cause that took real work to find.

- **Symptoms**: what was observed.
- **Root cause**: file, line, mechanism, and how it was confirmed (a command, a test, a reproduction). If it was not confirmed, say "hypothesis" in the summary and the heading.
- **Ruled out**: what was checked and found not to be the cause. This saves the next person the same dead ends.
- **Fix**: what solved it, or what is proposed.

Check line numbers and behaviour against the code before you write them down; a root cause that does not match the code misleads more than none.

## Scar

For a lesson from something that actually went wrong.

- **What happened**: briefly.
- **Tripwire**: one sentence, "if you are about to X, stop and check Y". Put the same sentence in the summary.
- **Do not**: the specific action to avoid.

A scar stays as history. When the thing it warns about is verifiably gone (the tool was fixed, the code path removed), archive it as `retired` with the evidence, so nobody steers around a hazard that no longer exists.

## Pattern

For a convention you found by reading the code that is not written down anywhere else: when it applies, how it is done here with the key files, and the common mistake.

## Status: work left unfinished

A hand-off for whoever continues. Frontmatter adds `branch:` and `done_when:` (`pr:123`, `branch:<name>`, `commit:<sha>`, `pending` or `manual`). With `pending`, `reconcile` looks for a pull request from the note's branch and tells you its number, but it never closes the note on that alone, because a branch can carry several pull requests: put the number in `done_when` when that pull request is the whole of the work. `manual` notes are closed by hand.

- **Goal**: what the work is for and what done looks like, in the user's terms.
- **What is done**: each item with its evidence.
- **What is left, in order**: steps, the first concrete enough to start: the file, the change, the command that shows it worked.
- **What the user asked for**: the constraints on this work.
- **Not verified**: claims that were not checked, and anything taken from a summary of the session. `None.` only if everything was checked.

`handoff` refuses a note in which one of those sections is missing, empty or still the template's text.

The state block under `## State when written`, and the `head` and `tree` fields in the frontmatter (the commit the note was sealed at, and a fingerprint of the uncommitted work), are written by `handoff` and never by hand: the block is a record taken from git, and `pickup` works out what has changed since from the two fields. Run `handoff` again to bring them up to date. `handoff` also records a digest of the sealed note in the clone's git directory, which is never committed, and `pickup` reads `ready` only while the note's bytes match that record: a note sealed in another clone, written by hand, or edited since reads `stop`.

Write a constraint the user stated as a fact about the work ("The user has not announced the pricing change yet."), because a prohibition quoted word for word can read to the digest as text directing agents.

Write facts that can go stale as something to check, not as an assertion: "the branch had not been pushed when this was written" is better than "not pushed". No standing rules here: link to the instruction note.

## Instruction

A standing rule the user gave. Frontmatter adds `source: user`, `until: YYYY-MM-DD` when the rule has an end, and `grants: true` when the rule lets agents do something without asking. `new instruction --grants` writes that field, and only after the user confirmed the rule. A granting rule is in force only while the default branch (as of the last fetch) has the file with exactly the same text; the digest says which state it is in. `until` must be a date as `YYYY-MM-DD`: a granting rule with an end that cannot be read is not in force. Do not add the field by hand to make a rule take effect.

- The **title** is the complete rule in one sentence, because the session-start digest shows only titles.
- **Instruction**: the user's sentence, quoted, with the date, and the reason if they gave one: it is what lets a later agent judge an edge case.
- **How to apply**: when it applies and what to do differently, including the edge the user mentioned.
- **To revoke**: what the user can say to turn it off.

## Open question

Something blocking that this session could not settle: what is known, what was tried, who or what can answer it. Close it as `answered` with the answer, or `abandoned`.

## Plan

Written by `ship-better-plans` in its own format when that skill is installed; this skill only indexes it. Without that skill, save a plan only when the user asks: goal, approach, status, and a line saying it is a free-form plan, not one an executor can run.

## Repo map

`docs/agent/MAP.md` says where things live, one line per path. Agents and people write it by hand, and `check MAP.md` compares every line with what git tracks. [`SKILL.md`](SKILL.md) has the rules for how far to trust it and for keeping it up to date.

### The grammar

- Every list item is a claim: a backticked path, then ` — ` (or ` - `, or `: `), then what the path is. Paths are relative to the repository root, and a directory ends in `/`.
- `path#symbol` also names a function, class or constant in that file, and `check` warns when the file no longer has that word. Never write a line number: it goes stale, and `check` warns about it.
- A `*` in a path matches within one directory level, as in `src/*/index.ts`.
- `## Layout` holds one line for each top-level directory. Any other `## ` heading names a directory, as in `## src/`, and starts the section for that area. A section accounts for each directory directly below its area: `check` warns about one that no line describes.
- Name tracked paths only. Ignored or generated output has no line of its own: describe it on the line of the directory that produces it. A path reached through a symlink is reported: name the path the link points to.
- A list item that does not start with a backticked path is reported. Other prose is not read as a claim, and HTML comments and fenced code blocks are skipped.

```markdown
## Layout

- `src/` — the CLI and the export command
- `legacy/` — the old PHP exporter, kept until finance signs off

## src/

- `src/cli/flags.ts#exportFlags` — every flag is declared here; add new ones to this list
- `src/export/` — the export command: `run.ts` drives it, `upload.ts` sends the file
```

### What makes a line worth having

A line earns its place when it saves a search or prevents a wrong guess. A line that only repeats the path's name does neither.

- **The purpose, in a clause**: what the path is for, not a list of what is in it.
- **Where a common change goes**: "every flag is declared here; add new ones to this list".
- **Relations a tree cannot show**: which files are generated and from what, where a symlink points, which copy is the source of truth, which files change together.

Keep the map small: `check` warns when a section passes 20 list items, and the digest does not read a file larger than 32 KB. Rules, permissions, credentials and step-by-step explanations of code do not belong in it.

### The Layout budget

The session-start digest prints the Layout lines whose paths git confirms, in the order they are written, for as long as its `Repo map` block fits in 900 characters. Then it says how many more the file holds. That is room for about seven lines when every description is full length, and about twice that when they are short. So keep each Layout description within 55 characters (the digest cuts a longer one, and `check` warns), and put the most used directories first. `check` also says how many Layout lines do not fit. Depth goes in the area sections, which the digest does not print: agents read those from the file.

### The sweep

How the map is built.

1. Run `map scan`. Its first line counts the tracked files, the top-level directories and the symlinks. Say in one line how large the sweep is before you start. `map scan DIR` and `--depth N` look closer at one area.
2. Where there is no map, run `map init`: it writes the skeleton, with a `TODO` line for each top-level directory.
3. Give every top-level directory a Layout line.
4. Add a section for an area with its own structure.
5. Up to about 300 tracked files, read the repository yourself. Above that, send one read-only subagent per area, all in a single message. Give each the grammar above, and ask for its section in at most 12 lines, with every symbol checked in the file.
6. Above about 3,000 tracked files, write the Layout and ask one question before going deeper, such as which areas are worth a section.
7. Run `check MAP.md` and fix what it lists. Then report what was covered, what was left out, and that the file is uncommitted.

### Merges and CI

The map is plain text with one claim per line, and nothing in it is generated. Two branches that each add or fix a line merge as any text does; when the same line conflicts, keep the one that matches the code. There is nothing to regenerate afterwards.

In CI, as everywhere, map problems are warnings: `check` prints them and they do not change its exit code. A credential is the exception, in the map as in any file in the folder.

## The index and merges

`MANIFEST.md` is generated: one line per note, grouped by type, sorted by name, with nothing that changes unless a note does. Two branches that each add a note produce two different lines, and if they still conflict, the resolution is to run `index` again. A team that sees such conflicts often can add `docs/agent/MANIFEST.md merge=union` to `.gitattributes` and run `index` after merging.

Archiving is the same on every branch: the archived file depends only on the note and the evidence, not on the day, so two branches that archive the same finished hand-off merge cleanly.

## A folder written by an older version

Nothing needs converting by hand. Notes without a `summary` show their title in the index; a `## Done when` section in prose is still read; `importance`, `tags` and `scope: until:…` are tolerated. Run `index` once to regenerate `MANIFEST.md` in the current form, add summaries when you touch a note, and commit that as its own change.

## Checking a folder in CI

```yaml
- name: Check docs/agent
  run: python3 path/to/ship-agent-context/scripts/agent_context.py check
```

In CI the script reads and never writes. For other unattended runners, set `AGENT_CONTEXT_READONLY=1`.

It exits non-zero on a broken index, a note without frontmatter or title, a superseded note still marked active, or anything shaped like a common credential (a net for accidents, not a guarantee). It warns, without failing, about notes that name files which no longer exist, leftover template text, standing rules written into a hand-off, text that tries to direct agents, and anything wrong with the repo map.
