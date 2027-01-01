# Contributing to booster

Thanks for your interest in contributing! Here's how to get started.

## How to Contribute

1. **Fork** the repository
2. **Create a branch** for your contribution (`git checkout -b add-my-skill`)
3. **Make your changes** following the guidelines below
4. **Submit a pull request**

## What to Contribute

- **Skills** — New `SKILL.md`-based skills (place in `skills/`)
- **Improvements** — Enhancements to existing skills
- **Examples** — Integration guides and usage examples (place in `examples/`)
- **Docs** — Guides, tutorials, and reference material (place in `docs/`)

## Skill Guidelines

### Structure

Every skill must follow the Skills 2.0 format:

```text
skills/skill-name/
├── SKILL.md              # Required — frontmatter + instructions
├── reference.md          # Optional — detailed reference material
├── examples.md           # Optional — example inputs/outputs
└── scripts/              # Optional — helper scripts
```

Skills reach the booster marketplace through a plugin. The `shipit` plugin holds the engineering skills; a skill joins it with one symlink per top-level entry of its directory, so `skills/` stays the single source of truth:

```text
plugins/shipit/
├── .claude-plugin/
│   └── plugin.json       # Plugin manifest (name, description, version)
├── commands/             # Optional slash commands (/shipit:<command>)
├── hooks/
│   └── hooks.json        # Bundled hooks, same schema as settings.json hooks
└── skills/
    └── skill-name/       # one symlink per entry: SKILL.md -> ../../../../skills/skill-name/SKILL.md
```

A skill in the plugin is invoked as `/shipit:skill-name`. Do not give a command the same name as a skill in the same plugin: the command takes the skill's slot and the skill text never loads (the validator rejects it). A skill that has a command sets `user-invocable: false` in its frontmatter, so the `/` menu lists the command and not the skill as well. Claude still loads such a skill, from the command or from a plain request; only typing the skill's own name is refused. A skill that does not belong in `shipit` gets its own `plugins/<plugin-name>/` with the same layout and its own entry in `.claude-plugin/marketplace.json`; `plugins/obsidian-knowledge-graph/` is the example.

Bundled hooks fire automatically when the user installs the plugin via the marketplace, in every session, for everyone who installs it. Use them only when guaranteed activation matters (e.g., session-start orientation) and keep them silent where they do not apply. See `plugins/shipit/hooks/hooks.json` for a working example. Hooks are not delivered by `npx skills add` or manual copy — only by the plugin install path.

### Naming

- Use `kebab-case` for directory names
- Be descriptive: `code-review/` not `review1/`

### SKILL.md Requirements

- Must include YAML frontmatter with at least `name` and `description`
- `description` should clearly state what the skill does AND when to use it
- Keep `SKILL.md` under 500 lines — use supporting files for detailed content
- Specify `allowed-tools` to limit tool access appropriately
- Set `disable-model-invocation: true` for skills with side effects (deploys, commits, etc.)

### Quality

- Test your skill before submitting (invoke it with `/skill-name` in Claude Code)
- Include examples of expected behavior
- Document any prerequisites or dependencies

### Pre-PR Validation

Every PR runs the [`Validate`](.github/workflows/validate.yml) GitHub Actions workflow, which checks SKILL.md structure, plugin manifests, marketplace consistency, bundled hooks, relative-link integrity, JSON/YAML validity, and the `ship-better-plans` plan linter (its unit tests, and that the bundled example plans pass it). Run the same checks locally before pushing:

```bash
python3 scripts/validate-skills.py --verbose   # SKILL.md frontmatter, plugin layout, marketplace, hooks.json
python3 scripts/check-skill-links.py           # relative links in skills/**/*.md
npx --yes markdownlint-cli2                    # markdown lint (config in .markdownlint-cli2.yaml)
python3 -m unittest discover -s skills/ship-better-plans/tests   # plan linter tests (only if you touched ship-better-plans)
python3 -m unittest discover -s skills/ship-execute/tests        # plan reader tests (only if you touched ship-execute)
```

Each script exits non-zero on failures and prints what to fix.

### Commits

- Write clear, concise commit messages
- One logical change per commit

## Code of Conduct

Be respectful, constructive, and inclusive. We're all here to build better tools together.

## Questions?

Open an issue if you have questions or need help getting started.
