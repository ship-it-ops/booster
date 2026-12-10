---
type: open-question
status: active
created: 2026-05-25
updated: 2026-12-09
author: claude-session-2026-05-25
tags: [ship-reviewed-prs, versioning, semver]
importance: standard
opened: 2026-05-25
answer-source: maintainer
summary: "Still open, on hold at the user's word (2026-12-09): no v2 until they say; the one shipit plugin is 1.4.0"
---

# When do we release ship-reviewed-prs v2.0.0?

## Context

PR #4 (test-branch) lands a decision-matrix change that per `CONTRIBUTING.md:139` ("decision-matrix changes are MAJOR") should bump `ship-reviewed-prs` from 1.1.0 → 2.0.0. The user explicitly held the version at 1.1.0 — *"I do not want to release a v2 yet."*

This means downstream consumers (e.g. ShipIt-AI's CI pinning `ship-reviewed-prs@ship-code`) will get the new behavior silently when ship-code's main is updated, without a version signal that anything has changed.

## Tried

Captured the relaxed-matrix change as a decision with explicit `Revisit Triggers` ([relaxed-approve-decision-matrix](../decisions/relaxed-approve-decision-matrix.md)), and recorded the held-back version bump under "Consequences" of that note so it does not get forgotten.

## Who Can Answer

The repo maintainer (user). They will signal when downstream dogfooding has confirmed the new matrix is stable enough to attach the v2.0.0 label.

When the answer is "ship it": bump *both* `plugins/ship-reviewed-prs/.claude-plugin/plugin.json:version` and the `ship-reviewed-prs` entry in `.claude-plugin/marketplace.json:version` from `1.1.0` to `2.0.0` in the same commit. CI's marketplace-consistency check requires they match.

## Update 2026-10-04

The full rewrite of the skill ([ship-reviewed-prs-refresh](../decisions/ship-reviewed-prs-refresh.md)) was first set to 2.0.0. The user declined: "No v2 yet - just a minor version bump is enough." It ships as 1.4.0. The question of when to cut v2.0.0 is still open and still the maintainer's to answer.

## Update 2026-11-02

The user asked that the whole skills refresh ship as patch versions in one pull request (#9), so the rewrite is 1.3.2, not 1.4.0. Still open.

## Update 2026-12-09

The eleven `ship-*` plugins were replaced by one `shipit` plugin ([one-shipit-plugin-replaces-per-skill-plugins](../decisions/one-shipit-plugin-replaces-per-skill-plugins.md)). Offered 1.0.0, 2.0.0 and 1.4.0 for it, the user chose 1.4.0. There is no longer a `ship-reviewed-prs` plugin to bump: when the answer is "ship it", the version to change is `plugins/shipit/.claude-plugin/plugin.json` and the `shipit` entry in `.claude-plugin/marketplace.json`, together, and it would cover every skill in the plugin. Still open.

Later the same day the user said: "we will hold off on v2 for now I will let you know when it is time." Do not propose 2.0.0; wait for them to raise it.
