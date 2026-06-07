---
name: xdg-config
description: XDG-based config file location with layered config (env vars, file, CLI)
vars: [PACKAGE, COMMAND]
---

{{PACKAGE}} follows freedesktop's XDG convention to locate configuration files, hold state, and use file cache. It accepts a `config.toml` on the command line or looks for one at `~/.config/{{PACKAGE}}/config.toml`. Configuration is layered in last-one-wins order: environment variables → config file → command line options.
