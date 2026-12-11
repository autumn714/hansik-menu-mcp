"""가게 정보 글(사장님이 한 번 적어 두는 메뉴·영업시간·원산지·재료 메모)을 읽는다.

- check_shop_report: 사장님용. 메뉴마다 800선 표기를 붙이고, 원산지 표시 대상(농수산물의 원산지 표시 등에 관한 법률
  시행령 제3조제5항, 2026-10-22 시행본)과 적힌 원산지를 맞대어 빠진 품목을 짚는다.
- shop_facts_report: 손님용(태블릿). 손님 언어로 메뉴 이름·설명(800선), 들어가는 재료, 원산지, 영업 안내를 모아 준다.
같은 글에는 같은 결과가 나온다. 바깥 호출, 시각, 난수를 쓰지 않는다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .lookup import FOOT_BASIS, LANGS, _cell, _desc, find_name

# ---------------------------------------------------------------- 데모 가게(지어낸 가게)
DEMO_INFO = """가게: 농부네 밥집
영업: 매일 11:00~21:00, 브레이크 타임 15:00~17:00, 마지막 주문 20:30, 매주 월요일 쉼
메뉴:
불고기 15,000
제육볶음 11,000
김치찌개 9,000
된장찌개 9,000
순두부찌개 9,000
돌솥비빔밥 11,000
해물파전 16,000
낙지볶음 14,000
공기밥 1,000
로제떡볶이 8,000
원산지: 쇠고기(불고기) 호주산, 돼지고기(제육볶음, 김치찌개, 순두부찌개) 국내산, 쌀 국내산, 배추김치(배추 국내산, 고춧가루 중국산), 낙지 중국산, 오징어 국내산, 콩(순두부) 미국산
재료: 김치찌개 돼지고기 들어감 / 된장찌개 멸치 육수, 고기 없음 / 순두부찌개 바지락, 돼지고기 들어감 / 해물파전 오징어, 새우 들어감 / 로제떡볶이 우유, 소시지(돼지고기) 들어감, 맵기 조금
안내: 1인 1메뉴 주문 부탁드립니다. 반찬은 셀프 코너에서 더 가져가세요. 카드와 간편결제 됩니다. 주차는 가게 뒤 공영주차장, 1시간 무료 도장을 찍어 드립니다."""
DEMO_NAME = "농부네 밥집(데모 가게, 지어낸 가게)"

# ---------------------------------------------------------------- 재료
# 원산지 표시 대상(시행령 제3조제5항). 키는 법령의 이름.
ORIGIN_ITEMS = ["쇠고기", "돼지고기", "닭고기", "오리고기", "양고기", "염소고기", "쌀", "배추김치(배추·고춧가루)", "콩"]
FISH_20 = ["넙치", "조피볼락", "참돔", "미꾸라지", "뱀장어", "낙지", "명태", "고등어", "갈치", "오징어", "꽃게", "참조기",
           "다랑어", "아귀", "주꾸미", "가리비", "우렁쉥이", "전복", "방어", "부세"]
FISH_ALIAS = {"광어": "넙치", "우럭": "조피볼락", "도미": "참돔", "추어": "미꾸라지", "장어": "뱀장어", "동태": "명태", "생태": "명태",
              "조기": "참조기", "굴비": "참조기", "참치": "다랑어", "아구": "아귀", "쭈꾸미": "주꾸미", "멍게": "우렁쉥이"}

# 재료 꼬리표: (키, 찾는 말). 800선 설명과 메뉴 이름, 사장님 메모에서 찾는다.
TAGS: list[tuple[str, str]] = [
    ("쇠고기", r"쇠고기|소고기|한우|사골|우족|도가니|소꼬리|소갈비|차돌|양지머리|우둔|소의 |소 등뼈|소머리|육회|불고기"),
    ("돼지고기", r"돼지|삼겹|목살|제육|족발|순대|항정|베이컨|소시지|돈가스|돈까스"),
    ("닭고기", r"닭|영계|치킨"),
    ("오리고기", r"오리"),
    ("양고기", r"양고기|어린 양"),
    ("염소고기", r"염소"),
    ("해산물", r"해물|해산물|어패류|패류|생선|새우|게살|꽃게|대게|조개|바지락|홍합|굴|전복|멸치|오징어|문어|낙지|주꾸미|쭈꾸미|명태|동태|황태|북어|"
               r"고등어|갈치|조기|굴비|광어|넙치|우럭|도미|참돔|연어|참치|다랑어|아귀|아구|장어|미꾸라지|추어|가리비|멍게|우렁쉥이|"
               r"방어|부세|대구|명란|젓갈|미더덕|해삼|성게|꼬막|키조개|가자미|삼치|꽁치|코다리"),
    ("매운 양념", r"고추장|고춧가루|매운|매콤|얼큰|칼칼|청양고추|고추기름|맵기"),
    ("술", r"청주|맛술|미림|정종|술을 넣|소주를|막걸리를|와인을"),
]
P_NEG = re.compile(r"^\s*(?:은|는|이|가)?\s*(?:없|안\s*들|빼|무첨가|미사용|X\b|x\b)")
P_NO_MEAT = re.compile(r"고기\s*(?:는|은)?\s*없")
MEAT_KEYS = ("쇠고기", "돼지고기", "닭고기", "오리고기", "양고기", "염소고기")
P_MEAT_ANY = re.compile(r"(?<![물불])고기")
ANY_MEAT = "고기(종류 모름)"

WORDS: dict[str, tuple[str, str, str, str]] = {
    # 한국어: (en, ja, zh_hans, zh_hant) — 우리가 정한 작은 낱말 표
    "쇠고기": ("Beef", "牛肉", "牛肉", "牛肉"),
    "돼지고기": ("Pork", "豚肉", "猪肉", "豬肉"),
    "닭고기": ("Chicken", "鶏肉", "鸡肉", "雞肉"),
    "오리고기": ("Duck", "鴨肉", "鸭肉", "鴨肉"),
    "양고기": ("Lamb", "ラム肉", "羊肉", "羊肉"),
    "염소고기": ("Goat", "ヤギ肉", "山羊肉", "山羊肉"),
    "해산물": ("Seafood", "魚介類", "海鲜", "海鮮"),
    "고기(종류 모름)": ("Meat (type not stated)", "肉(種類の記載なし)", "肉类(未写明种类)", "肉類(未寫明種類)"),
    "매운 양념": ("Spicy seasoning", "辛い味付け", "辣味调料", "辣味調料"),
    "술": ("Alcohol (in cooking)", "酒(調理用)", "酒(烹饪用)", "酒(烹飪用)"),
    "쌀": ("Rice", "米", "大米", "米"),
    "배추": ("Napa cabbage", "白菜", "白菜", "白菜"),
    "고춧가루": ("Red chili powder", "粉唐辛子", "辣椒粉", "辣椒粉"),
    "배추김치": ("Napa cabbage kimchi", "白菜キムチ", "辣白菜", "辣白菜"),
    "콩": ("Soybeans", "大豆", "大豆", "大豆"),
    "넙치": ("Olive flounder", "ヒラメ", "牙鲆", "牙鮃"),
    "조피볼락": ("Korean rockfish", "クロソイ", "许氏平鲉", "許氏平鮋"),
    "참돔": ("Red sea bream", "マダイ", "真鲷", "真鯛"),
    "미꾸라지": ("Loach", "ドジョウ", "泥鳅", "泥鰍"),
    "뱀장어": ("Eel", "ウナギ", "鳗鱼", "鰻魚"),
    "낙지": ("Long-arm octopus", "テナガダコ", "长蛸", "長蛸"),
    "명태": ("Alaska pollack", "スケトウダラ", "明太鱼", "明太魚"),
    "고등어": ("Mackerel", "サバ", "鲐鱼", "鯖魚"),
    "갈치": ("Hairtail", "タチウオ", "带鱼", "白帶魚"),
    "오징어": ("Squid", "イカ", "鱿鱼", "魷魚"),
    "꽃게": ("Blue crab", "ワタリガニ", "梭子蟹", "梭子蟹"),
    "참조기": ("Yellow croaker", "キグチ", "小黄鱼", "小黃魚"),
    "다랑어": ("Tuna", "マグロ", "金枪鱼", "鮪魚"),
    "아귀": ("Monkfish", "アンコウ", "鮟鱇鱼", "鮟鱇魚"),
    "주꾸미": ("Webfoot octopus", "イイダコ", "短蛸", "短蛸"),
    "가리비": ("Scallop", "ホタテ", "扇贝", "扇貝"),
    "우렁쉥이": ("Sea squirt", "ホヤ", "海鞘", "海鞘"),
    "전복": ("Abalone", "アワビ", "鲍鱼", "鮑魚"),
    "방어": ("Yellowtail", "ブリ", "鰤鱼", "鰤魚"),
    "부세": ("Large yellow croaker", "フウセイ", "大黄鱼", "大黃魚"),
}
COUNTRIES: dict[str, tuple[str, str, str, str]] = {
    "국내산": ("Korea", "韓国産", "韩国产", "韓國產"),
    "국산": ("Korea", "韓国産", "韩国产", "韓國產"),
    "호주산": ("Australia", "オーストラリア産", "澳大利亚产", "澳洲產"),
    "미국산": ("USA", "アメリカ産", "美国产", "美國產"),
    "중국산": ("China", "中国産", "中国产", "中國產"),
    "뉴질랜드산": ("New Zealand", "ニュージーランド産", "新西兰产", "紐西蘭產"),
    "캐나다산": ("Canada", "カナダ産", "加拿大产", "加拿大產"),
    "칠레산": ("Chile", "チリ産", "智利产", "智利產"),
    "스페인산": ("Spain", "スペイン産", "西班牙产", "西班牙產"),
    "멕시코산": ("Mexico", "メキシコ産", "墨西哥产", "墨西哥產"),
    "브라질산": ("Brazil", "ブラジル産", "巴西产", "巴西產"),
    "러시아산": ("Russia", "ロシア産", "俄罗斯产", "俄羅斯產"),
    "노르웨이산": ("Norway", "ノルウェー産", "挪威产", "挪威產"),
    "일본산": ("Japan", "日本産", "日本产", "日本產"),
    "베트남산": ("Vietnam", "ベトナム産", "越南产", "越南產"),
    "덴마크산": ("Denmark", "デンマーク産", "丹麦产", "丹麥產"),
    "네덜란드산": ("Netherlands", "オランダ産", "荷兰产", "荷蘭產"),
    "프랑스산": ("France", "フランス産", "法国产", "法國產"),
    "독일산": ("Germany", "ドイツ産", "德国产", "德國產"),
}
LANG_IDX = {"en": 0, "ja": 1, "zh_hans": 2, "zh_hant": 3}
CURRENCY = {"ko": "{:,}원", "en": "{:,} won", "ja": "{:,}ウォン", "zh_hans": "{:,}韩元", "zh_hant": "{:,}韓元"}


def word(ko: str, lang: str) -> str:
    """정해 둔 낱말 표로 옮긴다. 표에 없는 말은 한국어 그대로 둔다."""
    if lang == "ko":
        return ko
    hit = WORDS.get(ko) or COUNTRIES.get(ko)
    return hit[LANG_IDX[lang]] if hit else ko


P_UNSAFE = re.compile(r"[^가-힣ㄱ-ㅣA-Za-z0-9 .,:~·()%/\-+&!?']")


def _safe(text: str, limit: int = 160) -> str:
    """사장님 글을 결과에 실을 때: 허용한 글자만 남기고 길이를 자른다(명령문·기호가 도구 결과로 되돌아가지 않게)."""
    t = re.sub(r"\s+", " ", P_UNSAFE.sub(" ", text)).strip()
    t = t.replace("~", "-")  # 화면에서 물결표 두 개가 취소선으로 바뀌지 않게
    return t[:limit] + ("…" if len(t) > limit else "")


# ---------------------------------------------------------------- 글 읽기
HEADS = {
    "가게": r"가게(?:\s*이름)?|상호|식당(?:\s*이름)?",
    "영업": r"영업(?:\s*시간)?|영업\s*안내|쉬는\s*날|휴무",
    "메뉴": r"메뉴(?:판)?",
    "원산지": r"원산지(?:\s*표시)?",
    "재료": r"재료(?:\s*메모)?|재료\s*안내",
    "안내": r"안내|알림|공지",
}
HEAD_KEYS = list(HEADS.keys())
P_PRICE = re.compile(r"(\d{1,3}(?:,\d{3})+|\d{3,6})\s*(?:원|₩)?")
P_HANGUL_NAME = re.compile(r"[가-힣][가-힣0-9()\s·&]*[가-힣)]|[가-힣]")


@dataclass
class Menu:
    name: str
    price: int | None
    item: dict | None  # 800선 행
    kind: str  # exact | variant | none
    memo: str = ""
    tags: dict[str, str] = field(default_factory=dict)  # 꼬리표 -> 근거('사장님'|'800선'|'메뉴 이름'), 없음은 '사장님: 없음'


@dataclass
class Shop:
    name: str = ""
    hours: list[str] = field(default_factory=list)
    menus: list[Menu] = field(default_factory=list)
    origin_raw: list[str] = field(default_factory=list)
    origin: dict[str, str] = field(default_factory=dict)  # 법령 품목 또는 재료 -> '호주산' 같은 글
    ingredient_raw: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    unread: list[str] = field(default_factory=list)
    demo: bool = False


def _head(line: str) -> tuple[str, str] | None:
    """'메뉴:' 처럼 머리말 뒤에 ':' 가 있거나 줄이 머리말뿐일 때만 머리말로 받는다."""
    for key, pat in HEADS.items():
        m = re.match(r"^\s*[\[【]?\s*(?:" + pat + r")\s*[\]】]?\s*(?:[:：]\s*(.*))?$", line)
        if m:
            if m.group(1) is None and not re.match(r"^\s*[\[【]?\s*(?:" + pat + r")\s*[\]】]?\s*$", line):
                continue
            return key, (m.group(1) or "").strip()
    return None


def _split_top(text: str) -> list[str]:
    """괄호 밖의 쉼표·빗금·가운뎃점으로 나눈다."""
    out, depth, cur = [], 0, ""
    for ch in text:
        if ch in "([（":
            depth += 1
        elif ch in ")]）":
            depth = max(0, depth - 1)
        if depth == 0 and ch in ",/;，、":
            out.append(cur)
            cur = ""
            continue
        cur += ch
    out.append(cur)
    return [p.strip() for p in out if p.strip()]


def _menu_line(line: str) -> Menu | None:
    s = line.strip().lstrip("-*•·0123456789. )").strip()
    if not s:
        return None
    price = None
    pm = None
    for m in P_PRICE.finditer(s):
        pm = m
    if pm:
        price = int(pm.group(1).replace(",", ""))
        s_name = s[: pm.start()]
    else:
        s_name = s
    nm = P_HANGUL_NAME.search(s_name)
    if not nm:
        return None
    name = re.sub(r"\s+", " ", nm.group(0)).strip(" ·")
    if len(name) > 20:
        return None
    hit = find_name(name)
    if hit and hit.kind in ("exact", "variant") and hit.item is not None:
        return Menu(name=name, price=price, item=hit.item, kind=hit.kind)
    return Menu(name=name, price=price, item=None, kind="none")


def _country(text: str) -> str | None:
    m = re.search(r"([가-힣]{1,6}산)", text)
    return m.group(1) if m else None


def _origin_key(text: str) -> list[str]:
    """원산지 글 조각이 가리키는 법령 품목(또는 배추·고춧가루)."""
    keys = []
    if re.search(r"쇠고기|소고기|한우|육우", text):
        keys.append("쇠고기")
    if re.search(r"돼지", text):
        keys.append("돼지고기")
    if re.search(r"닭", text):
        keys.append("닭고기")
    if re.search(r"오리", text):
        keys.append("오리고기")
    if re.search(r"양고기", text):
        keys.append("양고기")
    if re.search(r"염소", text):
        keys.append("염소고기")
    if re.search(r"쌀|공기밥|밥", text):
        keys.append("쌀")
    if re.search(r"콩|두부", text):
        keys.append("콩")
    for f in FISH_20:
        if f in text:
            keys.append(f)
    for a, f in FISH_ALIAS.items():
        if a in text and f not in keys and not (a == "조기" and "참조기" in text):
            keys.append(f)
    return keys


def _read_origin(shop: Shop, text: str) -> None:
    for part in _split_top(text):
        shop.origin_raw.append(_safe(part, 80))
        if "김치" in re.sub(r"[(（].*", "", part):
            inner = re.search(r"[(（](.*)[)）]", part)
            if inner:
                for sub in _split_top(inner.group(1)):
                    c = _country(sub)
                    if "배추" in sub and c:
                        shop.origin["배추"] = c
                    if "고춧가루" in sub and c:
                        shop.origin["고춧가루"] = c
            c = _country(re.sub(r"[(（].*[)）]", "", part))
            if c:
                shop.origin.setdefault("배추", c)
                shop.origin.setdefault("고춧가루", c)
            continue
        c = _country(re.sub(r"[(（][^)）]*[)）]", "", part)) or _country(part)
        head = re.sub(r"[(（].*", "", part)
        for k in _origin_key(head) or _origin_key(part):
            if c:
                shop.origin[k] = c


def _tag_text(text: str, src: str, tags: dict[str, str], allow_neg: bool) -> None:
    for key, pat in TAGS:
        for m in re.finditer(pat, text):
            if allow_neg and P_NEG.match(text[m.end(): m.end() + 8]):
                tags[key] = "사장님: 없음"
                break
            if key == "쇠고기" and m.group(0) == "불고기" and src == "800선":
                continue
            if tags.get(key, "").startswith("사장님"):
                break
            tags.setdefault(key, src)
            break
    if allow_neg and P_NO_MEAT.search(text):
        for k in ("쇠고기", "돼지고기", "닭고기", "오리고기", "양고기", "염소고기"):
            if k not in tags or not tags[k].startswith("사장님"):
                tags[k] = "사장님: 없음"


def _tag_any_meat(mn: "Menu") -> None:
    """'고기'만 적혀 종류를 모를 때 붙인다. 종류가 적힌 고기 꼬리표가 하나라도 있으면 붙이지 않는다.
    사장님 메모가 먼저, 그다음 메뉴 이름, 800선 설명 순서다."""
    if any(k in mn.tags for k in MEAT_KEYS):
        return
    for text, src in ((mn.memo or "", "사장님"), (mn.name, "메뉴 이름"), (mn.item["desc_ko"] if mn.item else "", "800선")):
        m = P_MEAT_ANY.search(text)
        if not m:
            continue
        if src == "사장님" and P_NEG.match(text[m.end(): m.end() + 8]):
            mn.tags[ANY_MEAT] = "사장님: 없음"
        else:
            mn.tags[ANY_MEAT] = src
        return


def _read_ingredients(shop: Shop, text: str) -> None:
    for part in re.split(r"\s*/\s*|\n|;", text):
        part = part.strip(" -·")
        if not part:
            continue
        shop.ingredient_raw.append(part)
        best = None
        for mn in shop.menus:
            keys = {mn.name} | ({mn.item["ko"]} if mn.item else set())
            for k in keys:
                if part.startswith(k) and (best is None or len(k) > len(best[1])):
                    best = (mn, k)
        if best:
            mn, k = best
            memo = part[len(k):].strip(" :：-")
            mn.memo = (mn.memo + "; " if mn.memo else "") + _safe(memo, 100)
            # 사장님 메모가 먼저다: 메모에서 찾은 것(있음/없음)이 800선 짐작을 덮는다
            mine: dict[str, str] = {}
            _tag_text(memo, "사장님", mine, allow_neg=True)
            for t, v in mine.items():
                mn.tags[t] = v


def _price_pieces(line: str) -> list[str]:
    """한 줄에 가격이 둘 이상이면 가격마다 끊는다. 예: '아구찜 35,000 / 해물찜 35,000'."""
    prices = list(P_PRICE.finditer(line))
    if len(prices) < 2:
        return [line]
    out, start = [], 0
    for m in prices:
        out.append(line[start: m.end()])
        start = m.end()
    if line[start:].strip(" /,·|"):
        out.append(line[start:])
    return [o.strip(" /,·|") for o in out if o.strip(" /,·|")]


def read_shop(text: str) -> Shop:
    text = (text or "").strip()
    shop = Shop()
    if not text:
        text = DEMO_INFO
        shop.demo = True
    section = None
    pending_ingredients: list[str] = []
    for raw in text.replace("\r", "").split("\n"):
        line = raw.strip()
        if not line:
            continue
        h = _head(line)
        if h:
            section, rest = h
            line = rest
            if not line:
                continue
        if section == "가게":
            shop.name = _safe(line, 40) if not shop.name else shop.name
        elif section == "영업":
            shop.hours.append(_safe(line))
        elif section == "메뉴":
            for piece in _price_pieces(line):
                mn = _menu_line(piece)
                if mn:
                    shop.menus.append(mn)
                else:
                    shop.unread.append(_safe(piece, 40))
        elif section == "원산지":
            _read_origin(shop, line)
        elif section == "재료":
            pending_ingredients.append(line)
        elif section == "안내":
            shop.notes.append(_safe(line, 200))
        else:
            # 머리말 없이 시작한 글은 메뉴 줄로 읽어 본다
            for piece in _price_pieces(line):
                mn = _menu_line(piece)
                if mn and mn.price is not None:
                    shop.menus.append(mn)
                else:
                    shop.unread.append(_safe(piece, 40))
    for line in pending_ingredients:
        _read_ingredients(shop, line)
    for mn in shop.menus:
        _tag_text(mn.name, "메뉴 이름", mn.tags, allow_neg=False)
        if mn.item:
            _tag_text(mn.item["desc_ko"], "800선", mn.tags, allow_neg=False)
        _tag_any_meat(mn)
    if shop.demo:
        shop.name = DEMO_NAME
    return shop


# ---------------------------------------------------------------- 원산지 점검
def _needs_rice(mn: Menu) -> bool:
    if mn.item and mn.item["cat"] in ("밥", "죽", "상차림"):
        return True
    return bool(re.search(r"밥|죽|누룽지", mn.name))


def _fish_in(text: str) -> list[str]:
    out = []
    for f in FISH_20:
        if f in text:
            out.append(f)
    for a, f in FISH_ALIAS.items():
        if a in text and f not in out:
            if a == "조기" and "참조기" in text:
                continue
            out.append(f)
    # 명태는 말린 것(황태·북어)을 뺀다
    if "명태" in out and not re.search(r"명태|동태|생태", re.sub(r"황태|북어", "", text)):
        out.remove("명태")
    return out


def origin_needs(shop: Shop) -> dict[str, list[str]]:
    """법령 품목 -> 그 재료가 들어가는 메뉴 이름들."""
    need: dict[str, list[str]] = {}
    for mn in shop.menus:
        label = mn.item["ko"] if mn.item else mn.name
        for k in ("쇠고기", "돼지고기", "닭고기", "오리고기", "양고기", "염소고기"):
            v = mn.tags.get(k)
            if v and not v.startswith("사장님: 없음"):
                need.setdefault(k, []).append(label)
        if _needs_rice(mn):
            need.setdefault("쌀", []).append(label)
        text = mn.name + " " + mn.memo + " " + (mn.item["desc_ko"] if mn.item else "")
        if re.search(r"두부|콩비지|콩국수", mn.name + " " + (mn.item["ko"] if mn.item else "")) or re.search(r"두부|콩비지", mn.memo):
            need.setdefault("콩", []).append(label)
        for f in _fish_in(mn.name + " " + mn.memo + " " + (mn.item["ko"] if mn.item else "")):
            need.setdefault(f, []).append(label)
        dried = bool(re.search(r"황태|북어", mn.name + " " + (mn.item["ko"] if mn.item else "")))
        if dried:  # 시행령: 명태는 황태·북어 등 건조한 것을 뺀다
            for k in list(need):
                if k == "명태" and need[k] and need[k][-1].startswith(label):
                    need[k].pop()
                    if not need[k]:
                        del need[k]
        if mn.item:
            for f in _fish_in(mn.item["desc_ko"]):
                if dried and f == "명태":
                    continue
                if label not in need.get(f, []):
                    need.setdefault(f, []).append(label + "(800선 설명)")
        del text
    return need


def _menu_name(mn: Menu, lang: str) -> str:
    if lang == "ko" or not mn.item:
        return mn.name
    return _cell(mn.item[LANGS[lang][1]])


def _price(mn: Menu, lang: str) -> str:
    return CURRENCY[lang].format(mn.price) if mn.price is not None else "-"


ORIGIN_RULE = "원산지 표시 대상: 농수산물의 원산지 표시 등에 관한 법률 시행령 제3조제5항(2026-10-22 시행본)"


def check_shop_report(text: str) -> str:
    """사장님용 점검표."""
    shop = read_shop(text)
    L = ["[가게 정보 점검]" + (" 가게 정보 글이 비어 있어 데모 가게로 보여 드립니다." if shop.demo else "")]
    L.append(f"가게: {shop.name or '(이름 없음)'}")
    found = [m for m in shop.menus if m.item]
    L.append(f"메뉴 {len(shop.menus)}개 · 800선 표에 있는 이름 {len(found)}개 · 표에 없는 이름 {len(shop.menus) - len(found)}개")
    L.append("")
    L.append("1. 메뉴 (표의 표기는 손님 언어 답에 그대로 쓰입니다)")
    L.append("| 번호 | 메뉴 | 가격 | 800선 영어 표기 | 들어가는 것(근거) |")
    L.append("|---|---|---|---|---|")
    for i, mn in enumerate(shop.menus, 1):
        name = mn.name if not mn.item or mn.item["ko"] == mn.name else f"{mn.name} → {mn.item['ko']}(표의 철자)"
        en = _cell(mn.item["en"]) if mn.item else "표에 없음(손님 답에는 한글 이름과 AI 가 옮긴 이름을 함께 냄)"
        tags = ", ".join(f"{k}({v})" for k, v in mn.tags.items()) or "-"
        L.append(f"| {i} | {_cell(name)} | {_price(mn, 'ko')} | {en} | {_cell(tags)} |")
    L.append("")
    need = origin_needs(shop)
    L.append("2. 원산지 표시 점검")
    rows = []
    missing = []
    for k in ["쇠고기", "돼지고기", "닭고기", "오리고기", "양고기", "염소고기", "쌀", "콩"] + FISH_20:
        if k not in need:
            continue
        given = shop.origin.get(k)
        rows.append(f"| {k} | {', '.join(need[k])} | {given or '적혀 있지 않음'} |")
        if not given:
            missing.append(k)
    kimchi_given = [shop.origin.get("배추"), shop.origin.get("고춧가루")]
    rows.append(f"| 배추김치의 배추·고춧가루 | 배추김치를 반찬으로 내면 표시 대상 | "
                f"배추 {kimchi_given[0] or '적혀 있지 않음'}, 고춧가루 {kimchi_given[1] or '적혀 있지 않음'} |")
    if not all(kimchi_given):
        missing.append("배추김치(배추·고춧가루, 배추김치를 낼 때)")
    L.append("| 표시 대상 재료 | 들어가는 메뉴 | 적힌 원산지 |")
    L.append("|---|---|---|")
    L += rows
    if missing:
        L.append(f"빠진 원산지 {len(missing)}개: {', '.join(missing)}. 표시판에 적어 주세요. 나라 이름은 이 도구가 정하지 않습니다.")
    else:
        L.append("메뉴에 들어가는 표시 대상 재료의 원산지가 모두 적혀 있습니다.")
    L.append("들어가는 메뉴는 메뉴 이름, 사장님 재료 메모, 800선 설명에서 찾았습니다. 가게 조리법과 다르면 재료 메모를 고쳐 주세요.")
    L.append("")
    L.append("3. 손님 질문에 답할 정보")
    gaps = []
    if not shop.hours:
        gaps.append("영업시간·쉬는 날")
    no_memo = [m.name for m in shop.menus if not m.memo and not m.item]
    if no_memo:
        gaps.append(f"표에 없는 메뉴의 재료 메모({', '.join(no_memo)})")
    if not shop.notes:
        gaps.append("가게 안내(주문 방법, 결제, 주차 등)")
    vague = [m.name for m in shop.menus if m.tags.get(ANY_MEAT, "").startswith(("800선", "메뉴 이름", "사장님")) and not m.tags[ANY_MEAT].startswith("사장님: 없음")]
    if vague:
        gaps.append(f"고기 종류('고기'로만 적혀 종교·채식 손님에게 답하기 어려움, 원산지 표시 대상일 수 있음: {', '.join(vague)})")
    L.append("비어 있는 것: " + (", ".join(gaps) if gaps else "없음"))
    L.append("태블릿은 이 글에 적힌 것만 손님에게 답합니다. 적혀 있지 않은 것은 '직원에게 물어봐 주세요'로 답합니다.")
    if shop.unread:
        L.append(f"메뉴로 읽지 못한 줄 {len(shop.unread)}개: " + " / ".join(_cell(u) for u in shop.unread[:5]))
    L.append("")
    L.append(ORIGIN_RULE)
    L.append(FOOT_BASIS)
    return "\n".join(L)


def shop_facts_report(text: str, lang: str) -> str:
    """손님용 사실 모음. 이름·설명은 800선 그대로, 재료·나라 이름은 정해 둔 낱말 표, 사장님 글은 그대로 싣는다."""
    if lang not in ("ko",) + tuple(LANGS):
        return "고를 수 있는 언어: ko, en, ja, zh_hans, zh_hant"
    shop = read_shop(text)
    lang_name = {"ko": "한국어"} | {k: v[0] for k, v in LANGS.items()}
    L = [f"[가게 사실: 손님 언어 {lang_name[lang]}]" + (" 데모 가게" if shop.demo else "")]
    L.append(f"가게: {shop.name or '(이름 없음)'}")
    L.append("영업(사장님 글, 한국어): " + (" / ".join(shop.hours) if shop.hours else "적혀 있지 않음"))
    L.append("")
    L.append(f"메뉴 {len(shop.menus)}개")
    for i, mn in enumerate(shop.menus, 1):
        on_table = mn.item is not None
        name = _menu_name(mn, lang)
        head = f"{i}. {name}" + ("" if lang == "ko" or not on_table else f" ({mn.item['ko']})") + f" · {_price(mn, lang)}"
        if not on_table:
            head += " · 800선에 없는 메뉴: 이름은 한글뿐, 옮긴다면 AI 가 옮긴 것으로 * 를 붙일 것"
        L.append(head)
        has = [word(k, lang) + ("" if v == "사장님" else f" [{v}]") for k, v in mn.tags.items() if not v.startswith("사장님: 없음")]
        no = [word(k, lang) for k, v in mn.tags.items() if v.startswith("사장님: 없음")]
        L.append("   들어가는 것: " + (", ".join(has) if has else "찾은 것 없음"))
        if no:
            L.append("   사장님이 '없음'이라고 적은 것: " + ", ".join(no))
        if mn.memo:
            L.append(f"   사장님 재료 메모(한국어): {mn.memo}")
        if on_table:
            dk = "desc_ko" if lang == "ko" else LANGS[lang][2]
            L.append("   설명(800선): " + (_cell(mn.item[dk]) if lang == "ko" else _desc(mn.item[dk])))
    L.append("")
    L.append("원산지")
    if shop.origin:
        order = ["쇠고기", "돼지고기", "닭고기", "오리고기", "양고기", "염소고기", "쌀", "배추", "고춧가루", "콩"] + FISH_20
        for k in order:
            if k in shop.origin:
                c = shop.origin[k]
                label = word(k, lang) + (f" ({word('배추김치', lang)})" if k in ("배추", "고춧가루") else "")
                L.append(f"- {label}: {word(c, lang)}")
    else:
        L.append("- 적혀 있지 않음")
    L.append("원산지 원문(사장님 글, 한국어): " + (" / ".join(shop.origin_raw) if shop.origin_raw else "없음"))
    L.append("")
    L.append("가게 안내(사장님 글, 한국어): " + (" / ".join(shop.notes) if shop.notes else "없음"))
    L.append("")
    L.append("근거 표시: [800선] = 800선 설명에 나온 재료(가게 조리법과 다를 수 있음), [메뉴 이름] = 메뉴 이름에서 찾은 재료, 표시 없음 = 사장님이 적은 재료.")
    L.append("이 글에 적혀 있지 않은 것(예: 예약, 알레르기 성분, 할랄 인증)은 알 수 없음. 메뉴 이름·설명은 800선 그대로이고, 재료·나라 이름은 정해 둔 낱말 표로 옮겼다.")
    L.append(FOOT_BASIS)
    return "\n".join(L)
