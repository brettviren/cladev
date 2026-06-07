"""Tests for compose module."""

from cladev.compose import (
    _apply_vars,
    _strip_frontmatter,
    _get_fm_field,
    list_stanzas,
    list_prompts,
    compose,
    render_prompt,
)


def test_strip_frontmatter_removes_yaml_block():
    text = "---\nname: foo\n---\nContent here\n"
    assert _strip_frontmatter(text) == "Content here\n"


def test_strip_frontmatter_passthrough_no_frontmatter():
    text = "Just content\n"
    assert _strip_frontmatter(text) == "Just content\n"


def test_get_fm_field():
    text = "---\nname: my-stanza\ndescription: Does a thing\n---\nBody\n"
    assert _get_fm_field(text, "description") == "Does a thing"
    assert _get_fm_field(text, "name") == "my-stanza"
    assert _get_fm_field(text, "missing") == ""


def test_apply_vars():
    text = "Package is {{PACKAGE}}, command is {{COMMAND}}."
    assert _apply_vars(text, "myapp", "myapp") == "Package is myapp, command is myapp."


def test_list_stanzas_returns_names():
    items = list_stanzas()
    names = [i["name"] for i in items]
    assert "click-cli" in names
    assert "uv" in names
    assert "pytest" in names


def test_list_prompts_returns_names():
    items = list_prompts()
    names = [i["name"] for i in items]
    assert "build-first" in names
    assert "followup" in names


def test_compose_basic():
    content = compose(["uv"], "mypkg", "mycmd")
    assert "mypkg" in content
    assert "mycmd" in content
    assert "uv sync" in content


def test_compose_with_description():
    content = compose(["uv"], "mypkg", "mycmd", description="Does X")
    assert content.startswith("# mypkg")
    assert "Does X" in content


def test_render_prompt_substitution():
    content = render_prompt("followup", "mypkg", "mycmd")
    assert "mypkg" in content
    assert "{{PACKAGE}}" not in content
