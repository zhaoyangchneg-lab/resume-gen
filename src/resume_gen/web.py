"""resume_gen 的本地 Web 界面与渲染 API。

只使用 Python 3.12 标准库。默认仅监听 127.0.0.1，数据不会离开本机。

运行：
    python -m resume_gen.web
    python -m resume_gen.web --port 8765 --open
"""

from __future__ import annotations

import argparse
import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Sequence
from urllib.parse import urlsplit

from .loader import ValidationError, validate_profile
from .renderer import render

PACKAGE_DIR = Path(__file__).resolve().parent
ASSET_DIR = PACKAGE_DIR / "web_assets"
MAX_REQUEST_BYTES = 1_000_000
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765

STATIC_ROUTES: dict[str, tuple[str, str]] = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/favicon.svg": ("favicon.svg", "image/svg+xml"),
}

HTML_SECURITY_POLICY = (
    "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
    "script-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'"
)


def render_payload(payload: object) -> tuple[int, dict[str, object]]:
    """校验 ``{"profile": ...}`` 请求体并返回 (HTTP 状态码, JSON 响应体)。

    这是 Web 层核心的纯函数，便于单元测试；与 CLI 共用 validate_profile / render。
    """

    if not isinstance(payload, dict) or "profile" not in payload:
        return 400, {
            "ok": False,
            "errors": ["请求体必须是 JSON 对象，并包含 profile 字段。"],
        }

    profile = payload["profile"]
    try:
        validate_profile(profile)
        markdown = render(profile)  # type: ignore[arg-type]  # validate_profile 已保证是 dict
    except ValidationError as exc:
        return 400, {"ok": False, "errors": exc.errors}

    return 200, {
        "ok": True,
        "markdown": markdown,
        "bytes": len(markdown.encode("utf-8")),
        "lines": markdown.count("\n"),
    }


class ResumeRequestHandler(BaseHTTPRequestHandler):
    """提供静态资源、示例数据与 /api/render、/api/health。"""

    server_version = "resume-gen-web/0.1"
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        """保持终端安静；启动提示由 ``main`` 输出。"""

    def _send_bytes(
        self,
        status: int,
        data: bytes,
        content_type: str,
        *,
        cache_control: str = "no-store",
    ) -> None:
        try:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", cache_control)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            if content_type.startswith("text/html"):
                self.send_header("Content-Security-Policy", HTML_SECURITY_POLICY)
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            # 浏览器取消请求（例如关闭标签页）属于正常情况。
            pass

    def _send_json(self, status: int, payload: dict[str, object]) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send_bytes(status, data, "application/json; charset=utf-8")

    def do_GET(self) -> None:  # noqa: N802 (http.server API)
        path = urlsplit(self.path).path
        if path in STATIC_ROUTES:
            filename, content_type = STATIC_ROUTES[path]
            try:
                data = (ASSET_DIR / filename).read_bytes()
            except OSError:
                self._send_json(500, {"ok": False, "errors": ["静态资源缺失，请完整安装项目文件。"]})
                return
            self._send_bytes(200, data, content_type)
            return

        if path == "/api/sample":
            try:
                data = (ASSET_DIR / "sample_profile.json").read_bytes()
            except OSError:
                self._send_json(500, {"ok": False, "errors": ["示例资料缺失。"]})
                return
            self._send_bytes(200, data, "application/json; charset=utf-8")
            return

        if path == "/api/health":
            self._send_json(200, {"ok": True, "service": "resume-gen-web"})
            return

        self._send_json(404, {"ok": False, "errors": ["Not found"]})

    def do_POST(self) -> None:  # noqa: N802 (http.server API)
        path = urlsplit(self.path).path
        if path != "/api/render":
            self._send_json(404, {"ok": False, "errors": ["Not found"]})
            return

        content_type = self.headers.get("Content-Type", "")
        if not content_type.lower().startswith("application/json"):
            self._send_json(415, {"ok": False, "errors": ["Content-Type 必须是 application/json。"]})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0:
            self._send_json(400, {"ok": False, "errors": ["请求体为空。"]})
            return
        if length > MAX_REQUEST_BYTES:
            self._send_json(413, {"ok": False, "errors": ["请求体过大（上限 1 MB）。"]})
            return

        raw_body = self.rfile.read(length)
        try:
            payload = json.loads(raw_body.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(400, {"ok": False, "errors": ["请求体不是合法的 UTF-8 JSON。"]})
            return

        status, response = render_payload(payload)
        self._send_json(status, response)


def make_server(host: str = DEFAULT_HOST, port: int = DEFAULT_PORT) -> ThreadingHTTPServer:
    """创建 HTTP 服务；port=0 时由系统分配可用端口（用于测试）。"""

    return ThreadingHTTPServer((host, port), ResumeRequestHandler)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m resume_gen.web",
        description="启动 Markdown 简历生成器的本地 Web 界面（纯标准库，默认只监听本机）。",
    )
    parser.add_argument("--host", default=DEFAULT_HOST, help="监听地址（默认 127.0.0.1）")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="监听端口（默认 8765）")
    parser.add_argument("--open", action="store_true", dest="open_browser", help="启动后在默认浏览器打开")
    args = parser.parse_args(argv)

    if not 0 <= args.port <= 65535:
        parser.error("--port 必须在 0 到 65535 之间")

    try:
        server = make_server(args.host, args.port)
    except OSError as exc:
        print(f"无法启动 Web 服务：{exc}", file=sys.stderr)
        return 1

    display_host = "127.0.0.1" if args.host in {"0.0.0.0", "::"} else args.host
    url = f"http://{display_host}:{server.server_port}/"
    print(f"resume_gen Web 界面已启动：{url}", flush=True)
    print("按 Ctrl+C 停止。", flush=True)
    if args.open_browser:
        webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nWeb 服务已停止。", flush=True)
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
