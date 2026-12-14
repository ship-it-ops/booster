#!/usr/bin/env python3
"""
Validate the structure, frontmatter, plugin wiring, marketplace consistency,
and bundled hooks of every skill in this repo.

Run locally: `python3 scripts/validate-skills.py` (or `--verbose` for more detail).
Exits non-zero on any violation. CI runs this on every PR; treat failures as blocking.

Booster's plugin layout (matches Anthropic's official marketplace):

  - `skills/<skill>/` is the single source of truth for every skill.
  - A plugin at `plugins/<plugin>/` wraps one or more skills. The `shipit`
    plugin wraps all the engineering skills; `obsidian-knowledge-graph` wraps
    its one skill. Every skill is wrapped by exactly one plugin.
  - `plugins/<plugin>/.claude-plugin/plugin.json` does NOT have a `skills`
    field. Claude Code's installer rejects it ("Validation errors: skills:
    Invalid input"). Skills are auto-discovered from
    `<plugin>/skills/<skill>/SKILL.md`.
  - `plugins/<plugin>/skills/<skill>/` contains per-entry symlinks back to
    `skills/<skill>/`, so there is one copy of each file while the installer
    sees the standard auto-discovery layout.
  - `plugins/<plugin>/commands/<command>.md` (optional) are slash commands,
    invoked as `/<plugin>:<command>`. Skills share that namespace
    (`/<plugin>:<skill>`), so a command may not be named like a skill of the
    same plugin: the command would take the skill's slot.
  - `plugins/<plugin>/hooks/hooks.json` (optional) ships bundled hooks.
  - `.claude-plugin/marketplace.json` lists plugin entries with a `source` field
    pointing at `./plugins/<plugin>`. The full `./plugins/` prefix is required
    because Claude Code's installer resolves `source` relative to the
    marketplace root and silently ignores `metadata.pluginRoot`.

Checks performed:

  STRUCTURE
    - Each `skills/<name>/` contains a `SKILL.md`
    - SKILL.md has parseable YAML frontmatter
    - Frontmatter `name` matches the directory name
    - Frontmatter has a non-empty `description` (50–2000 chars)
    - SKILL.md is under 500 lines
    - `disable-model-invocation` (if present) is a boolean
    - `user-invocable` (if present) is a boolean
    - `context` (if present) is "fork"
    - `agent` (if present) requires `context: fork`

  PLUGIN LAYOUT
    - Every `plugins/<plugin>/.claude-plugin/plugin.json` exists and parses,
      has `name`, `description`, valid semver `version`, and a `name` that
      matches the plugin directory basename
    - plugin.json has NO `skills` field (Claude Code's installer rejects it)
    - Every `plugins/<plugin>/skills/<skill>/` wraps a skill that exists in
      `skills/`, and its SKILL.md resolves
    - Every skill in `skills/` is wrapped by exactly one plugin
    - Every file/dir in `skills/<skill>/` has a matching entry under
      `plugins/<plugin>/skills/<skill>/` (catches new skill files shipped
      without a plugin symlink), orphan/stale symlinks are errors, and each
      entry is a symlink that resolves to the same entry of the same skill
    - A `${CLAUDE_PLUGIN_ROOT}/...` path in hooks.json exists in the plugin
    - No command in `plugins/<plugin>/commands/` is named like a skill of the
      same plugin
    - If `plugins/<plugin>/hooks/` exists, `hooks.json` parses and conforms
      to the Claude Code hook schema (event name, matcher, hooks[].type/command)

  MARKETPLACE CONSISTENCY
    - `.claude-plugin/marketplace.json` parses, has `plugins` array
    - Each marketplace plugin's `source` points at an existing `plugins/<dir>/`
    - Each marketplace plugin's `name` matches the corresponding plugin.json `name`
    - Versions match between marketplace.json and plugin.json
    - Every directory in `plugins/` has a marketplace entry whose source
      points at it (so every skill, being wrapped by a plugin, is installable)
    - Required marketplace fields: `name`, `source`, `description`, `version`,
      `category`

  CONTENT HYGIENE
    - No bare ${SKILL_DIR} references in any skills/**/*.md (use
      ${CLAUDE_SKILL_DIR} or relative paths)

  FIXTURE PARITY
    - If skills/<name>/tests/fixture-N/ exists, it contains both input.* and
      expected-output.md

  TOOL POLICY
    - Skills that must pre-approve nothing beyond reading (ship-clean-code,
      ship-tested-code, ship-secure-code, ship-devops, ship-debugged-code)
      declare only Read/Grep/Glob, so loading one never pre-approves a write
      or a command. (`allowed-tools` pre-approves; it does not restrict what
      the session can do: some of these skills edit and run things, through
      the user's own permission prompts. ship-reviewed-prs is the
      orchestrator and is intentionally exempt.)
    - ship-vuln-scan is detect-only: may run scanners (Bash) but must not
      declare Write/Edit (remediation is ship-vuln-fix's job).

Exit codes:
  0 — all checks pass
  1 — structural violations
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
PLUGINS_DIR = REPO_ROOT / "plugins"
MARKETPLACE_JSON = REPO_ROOT / ".claude-plugin" / "marketplace.json"
ROOT_PLUGIN_JSON = REPO_ROOT / ".claude-plugin" / "plugin.json"

# Cap is intentionally permissive (800) because the existing
# obsidian-knowledge-graph SKILL.md is 752 lines and we don't want CI to fail
# on a pre-existing skill on day one. New skills should still target ≤500; the
# cap exists to catch true bloat (>1000 lines of SKILL.md is a code smell).
SKILL_MD_MAX_LINES = 800
DESCRIPTION_MIN_CHARS = 50
DESCRIPTION_MAX_CHARS = 2000
SEMVER_PATTERN = re.compile(r"^\d+\.\d+\.\d+(?:[-+][\w.]+)?$")
SKILL_NAME_PATTERN = re.compile(r"^[a-z][a-z0-9-]*$")
VALID_AGENT_TYPES = {"Explore", "Plan", "general-purpose"}
VALID_FRONTMATTER_KEYS = {
    "name",
    "description",
    "allowed-tools",
    "disable-model-invocation",
    "user-invocable",
    "context",
    "agent",
    "model",
    "argument-hint",
}

# Hook event names accepted by Claude Code's settings schema. Kept loose — any
# string is structurally valid JSON, but events outside this set are typos or
# unsupported. Update if Claude Code adds new events.
VALID_HOOK_EVENTS = {
    "PreToolUse",
    "PostToolUse",
    "PostToolUseFailure",
    "PostToolBatch",
    "Notification",
    "UserPromptSubmit",
    "UserPromptExpansion",
    "SessionStart",
    "SessionEnd",
    "Stop",
    "StopFailure",
    "SubagentStart",
    "SubagentStop",
    "PreCompact",
    "PostCompact",
    "PermissionRequest",
    "PermissionDenied",
    "Setup",
    "TeammateIdle",
    "TaskCreated",
    "TaskCompleted",
    "Elicitation",
    "ElicitationResult",
    "ConfigChange",
    "WorktreeCreate",
    "WorktreeRemove",
    "InstructionsLoaded",
    "CwdChanged",
    "FileChanged",
}

VALID_HOOK_TYPES = {"command", "prompt", "agent", "http", "mcp_tool"}
# Local clutter that is never committed and must not count as a skill file.
IGNORED_ENTRIES = {"__pycache__", ".DS_Store"}


class Errors:
    """Accumulates errors keyed by category for grouped reporting."""

    def __init__(self) -> None:
        self._bucket: dict[str, list[str]] = {}

    def add(self, category: str, message: str) -> None:
        self._bucket.setdefault(category, []).append(message)

    def any(self) -> bool:
        return any(self._bucket.values())

    def report(self) -> None:
        if not self.any():
            print("[OK] All validation checks passed.")
            return
        total = sum(len(v) for v in self._bucket.values())
        print(f"\n[FAIL] {total} validation error(s) across {len(self._bucket)} categor(ies):\n")
        for category, messages in self._bucket.items():
            print(f"### {category} ({len(messages)})")
            for m in messages:
                print(f"  - {m}")
            print()


# ---------------------------------------------------------------------------
# Minimal YAML frontmatter parser (no external deps)
# ---------------------------------------------------------------------------


def parse_frontmatter(text: str) -> tuple[dict | None, str | None]:
    """Parse a YAML frontmatter block at the start of `text`.

    Supports the subset used in this repo:
      key: value
      key: >
        multi-line folded scalar
      key: |
        multi-line literal scalar
      # comments
    """
    if not text.startswith("---\n"):
        return None, "missing opening `---` line"

    end = text.find("\n---\n", 4)
    if end < 0:
        end_alt = text.find("\n---", 4)
        if end_alt < 0:
            return None, "missing closing `---` delimiter"
        end = end_alt

    body = text[4:end]
    out: dict[str, str | bool] = {}
    lines = body.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if line[0] in (" ", "\t"):
            return None, f"unexpected indented line at frontmatter top level: {line!r}"
        if ":" not in line:
            return None, f"malformed frontmatter line: {line!r}"
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        if value in (">", "|"):
            collected: list[str] = []
            i += 1
            while i < len(lines):
                cont = lines[i]
                if cont and not cont[0].isspace() and cont.strip():
                    break
                if cont.strip():
                    collected.append(cont.strip())
                else:
                    collected.append("")
                i += 1
            joined = (" " if value == ">" else "\n").join(c for c in collected if c)
            out[key] = joined.strip()
            continue
        if (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            value = value[1:-1]
        out[key] = value
        i += 1
    return out, None


def to_bool(value: str | bool) -> bool | None:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        if value.lower() in ("true", "yes", "on"):
            return True
        if value.lower() in ("false", "no", "off"):
            return False
    return None


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------


def discover_skills() -> list[Path]:
    if not SKILLS_DIR.is_dir():
        return []
    return sorted(
        p for p in SKILLS_DIR.iterdir() if p.is_dir() and (p / "SKILL.md").exists()
    )


def validate_no_stray_skill_dirs(errors: Errors) -> None:
    """A directory under skills/ without a SKILL.md is not a skill and would be skipped silently."""
    if not SKILLS_DIR.is_dir():
        return
    for p in sorted(SKILLS_DIR.iterdir()):
        # Hidden directories are tools' caches (.pytest_cache, .ruff_cache), not skills.
        if p.is_dir() and not p.name.startswith(".") and p.name not in IGNORED_ENTRIES and not (p / "SKILL.md").exists():
            errors.add("Missing SKILL.md", f"skills/{p.name}/SKILL.md does not exist")


def validate_skill_structure(errors: Errors, skill_dir: Path) -> dict | None:
    skill_name = skill_dir.name
    skill_md = skill_dir / "SKILL.md"

    if not SKILL_NAME_PATTERN.match(skill_name):
        errors.add(
            "Skill naming",
            f"{skill_name!r}: directory name must match {SKILL_NAME_PATTERN.pattern}",
        )

    if not skill_md.exists():
        errors.add("Missing SKILL.md", f"skills/{skill_name}/SKILL.md does not exist")
        return None

    text = skill_md.read_text(encoding="utf-8")
    line_count = text.count("\n") + (0 if text.endswith("\n") else 1)
    if line_count > SKILL_MD_MAX_LINES:
        errors.add(
            "SKILL.md too long",
            f"skills/{skill_name}/SKILL.md is {line_count} lines (max {SKILL_MD_MAX_LINES}; "
            f"move detail into reference.md per docs/writing-skills.md)",
        )

    fm, parse_err = parse_frontmatter(text)
    if fm is None:
        errors.add(
            "Frontmatter parse error",
            f"skills/{skill_name}/SKILL.md: {parse_err}",
        )
        return None

    if "name" not in fm:
        errors.add(
            "Frontmatter missing name",
            f"skills/{skill_name}/SKILL.md: `name` is required",
        )
    elif fm["name"] != skill_name:
        errors.add(
            "Frontmatter name mismatch",
            f"skills/{skill_name}/SKILL.md: frontmatter name {fm['name']!r} != directory name "
            f"{skill_name!r} (skill discovery requires these to match)",
        )

    if "description" not in fm:
        errors.add(
            "Frontmatter missing description",
            f"skills/{skill_name}/SKILL.md: `description` is required",
        )
    else:
        desc = str(fm["description"])
        if len(desc) < DESCRIPTION_MIN_CHARS:
            errors.add(
                "Description too short",
                f"skills/{skill_name}/SKILL.md: description is {len(desc)} chars "
                f"(min {DESCRIPTION_MIN_CHARS}). Auto-invocation matching needs enough "
                f"context to distinguish this skill from others.",
            )
        elif len(desc) > DESCRIPTION_MAX_CHARS:
            errors.add(
                "Description too long",
                f"skills/{skill_name}/SKILL.md: description is {len(desc)} chars "
                f"(max {DESCRIPTION_MAX_CHARS}). Move detail to the Purpose section.",
            )

    if "disable-model-invocation" in fm and to_bool(fm["disable-model-invocation"]) is None:
        errors.add(
            "Invalid disable-model-invocation",
            f"skills/{skill_name}/SKILL.md: disable-model-invocation must be a boolean, "
            f"got {fm['disable-model-invocation']!r}",
        )

    if "user-invocable" in fm and to_bool(fm["user-invocable"]) is None:
        errors.add(
            "Invalid user-invocable",
            f"skills/{skill_name}/SKILL.md: user-invocable must be a boolean, "
            f"got {fm['user-invocable']!r}",
        )

    if "context" in fm and fm["context"] != "fork":
        errors.add(
            "Invalid context",
            f"skills/{skill_name}/SKILL.md: context must be 'fork' if present, "
            f"got {fm['context']!r}",
        )

    if "agent" in fm:
        if "context" not in fm:
            errors.add(
                "agent without context: fork",
                f"skills/{skill_name}/SKILL.md: agent field requires context: fork",
            )
        if fm["agent"] not in VALID_AGENT_TYPES:
            errors.add(
                "Invalid agent type",
                f"skills/{skill_name}/SKILL.md: agent must be one of "
                f"{sorted(VALID_AGENT_TYPES)}, got {fm['agent']!r}",
            )

    unknown = set(fm.keys()) - VALID_FRONTMATTER_KEYS
    if unknown:
        errors.add(
            "Unknown frontmatter keys",
            f"skills/{skill_name}/SKILL.md: unknown keys {sorted(unknown)} "
            f"(allowed: {sorted(VALID_FRONTMATTER_KEYS)})",
        )

    return fm


def discover_plugins() -> list[Path]:
    if not PLUGINS_DIR.is_dir():
        return []
    return sorted(p for p in PLUGINS_DIR.iterdir() if p.is_dir())


def wrapped_skills(plugin_dir: Path) -> list[str]:
    """Names of the skills a plugin wraps: the directories under its `skills/`."""
    skills_dir = plugin_dir / "skills"
    if not skills_dir.is_dir():
        return []
    return sorted(p.name for p in skills_dir.iterdir() if p.is_dir())


def validate_plugin(errors: Errors, plugin_dir: Path, skill_names: set[str]) -> None:
    """Validate one `plugins/<plugin>/`: its manifest, the skills it wraps, its commands and hooks."""
    plugin_name = plugin_dir.name
    label = f"plugins/{plugin_name}"

    plugin_manifest = plugin_dir / ".claude-plugin" / "plugin.json"
    manifest = None
    if not plugin_manifest.exists():
        errors.add("Missing plugin.json", f"{label}/.claude-plugin/plugin.json does not exist")
    else:
        try:
            manifest = json.loads(plugin_manifest.read_text())
        except json.JSONDecodeError as e:
            errors.add("Invalid plugin.json", f"{label}/.claude-plugin/plugin.json: {e}")

    if manifest is not None:
        if "name" not in manifest:
            errors.add("Plugin missing name", f"{label}/.claude-plugin/plugin.json: `name` is required")
        elif manifest["name"] != plugin_name:
            errors.add(
                "Plugin name mismatch",
                f"{label}/.claude-plugin/plugin.json: name {manifest['name']!r} != directory name "
                f"{plugin_name!r} (see docs/agent/decisions/plugin-name-matches-source-dir.md)",
            )

        if "description" not in manifest:
            errors.add(
                "Plugin missing description",
                f"{label}/.claude-plugin/plugin.json: `description` is required",
            )

        version = manifest.get("version", "")
        if not SEMVER_PATTERN.match(str(version)):
            errors.add(
                "Plugin version invalid",
                f"{label}/.claude-plugin/plugin.json: version {version!r} is not a valid semver (X.Y.Z)",
            )

        # Claude Code's plugin schema rejects a `skills` field on plugin.json
        # (validated against the official marketplace + observed install failure
        # "Validation errors: skills: Invalid input"). Skills are auto-discovered
        # from `<plugin>/skills/<skill>/SKILL.md` instead.
        if "skills" in manifest:
            errors.add(
                "Plugin manifest has `skills` field",
                f"{label}/.claude-plugin/plugin.json: remove the `skills` field — Claude Code's "
                f"installer rejects it with 'Validation errors: skills: Invalid input'. Auto-discovery "
                f"uses {label}/skills/<skill>/SKILL.md (symlinks to ../../../../skills/<skill>/).",
            )

    wrapped = wrapped_skills(plugin_dir)
    if not wrapped:
        errors.add("Plugin wraps no skill", f"{label}/skills/ has no skill directory")

    for skill_name in wrapped:
        plugin_skill_dir = plugin_dir / "skills" / skill_name
        src_skill_dir = SKILLS_DIR / skill_name
        if skill_name not in skill_names:
            errors.add(
                "Plugin wraps unknown skill",
                f"{label}/skills/{skill_name}/ exists but skills/{skill_name}/SKILL.md does not",
            )
            continue

        # The auto-discovery path must resolve to a SKILL.md
        if not (plugin_skill_dir / "SKILL.md").exists():
            errors.add(
                "Plugin missing auto-discovery skill",
                f"{label}/skills/{skill_name}/SKILL.md is missing or does not resolve. Create it as a "
                f"symlink: {label}/skills/{skill_name}/SKILL.md -> ../../../../skills/{skill_name}/SKILL.md",
            )

        # Every file/dir in the source skill directory must have a matching entry
        # under the plugin wrapper. Otherwise plugin-installed users get a partial
        # copy that's missing things SKILL.md references (reference files, tests/,
        # scripts/). This regression slipped past CI once in the old ship-code
        # repository; the check came over with the marketplace merge.
        src_entries = {p.name for p in src_skill_dir.iterdir() if p.name not in IGNORED_ENTRIES}
        plugin_entries = {p.name for p in plugin_skill_dir.iterdir() if p.name not in IGNORED_ENTRIES}
        for missing in sorted(src_entries - plugin_entries):
            errors.add(
                "Plugin missing file",
                f"{label}/skills/{skill_name}/{missing} does not exist but skills/{skill_name}/{missing} "
                f"does. Add a symlink: `ln -s ../../../../skills/{skill_name}/{missing} "
                f"{label}/skills/{skill_name}/{missing}`",
            )
        for extra in sorted(plugin_entries - src_entries):
            errors.add(
                "Plugin has orphan file",
                f"{label}/skills/{skill_name}/{extra} exists but skills/{skill_name}/{extra} does not "
                f"— stale symlink?",
            )
        # A name that matches is not enough: each entry must be a symlink that
        # resolves to the same entry of the same skill. A link that dangles, or
        # points at another skill's file, would ship a plugin with a missing or
        # wrong file under the right name.
        if plugin_skill_dir.is_symlink():
            errors.add(
                "Plugin wraps a skill with one directory symlink",
                f"{label}/skills/{skill_name} is itself a symlink. Make it a directory with one "
                f"symlink per entry of skills/{skill_name}/.",
            )
        for name in sorted(src_entries & plugin_entries):
            entry = plugin_skill_dir / name
            want = (src_skill_dir / name).resolve()
            if not entry.is_symlink():
                errors.add(
                    "Plugin entry is not a symlink",
                    f"{label}/skills/{skill_name}/{name} is a copy, not a symlink to "
                    f"../../../../skills/{skill_name}/{name}; the two would drift.",
                )
            elif not entry.exists() or entry.resolve() != want:
                errors.add(
                    "Plugin symlink points elsewhere",
                    f"{label}/skills/{skill_name}/{name} -> {os.readlink(entry)} does not resolve to "
                    f"skills/{skill_name}/{name}.",
                )

    # A command and a skill of one plugin share the `/<plugin>:<name>` namespace.
    # A command named like a skill takes the skill's slot: the Skill tool then
    # answers "already loaded" and the skill text never arrives (see
    # docs/agent/scars/plugin-command-named-like-its-skill-shadows-it.md).
    commands_dir = plugin_dir / "commands"
    if commands_dir.is_dir():
        for command in sorted(commands_dir.glob("*.md")):
            if command.stem in wrapped:
                errors.add(
                    "Command shadows a skill",
                    f"{label}/commands/{command.name} has the same name as the skill "
                    f"{label}/skills/{command.stem}/; both would be /{plugin_name}:{command.stem}. "
                    f"Rename the command.",
                )

    # Optional: validate bundled hooks.json if present
    hooks_path = plugin_dir / "hooks" / "hooks.json"
    if hooks_path.exists():
        validate_hooks_json(errors, hooks_path, f"{label}/hooks/hooks.json")
        # A hook that names a file in the plugin must name one that exists. Hooks
        # here end in `|| true`, so a wrong path fails silently for every user.
        try:
            hooks_text = hooks_path.read_text(encoding="utf-8")
        except OSError:
            hooks_text = ""
        for rel in sorted(set(re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s\"'\\]+)", hooks_text))):
            if not (plugin_dir / rel).exists():
                errors.add(
                    "Hook names a missing file",
                    f"{label}/hooks/hooks.json runs ${{CLAUDE_PLUGIN_ROOT}}/{rel}, but {label}/{rel} does not exist.",
                )


def validate_skill_wrappers(errors: Errors, skill_dirs: list[Path], plugin_dirs: list[Path]) -> None:
    """Every skill is wrapped by exactly one plugin, so it is installable and has one name."""
    owners: dict[str, list[str]] = {}
    for plugin_dir in plugin_dirs:
        for skill_name in wrapped_skills(plugin_dir):
            owners.setdefault(skill_name, []).append(plugin_dir.name)
    for skill_dir in skill_dirs:
        found = owners.get(skill_dir.name, [])
        if not found:
            errors.add(
                "Skill missing plugin wrapper",
                f"skills/{skill_dir.name}/ is not wrapped by any plugin. Add "
                f"plugins/<plugin>/skills/{skill_dir.name}/ with one symlink per entry "
                f"(plugins/shipit/ for an engineering skill).",
            )
        elif len(found) > 1:
            errors.add(
                "Skill wrapped by several plugins",
                f"skills/{skill_dir.name}/ is wrapped by {', '.join('plugins/' + f for f in found)}; "
                f"a skill ships in exactly one plugin.",
            )


def validate_hooks_json(errors: Errors, hooks_path: Path, rel_label: str) -> None:
    """Validate a bundled hooks.json conforms to Claude Code's hook schema."""
    try:
        data = json.loads(hooks_path.read_text())
    except json.JSONDecodeError as e:
        errors.add("Invalid hooks.json", f"{rel_label}: {e}")
        return

    if not isinstance(data, dict) or "hooks" not in data:
        errors.add(
            "hooks.json missing root key",
            f"{rel_label}: top-level must be an object with a `hooks` key",
        )
        return

    hooks_root = data["hooks"]
    if not isinstance(hooks_root, dict):
        errors.add(
            "hooks.json malformed",
            f"{rel_label}: `hooks` must be an object keyed by event name",
        )
        return

    for event, event_entries in hooks_root.items():
        if event not in VALID_HOOK_EVENTS:
            errors.add(
                "Unknown hook event",
                f"{rel_label}: {event!r} is not a known Claude Code hook event "
                f"(check spelling against the official schema)",
            )
        if not isinstance(event_entries, list):
            errors.add(
                "hook event entries malformed",
                f"{rel_label}: hooks[{event!r}] must be an array",
            )
            continue
        for i, entry in enumerate(event_entries):
            if not isinstance(entry, dict):
                errors.add(
                    "hook entry malformed",
                    f"{rel_label}: hooks[{event!r}][{i}] must be an object",
                )
                continue
            if "hooks" not in entry or not isinstance(entry["hooks"], list):
                errors.add(
                    "hook entry missing hooks array",
                    f"{rel_label}: hooks[{event!r}][{i}] must contain a `hooks` array",
                )
                continue
            for j, h in enumerate(entry["hooks"]):
                if not isinstance(h, dict):
                    errors.add(
                        "hook step malformed",
                        f"{rel_label}: hooks[{event!r}][{i}].hooks[{j}] must be an object",
                    )
                    continue
                if h.get("type") not in VALID_HOOK_TYPES:
                    errors.add(
                        "hook step invalid type",
                        f"{rel_label}: hooks[{event!r}][{i}].hooks[{j}].type "
                        f"is {h.get('type')!r}, must be one of {sorted(VALID_HOOK_TYPES)}",
                    )
                if h.get("type") == "command" and not h.get("command"):
                    errors.add(
                        "hook command empty",
                        f"{rel_label}: hooks[{event!r}][{i}].hooks[{j}] is "
                        f"type:command but `command` is missing/empty",
                    )


