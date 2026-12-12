"""가게 정보 도구 시험. 실행: (menu 폴더에서) python -m tests.test_shop"""

from __future__ import annotations

import sys
import traceback

from app.shop import (DEMO_INFO, _equal_split, check_shop_report, diet_check_report, menu_names_report, order_slip_report,
                      read_shop, shop_facts_report, staff_call_report)


def has(out: str, *parts: str) -> None:
    for p in parts:
        assert p in out, f"없음: {p}\n--- 결과 ---\n{out}"


def lacks(out: str, *parts: str) -> None:
    for p in parts:
        assert p not in out, f"있으면 안 됨: {p}\n--- 결과 ---\n{out}"


def t_demo_default():
    out = check_shop_report("")
    has(out, "데모 가게", "메뉴 10개", "800선 표에 있는 이름 9개", "모두 적혀 있습니다", "시행령 제3조제5항")
    assert out.split("\n", 2)[2] == check_shop_report(DEMO_INFO).split("\n", 2)[2]


def t_owner_text_filtered():
    out = shop_facts_report("가게: <b>Test</b> {x}\n영업: 11~21시 ``` [y]\n메뉴:\n불고기 15000", "en")
    lacks(out, "<b>", "{x}", "```", "[y]")
    has(out, "Bulgogi (불고기)")


def t_sections():
    sh = read_shop(DEMO_INFO)
    assert sh.name == "농부네 밥집"
    assert len(sh.menus) == 10 and sh.menus[0].name == "불고기" and sh.menus[0].price == 15000
    assert sh.origin["쇠고기"] == "호주산" and sh.origin["돼지고기"] == "국내산" and sh.origin["쌀"] == "국내산"
    assert sh.origin["배추"] == "국내산" and sh.origin["고춧가루"] == "중국산" and sh.origin["낙지"] == "중국산"
    assert sh.hours and sh.notes and not sh.unread


def t_owner_memo_wins():
    sh = read_shop(DEMO_INFO)
    m = {x.name: x for x in sh.menus}
    assert m["김치찌개"].tags["돼지고기"] == "사장님"
    assert m["된장찌개"].tags["돼지고기"].startswith("사장님: 없음")
    assert m["된장찌개"].tags["쇠고기"].startswith("사장님: 없음")
    assert m["순두부찌개"].tags["쇠고기"] == "800선"


def t_origin_missing():
    out = check_shop_report("메뉴: 아구찜 35,000 / 해물찜 35,000 / 돌솔비빔밥 9000 / 공기밥 1000\n원산지: 쌀 국내산")
    has(out, "아구찜 → 아귀찜(표의 철자)", "| 아귀 | 아귀찜 | 적혀 있지 않음 |", "| 쌀 | 돌솥비빔밥, 공기밥 | 국내산 |",
        "빠진 원산지 4개: 오징어, 꽃게, 아귀, 배추김치")
    lacks(out, "| 쇠고기 |", "| 돼지고기 |")


def t_kimchi_stew_not_kimchi():
    sh = read_shop("메뉴:\n김치찌개 9000\n원산지: 돼지고기(김치찌개) 국내산")
    assert sh.origin == {"돼지고기": "국내산"}, sh.origin


def t_dried_pollack_not_target():
    sh = read_shop("메뉴:\n황태구이 12000")
    out = check_shop_report("메뉴:\n황태구이 12000")
    lacks(out, "| 명태 |")
    assert sh.menus[0].item is not None


def t_facts_lang():
    en = shop_facts_report("", "en")
    has(en, "Bulgogi (불고기) · 15,000 won", "Beef: Australia", "Pork: Korea", "Red chili powder (Napa cabbage kimchi): China",
        "사장님이 '없음'이라고 적은 것: Beef, Pork", "로제떡볶이 · 8,000 won · 800선에 없는 메뉴")
    ja = shop_facts_report("", "ja")
    has(ja, "プルゴギ (불고기) · 15,000ウォン", "牛肉: オーストラリア産")
    zh = shop_facts_report("", "zh_hans")
    has(zh, "韩元", "猪肉")
    ko = shop_facts_report("", "ko")
    has(ko, "1. 불고기 · 15,000원", "쇠고기: 호주산")
    has(shop_facts_report("", "fr"), "고를 수 있는 언어")


