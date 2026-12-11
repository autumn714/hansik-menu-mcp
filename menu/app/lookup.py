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
from functools import lru_cache
from pathlib import Path

_DOC = json.loads((Path(__file__).parent / "data" / "hansik800.json").read_text(encoding="utf-8"))
ITEMS: list[dict] = _DOC["items"]
TABLE_EDITION: str = _DOC["edition"]
TABLE_COUNT: int = len(ITEMS)

MAX_TEXT = 20000
MAX_ITEMS = 40  # 표가 길면 옮겨 적는 쪽이 느려지고 잘릴 수 있어 줄 수를 막는다

TITLE = "[한식 메뉴 표준 표기 대조]"
FOOT_HOW = "번호는 글에서 메뉴로 읽은 순서입니다. 표기는 표에 실린 그대로이며 새로 번역한 것이 없습니다."
FOOT_BASIS = (
    "기준: 한식진흥원 「한식메뉴 외국어표기 길라잡이 800선」 "
    f"(공공데이터포털 15129784, {TABLE_EDITION} 판, 요리 {TABLE_COUNT}개)."
)
USAGE = "읽는 꼴: 한 줄에 메뉴 하나. 예) 김치찌개 8,000 / 김치찌개 Kimchi Stew 8,000 / 김치찌개 = 辛奇汤"

_HAN = "㐀-䶿一-鿿豈-﫿"
_KANA = "぀-ヿㇰ-ㇿ"
# 가나인지 가를 때 쓰는 글자. 가운뎃점(・ U+30FB)과 장음표(ー U+30FC)는 뺀다('辛奇汤・辛奇湯'은 일본어가 아니다).
_KANA_LETTERS = "぀-ゟ゠-ヺヽ-ヿㇰ-ㇿ"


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


def _drop_siot(key: str) -> str | None:
    """끝 글자가 아닌 자리의 ㅅ 받침을 모두 뺀 꼴('머릿고기' -> '머리고기'). _NOT_SAI_SIOT 글자와 '헛'은 그대로 둔다."""
    out = []
    changed = False
    for i, ch in enumerate(key):
        if i < len(key) - 1 and "가" <= ch <= "힣" and ch not in _NOT_SAI_SIOT and ch != "헛":
            code = ord(ch) - 0xAC00
            if code % 28 == 19:
                ch = chr(0xAC00 + code - 19)
                changed = True
        out.append(ch)
    return "".join(out) if changed else None


def _with_sai_siot(key: str) -> str | None:
    """'국'·'밥' 바로 앞의 받침 없는 글자(첫 글자는 빼고)에 ㅅ 받침을 넣은 꼴('순대국밥' -> '순댓국밥')."""
    out = []
    changed = False
    for i, ch in enumerate(key):
        nxt = key[i + 1] if i + 1 < len(key) else ""
        if i > 0 and nxt in ("국", "밥") and "가" <= ch <= "힣" and (ord(ch) - 0xAC00) % 28 == 0:
            ch = chr(ord(ch) + 19)
            changed = True
        out.append(ch)
    return "".join(out) if changed else None


def _build_alias() -> dict[str, dict]:
    """사이시옷만 다른 꼴 -> 표의 요리. 국·밥 앞 ㅅ 받침을 뺀 꼴을 먼저 넣고, 다른 자리의 ㅅ 받침을 뺀 꼴과
    국·밥 앞에 ㅅ 을 넣은 꼴을 그 뒤에 넣는다(먼저 넣은 것이 남는다)."""
    alias: dict[str, dict] = {}
    for makers in ((_without_sai_siot,), (_drop_siot, _with_sai_siot)):
        for key, it in INDEX.items():
            for make in makers:
                alt = make(key)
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
    ("떡볶기", "떡볶이"),
    ("떡뽁기", "떡볶이"),
    ("떡볶끼", "떡볶이"),
    ("닭계장", "닭개장"),
    ("육게장", "육개장"),
    ("삼게탕", "삼계탕"),
    ("쭈구미", "주꾸미"),
    ("소배기", "소박이"),
    ("차돌배기", "차돌박이"),
    ("깎두기", "깍두기"),
    ("복음", "볶음"),
    ("꼬지", "꼬치"),
    ("간장개장", "간장게장"),
    ("양념개장", "양념게장"),
    ("대개찜", "대게찜"),
    ("꽃개", "꽃게"),
    ("이면수", "임연수"),
    ("미싯가루", "미숫가루"),
    ("무우", "무"),
    ("사라다", "샐러드"),
)
# 표 안에서도 두 가지가 함께 쓰이는 낱말
TWO_WAY: tuple[tuple[str, str], ...] = (("달걀", "계란"), ("야채", "채소"))

# 이름 뒤에 붙는 덧말(크기·주문 조건). 이름 전체가 표에 없을 때만 떼고 다시 찾는다.
NOTE_WORDS = frozenset(
    "이상 이하 부터 기준 한정 포장 추가 가능 주문 곱빼기 곱배기 보통 특 대 중 소 특대 대자 중자 소자 대짜 중짜 소짜 "
    "미니 단품 매운맛 순한맛 보통맛 한마리 반마리 한접시 한그릇 인기 추천 대표 신메뉴 품절 국내산 국산 수입산 "
    "예약 배달 시가 싯가 별도 각 포함".split()
)
# 외국어 표기 앞뒤에 붙는 언어 딱지('김치찌개 영어:', '영문 표기')
LANG_WORDS = frozenset("영어 영문 일본어 일어 일문 중국어 중문 간체 번체 로마자 외국어 표기 번역".split())
# 메뉴 이름이 아닌 줄(머리말·안내)
SKIP_WORDS = (
    frozenset(
        "메뉴 메뉴판 차림표 차림 식사 식사류 식사메뉴 주류 음료 음료류 음료수 안주 안주류 사이드 사이드메뉴 "
        "추가메뉴 세트 세트메뉴 점심 점심특선 점심메뉴 저녁 저녁메뉴 계절메뉴 대표메뉴 주메뉴 메인 메인메뉴 "
        "가격 가격표 원산지 배달 예약 전화 문의 영업시간 휴무 주소".split()
    )
    | LANG_WORDS
)
# 영어 딱지 낱말(표시·안내·크기·매운 정도). 로마자 덩이에 이 낱말만 있으면 외국어 표기로 보지 않는다.
LATIN_STOP = frozenset(
    "new best hot set soldout menu pop no vat signature special premium takeout take out since open tel "
    "spicy mild hit pick md event lunch large regular small medium serving servings lv".split()
)
# 표기로 보지 않는 한자 메모(원산지·등급). 한 글자 한자(大·特)도 표기로 보지 않는다.
HAN_NOTES = frozenset("國內産 國內產 國內山 國內 國産 國產 国内产 国内産 国内 国产 国産 輸入産 輸入 韓牛 韩牛".split())
# 줄 첫머리에 오면 그 줄 전체가 안내인 낱말(원산지 표시·영업 안내)
INFO_LINE_WORDS = ("원산지", "영업시간", "전화", "주소", "문의", "예약", "배달", "휴무", "정기휴무", "주차", "계좌", "사업자")
# 이름 글 안에 있으면 안내로 보는 낱말. 표에 없는 이름에만 쓴다.
INFO_WORDS = frozenset(
    "원산지 영업시간 전화 주소 문의 예약 배달 휴무 정기휴무 연중무휴 주차 브레이크타임 라스트오더 화장실 와이파이".split()
)
# 이름 낱말 안에 들어 있으면 안내로 보는 글('대표전화', '카드결제'). 표에 없는 이름에만 쓴다.
INFO_PARTS = ("전화", "결제", "번호", "계좌", "카드")
# 괄호 덩이: 여는 괄호 -> 닫는 괄호
BRACKETS = {"(": ")", "[": "]", "<": ">", "【": "】", "《": "》", "〈": "〉", "「": "」", "『": "』"}
# 머리말 뒤에 오면 그 뒤의 다음 이름을 읽는 글자(쌍점, 닫는 괄호)
HEAD_ENDS = frozenset(":" + "".join(BRACKETS.values()))
# 줄 안 나눔표를 나누지 않는 괄호 안을 셀 때 쓰는 괄호
_OPENERS = frozenset("([{<【《〈「『")
_CLOSERS = frozenset(")]}>】》〉」』")

