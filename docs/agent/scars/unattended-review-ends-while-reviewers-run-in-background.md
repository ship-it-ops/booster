---
type: scar
status: active
created: 2027-01-01
updated: 2027-01-01
summary: "If you are about to change how a skill that runs unattended dispatches agents, stop and check that it holds every report before its turn ends: the action ends the run at the first turn, and a review not posted by then i…"
paths: [skills/ship-reviewed-prs/SKILL.md, skills/ship-reviewed-prs/examples/pr-review.yml]
---

# An unattended review that ends its turn while a reviewer runs in the background posts nothing

## What happened

On 2026-12-31 and again on 2027-01-01, the review job of a consuming repository ran `/shipit:review-pr <n> --non-interactive` on a pull request that `context` called large (25 files, 1,237 changed lines, access rules among them) and posted nothing either time. The setup was `anthropics/claude-code-action@v1`, Claude Code 2.1.345 and `claude-opus-4-8`. Both sessions ended with `terminal_reason: completed` and no permission denials, and their last message said they were waiting:

> I've dispatched three independent reviewers [...] Waiting on the reviewers before finalizing the review.

The Agent calls carried no `run_in_background`, and each answered "Async agent launched successfully ... You will be notified automatically when it completes." The session ended its turn 18 seconds after the launch. The action's step ended with it, the reviewers were cut off, and "Check that a review was posted" failed the job for a missing result file. The two reviews before these, of small changes on the same version, dispatched no agents and posted normally.

Established afterwards, in sandbox runs of this skill on Claude Code 2.1.345 with `claude-opus-4-8`, a stand-in script that posts nowhere, and every Agent launch forced into the background:

- A background agent's report does reach a session that is still in its turn, between two tool calls.
- With the wording as it was, 1 of 3 runs ended its first turn before posting when the agent took minutes ("I'm holding off on posting until the independent verification of the must-fix returns. Standing by for that result."). With an agent that reported within seconds, 0 of 3 did.
- With step 3's rule "Have every report in hand before you go on", 4 of 4 runs asked for the foreground, stayed in the turn after the launch notice, and posted.
- `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` made a launch that asked for the background run in the foreground. That was one run under `claude -p`; it has not been tried inside the action.

Not established: why the action's session launched in the background while plain `claude -p` sessions of the same version asked for the foreground unprompted, and whether a later Claude Code keeps the action's run open. The changelog, as read on 2027-01-01, lists fixes in 2.1.348 to 2.1.354 for `claude -p` exiting before a background subagent reported back.

## Tripwire

If you are about to change how this skill, or any skill that runs unattended, dispatches agents, stop and check that an unattended run holds every report before its turn ends. A job that posts nothing, ends normally with no permission denials, and whose last message says it is waiting for an agent is this.

## Do not

Do not tell an unattended run to wait for a notification, and do not rely on the harness to keep a headless run open for background agents. Do not take `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS` out of the example workflow without replacing what it guards.
