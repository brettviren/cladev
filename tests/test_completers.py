"""Tests for the shell completion of values."""

import pytest
from click.shell_completion import ShellComplete

from cladev.cli import cli


def complete(*args, incomplete=""):
    return ShellComplete(cli, {}, "cladev", "").get_completions(list(args), incomplete)


def values(*args, incomplete=""):
    return [i.value for i in complete(*args, incomplete=incomplete)]


@pytest.fixture(autouse=True)
def conf(tmp_path, monkeypatch):
    for var in ("CLADEV_STANZAS_DIR", "CLADEV_PROMPTS_DIR"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "conf"))
    return tmp_path / "conf" / "cladev" / "config.toml"


@pytest.fixture
def mine(tmp_path):
    d = tmp_path / "mine"
    d.mkdir()
    (d / "one.md").write_text("---\nname: one\ndescription: The first\n---\nBody\n")
    (d / "two.md").write_text("Body\n")
    (d / "has space.md").write_text("Body\n")
    return d


def test_stanzas_of_package(conf):
    assert {"uv", "pytest"} <= set(values("compose", "-s"))
    assert values("compose", "--stanzas", incomplete="uv,py") == ["uv,pytest"]
    assert "uv,uv" not in values("compose", "-s", incomplete="uv,")
    assert not conf.parent.exists()


def test_stanzas_dir(conf, mine, monkeypatch):
    items = complete("compose", "--stanzas-dir", str(mine), "-s")
    assert [(i.value, i.help) for i in items] == [("one", "The first"), ("two", None)]
    assert values("compose", "--stanzas-dir", "~/mine", "-s") == ["one", "two"]
    monkeypatch.setenv("CLADEV_STANZAS_DIR", str(mine))
    assert values("compose", "-s", incomplete="o") == ["one"]
    monkeypatch.delenv("CLADEV_STANZAS_DIR")
    conf.parent.mkdir(parents=True)
    conf.write_text(f'stanzas_dir = "{mine}"\n')
    assert values("compose", "-s") == ["one", "two"]


def test_prompts(mine):
    assert values("prompt", incomplete="b") == ["build-first"]
    assert values("prompt", "--prompts-dir", str(mine)) == ["one", "two"]
    assert values("prompt", "one") == []


def test_broken(conf, tmp_path, capfd):
    assert values("prompt", "--prompts-dir", str(tmp_path / "none")) == []
    conf.parent.mkdir(parents=True)
    conf.write_text("not [valid toml")
    assert values("prompt") == values("compose", "-s") == []
    assert capfd.readouterr() == ("", "")


def test_paths():
    assert [i.type for i in complete("compose", "--stanzas-dir")] == ["dir"]
    assert [i.type for i in complete("compose", "-o")] == ["file"]
    assert [i.type for i in complete("script")] == ["file"]
    assert [i.type for i in complete("project")] == ["dir"]