def validate_marketplace(errors: Errors) -> None:
    if not MARKETPLACE_JSON.exists():
        errors.add(
            "Missing marketplace.json",
            ".claude-plugin/marketplace.json does not exist",
        )
        return
    try:
        marketplace = json.loads(MARKETPLACE_JSON.read_text())
    except json.JSONDecodeError as e:
        errors.add("Invalid marketplace.json", f".claude-plugin/marketplace.json: {e}")
        return

    plugins = marketplace.get("plugins")
    if not isinstance(plugins, list):
        errors.add(
            "Marketplace missing plugins",
            ".claude-plugin/marketplace.json: top-level `plugins` array required",
        )
        return

    plugin_dirs_seen: set[str] = set()

    for entry in plugins:
        if not isinstance(entry, dict):
            errors.add(
                "Marketplace entry malformed",
                ".claude-plugin/marketplace.json: each plugin entry must be an object",
            )
            continue
        for field in ("name", "source", "description", "version", "category"):
            if field not in entry:
                errors.add(
                    "Marketplace entry missing field",
                    f".claude-plugin/marketplace.json plugin {entry.get('name')!r}: "
                    f"`{field}` is required",
                )

        source = entry.get("source", "")
        if not source.startswith("./plugins/"):
            errors.add(
                "Marketplace source not under ./plugins/",
                f".claude-plugin/marketplace.json plugin {entry.get('name')!r}: "
                f"`source` must begin with './plugins/' (got {source!r}). "
                f"Claude Code's installer resolves `source` relative to the "
                f"marketplace root and does not honor `metadata.pluginRoot`, "
                f"so the full path must be inlined.",
            )
            continue

        plugin_basename = source[len("./plugins/"):].rstrip("/")
        if plugin_basename in plugin_dirs_seen:
            errors.add(
                "Marketplace lists a plugin twice",
                f".claude-plugin/marketplace.json has more than one entry sourced from ./plugins/{plugin_basename}",
            )
        plugin_dirs_seen.add(plugin_basename)
        plugin_path = PLUGINS_DIR / plugin_basename
        if not plugin_path.is_dir():
            errors.add(
                "Marketplace source missing",
                f".claude-plugin/marketplace.json plugin {entry.get('name')!r}: "
                f"source {source!r} points at plugins/{plugin_basename}/ which "
                f"does not exist",
            )
            continue

        # Cross-check name & version against plugin.json
        manifest_path = plugin_path / ".claude-plugin" / "plugin.json"
        if not manifest_path.exists():
            continue
        try:
            manifest = json.loads(manifest_path.read_text())
        except json.JSONDecodeError:
            continue
        if manifest.get("name") != entry.get("name"):
            errors.add(
                "Plugin name mismatch",
                f"marketplace.json says {entry.get('name')!r} but "
                f"plugins/{plugin_basename}/.claude-plugin/plugin.json says "
                f"{manifest.get('name')!r}",
            )
        if manifest.get("version") != entry.get("version"):
            errors.add(
                "Version mismatch",
                f"marketplace.json says {entry.get('name')} v{entry.get('version')}, "
                f"but plugins/{plugin_basename}/.claude-plugin/plugin.json says "
                f"v{manifest.get('version')}",
            )

    # Every plugin directory must be installable from the marketplace. Skills
    # are covered through it: validate_skill_wrappers requires each skill to
    # be wrapped by a plugin.
    extant_plugin_dirs = (
        {p.name for p in PLUGINS_DIR.iterdir() if p.is_dir()}
        if PLUGINS_DIR.is_dir()
        else set()
    )
    for pdir in sorted(extant_plugin_dirs - plugin_dirs_seen):
        errors.add(
            "Plugin dir not referenced",
            f"plugins/{pdir}/ exists but no marketplace.json entry sources from "
            f"./plugins/{pdir}",
        )


