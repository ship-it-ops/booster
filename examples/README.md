# Examples

Usage examples and integration guides showing how to use booster skills in real projects.

## Integrations

Guides for using booster skills with different AI coding tools:

| Tool | Guide | Description |
|------|-------|-------------|
| [Claude Code](claude-code/) | [README](claude-code/README.md) | Setup, usage examples, team customization |
| [Cursor](cursor/) | [README](cursor/README.md) | Using skills as Cursor Rules, setup, differences from Claude Code |

## Quick Start

### Claude Code

```bash
# Recommended — install via the plugin marketplace (carries bundled hooks)
/plugin marketplace add ship-it-ops/booster
/plugin install shipit@booster                    # the engineering skills: /shipit:<skill-name>, or a command such as /shipit:plan
/plugin install obsidian-knowledge-graph@booster  # the Obsidian notes skill

# Or, files-only install of one skill via npx (no bundled hooks)
npx skills add ship-it-ops/booster --skill <skill-name>

# Use it — from the plugin the slash command is /shipit:<skill-name>, or the
# skill's command where it has one (/shipit:plan, /shipit:build, /shipit:review-pr,
# /shipit:notes, /shipit:handoff, /shipit:pickup); from a files-only install it is
# /<skill-name>
claude "/shipit:<skill-name>"
```

### Cursor

```bash
# One-command install via npx
npx skills add ship-it-ops/booster --skill <skill-name> -a cursor
```

### Any agent (Claude Code, Cursor, Codex, etc.)

```bash
# Auto-detects all installed agents and installs to each
npx add-skill ship-it-ops/booster --skill <skill-name>
```

See the individual integration guides for manual installation and full details.
