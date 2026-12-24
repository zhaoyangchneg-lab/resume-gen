"""把已校验的 JSON 简历渲染成 Markdown 文本。"""

from __future__ import annotations

from typing import Any

from .loader import is_blank

INFO_SEPARATOR = " ｜ "
LABEL_SEPARATOR = " · "
DATE_RANGE_SEPARATOR = " – "
SECTION_ORDER = ("education", "experience", "projects")
ENTRY_PARTS = {
    "education": ("school", "degree", "major"),
    "experience": ("company", "role"),
    "projects": ("name", "role"),
}


def _text(value: Any) -> str:
    """返回可用于渲染的已去除首尾空白文本；非字符串按未填写处理。"""

    return value.strip() if isinstance(value, str) else ""


def _is_empty_entry(entry: dict) -> bool:
    return all(is_blank(value) for value in entry.values())


def _iter_entries(profile: dict, section: str) -> list[dict]:
    """取出对象条目并过滤完全为空的条目。"""

    raw = profile.get(section)
    if not isinstance(raw, list):
        return []
    return [entry for entry in raw if isinstance(entry, dict) and not _is_empty_entry(entry)]


def sort_by_start(entries: list[dict]) -> list[dict]:
    """按 ``start`` 从新到旧稳定排序；返回新列表，不修改入参。"""

    return sorted(entries, key=lambda entry: _text(entry.get("start")), reverse=True)


def _highlights(entry: dict) -> list[str]:
    raw = entry.get("highlights")
    if isinstance(raw, str):
        raw = [raw]
    if not isinstance(raw, list):
        return []
    return [item.strip() for item in raw if isinstance(item, str) and item.strip()]


def _date_range(entry: dict) -> str:
    start = _text(entry.get("start"))
    end = _text(entry.get("end"))
    if end:
        return f"{start}{DATE_RANGE_SEPARATOR}{end}"
    return start


def _heading(parts: list[str], entry: dict) -> str:
    label = LABEL_SEPARATOR.join(part for part in parts if part)
    date = _date_range(entry)
    if label:
        return f"### {label}（{date}）"
    return f"### （{date}）"


def _entry_blocks(entries: list[dict], section: str) -> list[str]:
    blocks: list[str] = []
    for entry in entries:
        parts = [_text(entry.get(field)) for field in ENTRY_PARTS[section]]
        lines = [_heading(parts, entry)]
        if section != "education":
            lines.extend(f"- {item}" for item in _highlights(entry))
        blocks.append("\n".join(lines))
    return blocks


def _section(title: str, entries: list[dict], section: str) -> str | None:
    if not entries:
        return None
    return title + "\n" + "\n\n".join(_entry_blocks(entries, section))


def render(profile: dict) -> str:
    """渲染 Markdown 简历；没有任何可输出内容时返回空字符串。"""

    blocks: list[str] = []

    header_lines: list[str] = []
    name = _text(profile.get("name"))
    if name:
        header_lines.append(f"# {name}")

    contact = profile.get("contact")
    if not isinstance(contact, dict):
        contact = {}
    info_values = [_text(profile.get("title"))]
    info_values.extend(_text(contact.get(key)) for key in ("email", "phone", "location"))
    info_line = INFO_SEPARATOR.join(value for value in info_values if value)
    if info_line:
        header_lines.append(info_line)
    if header_lines:
        blocks.append("\n".join(header_lines))

    summary = _text(profile.get("summary"))
    if summary:
        blocks.append(f"## 摘要\n{summary}")

    sections = (
        ("## 教育", "education"),
        ("## 工作经历", "experience"),
        ("## 项目", "projects"),
    )
    for title, section in sections:
        # 先过滤完全为空的条目，再按 start 稳定倒序，最后渲染。
        entries = sort_by_start(_iter_entries(profile, section))
        section_block = _section(title, entries, section)
        if section_block is not None:
            blocks.append(section_block)

    if not blocks:
        return ""
    return "\n\n".join(blocks) + "\n"