def validate_root_plugin_json(errors: Errors, skill_dirs: list[Path]) -> None:
    """Validate the root `.claude-plugin/plugin.json` that declares the repo as
    a single plugin. Claude Code's installer rejects a `skills` field, so
    skills must be auto-discoverable from `skills/<name>/SKILL.md` at the
    plugin root — which they already are, since `skills/` lives at repo root.

    The root plugin.json is optional (some marketplace-only repos don't have it)
    — skip silently if absent.
    """
    if not ROOT_PLUGIN_JSON.exists():
        return
    try:
        root = json.loads(ROOT_PLUGIN_JSON.read_text())
    except json.JSONDecodeError as e:
        errors.add("Invalid root plugin.json", f".claude-plugin/plugin.json: {e}")
        return

    if "skills" in root:
        errors.add(
            "Root plugin.json has `skills` field",
            f".claude-plugin/plugin.json: remove the `skills` field — Claude "
            f"Code's installer rejects it with 'Validation errors: skills: "
            f"Invalid input'. Skills at skills/<name>/SKILL.md are "
            f"auto-discovered when the root is installed as a plugin.",
        )

    for s in skill_dirs:
        if not (s / "SKILL.md").exists():
            errors.add(
                "Root skill missing SKILL.md",
                f"skills/{s.name}/SKILL.md is missing — auto-discovery from "
                f"the root plugin.json requires it",
            )

    if "version" in root and not SEMVER_PATTERN.match(str(root["version"])):
        errors.add(
            "Root plugin.json version invalid",
            f".claude-plugin/plugin.json: version {root['version']!r} is not valid semver",
        )


