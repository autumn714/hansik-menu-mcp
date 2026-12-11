"""가게 정보 글(사장님이 한 번 적어 두는 메뉴·영업시간·원산지·재료 메모)을 읽는다.

- check_shop_report: 사장님용. 메뉴마다 800선 표기를 붙이고, 원산지 표시 대상(농수산물의 원산지 표시 등에 관한 법률
  시행령 제3조제5항, 2026-10-22 시행본)과 적힌 원산지를 맞대어 빠진 품목을 짚는다.
  원산지 표시판 문안, 고기 100g당 가격 표시, 알레르기 유발물질 표도 함께 낸다.
- shop_facts_report: 손님용(태블릿). 손님 언어로 메뉴 이름·설명(800선), 들어가는 재료, 알레르기 유발물질, 원산지,
  주문 단위, 영업 안내를 모아 준다.
- order_slip_report: 손님이 고른 메뉴로 주방용 한국어 주문표와 손님 언어 확인표를 만든다. 합계는 코드가 계산한다.
- menu_names_report: 가게 메뉴 이름을 다섯 언어(800선 표기)로 한 표에 모은다(공지·통역·리뷰 답글용).
같은 글에는 같은 결과가 나온다. 바깥 호출, 시각, 난수를 쓰지 않는다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .lookup import FOOT_BASIS, LANGS, _cell, _desc, compact, find_name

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

# 알레르기 유발물질: 식품 등의 표시·광고에 관한 법률 시행규칙 별표 2, 19종. 키는 법령의 이름(조개류는 굴·전복·홍합 포함).
# 쇠고기·돼지고기·닭고기는 위 재료 꼬리표의 근거를 그대로 쓴다. 아황산류는 글로는 거의 알 수 없어 낱말이 있을 때만 잡는다.
ALLERGEN_ORDER = ["알류", "우유", "메밀", "땅콩", "대두", "밀", "고등어", "게", "새우", "돼지고기", "복숭아", "토마토",
                  "아황산류", "호두", "닭고기", "쇠고기", "오징어", "조개류", "잣"]
ALLERGEN_PATS: list[tuple[str, str]] = [
    ("알류", r"달걀|계란|지단|노른자|흰자|메추리알"),
    ("우유", r"우유|치즈|버터|크림|요구르트|요거트|연유|분유|로제"),
    ("메밀", r"메밀|모밀"),
    ("땅콩", r"땅콩|피넛"),
    ("대두", r"대두|두부|된장|간장|고추장|청국장|쌈장|두유|비지|유부|콩국|콩가루|메주|콩나물|서리태|(?<![강완땅작])콩"),
    ("밀", r"밀가루|통밀|소면|국수|수제비|라면|짜장|짬뽕|쫄면|우동|만두|부침가루|튀김가루|빵가루|(?<![가-힣])빵"),
    ("고등어", r"고등어"),
    ("게", r"꽃게|대게|홍게|게장|게살|게딱지|크랩"),
    ("새우", r"새우|대하|쉬림프"),
    ("복숭아", r"복숭아"),
    ("토마토", r"토마토|케첩|케찹|로제"),
    ("아황산류", r"아황산|이산화황"),
    ("호두", r"호두"),
    ("오징어", r"오징어|한치"),
    ("조개류", r"조개|바지락|홍합|생굴|굴소스|굴젓|(?<![가-힣])굴(?![비뚝])|전복|가리비|꼬막|키조개|재첩|대합|백합|소라|골뱅이|관자|피조개"),
    ("잣", r"(?<![가-힣])잣(?!대)"),
]
ALLERGEN_FROM_TAGS = ("돼지고기", "닭고기", "쇠고기")
ALLERGEN_RULE = "알레르기 유발물질: 식품 등의 표시·광고에 관한 법률 시행규칙 별표 2의 19종"
P_HOWTO = re.compile(r"비벼|싸서|싸 먹|찍어|곁들여|말아 먹|부어 먹|얹어 먹|감싸|쌈")
P_UNIT = re.compile(r"(?:최소\s*)?\d\s*인분\s*(?:이상|부터)|\d\s*인\s*이상|최소\s*\d\s*(?:인분|인)")
P_WEIGHT = re.compile(r"\d+\s*(?:g|그램|kg|킬로)(?![A-Za-z])", re.I)
P_ORDER_RULE = re.compile(r"[^.。!?\n]*(?:\d\s*인분\s*(?:이상|부터)|\d\s*인\s*이상|1\s*인\s*1\s*메뉴|인원수대로|최소\s*\d)[^.。!?\n]*")
# 고기를 무게로 파는 메뉴(100g당 가격 표시를 살필 메뉴). 탕·찜·국밥처럼 그릇으로 파는 것은 뺀다.
P_BY_WEIGHT = re.compile(r"구이|삼겹|오겹|목살|항정|갈매기|가브리|등심|안심|채끝|차돌|우삼겹|대패|살치|부채살|토시살|안창|제비추리|"
                         r"주물럭|(?<![가-힣])갈비(?!탕|찜|국|만두)|양념갈비|생갈비|LA갈비|돼지갈비|소갈비|불고기|숯불|석쇠|특수부위|로스")
P_NOT_BY_WEIGHT = re.compile(r"탕|찜|국|찌개|전골|덮밥|비빔밥|정식|백반|볶음밥|김밥|버거|만두|국밥|라면|피자|샌드")
MEAT_FOR_PRICE = ("쇠고기", "돼지고기", "닭고기", "오리고기", "양고기", "염소고기")
PRICE_RULE = ("고기 가격 표시: 식품위생법 시행규칙 별표 17 제7호 터목(식육은 100그램당 가격, 1인분 가격도 적으면 1인분 중량을 함께. "
              "찾기 쉬운 생활법령정보 '음식점 운영')")
BOARD_RULE = ("원산지 표시판: 표제 '원산지 표시판', 가로×세로 29cm×42cm 이상, 글자 60포인트 이상(음식명은 30포인트 이상), "
              "원산지 글자는 음식명 글자와 같거나 크게(국립농산물품질관리원 음식점 원산지 표시방법)")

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
    # 알레르기 유발물질(법정 19종 가운데 위에 없는 것)
    "알류": ("Eggs", "卵", "蛋类", "蛋類"),
    "우유": ("Milk", "乳(牛乳)", "牛奶", "牛奶"),
    "메밀": ("Buckwheat", "そば(蕎麦)", "荞麦", "蕎麥"),
    "땅콩": ("Peanuts", "落花生", "花生", "花生"),
    "대두": ("Soybeans", "大豆", "大豆", "大豆"),
    "밀": ("Wheat", "小麦", "小麦", "小麥"),
    "게": ("Crab", "カニ", "蟹", "蟹"),
    "새우": ("Shrimp", "エビ", "虾", "蝦"),
    "복숭아": ("Peach", "もも", "桃", "桃"),
    "토마토": ("Tomato", "トマト", "番茄", "番茄"),
    "아황산류": ("Sulfites", "亜硫酸塩", "亚硫酸盐", "亞硫酸鹽"),
    "호두": ("Walnuts", "くるみ", "核桃", "核桃"),
    "조개류": ("Shellfish (incl. oysters, abalone, mussels)", "貝類(カキ・アワビ・ムール貝を含む)", "贝类(含牡蛎、鲍鱼、贻贝)", "貝類(含牡蠣、鮑魚、貽貝)"),
    "잣": ("Pine nuts", "松の実", "松子", "松子"),
}
EVIDENCE: dict[str, tuple[str, str, str, str]] = {
    # 근거 표시를 손님 언어로
    "사장님": ("owner's note", "店主のメモ", "店主备注", "店主備註"),
    "메뉴 이름": ("menu name", "メニュー名", "菜名", "菜名"),
    "800선": ("standard recipe", "一般的な調理法", "一般做法", "一般做法"),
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
# 무게·용량 숫자('200g', '500ml')는 가격으로 읽지 않는다
P_PRICE = re.compile(r"(?<![\d,.])(\d{1,3}(?:,\d{3})+|\d{3,6})(?![\d,])\s*(?:원|₩)?(?!\s*(?:g|그램|kg|ml|cm|cc)(?![A-Za-z]))",
                     re.I)
P_HANGUL_NAME = re.compile(r"[가-힣][가-힣0-9()\s·&]*[가-힣)]|[가-힣]")
# 같은 음식을 가게에서 흔히 부르는 다른 이름 -> 800선의 이름. 철자를 고치는 것이 아니라서 가게 이름을 그대로 둔다.
SAME_DISH = {"공기밥": "밥", "공깃밥": "밥", "흰밥": "밥", "흰쌀밥": "밥", "쌀밥": "밥"}


@dataclass
class Menu:
    name: str
    price: int | None
    item: dict | None  # 800선 행
    kind: str  # exact | variant | none
    memo: str = ""
    tags: dict[str, str] = field(default_factory=dict)  # 꼬리표 -> 근거('사장님'|'800선'|'메뉴 이름'), 없음은 '사장님: 없음'
    raw: str = ""  # 메뉴 줄 원문(허용 글자만)
    allergens: dict[str, str] = field(default_factory=dict)  # 법정 19종 이름 -> 근거, 없음은 '사장님: 없음'
    unit: str = ""  # 메뉴 줄에 적힌 주문 단위(예: 2인분 이상)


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
    raw = _safe(line, 80)
    um = P_UNIT.search(s)
    unit = re.sub(r"\s+", " ", um.group(0)).strip() if um else ""
    if name.endswith(")") and "(" in name and P_UNIT.search(name):
        # '닭갈비(2인분 이상)' 처럼 이름 괄호에 주문 단위가 붙은 줄
        name = name[: name.index("(")].strip()
    same = SAME_DISH.get(compact(name))
    hit = find_name(same or name)
    if hit and hit.kind in ("exact", "variant") and hit.item is not None:
        return Menu(name=name, price=price, item=hit.item, kind="same" if same else hit.kind, raw=raw, unit=unit)
    return Menu(name=name, price=price, item=None, kind="none", raw=raw, unit=unit)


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


def _allergen_text(text: str, src: str, out: dict[str, str], allow_neg: bool) -> None:
    for key, pat in ALLERGEN_PATS:
        for m in re.finditer(pat, text):
            if allow_neg and P_NEG.match(text[m.end(): m.end() + 8]):
                out[key] = "사장님: 없음"
                break
            if out.get(key, "").startswith("사장님"):
                break
            out.setdefault(key, src)
            break


def _tag_allergens(mn: "Menu") -> None:
    """사장님 메모(있음·없음)가 먼저, 그다음 메뉴 이름, 800선 설명. 쇠고기·돼지고기·닭고기는 재료 꼬리표를 따른다."""
    found: dict[str, str] = {}
    if mn.memo:
        _allergen_text(mn.memo, "사장님", found, allow_neg=True)
    _allergen_text(mn.name, "메뉴 이름", found, allow_neg=False)
    if mn.item:
        _allergen_text(mn.item["ko"], "메뉴 이름", found, allow_neg=False)
        _allergen_text(mn.item["desc_ko"], "800선", found, allow_neg=False)
    for k in ALLERGEN_FROM_TAGS:
        if k in mn.tags:
            found[k] = mn.tags[k]
    mn.allergens = {k: found[k] for k in ALLERGEN_ORDER if k in found}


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
    merged: list[str] = []
    for o in out:
        t = o.strip(" /,·|")
        if not t:
            continue
        # '목살 100g 7,500 (1인분 200g 15,000)' 처럼 괄호 안 가격이나 한글이 없는 조각은 앞 메뉴에 붙인다
        if merged and (t[0] in "([（" or not re.search(r"[가-힣]", t)):
            merged[-1] = merged[-1] + " " + t
        else:
            merged.append(t)
    return merged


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
        _tag_allergens(mn)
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
        label = _label(mn)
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


LEGAL_ORDER = ["쇠고기", "돼지고기", "닭고기", "오리고기", "양고기", "염소고기", "쌀", "콩"] + FISH_20


def dish_items(shop: Shop, need: dict[str, list[str]]) -> list[tuple[Menu, list[str]]]:
    """메뉴마다 원산지 표시 대상 품목(메뉴 순서, 법령 순서)."""
    by_label: dict[str, list[str]] = {}
    for k in LEGAL_ORDER:
        for label in need.get(k, []):
            base = label.replace("(800선 설명)", "")
            if k not in by_label.setdefault(base, []):
                by_label[base].append(k)
    out = []
    seen = set()
    for mn in shop.menus:
        label = _label(mn)
        if label in by_label and label not in seen:
            seen.add(label)
            out.append((mn, by_label[label]))
    return out


def board_lines(shop: Shop, need: dict[str, list[str]], lang: str = "") -> list[str]:
    """원산지 표시판 문안. 음식명(품목: 원산지). 나라 이름은 사장님 글에 있는 것만 쓰고, 없으면 빈칸으로 둔다."""
    L = ["원산지 표시판"]
    foreign = lang in LANGS
    for mn, keys in dish_items(shop, need):
        parts = [f"{k}: {shop.origin.get(k) or '(원산지 적기)'}" for k in keys]
        line = f"- {mn.name}({', '.join(parts)})"
        if foreign:
            fparts = [f"{word(k, lang)}: {word(shop.origin[k], lang)}" for k in keys if k in shop.origin]
            if fparts:
                line += f" / {_menu_name(mn, lang)} ({', '.join(fparts)})" if mn.item else f" / {', '.join(fparts)}"
        L.append(line)
    cab, chili = shop.origin.get("배추"), shop.origin.get("고춧가루")
    line = f"- 배추김치(배추: {cab or '(원산지 적기)'}, 고춧가루: {chili or '(원산지 적기)'})"
    if foreign and cab and chili:
        line += (f" / {word('배추김치', lang)} ({word('배추', lang)}: {word(cab, lang)}, "
                 f"{word('고춧가루', lang)}: {word(chili, lang)})")
    L.append(line)
    return L


def price_checks(shop: Shop) -> list[tuple[Menu, str]]:
    """고기를 무게로 파는 메뉴로 보이는데 100g당 가격이 적혀 있지 않은 줄."""
    out = []
    for mn in shop.menus:
        meat = [k for k in MEAT_FOR_PRICE if k in mn.tags and not mn.tags[k].startswith("사장님: 없음")]
        names = mn.name + " " + (mn.item["ko"] if mn.item else "")
        if not meat or not P_BY_WEIGHT.search(names) or P_NOT_BY_WEIGHT.search(mn.name):
            continue
        if re.search(r"100\s*(?:g|그램)", mn.raw, re.I):
            continue
        if P_WEIGHT.search(mn.raw):
            out.append((mn, "중량은 적혀 있으나 100g당 가격이 없음"))
        else:
            out.append((mn, "100g당 가격과 중량이 적혀 있지 않음"))
    return out


def order_rules(shop: Shop) -> list[str]:
    """가게 안내에서 찾은 주문 단위 문장과 메뉴 줄의 주문 단위."""
    out = []
    for note in shop.notes:
        for m in P_ORDER_RULE.finditer(note):
            s = m.group(0).strip(" ,")
            if s and s not in out:
                out.append(s)
    for mn in shop.menus:
        if mn.unit:
            out.append(f"{mn.name}: {mn.unit}")
    return out


def _label(mn: Menu) -> str:
    """사장님 점검표에 쓰는 메뉴 이름: 표의 철자(아구찜 -> 아귀찜), 같은 음식의 다른 이름(공기밥)은 가게 이름 그대로."""
    return mn.item["ko"] if mn.item and mn.kind != "same" else mn.name


def _menu_name(mn: Menu, lang: str) -> str:
    if lang == "ko" or not mn.item:
        return mn.name
    return _cell(mn.item[LANGS[lang][1]])


def _price(mn: Menu, lang: str) -> str:
    return CURRENCY[lang].format(mn.price) if mn.price is not None else "-"


ORIGIN_RULE = "원산지 표시 대상: 농수산물의 원산지 표시 등에 관한 법률 시행령 제3조제5항(2026-10-22 시행본)"


def check_shop_report(text: str, lang: str = "") -> str:
    """사장님용 점검표. lang(en·ja·zh_hans·zh_hant)을 주면 원산지 표시판 문안에 그 언어를 함께 적는다."""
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
        if not mn.item or mn.item["ko"] == mn.name:
            name = mn.name
        elif mn.kind == "same":
            name = f"{mn.name} (표의 '{mn.item['ko']}')"
        else:
            name = f"{mn.name} → {mn.item['ko']}(표의 철자)"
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
    L.append("3. 원산지 표시판 문안 (가게 정보 글의 원산지로 만든 것, 빈칸은 사장님이 채움)")
    L += board_lines(shop, need, lang)
    L.append(BOARD_RULE)
    L.append("")
    L.append("4. 고기 가격 표시 점검")
    pc = price_checks(shop)
    if pc:
        L.append("| 메뉴 | 적힌 줄 | 살펴볼 것 |")
        L.append("|---|---|---|")
        for mn, why in pc:
            L.append(f"| {_cell(mn.name)} | {_cell(mn.raw)} | {why} |")
        L.append("고기를 무게로 파는 메뉴로 보이는 줄입니다. 식육은 100g당 가격으로 적고, 1인분 가격도 적으려면 1인분 중량을 함께 적습니다"
                 " (예: 불고기 100g 5,000원(1인분 200g 10,000원)). 그릇으로 파는 메뉴라 대상이 아니면 넘어가도 됩니다.")
    else:
        L.append("100g당 가격을 살펴볼 고기 메뉴가 없습니다.")
    L.append(PRICE_RULE)
    L.append("")
    L.append("5. 알레르기 유발물질 (법정 19종 가운데 들어갈 수 있는 것)")
    L.append("| 메뉴 | 들어갈 수 있는 것(근거) | 사장님이 없다고 적은 것 |")
    L.append("|---|---|---|")
    for mn in shop.menus:
        has_a = [f"{k}({v})" for k, v in mn.allergens.items() if not v.startswith("사장님: 없음")]
        no_a = [k for k, v in mn.allergens.items() if v.startswith("사장님: 없음")]
        L.append(f"| {_cell(mn.name)} | {', '.join(has_a) or '찾은 것 없음'} | {', '.join(no_a) or '-'} |")
    L.append("(메뉴 이름)·(800선)은 일반 조리법으로 짐작한 것입니다. 가게 조리법과 다르면 재료 메모에 '땅콩 없음'처럼 적어 주세요."
             " 간장·고추장·된장에는 밀이 들어가는 경우가 많고, 아황산류는 글로 알 수 없습니다.")
    L.append(ALLERGEN_RULE)
    L.append("")
    L.append("6. 손님 질문에 답할 정보")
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
        head = f"{i}. {name}" + ("" if lang == "ko" or not on_table else f" ({_label(mn)})") + f" · {_price(mn, lang)}"
        if not on_table:
            head += " · 800선에 없는 메뉴: 이름은 한글뿐, 옮긴다면 AI 가 옮긴 것으로 * 를 붙일 것"
        L.append(head)
        has = [word(k, lang) + ("" if v == "사장님" else f" [{v}]") for k, v in mn.tags.items() if not v.startswith("사장님: 없음")]
        no = [word(k, lang) for k, v in mn.tags.items() if v.startswith("사장님: 없음")]
        L.append("   들어가는 것: " + (", ".join(has) if has else "찾은 것 없음"))
        if no:
            L.append("   사장님이 '없음'이라고 적은 것: " + ", ".join(no))
        al_has = [word(k, lang) + ("" if v == "사장님" else f" [{v}]") for k, v in mn.allergens.items() if not v.startswith("사장님: 없음")]
        al_no = [word(k, lang) for k, v in mn.allergens.items() if v.startswith("사장님: 없음")]
        L.append("   알레르기 유발물질(법정 19종): " + (", ".join(al_has) if al_has else "찾은 것 없음")
                 + (f" · 사장님이 없다고 적은 것: {', '.join(al_no)}" if al_no else ""))
        if mn.unit:
            L.append(f"   주문 단위(사장님 글, 한국어): {mn.unit}")
        if mn.memo:
            L.append(f"   사장님 재료 메모(한국어): {mn.memo}")
        if on_table:
            dk = "desc_ko" if lang == "ko" else LANGS[lang][2]
            L.append("   설명(800선): " + (_cell(mn.item[dk]) if lang == "ko" else _desc(mn.item[dk])))
            if P_HOWTO.search(mn.item["desc_ko"]):
                L.append("   먹는 법: 위 800선 설명에 있음")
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
    rules = order_rules(shop)
    L.append("주문 단위(사장님 글에서 찾은 것, 한국어): " + (" / ".join(rules) if rules else "적혀 있지 않음"))
    L.append("")
    L.append("근거 표시: [800선] = 800선 설명에 나온 재료(가게 조리법과 다를 수 있음), [메뉴 이름] = 메뉴 이름에서 찾은 재료, 표시 없음 = 사장님이 적은 재료.")
    L.append("알레르기 유발물질은 법정 19종만 찾았다(식품 등의 표시·광고에 관한 법률 시행규칙 별표 2). [메뉴 이름]·[800선]은 일반 조리법 기준의 짐작이고, "
             "간장·고추장·된장에는 밀이 들어가는 경우가 많으며, 아황산류와 교차 오염은 글로 알 수 없다.")
    L.append("이 글에 적혀 있지 않은 것(예: 예약, 할랄 인증, 조리 도구 구분)은 알 수 없음. 메뉴 이름·설명은 800선 그대로이고, 재료·나라 이름은 정해 둔 낱말 표로 옮겼다.")
    L.append(FOOT_BASIS)
    return "\n".join(L)


# ---------------------------------------------------------------- 메뉴 이름 다섯 언어
def menu_names_report(text: str) -> str:
    """가게 메뉴 이름을 한국어·영어·일본어·중국어 간체·번체(800선 표기)로 한 표에 모은다."""
    shop = read_shop(text)
    L = ["[메뉴 이름 다섯 언어]" + (" 데모 가게" if shop.demo else ""), f"가게: {shop.name or '(이름 없음)'}"]
    L.append("| 번호 | 한국어(가게 글) | 영어 | 일본어 | 중국어 간체 | 중국어 번체 | 가격 |")
    L.append("|---|---|---|---|---|---|---|")
    for i, mn in enumerate(shop.menus, 1):
        if mn.item:
            cells = [_cell(mn.item[k]) for k in ("en", "ja", "zh_hans", "zh_hant")]
        else:
            cells = ["800선에 없음"] * 4
        L.append(f"| {i} | {_cell(mn.name)} | " + " | ".join(cells) + f" | {_price(mn, 'ko')} |")
    L.append("800선에 없는 메뉴는 한글 이름만 있습니다. 옮긴다면 AI 가 옮긴 이름이므로 * 를 붙입니다.")
    L.append(FOOT_BASIS)
    return "\n".join(L)


# ---------------------------------------------------------------- 주문표
ORDER_HEAD = {
    "ko": ("주문 확인", "메뉴", "수량", "금액", "합계", "확인할 것"),
    "en": ("Your order", "Dish", "Qty", "Amount", "Total", "Please check"),
    "ja": ("ご注文の確認", "メニュー", "数量", "金額", "合計", "ご確認ください"),
    "zh_hans": ("订单确认", "菜品", "数量", "金额", "合计", "请确认"),
    "zh_hant": ("訂單確認", "菜品", "數量", "金額", "合計", "請確認"),
}
WARN_WORDS = {
    # 경고 문장 틀: (피하는 재료 {x}, 메뉴판에 없음, 직원 확인)
    "ko": ("{x} 들어갈 수 있음({e})", "가게 메뉴에 없음", "직원이 확인해 드립니다"),
    "en": ("may contain {x} ({e})", "not on this shop's menu", "staff will confirm"),
    "ja": ("{x}が入っている可能性({e})", "このお店のメニューにありません", "スタッフが確認します"),
    "zh_hans": ("可能含有{x}({e})", "本店菜单中没有", "店员会确认"),
    "zh_hant": ("可能含有{x}({e})", "本店菜單中沒有", "店員會確認"),
}
MIN_SERVINGS = {
    "ko": "{n}인분부터", "en": "minimum {n} servings", "ja": "{n}人前から", "zh_hans": "{n}份起", "zh_hant": "{n}份起",
}
P_ORDER_LINE = re.compile(r"^(.*?)(?:\s*[x×X*]\s*(\d{1,2})|\s+(\d{1,2})\s*(?:개|인분|그릇|접시|잔|병|pcs?|servings?|人前|份|個|个|つ)?)?\s*$")
AVOID_KEYS = {
    # 손님이 피하는 것(모델이 한국어로 넘긴 말) -> 꼬리표·알레르기 키
    "돼지고기": ("tag", "돼지고기"), "쇠고기": ("tag", "쇠고기"), "소고기": ("tag", "쇠고기"), "닭고기": ("tag", "닭고기"),
    "오리고기": ("tag", "오리고기"), "양고기": ("tag", "양고기"), "해산물": ("tag", "해산물"), "고기": ("meat", ""),
    "매운 것": ("tag", "매운 양념"), "매운 양념": ("tag", "매운 양념"), "술": ("tag", "술"),
    "달걀": ("al", "알류"), "계란": ("al", "알류"), "알류": ("al", "알류"), "우유": ("al", "우유"), "유제품": ("al", "우유"),
    "메밀": ("al", "메밀"), "땅콩": ("al", "땅콩"), "견과류": ("nuts", ""), "대두": ("al", "대두"), "콩": ("al", "대두"),
    "밀": ("al", "밀"), "글루텐": ("al", "밀"), "고등어": ("al", "고등어"), "게": ("al", "게"), "새우": ("al", "새우"),
    "갑각류": ("shell", ""), "복숭아": ("al", "복숭아"), "토마토": ("al", "토마토"), "호두": ("al", "호두"),
    "오징어": ("al", "오징어"), "조개류": ("al", "조개류"), "조개": ("al", "조개류"), "굴": ("al", "조개류"), "잣": ("al", "잣"),
}


def _order_index(shop: Shop) -> dict[str, Menu]:
    """가게 메뉴를 찾을 열쇠: 가게 글의 이름, 800선 한글·로마자·영어·일본어·중국어 이름."""
    idx: dict[str, Menu] = {}
    for mn in shop.menus:
        keys = [mn.name]
        if mn.item:
            keys += [mn.item[k] for k in ("ko", "rom", "en", "ja", "zh_hans", "zh_hant")]
        for k in keys:
            ck = re.sub(r"[\s\-·・()（）'\"]", "", k).lower()
            if ck:
                idx.setdefault(ck, mn)
    return idx


# 800선에 없는 흔한 곁들임을 손님 말로 부를 때(가게 메뉴에 그 이름이 있을 때만 쓴다)
ORDER_ALIAS = {
    "rice": ("공기밥", "밥", "흰밥", "쌀밥"), "steamedrice": ("공기밥", "밥", "흰밥", "쌀밥"), "bowlofrice": ("공기밥", "밥"),
    "ライス": ("공기밥", "밥"), "ご飯": ("공기밥", "밥"), "ごはん": ("공기밥", "밥"), "白ご飯": ("공기밥", "밥"),
    "米饭": ("공기밥", "밥"), "白饭": ("공기밥", "밥"), "米飯": ("공기밥", "밥"), "白飯": ("공기밥", "밥"),
    "coke": ("콜라",), "cola": ("콜라",), "sprite": ("사이다",), "cider": ("사이다",), "soju": ("소주",), "beer": ("맥주",),
    "makgeolli": ("막걸리",),
}
ORDER_STOP = {"and", "with", "the", "a", "an", "of", "set", "dish", "one", "please", "korean", "style"}


def _find_order_menu(shop: Shop, idx: dict[str, Menu], raw: str) -> Menu | None:
    ck = re.sub(r"[\s\-·・()（）'\"]", "", raw).lower()
    if not ck:
        return None
    if ck in idx:
        return idx[ck]
    if ck in ORDER_ALIAS:
        for want in ORDER_ALIAS[ck]:
            for mn in shop.menus:
                if compact(mn.name) == compact(want):
                    return mn
    if re.search(r"[가-힣]", raw):
        hit = find_name(raw)
        if hit is not None and getattr(hit, "item", None) is not None and hit.kind in ("exact", "variant"):
            for mn in shop.menus:
                if mn.item and mn.item["no"] == hit.item["no"]:
                    return mn
        c = compact(raw)
        for mn in shop.menus:
            if compact(mn.name) == c:
                return mn
        return None
    words = [w for w in re.findall(r"[a-z]+", raw.lower()) if w not in ORDER_STOP]
    if words:
        # 'seafood pancake' 처럼 표 표기의 일부 낱말로 부른 경우: 낱말이 모두 들어 있는 메뉴가 하나뿐일 때만
        def has_all(mn: Menu) -> bool:
            names = (mn.item["en"] + " " + mn.item["rom"]).lower() if mn.item else ""
            return bool(names) and all(w in names or w.rstrip("s") in names for w in words)
        found = [mn for mn in shop.menus if has_all(mn)]
        return found[0] if len(found) == 1 else None
    if len(ck) >= 2:
        # 일본어·중국어 표기의 일부로 부른 경우(예: チヂミ): 들어 있는 메뉴가 하나뿐일 때만
        found = [mn for mn in shop.menus if mn.item and any(ck in re.sub(r"[\s\-·・()（）]", "", mn.item[k]).lower()
                                                          for k in ("ja", "zh_hans", "zh_hant"))]
        return found[0] if len(found) == 1 else None
    return None


def _avoid_hits(mn: Menu, avoid: list[str]) -> list[tuple[str, str]]:
    """(피하는 것 한국어, 근거) 목록. 사장님이 없다고 적은 것은 빼고, 근거는 꼬리표·알레르기 표를 따른다."""
    out = []
    for a in avoid:
        kind, key = AVOID_KEYS.get(a, ("", ""))
        if kind == "tag":
            v = mn.tags.get(key)
            if v and not v.startswith("사장님: 없음"):
                out.append((key, v))
        elif kind == "al":
            v = mn.allergens.get(key)
            if v and not v.startswith("사장님: 없음"):
                out.append((key, v))
        elif kind == "meat":
            for k in MEAT_KEYS + (ANY_MEAT,):
                v = mn.tags.get(k)
                if v and not v.startswith("사장님: 없음"):
                    out.append((k, v))
        elif kind == "nuts":
            for k in ("땅콩", "호두", "잣"):
                v = mn.allergens.get(k)
                if v and not v.startswith("사장님: 없음"):
                    out.append((k, v))
        elif kind == "shell":
            for k in ("게", "새우"):
                v = mn.allergens.get(k)
                if v and not v.startswith("사장님: 없음"):
                    out.append((k, v))
    return out


def _evidence(v: str, lang: str) -> str:
    if lang == "ko":
        return v
    hit = EVIDENCE.get(v)
    return hit[LANG_IDX[lang]] if hit else v


def order_slip_report(info: str, order: str, lang: str, requests_ko: str = "", avoid: str = "", people: int = 0) -> str:
    """주방용 한국어 주문표와 손님 언어 확인표. 메뉴·가격은 가게 정보 글, 이름은 800선, 합계는 코드가 계산한다."""
    if lang not in ("ko",) + tuple(LANGS):
        return "고를 수 있는 언어: ko, en, ja, zh_hans, zh_hant"
    shop = read_shop(info)
    idx = _order_index(shop)
    avoid_list = [a.strip() for a in re.split(r"[,/·、，]", avoid or "") if a.strip()][:10]
    unknown_avoid = [a for a in avoid_list if a not in AVOID_KEYS]
    lines: list[tuple[Menu, int]] = []
    missing: list[str] = []
    for raw in (order or "").replace("\r", "").split("\n")[:30]:
        for part in re.split(r"[,;，、]", raw):
            part = part.strip(" -•·")
            if not part:
                continue
            m = P_ORDER_LINE.match(part)
            name = (m.group(1) if m else part).strip()
            qty = int((m.group(2) or m.group(3)) if m and (m.group(2) or m.group(3)) else 1)
            qty = max(1, min(qty, 50))
            mn = _find_order_menu(shop, idx, name)
            if mn is None:
                missing.append(_safe(name, 40))
                continue
            for j, (old, q) in enumerate(lines):
                if old is mn:
                    lines[j] = (old, q + qty)
                    break
            else:
                lines.append((mn, qty))
    total = sum((mn.price or 0) * q for mn, q in lines)
    no_price = [mn.name for mn, _ in lines if mn.price is None]
    warn_ko: list[str] = []
    warn_lang: list[str] = []
    W = WARN_WORDS[lang]
    for mn, q in lines:
        for key, ev in _avoid_hits(mn, avoid_list):
            warn_ko.append(f"{mn.name}: 손님이 피하는 {key} 들어갈 수 있음({ev})")
            warn_lang.append(f"{_menu_name(mn, lang)}: " + W[0].format(x=word(key, lang), e=_evidence(ev, lang)))
        unit = re.search(r"(\d)\s*인분", mn.unit or "")
        if unit and q < int(unit.group(1)):
            n = int(unit.group(1))
            warn_ko.append(f"{mn.name}: 주문 단위 {mn.unit}(사장님 글), 지금 {q}")
            warn_lang.append(f"{_menu_name(mn, lang)}: " + MIN_SERVINGS[lang].format(n=n) + " / " + W[2])
    if missing:
        warn_ko.append("가게 메뉴에서 찾지 못해 주문표에서 뺀 것: " + ", ".join(missing)
                       + " (가게 메뉴: " + ", ".join(mn.name for mn in shop.menus) + ")")
        warn_lang.append(", ".join(missing) + ": " + W[1])
    if people and any(re.search(r"1\s*인\s*1\s*메뉴|인원수대로", n) for n in shop.notes):
        mains = sum(q for mn, q in lines if not re.search(r"공기밥|밥$|음료|사이다|콜라|소주|맥주|막걸리", mn.name))
        if mains < people:
            warn_ko.append(f"가게 안내에 1인 1메뉴: 손님 {people}명, 메뉴 {mains}개")
            warn_lang.append(f"{people} / {mains}: " + W[2])
    if no_price:
        warn_ko.append("가격이 적혀 있지 않아 합계에서 뺀 메뉴: " + ", ".join(no_price))
    if unknown_avoid:
        warn_ko.append("표에서 찾지 못한 '피하는 것'(직원 확인): " + ", ".join(_safe(a, 20) for a in unknown_avoid))
        warn_lang.append(", ".join(_safe(a, 20) for a in unknown_avoid) + ": " + W[2])

    L = ["[주문표]" + (" 데모 가게" if shop.demo else ""), f"가게: {shop.name or '(이름 없음)'}"]
    L.append("")
    L.append("1. 주방용(한국어)")
    L.append("| 메뉴 | 수량 | 단가 | 금액 |")
    L.append("|---|---|---|---|")
    for mn, q in lines:
        amount = f"{(mn.price or 0) * q:,}원" if mn.price is not None else "-"
        L.append(f"| {_cell(mn.name)} | {q} | {_price(mn, 'ko')} | {amount} |")
    L.append(f"합계: {total:,}원 (메뉴 {sum(q for _, q in lines)}개)")
    L.append("요청: " + (_safe(requests_ko, 120) if requests_ko.strip() else "없음"))
    if people:
        L.append(f"인원: {people}명")
    L.append("확인할 것: " + (" / ".join(warn_ko) if warn_ko else "없음"))
    L.append("")
    H = ORDER_HEAD[lang]
    L.append(f"2. 손님 확인표({'한국어' if lang == 'ko' else LANGS[lang][0]})")
    L.append(f"| {H[1]} | {H[2]} | {H[3]} |")
    L.append("|---|---|---|")
    for mn, q in lines:
        amount = CURRENCY[lang].format((mn.price or 0) * q) if mn.price is not None else "-"
        L.append(f"| {_cell(_menu_name(mn, lang))} | {q} | {amount} |")
    L.append(f"{H[4]}: {CURRENCY[lang].format(total)}")
    if warn_lang:
        L.append(f"{H[5]}: " + " / ".join(warn_lang))
    L.append("")
    L.append("손님 확인표의 메뉴 이름은 800선 표기(없으면 한글 이름), 금액은 가게 정보 글의 가격으로 계산했다. 요청은 모델이 한국어로 옮긴 것이다.")
    L.append(FOOT_BASIS)
    return "\n".join(L)
