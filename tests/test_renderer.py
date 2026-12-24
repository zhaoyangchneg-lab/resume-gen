"""renderer 的渲染规则测试。"""

from __future__ import annotations

import copy

from resume_gen.renderer import render, sort_by_start


def test_full_profile_section_order(full_profile: dict) -> None:
    text = render(full_profile)
    markers = [
        "# 张伟",
        "后端工程师 ｜ zhangwei@example.com ｜ 138-0000-0000 ｜ 上海",
        "## 摘要",
        "## 教育",
        "## 工作经历",
        "## 项目",
    ]
    positions = [text.index(marker) for marker in markers]
    assert positions == sorted(positions)
    assert text.startswith("# 张伟\n后端工程师")
    assert text.endswith("\n")
    assert not text.endswith("\n\n")
    assert "### 华东师范大学 · 本科 · 计算机科学与技术（2015-09 – 2019-06）" in text
    assert "### 云帆数据 · 高级后端工程师（2021-03 – 至今）" in text
    assert "- 负责订单服务重构，接口延迟下降 30%" in text


def test_hide_empty_sections(full_profile: dict) -> None:
    profile = copy.deepcopy(full_profile)
    profile["projects"] = []
    profile["summary"] = "   "
    text = render(profile)
    assert "## 项目" not in text
    assert "## 摘要" not in text
    assert "暂无" not in text
    # 整份简历没有任何可输出内容时，返回空字符串。
    assert render({}) == ""
    assert render({"name": "  ", "education": [], "experience": [{}], "projects": None}) == ""


def test_contact_single_email() -> None:
    text = render({"name": "李娜", "contact": {"email": "lina@example.com"}})
    lines = text.splitlines()
    assert lines[0] == "# 李娜"
    assert lines[1] == "lina@example.com"
    assert "｜" not in lines[1]
    # 连姓名也没有时，顶部信息行就是第一行，且没有多余分隔符。
    assert render({"contact": {"email": "lina@example.com"}}) == "lina@example.com\n"


def test_stable_desc_sort(full_profile: dict) -> None:
    entries = full_profile["experience"]
    assert [entry["start"] for entry in entries] == ["2020-01", "2021-03", "2020-01"]

    ordered = sort_by_start(entries)
    # 2021-03 最前；两条 2020-01 保持输入顺序（id 可证明是原对象且未重排输入列表）。
    assert [id(entry) for entry in ordered] == [id(entries[1]), id(entries[0]), id(entries[2])]
    assert [entry["company"] for entry in ordered] == ["云帆数据", "星河科技", "晨光软件"]
    assert [entry["company"] for entry in entries] == ["星河科技", "云帆数据", "晨光软件"]

    text = render(full_profile)
    assert text.index("云帆数据") < text.index("星河科技") < text.index("晨光软件")
    assert text.index("### 云帆数据 · 高级后端工程师（2021-03 – 至今）") < text.index(
        "### 星河科技 · 后端工程师（2020-01 – 2020-12）"
    )

