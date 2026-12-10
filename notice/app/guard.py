"""응답 가드.

MCP 라이브러리는 잘못된 요청(없는 도구 이름, 형식이 틀린 인자 등)을 받으면
오류 글에 요청 값을 그대로 넣어 돌려준다. 호출한 쪽이 넣은 글이 응답에 되돌아가지
않도록, JSON 응답을 한 번 읽어 오류 글을 정해 둔 문장으로 바꾼다.

정상 결과(오류가 아닌 result)는 건드리지 않는다.
"""

from __future__ import annotations

import json
from typing import Any

FIXED_ERRORS = {
    -32700: "Parse error",
    -32600: "Invalid request",
    -32601: "Method not found",
    -32602: "Invalid params",
    -32603: "Internal error",
}
DEFAULT_ERROR = "Request failed"
TOOL_ERROR_TEXT = "요청을 처리하지 못했습니다. 도구 이름과 입력 형식을 확인해 주세요."
_FALLBACK_BODY = json.dumps(
    {"jsonrpc": "2.0", "id": None, "error": {"code": -32603, "message": FIXED_ERRORS[-32603]}},
    separators=(",", ":"),
).encode("utf-8")
_BAD_REQUEST_BODY = json.dumps(
    {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": FIXED_ERRORS[-32600]}},
    separators=(",", ":"),
).encode("utf-8")


def _clean_message(msg: Any) -> Any:
    if not isinstance(msg, dict):
        return msg
    err = msg.get("error")
    if err is not None:
        code = err.get("code") if isinstance(err, dict) else None
        if not isinstance(code, int) or isinstance(code, bool):
            code = -32603
        msg["error"] = {"code": code, "message": FIXED_ERRORS.get(code, DEFAULT_ERROR)}
    result = msg.get("result")
    if isinstance(result, dict) and result.get("isError") is True:
        # 오류 글만 바꾼다. 규격이 요구하는 나머지 칸(resultType 등)은 그대로 둔다.
        cleaned = {k: v for k, v in result.items() if k not in ("content", "structuredContent")}
        cleaned["content"] = [{"type": "text", "text": TOOL_ERROR_TEXT}]
        msg["result"] = cleaned
    return msg


def sanitize_body(body: bytes) -> bytes:
    """JSON-RPC 응답 본문에서 오류 글을 고정 문장으로 바꾼다."""
    if not body.strip():
        return body
    try:
        data = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return _FALLBACK_BODY
    if isinstance(data, list):
        data = [_clean_message(m) for m in data]
    else:
        data = _clean_message(data)
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


class ResponseGuard:
    """JSON 응답을 모아서 sanitize_body 를 거친 뒤 내보내는 ASGI 감싸개.

    JSON 이 아닌 응답(이벤트 스트림, 고정 문구의 일반 글)은 그대로 지나간다.
    """

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict, receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        start: dict | None = None
        chunks: list[bytes] = []
        passthrough = False
        answered = False

        async def guarded_send(message: dict) -> None:
            nonlocal start, passthrough, answered
            if passthrough:
                await send(message)
                return
            mtype = message.get("type")
            if mtype == "http.response.start":
                answered = True
                ctype = b""
                for key, value in message.get("headers", []):
                    if key.lower() == b"content-type":
                        ctype = value
                        break
                if not ctype.lower().startswith(b"application/json"):
                    passthrough = True
                    await send(message)
                    return
                start = message
                return
            if mtype == "http.response.body" and start is not None:
                chunks.append(message.get("body", b""))
                if message.get("more_body"):
                    return
                body = sanitize_body(b"".join(chunks))
                headers = [(k, v) for k, v in start.get("headers", []) if k.lower() != b"content-length"]
                headers.append((b"content-length", str(len(body)).encode("ascii")))
                await send({**start, "headers": headers})
                await send({"type": "http.response.body", "body": body})
                return
            await send(message)

        await self.app(scope, receive, guarded_send)
        if not answered:
            # 안쪽 앱이 응답을 시작하지 않고 끝난 경우(지원하지 않는 요청). 고정 오류로 답한다.
            await send(
                {
                    "type": "http.response.start",
                    "status": 400,
                    "headers": [
                        (b"content-type", b"application/json"),
                        (b"content-length", str(len(_BAD_REQUEST_BODY)).encode("ascii")),
                    ],
                }
            )
            await send({"type": "http.response.body", "body": _BAD_REQUEST_BODY})