_LATIN_UNITS = r"(?:kcal|cal|kg|g|ml|l|cc|cm|mm|oz|pcs|pc|p|ea)(?![A-Za-z])"
# 숫자 뒤에 띄어 써도 단위로 보는 것(여러 글자 단위와 %). 한 글자 한글 단위는 붙여 쓴 것만 본다.
_SPACED_UNITS = r"(?:" + _LATIN_UNITS + r"|%|그램|그람|킬로|키로|리터|밀리|미리)"
_HANGUL_UNITS = r"(?:인분|인용|인|개입|개|마리|조각|접시|피스|병|잔|줄|판|근|알|쪽|장|꼬치|그릇|박스|명|회|년|월|일|시|분|호|번|층|차|도)"

P_WS = re.compile(r"\s+")
# str.splitlines 와 같은 줄 바꿈 글자
P_LINE = re.compile(r"[\r\n\v\f\x1c-\x1e\x85" + chr(0x2028) + chr(0x2029) + "]+")
# 한 줄 안의 나눔표. '・'는 한글 옆에 있을 때만(일본어 표기 안의 '・'는 나누지 않는다).
P_INLINE = re.compile(r"[/;|·ᆞㆍ•∙‧⋅]|(?<!\d),|,(?!\d{3}(?!\d))|、|(?<=[가-힣])\s*・|・(?=\s*[가-힣])")
P_FIRST_WORD = re.compile(r"[^가-힣A-Za-z0-9]*([가-힣]+)")
P_ORIGIN = re.compile(
    r"원산지|국내산|국산|수입산|외국산|중국산|미국산|호주산|칠레산|러시아산|베트남산|태국산|캐나다산|스페인산|독일산"
    r"|브라질산|노르웨이산|뉴질랜드산|멕시코산|원양산|일본산|페루산|덴마크산|프랑스산|벨기에산|네덜란드산|아르헨티나산"
)
P_TOKEN = re.compile(r"[a-z0-9]+")
# 전화번호(지역번호 꼴과 15xx·16xx·18xx 대표번호)
P_PHONE = re.compile(r"(?<!\d)(?:0\d{1,2}[-.) ]\d{3,4}|1[568]\d{2})[-. ]\d{4}(?!\d)")
# 가격: 쉼표 묶음은 999,999,999 까지. 점선 뒤 숫자는 읽고 소수는 읽지 않는다.
P_PRICE = re.compile(
    r"(?<![\dA-Za-z,])(?<!\d\.)(?:₩ ?)?(?!0)(\d{1,3}(?:,\d{3}){1,2}|\d{3,7})(?: ?원)?"
    r"(?![\d,]|\.\d| ?" + _SPACED_UNITS + r"|" + _HANGUL_UNITS + r")",
    re.I,
)
# 수량·무게 표기. 숫자 덩어리 첫 자리에서만 시작한다(긴 숫자열에서 역추적하지 않게).
P_QTY = re.compile(
    r"(?<!\d)(?:\d+(?:[.,]\d+)? ?" + _SPACED_UNITS + r"|\d+ ?인분|\d+" + _HANGUL_UNITS + r")",
    re.I,
)
# 'LA 갈비'·'L.A.갈비'·'L A 갈비'를 'LA갈비'로. 영어 낱말 끝의 la('Gala 갈비탕')는 잡지 않는다.
P_LA = re.compile(r"(?<![A-Za-z])L\.? ?A\.? ?(?=갈비)", re.I)
# 로마자 덩이. – — : " “ ” [ ] = + 도 덩이 안에 둔다('Gomtang – Bear Soup'을 한 덩이로).
P_LATIN = re.compile(r"[A-Za-z][A-Za-z '’\-&.,()–—:\"“”\[\]=+]*")
P_WORD = re.compile(r"[A-Za-z]+")
# 가나·한자 바로 앞에 붙은 로마자('LAカルビ'의 LA). 영어 표기로 고르지 않는다.
# 가운뎃점(・) 앞의 로마자는 붙은 것으로 보지 않는다('Kimchi Stew・キムチチゲ'의 Stew 는 영어 쪽).
P_GLUED = re.compile("(?<![A-Za-z])[A-Za-z]+(?!・)(?=[" + _HAN + _KANA + "々〆])")
P_CJK = re.compile("[" + _HAN + _KANA + "々〆]+")
P_HAS_KANA = re.compile("[" + _KANA_LETTERS + "]")
P_HAS_HANGUL = re.compile("[가-힣]")
P_HAS_LETTER = re.compile("[A-Za-z" + _HAN + _KANA + "]")
# 겹괄호 없는 괄호 덩이(닫히지 않은 괄호가 많아도 역추적하지 않게)
P_PAREN = re.compile(r"\([^()]*\)")
P_PAREN_IN = re.compile(r"\(([^()]*)\)")
# 한자·가나 표기를 견줄 때 지우는 글자(로마자도 지운다: 표의 'LAカルビ'와 적힌 'カルビ'를 같은 꼴로)
P_NOT_CJK = re.compile("[^" + _HAN + _KANA + "々〆0-9]")
P_EN_ODD = re.compile(r"[a-z][A-Z]|[가-힣]")
# 메뉴 이름이 아니라 문장으로 보는 끝말(부탁·물음·설명). 표에 없는 이름에만 쓴다.
# '마요'(참치마요)와 '이다'(사이다)처럼 메뉴 이름에 나오는 끝말은 넣지 않는다.
P_SENTENCE_END = re.compile(
    r"(?:니다|니까|(?<!마)요|줘|줄래|뭐야|뭐지|맞아|맞지|맞나|맞니|인데|는데|던데|할까|될까|일까|인가|어때)$"
)
# 연도 표기('since 1985', 'est. 2010'). 가격으로 읽지 않게 조각을 나누기 전에 지운다.
P_SINCE = re.compile(r"(?i)\b(?:since|est\.?)\s*(?:19|20)\d{2}\b")
# 가격으로 읽지 않는 값('8.0', '4천원', '1만원') 뒤에 한글 이름이 오면 거기서 조각을 나눈다. 뒤가 단위이면 나누지 않는다:
# P_PRICE 처럼 여러 글자 단위는 띄어 써도, 한 글자 단위(근·도·장 등)는 붙여 쓴 것만 본다.
# '1.5만원'·'1.5 만원'은 '1.5' 뒤에서 나누지 않는다('만원'을 메뉴로 읽지 않게). '8.0 만두'는 나눈다.
_SOFT_UNITS = r"(?:인분|인용|개입|마리|그릇|접시|조각|피스|꼬치|박스|그램|그람|킬로|키로|리터|밀리|미리|원)"
P_SOFT_PRICE = re.compile(
    r"(?<![\d.,])(?:\d{1,2}\.\d{1,2}|\d{1,3}(?:\.\d)? ?[천만] ?원?)(?![\d,])(?=\s*[가-힣])"
    r"(?!\s*" + _SOFT_UNITS + r"|" + _HANGUL_UNITS + r"|\s*[천만](?:원|(?![가-힣])))"
)
# 가게 안내 표시(시각, 대표번호, 영업일, 할인, 리뷰, 주문 조건, 주소). 이런 줄에서 표에 없는 조각은 메뉴로 읽지 않는다.
P_SHOP_NOTE = re.compile(
    r"\d{1,2}:\d{2}|(?<![\d-])1\d{3}-\d{4}(?!\d)|평일|주말|공휴일|할인|리뷰|최소\s?주문|주문\s?전화|배달\s?팁|배달비"
    r"|(?<![가-힣])[가-힣]{1,8}[구군]\s[가-힣]{1,10}[로길동]\s?\d"
)
P_SHORT_NAME = re.compile(r"[가-힣]{1,3}")  # fullmatch 로 쓴다
P_LEAD_NAME = re.compile(r"\s*([가-힣 ]+)")
P_LEAD_SHORT = re.compile(r"\s*([가-힣]{1,3})(?![가-힣])")
P_HANGUL_WORDS = re.compile(r"[가-힣 ]+")  # fullmatch 로 쓴다


