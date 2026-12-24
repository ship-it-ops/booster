---
type: scar
status: active
created: 2026-12-24
updated: 2026-12-24
summary: If you are about to save notes or start a build in this checkout, first check the current branch, git status and .git/ship-execute/ for another session; two builds cannot share one working tree
paths: [docs/agent/plans/*, skills/ship-execute/*]
---

# Two agent sessions sharing one checkout: one saved notes into a build the other had just started

## What happened

On 2026-12-23 two sessions had planned changes to the same skill from the same commit. While one was saving its approved plan and decision note under `docs/agent/`, the other started `ship-execute` in the same checkout: it switched to `ship/ship-handoff-skill` and committed its own plan. The first session's uncommitted files were then sitting in the other build's working tree, with an index that named notes the build's task checkouts would not have. The day before, a review had found the mirror case: the other session's uncommitted draft had made the first plan's pinned note count false. Nothing was lost. The first session committed its two notes on a branch of their own through a temporary worktree and removed its copies, and the two sessions settled the order by message and with the user.

## Tripwire

If you are about to write under `docs/agent/`, switch branches or start a build in this checkout, stop and look at `git rev-parse --abbrev-ref HEAD`, `git status --short` and the ledgers under `.git/ship-execute/`. A `ship/` branch you did not create, uncommitted notes you did not write, or a ledger for another plan with tasks pending or running means another session is using the working tree.

## Do not

Do not start a second build in the same working tree, and do not leave uncommitted notes in a tree another session is building in. Put your notes on a branch through a worktree of your own, tell the user, and let them choose the order. Two plans cut from the same commit that change the same files need one built first and the other revised against the result.
