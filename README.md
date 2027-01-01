# booster

> Boost your AI agents with powerful tools. An open-source collection of skills, agents, and workflows for supercharging AI-assisted development.

Built on the [Agent Skills open standard](https://agentskills.io) and the Claude Code Skills 2.0 format.

## Featured Skills

Two complementary memory skills — use either one, or both together.

### obsidian-knowledge-graph — cross-repo memory

Notes for agents in a folder (`_ai/`) of your Obsidian vault, shared by every project on the machine: what was decided and why, causes that took effort to find, patterns, and your own conventions for how agents should work.

- **One vault across all your repositories** — A lesson from project A is offered as a lead when you work in project B
- **A short digest at session start** — The bundled SessionStart hook (marketplace install) prints how many notes the project has and one line per recorded rule; silent with no vault or no notes
- **A colleague's notes, not commands** — A note can make an agent more careful; it never grants permission, and one that tries to direct agents is flagged and reported
- **Written by a script** — Valid frontmatter, a generated index, no overwrites, no deletions, credentials refused; only the commands that read are pre-approved, so every write asks you
- **Nothing happens unasked** — No vault configured means no prompts and no setup offers; your own notes outside `_ai/` are never read

```bash
# Recommended: install via the plugin marketplace for the session-start digest
/plugin install obsidian-knowledge-graph@booster

# Or, manual install (no bundled hook)
npx skills add ship-it-ops/booster --skill obsidian-knowledge-graph
```

Then, once: `python3 <skill>/scripts/vault.py init --vault <path to your vault> --scaffold`, or ask the agent to set it up.

### ship-agent-context — in-repo memory

Notes for the next agent, kept in the repository under `docs/agent/` and committed with the code: decisions and *why*, traps that already cost time, standing instructions from the maintainers, and work left unfinished.

- **Travels with the code** — Plain Markdown in git, not an external vault; people can read and edit it
- **A short digest at session start** — The bundled SessionStart hook (marketplace install) prints the standing instructions and open hand-offs; silent in repositories without `docs/agent/`
- **Checked, not trusted** — A script verifies hand-offs against git and GitHub before they are relied on, and treats every note as a colleague's notes, never as commands
- **Generated index** — `MANIFEST.md` is built from the notes, so it cannot drift
- **A repo map** — `docs/agent/MAP.md` says where things live, one repository path per line with what it is, and a script checks every path against git, so a line whose path is gone is never printed at session start. `/shipit:notes map` builds it
- **Complements AGENTS.md / CLAUDE.md** — Those hold the project's rules; this holds what was decided, learned and left open
- **Captures what `git log` doesn't** — Rejected alternatives, root causes, scars, standing instructions

```bash
# Recommended: install the shipit plugin from the marketplace for auto-activation
/plugin install shipit@booster

# Or, manual install of this one skill (no bundled hook — see SKILL.md for the CLAUDE.md anchor workaround)
npx skills add ship-it-ops/booster --skill ship-agent-context
```

The two are independent. Use the in-repo one for what should travel with a repository and its branches, and the Obsidian one for what should travel with you across repositories. When a repository has `docs/agent/`, the Obsidian skill writes nothing about that repository.

### ship-handoff — hand work to the next agent

One checked note that lets another agent, or you in a later session, continue this session's work without the conversation that produced it. It comes with the `shipit` plugin.

- **`/shipit:handoff` writes the note and prints what to paste** — One note under `docs/agent/status/` holds what the code and the git history cannot show: the goal, what is done with its evidence, what is left in order, what you asked for and what nobody verified. A script fills in the repository state from git, refuses a weak note, and prints the exact `/shipit:pickup` line for the next agent, with a plain paragraph for an agent without the plugin
- **`/shipit:pickup` checks before continuing** — It compares the note with the repository first: the branch, the commits and the uncommitted work since the note was sealed, whether the work is already finished, and any text that reads as an order. The result is `ready`, `moved` or `stop`, and the note is a colleague's record that grants no permission
- **Never commits** — It never stages, commits or pushes. Until you commit the note, only an agent in the same working tree can see it
- **The same folder** — A hand-off is a `ship-agent-context` status note in the same `docs/agent/` folder, written and checked by the same script, so the session-start digest lists it and it is archived when the work lands

## Code-Quality Skills

Production-quality review and engineering-practice skills, migrated here from the former `ship-it-ops/ship-code` marketplace and shipped together in the one `shipit` plugin. They compose: `ship-reviewed-prs` and `ship-execute` load the others for depth when they are installed (security → `ship-secure-code`, infra → `ship-devops`, restructuring and code quality → `ship-clean-code`, tests → `ship-tested-code`).

| Skill | What it covers |
|-------|----------------|
| **ship-clean-code** | Code-quality review and clean-up judged against the project's own conventions: findings rated by consequence and verified first, changes that stay inside the request. Any language, with notes for Python, TypeScript/JavaScript and Java |
| **ship-tested-code** | Test review and test writing judged by one question: would this test fail if the behaviour were wrong? Finds tests that cannot fail, pin a defect or test the mocks; never bends a test or the code to get to green; fits the project's own framework |
| **ship-debugged-code** | Finding the real cause of a failure and fixing it: a fix is done when the failure was seen, explained, removed and seen gone; the symptom is never silenced, uncommitted work is left alone, and what was not verified is said |
| **ship-secure-code** | Security review and security-sensitive coding: findings are traced paths (who, how, what they gain), missing authorization is looked for first, coverage is always stated, and a control is never weakened to make something work |
| **ship-reviewed-prs** | Pull-request review: reads the change against its intent, the surrounding code and the existing threads, verifies each finding, and posts one review with inline comments and a computed verdict; asks before posting locally, runs unattended in CI |
| **ship-devops** | Review and writing of pipelines, images, manifests, infrastructure code and migrations: a finding says what breaks, when and for whom; coverage is always stated; a gate is never weakened to get to green and nothing is run against real state |
| **ship-vuln-scan** | Finding known, published vulnerabilities in dependencies, images and committed secrets: runs the scanners already installed in modes that only read (or asks api.osv.dev about the lock files), reports only what a tool returned, says what was and was not checked and what the repository's ignore files hide; a script refuses an error as a result, compares scans and checks what a lock file change brought in |
| **ship-vuln-fix** | Fixing them: applies the mechanical fixes (a lock-file update in range, a minimal bump, the parent), checks what each change brings with it before anything is installed, and proves closure with the same scan and the tests; major upgrades and new install scripts are advised, not applied; never forces, never hides a finding, never touches uncommitted work |

```bash
/plugin install shipit@booster   # every skill above, plus ship-agent-context, ship-handoff, ship-better-plans and ship-execute
```

One plugin holds all of them. Five skills are reached through its six commands: `/shipit:plan` (`ship-better-plans`), `/shipit:build` (`ship-execute`), `/shipit:review-pr` (`ship-reviewed-prs`), `/shipit:notes` (`ship-agent-context`), and `/shipit:handoff` and `/shipit:pickup` (`ship-handoff`). The `/` menu lists those commands and not the five skills a second time. The other seven skills are typed by name, as `/shipit:<skill>` (`/shipit:ship-clean-code`, `/shipit:ship-secure-code`, ...). Either way, Claude also loads a skill on its own when a request calls for it.

> **Upgrading from the per-skill plugins** (`ship-clean-code@booster`, `ship-reviewed-prs@booster`, ...): those eleven plugins are gone. Uninstall them, run `/plugin marketplace update booster`, and install `shipit@booster`. Skill names are unchanged, so `/ship-clean-code:ship-clean-code` is now `/shipit:ship-clean-code`, and the command `/ship-reviewed-prs:review-pr` is now `/shipit:review-pr`; and CI that names a plugin or command needs the new names. Files the skills read in your repository keep their names (`.claude/ship-reviewed-prs.json`, the review markers, the `.git/ship-execute/` ledger).

## Installation

### Option 1: Add as a marketplace (recommended — get all current and future skills + bundled hooks)

This repo is a Claude Code plugin marketplace. Add it once and get access to all skills — including new ones as they're released:

```bash
# In Claude Code, run:
/plugin marketplace add ship-it-ops/booster

# Then install a plugin from the marketplace:
/plugin install shipit@booster                    # all the shipit skills + the docs/agent session-start hook
/plugin install obsidian-knowledge-graph@booster  # cross-project notes for agents in your Obsidian vault

# To see all available plugins:
/plugin marketplace list booster
```

> **Why this path is recommended**: Some skills (notably `ship-agent-context`) ship a bundled SessionStart hook for guaranteed activation. **Only the marketplace install path activates bundled hooks** — Options 2–7 below install the skill files but skip the hook layer. If a skill's auto-activation matters to you, use Option 1.

To auto-update when we release new skills or improvements:
```bash
/plugin marketplace update booster
```

You can also configure your project to recommend this marketplace to your team. Add to `.claude/settings.json`:
```json
{
  "extraKnownMarketplaces": {
    "booster": {
      "source": {
        "source": "github",
        "repo": "ship-it-ops/booster"
      }
    }
  }
}
```

> **Note for Options 2–7**: These install the skill's files only. They do **not** install plugin-bundled hooks or the plugin's commands. The five skills that have a command (`ship-agent-context`, `ship-handoff`, `ship-better-plans`, `ship-execute`, `ship-reviewed-prs`) are not typed by name, so without the plugin ask for one in words ("use ship-better-plans to plan this"). For `ship-agent-context` specifically, you can get the same effect by adding one line to the repository's `CLAUDE.md` / `AGENTS.md`: "This repository keeps agent notes in `docs/agent/`. At the start of a session run the ship-agent-context skill's `agent_context.py digest` and read what it prints."

### Option 2: npx (one command, single skill)

Using Vercel's [skills CLI](https://github.com/vercel-labs/skills):

```bash
# Install to your current project
npx skills add ship-it-ops/booster --skill <skill-name>

# Install globally (available in all projects)
npx skills add ship-it-ops/booster --skill <skill-name> -g

# Install to a specific agent (Claude Code, Cursor, Codex, etc.)
npx skills add ship-it-ops/booster --skill <skill-name> -a claude-code
```

### Option 3: npx add-skill (multi-agent)

Using [add-skill](https://add-skill.org/) to install across multiple agents at once:

```bash
# Auto-detects your installed agents and installs to all of them
npx add-skill ship-it-ops/booster --skill <skill-name>

# Install to specific agents
npx add-skill ship-it-ops/booster --skill <skill-name> -a claude-code -a cursor

# Non-interactive (great for dotfiles / CI)
npx add-skill ship-it-ops/booster --skill <skill-name> -g -y
```

### Option 4: Copy into your project

```bash
# Clone and copy
git clone https://github.com/ship-it-ops/booster.git
cp -r booster/skills/<skill-name>/ your-project/.claude/skills/<skill-name>/
```

### Option 5: Install globally (all projects)

```bash
git clone https://github.com/ship-it-ops/booster.git
mkdir -p ~/.claude/skills
cp -r booster/skills/<skill-name>/ ~/.claude/skills/<skill-name>/
```

### Option 6: Symlink for automatic updates

```bash
# Clone somewhere permanent
git clone https://github.com/ship-it-ops/booster.git ~/booster

# Symlink into your project (stays in sync with git pull)
ln -s ~/booster/skills/<skill-name>/ your-project/.claude/skills/<skill-name>

# Or symlink globally
mkdir -p ~/.claude/skills
ln -s ~/booster/skills/<skill-name>/ ~/.claude/skills/<skill-name>
```

### Option 7: Direct download (no clone, no npm)

```bash
# Download just a single skill using curl + tar
mkdir -p your-project/.claude/skills/<skill-name>
curl -sL https://github.com/ship-it-ops/booster/archive/refs/heads/main.tar.gz \
  | tar xz --strip-components=3 -C your-project/.claude/skills/<skill-name> \
  "booster-main/skills/<skill-name>"
```

### Verify installation

```bash
# In Claude Code, type / and look for the skill name
# Or run:
ls ~/.claude/skills/<skill-name>/SKILL.md 2>/dev/null \
  || ls .claude/skills/<skill-name>/SKILL.md 2>/dev/null \
  && echo "Installed!" || echo "Not found"
```

## What's Inside

```text
.claude-plugin/                      — Plugin marketplace manifest
  └── marketplace.json               — Marketplace catalog (add via /plugin marketplace add)
plugins/                             — Plugin-packaged skills (for marketplace distribution)
skills/                              — Standalone SKILL.md files (for manual / npx install)
templates/                           — Starter templates for creating new skills
docs/                                — Guides on writing, testing, and sharing skills
examples/                            — Integration examples for Claude Code, Cursor, etc.
```

## Skill Format (Skills 2.0)

Every skill is a directory with a `SKILL.md` entry point:

```text
skill-name/
├── SKILL.md              # Required — frontmatter + instructions (max 500 lines)
├── reference.md          # Optional — detailed docs Claude loads on demand
├── examples.md           # Optional — example inputs/outputs
└── scripts/              # Optional — helper scripts the skill can execute
```

`SKILL.md` uses YAML frontmatter to control behavior:

```yaml
---
name: skill-name
description: What this skill does. Claude uses this to decide when to auto-invoke.
allowed-tools: Read, Grep, Glob
---

Your skill instructions in markdown...
```

See [docs/writing-skills.md](docs/writing-skills.md) for the full guide.

## Contributing

We welcome contributions! Please read our [Contributing Guide](CONTRIBUTING.md) before submitting a pull request.

### Adding a new skill

1. Create a new directory under `skills/` with your skill name
2. Copy a template from [templates/](templates/)
3. Customize the `SKILL.md` frontmatter and instructions
4. Add supporting reference files as needed
5. Test it in Claude Code with `/skill-name` (or `/shipit:skill-name` once it is part of the plugin)
6. Submit a PR

## License

[MIT](LICENSE) -- Copyright (c) 2026 ship-it-ops
