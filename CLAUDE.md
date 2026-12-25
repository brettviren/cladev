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

<!-- BEGIN KATA (managed by `kata init --with-agents`) -->
Use kata for requested changes, not questions, explanations, or reviews that
change nothing.

Before a change, search for an issue:

    kata search "<one or two distinctive words>" --agent

Search matches every word. Reuse an open issue, or create one:

    kata create "<title>" --body "<what and why>" --idempotency-key <key> --agent

Labels p0 through p4 and labels starting with priority: are rejected; use --priority.

If create reports a look-alike, reuse it unless the work differs (--force-new).
Link related work with --related <ref>, or its parent with --parent <ref>.

Claim before you work:

    kata claim <ref> --if-unowned --ttl 2h --agent

Renew before expiry by claiming again with --ttl, without --if-unowned.
When asked only to record something, create the issue and stop.

Comment only with findings a later reader needs. Pass the text through a
quoted heredoc so the shell leaves backticks and $ alone; replies such as
--reply c:<id> take --body-stdin too:

    kata comment <ref> --body-stdin --agent <<-'EOF'
	<finding>
	EOF

Correct your own comment with kata comment edit <ref> <comment-uid>. Keep
live status in work.attention_msg and an open PR's URL in work.pr_url:

    kata meta set <ref> work.attention_msg "<what remains>"
    kata meta set <ref> work.pr_url <url>

A PR that is open and not merged is unfinished. If you stop before the work is
done, leave the issue open, update work.attention and work.attention_msg, and
run kata label add <ref> needs-review.

Close a done issue that has a PR with --pr <url>; otherwise --commit <sha> or
--test "<command>" is valid evidence.

Close verified work with a message of 40+ characters and evidence.
For work without a PR:

    kata close <ref> --done --message "<what changed and how you verified it>" --test "<command>" --agent

Never run kata delete or kata purge unless the user asks for that exact action.

For subagents, inboxes, attention signals, scheduling, and relationship rules,
run kata quickstart.
<!-- END KATA -->
