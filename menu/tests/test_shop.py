"""가게 정보 도구 시험. 실행: (menu 폴더에서) python -m tests.test_shop"""

from __future__ import annotations

import sys
import traceback

from app.shop import DEMO_INFO, check_shop_report, read_shop, shop_facts_report


def has(out: str, *parts: str) -> None:
    for p in parts:
        assert p in out, f"없음: {p}\n--- 결과 ---\n{out}"


def lacks(out: str, *parts: str) -> None:
    for p in parts:
        assert p not in out, f"있으면 안 됨: {p}\n--- 결과 ---\n{out}"


def t_demo_default():
    out = check_shop_report("")
    has(out, "데모 가게", "메뉴 10개", "800선 표에 있는 이름 8개", "모두 적혀 있습니다", "시행령 제3조제5항")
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
