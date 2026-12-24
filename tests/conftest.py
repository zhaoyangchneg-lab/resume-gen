"""测试公共夹具：只读取仓库内的虚构样例，不访问网络。"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


@pytest.fixture
def full_profile() -> dict:
    return json.loads((EXAMPLES / "profile_full.json").read_text(encoding="utf-8"))


@pytest.fixture
def minimal_profile() -> dict:
    return json.loads((EXAMPLES / "profile_minimal.json").read_text(encoding="utf-8"))

