"""CLI 入口的退出码、错误输出与覆盖行为测试。"""

from __future__ import annotations

import copy
import json

from resume_gen.cli import main
from resume_gen.renderer import render


def test_cli_error_does_not_overwrite(
    full_profile: dict, tmp_path, capsys
) -> None:
    profile = copy.deepcopy(full_profile)
    profile["experience"][1]["start"] = "2023年3月"
    source = tmp_path / "bad.json"
    source.write_text(json.dumps(profile, ensure_ascii=False), encoding="utf-8")
    output = tmp_path / "existing.md"
    before = "KEEP\n"
    output.write_text(before, encoding="utf-8", newline="\n")

    code = main(["--input", str(source), "--output", str(output)])

    captured = capsys.readouterr()
    assert code == 2
    assert "experience[1].start" in captured.err
    assert "YYYY-MM" in captured.err
    assert output.read_text(encoding="utf-8") == before

    # 输出文件不存在时，非法输入同样不能创建它。
    fresh_output = tmp_path / "should_not_exist.md"
    assert main(["--input", str(source), "--output", str(fresh_output)]) == 2
    assert not fresh_output.exists()


def test_cli_default_output_overwrites_silently(
    full_profile: dict, tmp_path, monkeypatch, capsys
) -> None:
    monkeypatch.chdir(tmp_path)
    source = tmp_path / "profile.json"
    source.write_text(json.dumps(full_profile, ensure_ascii=False), encoding="utf-8")
    default_output = tmp_path / "resume.md"
    default_output.write_text("OLD CONTENT\n", encoding="utf-8", newline="\n")

    def forbidden_input(*args, **kwargs):
        raise AssertionError("CLI 不应向用户提问")

    monkeypatch.setattr("builtins.input", forbidden_input)

    code = main(["--input", str(source)])

    captured = capsys.readouterr()
    assert code == 0
    assert captured.out == ""
    assert captured.err == ""
    written = default_output.read_text(encoding="utf-8")
    assert written == render(full_profile)
    assert written != "OLD CONTENT\n"
    assert written.startswith("# 张伟\n后端工程师")

