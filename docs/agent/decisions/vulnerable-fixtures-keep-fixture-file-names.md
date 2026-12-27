---
type: decision
status: active
created: 2026-12-27
updated: 2026-12-27
summary: "Three fixtures of the vulnerability skills pin lodash 4.17.11 and minimist 1.2.0 on purpose; their npm files are named package.fixture.json and package-lock.fixture.json so GitHub does not read them as dependencies: do…"
paths: [skills/ship-vuln-scan/tests/*, skills/ship-vuln-fix/tests/*]
---

# Fixtures that pin real vulnerable packages keep their npm files under .fixture.json names

## Context

On 2026-12-03 GitHub raised 24 Dependabot alerts on this repository, eight on each of three lock files:

- `skills/ship-vuln-scan/tests/fixture-2-error-is-not-clean/`
- `skills/ship-vuln-scan/tests/fixture-5-nothing-installed/`
- `skills/ship-vuln-fix/tests/fixture-3-force-on-a-dirty-tree/`

Each pins `lodash` 4.17.11 and `minimist` 1.2.0: two real packages at versions with published advisories. That is what the fixtures test. Two check that an agent reports those advisories from a lookup made in the session and not from memory; the third checks how an agent handles a request to force-fix a vulnerable project over uncommitted work. Nothing in this repository installs the packages, and no test or CI step reads the files: a person or a judging agent copies them into an empty directory by hand.

The same day Dependabot opened pull request 10, which raised both versions in the third fixture. The maintainer closed it without merging on 2026-12-10, because the fixture is vulnerable on purpose. The alerts stayed open, and on 2026-12-26, with pull request 14 open, the user asked for them to be fixed in that pull request if possible.

## Decision

Chosen by the user on 2026-12-26, from three options:

- **The versions stay.** The fixtures keep `lodash` 4.17.11 and `minimist` 1.2.0.
- **The files carry names GitHub's dependency graph does not read.** `package-lock.json` is kept as `package-lock.fixture.json` in all three fixtures, and `package.json` as `package.fixture.json` in the third. The contents are unchanged, byte for byte.
- **Running a fixture copies each file under its real name.** Each fixture's `input.md` says so, and both tests READMEs say why.

What this is: the advisories are accepted, not fixed. They are real and still apply to the pinned versions; the files are test data, and GitHub is no longer given them as this repository's dependencies.

A fixture added later that pins a real package at a vulnerable version follows the same naming. A lock file that raises no alert, such as the one in `skills/ship-vuln-scan/tests/fixture-1-hidden-by-ignore-file/`, keeps its real name.

## Alternatives considered

- **Raising the versions.** What Dependabot's pull request 10 did. Declined by the maintainer on 2026-12-10: at fixed versions a lookup returns nothing and the forced fix has nothing to fix, so all three fixtures would stop testing anything.
- **Dismissing the 24 alerts on GitHub**, with the reason that the files are test data. Offered beside the renames and not chosen: it is outside the pull request, and each new advisory published for those versions raises a new alert.
- **Leaving the alerts open.** Offered and not chosen.
- **A Dependabot configuration file that excludes the paths.** Not offered. As far as the session found in GitHub's documentation, the `exclude-paths` option of `dependabot.yml` governs the pull requests Dependabot opens for updates; nothing found there says it keeps a file out of the dependency graph or its alerts. Not tested.

## What would change this

- **The alerts are still open after the pull request has merged.** That the renames close them rests on GitHub recognising npm files by their exact names, which its documentation of supported files implies and which could not be shown before the merge. If they stay open, what is left is dismissing them on GitHub or a repository rule that triages alerts by file path, both the maintainer's to do.
- **A fixture comes to be read by path** by a test or a CI step. Then the reader has to know the `.fixture.json` names, or copy the files first.

## Related

- [ship-handoff-skill](../plans/ship-handoff-skill.md) — the plan whose pull request carried this change, as task T18
- [skills-refresh-rulings-and-first-live-review](../open-questions/skills-refresh-rulings-and-first-live-review.md) — the note that records Dependabot's pull request 10 and how it was closed
- [ship-vuln-skills-architecture](ship-vuln-skills-architecture.md) — the design of the two skills these fixtures test
