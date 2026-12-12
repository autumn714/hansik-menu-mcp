"""시연 웹 화면(docs/)의 자료 파일 docs/data.js 를 만든다.

- 답 글: docs/runs/ 의 Playground 기록(md)을 글자 그대로 읽는다. 화면은 AI 를 부르지 않고 이 기록만 보여 준다.
- 메뉴 이름 다섯 언어: MCP 도구 menu_names 를 이 저장소 코드로 돌린 결과(800선 표기).
- 검사: 시나리오가 가리키는 기록이 있는지, 주문 JSON 의 금액·나눠 내기 합이 맞는지,
  메뉴 카드에 붙이는 '피할 메뉴·직원 확인·찾지 못함' 나눔이 답 글의 순서와 맞는지.

실행(저장소 뿌리에서): <mcp 패키지가 깔린 python> -I tools/build_web_data.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
RUNS = DOCS / "runs"
sys.path.insert(0, str(ROOT / "menu"))

ENDPOINT = "https://hansik-menu-check-b6049e.agent.be-myagent.ai/agent/v1/run"
AGENT_VER, MCP_VER = "v2.2.3", "v2.2.4"
REPO = "https://github.com/autumn714/hansik-menu-mcp"

FILES = {
    "0910": "playground_20261212_0910.md",
    "0922": "playground_20261212_0922.md",
    "1302": "playground_20261212_1302.md",
}
SAVE = {
    "0910": "편집기 09:09 저장본(지시문 12,855자)",
    "0922": "편집기 09:21 저장본(지시문 12,935자, 릴리즈 v2.2.0 과 같음)",
    "1302": "편집기 13:01 저장본(지시문 14,439자, 릴리즈 v2.2.3 과 같음)",
}
CAT = {"불고기": "고기", "제육볶음": "고기", "김치찌개": "찌개", "된장찌개": "찌개", "순두부찌개": "찌개",
       "돌솥비빔밥": "밥", "해물파전": "전·볶음", "낙지볶음": "전·볶음", "공기밥": "밥", "로제떡볶이": "분식"}
ALL = list(CAT)


def other(*names):
    return [m for m in ALL if m not in names]


TABLET = [
    {"id": "halal", "group": "먹을 수 있는 메뉴", "label": "무슬림 손님", "lang": "English", "kind": "diet", "run": "0922#h1-3",
     "groups": {"avoid": ["제육볶음", "김치찌개", "순두부찌개", "로제떡볶이"], "ask": ["불고기", "돌솥비빔밥"],
                "none": ["된장찌개", "해물파전", "낙지볶음", "공기밥"]}},
    {"id": "vegan", "group": "먹을 수 있는 메뉴", "label": "비건 손님", "lang": "English", "kind": "diet", "run": "0910#h2-3",
     "groups": {"avoid": other("공기밥"), "ask": [], "none": ["공기밥"]}},
    {"id": "allergy", "group": "먹을 수 있는 메뉴", "label": "땅콩·새우 알레르기", "lang": "简体中文", "kind": "diet", "run": "0910#a1",
     "groups": {"avoid": ["해물파전"], "ask": [], "none": other("해물파전")}},
    {"id": "order_equal", "group": "주문", "label": "3명이 똑같이 나눠 내기", "lang": "English", "kind": "order", "run": "0910#p1-1"},
    {"id": "order_person", "group": "주문", "label": "사람별로 따로 계산", "lang": "English", "kind": "order", "run": "0922#p2-3"},
    {"id": "order_allergy", "group": "주문", "label": "새우 알레르기·덜 맵게", "lang": "English", "kind": "order", "run": "0910#r1"},
    {"id": "call_water", "group": "직원 호출", "label": "물·앞접시·반찬", "lang": "English", "kind": "call", "run": "0922#c1-3"},
    {"id": "call_bill", "group": "직원 호출", "label": "계산·아기 의자", "lang": "日本語", "kind": "call", "run": "0910#c2-2"},
    {"id": "care_table", "group": "주문 뒤 한상 케어", "label": "휴지·수저·불판", "lang": "English", "kind": "call", "run": "1302#h2"},
    {"id": "care_howto", "group": "주문 뒤 한상 케어", "label": "돌솥비빔밥 먹는 법", "lang": "日本語", "kind": "guide", "run": "1302#h3"},
    {"id": "care_missing", "group": "주문 뒤 한상 케어", "label": "밥 한 공기가 덜 나옴", "lang": "English", "kind": "call", "run": "1302#h1"},
    {"id": "care_swap", "group": "주문 뒤 한상 케어", "label": "대체 메뉴에 동의", "lang": "简体中文", "kind": "call", "run": "1302#h6"},
]
TALK = [{"id": "talk", "label": "직원 말 → 일본어", "lang": "日本語", "kind": "talk", "run": "0910#t1"},
        {"id": "talk_late", "label": "일부만 나옴 → 영어", "lang": "English", "kind": "talk", "run": "1302#h4"},
        {"id": "talk_swap", "label": "품절·대체 → 중국어", "lang": "简体中文", "kind": "talk", "run": "1302#h5"}]
OWNER = [
    {"id": "check", "label": "가게 점검", "icon": "clipboard", "run": "0910#o2",
     "about": "가게 정보를 넣으면 원산지 표시가 빠진 곳, 고기 100g당 가격 표시, 알레르기 표시를 점검하고 원산지 표시판 문안을 만듭니다."},
    {"id": "menu", "label": "외국어 메뉴판", "icon": "languages", "run": "0922#m1",
     "about": "메뉴판 글이나 사진을 넣으면 800선 표기에 맞춰 고치고, 잘못된 영어 이름은 어디가 틀렸는지 함께 알려 줍니다."},
    {"id": "review", "label": "외국어 리뷰 답글", "icon": "message", "run": "0910#v1",
     "about": "외국어 리뷰를 한국어로 요약하고, 사장님 메모에 적힌 조치만 넣어 리뷰를 쓴 언어로 답글 초안을 씁니다. 올리는 일은 사장님이 합니다."},
    {"id": "notice", "label": "임시 공지", "icon": "megaphone", "run": "0910#g2",
     "about": "품절이나 영업시간 같은 공지를 다섯 개 언어로 옮깁니다. 메뉴 이름은 800선 표기를 씁니다."},
    {"id": "regulars", "label": "단골 소식", "icon": "users", "run": "0922#n1",
     "about": "새 메뉴나 휴무 소식을 단골마다 그 사람의 언어로, 피하는 재료까지 살펴 씁니다. 보내는 일은 사장님이 합니다."},
    {"id": "own_diet", "label": "다른 가게 정보로 묻기", "icon": "store", "run": "0922#h3-5",
     "about": "다른 가게(골목 고깃집)의 가게 정보를 함께 넣은 경우입니다. 시연용 가게가 아니라 넣은 정보로 답합니다."},
    {"id": "own_unit", "label": "주문 단위·먹는 법", "icon": "store", "run": "0910#u1",
     "about": "가게 정보의 '2인분 이상', '고기는 2인분부터' 같은 안내를 찾아 손님의 언어로 답합니다."},
]


def parse_runs(key, path):
    text = path.read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"^## (\S+)\n\n입력:\n\n```\n(.*?)\n```\n\n답:\n\n```\n(.*?)\n```\n", text, re.S | re.M):
        sid, inp, ans = m.group(1), m.group(2), m.group(3)
        first, _, rest = ans.partition("\n")
        t = re.fullmatch(r"(\d\d:\d\d:\d\d) 완료 · ([\d.]+)초 소요", first.strip())
        if not t:
            sys.exit(f"{key}#{sid}: 첫 줄이 시각 줄이 아님: {first!r}")
        out[f"{key}#{sid}"] = {"file": path.name, "sec": sid, "time": t.group(1), "secs": float(t.group(2)),
                               "save": SAVE[key], "input": inp, "answer": rest.strip("\n")}
    return out


def split_answer(ans):
    lines = ans.split("\n")
    idx = next((i for i, l in enumerate(lines) if l.startswith("STAFF")), len(lines))
    guest = "\n".join(lines[:idx]).strip("\n")
    staff_lines, data = [], None
    i = idx
    while i < len(lines):
        l = lines[i]
        if l.startswith("연동 데이터"):
            i += 1
            continue
        if l.startswith('{"type"'):
            data = json.loads(l)
            i += 1
            continue
        staff_lines.append(l)
        i += 1
    return guest, "\n".join(staff_lines).strip("\n"), data


def check_order(rid, d):
    if d.get("type") != "order":
        sys.exit(f"{rid}: 주문 JSON 이 아님")
    s = sum(it["amount"] for it in d["items"])
    if s != d["total"]:
        sys.exit(f"{rid}: 메뉴 금액 합 {s} != total {d['total']}")
    for it in d["items"]:
        if it["qty"] * it["unit_price"] != it["amount"]:
            sys.exit(f"{rid}: {it['menu_ko']} 수량×단가 != 금액")
    if d.get("split"):
        s2 = sum(x["amount"] for x in d["split"])
        if s2 != d["total"]:
            sys.exit(f"{rid}: 나눠 내기 합 {s2} != total {d['total']}")


def check_groups(rid, guest, groups):
    def pos(name):
        k = guest.find(f"({name})")
        if k < 0:
            k = guest.find(f"（{name}）")
        if k < 0:
            k = guest.find(name)
        if k < 0:
            sys.exit(f"{rid}: 답에 {name} 이 없음")
        return k
    order = [g for g in ("avoid", "ask", "none") if groups[g]]
    for a, b in zip(order, order[1:]):
        if max(pos(n) for n in groups[a]) > min(pos(n) for n in groups[b]):
            sys.exit(f"{rid}: {a} 무리와 {b} 무리의 순서가 답 글과 다름")
    if sorted(sum(groups.values(), [])) != sorted(ALL):
        sys.exit(f"{rid}: 메뉴 열 개를 한 번씩 나누지 않음")


def demo_info():
    """요청에 가게 정보가 없을 때 도구가 쓰는 시연용 가게 정보 글(menu/app/shop.py 의 DEMO_INFO)."""
    from app.shop import DEMO_INFO
    return DEMO_INFO.strip()


def menu_table():
    from app import main
    rep = main.menu_names("")
    rows = []
    for line in rep.split("\n"):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) == 7 and c[0].isdigit():
            rows.append({"ko": c[1], "en": c[2], "ja": c[3], "zhCN": c[4], "zhTW": c[5],
                         "price": int(c[6].replace(",", "").replace("원", "")), "cat": CAT[c[1]]})
    if [r["ko"] for r in rows] != ALL:
        sys.exit("menu_names 표가 데모 가게 메뉴 열 개와 다름")
    return rows, rep


def main():
    runs = {}
    for k, f in FILES.items():
        runs.update(parse_runs(k, RUNS / f))
    used = {}
    for sc in TABLET + TALK + OWNER:
        r = runs.get(sc["run"])
        if r is None:
            sys.exit(f"기록에 없음: {sc['run']}")
        guest, staff, data = split_answer(r["answer"])
        sc["guest"], sc["staff"], sc["data"] = guest, staff, data
        if sc.get("kind") == "order":
            if data is None:
                sys.exit(f"{sc['run']}: 주문 JSON 없음")
            check_order(sc["run"], data)
        if sc.get("kind") == "call" and (data is None or data.get("type") != "staff_call"):
            sys.exit(f"{sc['run']}: 직원 호출 JSON 없음")
        if sc.get("kind") == "diet":
            check_groups(sc["run"], guest, sc["groups"])
        used[sc["run"]] = r
    menu, rep = menu_table()
    out = {
        "endpoint": ENDPOINT, "agent": AGENT_VER, "mcp": MCP_VER, "repo": REPO,
        "shop": "농부네 밥집", "shopNote": "데모 가게(시연용 가상 가게)", "shopInfo": demo_info(),
        "menu": menu, "menuSource": rep.split("\n")[-1],
        "runs": used, "tablet": TABLET, "talk": TALK, "owner": OWNER,
    }
    js = "// tools/build_web_data.py 가 docs/runs/ 의 기록에서 만든 파일. 손으로 고치지 않는다.\nwindow.DEMO = " + \
        json.dumps(out, ensure_ascii=False, indent=1) + ";\n"
    (DOCS / "data.js").write_text(js, encoding="utf-8", newline="\n")
    print("data.js", len(js), "chars; runs", len(used), "; tablet", len(TABLET), "owner", len(OWNER))
    for sc in TABLET:
        d = sc["data"]
        if d:
            print(" ", sc["id"], d.get("type"), "table", d.get("table"), "total", d.get("total"), "split", bool(d.get("split")))


if __name__ == "__main__":
    main()
