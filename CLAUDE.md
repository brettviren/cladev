# cladev — operationalize common patterns in Claude-based development

cladev is a Python package providing composable stanzas, prompt templates, and Claude Code commands for consistent single-script or package development in Python and Bash.

## Project structure

- `src/cladev/` — Python package source
  - `cli.py` — Click CLI entry point (`cladev` command group)
  - `scaffold.py` — business logic for `script` and `project` subcommands
  - `compose.py` — business logic for stanza/prompt loading and composition
  - `install.py` — business logic for `cladev setup`
  - `completers.py` — shell completion of stanza and prompt names
  - `completions.py` — the `completions` command (same file in several packages; do not edit here alone)
  - `stanzas/` — composable CLAUDE.md fragment files (package data)
  - `prompts/` — initial prompt template files (package data)
  - `commands/` — Claude Code command files (package data, installed by `cladev setup`)
- `commands/` — canonical source for Claude Code slash command `.md` files

**Important:** `commands/*.md` and `src/cladev/commands/*.md` are separate copies that must
be kept in sync. Edit `commands/` (the canonical source), then copy to `src/cladev/commands/`:
```bash
cp commands/*.md src/cladev/commands/
```
`cladev setup` installs from the package data (`src/cladev/commands/`). The project's own
`.claude/commands/` symlinks to `commands/` for live editing during development.
- `tests/` — unit tests

## Using cladev

```
cladev stanzas                                       # list available stanzas
cladev project myapp click rich                      # scaffold a package + deps
cladev compose -s uv,click-cli,code-layering \
               -p myapp -d "Does X" -o myapp/CLAUDE.md
cladev prompt build-first -p myapp                  # show prompt template
cladev prompt --list                                 # list available prompts
```

Stanza variables: `{{PACKAGE}}` and `{{COMMAND}}` are substituted via `--package` and `--command`. `--command` defaults to `--package` when omitted.

The `--dry-run / -n` flag is available on all subcommands.

## Stanza and prompt format

Stanza files live in `src/cladev/stanzas/<name>.md`; prompt files in `src/cladev/prompts/<name>.md`. Both use YAML frontmatter:

```markdown
---
name: my-stanza
description: One-line description shown in cladev stanzas
vars: [PACKAGE, COMMAND]   # which {{VAR}} placeholders appear in the body
---

Content using {{PACKAGE}} and {{COMMAND}} placeholders...
```

The frontmatter is stripped before inclusion in the assembled CLAUDE.md.

## Installing Claude Code commands

Copy or symlink from `commands/` into `~/.claude/commands/` for user-global access, or into `.claude/commands/` within a specific project for per-project scope:

```bash
ln -s /path/to/cladev/commands/pkg-init.md ~/.claude/commands/
ln -s /path/to/cladev/commands/pkg-compose.md ~/.claude/commands/
```

After symlinking, invoke as `/pkg-init` or `/pkg-compose` inside any Claude Code session.

## Configuration

Override stanza and prompt search paths via CLI options (`--stanzas-dir`, `--prompts-dir`), environment variables (`CLADEV_STANZAS_DIR`, `CLADEV_PROMPTS_DIR`), or `~/.config/cladev/config.toml`. Resolution order: CLI option → env var → config file → package data default (inside the installed package).

## Code structure

`cli.py` contains only Click decorators and argument parsing — no data logic. `scaffold.py` implements script and project creation. `compose.py` implements stanza/prompt file loading, frontmatter parsing, variable substitution, and assembly. Keep these layers separate.

---

The main entry is a command line program based on Click:

```
cladev [general-options] <command> [command-options-and-arguments]
```

CLI commands do something and then exit. With some exceptions, every command emits a help message if given neither options nor arguments. An explicit `-h/--help` is accepted by every command and exits ignoring other arguments.

The implementation is well factored and layered. CLI and UI modules contain no data processing logic; that logic lives in separate Python modules. As new functionality is added or reused across commands, it is factored out — follow DRY, not copy-paste.

cladev uses `uv` for development.

```
uv sync              # update development area after changes to pyproject.toml
uv run pytest        # run unit tests
uv run cladev        # run CLI
```

cladev follows freedesktop's XDG convention to locate configuration files, hold state, and use file cache. It accepts a `config.toml` on the command line or looks for one at `~/.config/cladev/config.toml`. Configuration is layered in last-one-wins order: environment variables → config file → command line options.

Tests live in `tests/` and run with `uv run pytest`. Write tests for new functionality. Keep tests focused and independent; avoid mocking internals.