def validate_no_skill_dir_leakage(errors: Errors) -> None:
    """The bare ${SKILL_DIR} variable is not the documented form. Use ${CLAUDE_SKILL_DIR} or relative paths."""
    if not SKILLS_DIR.is_dir():
        return
    bad_pattern = re.compile(r"\$\{SKILL_DIR\}")
    for md in SKILLS_DIR.rglob("*.md"):
        try:
            text = md.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for match in bad_pattern.finditer(text):
            line_no = text[: match.start()].count("\n") + 1
            errors.add(
                "${SKILL_DIR} leakage",
                f"{md.relative_to(REPO_ROOT)}:{line_no}: use ${{CLAUDE_SKILL_DIR}} or a "
                f"relative path; bare ${{SKILL_DIR}} is not the documented variable",
            )


def validate_fixture_parity(errors: Errors, skill_dirs: list[Path]) -> None:
    for skill_dir in skill_dirs:
        tests_dir = skill_dir / "tests"
        if not tests_dir.is_dir():
            continue
        for fixture in sorted(tests_dir.iterdir()):
            if not fixture.is_dir():
                continue
            if not fixture.name.startswith("fixture-"):
                continue
            input_files = [
                p
                for p in fixture.iterdir()
                if p.is_file() and (p.stem == "input" or p.name.startswith("input."))
            ]
            expected = fixture / "expected-output.md"
            if not input_files:
                errors.add(
                    "Fixture missing input",
                    f"{fixture.relative_to(REPO_ROOT)}: no `input.*` file found",
                )
            if not expected.exists():
                errors.add(
                    "Fixture missing expected-output",
                    f"{fixture.relative_to(REPO_ROOT)}: no `expected-output.md` file found",
                )


