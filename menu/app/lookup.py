"""한식 메뉴 이름을 표와 맞대어 외국어 표기를 찾고, 적힌 외국어 표기를 표와 견준다.

- 표: 한식진흥원 「한식메뉴 외국어표기 길라잡이 800선」 (공공데이터포털 15129784, 2023-06-01 판).
- 결과에는 표의 값, 순번, 정수 가격, 미리 정해 둔 낱말만 싣는다. 입력 글을 되돌려 주지 않는다.
- 번역을 새로 만들지 않는다. 바깥으로 나가는 호출이 없다.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

_DOC = json.loads((Path(__file__).parent / "data" / "hansik800.json").read_text(encoding="utf-8"))
ITEMS: list[dict] = _DOC["items"]
TABLE_EDITION: str = _DOC["edition"]
TABLE_COUNT: int = len(ITEMS)

MAX_TEXT = 20000
MAX_ITEMS = 80

TITLE = "[한식 메뉴 표준 표기 대조]"
FOOT_HOW = "번호는 글에서 메뉴로 읽은 순서입니다. 표기는 표에 실린 그대로이며 새로 번역한 것이 없습니다."
FOOT_BASIS = (
    "기준: 한식진흥원 「한식메뉴 외국어표기 길라잡이 800선」 "
    f"(공공데이터포털 15129784, {TABLE_EDITION} 판, 요리 {TABLE_COUNT}개)."
)
USAGE = "읽는 꼴: 한 줄에 메뉴 하나. 예) 김치찌개 8,000 / 김치찌개 Kimchi Stew 8,000 / 김치찌개 = 辛奇汤"

_HAN = "㐀-䶿一-鿿豈-﫿"
_KANA = "぀-ヿㇰ-ㇿ"


def compact(name: str) -> str:
    """이름에서 한글 음절과 로마자만 남긴다(로마자는 대문자로)."""
    out = []
    for ch in name:
        if "가" <= ch <= "힣":
            out.append(ch)
        elif ("a" <= ch <= "z") or ("A" <= ch <= "Z"):
            out.append(ch.upper())
    return "".join(out)


INDEX: dict[str, dict] = {compact(it["ko"]): it for it in ITEMS}

# 받침 ㅅ이 낱말의 일부인 글자(사이시옷이 아님)
_NOT_SAI_SIOT = frozenset("젓섯맛엿잣못빗옷갓")


def _without_sai_siot(key: str) -> str | None:
    """'순댓국'처럼 '국'·'밥' 앞 글자에 ㅅ 받침이 있는 이름에서 그 받침을 뺀 꼴('순대국')."""
    out = []
    changed = False
    for i, ch in enumerate(key):
        nxt = key[i + 1] if i + 1 < len(key) else ""
        if nxt in ("국", "밥") and "가" <= ch <= "힣" and ch not in _NOT_SAI_SIOT:
            code = ord(ch) - 0xAC00
            if code % 28 == 19:
                ch = chr(0xAC00 + code - 19)
                changed = True
        out.append(ch)
    return "".join(out) if changed else None


def _build_alias() -> dict[str, dict]:
    alias: dict[str, dict] = {}
    for key, it in INDEX.items():
        alt = _without_sai_siot(key)
        if alt and alt not in INDEX and alt not in alias:
            alias[alt] = it
    return alias


ALIAS: dict[str, dict] = _build_alias()

# 차림표에서 자주 보이는 다른 철자 -> 표가 쓰는 철자
ONE_WAY: tuple[tuple[str, str], ...] = (
    ("찌게", "찌개"),
    ("육계장", "육개장"),
    ("설농탕", "설렁탕"),
    ("떡복이", "떡볶이"),
    ("떡뽁이", "떡볶이"),
    ("깍뚜기", "깍두기"),
    ("아구", "아귀"),
    ("쭈꾸미", "주꾸미"),
    ("낚지", "낙지"),
    ("모듬", "모둠"),
    ("닭도리탕", "닭볶음탕"),
    ("꼼장어", "곰장어"),
    ("쇠고기", "소고기"),
    ("모밀", "메밀"),
    ("수재비", "수제비"),
    ("소세지", "소시지"),
    ("쏘세지", "소시지"),
    ("상치", "상추"),
    ("호도과자", "호두과자"),
    ("지리", "맑은탕"),
    ("오뎅", "어묵"),
    ("엘에이", "LA"),
)
# 표 안에서도 두 가지가 함께 쓰이는 낱말
TWO_WAY: tuple[tuple[str, str], ...] = (("달걀", "계란"), ("야채", "채소"))

# 이름 뒤에 붙는 덧말(크기·주문 조건). 이름 전체가 표에 없을 때만 떼고 다시 찾는다.
NOTE_WORDS = frozenset(
    "이상 이하 부터 기준 한정 포장 추가 가능 주문 곱빼기 보통 특 대 중 소 특대 대자 중자 소자 미니 "
    "매운맛 순한맛 보통맛 한마리 반마리 한접시 한그릇 인기 추천 대표 신메뉴 품절 국내산".split()
)
# 메뉴 이름이 아닌 줄(머리말·안내)
SKIP_WORDS = frozenset(
    "메뉴 메뉴판 차림표 차림 식사 식사류 식사메뉴 주류 음료 음료류 음료수 안주 안주류 사이드 사이드메뉴 "
    "추가메뉴 세트 세트메뉴 점심 점심특선 점심메뉴 저녁 저녁메뉴 계절메뉴 대표메뉴 주메뉴 메인 메인메뉴 "
    "가격 가격표 원산지 배달 예약 전화 문의 영업시간 휴무 주소".split()
)
LATIN_STOP = frozenset({"new", "best", "hot", "set", "soldout", "menu", "pop", "no", "vat"})

_LATIN_UNITS = r"(?:kg|g|ml|l|cc|cm|mm|oz|pcs|pc|p|ea)(?![A-Za-z])"
_HANGUL_UNITS = r"(?:인분|인용|인|개입|개|마리|조각|접시|피스|병|잔|줄|판|근|알|쪽|장|꼬치|그릇|박스|명|회|년|월|일|시|분|호|번|층|차|도)"

P_WS = re.compile(r"\s+")
P_SPLIT = re.compile(r"[\r\n/;|·ᆞㆍ•∙‧⋅]|(?<!\d),|,(?!\d{3}(?!\d))|、")
P_PHONE = re.compile(r"(?<!\d)0\d{1,2}[-.) ]\d{3,4}[-. ]\d{4}(?!\d)")
P_PRICE = re.compile(
    r"(?<![\dA-Za-z.,])(?:₩ ?)?(?!0)(\d{1,3}(?:,\d{3})+|\d{3,7})(?: ?원)?"
    r"(?![\d,]|\.\d| ?" + _LATIN_UNITS + r"|" + _HANGUL_UNITS + r")",
    re.I,
)
P_QTY = re.compile(
    r"\d+(?:[.,]\d+)? ?" + _LATIN_UNITS + r"|\d+ ?인분|\d+" + _HANGUL_UNITS,
    re.I,
)
P_LA = re.compile(r"L\. ?A\.? ?(?=갈비)", re.I)
P_LATIN = re.compile(r"[A-Za-z][A-Za-z '’\-&.,()]*")
P_CJK = re.compile("[" + _HAN + _KANA + "々〆]+")
P_HAS_KANA = re.compile("[" + _KANA + "]")
P_HAS_HANGUL = re.compile("[가-힣]")
P_HAS_LETTER = re.compile("[A-Za-z" + _HAN + _KANA + "]")
P_PAREN = re.compile(r"\([^)]*\)")
P_PAREN_IN = re.compile(r"\(([^)]*)\)")
P_NOT_CJK = re.compile("[^" + _HAN + _KANA + "々〆A-Za-z0-9]")
P_EN_ODD = re.compile(r"[a-z][A-Z]|[가-힣]")


@dataclass
class Hit:
    kind: str  # exact | variant | suffix | prefix | none
    item: dict | None = None


@dataclass
class Row:
    no: int
    hit: Hit
    price: int | None
    verdicts: list[str] = field(default_factory=list)


def _candidates(key: str) -> list[str]:
    fixed = key
    for a, b in ONE_WAY:
        if a in fixed:
            fixed = fixed.replace(a, b)
    out: list[str] = []
    if fixed != key:
        out.append(fixed)
    for base in (key, fixed):
        for a, b in TWO_WAY:
            if a in base:
                out.append(base.replace(a, b))
            if b in base:
                out.append(base.replace(b, a))
    seen = {key}
    uniq = []
    for c in out:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    return uniq


def _find_whole(key: str) -> Hit | None:
    """이름 전체가 표에 있는지: 그대로, 사이시옷만 다른 꼴, 다른 철자 순서로 본다."""
    if not key:
        return None
    it = INDEX.get(key)
    if it:
        return Hit("exact", it)
    it = ALIAS.get(key)
    if it:
        return Hit("variant", it)
    for c in _candidates(key):
        it = INDEX.get(c) or ALIAS.get(c)
        if it:
            return Hit("variant", it)
    return None


MAX_KEY = max(len(k) for k in list(INDEX) + list(ALIAS))
MAX_NAME = 60  # 이보다 긴 이름 글은 메뉴 이름으로 보지 않는다


def _find_part(key: str) -> Hit:
    """이름의 뒷부분, 없으면 앞부분이 표에 있는지 본다. 긴 것부터, 두 글자 이상만."""
    if len(key) > MAX_NAME:
        return Hit("none")
    bases = [key] + _candidates(key)
    for base in bases:
        for i in range(max(1, len(base) - MAX_KEY), len(base) - 1):
            it = INDEX.get(base[i:]) or ALIAS.get(base[i:])
            if it:
                return Hit("suffix", it)
    for base in bases:
        for j in range(min(len(base) - 1, MAX_KEY), 1, -1):
            it = INDEX.get(base[:j]) or ALIAS.get(base[:j])
            if it:
                return Hit("prefix", it)
    return Hit("none")


def find_name(name_raw: str) -> Hit | None:
    """이름 글 하나를 표에서 찾는다. 메뉴 이름이 아니면 None."""
    tokens = name_raw.split()
    if not tokens:
        return None
    full = compact("".join(tokens))
    if not full:
        return None
    if len(full) > MAX_NAME:
        return Hit("none")
    hit = _find_whole(full)
    if hit:
        return hit
    if full in SKIP_WORDS or all(compact(t) in NOTE_WORDS or compact(t) in SKIP_WORDS for t in tokens):
        return None
    t = tokens[:]
    while len(t) > 1 and compact(t[0]) in NOTE_WORDS:
        t.pop(0)
        hit = _find_whole(compact("".join(t)))
        if hit:
            return hit
    while len(t) > 1 and compact(t[-1]) in NOTE_WORDS:
        t.pop()
        hit = _find_whole(compact("".join(t)))
        if hit:
            return hit
    return _find_part(compact("".join(t)))


def _norm_latin(v: str) -> str:
    v = unicodedata.normalize("NFKC", v).replace("&", " and ").lower()
    return re.sub(r"[^a-z0-9]", "", v)


def _latin_forms(v: str) -> set[str]:
    v = unicodedata.normalize("NFKC", v)
    forms = {_norm_latin(v), _norm_latin(P_PAREN.sub(" ", v))}
    forms.update(_norm_latin(x) for x in P_PAREN_IN.findall(v))
    forms.discard("")
    return forms


def _norm_cjk(v: str) -> str:
    return P_NOT_CJK.sub("", unicodedata.normalize("NFKC", v))


def _cjk_forms(v: str) -> set[str]:
    v = unicodedata.normalize("NFKC", v)
    forms = {_norm_cjk(v), _norm_cjk(P_PAREN.sub("", v))}
    forms.discard("")
    return forms


def _judge_latin(user: str, it: dict) -> str:
    if P_EN_ODD.search(it["en"]):
        return "영어: 견주지 않음(표의 영어 표기가 고르지 않음)"
    forms = _latin_forms(user)
    if forms & _latin_forms(it["en"]):
        return "영어: 표와 같음"
    if forms & _latin_forms(it["rom"]):
        return "영어: 표의 로마자 표기와 같음"
    return "영어: 표와 다름"


def _judge_han(user: str, it: dict) -> str | None:
    u = _norm_cjk(user)
    in_s = u in _cjk_forms(it["zh_hans"])
    in_t = u in _cjk_forms(it["zh_hant"])
    if in_s and in_t:
        return "중국어: 표와 같음"
    if in_s:
        return "중국어 간체: 표와 같음"
    if in_t:
        return "중국어 번체: 표와 같음"
    if u in _cjk_forms(it["ja"]):
        return "일본어(한자): 표와 같음"
    return None


def _foreign_texts(rest: str) -> tuple[str | None, str | None, list[str]]:
    """이름을 뺀 나머지에서 로마자 글, 일본어 글, 한자 글 묶음을 골라낸다."""
    latin = None
    for m in P_LATIN.finditer(rest):
        cand = m.group(0)
        letters = re.sub(r"[^A-Za-z]", "", cand)
        if len(letters) >= 2 and letters.lower() not in LATIN_STOP:
            latin = cand
            break
    runs = P_CJK.findall(rest)
    kana_idx = [i for i, r in enumerate(runs) if P_HAS_KANA.search(r)]
    ja = None
    han = runs
    if kana_idx:
        a, b = kana_idx[0], kana_idx[-1]
        ja = "".join(runs[a : b + 1])
        han = runs[:a] + runs[b + 1 :]
    return latin, ja, han


def _judge(rest: str, hit: Hit) -> list[str]:
    latin, ja, han = _foreign_texts(rest)
    if latin is None and ja is None and not han:
        return []
    if hit.kind not in ("exact", "variant") or hit.item is None:
        return ["견줄 표기 없음"]
    it = hit.item
    out: list[str] = []
    if latin is not None:
        out.append(_judge_latin(latin, it))
    if ja is not None:
        out.append("일본어: 표와 같음" if _norm_cjk(ja) in _cjk_forms(it["ja"]) else "일본어: 표와 다름")
    if han:
        v = _judge_han("".join(han), it)
        if v:
            out.append(v)
        else:
            for run in han[:2]:
                out.append(_judge_han(run, it) or "한자: 표와 다름")
    uniq: list[str] = []
    for v in out:
        if v not in uniq:
            uniq.append(v)
    return uniq


def _segments(text: str) -> list[str]:
    segs: list[str] = []
    for raw in P_SPLIT.split(text):
        seg = P_WS.sub(" ", raw).strip()
        if not seg:
            continue
        seg = P_PHONE.sub(" ", seg)
        prices = list(P_PRICE.finditer(seg))
        last = 0
        for m in prices[:-1]:
            segs.append(seg[last : m.end()])
            last = m.end()
        segs.append(seg[last:])
    return segs


def _parse_segment(seg: str) -> tuple[str, str, int | None] | None:
    """조각 하나에서 (이름 글, 나머지 글, 가격)을 뽑는다. 한글 이름이 없으면 None."""
    price = None
    m = None
    for m in P_PRICE.finditer(seg):
        pass
    if m is not None:
        price = int(m.group(1).replace(",", ""))
        seg = seg[: m.start()] + " " + seg[m.end() :]
    seg = P_QTY.sub(" ", seg)
    seg = P_LA.sub("LA", seg)
    seg = P_WS.sub(" ", seg).strip()
    first = P_HAS_HANGUL.search(seg)
    if first is None:
        return None
    i0 = first.start()
    start = i0
    while start > 0 and seg[start - 1].isascii() and seg[start - 1].isalpha():
        start -= 1
    j = i0
    n = len(seg)
    while j < n:
        ch = seg[j]
        if "가" <= ch <= "힣" or ch == " ":
            j += 1
            continue
        if ch.isascii() and ch.isalpha() and seg[j - 1] != " ":
            k = j
            while k < n and seg[k].isascii() and seg[k].isalpha():
                k += 1
            if k < n and "가" <= seg[k] <= "힣":
                j = k
                continue
        break
    return seg[start:j], seg[:start] + " " + seg[j:], price


def read_menu(text: str) -> tuple[list[Row], int, list[str]]:
    """글을 읽어 (메뉴 줄, 메뉴로 읽지 않은 줄 수, 안내 줄)을 돌려준다."""
    notes: list[str] = []
    text = unicodedata.normalize("NFKC", text or "")
    if len(text) > MAX_TEXT:
        text = text[:MAX_TEXT]
        notes.append(f"글이 길어 앞의 {MAX_TEXT}자만 읽었습니다.")
    rows: list[Row] = []
    skipped = 0
    cut = False
    for seg in _segments(text):
        parsed = _parse_segment(seg)
        if parsed is None:
            if P_HAS_LETTER.search(seg):
                skipped += 1
            continue
        name_raw, rest, price = parsed
        hit = find_name(name_raw)
        if hit is None:
            skipped += 1
            continue
        if len(rows) >= MAX_ITEMS:
            cut = True
            break
        rows.append(Row(len(rows) + 1, hit, price, _judge(rest, hit)))
    if cut:
        notes.append(f"메뉴가 많아 앞의 {MAX_ITEMS}개만 실었습니다.")
    return rows, skipped, notes


def _cell(v: str) -> str:
    return P_WS.sub(" ", v.replace("|", "/")).strip()


def _lang_cells(it: dict) -> str:
    return " | ".join(_cell(it[k]) for k in ("rom", "en", "ja", "zh_hans", "zh_hant"))


def check_menu_report(text: str) -> str:
    rows, skipped, notes = read_menu(text)
    if not rows:
        lines = [TITLE, "읽은 메뉴 0개.", USAGE]
        if skipped:
            lines.append(f"메뉴 이름으로 읽지 않은 줄 {skipped}개(머리말·안내 낱말이거나 한글 이름이 없는 줄).")
        lines += notes + ["", FOOT_BASIS]
        return "\n".join(lines)

    found = [r for r in rows if r.hit.kind in ("exact", "variant")]
    missing = [r for r in rows if r.hit.kind not in ("exact", "variant")]
    part = [r for r in missing if r.hit.kind in ("suffix", "prefix")]
    verdicts = [v for r in rows for v in r.verdicts]
    differ = sum(1 for v in verdicts if v.endswith("표와 다름"))
    unjudged = sum(1 for v in verdicts if v.startswith("견줄") or "견주지 않음" in v)

    head = f"읽은 메뉴 {len(rows)}개 · 표에 있는 이름 {len(found)}개 · 표에 없는 이름 {len(missing)}개"
    if part:
        head += f"(이 가운데 이름 일부가 표에 있는 것 {len(part)}개)"
    if verdicts:
        head += f" · 적힌 외국어 표기 {len(verdicts)}개(표와 다른 것 {differ}개, 견주지 못한 것 {unjudged}개)"
    lines = [TITLE, head, ""]
    lines.append("| 번호 | 표의 한글 이름 | 결과 | 로마자 | 영어 | 일본어 | 중국어 간체 | 중국어 번체 | 적힌 외국어 표기 | 가격 |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        price = f"{r.price:,}원" if r.price is not None else "-"
        judged = " · ".join(r.verdicts) if r.verdicts else "-"
        if r.hit.kind in ("exact", "variant") and r.hit.item is not None:
            result = "표에 있음" if r.hit.kind == "exact" else "표에 있음(표의 이름과 철자가 다름)"
            lines.append(f"| {r.no} | {_cell(r.hit.item['ko'])} | {result} | {_lang_cells(r.hit.item)} | {judged} | {price} |")
        else:
            lines.append(f"| {r.no} | - | 표에 없음 | - | - | - | - | - | {judged} | {price} |")

    fixes: list[str] = []
    for r in found:
        it = r.hit.item
        for v in r.verdicts:
            if v == "영어: 표와 다름":
                fixes.append(f"- {r.no}번 {_cell(it['ko'])}: 영어 → {_cell(it['en'])}")
            elif v == "일본어: 표와 다름":
                fixes.append(f"- {r.no}번 {_cell(it['ko'])}: 일본어 → {_cell(it['ja'])}")
            elif v == "한자: 표와 다름":
                fixes.append(f"- {r.no}번 {_cell(it['ko'])}: 중국어 간체 → {_cell(it['zh_hans'])} / 중국어 번체 → {_cell(it['zh_hant'])}")
    if fixes:
        lines.append("")
        lines.append(f"표와 다르게 적힌 표기 {len(fixes)}곳 (화살표 오른쪽이 표의 표기)")
        lines += fixes

    if part:
        lines.append("")
        lines.append("이름 일부가 표에 있는 메뉴 (참고용. 아래 표기는 그 일부의 표기이며 메뉴 전체의 표기가 아닙니다.)")
        lines.append("| 번호 | 표에 있는 부분 | 자리 | 로마자 | 영어 | 일본어 | 중국어 간체 | 중국어 번체 |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for r in part:
            where = "뒷부분" if r.hit.kind == "suffix" else "앞부분"
            lines.append(f"| {r.no} | {_cell(r.hit.item['ko'])} | {where} | {_lang_cells(r.hit.item)} |")

    odd = [str(r.no) for r in rows if r.hit.item is not None and P_EN_ODD.search(r.hit.item["en"])]
    lines.append("")
    if missing:
        lines.append(f"표에 없는 메뉴 {len(missing)}개는 표기를 싣지 않았습니다. 이 표에 없는 이름은 번역하지 않습니다.")
    if odd:
        lines.append(f"{', '.join(odd)}번: 표의 영어 표기에 낱말을 붙여 쓴 곳이 있습니다. 표에 실린 그대로 옮겼습니다.")
    if skipped:
        lines.append(f"메뉴 이름으로 읽지 않은 줄 {skipped}개(머리말·안내 낱말이거나 한글 이름이 없는 줄).")
    lines += notes
    lines.append(FOOT_HOW)
    lines.append(FOOT_BASIS)
    return "\n".join(lines)
