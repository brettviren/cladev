"""Shell completion of stanza and prompt names and of directories.

These run while a command line is being typed, so whatever goes wrong they say nothing.
"""

from __future__ import annotations

import os

import click
from click.shell_completion import CompletionItem

from cladev import compose as _compose


def _items(list_items, ctx: click.Context, dir_param: str) -> list[dict]:
    """What list_items() finds, less names that the shell would split."""
    directory = ctx.params.get(dir_param)
    try:
        items = list_items(directory and os.path.expanduser(directory))
    except Exception:  # a traceback would garble the command line being typed
        return []
    return [i for i in items if not set(i["name"]) & set(" \t\n,")]


def complete_stanzas(ctx: click.Context, param: click.Parameter, incomplete: str) -> list[CompletionItem]:
    """The last name of a comma-separated list of stanzas."""
    before, comma, last = incomplete.rpartition(",")
    given = {n.strip() for n in before.split(",")}
    return [CompletionItem(before + comma + i["name"], help=i["description"] or None)
            for i in _items(_compose.list_stanzas, ctx, "stanzas_dir")
            if i["name"].startswith(last) and i["name"] not in given]


def complete_prompt(ctx: click.Context, param: click.Parameter, incomplete: str) -> list[CompletionItem]:
    return [CompletionItem(i["name"], help=i["description"] or None)
            for i in _items(_compose.list_prompts, ctx, "prompts_dir")
            if i["name"].startswith(incomplete)]


def complete_dir(ctx: click.Context, param: click.Parameter, incomplete: str) -> list[CompletionItem]:
    return [CompletionItem(incomplete, type="dir")]


def complete_file(ctx: click.Context, param: click.Parameter, incomplete: str) -> list[CompletionItem]:
    return [CompletionItem(incomplete, type="file")]