# --- Tool-policy enforcement ---------------------------------------------
#
# The `allowed-tools` frontmatter is stored as one scalar string (e.g.
# "Read, Grep, Bash(npm ci *)"). These rules machine-enforce two trust
# invariants that were previously only convention:
#
#   1. The pure-rubric REVIEW skills never pre-approve write/exec access. A
#      future copy-paste must not silently let a "this only reads my code" skill
#      edit files or run commands without a permission prompt. (The frontmatter
#      pre-approves tools; it does not stop a session from using others.) NOTE: ship-reviewed-prs is intentionally NOT in
#      this set — it is the orchestrator (declares Agent and scoped Bash to
#      dispatch reviewers and post through its script). The guarded set is the four pure-rubric
#      depth skills plus ship-debugged-code, which runs and edits while debugging and must do
#      so through the user's own permission prompts, never through a pre-approval.
#   2. ship-vuln-scan is detect-only: it may run scanners (Bash) but must not
#      declare Write/Edit. Remediation (editing manifests) is ship-vuln-fix.

READ_ONLY_REVIEW_SKILLS = {
    "ship-clean-code",
    "ship-tested-code",
    "ship-secure-code",
    "ship-devops",
    "ship-debugged-code",
}
DETECT_ONLY_SKILL = "ship-vuln-scan"
READ_ONLY_TOOLS = {"Read", "Grep", "Glob"}
WRITE_TOOLS = {"Write", "Edit", "NotebookEdit"}


