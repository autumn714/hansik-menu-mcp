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
from .shop import (check_shop_report, diet_check_report, menu_names_report, order_slip_report, shop_facts_report,
                   staff_call_report)

SERVER_NAME = "hansik-menu"
SERVER_VERSION = "2.2.0"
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
    description=(
        "동네 한식당의 메뉴판·가게 정보를 한식진흥원 한식메뉴 외국어표기 길라잡이 800선 표와 원산지·가격·알레르기 표시 법령에 맞대어, "
        "외국어 메뉴판, 가게 점검표(원산지 표시판 문안 포함), 손님 문의에 답할 가게 사실, 식단 조건별 메뉴 나누기, 주문표(나눠 내기·연동 데이터 포함), "
        "직원 호출표, 다섯 언어 메뉴 이름표를 만든다."
    ),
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
    "비워 두면 데모 가게(농부네 밥집, 시연용 가상 가게)를 쓴다."
)


@mcp.tool(
    name="check_shop_info",
    title="가게 정보 점검(사장님용)",
    description=(
        "사장님이 적은 가게 정보 글을 받아 메뉴마다 800선 표기를 붙이고, 메뉴 이름·재료 메모·800선 설명에서 찾은 재료를 "
        "농수산물의 원산지 표시 등에 관한 법률 시행령 제3조제5항(2026-10-22 시행본)의 표시 대상과 맞대어 "
        "적힌 원산지와 빠진 원산지를 표로 돌려준다. 이어서 원산지 표시판 문안(음식명(품목: 원산지), lang 을 주면 그 언어를 함께), "
        "고기를 무게로 파는 메뉴의 100g당 가격 표시 점검(식품위생법 시행규칙 별표 17), "
        "알레르기 유발물질 19종 표(식품 등의 표시·광고에 관한 법률 시행규칙 별표 2), 손님 질문에 답하려면 비어 있는 정보를 낸다. "
        "나라 이름은 만들지 않는다. 같은 글에는 같은 결과가 나온다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def check_shop_info(
    info: Annotated[str, Field(description=INFO_DESC)] = "",
    lang: Annotated[
        Literal["ko", "en", "ja", "zh_hans", "zh_hant"],
        Field(description="원산지 표시판 문안에 함께 적을 손님 언어. ko 면 한국어만"),
    ] = "ko",
) -> str:
    return check_shop_report(info, lang)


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


@mcp.tool(
    name="order_slip",
    title="주문표(주방용 한국어 + 손님 확인표)",
    description=(
        "가게 정보 글과 손님이 고른 메뉴를 받아 주방용 한국어 주문표와 손님 언어 확인표를 만든다. "
        "메뉴는 가게 정보 글의 이름이나 800선의 어느 언어 이름(한글·로마자·영어·일본어·중국어)으로 줄 수 있고, "
        "가격은 가게 정보 글에서 가져와 합계를 코드가 계산한다. 손님이 피하는 재료가 들어갈 수 있는 메뉴, "
        "가게 메뉴에 없는 것, 사장님이 적은 주문 단위(예: 2인분 이상)와 1인 1메뉴 안내에 어긋나는 것을 '확인할 것'으로 적는다. "
        "같은 입력에는 같은 결과가 나온다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def order_slip(
    order: Annotated[
        str,
        Field(description="고른 메뉴. 한 줄에 하나, '메뉴 이름 x 수량'. 예: '된장찌개 x 2\\nKimchi Stew x 1\\n공기밥'"),
    ],
    lang: Annotated[
        Literal["ko", "en", "ja", "zh_hans", "zh_hant"],
        Field(description="손님 언어(손님 확인표에 쓸 언어)"),
    ],
    info: Annotated[str, Field(description=INFO_DESC)] = "",
    requests_ko: Annotated[
        str, Field(description="손님 요청을 한국어로 옮긴 것(주방용). 예: '덜 맵게, 고수 빼 주세요'. 없으면 비움")
    ] = "",
    avoid: Annotated[
        str,
        Field(
            description=(
                "손님이 피하는 것, 한국어 낱말을 쉼표로. 쓸 수 있는 말: 돼지고기, 쇠고기, 닭고기, 오리고기, 양고기, 고기, 해산물, "
                "매운 것, 술, 달걀, 우유, 메밀, 땅콩, 견과류, 대두, 밀, 고등어, 게, 새우, 갑각류, 복숭아, 토마토, 호두, 오징어, 조개류, 잣"
            )
        ),
    ] = "",
    people: Annotated[int, Field(description="손님 수. 모르면 0", ge=0, le=50)] = 0,
    split: Annotated[
        str,
        Field(
            description=(
                "나눠 내기. 똑같이 나누면 사람 수(예: '3'). 사람별이면 '이름: 메뉴, 메뉴 / 이름: 메뉴'(예: 'A: 김치찌개, 공기밥 / B: 불고기'), "
                "사람별에 적지 않은 메뉴는 같이 먹은 것으로 보고 사람 수대로 똑같이 나눈다. 나눠 내지 않으면 비움"
            )
        ),
    ] = "",
    table: Annotated[str, Field(description="테이블 번호. 모르면 비움")] = "",
) -> str:
    return order_slip_report(info, order, lang, requests_ko, avoid, people, split, table)


@mcp.tool(
    name="diet_check",
    title="식단 조건으로 메뉴 나누기",
    description=(
        "가게 정보 글과 손님의 식단 조건을 받아 메뉴를 세 무리로 나눈다: 피할 메뉴(걸리는 재료와 근거), 직원 확인이 필요한 메뉴, "
        "걸리는 재료를 찾지 못한 메뉴(먹어도 된다는 뜻이 아님). 판정은 코드가 하며 사장님 메모가 먼저, 그다음 메뉴 이름과 800선 설명이다. "
        "같은 입력에는 같은 결과가 나온다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def diet_check(
    diet: Annotated[
        str,
        Field(
            description=(
                "식단 조건, 한국어 낱말을 쉼표로. 쓸 수 있는 말: 할랄, 비건, 락토오보(달걀·우유는 먹는 채식), 페스코(생선·해산물은 먹는 채식), "
                "안 매운 것, 그리고 피하는 재료(돼지고기, 쇠고기, 닭고기, 고기, 해산물, 술, 달걀, 우유, 메밀, 땅콩, 견과류, 대두, 밀, 고등어, 게, "
                "새우, 갑각류, 복숭아, 토마토, 호두, 오징어, 조개류, 잣)"
            )
        ),
    ],
    lang: Annotated[
        Literal["ko", "en", "ja", "zh_hans", "zh_hant"],
        Field(description="손님 언어(메뉴 이름과 재료 이름을 이 언어로)"),
    ],
    info: Annotated[str, Field(description=INFO_DESC)] = "",
) -> str:
    return diet_check_report(info, diet, lang)


@mcp.tool(
    name="staff_call",
    title="직원 호출표",
    description=(
        "손님의 요청(물, 앞접시, 수저, 포크, 물티슈, 휴지, 반찬 더, 포장 용기, 계산, 아기 의자, 가위, 집게, 불 조절, 직원 와 주세요)을 "
        "직원 화면용 한국어 호출표, 손님 언어 안내 문장, 태블릿·POS 연동 데이터(JSON)로 만든다. 가게 안내에 셀프라고 적힌 물·반찬은 "
        "셀프 코너로 안내한다. 표에 없는 요청은 '기타'로 직원에게 넘긴다. 같은 입력에는 같은 결과가 나온다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def staff_call(
    items: Annotated[
        str,
        Field(description="요청, 한국어 낱말과 수량을 쉼표로. 예: '물 2, 앞접시 3, 가위'"),
    ],
    lang: Annotated[
        Literal["ko", "en", "ja", "zh_hans", "zh_hant"],
        Field(description="손님 언어(손님 안내 문장에 쓸 언어)"),
    ],
    info: Annotated[str, Field(description=INFO_DESC)] = "",
    table: Annotated[str, Field(description="테이블 번호. 모르면 비움")] = "",
    other_ko: Annotated[str, Field(description="표에 없는 요청을 한국어로 옮긴 것. 없으면 비움")] = "",
) -> str:
    return staff_call_report(info, items, lang, table, other_ko)


@mcp.tool(
    name="menu_names",
    title="메뉴 이름 다섯 언어",
    description=(
        "가게 정보 글의 메뉴 이름을 한국어·영어·일본어·중국어 간체·번체로 한 표에 모아 준다(800선 표기 그대로). "
        "여러 언어로 쓰는 임시 공지, 직원 말 통역, 외국어 리뷰 답글에서 메뉴 이름을 맞출 때 쓴다. 같은 입력에는 같은 결과가 나온다."
    ),
    annotations=READ_ONLY,
    structured_output=False,
)
def menu_names(info: Annotated[str, Field(description=INFO_DESC)] = "") -> str:
    return menu_names_report(info)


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