def t_same_input_same_output():
    for lang in ("ko", "en", "ja", "zh_hans", "zh_hant"):
        assert shop_facts_report(DEMO_INFO, lang) == shop_facts_report(DEMO_INFO, lang)
    assert check_shop_report(DEMO_INFO) == check_shop_report(DEMO_INFO)


def t_headerless_menu():
    sh = read_shop("불고기 15000\n김치찌개 9,000원")
    assert [m.name for m in sh.menus] == ["불고기", "김치찌개"] and sh.menus[1].price == 9000


def t_generic_meat():
    # 800선 설명에 '고기'만 있으면 종류 모름 꼬리표, 사장님이 없다고 하면 없음, 종류가 적히면 꼬리표 없음
    sh = read_shop("")
    bib = next(m for m in sh.menus if m.name == "돌솥비빔밥")
    assert bib.tags.get("고기(종류 모름)") == "800선", bib.tags
    bul = next(m for m in sh.menus if m.name == "불고기")
    assert "고기(종류 모름)" not in bul.tags
    sh2 = read_shop("메뉴:\n돌솥비빔밥 11000\n재료: 돌솥비빔밥 고기 없음, 버섯")
    t2 = sh2.menus[0].tags
    assert "고기(종류 모름)" not in t2 and t2.get("쇠고기") == "사장님: 없음", t2
    sh3 = read_shop("메뉴:\n돌솥비빔밥 11000\n재료: 돌솥비빔밥 소고기 볶음 들어감")
    assert "고기(종류 모름)" not in sh3.menus[0].tags and "쇠고기" in sh3.menus[0].tags
    r = check_shop_report("메뉴:\n돌솥비빔밥 11000")
    assert "고기 종류" in r and "돌솥비빔밥" in r
    f = shop_facts_report("", "en")
    assert "Meat (type not stated)" in f


def t_tilde_becomes_dash():
    f = shop_facts_report("영업: 11:00~21:00, 브레이크 15:00~17:00\n메뉴:\n김치찌개 9000", "en")
    assert "~" not in f and "11:00-21:00" in f, f


GRILL = """가게: 골목 고깃집
영업: 매일 17:00~23:00
메뉴:
삼겹살 200g 15,000
목살 100g 7,500 (1인분 200g 15,000)
돼지갈비 16,000 (2인분 이상)
된장찌개 7,000
물냉면 9,000
공기밥 1,000
원산지: 돼지고기 국내산, 쌀 국내산, 배추김치(배추 국내산, 고춧가루 국내산)
재료: 된장찌개 바지락, 두부 들어감, 고기 없음 / 물냉면 메밀면, 소고기 육수, 땅콩 없음
안내: 고기는 2인분부터 주문 가능합니다. 1인 1메뉴 부탁드립니다."""


def t_price_not_weight():
    sh = read_shop(GRILL)
    by = {m.name: m for m in sh.menus}
    assert by["삼겹살"].price == 15000, by["삼겹살"].price
    assert by["목살"].price == 15000 or by["목살"].price == 7500, by["목살"].price
    assert by["돼지갈비"].unit == "2인분 이상", by["돼지갈비"].unit
    assert by["돼지갈비"].price == 16000


