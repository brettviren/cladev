Initialize a new full-featured bash script using argc for argument parsing.

Start by running the following to load the argc development reference into context:

```bash
cladev stanzas
cladev compose -s argc,git-local --package PLACEHOLDER --out /dev/stderr
```

(Discard the output path error — the goal is to read the stanza content, not write a file yet.)

Then ask the user for:

1. **Script name** — the filename (e.g. `myscript` or `myscript.sh`; omitting `.sh` is conventional for executable scripts)
2. **One-line description** — used in the `@describe` annotation
3. **Subcommands** — list the subcommands and what each does; if there are none, the script uses top-level options/args only
4. **Global flags/options** — e.g. `--dry-run`, `--verbose`, `--config`
5. **Dependencies** — any PyPI packages needed (the script will be a `uv`-managed PEP 723 script)

Then execute:

```bash
cladev script <name> [dep1 dep2 ...]
cladev compose -s argc,git-local -p <name> -d "<description>" -o CLAUDE.md
```

Show the generated CLAUDE.md.

Then generate the initial script body: replace the uv-generated stub with a properly annotated argc skeleton that includes:
- The `@describe` annotation with the description
- A `# @flag -n --dry-run  Print what would be done without making changes` global flag (if the script does any mutations)
- A `_dry()` helper function
- One annotated stub function per subcommand (or top-level options if no subcommands)
- The `eval "$(argc --argc-eval "$0" "$@")"` dispatch at the end
- `SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"` near the top if the script will reference sibling files

Remind the user of the critical argc gotcha before writing any option annotations: **short option (`-s`) must be listed before long option (`--long`) in every `@option` and `@flag` annotation**.
