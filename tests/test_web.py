"""本地 Web 界面渲染 API 与 HTTP 服务的测试。"""

from __future__ import annotations

import copy
import json
import threading
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from resume_gen.renderer import render
from resume_gen.web import make_server, render_payload


def test_web_render_valid_profile(full_profile: dict) -> None:
    status, body = render_payload({"profile": full_profile})

    assert status == 200
    assert body["ok"] is True
    assert body["markdown"] == render(full_profile)
    assert body["bytes"] == len(body["markdown"].encode("utf-8"))
    assert body["lines"] == body["markdown"].count("\n")

    # 空的 profile 是合法输入：返回空 Markdown 与 0 字节。
    empty_status, empty_body = render_payload({"profile": {}})
    assert empty_status == 200
    assert empty_body["ok"] is True
    assert empty_body["markdown"] == ""
    assert empty_body["bytes"] == 0


def test_web_render_reports_validation_errors(full_profile: dict) -> None:
    profile = copy.deepcopy(full_profile)
    profile["experience"][1]["start"] = "2023年3月"

    status, body = render_payload({"profile": profile})

    assert status == 400
    assert body["ok"] is False
    assert "markdown" not in body
    assert any(
        "experience[1].start" in message and "YYYY-MM" in message
        for message in body["errors"]
    )


def test_web_render_rejects_malformed_payload() -> None:
    for payload in (None, [], {}, {"profile": []}, "not-a-dict"):
        status, body = render_payload(payload)
        assert status == 400
        assert body["ok"] is False
        assert body["errors"]


def test_web_http_end_to_end(full_profile: dict) -> None:
    server = make_server("127.0.0.1", 0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"

    try:
        # 首页与静态资源
        with urlopen(base + "/", timeout=5) as response:
            html = response.read().decode("utf-8")
            assert response.status == 200
            assert "Markdown 简历生成器" in html
            assert "/app.js" in html
            assert "/style.css" in html
        for path in ("/app.js", "/style.css", "/favicon.svg", "/api/sample", "/api/health"):
            with urlopen(base + path, timeout=5) as response:
                assert response.status == 200
                assert response.read()

        # 合法资料 → 与 CLI 同源的 Markdown
        payload = json.dumps({"profile": full_profile}, ensure_ascii=False).encode("utf-8")
        request = Request(
            base + "/api/render",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=5) as response:
            assert response.status == 200
            data = json.loads(response.read().decode("utf-8"))
            assert data["ok"] is True
            assert data["markdown"] == render(full_profile)

        # 非法资料 → HTTP 400 + 统一校验错误消息
        bad_profile = copy.deepcopy(full_profile)
        bad_profile["experience"][1]["start"] = "2023年3月"
        bad_payload = json.dumps({"profile": bad_profile}, ensure_ascii=False).encode("utf-8")
        bad_request = Request(
            base + "/api/render",
            data=bad_payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(HTTPError) as excinfo:
            urlopen(bad_request, timeout=5)
        assert excinfo.value.code == 400
        error_body = json.loads(excinfo.value.read().decode("utf-8"))
        assert error_body["ok"] is False
        assert any("experience[1].start" in item for item in error_body["errors"])
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)