def t_price_display_check():
    def sec4(o: str) -> str:
        return o.split("4. 고기 가격 표시 점검", 1)[1].split("5. 알레르기", 1)[0]

    out = sec4(check_shop_report(GRILL))
    has(out, "| 삼겹살 |", "중량은 적혀 있으나 100g당 가격이 없음", "| 돼지갈비 |",
        "100g당 가격과 중량이 적혀 있지 않음", "별표 17")
    lacks(out, "| 목살 |", "| 된장찌개 |", "| 물냉면 |", "| 인분 |")
    demo = sec4(check_shop_report(""))
    has(demo, "| 불고기 |")
    lacks(demo, "| 김치찌개 |", "| 제육볶음 |")
    sh = read_shop(GRILL)
    assert [m.name for m in sh.menus] == ["삼겹살", "목살", "돼지갈비", "된장찌개", "물냉면", "공기밥"], [m.name for m in sh.menus]
    assert not sh.unread, sh.unread


def t_origin_board():
    out = check_shop_report(DEMO_INFO, "en")
    has(out, "3. 원산지 표시판 문안", "원산지 표시판", "- 불고기(쇠고기: 호주산", "Bulgogi (Beef: Australia",
        "- 배추김치(배추: 국내산, 고춧가루: 중국산)", "29cm×42cm", "- 공기밥(쌀: 국내산) / Steamed Rice (Rice: Korea)")
    miss = check_shop_report("메뉴:\n낙지볶음 14000\n원산지: 쌀 국내산")
    has(miss, "- 낙지볶음(낙지: (원산지 적기))")
    ko = check_shop_report(DEMO_INFO)
    lacks(ko, "Bulgogi (Beef")


def t_allergens():
    sh = read_shop(GRILL)
    by = {m.name: m for m in sh.menus}
    al = by["된장찌개"].allergens
    assert al.get("조개류") == "사장님" and al.get("대두") == "사장님", al
    assert "돼지고기" not in al or al["돼지고기"].startswith("사장님: 없음"), al
    nm = by["물냉면"].allergens
    assert nm.get("메밀") == "사장님" and nm.get("땅콩") == "사장님: 없음" and nm.get("쇠고기") == "사장님", nm
    demo = {m.name: m for m in read_shop(DEMO_INFO).menus}
    assert demo["로제떡볶이"].allergens.get("우유") == "사장님", demo["로제떡볶이"].allergens
    assert "새우" in demo["해물파전"].allergens and "오징어" in demo["해물파전"].allergens
    out = check_shop_report(GRILL)
    has(out, "5. 알레르기 유발물질", "| 물냉면 |", "땅콩", "별표 2의 19종")
    en = shop_facts_report(GRILL, "en")
    has(en, "알레르기 유발물질(법정 19종): ", "Buckwheat", "사장님이 없다고 적은 것: Peanuts", "Shellfish")


def t_no_false_allergen():
    # '굴비'는 조개류가 아니고, '하게'의 '게'는 게가 아니다
    sh = read_shop("메뉴:\n굴비구이 18000\n재료: 굴비구이 맵게 하지 않음")
    al = sh.menus[0].allergens
    assert "조개류" not in al and "게" not in al, al


def t_units_and_howto():
    en = shop_facts_report(GRILL, "en")
    has(en, "주문 단위(사장님 글, 한국어): 2인분 이상", "고기는 2인분부터 주문 가능합니다", "1인 1메뉴")
    demo = shop_facts_report("", "ja")
    has(demo, "먹는 법: 위 800선 설명에 있음")


def t_menu_names():
    out = menu_names_report("")
    has(out, "| 1 | 불고기 | Bulgogi |", "プルゴギ", "15,000원", "로제떡볶이 | 800선에 없음")


