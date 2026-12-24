---
type: scar
status: active
created: 2026-12-24
updated: 2026-12-24
summary: If a note or plan under docs/agent/ is about to quote a string the notes script rejects (a key shape, a sentence its steering patterns match), stop and name the string by the test that holds it
paths: [docs/agent/plans/*, skills/ship-agent-context/scripts/agent_context.py]
---

# A note or plan that quotes a credential-shaped test string or a steering sentence fails check for the whole folder

## What happened

The plan for the repo map quoted, in its acceptance criteria, the fixture key and two sentences that its new tests would feed to the notes script. A plan is a note. Saved under `docs/agent/plans/`, it would have made `check` report the key as a credential, which is an error, so every `check` in the repository and in CI would have exited 1, and the digest would have printed a WARNING about the plan to every session. The full review caught it on 2026-12-22, before the plan was saved; four reviewers raised it independently.

## Tripwire

If you are about to write, into any file under `docs/agent/`, a string that `SECRET`, `STEERING` or `BLATANT` in `skills/ship-agent-context/scripts/agent_context.py` would match (typical when planning or recording tests of those patterns), stop and name the string by where it already lives: the constants `KEY`, `STEERS` and `ADDRESSED` on the `Map` class in `skills/ship-agent-context/tests/test_agent_context.py`.

## Do not

Do not paste such a string into a plan, a decision or an investigation, and do not paraphrase a steering sentence closely, because a paraphrase can match too. Before saving a plan that discusses these checks, run the script's four patterns over its text; after saving, run `check` and `digest` and confirm there is no error and no WARNING that names the plan.
