"""Tests for the completions command."""

from click.testing import CliRunner

from cladev.cli import cli


def test_completions_command(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "conf"))
    # A broken config must not stop completions from being generated.
    (tmp_path / "conf" / "cladev").mkdir(parents=True)
    (tmp_path / "conf" / "cladev" / "config.toml").write_text("not [valid toml")
    invoke = CliRunner().invoke

    res = invoke(cli, ["completions", "-s", "bash"])
    assert res.exit_code == 0, res.output
    assert "_CLADEV_COMPLETE=bash_complete" in res.output

    out = tmp_path / "x" / "_cladev"
    assert invoke(cli, ["completions", "-s", "zsh", "-o", str(out)]).exit_code == 0
    assert out.read_text().startswith("#compdef cladev")
    res = invoke(cli, ["completions", "-s", "zsh", "-o", str(out)])
    assert res.exit_code != 0 and "--force" in res.output
    assert invoke(cli, ["completions", "-s", "zsh", "-o", str(out), "-f"]).exit_code == 0

    res = invoke(cli, ["completions", "-s", "fish", "-i"])
    path = tmp_path / "conf" / "fish" / "completions" / "cladev.fish"
    assert res.exit_code == 0 and res.output.strip() == str(path)
    assert "fish_complete" in path.read_text()
    assert invoke(cli, ["completions", "-s", "fish", "-i"]).exit_code != 0

    res = invoke(cli, ["completions", "-s", "bash", "-i"])
    assert res.output.strip() == str(tmp_path / "data" / "bash-completion" / "completions" / "cladev")