@dataclass
class Hit:
    kind: str  # exact | variant | suffix | prefix | none
    item: dict | None = None
    read: str | None = None  # 한 글자 차이로 찾았을 때 받은 이름(한글 음절만)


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
    # 입력 쪽에서 국·밥 앞의 ㅅ 받침을 뺀 꼴('순댓국밥' -> 표의 '순대국밥')
    alt = _without_sai_siot(key)
    it = INDEX.get(alt) if alt else None
    if it:
        return Hit("variant", it)
    return None


MAX_KEY = max(len(k) for k in list(INDEX) + list(ALIAS))
MAX_NAME = 60  # 이보다 긴 이름 글은 메뉴 이름으로 보지 않는다


# 뒷부분 찾기에서 받지 않는 짝(입력 이름의 끝, 표 이름). 표 이름이 전혀 다른 음식의 일부로 잡히는 것이다.
PART_BLOCK: tuple[tuple[str, str], ...] = (
    ("탕수육", "수육"),
    ("고추잡채", "잡채"),
    ("부추잡채", "잡채"),
    # 한과가 아닌 강정
    ("새우강정", "강정"),
    ("치킨강정", "강정"),
    ("오징어강정", "강정"),
    ("순살강정", "강정"),
    ("똥집강정", "강정"),
    ("감자강정", "강정"),
    ("고구마강정", "강정"),
    ("떡강정", "강정"),
    ("두부강정", "강정"),
    ("어묵강정", "강정"),
    ("만두강정", "강정"),
    # 소고기가 아닌 육회
    ("연어육회", "육회"),
    ("참치육회", "육회"),
    ("광어육회", "육회"),
    ("방어육회", "육회"),
    ("문어육회", "육회"),
    ("생선육회", "육회"),
    ("닭육회", "육회"),
    ("말육회", "육회"),
    ("문어죽", "어죽"),
    ("오징어죽", "어죽"),
    ("전복국", "복국"),
)
# 뒷부분 찾기에서 잘린 자리에 걸치면 받지 않는 낱말('야채만두'를 '채만두', '전복튀김'을 '복튀김'으로 끊지 않는다)
CUT_WORDS = ("야채", "전복", "된장", "내장", "문어", "오징어")


def _bad_suffix(base: str, i: int) -> bool:
    """뒷부분 base[i:]가 다른 음식의 일부로 잡혔는지 본다(막음 짝이거나, 잘린 자리에 CUT_WORDS 낱말이 걸침)."""
    part = base[i:]
    if any(part == p and base.endswith(w) for w, p in PART_BLOCK):
        return True
    return any(base.startswith(w, k) for w in CUT_WORDS for k in range(max(0, i - len(w) + 1), i))


def _find_part(key: str) -> Hit:
    """이름의 뒷부분, 없으면 앞부분이 표에 있는지 본다. 긴 것부터, 두 글자 이상만."""
    if len(key) > MAX_NAME:
        return Hit("none")
    bases = [key] + _candidates(key)
    for base in bases:
        for i in range(max(1, len(base) - MAX_KEY), len(base) - 1):
            it = INDEX.get(base[i:]) or ALIAS.get(base[i:])
            if it and not _bad_suffix(base, i):
                return Hit("suffix", it)
    for base in bases:
        for j in range(min(len(base) - 1, MAX_KEY), 1, -1):
            if base[j - 1 : j + 1] in ("국수", "전골"):
                continue  # '김치국수'를 김칫국, '동태전골'을 동태전으로 끊지 않는다
            it = INDEX.get(base[:j]) or ALIAS.get(base[:j])
            if it:
                return Hit("prefix", it)
    return Hit("none")