def t_order_slip():
    out = order_slip_report("", "Soybean Paste Stew x 2\n김치찌개\n공기밥 x3\nPizza", "en", "덜 맵게", "돼지고기", 2)
    has(out, "| 된장찌개 | 2 | 9,000원 | 18,000원 |", "| 김치찌개 | 1 |", "| 공기밥 | 3 |", "합계: 30,000원",
        "요청: 덜 맵게", "김치찌개: 손님이 피하는 돼지고기 들어갈 수 있음(사장님)", "Pizza", "| Soybean Paste Stew | 2 | 18,000 won |",
        "Total: 30,000 won", "| Steamed Rice | 3 | 3,000 won |")
    lacks(out, "된장찌개: 손님이 피하는 돼지고기")
    grill = order_slip_report(GRILL, "돼지갈비 x 1\n물냉면 1", "ja", "", "땅콩, 고기", 3)
    has(grill, "돼지갈비: 주문 단위 2인분 이상", "2人前から", "1인 1메뉴: 손님 3명, 메뉴 2개", "물냉면: 손님이 피하는 쇠고기")
    lacks(grill, "물냉면: 손님이 피하는 땅콩")
    assert order_slip_report("", "불고기", "fr").startswith("고를 수 있는 언어")


def t_order_fuzzy_names():
    out = order_slip_report("", "seafood pancake\nrice x2\nチヂミ\nstew", "en")
    has(out, "| 해물파전 | 2 | 16,000원 | 32,000원 |", "| 공기밥 | 2 | 1,000원 | 2,000원 |", "합계: 34,000원",
        "찾지 못해 주문표에서 뺀 것: stew (가게 메뉴: 불고기, 제육볶음")


def t_new_tools_same_output():
    for f in (lambda: check_shop_report(GRILL, "ja"), lambda: menu_names_report(GRILL),
              lambda: order_slip_report(GRILL, "삼겹살 x2", "zh_hans", "", "", 0)):
        assert f() == f()


def t_diet_halal():
    out = diet_check_report("", "할랄", "en")
    has(out, "1. 피할 메뉴 4개", "| Kimchi Stew (김치찌개) | Pork [owner's note] |", "| 로제떡볶이 | Pork [owner's note] |",
        "2. 직원 확인이 필요한 메뉴 2개", "| Bulgogi (불고기) | Beef [menu name] - 할랄 인증", "3. 걸리는 재료를 찾지 못한 메뉴 4개",
        "| Soybean Paste Stew (된장찌개) | 9,000 won |", "먹어도 된다는 뜻이 아님", "조리 도구·기름")
    lacks(out, "| Soybean Paste Stew (된장찌개) | Pork")
    assert diet_check_report("", "halal", "en") == out


def t_diet_vegan_allergy_unknown():
    out = diet_check_report("", "비건, 땅콩, 고수", "ja")
    has(out, "| テンジャンチゲ (된장찌개) | 魚介類 [店主のメモ] |", "| 로제떡볶이 | 豚肉 [店主のメモ], 乳(牛乳) [店主のメモ] |",
        "3. 걸리는 재료를 찾지 못한 메뉴 1개", "ご飯 (공기밥)", "표에 없는 조건(코드로 판정하지 않음, 직원 확인): 고수", "법정 19종만")
    pesc = diet_check_report("", "페스코", "ko")
    has(pesc, "| 해물파전 | 1", "| 된장찌개 | 9,000원 |") if False else has(pesc, "| 된장찌개 | 9,000원 |", "| 해물파전 | 16,000원 |")
    lacks(pesc, "| 해물파전 | 해산물")
    assert diet_check_report("", "", "en").startswith("조건이 없습니다")
    assert diet_check_report("", "할랄", "fr").startswith("고를 수 있는 언어")


def t_diet_unknown_only():
    out = diet_check_report("", "참깨", "en")
    has(out, "1. 피할 메뉴 0개", "3. 확인하지 않은 메뉴", "표에 없는 조건(참깨)이라 코드로 찾지 않음", "Bulgogi (불고기)")
    lacks(out, "걸리는 재료를 찾지 못한 메뉴")
    mix = diet_check_report("", "새우, 참깨", "en")
    has(mix, "3. 걸리는 재료를 찾지 못한 메뉴", "(찾지 않은 조건: 참깨)", "김치에는 새우젓 같은 젓갈")


