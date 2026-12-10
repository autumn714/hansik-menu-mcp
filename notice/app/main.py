"""공고문 날짜·이름 검산 MCP 서버.

- 전송: Streamable HTTP, 상태 없음, 경로 /mcp, 0.0.0.0:8000
- 바깥으로 나가는 호출이 없다. 표는 모두 이 저장소 안에 있다.
- 환경 변수나 키가 없어도 뜬다.
"""

from __future__ import annotations

from typing import Annotated

import uvicorn
from mcp.server import MCPServer
from pydantic import Field
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from starlette.requests import Request
from starlette.responses import JSONResponse

from .dates import check_dates_report
from .guard import ResponseGuard
from .names import check_names_report

SERVER_NAME = "notice-check"
SERVER_VERSION = "1.0.0"
PORT = 8000

NoticeText = Annotated[
    str,
    Field(description="공고문이나 안내문 글. 날짜·기간·기관 이름·주소가 든 글을 그대로 넣는다. 예: 신청 기간: 2027. 4. 26.(월) ~ 5. 7.(금)"),
]

READ_ONLY = ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=False,
)

mcp = MCPServer(
    SERVER_NAME,
    title="공고문 날짜·이름 검산",
    description="공고문·안내문 속 날짜와 요일, 기간 일수, 공휴일, 바뀐 기관·지역 이름을 표와 달력으로 검산한다.",
    version=SERVER_VERSION,
)


@mcp.tool(
    name="check_notice",
    title="공고문 날짜·이름 검산",
    description=(
        "공고문이나 안내문 글을 받아 날짜와 요일이 맞는지, 기간의 일수가 맞는지, 공휴일에 걸리는 날이 있는지, "
        "2023년 이후 바뀐 정부 기관·지역 이름이 옛 이름으로 적혀 있는지를 한 번에 검산해 표로 돌려준다. "
        "계산은 달력과 서버 안의 표로 하며 같은 글에는 같은 결과가 나온다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def check_notice(text: NoticeText) -> str:
    return check_dates_report(text) + "\n\n" + check_names_report(text)


@mcp.tool(
    name="check_dates",
    title="날짜·요일·기간 검산",
    description=(
        "글에 적힌 날짜를 읽어 요일이 달력과 맞는지, '~'로 이은 기간의 일수가 맞는지, "
        "토·일요일이나 관공서 공휴일(2025~2027년)에 걸리는지를 표로 돌려준다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def check_dates(text: NoticeText) -> str:
    return check_dates_report(text)


@mcp.tool(
    name="check_names",
    title="바뀐 기관·지역 이름 대조",
    description=(
        "글에 2023년 이후 이름이 바뀌거나 나뉜 중앙행정기관·검찰 기관·위원회, 시도·시군구의 옛 이름이 있는지 표와 맞대어 "
        "지금 이름, 바뀐 날, 근거를 표로 돌려준다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def check_names(text: NoticeText) -> str:
    return check_names_report(text)


@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "name": SERVER_NAME, "version": SERVER_VERSION})


@mcp.custom_route("/", methods=["GET"])
async def root(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "name": SERVER_NAME, "version": SERVER_VERSION})


def build_app():
    app = mcp.streamable_http_app(
        streamable_http_path="/mcp",
        json_response=True,
        stateless_http=True,
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
        host="0.0.0.0",
    )
    return ResponseGuard(app)


def main() -> None:
    uvicorn.run(build_app(), host="0.0.0.0", port=PORT, log_level="info")


if __name__ == "__main__":
    main()
