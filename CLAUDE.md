# python-package-template

A meta-package providing composable stanzas, prompt templates, and Claude Code commands for consistent Python package development.

## Structure

- `pyinit` — extended scaffolding script (bash + `argc`); idempotent
- `stanzas/` — composable CLAUDE.md fragments (Markdown with YAML frontmatter)
- `prompts/` — initial prompt templates for new sessions
- `commands/` — Claude Code custom slash command definitions

## Using pyinit

```
pyinit stanzas                                       # list available stanzas
pyinit project myapp click rich                      # scaffold a package + deps
pyinit compose -s uv,click-cli,code-layering \
               -p myapp -d "Does X" -o myapp/CLAUDE.md
pyinit prompt build-first -p myapp                  # show prompt template
pyinit prompt --list                                 # list available prompts
```

Stanza variables: `{{PACKAGE}}` and `{{COMMAND}}` are substituted via `--package` and `--command`. `--command` defaults to `--package` when omitted.

The `--dry-run / -n` flag is available on all subcommands.

## Installing Claude Code commands

Copy or symlink from `commands/` to `~/.claude/commands/` for user-global access:

```bash
ln -s /path/to/python-package-template/commands/pkg-init.md ~/.claude/commands/
ln -s /path/to/python-package-template/commands/pkg-compose.md ~/.claude/commands/
```

Or into `.claude/commands/` within a specific project for per-project scope. After symlinking, invoke as `/pkg-init` or `/pkg-compose` inside any Claude Code session.

## Typical new-project workflow

```
/pkg-init              # interactive: scaffolds project, writes CLAUDE.md, shows prompt
```

Then paste the generated prompt (filled in) as the first message of the new session.

For follow-up sessions in an existing project:

```
pyinit prompt followup -p myapp
```

## Adding stanzas

Create `stanzas/<name>.md` with YAML frontmatter:

```markdown
---
name: my-stanza
description: One-line description shown in pyinit stanzas
vars: [PACKAGE, COMMAND]   # informational: which {{VAR}} placeholders are used
---

Content using {{PACKAGE}} and {{COMMAND}} placeholders...
```

Stanza files are plain Markdown. The frontmatter is stripped before inclusion in the assembled CLAUDE.md.

## Adding prompts

Create `prompts/<name>.md` with the same frontmatter format. The same `{{PACKAGE}}` / `{{COMMAND}}` substitution applies.

## Extending pyinit

`pyinit` is a bash script using `argc` for argument parsing. Each subcommand is a bash function annotated with `@cmd`, `@option`, `@arg`, and `@flag` comments. Add new subcommands by adding annotated functions, then register the subcommand name in the `case` dispatch block at the bottom of the script.

The `SCRIPT_DIR` variable points to the directory containing `pyinit`, which is where `stanzas/` and `prompts/` are resolved by default. Override with `PYINIT_STANZAS_DIR` or `PYINIT_PROMPTS_DIR` environment variables, or per-invocation with `--stanzas-dir` / `--prompts-dir` options.