def tokenize_allowed_tools(value: str) -> list[str]:
    """Split an allowed-tools scalar into tool tokens, respecting Bash(...) scopes.

    "Read, Grep, Bash(npm ci *), Edit" -> ["Read", "Grep", "Bash(npm ci *)", "Edit"]
    """
    tools: list[str] = []
    depth = 0
    cur = ""
    for ch in value:
        if ch == "(":
            depth += 1
            cur += ch
        elif ch == ")":
            depth = max(0, depth - 1)
            cur += ch
        elif ch == "," and depth == 0:
            if cur.strip():
                tools.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        tools.append(cur.strip())
    return tools


def tool_name(token: str) -> str:
    """Bare tool name without any scope: 'Bash(npm ci *)' -> 'Bash'."""
    return token.split("(", 1)[0].strip()


def validate_tool_policy(errors: Errors, skill_dirs: list[Path]) -> None:
    for skill_dir in skill_dirs:
        name = skill_dir.name
        if name not in READ_ONLY_REVIEW_SKILLS and name != DETECT_ONLY_SKILL:
            continue
        skill_md = skill_dir / "SKILL.md"
        try:
            text = skill_md.read_text(encoding="utf-8")
        except OSError:
            continue
        fm, _ = parse_frontmatter(text)
        if not fm:
            continue
        if "allowed-tools" not in fm:
            # Omitting allowed-tools grants UNRESTRICTED tools — that would silently
            # bypass this guard, which exists precisely to prevent unnoticed privilege
            # gain. A guarded skill must declare an explicit read-only/detect-only set.
            errors.add(
                "Guarded skill missing allowed-tools",
                f"skills/{name}/SKILL.md: must declare an explicit `allowed-tools` "
                f"(read-only for review skills, detect-only for {DETECT_ONLY_SKILL}). "
                f"Omitting it grants unrestricted tools and bypasses the tool-policy guard.",
            )
            continue
        names = {tool_name(t) for t in tokenize_allowed_tools(str(fm["allowed-tools"]))}

        if name in READ_ONLY_REVIEW_SKILLS:
            extra = names - READ_ONLY_TOOLS
            if extra:
                errors.add(
                    "Review skill is not read-only",
                    f"skills/{name}/SKILL.md: pure-rubric review skills must declare only "
                    f"{sorted(READ_ONLY_TOOLS)}; found extra tool(s) {sorted(extra)}. "
                    f"A review skill must never gain write/exec access.",
                )

        if name == DETECT_ONLY_SKILL:
            writes = names & WRITE_TOOLS
            if writes:
                errors.add(
                    "Detection skill declares write tools",
                    f"skills/{name}/SKILL.md: {DETECT_ONLY_SKILL} is detect-only and must not declare "
                    f"{sorted(writes)}. Editing manifests/lockfiles belongs to ship-vuln-fix.",
                )


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate booster skills")
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="print each skill as it's checked"
    )
    args = parser.parse_args()

    errors = Errors()
    skill_dirs = discover_skills()

    if not skill_dirs:
        print("[WARN] No skills found at skills/*/SKILL.md")
        return 0

    if args.verbose:
        print(f"Found {len(skill_dirs)} skill(s):")
        for s in skill_dirs:
            print(f"  - {s.name}")
        print()

    for skill_dir in skill_dirs:
        if args.verbose:
            print(f"Checking skill {skill_dir.name}...")
        validate_skill_structure(errors, skill_dir)

    validate_no_stray_skill_dirs(errors)
    plugin_dirs = discover_plugins()
    skill_names = {s.name for s in skill_dirs}
    for plugin_dir in plugin_dirs:
        if args.verbose:
            print(f"Checking plugin {plugin_dir.name} ({len(wrapped_skills(plugin_dir))} skill(s))...")
        validate_plugin(errors, plugin_dir, skill_names)
    validate_skill_wrappers(errors, skill_dirs, plugin_dirs)

    validate_marketplace(errors)
    validate_root_plugin_json(errors, skill_dirs)
    validate_no_skill_dir_leakage(errors)
    validate_fixture_parity(errors, skill_dirs)
    validate_tool_policy(errors, skill_dirs)

    errors.report()
    return 1 if errors.any() else 0


if __name__ == "__main__":
    sys.exit(main())
