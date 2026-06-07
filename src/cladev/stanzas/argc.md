---
name: argc
description: argc bash argument parsing - annotations, dispatch, variable naming, gotchas
vars: []
---

This script uses `argc` for CLI argument parsing. argc reads annotated comments to define subcommands, options, flags, and positional arguments, then generates the dispatch and variable-binding code via `eval "$(argc --argc-eval "$0" "$@")"` at the end of the script.

## Script skeleton

```bash
#!/usr/bin/env bash
# @describe One-line description of the script.
# @flag -n --dry-run  Print what would be done without making changes

# @cmd Description of this subcommand.
# @option -o --output  Output file path
# @arg name!           Required positional argument
mycommand() {
    _dry && echo "[dry-run] would process: ${argc_name}" && return 0
    echo "output=${argc_output:-} name=${argc_name}"
}

_dry() { [[ "${argc_dry_run:-0}" -eq 1 ]]; }

eval "$(argc --argc-eval "$0" "$@")"
```

## Annotation reference

| Annotation | Scope | Purpose |
|---|---|---|
| `# @describe text` | top-level | Script description (shown in `--help`) |
| `# @cmd text` | above function | Marks function as a subcommand |
| `# @option -s --long  Desc` | above function | Option accepting a value |
| `# @flag -f --long  Desc` | above function | Boolean flag (0/1) |
| `# @arg name!` | above function | Required positional argument |
| `# @arg name*` | above function | Zero-or-more positional arguments (array) |

## Critical gotcha: short option must come BEFORE long option

argc silently ignores the short name if the long name is listed first:

```bash
# CORRECT — short (-s) before long (--stanzas)
# @option -s --stanzas  Comma-separated names
# @flag   -n --dry-run  Print without changes

# WRONG — -s and -n will be treated as description text, not aliases
# @option --stanzas -s  Comma-separated names
# @flag   --dry-run -n  Print without changes
```

This is the single most common argc mistake and produces no error — the long option works but `-s` is rejected as "unexpected argument".

## Variable naming

- Hyphens in names become underscores: `--dry-run` → `argc_dry_run`, `--output-dir` → `argc_output_dir`
- Options: empty string when not given — use `${argc_output:-default}`
- Flags: `0` when absent, `1` when present — check with `[[ "${argc_verbose:-0}" -eq 1 ]]`
- Multiple-value args (`name*`): bash array, access as `"${argc_name[@]}"`

## Dispatch and auto-detection

The `eval` at the end handles all routing. If you add a preamble `case` statement for auto-detecting subcommands from positional arguments (e.g., inferring `script` vs `project` from whether the arg is a file or directory), list every known subcommand name explicitly in the case before the file/directory check:

```bash
case "${1:-}" in
    known-cmd-a|known-cmd-b)
        ;;  # fall through to argc
    *)
        # auto-detect logic here
        if [[ -f "${1:-}" ]]; then
            set -- file-cmd "$@"
        elif [[ -d "${1:-}" ]]; then
            set -- dir-cmd "$@"
        fi
        ;;
esac
eval "$(argc --argc-eval "$0" "$@")"
```

Without explicit listing, a subcommand whose name matches a directory in the working directory will be misidentified as a `project`-style arg.

## Useful argc utilities

```bash
argc --argc-export ./myscript   # dump parsed command structure as JSON (debugging)
argc --argc-build ./myscript    # generate standalone bash with no argc dependency
argc --argc-completions fish ./myscript  # generate shell completions
```