def _jamo(ch: str) -> tuple[int, int, int] | None:
    c = ord(ch) - 0xAC00
    return (c // 588, (c % 588) // 28, c % 28) if 0 <= c < 11172 else None


def _find_near(key: str) -> Hit | None:
    """사진에서 한 글자를 흐리게 읽은 이름('돌솥비빕밥')을 표 이름에 붙인다.
    네 글자 이상, 끝 글자가 아닌 한 글자에서 자모 하나만 다르고, 그런 표 이름이 하나뿐일 때만 쓴다.
    끝 글자는 음식 종류가 바뀌는 자리('된장국'/'된장죽')라 보지 않는다."""
    if len(key) < 4 or any(_jamo(ch) is None for ch in key):
        return None
    found = None
    for name, it in INDEX.items():
        if len(name) != len(key) or name == key:
            continue
        diff = [i for i in range(len(key)) if key[i] != name[i]]
        if len(diff) != 1 or diff[0] == len(key) - 1:
            continue
        a, b = _jamo(key[diff[0]]), _jamo(name[diff[0]])
        if b is None or sum(x != y for x, y in zip(a, b)) != 1:
            continue
        if found is not None and found is not it:
            return None  # 후보가 둘 이상이면 고르지 않는다
        found = it
    return Hit("variant", found, key) if found is not None else None


NOTE_ONLY = Hit("note")  # 이름 자리에 덧말만 있음(예: '(특)갈비탕'의 '특'). 그 뒤의 글에서 다시 찾는다.


def find_name(name_raw: str) -> Hit | None:
    """이름 글 하나를 표에서 찾는다. 메뉴 이름이 아니면 None, 덧말뿐이면 NOTE_ONLY."""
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
    if all(compact(t) in NOTE_WORDS for t in tokens):
        return NOTE_ONLY
    if full in SKIP_WORDS or all(compact(t) in NOTE_WORDS or compact(t) in SKIP_WORDS for t in tokens):
        return None
    # 앞의 덧말·머리말('추천', '점심특선'), 뒤의 덧말('곱빼기', '시가')을 떼고 다시 찾는다
    t = tokens[:]
    while not hit and len(t) > 1 and (compact(t[0]) in NOTE_WORDS or compact(t[0]) in SKIP_WORDS):
        t.pop(0)
        hit = _find_whole(compact("".join(t)))
    while not hit and len(t) > 1 and compact(t[-1]) in NOTE_WORDS:
        t.pop()
        hit = _find_whole(compact("".join(t)))
    if hit:
        if compact(tokens[0]) == "소" and "Pork" in hit.item["en"] and "Beef" not in hit.item["en"]:
            # 앞의 '소'를 크기 덧말로 떼어 돼지고기 요리가 되면('소 머릿고기') 표에 있다고 하지 않는다
            return _find_part(full)
        return hit
    # 붙여 쓴 '특'('특설렁탕'). '특'으로 시작하는 표 이름은 없다.
    if full.startswith("특") and len(full) > 2:
        hit = _find_whole(full[1:])
        if hit:
            return hit
    # 앞뒤의 언어 딱지('김치찌개 영어:', '영문 표기')를 떼어 찾고, 표에 그대로 있을 때만 쓴다
    lang = tokens[:]
    while len(lang) > 1 and compact(lang[-1]) in LANG_WORDS:
        lang.pop()
    while len(lang) > 1 and compact(lang[0]) in LANG_WORDS:
        lang.pop(0)
    if len(lang) < len(tokens):
        hit = find_name(" ".join(lang))
        if hit is not None and hit is not NOTE_ONLY and hit.kind in ("exact", "variant"):
            return hit
    near = _find_near(compact("".join(t)))
    if near:
        return near
    return _find_part(compact("".join(t)))


def _norm_latin(v: str) -> str:
    v = unicodedata.normalize("NFKC", v).replace("&", " and ").lower()
    return re.sub(r"[^a-z0-9]", "", v)


def _value_parts(v: str) -> list[str]:
    """표 값에 두 표기가 함께 실린 것('A / B', '(소) A(돼지) B')을 표기마다 나눈다."""
    out: list[str] = []
    for p in v.split(" / "):
        out += [x for x in P_PAREN.split(p) if x.strip()]
    return out


@lru_cache(maxsize=8192)
def _latin_forms(v: str) -> frozenset[str]:
    """표의 영어·로마자 값 하나를 견줄 꼴들. 표 값에만 쓴다(같은 값을 여러 번 보므로 기억해 둔다)."""
    v = unicodedata.normalize("NFKC", v)
    forms = {_norm_latin(v), _norm_latin(P_PAREN.sub(" ", v))}
    forms.update(_norm_latin(x) for x in P_PAREN_IN.findall(v))
    # 두 표기가 함께 실린 값('Boiled Beef Slices / Boiled Pork Slices')은 표기 하나하나도 넣는다
    forms.update(_norm_latin(p) for p in _value_parts(v))
    forms.discard("")
    return frozenset(forms)


def _build_latin_owners() -> dict[str, frozenset[str]]:
    """표의 영어·로마자 꼴 -> 그 꼴을 가진 요리 이름들."""
    owners: dict[str, set[str]] = {}
    for it in ITEMS:
        for f in _latin_forms(it["en"]) | _latin_forms(it["rom"]):
            owners.setdefault(f, set()).add(it["ko"])
    return {f: frozenset(names) for f, names in owners.items()}


LATIN_OWNERS: dict[str, frozenset[str]] = _build_latin_owners()


def _norm_cjk(v: str) -> str:
    # 로마자와 가운뎃점(・)은 빼고 견준다('LAカルビ'와 'カルビ', 'キムチ・チゲ'와 'キムチチゲ'는 같은 꼴)
    return P_NOT_CJK.sub("", unicodedata.normalize("NFKC", v)).replace("・", "")


@lru_cache(maxsize=8192)
def _cjk_forms(v: str) -> frozenset[str]:
    """표의 일본어·중국어 값 하나를 견줄 꼴들. 표 값에만 쓴다."""
    v = unicodedata.normalize("NFKC", v)
    forms = {_norm_cjk(v), _norm_cjk(P_PAREN.sub("", v))}
    # 두 표기가 함께 실린 값('(소) 辣炒牛肠(돼지) 辣炒猪肠')은 표기 하나하나도 넣는다
    forms.update(_norm_cjk(p) for p in _value_parts(v))
    forms.discard("")
    return frozenset(forms)


def _latin_tokens(v: str) -> list[str]:
    v = unicodedata.normalize("NFKC", v).replace("&", " and ").lower()
    return P_TOKEN.findall(v)


def _latin_parts(v: str) -> list[str]:
    """괄호 밖 글과 괄호 안 글을 따로 나눈다."""
    v = unicodedata.normalize("NFKC", v)
    parts = [P_PAREN.sub(" ", v)] + P_PAREN_IN.findall(v)
    return [p for p in parts if _norm_latin(p)]


def _part_kind(part: str, it: dict) -> str:
    """로마자 글 한 덩이를 가른다: 표의 영어 표기(en), 표의 로마자 표기(rom), 영어 표기에 다른 말이 붙음(en+), 그 밖(other)."""
    n = _norm_latin(part)
    if n in _latin_forms(it["en"]):
        return "en"
    if n in _latin_forms(it["rom"]):
        return "rom"
    toks = _latin_tokens(part)
    en = _latin_tokens(P_PAREN.sub(" ", it["en"]))
    rom = _latin_tokens(P_PAREN.sub(" ", it["rom"]))
    if en and len(toks) > len(en):
        if toks[: len(en)] == en:
            return "en" if toks[len(en) :] == rom else "en+"
        if toks[-len(en) :] == en:
            return "en" if toks[: -len(en)] == rom else "en+"
    # 앞·뒤에 맞지 않아도 표의 영어가 낱말 경계에서 시작하고 끝나게 들어 있으면 말이 붙은 것이다
    # ('Spicy Kimchi Stew with Pork', 띄어쓰기만 다른 'Spicy Stir-fried Ricecake'). 낱말 가운데에서는 맞추지 않는다.
    enn = "".join(en)
    if enn:
        joined = "".join(toks)
        bounds = {0}
        pos = 0
        for t in toks:
            pos += len(t)
            bounds.add(pos)
        if any(joined.startswith(enn, s) and s + len(enn) in bounds for s in bounds):
            return "en+"
    return "other"


def _judge_latin(user: str, it: dict) -> str:
    if P_EN_ODD.search(it["en"]):
        return "영어: 견주지 않음(표의 영어 표기가 고르지 않음)"
    parts = _latin_parts(user)
    kinds = [_part_kind(p, it) for p in parts]
    # 적힌 글 전체나 괄호 안팎 덩이 하나가 다른 요리의 표 영어·로마자 표기이면 다르다('제육볶음 Stir-fried Pork Rind').
    # 다만 덩이 가운데 이 요리의 표 영어가 그대로 있으면 덩이는 보지 않는다('군만두 Pan-fried Dumpling (Mandu)'의 Mandu 는 덧붙인 말).
    for v in ([user] if "en" in kinds else [user] + parts):
        owners = LATIN_OWNERS.get(_norm_latin(v))
        if owners and it["ko"] not in owners:
            return "영어: 표와 다름"
    whole = _part_kind(user, it)
    if whole == "en":
        return "영어: 표와 같음"
    if "en" in kinds or "en+" in kinds:
        # 괄호 안팎 가운데 한쪽이 표의 영어 표기다. 나머지가 로마자 표기뿐이면 같다고 본다.
        if all(k in ("en", "rom") for k in kinds):
            return "영어: 표와 같음"
        return "영어: 표와 같음(덧붙인 말 있음)"
    if whole == "rom" or (kinds and all(k == "rom" for k in kinds)):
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


def _han_note(run: str) -> bool:
    """가나 없는 한자 덩이가 표기가 아닌 메모인지: 한 글자 한자(大·特) 또는 원산지·등급 메모(國産·韓牛)."""
    return len(run) < 2 or run in HAN_NOTES


def _foreign_texts(rest: str) -> tuple[str | None, str | None, list[str]]:
    """이름을 뺀 나머지에서 로마자 글, 일본어 글, 한자 글 묶음을 골라낸다."""
    # 로마자: 가나·한자에 붙은 로마자는 빼고 찾는다. 딱지 낱말을 뺀 글자가 2자 미만인 덩이는 건너뛰고,
    # 남은 덩이를 모두 빈칸으로 잇는다. 판정에는 덩이 글을 그대로 넘긴다(표의 영어에도 Spicy·Small 이 있다).
    chunks: list[str] = []
    for m in P_LATIN.finditer(P_GLUED.sub(" ", rest)):
        cand = m.group(0)
        if sum(len(w) for w in P_WORD.findall(cand) if w.lower() not in LATIN_STOP) >= 2:
            chunks.append(cand)
    latin = " ".join(chunks) if chunks else None
    # 한자·가나 덩이: 앞뒤의 '・'를 떼고, '・'·'ー'만 남은 덩이는 버린다. 가나가 없는 덩이는 '・'에서 나눠
    # 한자 덩이 여럿으로 본다('辛奇汤・辛奇湯'). 덩이마다 괄호 안인지 적어 둔다.
    runs: list[tuple[str, bool]] = []
    depth = 0
    last = 0
    for m in P_CJK.finditer(rest):
        for ch in rest[last : m.start()]:
            if ch == "(":
                depth += 1
            elif ch == ")" and depth:
                depth -= 1
        last = m.end()
        run = m.group(0).strip("・")
        if not run.strip("・ー"):
            continue
        if P_HAS_KANA.search(run):
            runs.append((run, depth > 0))
        else:
            runs += [(p, depth > 0) for p in run.split("・") if p.strip("ー")]
    kana_idx = [i for i, (r, _) in enumerate(runs) if P_HAS_KANA.search(r)]
    ja = None
    han = runs
    if kana_idx:
        a, b = kana_idx[0], kana_idx[-1]
        ja = "".join(r for r, _ in runs[a : b + 1])
        han = runs[:a] + runs[b + 1 :]
    # 괄호 밖에 다른 한자·가나 표기가 있으면 괄호 안 한자 덩이('(一人份)', '（辛口）')는 덧말로 보고 뺀다
    outside = any(not inside and (P_HAS_KANA.search(r) or not _han_note(r)) for r, inside in runs)
    han_runs = [r for r, inside in han if not _han_note(r) and not (inside and outside)]
    return latin, ja, han_runs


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
            for run in han:
                out.append(_judge_han(run, it) or "한자: 표와 다름")
    uniq: list[str] = []
    for v in out:
        if v not in uniq:
            uniq.append(v)
    return uniq


@dataclass
class Line:
    segs: list[str]
    info: bool = False  # 첫 낱말이 안내 낱말(원산지 말고)인 줄. 표에 있는 이름이 나올 때만 읽는다.
    shop: bool = False  # 시각·대표번호·할인·주소 같은 가게 안내 표시가 있는 줄


def _split_inline(line: str) -> list[str]:
    """줄을 나눔표로 나눈다. 괄호 안의 나눔표('불고기(간장/고추장)')에서는 나누지 않는다. 괄호 짝이 안 맞으면 모두 나눈다."""
    depth = 0
    inside: list[bool] = []
    for ch in line:
        inside.append(depth > 0)
        if ch in _OPENERS:
            depth += 1
        elif ch in _CLOSERS:
            depth -= 1
            if depth < 0:
                return P_INLINE.split(line)
    if depth:
        return P_INLINE.split(line)
    out: list[str] = []
    last = 0
    for m in P_INLINE.finditer(line):
        if not inside[m.start()]:
            out.append(line[last : m.start()])
            last = m.end()
    out.append(line[last:])
    return out


def _head_colon(pieces: list[str]) -> list[str]:
    """'찌개: 김치/된장/순두부'처럼 머리말 X 뒤에 쌍점이 오면, 그 뒤의 한글 1~3자 조각에 X 를 붙인 이름이
    표에 그대로 있을 때 그 이름으로 바꾸고 머리말을 뗀다. X 가 표 이름이거나 SKIP_WORDS 이면 그대로 둔다."""
    if not pieces:
        return pieces
    head, sep, first = pieces[0].partition(":")
    key = compact(head)
    if not sep or not key or len(key) >= MAX_KEY or not P_HANGUL_WORDS.fullmatch(head.strip()):
        return pieces
    if key in SKIP_WORDS or _find_whole(key):
        return pieces
    out = [first] + pieces[1:]
    changed = False
    for i, p in enumerate(out):
        m = P_LEAD_SHORT.match(p)
        if m and m.group(1) + key in INDEX:
            out[i] = p[: m.end(1)] + key + p[m.end(1) :]
            changed = True
    if not changed:
        return pieces
    return [p for p in out if p.strip()]


def _join_short(pieces: list[str]) -> list[str]:
    """'간장/양념게장', '물/비빔냉면'처럼 한글 1~3자뿐인 조각은 다음 조각 첫 이름의 꼬리(2자 이상, 긴 것부터)를
    붙여 보고, 표에 있으면 그 이름으로 바꾼다. 뒤에서부터 보아 '김치/된장/순두부찌개'도 잇는다.
    다음 이름이 그 조각으로 시작하면('순대/순대국밥') 줄임꼴이 아니라 따로 파는 요리라 잇지 않는다."""
    out = list(pieces)
    for i in range(len(out) - 2, -1, -1):
        a = out[i].strip()
        if not P_SHORT_NAME.fullmatch(a):
            continue
        m = P_LEAD_NAME.match(out[i + 1])
        if not m:
            continue
        w = compact(m.group(1))
        if w.startswith(a):
            continue
        # 표 이름보다 긴 꼬리는 보지 않는다(긴 글에서 느려지지 않게)
        for j in range(max(1, len(w) - MAX_KEY), len(w) - 1):
            if _find_whole(a + w[j:]):
                out[i] = a + w[j:]
                break
    return out


def _cut_after_price(seg: str, end: int, limit: int) -> int:
    """마지막이 아닌 가격 뒤를 자를 자리. 다음 가격 전에 한글 이름이 있으면 그 이름이 시작하는 곳
    (이름 앞에 붙은 로마자 'LA'와 여는 괄호는 이름 쪽에 남긴다), 없으면 가격 끝."""
    h = P_HAS_HANGUL.search(seg, end, limit)
    if h is None:
        return end
    c = h.start()
    while c > end and seg[c - 1].isascii() and seg[c - 1].isalpha():
        c -= 1
    if c > end and seg[c - 1] in _OPENERS:
        c -= 1
    return c


def _soft_split(seg: str) -> list[str]:
    """'8.0'·'4천원'처럼 가격으로 읽지 않는 값 뒤에 한글 이름이 오면 거기서 나눈다(가격은 없음으로 둔다)."""
    out: list[str] = []
    last = 0
    for m in P_SOFT_PRICE.finditer(seg):
        if P_HAS_HANGUL.search(seg, last, m.start()):
            out.append(seg[last : m.end()])
            last = m.end()
    out.append(seg[last:])
    return out


def _line_segments(line: str) -> list[str]:
    """줄 하나를 메뉴 조각으로 나눈다."""
    pieces: list[str] = []
    for raw in _split_inline(line):
        piece = P_PHONE.sub(" ", P_WS.sub(" ", raw)).strip()
        if not piece:
            continue
        if pieces and not P_HAS_HANGUL.search(piece):
            # 한글이 없는 조각은 앞 메뉴에 딸린 외국어 표기나 가격으로 본다
            pieces[-1] += " " + piece
        else:
            pieces.append(piece)
    if len(pieces) >= 2 and not P_HAS_HANGUL.search(pieces[0]):
        # 줄이 외국어 표기로 시작하면 바로 뒤 메뉴에 붙인다
        pieces[1] = pieces[0] + " " + pieces[1]
        del pieces[0]
    pieces = _join_short(_head_colon(pieces))
    segs: list[str] = []
    for seg in pieces:
        prices = list(P_PRICE.finditer(seg))
        last = 0
        for i, m in enumerate(prices[:-1]):
            # 가격 뒤에 적은 외국어 표기는 앞 메뉴에 남도록 다음 이름이 시작하는 곳에서 자른다
            cut = _cut_after_price(seg, m.end(), prices[i + 1].start())
            segs += _soft_split(seg[last:cut])
            last = cut
        segs += _soft_split(seg[last:])
    return segs


def _segments(text: str) -> tuple[list[Line], int]:
    """글을 줄마다 메뉴 조각으로 나눈다. (줄들, 통째로 건너뛴 원산지 줄 수)를 돌려준다."""
    lines: list[Line] = []
    origin_lines = 0
    for line in P_LINE.split(text):
        line = P_SINCE.sub(" ", line)
        first = P_FIRST_WORD.match(line)
        word = first.group(1) if first else ""
        if word.startswith("원산지"):
            origin_lines += 1
            continue
        lines.append(Line(_line_segments(line), word.startswith(INFO_LINE_WORDS), P_SHOP_NOTE.search(line) is not None))
    return lines, origin_lines


def _clean_segment(seg: str) -> tuple[str, int | None]:
    """조각에서 마지막 가격을 떼고 수량 표기를 지운다. (다듬은 글, 가격)을 돌려준다."""
    price = None
    m = None
    for m in P_PRICE.finditer(seg):
        pass
    if m is not None:
        price = int(m.group(1).replace(",", ""))
        # 가격 자리에 막대를 넣어, 이름이 가격을 넘어 뒤의 글까지 이어지지 않게 한다
        seg = seg[: m.start()] + " | " + seg[m.end() :]
    seg = P_QTY.sub(" ", seg)
    seg = P_LA.sub("LA", seg)
    return P_WS.sub(" ", seg).strip(), price


def _name_span(seg: str, pos: int) -> tuple[int, int] | None:
    """pos 뒤에서 처음 나오는 한글 이름 글의 자리(시작, 끝)를 찾는다. 한글이 없으면 None."""
    first = P_HAS_HANGUL.search(seg, pos)
    if first is None:
        return None
    i0 = first.start()
    start = i0
    while start > pos and seg[start - 1].isascii() and seg[start - 1].isalpha():
        start -= 1
    if start < i0 and seg[start:i0].lower() in LATIN_STOP:
        start = i0  # 'NEW김치찌개'처럼 한글에 붙여 쓴 딱지 낱말은 이름에 넣지 않는다
    j = i0
    n = len(seg)
    while j < n:
        ch = seg[j]
        if "가" <= ch <= "힣" or ch == " ":
            j += 1
            continue
        if ch in "+&":
            # '삼겹살+된장찌개 세트'처럼 + · & 뒤에 한글이 오면 한 이름으로 이어 읽는다
            k = j + 1
            while k < n and seg[k] == " ":
                k += 1
            if k < n and "가" <= seg[k] <= "힣":
                j = k
                continue
        if ch.isascii() and ch.isalpha() and seg[j - 1] != " ":
            k = j
            while k < n and seg[k].isascii() and seg[k].isalpha():
                k += 1
            if k < n and "가" <= seg[k] <= "힣":
                j = k
                continue
        break
    return start, j


def _is_not_menu(name_raw: str, seg: str, price: int | None) -> bool:
    """표에 없는 이름 글이 메뉴가 아니라 문장(부탁·물음·설명)이나 안내(원산지·영업 안내)인지 본다."""
    if seg.rstrip().endswith("?"):
        return True
    tokens = name_raw.split()
    if not tokens:
        return False
    if P_SENTENCE_END.search(tokens[-1]):
        return True
    if any(compact(t) in INFO_WORDS for t in tokens):
        return True
    if any(w in compact(t) for t in tokens for w in INFO_PARTS):
        return True
    return price is None and P_ORIGIN.search(seg) is not None


_FILLERS = frozenset(map(chr, (0x115F, 0x1160, 0x3164, 0xFFA0)))  # 한글 채움 글자


def _drop_invisible(text: str) -> str:
    """보이지 않는 글자(제로폭·방향 제어 같은 Cf, 이체 선택자, 한글 채움 글자)를 지운다."""
    return "".join(
        ch
        for ch in text
        if unicodedata.category(ch) != "Cf" and not (0xFE00 <= ord(ch) <= 0xFE0F) and ch not in _FILLERS
    )


def _prepare(text: str, notes: list[str]) -> str:
    """글을 MAX_TEXT 자로 자르고 NFKC 로 고른 뒤 보이지 않는 글자를 지운다."""
    raw = text or ""
    cut = len(raw) > MAX_TEXT
    text = unicodedata.normalize("NFKC", raw[:MAX_TEXT])  # 긴 글 전체에 NFKC 를 돌리지 않게 먼저 자른다
    if len(text) > MAX_TEXT:
        text = text[:MAX_TEXT]
        cut = True
    if cut:
        # 잘린 마지막 줄은 이름 가운데가 잘렸을 수 있어 버린다. 줄 바꿈이 없거나 그 앞이 비었으면
        # ('\n' + 긴 한 줄) 버리면 읽을 글이 없어지므로 그대로 둔다.
        last = None
        for last in P_LINE.finditer(text):
            pass
        if last is not None and text[: last.start()].strip():
            text = text[: last.start()]
        notes.append(f"글이 길어 앞의 {MAX_TEXT}자만 읽었습니다.")
    return _drop_invisible(text)


def _bracket_close(clean: str, span: tuple[int, int]) -> int | None:
    """이름이 조각 첫머리의 괄호 덩이 안에 있으면('[점심특선]', '(치즈)', '[점심/저녁]') 그 덩이를 닫는 괄호의 자리를 돌려준다."""
    before = clean[: span[0]].rstrip()
    close = BRACKETS.get(before[-1:])
    if close is None:
        return None
    k = clean.find(close, span[1])
    if k < 0 or "|" in clean[span[1] : k]:
        return None  # 닫는 괄호가 없거나 가격 뒤에 있으면 머리 덩이가 아니다
    if P_HAS_LETTER.search(before, 0, len(before) - 1):
        return None  # 괄호 앞에 다른 글이 있으면 첫머리가 아니다
    return k


def _read_segment(seg: str, shop: bool) -> tuple[Hit, int | None, str] | str:
    """조각 하나를 읽는다. 메뉴면 (찾은 결과, 가격, 이름을 뺀 나머지 글)을 돌려준다.
    메뉴가 아니면 'skip'(읽지 않은 줄), 'foreign'(한글 없이 견줄 외국어 표기만 있는 줄), ''(셀 것이 없음)을 돌려준다."""
    clean, price = _clean_segment(seg)
    span = _name_span(clean, 0)
    if span is None:
        if not P_HAS_LETTER.search(seg):
            return ""
        if P_HAS_HANGUL.search(seg):
            return "skip"
        # 한글이 없는 줄은 견줄 외국어 표기가 있을 때만 외국어 표기 줄로 센다('中 35,000'의 한 글자 한자는 아니다)
        latin, ja, han = _foreign_texts(clean)
        return "foreign" if latin is not None or ja is not None or han else "skip"
    bar = clean.find("|")
    hit = find_name(clean[span[0] : span[1]])
    head = _bracket_close(clean, span)  # 첫머리 괄호 덩이를 닫는 괄호의 자리(없으면 None)
    if head is not None and hit is not None and hit is not NOTE_ONLY and hit.kind not in ("exact", "variant"):
        # 첫머리 괄호 덩이가 표 이름도 덧말·머리말도 아닐 때
        nxt = _name_span(clean, head + 1)
        if nxt is None or head <= bar < nxt[0]:
            if price is None:
                return "skip"  # 괄호로 감싼 낱말만 있는 줄('<분식>')
        elif nxt[0] > head + 1:
            # 괄호 뒤를 띄어 쓴 머리 딱지('(사장님추천) 김치찌개', '[로제/매운] 떡볶이'): 다음 이름을 읽는다
            span, hit = nxt, find_name(clean[nxt[0] : nxt[1]])
        else:
            # 괄호에 바로 붙은 이름('(치즈)떡볶이')은 꾸밈말이 붙은 다른 이름이라 참고로만 싣는다
            h2 = find_name(clean[nxt[0] : nxt[1]])
            if h2 is not None and h2 is not NOTE_ONLY and h2.kind != "none":
                span = nxt
                hit = Hit("suffix", h2.item) if h2.kind in ("exact", "variant") else h2
    # 이름 자리에 덧말만 있거나('(특)갈비탕') 머리말 뒤에 쌍점·닫는 괄호가 오면('메뉴: 김치찌개', '[점심특선] 제육볶음')
    # 가격을 넘지 않는 데까지 그 뒤의 글에서 다시 찾는다. 첫머리 괄호 덩이 안에서 머리말 뒤에 다른 글이 이어지면
    # ('[점심/저녁] 김치찌개') 닫는 괄호까지 건너뛴다.
    while True:
        if hit is None and head is not None and span[1] < head and clean[span[1] : span[1] + 1] not in HEAD_ENDS:
            span = (span[0], head)
        if not (hit is NOTE_ONLY or (hit is None and clean[span[1] : span[1] + 1] in HEAD_ENDS)):
            break
        nxt = _name_span(clean, span[1])
        if nxt is None or span[1] <= bar < nxt[0]:
            hit = None
            break
        span = nxt
        hit = find_name(clean[span[0] : span[1]])
    if hit is None:
        return "skip"
    name_raw = clean[span[0] : span[1]]
    if hit.kind not in ("exact", "variant") and _is_not_menu(name_raw, seg, price):
        return "skip"
    if shop and hit.kind == "none":
        return "skip"  # 가게 안내 줄에서 표에 없는 조각
    rest = clean[: span[0]] + " " + clean[span[1] :]
    return hit, price, rest


def _read_lines(text: str) -> tuple[list[Row], int, list[str], int]:
    """read_menu 와 같고, 끝에 읽지 않은 줄 가운데 외국어 표기만 있는 줄 수를 더 돌려준다."""
    notes: list[str] = []
    text = _prepare(text, notes)
    rows: list[Row] = []
    cut = False
    foreign = 0
    lines, skipped = _segments(text)
    for line in lines:
        got = [_read_segment(seg, line.shop) for seg in line.segs]
        if line.info and not any(isinstance(g, tuple) and g[0].kind in ("exact", "variant") for g in got):
            # 안내 낱말로 시작하는 줄은 표에 있는 이름이 있을 때만 읽는다
            skipped += 1
            continue
        for g in got:
            if isinstance(g, str):
                if g:
                    skipped += 1
                if g == "foreign":
                    foreign += 1
                continue
            if len(rows) >= MAX_ITEMS:
                cut = True
                break
            hit, price, rest = g
            rows.append(Row(len(rows) + 1, hit, price, _judge(rest, hit)))
        if cut:
            break
    if cut:
        notes.append(f"메뉴가 많아 앞의 {MAX_ITEMS}개만 실었습니다. 나머지는 싣지 않았습니다.")
    return rows, skipped, notes, foreign


def read_menu(text: str) -> tuple[list[Row], int, list[str]]:
    """글을 읽어 (메뉴 줄, 메뉴로 읽지 않은 줄 수, 안내 줄)을 돌려준다."""
    rows, skipped, notes, _ = _read_lines(text)
    return rows, skipped, notes


def _cell(v: str) -> str:
    return P_WS.sub(" ", v.replace("|", "/")).strip()


# 800선 원자료의 일본어·중국어 설명에는 줄바꿈 자리였던 빈칸이 글자 사이에 남아 있다(예: '腌制一 定时间'). 설명만 붙이고 이름은 손대지 않는다.
P_CJK_GAP = re.compile(r"(?<=[\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]) +(?=[\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef])")


def _desc(v: str) -> str:
    return P_CJK_GAP.sub("", _cell(v))


def _lang_cells(it: dict) -> str:
    return " | ".join(_cell(it[k]) for k in ("rom", "en", "ja", "zh_hans", "zh_hant"))


def _skipped_lines(skipped: int, foreign: int) -> list[str]:
    out: list[str] = []
    if skipped:
        out.append(f"메뉴 이름으로 읽지 않은 줄 {skipped}개(머리말·안내 낱말, 문장, 한글 이름이 없는 줄).")
    if foreign:
        out.append(f"외국어 표기만 있는 줄 {foreign}개는 견주지 않았습니다. 메뉴 이름과 같은 줄에 적어 주세요.")
    return out


def check_menu_report(text: str) -> str:
    rows, skipped, notes, foreign = _read_lines(text)
    if not rows:
        lines = [TITLE, "읽은 메뉴 0개.", USAGE]
        lines += _skipped_lines(skipped, foreign)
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
                fix = f"- {r.no}번 {_cell(it['ko'])}: 중국어 간체 → {_cell(it['zh_hans'])} / 중국어 번체 → {_cell(it['zh_hant'])}"
                if not P_HAS_KANA.search(it["ja"]):
                    # 일본어 표 값이 한자뿐이면 틀린 덩이가 일본어일 수도 있어 일본어 표기도 함께 싣는다
                    fix += f" / 일본어 → {_cell(it['ja'])}"
                fixes.append(fix)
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
    lines += _skipped_lines(skipped, foreign)
    lines += notes
    lines.append(FOOT_HOW)
    lines.append(FOOT_BASIS)
    return "\n".join(lines)


# ---- 메뉴판 언어 바꾸기 (translate_menu) ----

LANGS: dict[str, tuple[str, str, str]] = {
    # 코드: (한글 이름, 표의 이름 칸, 표의 설명 칸)
    "en": ("영어", "en", "desc_en"),
    "ja": ("일본어", "ja", "desc_ja"),
    "zh_hans": ("중국어 간체", "zh_hans", "desc_zh_hans"),
    "zh_hant": ("중국어 번체", "zh_hant", "desc_zh_hant"),
}
LANG_CHOICES = "en(영어), ja(일본어), zh_hans(중국어 간체), zh_hant(중국어 번체)"
T_TITLE = "[한식 메뉴판 언어 바꾸기: {lang}]"
T_FOOT_HOW = "번호는 글에서 메뉴로 읽은 순서입니다. 이름과 설명은 표에 실린 그대로이며 새로 번역한 것이 없습니다."
T_KEEP = "그대로(적힌 표기가 표와 같음)"
T_FIX = "고침(적힌 표기가 표와 다름)"
T_NEW = "새로 적음(이 언어 표기가 적혀 있지 않음)"


def _target_same(verdicts: list[str], lang: str) -> bool:
    """적힌 표기 가운데 고른 언어의 것이 표와 같다고 나왔는가."""
    heads = {
        "en": ("영어: 표와 같음", "영어: 표의 로마자 표기와 같음"),
        "ja": ("일본어: 표와 같음", "일본어(한자): 표와 같음"),
        "zh_hans": ("중국어: 표와 같음", "중국어 간체: 표와 같음"),
        "zh_hant": ("중국어: 표와 같음", "중국어 번체: 표와 같음"),
    }[lang]
    return any(v.startswith(h) for v in verdicts for h in heads)


def _status(row: Row, lang: str) -> str:
    if any(v.endswith("표와 다름") for v in row.verdicts):
        return T_FIX
    if _target_same(row.verdicts, lang):
        return T_KEEP
    return T_NEW


def translate_menu_report(text: str, lang: str) -> str:
    """메뉴 글을 읽어 고른 언어의 표 표기와 표의 설명을 돌려준다. 표에 없는 이름은 번역하지 않는다."""
    if lang not in LANGS:
        return "\n".join(["[한식 메뉴판 언어 바꾸기]", "고를 수 있는 언어: " + LANG_CHOICES, "", FOOT_BASIS])
    lang_ko, name_key, desc_key = LANGS[lang]
    rows, skipped, notes, foreign = _read_lines(text)
    title = T_TITLE.format(lang=lang_ko)
    if not rows:
        lines = [title, "읽은 메뉴 0개.", USAGE]
        lines += _skipped_lines(skipped, foreign)
        lines += notes + ["", FOOT_BASIS]
        return "\n".join(lines)

    found = [r for r in rows if r.hit.kind in ("exact", "variant") and r.hit.item is not None]
    missing = [r for r in rows if not (r.hit.kind in ("exact", "variant") and r.hit.item is not None)]
    status = {r.no: _status(r, lang) for r in found}
    fixed = [r for r in found if status[r.no] == T_FIX]
    found_nos = {r.no for r in found}
    fixed_nos = {r.no for r in fixed}
    head = f"읽은 메뉴 {len(rows)}개 · 표에 있는 이름 {len(found)}개 · 표에 없는 이름 {len(missing)}개"
    head += f" · 적힌 표기를 고칠 메뉴 {len(fixed)}개"
    lines = [title, head, ""]
    with_rom = lang == "en"
    cols = ["번호", "표의 한글 이름", f"{lang_ko}(표)"] + (["로마자(표)"] if with_rom else []) + ["바뀐 점", "가격"]
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("|" + "---|" * len(cols))
    for r in rows:
        price = f"{r.price:,}원" if r.price is not None else "-"
        if r.no in found_nos:
            it = r.hit.item
            st = status[r.no]
            if r.hit.kind == "variant":
                st += " · 한글 이름 철자가 표와 다름"
                if r.hit.read:
                    st += f"(받은 이름 '{r.hit.read}', 사진이면 잘못 읽었을 수 있음)"
            cells = [str(r.no), _cell(it["ko"]), _cell(it[name_key])] + ([_cell(it["rom"])] if with_rom else []) + [st, price]
        else:
            cells = [str(r.no), "-", "표에 없음"] + (["-"] if with_rom else []) + ["-", price]
        lines.append("| " + " | ".join(cells) + " |")

    described = [r for r in found if status[r.no] != T_KEEP]
    if described:
        lines.append("")
        lines.append(f"고치거나 새로 적은 메뉴 {len(described)}개의 설명 (표에 실린 설명 그대로)")
        for r in described:
            it = r.hit.item
            lines.append(f"- {r.no}번 {_cell(it['ko'])} ({_cell(it['cat'])})")
            if r.no in fixed_nos:
                lines.append(f"  - 표의 {lang_ko} 표기: {_cell(it[name_key])} / 로마자: {_cell(it['rom'])}")
            lines.append(f"  - 한국어 설명: {_cell(it['desc_ko'])}")
            lines.append(f"  - {lang_ko} 설명: {_desc(it[desc_key])}")

    odd = [str(r.no) for r in found if lang == "en" and P_EN_ODD.search(r.hit.item["en"])]
    lines.append("")
    if missing:
        nos = ", ".join(str(r.no) for r in missing)
        lines.append(f"표에 없는 메뉴 {len(missing)}개({nos}번)는 표에 {lang_ko} 표기가 없습니다. 이 도구는 번역을 새로 만들지 않습니다.")
    if odd:
        lines.append(f"{', '.join(odd)}번: 표의 영어 표기에 낱말을 붙여 쓴 곳이 있습니다. 표에 실린 그대로 옮겼습니다.")
    lines += _skipped_lines(skipped, foreign)
    lines += notes
    lines.append(T_FOOT_HOW)
    lines.append(FOOT_BASIS)
    return "\n".join(lines)
