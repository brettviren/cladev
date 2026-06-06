Initialize a new Python package with scaffold and CLAUDE.md.

Ask the user for the following, then proceed without further confirmation:

1. **Package name** — Python identifier (e.g. `mypackage`)
2. **CLI command name** — defaults to package name if the same
3. **One-line description** — used in CLAUDE.md header
4. **Stanzas to include** — run `pyinit stanzas` to show the list, then ask. Suggest at minimum: `uv,click-cli,code-layering`. Offer others based on what the user describes.
5. **Beads for task tracking?** — if yes, add `beads` stanza
6. **Git policy** — local-only commits (add `git-local` stanza) or skip

Then execute in order:

```bash
pyinit project <name>
pyinit compose --stanzas <list> --package <name> --command <cmd> --description "<desc>" --out <name>/CLAUDE.md
```

Show the contents of the generated CLAUDE.md. Then offer an initial prompt template:
- Complex design with open questions → `pyinit prompt design-first --package <name>`
- Straightforward implementation → `pyinit prompt build-first --package <name>`

Display the chosen prompt template and instruct the user to fill in the bracketed placeholder with their design.
