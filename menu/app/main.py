"""한식 메뉴 외국어 표기 대조 MCP 서버.

- 전송: Streamable HTTP, 상태 없음, 경로 /mcp, 0.0.0.0:8000
- 바깥으로 나가는 호출이 없다. 표는 이 저장소 안의 JSON 파일 하나다.
- 환경 변수나 키가 없어도 뜬다.
"""

from __future__ import annotations

from typing import Annotated, Literal

import uvicorn
from mcp.server import MCPServer
from pydantic import Field
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from starlette.requests import Request
from starlette.responses import JSONResponse

from .guard import ResponseGuard
from .lookup import check_menu_report, translate_menu_report
from .shop import check_shop_report, shop_facts_report

SERVER_NAME = "hansik-menu"
SERVER_VERSION = "2.0.0"
PORT = 8000

READ_ONLY = ToolAnnotations(
    read_only_hint=True,
    destructive_hint=False,
    idempotent_hint=True,
    open_world_hint=False,
)

mcp = MCPServer(
    SERVER_NAME,
    title="한식 메뉴 외국어 표기 대조",
    description="동네 한식당의 메뉴판·가게 정보를 한식진흥원 한식메뉴 외국어표기 길라잡이 800선 표와 원산지 표시 법령에 맞대어, 외국어 메뉴판과 원산지 점검표, 손님 문의에 답할 가게 사실을 만든다.",
    version=SERVER_VERSION,
)


@mcp.tool(
    name="check_menu",
    title="한식 메뉴 표준 표기 대조",
    description=(
        "한글 메뉴 글을 받아 메뉴마다 한식진흥원 「한식메뉴 외국어표기 길라잡이 800선」(2023-06-01 판)에 실린 "
        "로마자·영어·일본어·중국어 간체·중국어 번체 표기를 찾아 표로 돌려준다. "
        "글에 외국어 표기가 함께 적혀 있으면 표의 표기와 같은지 견준 결과를 함께 싣는다. "
        "표에 없는 이름은 '표에 없음'으로 적고 번역을 새로 만들지 않는다. "
        "서버 안의 표만 쓰며 같은 글에는 같은 결과가 나온다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def check_menu(
    text: Annotated[
        str,
        Field(
            description=(
                "메뉴 글. 한 줄에 메뉴 하나씩이며, 메뉴 이름 뒤에 메뉴판에 적힌 외국어 표기와 가격이 올 수 있다. "
                "예: 곰탕 Bear Soup 12,000"
            )
        ),
    ],
) -> str:
    return check_menu_report(text)


@mcp.tool(
    name="translate_menu",
    title="한식 메뉴판 언어 바꾸기",
    description=(
        "한글 메뉴 글과 바꿀 언어(en, ja, zh_hans, zh_hant)를 받아 메뉴마다 한식진흥원 「한식메뉴 외국어표기 길라잡이 800선」"
        "(2023-06-01 판)에 실린 그 언어의 표기를 돌려준다. 메뉴판에 적힌 외국어 표기가 표와 다르면 '고침', 같으면 '그대로', "
        "없으면 '새로 적음'으로 적고, 고치거나 새로 적은 메뉴에는 표에 실린 한국어 설명과 그 언어 설명을 함께 싣는다. "
        "표에 없는 이름은 '표에 없음'으로 적고 번역을 새로 만들지 않는다. 서버 안의 표만 쓰며 같은 입력에는 같은 결과가 나온다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def translate_menu(
    text: Annotated[
        str,
        Field(
            description=(
                "메뉴 글. 한 줄에 메뉴 하나씩이며, 메뉴 이름 뒤에 메뉴판에 적힌 외국어 표기와 가격이 올 수 있다. "
                "예: 곰탕 Bear Soup 12,000"
            )
        ),
    ],
    lang: Annotated[
        Literal["en", "ja", "zh_hans", "zh_hant"],
        Field(description="바꿀 언어. en 영어, ja 일본어, zh_hans 중국어 간체, zh_hant 중국어 번체"),
    ],
) -> str:
    return translate_menu_report(text, lang)


INFO_DESC = (
    "가게 정보 글. 사장님이 한 번 적어 두고 태블릿이 매번 함께 보내는 글이다. 줄머리로 나눈다: "
    "'가게:' 가게 이름, '영업:' 영업시간·쉬는 날, '메뉴:' 다음 줄부터 한 줄에 메뉴 하나와 가격, "
    "'원산지:' 예 '쇠고기 호주산, 쌀 국내산, 배추김치(배추 국내산, 고춧가루 중국산)', "
    "'재료:' 예 '김치찌개 돼지고기 들어감 / 된장찌개 고기 없음', '안내:' 주문·결제·주차 같은 가게 안내. "
    "비워 두면 데모 가게(농부네 밥집, 지어낸 가게)를 쓴다."
)


@mcp.tool(
    name="check_shop_info",
    title="가게 정보 점검(사장님용)",
    description=(
        "사장님이 적은 가게 정보 글을 받아 메뉴마다 800선 표기를 붙이고, 메뉴 이름·재료 메모·800선 설명에서 찾은 재료를 "
        "농수산물의 원산지 표시 등에 관한 법률 시행령 제3조제5항(2026-10-22 시행본)의 표시 대상과 맞대어 "
        "적힌 원산지와 빠진 원산지를 표로 돌려준다. 손님 질문에 답하려면 비어 있는 정보도 알려 준다. "
        "나라 이름은 만들지 않는다. 같은 글에는 같은 결과가 나온다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def check_shop_info(info: Annotated[str, Field(description=INFO_DESC)] = "") -> str:
    return check_shop_report(info)


@mcp.tool(
    name="shop_facts",
    title="가게 사실(손님 응대용)",
    description=(
        "가게 정보 글과 손님 언어를 받아 손님 문의에 답할 사실을 모아 준다: 메뉴 이름과 설명(800선의 그 언어 표기 그대로), "
        "가격, 들어가는 재료(사장님 메모 우선, 없으면 800선 설명·메뉴 이름에서 찾은 것과 그 근거), 원산지, 영업·가게 안내(사장님 글 원문). "
        "재료와 나라 이름은 정해 둔 낱말 표로 옮긴다. 글에 없는 것은 싣지 않는다. 같은 입력에는 같은 결과가 나온다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def shop_facts(
    lang: Annotated[
        Literal["ko", "en", "ja", "zh_hans", "zh_hant"],
        Field(description="손님 언어. ko 한국어, en 영어, ja 일본어, zh_hans 중국어 간체, zh_hant 중국어 번체"),
    ],
    info: Annotated[str, Field(description=INFO_DESC)] = "",
) -> str:
    return shop_facts_report(info, lang)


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
