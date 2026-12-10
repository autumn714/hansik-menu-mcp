"""800선 XLSX 를 서버가 읽는 JSON 표로 바꾼다.

사용: python -I build_table.py <xlsx 경로> <내보낼 json 경로 또는 ->
- 이름 칸(요리명, 로마자, 영어, 일본어, 간체, 번체), 분류, 설명 칸(한국어·영어·일본어·간체·번체)을 싣는다.
- 값은 원문 그대로 두고 공백만 정리한다(앞뒤 공백 제거, 특수 공백을 보통 공백으로, 겹친 공백을 하나로, 폭 없는 글자 제거).
"""

from __future__ import annotations

import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xlsx_min  # noqa: E402

ZERO_WIDTH = {"​", "‌", "‍", "⁠", "﻿", "­"}


def clean(v: str) -> str:
    out = []
    for ch in v:
        if ch in ZERO_WIDTH:
            continue
        cat = unicodedata.category(ch)
        if cat == "Zs" or ch in ("\t", "\n", "\r", "\x0b", "\x0c"):
            out.append(" ")
        elif cat in ("Cc", "Cf"):
            continue
        else:
            out.append(ch)
    return re.sub(r" {2,}", " ", "".join(out)).strip()


def describe(v: str) -> str:
    return " ".join(f"U+{ord(ch):04X}" for ch in v if ord(ch) > 0x7F and (unicodedata.category(ch) in ("Zs", "Cc", "Cf") or unicodedata.normalize("NFC", ch) != ch))


def main() -> int:
    src, dst = sys.argv[1], sys.argv[2]
    doc = xlsx_min.load(src)
    sheet = doc["sheets"][0]
    rows = sheet["rows"]
    header = rows[1][1]
    expect = {1: "요리번호", 2: "800선 카테고리", 3: "요리명", 4: "라틴어 발음", 5: "요리명", 7: "영어", 9: "일본어", 11: "중문1", 13: "중문2",
              6: "설명(요리명제외)", 8: "설명(요리명제외)", 10: "설명(요리명제외)", 12: "설명(요리명제외)", 14: "설명(요리명제외)"}
    for k, name in expect.items():
        if header.get(k) != name:
            print("머리글이 예상과 다름:", k, header.get(k))
            return 2
    cols = {"ko": 3, "rom": 4, "en": 7, "ja": 9, "zh_hans": 11, "zh_hant": 13,
            "desc_ko": 6, "desc_en": 8, "desc_ja": 10, "desc_zh_hans": 12, "desc_zh_hant": 14}
    items = []
    changed = 0
    odd: list[str] = []
    for rnum, c in rows[2:]:
        no = clean(c.get(1, ""))
        cat_raw = clean(c.get(2, ""))
        m = re.match(r"^(.*?)\s*\[(.*)\]$", cat_raw)
        rec = {"no": no, "cat": m.group(1) if m else cat_raw}
        for key, idx in cols.items():
            raw = c.get(idx, "")
            val = clean(raw)
            if val != raw:
                changed += 1
            if describe(raw):
                odd.append(f"줄 {rnum} {key}: {describe(raw)} | {raw!r}")
            if unicodedata.normalize("NFC", val) != val:
                odd.append(f"줄 {rnum} {key}: NFC 아님 | {val!r} -> {unicodedata.normalize('NFC', val)!r}")
            if not val:
                print("빈 칸:", rnum, key)
                return 3
            rec[key] = val
        ko5 = clean(c.get(5, ""))
        if ko5 != rec["ko"]:
            odd.append(f"줄 {rnum}: 요리명 두 칸이 다름 | {rec['ko']!r} / {ko5!r}")
        items.append(rec)
    print("요리 수:", len(items), "| 공백 정리로 바뀐 칸:", changed)
    nos = [it["no"] for it in items]
    print("번호 범위:", nos[0], "~", nos[-1], "| 번호 중복:", len(nos) - len(set(nos)))
    keys = [it["ko"].replace(" ", "") for it in items]
    print("이름(띄어쓰기 뺀) 중복:", len(keys) - len(set(keys)))
    print("이름에 띄어쓰기 있는 요리:", [it["ko"] for it in items if " " in it["ko"]][:40])
    print("이름 길이 분포:", sorted({len(k) for k in keys}))
    print("한 글자 이름:", [k for k in keys if len(k) == 1], "| 두 글자 이름 수:", sum(1 for k in keys if len(k) == 2))
    non_hangul = [it["ko"] for it in items if re.search(r"[^가-힣 ]", it["ko"])]
    print("한글·공백 밖 글자가 있는 이름:", non_hangul[:40])
    print("\n특수 글자·NFC·불일치 목록(%d건):" % len(odd))
    for line in odd[:60]:
        print("  ", line)
    cats = sorted({it["cat"] for it in items})
    print("\n분류 %d개:" % len(cats), cats)
    payload = {
        "source": "한식진흥원 한식메뉴 외국어표기 길라잡이 800선",
        "edition": "2023-06-01",
        "portal": "공공데이터포털 15129784",
        "license": "이용허락범위 제한 없음",
        "count": len(items),
        "items": items,
    }
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    if dst != "-":
        with open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("\n쓴 파일:", dst, len(text.encode("utf-8")), "바이트")
    return 0


if __name__ == "__main__":
    sys.exit(main())
