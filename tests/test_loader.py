"""loader 的校验规则测试。"""

from __future__ import annotations

import copy

import pytest

from resume_gen.loader import ValidationError, validate_profile


def test_invalid_start_report_path(full_profile: dict) -> None:
    profile = copy.deepcopy(full_profile)
    profile["experience"][1]["start"] = "2023年3月"

    with pytest.raises(ValidationError) as excinfo:
        validate_profile(profile)

    assert any(
        "experience[1].start" in message and "YYYY-MM" in message
        for message in excinfo.value.errors
    )
    assert all(message.startswith("resume_gen: 输入错误: ") for message in excinfo.value.errors)


def test_invalid_month_13(full_profile: dict) -> None:
    profile = copy.deepcopy(full_profile)
    profile["experience"][1]["start"] = "2023-13"
    with pytest.raises(ValidationError) as excinfo:
        validate_profile(profile)
    assert any(
        "experience[1].start" in message and "YYYY-MM" in message
        for message in excinfo.value.errors
    )

    # end 只允许 YYYY-MM 或 "至今"；完整日期非法。
    profile_bad_end = copy.deepcopy(full_profile)
    profile_bad_end["education"][0]["end"] = "2023-06-01"
    with pytest.raises(ValidationError) as excinfo_end:
        validate_profile(profile_bad_end)
    assert any(
        "education[0].end" in message and "YYYY-MM" in message
        for message in excinfo_end.value.errors
    )

    # "至今" 是合法的 end。
    profile_ok = copy.deepcopy(full_profile)
    profile_ok["education"][0]["end"] = "至今"
    assert validate_profile(profile_ok) is profile_ok

    # 同一份输入里的多类错误应尽量全部收集，而不是只报第一条。
    profile_many = copy.deepcopy(full_profile)
    profile_many["experience"][1]["start"] = "2023-13"
    profile_many["projects"][0]["end"] = "2023-06-01"
    with pytest.raises(ValidationError) as excinfo_many:
        validate_profile(profile_many)
    assert any("experience[1].start" in m for m in excinfo_many.value.errors)
    assert any("projects[0].end" in m for m in excinfo_many.value.errors)