def t_diet_owner_says_none():
    info = "가게: 시험\n메뉴:\n비빔밥 9000\n재료: 비빔밥 고기 없음, 달걀 없음"
    out = diet_check_report(info, "비건", "en")
    has(out, "3. 걸리는 재료를 찾지 못한 메뉴 1개", "Bibimbap (비빔밥)")


def t_staff_call():
    out = staff_call_report("", "물 2, 앞접시 x3, 반찬, 가위, 노래", "zh_hans", "5", "아이용 덜 매운 반찬")
    has(out, "테이블 5", "| 물 | 2 |", "| 앞접시 | 3 |", "| 가위 | 1 |", "셀프 코너로 안내: 반찬 더",
        "- 水 x2", "加小菜: 请到自助区自取", "已通知店员", "기타 요청: 아이용 덜 매운 반찬; 노래",
        '"type":"staff_call","table":"5"')
    plain = staff_call_report("가게: 시험\n메뉴:\n비빔밥 9000", "반찬 더, 계산", "en")
    has(plain, "| 반찬 더 | 1 |", "| 계산 | 1 |", "테이블 번호 없음", "- More side dishes", "We've let the staff know")
    lacks(plain, "셀프 코너로 안내", "기타 요청", "모델이", "요청 없음")
    assert staff_call_report("", "물", "fr").startswith("고를 수 있는 언어")


def t_split_equal_and_people():
    assert _equal_split(58000, 3) == [19340, 19330, 19330] and _equal_split(30000, 3) == [10000] * 3
    assert sum(_equal_split(57001, 4)) == 57001
    out = order_slip_report("", "불고기 x2\nKimchi Stew\n공기밥 x3\n해물파전", "en", "덜 맵게", "새우", 3, "3", "7")
    has(out, "1. 주방용(한국어) · 테이블 7", "나눠 내기: 3명이 똑같이 → 1번 19,340원, 2번 19,330원, 3번 19,330원",
        "Split bill: 3 people, equal shares → 1: 19,340 won", '"table":"7"', '"split":[{"who":"1","amount":19340}', '"total":58000')
    per = order_slip_report("", "불고기 x2\n김치찌개\n공기밥 x3\n해물파전", "ja", "", "", 3,
                            "A: 불고기, 공기밥 / B: 김치찌개, 공기밥 / C: 불고기, 공기밥")
    has(per, "A 21,340원(불고기 1, 공기밥 1 + 같이 먹은 것 5,340원)", "같이 먹은 것 16,000원은 3명이 똑같이 나눔", "割り勘: A: 21,340ウォン",
        '"who":"B","amount":15330,"own":10000,"shared":5330')
    over = order_slip_report("", "불고기", "en", "", "", 0, "A: 불고기 x2")
    has(over, "나눠 내기에 적은 수량이 주문보다 많음: 불고기")


def t_order_json_valid():
    import json as _json
    out = order_slip_report("", "된장찌개 x2\nPizza", "en", "덜 맵게", "돼지고기", 2, "", "3")
    line = [x for x in out.split("\n") if x.startswith('{"type":"order"')][0]
    d = _json.loads(line)
    assert d["total"] == 18000 and d["items"][0]["menu_ko"] == "된장찌개" and d["table"] == "3" and d["check_ko"]


def t_new_tools_v22_same_output():
    for f in (lambda: diet_check_report(GRILL, "할랄, 땅콩", "zh_hant"), lambda: staff_call_report(GRILL, "집게, 불 조절", "ja", "2"),
              lambda: order_slip_report(GRILL, "삼겹살 x2", "en", "", "", 2, "2", "1")):
        assert f() == f()


def main() -> int:
    tests = [v for k, v in sorted(globals().items()) if k.startswith("t_") and callable(v)]
    bad = 0
    for t in tests:
        try:
            t()
            print("ok  ", t.__name__)
        except Exception:
            bad += 1
            print("FAIL", t.__name__)
            traceback.print_exc()
    print(f"{len(tests) - bad}/{len(tests)} 통과")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
