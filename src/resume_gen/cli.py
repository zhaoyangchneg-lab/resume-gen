"""resume_gen 的命令行入口：解析参数 → 读取校验 → 渲染 → 写文件。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .loader import ValidationError, load_profile, validate_profile
from .renderer import render


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="resume_gen",
        description="读取 JSON 个人资料，生成 Markdown 简历；输入非法时不写入、不覆盖输出文件。",
    )
    parser.add_argument("--input", required=True, type=Path, help="输入 JSON 文件的路径")
    parser.add_argument(
        "--output",
        default=Path("resume.md"),
        type=Path,
        help="输出 Markdown 文件路径（默认当前目录 resume.md，已存在则直接覆盖）",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        profile = load_profile(args.input)
        validate_profile(profile)
        markdown = render(profile)
        # 只有全部校验通过并且渲染完成后，才打开输出文件。
        with args.output.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(markdown)
    except ValidationError as exc:
        for message in exc.errors:
            print(message, file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"resume_gen: 输入错误: {exc}", file=sys.stderr)
        return 2
    return 0

