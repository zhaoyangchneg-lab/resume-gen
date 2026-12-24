"""读取简历 JSON，并收集、报告所有契约校验错误。"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

DATE_PATTERN = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
PRESENT_END = "至今"

TEXT_FIELDS = ("name", "title", "summary")
LIST_FIELDS = ("education", "experience", "projects")
CONTACT_FIELDS = ("email", "phone", "location")

ENTRY_TEXT_FIELDS: dict[str, tuple[str, ...]] = {
    "education": ("school", "degree", "major"),
    "experience": ("company", "role"),
    "projects": ("name", "role"),
}
HIGHLIGHT_FIELDS = ("experience", "projects")


class ValidationError(Exception):
    """输入不合法时抛出；``errors`` 保存逐条可直接打印到 stderr 的错误信息。"""

    def __init__(self, errors: list[str]):
        self.errors = list(errors)
        super().__init__("\n".join(self.errors))


def is_blank(value: Any) -> bool:
    """统一的“未填写”判断：None、空串、纯空白串、空数组、空对象。"""

    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, dict)):
        return len(value) == 0
    return False


def _format_value(value: Any) -> str:
    """把 JSON 值格式化成错误消息里的 ``<值>`` 部分。"""

    try:
        return json.dumps(value, ensure_ascii=False)
    except (TypeError, ValueError):
        return repr(value)


def _error(path: str, value: Any, expected: str) -> str:
    return f"resume_gen: 输入错误: {path} = {_format_value(value)}，期望格式 {expected}"


def _is_empty_entry(entry: dict) -> bool:
    return all(is_blank(value) for value in entry.values())


def _validate_highlights(entry: dict, section: str, index: int, errors: list[str]) -> None:
    raw = entry.get("highlights")
    if raw is None or isinstance(raw, str):
        # 单个字符串视为单元素列表；None 表示未提供。
        return
    if isinstance(raw, list):
        for item_index, item in enumerate(raw):
            if item is None or isinstance(item, str):
                continue
            errors.append(
                _error(f"{section}[{index}].highlights[{item_index}]", item, "字符串或 null")
            )
        return
    errors.append(_error(f"{section}[{index}].highlights", raw, "字符串数组或单个字符串"))


def validate_profile(profile: object) -> dict:
    """校验 JSON 简历并返回原对象；收集全部错误后一次性抛出 ``ValidationError``。"""

    if not isinstance(profile, dict):
        raise ValidationError([_error("<顶层>", profile, "对象")])

    errors: list[str] = []

    for field in TEXT_FIELDS:
        value = profile.get(field)
        if value is not None and not isinstance(value, str):
            errors.append(_error(field, value, "字符串或 null"))

    contact = profile.get("contact")
    if contact is not None and not isinstance(contact, dict):
        errors.append(_error("contact", contact, "对象或 null"))
    elif isinstance(contact, dict):
        for key in CONTACT_FIELDS:
            value = contact.get(key)
            if value is not None and not isinstance(value, str):
                errors.append(_error(f"contact.{key}", value, "字符串或 null"))

    for section in LIST_FIELDS:
        entries = profile.get(section)
        if entries is None:
            continue
        if not isinstance(entries, list):
            errors.append(_error(section, entries, "数组或 null"))
            continue

        for index, entry in enumerate(entries):
            entry_path = f"{section}[{index}]"
            if not isinstance(entry, dict):
                errors.append(_error(entry_path, entry, "对象"))
                continue
            # 完全为空的条目整条忽略，不校验。
            if _is_empty_entry(entry):
                continue

            start = entry.get("start")
            if not isinstance(start, str) or DATE_PATTERN.fullmatch(start) is None:
                errors.append(_error(f"{entry_path}.start", start, "YYYY-MM"))

            end = entry.get("end")
            if not is_blank(end):
                if not isinstance(end, str) or (
                    end != PRESENT_END and DATE_PATTERN.fullmatch(end) is None
                ):
                    errors.append(_error(f"{entry_path}.end", end, "YYYY-MM 或 至今"))

            for field in ENTRY_TEXT_FIELDS[section]:
                value = entry.get(field)
                if value is not None and not isinstance(value, str):
                    errors.append(_error(f"{entry_path}.{field}", value, "字符串或 null"))

            if section in HIGHLIGHT_FIELDS:
                _validate_highlights(entry, section, index, errors)

    if errors:
        raise ValidationError(errors)
    return profile


def load_profile(path: Path) -> dict:
    """读取 UTF-8 JSON 文件；文件、编码、JSON 语法或顶层类型错误转为 ``ValidationError``。"""

    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise ValidationError([f"resume_gen: 输入错误: 无法读取输入文件 {path}: {exc}"]) from exc
    except UnicodeDecodeError as exc:
        raise ValidationError([f"resume_gen: 输入错误: 输入文件 {path} 不是 UTF-8 编码: {exc}"]) from exc

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValidationError(
            [f"resume_gen: 输入错误: 输入文件 {path} 不是合法的 JSON（第 {exc.lineno} 行第 {exc.colno} 列）: {exc.msg}"]
        ) from exc

    if not isinstance(data, dict):
        raise ValidationError([_error("<顶层>", data, "对象")])
    return data

