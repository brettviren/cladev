---
name: click-cli
description: Click-based CLI structure and help conventions
vars: [COMMAND]
---

The main entry is a command line program based on Click:

```
{{COMMAND}} [general-options] <command> [command-options-and-arguments]
```

CLI commands do something and then exit. With some exceptions, every command emits a help message if given neither options nor arguments. An explicit `-h/--help` is accepted by every command and exits ignoring other arguments.
