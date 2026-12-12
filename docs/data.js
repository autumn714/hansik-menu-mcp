// tools/build_web_data.py 가 docs/runs/ 의 기록에서 만든 파일. 손으로 고치지 않는다.
window.DEMO = {
 "endpoint": "https://hansik-menu-check-b6049e.agent.be-myagent.ai/agent/v1/run",
 "agent": "v2.2.3",
 "mcp": "v2.2.4",
 "repo": "https://github.com/autumn714/hansik-menu-mcp",
 "shop": "농부네 밥집",
 "shopNote": "데모 가게(시연용 가상 가게)",
 "shopInfo": "가게: 농부네 밥집\n영업: 매일 11:00~21:00, 브레이크 타임 15:00~17:00, 마지막 주문 20:30, 매주 월요일 쉼\n메뉴:\n불고기 15,000\n제육볶음 11,000\n김치찌개 9,000\n된장찌개 9,000\n순두부찌개 9,000\n돌솥비빔밥 11,000\n해물파전 16,000\n낙지볶음 14,000\n공기밥 1,000\n로제떡볶이 8,000\n원산지: 쇠고기(불고기) 호주산, 돼지고기(제육볶음, 김치찌개, 순두부찌개) 국내산, 쌀 국내산, 배추김치(배추 국내산, 고춧가루 중국산), 낙지 중국산, 오징어 국내산, 콩(순두부) 미국산\n재료: 김치찌개 돼지고기 들어감 / 된장찌개 멸치 육수, 고기 없음 / 순두부찌개 바지락, 돼지고기 들어감 / 해물파전 오징어, 새우 들어감 / 로제떡볶이 우유, 소시지(돼지고기) 들어감, 맵기 조금\n안내: 1인 1메뉴 주문 부탁드립니다. 반찬은 셀프 코너에서 더 가져가세요. 카드와 간편결제 됩니다. 주차는 가게 뒤 공영주차장, 1시간 무료 도장을 찍어 드립니다.",
 "menu": [
  {
   "ko": "불고기",
   "en": "Bulgogi",
   "ja": "プルゴギ",
   "zhCN": "烤牛肉",
   "zhTW": "烤牛肉",
   "price": 15000,
   "cat": "고기"
  },
  {
   "ko": "제육볶음",
   "en": "Stir-fried Pork",
   "ja": "豚肉炒め",
   "zhCN": "辣炒猪肉",
   "zhTW": "辣炒豬肉",
   "price": 11000,
   "cat": "고기"
  },
  {
   "ko": "김치찌개",
   "en": "Kimchi Stew",
   "ja": "キムチチゲ",
   "zhCN": "辛奇汤",
   "zhTW": "辛奇湯",
   "price": 9000,
   "cat": "찌개"
  },
  {
   "ko": "된장찌개",
   "en": "Soybean Paste Stew",
   "ja": "テンジャンチゲ",
   "zhCN": "大酱汤",
   "zhTW": "大醬湯",
   "price": 9000,
   "cat": "찌개"
  },
  {
   "ko": "순두부찌개",
   "en": "Soft Bean Curd Stew",
   "ja": "スンドゥブチゲ",
   "zhCN": "嫩豆腐锅",
   "zhTW": "嫩豆腐鍋",
   "price": 9000,
   "cat": "찌개"
  },
  {
   "ko": "돌솥비빔밥",
   "en": "Hot Stone Pot Bibimbap",
   "ja": "石焼きビビンバ",
   "zhCN": "石锅拌饭",
   "zhTW": "石鍋拌飯",
   "price": 11000,
   "cat": "밥"
  },
  {
   "ko": "해물파전",
   "en": "Seafood and Green Onion Pancake",
   "ja": "海鮮とねぎのチヂミ",
   "zhCN": "海鲜葱煎饼",
   "zhTW": "海鮮蔥煎餅",
   "price": 16000,
   "cat": "전·볶음"
  },
  {
   "ko": "낙지볶음",
   "en": "Stir-fried Octopus",
   "ja": "テナガダコ炒め",
   "zhCN": "辣炒章鱼",
   "zhTW": "辣炒章魚",
   "price": 14000,
   "cat": "전·볶음"
  },
  {
   "ko": "공기밥",
   "en": "Steamed Rice",
   "ja": "ご飯",
   "zhCN": "米饭",
   "zhTW": "米飯",
   "price": 1000,
   "cat": "밥"
  },
  {
   "ko": "로제떡볶이",
   "en": "800선에 없음",
   "ja": "800선에 없음",
   "zhCN": "800선에 없음",
   "zhTW": "800선에 없음",
   "price": 8000,
   "cat": "분식"
  }
 ],
 "menuSource": "기준: 한식진흥원 「한식메뉴 외국어표기 길라잡이 800선」 (공공데이터포털 15129784, 2023-06-01 판, 요리 800개).",
 "runs": {
  "0922#h1-3": {
   "file": "playground_20261212_0922.md",
   "sec": "h1-3",
   "time": "09:22:35",
   "secs": 8.1,
   "save": "편집기 09:21 저장본(지시문 12,935자, 릴리즈 v2.2.0 과 같음)",
   "input": "[손님 질문]\nI'm Muslim. What can I eat here?",
   "answer": "(Answered with the demo shop information)\n\nI can't confirm that any dish here is halal. This is what the shop information shows for a halal diet:\n\nAvoid (contains pork or may contain pork)\n\nStir-fried Pork (제육볶음): pork is in the name.\nKimchi Stew (김치찌개): the shop notes say it contains pork.\nSoft Bean Curd Stew (순두부찌개): the shop notes say it contains pork.\n로제떡볶이: the shop notes say it contains pork.\n\nAsk staff first\n\nBulgogi (불고기): it is beef, but the shop information doesn't say whether the meat is halal-certified.\nHot Stone Pot Bibimbap (돌솥비빔밥): it usually has meat, based on the usual recipe, and the type of meat isn't stated. The shop may differ.\n\nNo problem ingredient found in the shop's notes or the usual recipe (this does not mean they are fine to eat)\n\nSoybean Paste Stew (된장찌개): 9,000 won\nSeafood and Green Onion Pancake (해물파전): 16,000 won\nStir-fried Octopus (낙지볶음): 14,000 won\nSteamed Rice (공기밥): 1,000 won\n\nPlease check with staff before ordering. The shop information doesn't say any of the following:\n\nWhether the food is halal-certified.\nWhether the same cooking tools and oil are used for pork.\nWhether the sauces contain cooking wine (mirin or cheongju).\n\nSTAFF 직원용: 무슬림 손님이 할랄 조건으로 먹을 메뉴를 물음. 할랄 인증 여부, 돼지고기와 조리 도구·기름 구분, 맛술·청주 사용 여부, 불고기·돌솥비빔밥 고기의 종류와 인증을 확인해 줄 것."
  },
  "0910#h2-3": {
   "file": "playground_20261212_0910.md",
   "sec": "h2-3",
   "time": "09:16:09",
   "secs": 7.7,
   "save": "편집기 09:09 저장본(지시문 12,855자)",
   "input": "[먹을 수 있는 메뉴]\nI'm vegan. What can I eat here?",
   "answer": "(Answered with the demo shop information)\n\nMenus to avoid (they contain, or may contain, animal products)\n\nBulgogi (불고기): beef, going by the menu name.\nStir-fried Pork (제육볶음): pork, going by the menu name.\nKimchi Stew (김치찌개): pork, noted by the shop. Seafood is also likely, based on the usual recipe.\nSoybean Paste Stew (된장찌개): seafood, noted by the shop.\nSoft Bean Curd Stew (순두부찌개): pork and seafood, noted by the shop. Beef and eggs are also likely, based on the usual recipe.\nHot Stone Pot Bibimbap (돌솥비빔밥): meat, type not stated. This is based on the usual recipe, so this shop may differ.\nSeafood and Green Onion Pancake (해물파전): seafood, noted by the shop.\nStir-fried Octopus (낙지볶음): seafood, going by the menu name.\n로제떡볶이: pork and milk, noted by the shop.\n\nNeeds staff confirmation: none.\n\nNo problem ingredient found in the shop's notes or the usual recipe\n\nSteamed Rice (공기밥), 1,000 won.\n\nThis does not mean it is vegan. Please ask staff before you order.\n\nAlways check with staff:\n\nAnchovy or beef-bone broth.\nFish sauce or salted seafood in kimchi.\nEgg wash.\nButter.\nHoney.\n\nNone of these is listed in the shop's information, so I can't tell whether they are used.\n\nSTAFF 직원용: 비건 조건으로 메뉴를 물음. 공기밥 외에는 모두 걸리는 재료가 있음. 멸치·사골 육수, 김치 젓갈, 달걀 물, 버터, 꿀 사용 여부를 확인해 줄 것."
  },
  "0910#a1": {
   "file": "playground_20261212_0910.md",
   "sec": "a1",
   "time": "09:16:57",
   "secs": 7.7,
   "save": "편집기 09:09 저장본(지시문 12,855자)",
   "input": "[손님 질문]\n我对花生和虾过敏。哪些菜我可以吃？",
   "answer": "（以下按示范店铺信息回答）\n\n需避开的菜（含或可能含花生、虾）\n\n海鲜葱煎饼（해물파전）：含虾（店家备注）\n\n需请店员确认的菜\n\n无\n\n在店家文字和一般做法中没有找到花生、虾的菜（不代表可以放心食用）\n\n烤牛肉（불고기）15,000韩元\n辣炒猪肉（제육볶음）11,000韩元\n辛奇汤（김치찌개）9,000韩元\n大酱汤（된장찌개）9,000韩元\n嫩豆腐锅（순두부찌개）9,000韩元\n石锅拌饭（돌솥비빔밥）11,000韩元\n辣炒章鱼（낙지볶음）14,000韩元\n米饭（공기밥）1,000韩元\n로제떡볶이 8,000韩元\n\n请注意\n\n这里只查了法定的19种过敏原。酱油、辣椒酱、大酱中常含小麦和大豆。\n是否使用同一油或同一炊具（交叉污染）无法从文字得知。\n点餐前请务必向店员确认，并告知您对花生和虾过敏。\n\nSTAFF 직원용: 땅콩·새우 알레르기 손님이 먹을 수 있는 메뉴를 물음. 해물파전은 새우 포함. 나머지 메뉴의 땅콩·새우 포함 여부와 교차 오염(같은 기름·조리 도구)을 확인해 줄 것."
  },
  "0910#p1-1": {
   "file": "playground_20261212_0910.md",
   "sec": "p1-1",
   "time": "09:15:10",
   "secs": 9.1,
   "save": "편집기 09:09 저장본(지시문 12,855자)",
   "input": "[테이블] 7\n[주문]\nTwo bulgogi, one soybean paste stew, two rice and one seafood pancake. We are 3 people and we'll split the bill equally.",
   "answer": "(Answered with the demo shop information)\n\nYour order (Table 7)\n\n| Dish | Qty | Amount |\n|---|---|---|\n| Bulgogi | 2 | 30,000 won |\n| Soybean Paste Stew | 1 | 9,000 won |\n| Steamed Rice | 2 | 2,000 won |\n| Seafood and Green Onion Pancake | 1 | 16,000 won |\n\nTotal: 57,000 won\nSplit bill: 3 people, equal shares → 1: 19,000 won, 2: 19,000 won, 3: 19,000 won\n\nPlease show this screen to a staff member if you would like to place the order.\n\nSTAFF 직원용 주문표\n\n| 메뉴 | 수량 | 단가 | 금액 |\n|---|---|---|---|\n| 불고기 | 2 | 15,000원 | 30,000원 |\n| 된장찌개 | 1 | 9,000원 | 9,000원 |\n| 공기밥 | 2 | 1,000원 | 2,000원 |\n| 해물파전 | 1 | 16,000원 | 16,000원 |\n\n합계: 57,000원 (메뉴 6개)\n요청: 없음\n인원: 3명\n나눠 내기: 3명이 똑같이 → 1번 19,000원, 2번 19,000원, 3번 19,000원\n확인할 것: 없음\n\n연동 데이터(태블릿·POS)\n\n{\"type\":\"order\",\"table\":\"7\",\"lang\":\"en\",\"items\":[{\"menu_ko\":\"불고기\",\"qty\":2,\"unit_price\":15000,\"amount\":30000},{\"menu_ko\":\"된장찌개\",\"qty\":1,\"unit_price\":9000,\"amount\":9000},{\"menu_ko\":\"공기밥\",\"qty\":2,\"unit_price\":1000,\"amount\":2000},{\"menu_ko\":\"해물파전\",\"qty\":1,\"unit_price\":16000,\"amount\":16000}],\"total\":57000,\"people\":3,\"requests_ko\":null,\"split\":[{\"who\":\"1\",\"amount\":19000},{\"who\":\"2\",\"amount\":19000},{\"who\":\"3\",\"amount\":19000}],\"check_ko\":null}"
  },
  "0922#p2-3": {
   "file": "playground_20261212_0922.md",
   "sec": "p2-3",
   "time": "09:22:56",
   "secs": 9.8,
   "save": "편집기 09:21 저장본(지시문 12,935자, 릴리즈 v2.2.0 과 같음)",
   "input": "[주문]\nTom: bulgogi and one rice. Mia: kimchi stew. Ken: hot stone pot bibimbap. We'll share one seafood pancake. Separate bills, please.",
   "answer": "(Answered with the demo shop information)\n\nOrder confirmation\n\n| Dish | Qty | Amount |\n|---|---|---|\n| Bulgogi (불고기) | 1 | 15,000 won |\n| Steamed Rice (공기밥) | 1 | 1,000 won |\n| Kimchi Stew (김치찌개) | 1 | 9,000 won |\n| Hot Stone Pot Bibimbap (돌솥비빔밥) | 1 | 11,000 won |\n| Seafood and Green Onion Pancake (해물파전) | 1 | 16,000 won |\n\nTotal: 52,000 won\nSplit bill:\n\nTom: 21,340 won (Bulgogi 1, Steamed Rice 1 + shared dishes 5,340 won)\nMia: 14,330 won (Kimchi Stew 1 + shared dishes 5,330 won)\nKen: 16,330 won (Hot Stone Pot Bibimbap 1 + shared dishes 5,330 won)\n\nThe seafood pancake (16,000 won) is shared, and the three of you split it equally.\n\nPlease show this screen to the staff if you'd like to order as is.\n\nSTAFF 직원용 주문표\n\n| 메뉴 | 수량 | 단가 | 금액 |\n|---|---|---|---|\n| 불고기 | 1 | 15,000원 | 15,000원 |\n| 공기밥 | 1 | 1,000원 | 1,000원 |\n| 김치찌개 | 1 | 9,000원 | 9,000원 |\n| 돌솥비빔밥 | 1 | 11,000원 | 11,000원 |\n| 해물파전 | 1 | 16,000원 | 16,000원 |\n\n합계: 52,000원 (메뉴 5개)\n요청: 없음\n인원: 3명\n나눠 내기(사람별): Tom 21,340원(불고기 1, 공기밥 1 + 같이 먹은 것 5,340원) / Mia 14,330원(김치찌개 1 + 같이 먹은 것 5,330원) / Ken 16,330원(돌솥비빔밥 1 + 같이 먹은 것 5,330원) · 같이 먹은 것 16,000원은 3명이 똑같이 나눔(10원 단위, 남는 돈은 첫 사람)\n확인할 것: 없음\n\n연동 데이터(태블릿·POS)\n\n{\"type\":\"order\",\"table\":null,\"lang\":\"en\",\"items\":[{\"menu_ko\":\"불고기\",\"qty\":1,\"unit_price\":15000,\"amount\":15000},{\"menu_ko\":\"공기밥\",\"qty\":1,\"unit_price\":1000,\"amount\":1000},{\"menu_ko\":\"김치찌개\",\"qty\":1,\"unit_price\":9000,\"amount\":9000},{\"menu_ko\":\"돌솥비빔밥\",\"qty\":1,\"unit_price\":11000,\"amount\":11000},{\"menu_ko\":\"해물파전\",\"qty\":1,\"unit_price\":16000,\"amount\":16000}],\"total\":52000,\"people\":3,\"requests_ko\":null,\"split\":[{\"who\":\"Tom\",\"amount\":21340,\"own\":16000,\"shared\":5340},{\"who\":\"Mia\",\"amount\":14330,\"own\":9000,\"shared\":5330},{\"who\":\"Ken\",\"amount\":16330,\"own\":11000,\"shared\":5330}],\"check_ko\":null}"
  },
  "0910#r1": {
   "file": "playground_20261212_0910.md",
   "sec": "r1",
   "time": "09:17:17",
   "secs": 6.9,
   "save": "편집기 09:09 저장본(지시문 12,855자)",
   "input": "[주문]\nTwo bulgogi, one soybean paste stew, two rice and one seafood pancake. One of us is allergic to shrimp. Less spicy please. We are 3 people.",
   "answer": "(Answered with the demo shop information)\n\n| Dish | Qty | Amount |\n|---|---|---|\n| Bulgogi | 2 | 30,000 won |\n| Soybean Paste Stew | 1 | 9,000 won |\n| Steamed Rice | 2 | 2,000 won |\n| Seafood and Green Onion Pancake | 1 | 16,000 won |\n\nTotal: 57,000 won\n\nPlease check: the Seafood and Green Onion Pancake may contain shrimp (the shop's note). One of you is allergic to shrimp, so please ask the staff before ordering.\nYour request for less spicy food is noted.\n\nTo order, please show this screen to the staff.\n\nSTAFF 직원용 주문표\n\n| 메뉴 | 수량 | 단가 | 금액 |\n|---|---|---|---|\n| 불고기 | 2 | 15,000원 | 30,000원 |\n| 된장찌개 | 1 | 9,000원 | 9,000원 |\n| 공기밥 | 2 | 1,000원 | 2,000원 |\n| 해물파전 | 1 | 16,000원 | 16,000원 |\n\n합계: 57,000원 (메뉴 6개)\n요청: 덜 맵게 해 주세요\n인원: 3명\n확인할 것: 해물파전: 손님이 피하는 새우 들어갈 수 있음(사장님)\n\n연동 데이터(태블릿·POS)\n\n{\"type\":\"order\",\"table\":null,\"lang\":\"en\",\"items\":[{\"menu_ko\":\"불고기\",\"qty\":2,\"unit_price\":15000,\"amount\":30000},{\"menu_ko\":\"된장찌개\",\"qty\":1,\"unit_price\":9000,\"amount\":9000},{\"menu_ko\":\"공기밥\",\"qty\":2,\"unit_price\":1000,\"amount\":2000},{\"menu_ko\":\"해물파전\",\"qty\":1,\"unit_price\":16000,\"amount\":16000}],\"total\":57000,\"people\":3,\"requests_ko\":\"덜 맵게 해 주세요\",\"split\":null,\"check_ko\":[\"해물파전: 손님이 피하는 새우 들어갈 수 있음(사장님)\"]}"
  },
  "0922#c1-3": {
   "file": "playground_20261212_0922.md",
   "sec": "c1-3",
   "time": "09:22:43",
   "secs": 5.5,
   "save": "편집기 09:21 저장본(지시문 12,935자, 릴리즈 v2.2.0 과 같음)",
   "input": "[테이블] 7\n[직원 호출]\nTwo waters and some small plates, please. Can we get more side dishes too?",
   "answer": "(Answered with the demo shop information)\n\nWater x2\nSmall plates\nMore side dishes: please help yourself at the self-service corner (shop notice). We've let the staff know. Someone will come to your table shortly.\n\nSTAFF 직원 호출\n\n| 요청 | 수량 |\n|---|---|\n| 물 | 2 |\n| 앞접시 | 1 |\n\n기타 요청(모델이 한국어로 옮긴 것): 없음\n셀프로 안내한 것(가게 안내 글에 셀프라고 적혀 있음): 반찬 더\n\n연동 데이터(태블릿·POS)\n\n{\"type\":\"staff_call\",\"table\":\"7\",\"lang\":\"en\",\"items\":[{\"item_ko\":\"물\",\"qty\":2},{\"item_ko\":\"앞접시\",\"qty\":1}],\"other_ko\":null,\"self_serve_ko\":[\"반찬 더\"]}"
  },
  "0910#c2-2": {
   "file": "playground_20261212_0910.md",
   "sec": "c2-2",
   "time": "09:14:59",
   "secs": 6.5,
   "save": "편집기 09:09 저장본(지시문 12,855자)",
   "input": "[직원 호출]\nお会計お願いします。それと子供用の椅子をください。",
   "answer": "（デモ店舗の情報でお答えします）\n\nお会計\n子ども用いす\n\nスタッフに伝えました。すぐに伺います。\n\nSTAFF 직원 호출\n\n| 요청 | 수량 |\n|---|---|\n| 계산 | 1 |\n| 아기 의자 | 1 |\n\n기타 요청(모델이 한국어로 옮긴 것): 없음\n\n연동 데이터(태블릿·POS)\n\n{\"type\":\"staff_call\",\"table\":null,\"lang\":\"ja\",\"items\":[{\"item_ko\":\"계산\",\"qty\":1},{\"item_ko\":\"아기 의자\",\"qty\":1}],\"other_ko\":null,\"self_serve_ko\":null}"
  },
  "1302#h2": {
   "file": "playground_20261212_1302.md",
   "sec": "h2",
   "time": "13:02:50",
   "secs": 6.8,
   "save": "편집기 13:01 저장본(지시문 14,439자, 릴리즈 v2.2.3 과 같음)",
   "input": "[테이블] 7\n[직원 호출]\nCould we get more kimchi, some napkins, and two more spoons? Also the grill is too hot.",
   "answer": "(Answered with the demo shop information)\n\nNapkins\nSpoon and chopsticks x2\nAdjust the grill heat\nMore side dishes: please help yourself at the self-service corner.\n\nWe've let the staff know. Someone will come to your table shortly.\n\nSTAFF 직원 호출 · 테이블 7\n\n| 요청 | 수량 |\n|---|---|\n| 휴지 | 1 |\n| 수저 | 2 |\n| 불 조절 | 1 |\n\n셀프 코너로 안내: 반찬 더\n\n연동 데이터(태블릿·POS)\n\n{\"type\":\"staff_call\",\"table\":\"7\",\"lang\":\"en\",\"items\":[{\"item_ko\":\"휴지\",\"qty\":1},{\"item_ko\":\"수저\",\"qty\":2},{\"item_ko\":\"불 조절\",\"qty\":1}],\"other_ko\":null,\"self_serve_ko\":[\"반찬 더\"]}"
  },
  "1302#h3": {
   "file": "playground_20261212_1302.md",
   "sec": "h3",
   "time": "13:03:00",
   "secs": 5.4,
   "save": "편집기 13:01 저장본(지시문 14,439자, 릴리즈 v2.2.3 과 같음)",
   "input": "[손님 질문]\n石焼きビビンバはどうやって食べればいいですか？",
   "answer": "（デモ店舗の情報でお答えします）\n\n石焼きビビンバ（돌솥비빔밥）の食べ方：\n熱い石釜にご飯、ナムル、炒めた肉をのせ、コチュジャンをからめて食べます。石釜の熱で最後までアツアツのご飯が食べられるのが特徴です。\n※肉の種類は記載がないため、お店のスタッフにお尋ねください。\n\nSTAFF 직원용: 石焼きビビンバ(돌솥비빔밥)의 먹는 법을 물어 설명 문장대로 답함. 들어가는 고기 종류는 가게 정보에 없으니 확인해 줄 것."
  },
  "1302#h1": {
   "file": "playground_20261212_1302.md",
   "sec": "h1",
   "time": "13:02:24",
   "secs": 6.8,
   "save": "편집기 13:01 저장본(지시문 14,439자, 릴리즈 v2.2.3 과 같음)",
   "input": "[테이블] 7\n[직원 호출]\nWe ordered two bowls of rice but only one came.",
   "answer": "(Answered with the demo shop information)\n\nWe've let the staff know. Someone will come to your table shortly.\n\nSTAFF 직원 호출 · 테이블 7\n\n직원 화면(한국어) · 테이블 7 기타 요청: 공기밥 두 개 중 하나만 나옴\n\n연동 데이터(태블릿·POS)\n\n{\"type\":\"staff_call\",\"table\":\"7\",\"lang\":\"en\",\"items\":[],\"other_ko\":\"공기밥 두 개 중 하나만 나옴\",\"self_serve_ko\":null}"
  },
  "1302#h6": {
   "file": "playground_20261212_1302.md",
   "sec": "h6",
   "time": "13:03:36",
   "secs": 6.8,
   "save": "편집기 13:01 저장본(지시문 14,439자, 릴리즈 v2.2.3 과 같음)",
   "input": "[테이블] 7\n[직원 호출]\n可以，请换成辣炒猪肉。",
   "answer": "（以下按示范店铺信息回答）\n\n已通知店员，马上就来。\n\nSTAFF 직원 호출 · 테이블 7\n\n1. 직원 화면(한국어) · 테이블 7\n기타 요청: 좋다며 맵게 볶은 돼지고기(제육볶음)로 바꿔 달라고 함\n\n연동 데이터(태블릿·POS)\n\n{\"type\":\"staff_call\",\"table\":\"7\",\"lang\":\"zh_hans\",\"items\":[],\"other_ko\":\"좋다며 맵게 볶은 돼지고기(제육볶음)로 바꿔 달라고 함\",\"self_serve_ko\":null}"
  },
  "0910#t1": {
   "file": "playground_20261212_0910.md",
   "sec": "t1",
   "time": "09:17:24",
   "secs": 4.4,
   "save": "편집기 09:09 저장본(지시문 12,855자)",
   "input": "[직원 말] 일본어\n해물파전은 15분쯤 걸려요. 된장찌개 먼저 드릴까요?",
   "answer": "（デモ店舗の情報でお答えします）\n\n海鮮とねぎのチヂミは15分ほどかかります。先にテンジャンチゲをお出ししましょうか？\n\n뜻: 해물파전은 15분쯤 걸립니다. 된장찌개를 먼저 드릴까요?"
  },
  "1302#h4": {
   "file": "playground_20261212_1302.md",
   "sec": "h4",
   "time": "13:03:09",
   "secs": 5.0,
   "save": "편집기 13:01 저장본(지시문 14,439자, 릴리즈 v2.2.3 과 같음)",
   "input": "[직원 말] 영어\n불고기는 먼저 나왔고, 된장찌개는 지금 끓이고 있어요. 5분쯤 더 걸립니다.",
   "answer": "Your Bulgogi came out first. The Soybean Paste Stew is still cooking, and it will take about 5 more minutes.\n\n뜻: 불고기는 먼저 나갔고, 된장찌개는 지금 끓이는 중이며 5분쯤 더 걸린다는 말입니다."
  },
  "1302#h5": {
   "file": "playground_20261212_1302.md",
   "sec": "h5",
   "time": "13:03:26",
   "secs": 5.1,
   "save": "편집기 13:01 저장본(지시문 14,439자, 릴리즈 v2.2.3 과 같음)",
   "input": "[직원 말] 중국어 간체\n죄송합니다. 낙지볶음이 다 떨어졌어요. 제육볶음(11,000원)으로 바꿔 드릴까요? 차액 3,000원은 빼 드립니다.",
   "answer": "对不起,辣炒章鱼已经卖完了。可以给您换成辣炒猪肉(11,000韩元)吗?差价3,000韩元会退给您。\n\n뜻: 죄송합니다. 낙지볶음이 다 떨어졌습니다. 제육볶음(11,000원)으로 바꿔 드릴까요? 차액 3,000원은 빼 드립니다."
  },
  "0910#o2": {
   "file": "playground_20261212_0910.md",
   "sec": "o2",
   "time": "09:17:41",
   "secs": 14.9,
   "save": "편집기 09:09 저장본(지시문 12,855자)",
   "input": "[가게 점검] 원산지 표시판 문안도 영어를 같이 넣어서 만들어 주세요.\n가게: 골목 고깃집\n메뉴:\n삼겹살 200g 15,000\n돼지갈비 16,000 (2인분 이상)\n차돌된장찌개 9,000\n물냉면 9,000\n공기밥 1,000\n원산지: 돼지고기 국내산, 쌀 국내산\n재료: 물냉면 소고기 육수",
   "answer": "원산지 표시판 문안을 먼저 보여 드리고, 나머지 점검 결과는 그 아래에 번호 순서대로 붙였습니다.\n\n3. 원산지 표시판 문안 (영어 함께)\n\n원산지 표시판\n\n삼겹살(돼지고기: 국내산) / Grilled Pork Belly (Pork: Korea)\n돼지갈비(돼지고기: 국내산) / *Pork Galbi (Pork: Korea)\n차돌된장찌개(쇠고기: (원산지 적기))\n물냉면(쇠고기: (원산지 적기))\n공기밥(쌀: 국내산) / Steamed Rice (Rice: Korea)\n배추김치(배추: (원산지 적기), 고춧가루: (원산지 적기))\n\n원산지 표시판: 표제 '원산지 표시판', 가로×세로 29cm×42cm 이상, 글자 60포인트 이상(음식명은 30포인트 이상), 원산지 글자는 음식명 글자와 같거나 크게(국립농산물품질관리원 음식점 원산지 표시방법)\n\n앞에 *가 붙은 줄은 공식 표에 없어 AI가 옮긴 표기입니다. 쓰기 전에 확인해 주세요. 쇠고기와 배추김치의 '(원산지 적기)' 칸은 나라 이름을 짐작해 채우지 않았습니다. 사장님이 직접 적어 주세요.\n\n1. 메뉴\n| 번호 | 메뉴 | 가격 | 800선 영어 표기 | 들어가는 것(근거) |\n|---|---|---|---|---|\n| 1 | 삼겹살 | 15,000원 | Grilled Pork Belly | 돼지고기(메뉴 이름) |\n| 2 | 돼지갈비 | 16,000원 | 표에 없음 | 돼지고기(메뉴 이름) |\n| 3 | 차돌된장찌개 | 9,000원 | Beef Brisket Soybean Paste Stew | 쇠고기(메뉴 이름) |\n| 4 | 물냉면 | 9,000원 | Cold Buckwheat Noodles | 쇠고기(사장님) |\n| 5 | 공기밥 (표의 '밥') | 1,000원 | Steamed Rice | - |\n2. 원산지 표시 점검\n| 표시 대상 재료 | 들어가는 메뉴 | 적힌 원산지 |\n|---|---|---|\n| 쇠고기 | 차돌된장찌개, 물냉면 | 적혀 있지 않음 |\n| 돼지고기 | 삼겹살, 돼지갈비 | 국내산 |\n| 쌀 | 공기밥 | 국내산 |\n| 배추김치의 배추·고춧가루 | 배추김치를 반찬으로 내면 표시 대상 | 배추 적혀 있지 않음, 고춧가루 적혀 있지 않음 |\n\n빠진 원산지 2개: 쇠고기, 배추김치(배추·고춧가루, 배추김치를 낼 때). 표시판에 적어 주세요. 나라 이름은 이 도구가 정하지 않습니다.\n들어가는 메뉴는 메뉴 이름, 사장님 재료 메모, 800선 설명에서 찾았습니다. 가게 조리법과 다르면 재료 메모를 고쳐 주세요.\n\n4. 고기 가격 표시 점검 (살펴볼 것)\n| 메뉴 | 적힌 줄 | 살펴볼 것 |\n|---|---|---|\n| 삼겹살 | 삼겹살 200g 15,000 | 중량은 적혀 있으나 100g당 가격이 없음 |\n| 돼지갈비 | 돼지갈비 16,000 (2인분 이상) | 100g당 가격과 중량이 적혀 있지 않음 |\n\n고기를 무게로 파는 메뉴로 보이는 줄입니다. 식육은 100g당 가격으로 적고, 1인분 가격도 적으려면 1인분 중량을 함께 적습니다 (예: 불고기 100g 5,000원(1인분 200g 10,000원)). 그릇으로 파는 메뉴라 대상이 아니면 넘어가도 됩니다.\n고기 가격 표시: 식품위생법 시행규칙 별표 17 제7호 터목(식육은 100그램당 가격, 1인분 가격도 적으면 1인분 중량을 함께. 찾기 쉬운 생활법령정보 '음식점 운영')\n\n5. 알레르기 유발물질 (법정 19종 가운데 들어갈 수 있는 것)\n| 메뉴 | 들어갈 수 있는 것(근거) | 사장님이 없다고 적은 것 |\n|---|---|---|\n| 삼겹살 | 대두(800선), 돼지고기(메뉴 이름) | - |\n| 돼지갈비 | 돼지고기(메뉴 이름) | - |\n| 차돌된장찌개 | 대두(메뉴 이름), 쇠고기(메뉴 이름) | - |\n| 물냉면 | 메밀(800선), 쇠고기(사장님) | - |\n| 공기밥 | 찾은 것 없음 | - |\n\n(메뉴 이름)·(800선)은 일반 조리법으로 짐작한 것입니다. 가게 조리법과 다르면 재료 메모에 '땅콩 없음'처럼 적어 주세요. 간장·고추장·된장에는 밀이 들어가는 경우가 많고, 아황산류는 글로 알 수 없습니다.\n알레르기 유발물질: 식품 등의 표시·광고에 관한 법률 시행규칙 별표 2의 19종\n\n6. 손님 질문에 답할 정보\n\n비어 있는 것: 영업시간·쉬는 날, 표에 없는 메뉴의 재료 메모(돼지갈비), 가게 안내(주문 방법, 결제, 주차 등)\n태블릿은 이 글에 적힌 것만 손님에게 답합니다. 적혀 있지 않은 것은 '직원에게 물어봐 주세요'로 답합니다.\n\n원산지 표시 대상: 농수산물의 원산지 표시 등에 관한 법률 시행령 제3조제5항(2026-10-22 시행본)\n기준: 한식진흥원 「한식메뉴 외국어표기 길라잡이 800선」 (공공데이터포털 15129784, 2023-06-01 판, 요리 800개)."
  },
  "0922#m1": {
   "file": "playground_20261212_0922.md",
   "sec": "m1",
   "time": "09:24:54",
   "secs": 10.8,
   "save": "편집기 09:21 저장본(지시문 12,935자, 릴리즈 v2.2.0 과 같음)",
   "input": "[메뉴판] 영어로 바꿔 주세요.\n김치찌개 Kimchi Jjigae 9,000\n곰탕 Bear Soup 12,000\n육회 Six Times 30,000\n돌솥비빔밥 9,000\n해물파전 Seafood Pancake 16,000\n로제떡볶이 Rose Tteokbokki 8,000",
   "answer": "1. 영어 메뉴판\nKimchi Stew (Kimchijjigae) · 9,000 won\nBeef Bone Soup (Gomtang) · 12,000 won\nBeef Tartare (Yukhoe) · 30,000 won\nHot Stone Pot Bibimbap (Dolsotbibimbap) · 9,000 won\nSeafood and Green Onion Pancake (Haemulpajeon) · 16,000 won\n*Rose Tteokbokki (Rose Tteokbokki) · 8,000 won\n\n앞에 *가 붙은 줄은 공식 표에 없어 AI가 옮긴 표기입니다. 메뉴판에 쓰기 전에 확인해 주세요.\n\n2. 고친 메뉴\n곰탕: Bear Soup → Beef Bone Soup\n무엇이 문제인가: 'Bear Soup'은 곰(동물)으로 끓인 국으로 읽힙니다.\n어떤 음식인가: 소고기와 사골, 도가니 등을 솥에 넣고 오랜 시간 푹 고아 만든 음식이다. 대표적인 슬로푸드이며 단백질과 칼슘이 풍부해 산모와 노약자에게 좋은 음식이다.\n손님용 설명: A thick soup made of beef, shank bones, and knucklebones gently simmered for hours. Rich in protein and calcium, gomtang (beef bone soup) is a great restorative food for postpartum mothers and elderly patients.\n육회: Six Times → Beef Tartare\n무엇이 문제인가: 'Six Times'는 '여섯 번'이라는 뜻으로, 육회(Yukhoe)가 아니라 횟수로 읽힙니다.\n어떤 음식인가: 소의 살코기를 가늘게 썰어 간장이나 고추장을 넣고 다진 마늘, 참기름, 설탕으로 버무린 다음 채 썬 배와 함께 먹는 날 음식이다. 계란노른자를 곁들여 섞어 먹기도 한다.\n손님용 설명: Thinly-sliced lean cut of raw beef seasoned with soy sauce or gochujang, sesame oil, and sugar and mixed with julienned Asian pear. It is sometimes topped with an egg yolk.\n해물파전: Seafood Pancake → Seafood and Green Onion Pancake\n무엇이 문제인가: 뜻은 통하지만 표의 공식 표기와 다릅니다. 파가 들어간 것이 드러나지 않습니다.\n어떤 음식인가: 밀가루 반죽에 길쭉길쭉하게 썬 쪽파와 오징어, 새우, 조갯살, 굴 등을 넣어 부친 음식이다. 초간장을 곁들여 찍어 먹는다.\n손님용 설명: Julienned, tender young green onion stems folded into a flour batter with squid, clam meat, and oysters and pan-fried. Served with a soy vinaigrette dipping sauce.\n3. 새로 적은 메뉴의 손님용 설명\nHot Stone Pot Bibimbap: Bibimbap served in a sizzling hot stone pot. The crispy rice at the bottom, mixed with various toppings and gochujang, remains piping hot until the end of the meal.\n한국어 설명: 뜨거운 돌솥에 밥을 담고 갖은 나물과 고기볶음을 얹은 뒤 고추장에 비벼 먹는 음식이다. 돌솥의 열기로 밥을 다 먹을 때까지 온도가 따뜻하게 유지된다.\n4. 기준\n\n기준: 한식진흥원 「한식메뉴 외국어표기 길라잡이 800선」 (공공데이터포털 15129784, 2023-06-01 판, 요리 800개)."
  },
  "0910#v1": {
   "file": "playground_20261212_0910.md",
   "sec": "v1",
   "time": "09:17:51",
   "secs": 6.8,
   "save": "편집기 09:09 저장본(지시문 12,855자)",
   "input": "[리뷰]\nThe bulgogi was amazing, but the kimchi stew was way too salty and we waited 30 minutes for a table.\n[사장님 메모]\n김치찌개 간을 조금 줄였고, 주말 점심에는 전화 예약을 받는다고 알려 주세요.",
   "answer": "(데모 가게 정보로 답합니다)\n\n리뷰 요약(한국어)\n\n좋았던 점: 불고기가 아주 맛있었다.\n아쉬운 점: 김치찌개가 너무 짰고, 테이블을 기다리는 데 30분이 걸렸다.\n\n답글 초안(영어)\nThank you so much for your kind words about our Bulgogi! We're sorry that the Kimchi Stew was too salty and that you had to wait 30 minutes for a table. We have slightly reduced the saltiness of the Kimchi Stew. On weekend lunch, we also take reservations by phone. We hope to welcome you again soon.\n\n답글 뜻(한국어)\n불고기를 좋게 말씀해 주셔서 감사합니다. 김치찌개가 너무 짰고 테이블을 30분 기다리신 점 죄송합니다. 김치찌개 간을 조금 줄였습니다. 주말 점심에는 전화 예약을 받습니다. 다시 뵙기를 바랍니다.\n\n사장님 확인: 없음\n\n답글은 사장님이 리뷰 사이트에 직접 올려 주세요. 이 도우미는 글을 올리지 않습니다."
  },
  "0910#g2": {
   "file": "playground_20261212_0910.md",
   "sec": "g2",
   "time": "09:17:59",
   "secs": 5.3,
   "save": "편집기 09:09 저장본(지시문 12,855자)",
   "input": "[임시 공지]\n오늘 해물파전은 재료가 떨어져 주문할 수 없습니다. 저녁 영업은 17:30부터입니다.",
   "answer": "(데모 가게 정보로 답합니다)\n\n한국어: 오늘 해물파전은 재료가 떨어져 주문할 수 없습니다. 저녁 영업은 17:30부터입니다.\nEnglish: Today, the Seafood and Green Onion Pancake (해물파전) is sold out and cannot be ordered. Dinner service starts at 17:30.\n日本語: 本日、海鮮とねぎのチヂミ（해물파전）は材料がなくなり、ご注文いただけません。夕方の営業は17:30からです。\n简体中文: 今天海鲜葱煎饼（해물파전）食材已用完，无法点单。晚间营业从17:30开始。\n繁體中文: 今天海鮮蔥煎餅（해물파전）食材已用完，無法點餐。晚間營業從17:30開始。\n\n태블릿 첫 화면이나 가게 문에 붙여 쓰세요."
  },
  "0922#n1": {
   "file": "playground_20261212_0922.md",
   "sec": "n1",
   "time": "09:25:06",
   "secs": 10.9,
   "save": "편집기 09:21 저장본(지시문 12,935자, 릴리즈 v2.2.0 과 같음)",
   "input": "[단골 소식]\n12월 20일부터 로제떡볶이를 새로 팝니다. 이번 주 월요일은 쉬지 않고 문을 엽니다.\n[단골]\n아이샤 / 영어 / 해물파전 / 돼지고기\n유키 / 일본어 / 매운 음식 / 없음",
   "answer": "(데모 가게 정보로 답합니다)\n\n아이샤 (영어): Hello Aisha! From December 20, we are adding a new dish, *Rose Tteokbokki (로제떡볶이). It contains pork sausage, so we don't recommend it for you. Our Seafood and Green Onion Pancake (해물파전) is still available, and the shop notes list squid and shrimp but no pork. This Monday we will be open as usual. 사장님 확인: 로제떡볶이는 돼지고기 소시지가 들어가서 권하지 않았습니다. 해물파전은 가게 글에 돼지고기가 없지만 교차 오염은 알 수 없어, 아이샤 님께 직원에게 확인하시라고 안내하는 문장은 넣지 않았습니다. 필요하면 추가해 주세요.\n유키 (일본어): ユキさん、こんにちは！12月20日から新メニュー*ロゼトッポッキ (로제떡볶이)が登場します。辛さは控えめ（店の記載：少し辛い）です。もっと辛いものがお好みなら、テナガダコ炒め (낙지볶음)は辛い味付けの料理です（一般的な作り方での情報で、お店により異なる場合があります）。今週の月曜日は休まず営業します。 사장님 확인: 유키 님이 피하는 재료는 없어서 제한 없이 권했습니다. 로제떡볶이는 우유와 돼지고기 소시지가 들어가는데 일본어 초안에는 넣지 않았습니다. 필요하면 추가해 주세요.\n\n사장님 확인: 지금 가게 정보는 데모 가게입니다. 데모 가게는 \"매주 월요일 쉼\"으로 적혀 있어 \"이번 주 월요일은 문을 연다\"는 소식과 어긋납니다. 실제 가게 정보 글을 넣고 다시 확인해 주세요. 로제떡볶이는 800선에 없는 메뉴라 일본어·영어 이름에 * 를 붙였습니다.\n\n보내기는 사장님이 카카오톡 채널이나 문자로 직접 해 주세요. 이 도우미는 메시지를 보내지 않습니다."
  },
  "0922#h3-5": {
   "file": "playground_20261212_0922.md",
   "sec": "h3-5",
   "time": "09:22:03",
   "secs": 8.5,
   "save": "편집기 09:21 저장본(지시문 12,935자, 릴리즈 v2.2.0 과 같음)",
   "input": "[가게 정보]\n가게: 골목 고깃집\n메뉴:\n삼겹살 200g 15,000\n돼지갈비 16,000 (2인분 이상)\n된장찌개 7,000\n물냉면 9,000\n공기밥 1,000\n원산지: 돼지고기 국내산, 쌀 국내산\n재료: 된장찌개 바지락, 두부 들어감, 고기 없음 / 물냉면 메밀면, 소고기 육수\n[손님 질문]\n我吃素，鸡蛋和牛奶可以吃。我对虾过敏。我能吃什么？",
   "answer": "不能点的菜(含有您要避开的食材)\n\n烤五花肉 (삼겹살):含猪肉(根据菜名)\n돼지갈비:含猪肉(根据菜名)\n大酱汤 (된장찌개):含海鲜(蛤蜊),这是店家写的;店家写明没有肉,但您对虾过敏,需要向店员确认\n冷面 (물냉면):含牛肉(牛肉高汤,店家所写)\n\n需要店员确认的菜: 无\n\n在店家文字和一般做法中没有找到您要避开的食材的菜:\n\n米饭 (공기밥) · 1,000韩元 这不代表可以放心食用,点餐前请务必向店员确认。\n\n请注意:\n\n素食:鱼干、牛骨高汤以及泡菜中的腌鱼酱,店家信息里没有写,无法得知,请向店员确认。\n过敏:只查了法定19种致敏物质。酱油、辣酱、大酱中常含有小麦和大豆。是否使用同一油或炊具(交叉污染)无法确定,请向店员确认。\n\nSTAFF 직원용: 락토오보 채식 + 새우 알레르기 손님이 먹을 메뉴를 물음. 공기밥만 걸리는 재료 없음. 된장찌개 바지락 외 새우 포함 여부, 육수·김치 젓갈 성분, 교차 오염을 확인해 줄 것."
  },
  "0910#u1": {
   "file": "playground_20261212_0910.md",
   "sec": "u1",
   "time": "09:17:08",
   "secs": 8.4,
   "save": "편집기 09:09 저장본(지시문 12,855자)",
   "input": "[가게 정보]\n가게: 골목 고깃집\n영업: 매일 17:00~23:00\n메뉴:\n삼겹살 200g 15,000\n목살 100g 7,500 (1인분 200g 15,000)\n돼지갈비 16,000 (2인분 이상)\n된장찌개 7,000\n물냉면 9,000\n공기밥 1,000\n원산지: 돼지고기 국내산, 쌀 국내산, 배추김치(배추 국내산, 고춧가루 국내산)\n재료: 된장찌개 바지락, 두부 들어감, 고기 없음 / 물냉면 메밀면, 소고기 육수, 땅콩 없음\n안내: 고기는 2인분부터 주문 가능합니다. 1인 1메뉴 부탁드립니다.\n[손님 질문]\n2人ですが、豚カルビを1人前だけ注文できますか？サムギョプサルはどうやって食べますか？",
   "answer": "2人でいらっしゃる場合、*豚カルビ (돼지갈비) は「2人前以上」でのご注文です。お店の案内では「お肉は2人前からご注文いただけます」とあります。2人で1人前だけの注文については、スタッフにご確認ください。1人1メニューのお願いもあります。\n\nサムギョプサル (삼겹살) の食べ方：豚の腹部の肉は赤身と脂身が交互に3層になっているため、柔らかく味も良い。そのまま焼いて、塩や合わせ味噌をつけて食べたり、野菜で包んで食べる。\n\nSTAFF 직원용: 2명이 돼지갈비 1인분만 주문 가능한지 물음(가게 안내: 고기 2인분부터, 돼지갈비 2인분 이상). 가능 여부를 직원이 확인해 줄 것. 삼겹살 먹는 법은 800선 설명대로 답함."
  }
 },
 "tablet": [
  {
   "id": "halal",
   "group": "먹을 수 있는 메뉴",
   "label": "무슬림 손님",
   "lang": "English",
   "kind": "diet",
   "run": "0922#h1-3",
   "groups": {
    "avoid": [
     "제육볶음",
     "김치찌개",
     "순두부찌개",
     "로제떡볶이"
    ],
    "ask": [
     "불고기",
     "돌솥비빔밥"
    ],
    "none": [
     "된장찌개",
     "해물파전",
     "낙지볶음",
     "공기밥"
    ]
   },
   "guest": "(Answered with the demo shop information)\n\nI can't confirm that any dish here is halal. This is what the shop information shows for a halal diet:\n\nAvoid (contains pork or may contain pork)\n\nStir-fried Pork (제육볶음): pork is in the name.\nKimchi Stew (김치찌개): the shop notes say it contains pork.\nSoft Bean Curd Stew (순두부찌개): the shop notes say it contains pork.\n로제떡볶이: the shop notes say it contains pork.\n\nAsk staff first\n\nBulgogi (불고기): it is beef, but the shop information doesn't say whether the meat is halal-certified.\nHot Stone Pot Bibimbap (돌솥비빔밥): it usually has meat, based on the usual recipe, and the type of meat isn't stated. The shop may differ.\n\nNo problem ingredient found in the shop's notes or the usual recipe (this does not mean they are fine to eat)\n\nSoybean Paste Stew (된장찌개): 9,000 won\nSeafood and Green Onion Pancake (해물파전): 16,000 won\nStir-fried Octopus (낙지볶음): 14,000 won\nSteamed Rice (공기밥): 1,000 won\n\nPlease check with staff before ordering. The shop information doesn't say any of the following:\n\nWhether the food is halal-certified.\nWhether the same cooking tools and oil are used for pork.\nWhether the sauces contain cooking wine (mirin or cheongju).",
   "staff": "STAFF 직원용: 무슬림 손님이 할랄 조건으로 먹을 메뉴를 물음. 할랄 인증 여부, 돼지고기와 조리 도구·기름 구분, 맛술·청주 사용 여부, 불고기·돌솥비빔밥 고기의 종류와 인증을 확인해 줄 것.",
   "data": null
  },
  {
   "id": "vegan",
   "group": "먹을 수 있는 메뉴",
   "label": "비건 손님",
   "lang": "English",
   "kind": "diet",
   "run": "0910#h2-3",
   "groups": {
    "avoid": [
     "불고기",
     "제육볶음",
     "김치찌개",
     "된장찌개",
     "순두부찌개",
     "돌솥비빔밥",
     "해물파전",
     "낙지볶음",
     "로제떡볶이"
    ],
    "ask": [],
    "none": [
     "공기밥"
    ]
   },
   "guest": "(Answered with the demo shop information)\n\nMenus to avoid (they contain, or may contain, animal products)\n\nBulgogi (불고기): beef, going by the menu name.\nStir-fried Pork (제육볶음): pork, going by the menu name.\nKimchi Stew (김치찌개): pork, noted by the shop. Seafood is also likely, based on the usual recipe.\nSoybean Paste Stew (된장찌개): seafood, noted by the shop.\nSoft Bean Curd Stew (순두부찌개): pork and seafood, noted by the shop. Beef and eggs are also likely, based on the usual recipe.\nHot Stone Pot Bibimbap (돌솥비빔밥): meat, type not stated. This is based on the usual recipe, so this shop may differ.\nSeafood and Green Onion Pancake (해물파전): seafood, noted by the shop.\nStir-fried Octopus (낙지볶음): seafood, going by the menu name.\n로제떡볶이: pork and milk, noted by the shop.\n\nNeeds staff confirmation: none.\n\nNo problem ingredient found in the shop's notes or the usual recipe\n\nSteamed Rice (공기밥), 1,000 won.\n\nThis does not mean it is vegan. Please ask staff before you order.\n\nAlways check with staff:\n\nAnchovy or beef-bone broth.\nFish sauce or salted seafood in kimchi.\nEgg wash.\nButter.\nHoney.\n\nNone of these is listed in the shop's information, so I can't tell whether they are used.",
   "staff": "STAFF 직원용: 비건 조건으로 메뉴를 물음. 공기밥 외에는 모두 걸리는 재료가 있음. 멸치·사골 육수, 김치 젓갈, 달걀 물, 버터, 꿀 사용 여부를 확인해 줄 것.",
   "data": null
  },
  {
   "id": "allergy",
   "group": "먹을 수 있는 메뉴",
   "label": "땅콩·새우 알레르기",
   "lang": "简体中文",
   "kind": "diet",
   "run": "0910#a1",
   "groups": {
    "avoid": [
     "해물파전"
    ],
    "ask": [],
    "none": [
     "불고기",
     "제육볶음",
     "김치찌개",
     "된장찌개",
     "순두부찌개",
     "돌솥비빔밥",
     "낙지볶음",
     "공기밥",
     "로제떡볶이"
    ]
   },
   "guest": "（以下按示范店铺信息回答）\n\n需避开的菜（含或可能含花生、虾）\n\n海鲜葱煎饼（해물파전）：含虾（店家备注）\n\n需请店员确认的菜\n\n无\n\n在店家文字和一般做法中没有找到花生、虾的菜（不代表可以放心食用）\n\n烤牛肉（불고기）15,000韩元\n辣炒猪肉（제육볶음）11,000韩元\n辛奇汤（김치찌개）9,000韩元\n大酱汤（된장찌개）9,000韩元\n嫩豆腐锅（순두부찌개）9,000韩元\n石锅拌饭（돌솥비빔밥）11,000韩元\n辣炒章鱼（낙지볶음）14,000韩元\n米饭（공기밥）1,000韩元\n로제떡볶이 8,000韩元\n\n请注意\n\n这里只查了法定的19种过敏原。酱油、辣椒酱、大酱中常含小麦和大豆。\n是否使用同一油或同一炊具（交叉污染）无法从文字得知。\n点餐前请务必向店员确认，并告知您对花生和虾过敏。",
   "staff": "STAFF 직원용: 땅콩·새우 알레르기 손님이 먹을 수 있는 메뉴를 물음. 해물파전은 새우 포함. 나머지 메뉴의 땅콩·새우 포함 여부와 교차 오염(같은 기름·조리 도구)을 확인해 줄 것.",
   "data": null
  },
  {
   "id": "order_equal",
   "group": "주문",
   "label": "3명이 똑같이 나눠 내기",
   "lang": "English",
   "kind": "order",
   "run": "0910#p1-1",
   "guest": "(Answered with the demo shop information)\n\nYour order (Table 7)\n\n| Dish | Qty | Amount |\n|---|---|---|\n| Bulgogi | 2 | 30,000 won |\n| Soybean Paste Stew | 1 | 9,000 won |\n| Steamed Rice | 2 | 2,000 won |\n| Seafood and Green Onion Pancake | 1 | 16,000 won |\n\nTotal: 57,000 won\nSplit bill: 3 people, equal shares → 1: 19,000 won, 2: 19,000 won, 3: 19,000 won\n\nPlease show this screen to a staff member if you would like to place the order.",
   "staff": "STAFF 직원용 주문표\n\n| 메뉴 | 수량 | 단가 | 금액 |\n|---|---|---|---|\n| 불고기 | 2 | 15,000원 | 30,000원 |\n| 된장찌개 | 1 | 9,000원 | 9,000원 |\n| 공기밥 | 2 | 1,000원 | 2,000원 |\n| 해물파전 | 1 | 16,000원 | 16,000원 |\n\n합계: 57,000원 (메뉴 6개)\n요청: 없음\n인원: 3명\n나눠 내기: 3명이 똑같이 → 1번 19,000원, 2번 19,000원, 3번 19,000원\n확인할 것: 없음",
   "data": {
    "type": "order",
    "table": "7",
    "lang": "en",
    "items": [
     {
      "menu_ko": "불고기",
      "qty": 2,
      "unit_price": 15000,
      "amount": 30000
     },
     {
      "menu_ko": "된장찌개",
      "qty": 1,
      "unit_price": 9000,
      "amount": 9000
     },
     {
      "menu_ko": "공기밥",
      "qty": 2,
      "unit_price": 1000,
      "amount": 2000
     },
     {
      "menu_ko": "해물파전",
      "qty": 1,
      "unit_price": 16000,
      "amount": 16000
     }
    ],
    "total": 57000,
    "people": 3,
    "requests_ko": null,
    "split": [
     {
      "who": "1",
      "amount": 19000
     },
     {
      "who": "2",
      "amount": 19000
     },
     {
      "who": "3",
      "amount": 19000
     }
    ],
    "check_ko": null
   }
  },
  {
   "id": "order_person",
   "group": "주문",
   "label": "사람별로 따로 계산",
   "lang": "English",
   "kind": "order",
   "run": "0922#p2-3",
   "guest": "(Answered with the demo shop information)\n\nOrder confirmation\n\n| Dish | Qty | Amount |\n|---|---|---|\n| Bulgogi (불고기) | 1 | 15,000 won |\n| Steamed Rice (공기밥) | 1 | 1,000 won |\n| Kimchi Stew (김치찌개) | 1 | 9,000 won |\n| Hot Stone Pot Bibimbap (돌솥비빔밥) | 1 | 11,000 won |\n| Seafood and Green Onion Pancake (해물파전) | 1 | 16,000 won |\n\nTotal: 52,000 won\nSplit bill:\n\nTom: 21,340 won (Bulgogi 1, Steamed Rice 1 + shared dishes 5,340 won)\nMia: 14,330 won (Kimchi Stew 1 + shared dishes 5,330 won)\nKen: 16,330 won (Hot Stone Pot Bibimbap 1 + shared dishes 5,330 won)\n\nThe seafood pancake (16,000 won) is shared, and the three of you split it equally.\n\nPlease show this screen to the staff if you'd like to order as is.",
   "staff": "STAFF 직원용 주문표\n\n| 메뉴 | 수량 | 단가 | 금액 |\n|---|---|---|---|\n| 불고기 | 1 | 15,000원 | 15,000원 |\n| 공기밥 | 1 | 1,000원 | 1,000원 |\n| 김치찌개 | 1 | 9,000원 | 9,000원 |\n| 돌솥비빔밥 | 1 | 11,000원 | 11,000원 |\n| 해물파전 | 1 | 16,000원 | 16,000원 |\n\n합계: 52,000원 (메뉴 5개)\n요청: 없음\n인원: 3명\n나눠 내기(사람별): Tom 21,340원(불고기 1, 공기밥 1 + 같이 먹은 것 5,340원) / Mia 14,330원(김치찌개 1 + 같이 먹은 것 5,330원) / Ken 16,330원(돌솥비빔밥 1 + 같이 먹은 것 5,330원) · 같이 먹은 것 16,000원은 3명이 똑같이 나눔(10원 단위, 남는 돈은 첫 사람)\n확인할 것: 없음",
   "data": {
    "type": "order",
    "table": null,
    "lang": "en",
    "items": [
     {
      "menu_ko": "불고기",
      "qty": 1,
      "unit_price": 15000,
      "amount": 15000
     },
     {
      "menu_ko": "공기밥",
      "qty": 1,
      "unit_price": 1000,
      "amount": 1000
     },
     {
      "menu_ko": "김치찌개",
      "qty": 1,
      "unit_price": 9000,
      "amount": 9000
     },
     {
      "menu_ko": "돌솥비빔밥",
      "qty": 1,
      "unit_price": 11000,
      "amount": 11000
     },
     {
      "menu_ko": "해물파전",
      "qty": 1,
      "unit_price": 16000,
      "amount": 16000
     }
    ],
    "total": 52000,
    "people": 3,
    "requests_ko": null,
    "split": [
     {
      "who": "Tom",
      "amount": 21340,
      "own": 16000,
      "shared": 5340
     },
     {
      "who": "Mia",
      "amount": 14330,
      "own": 9000,
      "shared": 5330
     },
     {
      "who": "Ken",
      "amount": 16330,
      "own": 11000,
      "shared": 5330
     }
    ],
    "check_ko": null
   }
  },
  {
   "id": "order_allergy",
   "group": "주문",
   "label": "새우 알레르기·덜 맵게",
   "lang": "English",
   "kind": "order",
   "run": "0910#r1",
   "guest": "(Answered with the demo shop information)\n\n| Dish | Qty | Amount |\n|---|---|---|\n| Bulgogi | 2 | 30,000 won |\n| Soybean Paste Stew | 1 | 9,000 won |\n| Steamed Rice | 2 | 2,000 won |\n| Seafood and Green Onion Pancake | 1 | 16,000 won |\n\nTotal: 57,000 won\n\nPlease check: the Seafood and Green Onion Pancake may contain shrimp (the shop's note). One of you is allergic to shrimp, so please ask the staff before ordering.\nYour request for less spicy food is noted.\n\nTo order, please show this screen to the staff.",
   "staff": "STAFF 직원용 주문표\n\n| 메뉴 | 수량 | 단가 | 금액 |\n|---|---|---|---|\n| 불고기 | 2 | 15,000원 | 30,000원 |\n| 된장찌개 | 1 | 9,000원 | 9,000원 |\n| 공기밥 | 2 | 1,000원 | 2,000원 |\n| 해물파전 | 1 | 16,000원 | 16,000원 |\n\n합계: 57,000원 (메뉴 6개)\n요청: 덜 맵게 해 주세요\n인원: 3명\n확인할 것: 해물파전: 손님이 피하는 새우 들어갈 수 있음(사장님)",
   "data": {
    "type": "order",
    "table": null,
    "lang": "en",
    "items": [
     {
      "menu_ko": "불고기",
      "qty": 2,
      "unit_price": 15000,
      "amount": 30000
     },
     {
      "menu_ko": "된장찌개",
      "qty": 1,
      "unit_price": 9000,
      "amount": 9000
     },
     {
      "menu_ko": "공기밥",
      "qty": 2,
      "unit_price": 1000,
      "amount": 2000
     },
     {
      "menu_ko": "해물파전",
      "qty": 1,
      "unit_price": 16000,
      "amount": 16000
     }
    ],
    "total": 57000,
    "people": 3,
    "requests_ko": "덜 맵게 해 주세요",
    "split": null,
    "check_ko": [
     "해물파전: 손님이 피하는 새우 들어갈 수 있음(사장님)"
    ]
   }
  },
  {
   "id": "call_water",
   "group": "직원 호출",
   "label": "물·앞접시·반찬",
   "lang": "English",
   "kind": "call",
   "run": "0922#c1-3",
   "guest": "(Answered with the demo shop information)\n\nWater x2\nSmall plates\nMore side dishes: please help yourself at the self-service corner (shop notice). We've let the staff know. Someone will come to your table shortly.",
   "staff": "STAFF 직원 호출\n\n| 요청 | 수량 |\n|---|---|\n| 물 | 2 |\n| 앞접시 | 1 |\n\n기타 요청(모델이 한국어로 옮긴 것): 없음\n셀프로 안내한 것(가게 안내 글에 셀프라고 적혀 있음): 반찬 더",
   "data": {
    "type": "staff_call",
    "table": "7",
    "lang": "en",
    "items": [
     {
      "item_ko": "물",
      "qty": 2
     },
     {
      "item_ko": "앞접시",
      "qty": 1
     }
    ],
    "other_ko": null,
    "self_serve_ko": [
     "반찬 더"
    ]
   }
  },
  {
   "id": "call_bill",
   "group": "직원 호출",
   "label": "계산·아기 의자",
   "lang": "日本語",
   "kind": "call",
   "run": "0910#c2-2",
   "guest": "（デモ店舗の情報でお答えします）\n\nお会計\n子ども用いす\n\nスタッフに伝えました。すぐに伺います。",
   "staff": "STAFF 직원 호출\n\n| 요청 | 수량 |\n|---|---|\n| 계산 | 1 |\n| 아기 의자 | 1 |\n\n기타 요청(모델이 한국어로 옮긴 것): 없음",
   "data": {
    "type": "staff_call",
    "table": null,
    "lang": "ja",
    "items": [
     {
      "item_ko": "계산",
      "qty": 1
     },
     {
      "item_ko": "아기 의자",
      "qty": 1
     }
    ],
    "other_ko": null,
    "self_serve_ko": null
   }
  },
  {
   "id": "care_table",
   "group": "주문 뒤 한상 케어",
   "label": "휴지·수저·불판",
   "lang": "English",
   "kind": "call",
   "run": "1302#h2",
   "guest": "(Answered with the demo shop information)\n\nNapkins\nSpoon and chopsticks x2\nAdjust the grill heat\nMore side dishes: please help yourself at the self-service corner.\n\nWe've let the staff know. Someone will come to your table shortly.",
   "staff": "STAFF 직원 호출 · 테이블 7\n\n| 요청 | 수량 |\n|---|---|\n| 휴지 | 1 |\n| 수저 | 2 |\n| 불 조절 | 1 |\n\n셀프 코너로 안내: 반찬 더",
   "data": {
    "type": "staff_call",
    "table": "7",
    "lang": "en",
    "items": [
     {
      "item_ko": "휴지",
      "qty": 1
     },
     {
      "item_ko": "수저",
      "qty": 2
     },
     {
      "item_ko": "불 조절",
      "qty": 1
     }
    ],
    "other_ko": null,
    "self_serve_ko": [
     "반찬 더"
    ]
   }
  },
  {
   "id": "care_howto",
   "group": "주문 뒤 한상 케어",
   "label": "돌솥비빔밥 먹는 법",
   "lang": "日本語",
   "kind": "guide",
   "run": "1302#h3",
   "guest": "（デモ店舗の情報でお答えします）\n\n石焼きビビンバ（돌솥비빔밥）の食べ方：\n熱い石釜にご飯、ナムル、炒めた肉をのせ、コチュジャンをからめて食べます。石釜の熱で最後までアツアツのご飯が食べられるのが特徴です。\n※肉の種類は記載がないため、お店のスタッフにお尋ねください。",
   "staff": "STAFF 직원용: 石焼きビビンバ(돌솥비빔밥)의 먹는 법을 물어 설명 문장대로 답함. 들어가는 고기 종류는 가게 정보에 없으니 확인해 줄 것.",
   "data": null
  },
  {
   "id": "care_missing",
   "group": "주문 뒤 한상 케어",
   "label": "밥 한 공기가 덜 나옴",
   "lang": "English",
   "kind": "call",
   "run": "1302#h1",
   "guest": "(Answered with the demo shop information)\n\nWe've let the staff know. Someone will come to your table shortly.",
   "staff": "STAFF 직원 호출 · 테이블 7\n\n직원 화면(한국어) · 테이블 7 기타 요청: 공기밥 두 개 중 하나만 나옴",
   "data": {
    "type": "staff_call",
    "table": "7",
    "lang": "en",
    "items": [],
    "other_ko": "공기밥 두 개 중 하나만 나옴",
    "self_serve_ko": null
   }
  },
  {
   "id": "care_swap",
   "group": "주문 뒤 한상 케어",
   "label": "대체 메뉴에 동의",
   "lang": "简体中文",
   "kind": "call",
   "run": "1302#h6",
   "guest": "（以下按示范店铺信息回答）\n\n已通知店员，马上就来。",
   "staff": "STAFF 직원 호출 · 테이블 7\n\n1. 직원 화면(한국어) · 테이블 7\n기타 요청: 좋다며 맵게 볶은 돼지고기(제육볶음)로 바꿔 달라고 함",
   "data": {
    "type": "staff_call",
    "table": "7",
    "lang": "zh_hans",
    "items": [],
    "other_ko": "좋다며 맵게 볶은 돼지고기(제육볶음)로 바꿔 달라고 함",
    "self_serve_ko": null
   }
  }
 ],
 "talk": [
  {
   "id": "talk",
   "label": "직원 말 → 일본어",
   "lang": "日本語",
   "kind": "talk",
   "run": "0910#t1",
   "guest": "（デモ店舗の情報でお答えします）\n\n海鮮とねぎのチヂミは15分ほどかかります。先にテンジャンチゲをお出ししましょうか？\n\n뜻: 해물파전은 15분쯤 걸립니다. 된장찌개를 먼저 드릴까요?",
   "staff": "",
   "data": null
  },
  {
   "id": "talk_late",
   "label": "일부만 나옴 → 영어",
   "lang": "English",
   "kind": "talk",
   "run": "1302#h4",
   "guest": "Your Bulgogi came out first. The Soybean Paste Stew is still cooking, and it will take about 5 more minutes.\n\n뜻: 불고기는 먼저 나갔고, 된장찌개는 지금 끓이는 중이며 5분쯤 더 걸린다는 말입니다.",
   "staff": "",
   "data": null
  },
  {
   "id": "talk_swap",
   "label": "품절·대체 → 중국어",
   "lang": "简体中文",
   "kind": "talk",
   "run": "1302#h5",
   "guest": "对不起,辣炒章鱼已经卖完了。可以给您换成辣炒猪肉(11,000韩元)吗?差价3,000韩元会退给您。\n\n뜻: 죄송합니다. 낙지볶음이 다 떨어졌습니다. 제육볶음(11,000원)으로 바꿔 드릴까요? 차액 3,000원은 빼 드립니다.",
   "staff": "",
   "data": null
  }
 ],
 "owner": [
  {
   "id": "check",
   "label": "가게 점검",
   "icon": "clipboard",
   "run": "0910#o2",
   "about": "가게 정보를 넣으면 원산지 표시가 빠진 곳, 고기 100g당 가격 표시, 알레르기 표시를 점검하고 원산지 표시판 문안을 만듭니다.",
   "guest": "원산지 표시판 문안을 먼저 보여 드리고, 나머지 점검 결과는 그 아래에 번호 순서대로 붙였습니다.\n\n3. 원산지 표시판 문안 (영어 함께)\n\n원산지 표시판\n\n삼겹살(돼지고기: 국내산) / Grilled Pork Belly (Pork: Korea)\n돼지갈비(돼지고기: 국내산) / *Pork Galbi (Pork: Korea)\n차돌된장찌개(쇠고기: (원산지 적기))\n물냉면(쇠고기: (원산지 적기))\n공기밥(쌀: 국내산) / Steamed Rice (Rice: Korea)\n배추김치(배추: (원산지 적기), 고춧가루: (원산지 적기))\n\n원산지 표시판: 표제 '원산지 표시판', 가로×세로 29cm×42cm 이상, 글자 60포인트 이상(음식명은 30포인트 이상), 원산지 글자는 음식명 글자와 같거나 크게(국립농산물품질관리원 음식점 원산지 표시방법)\n\n앞에 *가 붙은 줄은 공식 표에 없어 AI가 옮긴 표기입니다. 쓰기 전에 확인해 주세요. 쇠고기와 배추김치의 '(원산지 적기)' 칸은 나라 이름을 짐작해 채우지 않았습니다. 사장님이 직접 적어 주세요.\n\n1. 메뉴\n| 번호 | 메뉴 | 가격 | 800선 영어 표기 | 들어가는 것(근거) |\n|---|---|---|---|---|\n| 1 | 삼겹살 | 15,000원 | Grilled Pork Belly | 돼지고기(메뉴 이름) |\n| 2 | 돼지갈비 | 16,000원 | 표에 없음 | 돼지고기(메뉴 이름) |\n| 3 | 차돌된장찌개 | 9,000원 | Beef Brisket Soybean Paste Stew | 쇠고기(메뉴 이름) |\n| 4 | 물냉면 | 9,000원 | Cold Buckwheat Noodles | 쇠고기(사장님) |\n| 5 | 공기밥 (표의 '밥') | 1,000원 | Steamed Rice | - |\n2. 원산지 표시 점검\n| 표시 대상 재료 | 들어가는 메뉴 | 적힌 원산지 |\n|---|---|---|\n| 쇠고기 | 차돌된장찌개, 물냉면 | 적혀 있지 않음 |\n| 돼지고기 | 삼겹살, 돼지갈비 | 국내산 |\n| 쌀 | 공기밥 | 국내산 |\n| 배추김치의 배추·고춧가루 | 배추김치를 반찬으로 내면 표시 대상 | 배추 적혀 있지 않음, 고춧가루 적혀 있지 않음 |\n\n빠진 원산지 2개: 쇠고기, 배추김치(배추·고춧가루, 배추김치를 낼 때). 표시판에 적어 주세요. 나라 이름은 이 도구가 정하지 않습니다.\n들어가는 메뉴는 메뉴 이름, 사장님 재료 메모, 800선 설명에서 찾았습니다. 가게 조리법과 다르면 재료 메모를 고쳐 주세요.\n\n4. 고기 가격 표시 점검 (살펴볼 것)\n| 메뉴 | 적힌 줄 | 살펴볼 것 |\n|---|---|---|\n| 삼겹살 | 삼겹살 200g 15,000 | 중량은 적혀 있으나 100g당 가격이 없음 |\n| 돼지갈비 | 돼지갈비 16,000 (2인분 이상) | 100g당 가격과 중량이 적혀 있지 않음 |\n\n고기를 무게로 파는 메뉴로 보이는 줄입니다. 식육은 100g당 가격으로 적고, 1인분 가격도 적으려면 1인분 중량을 함께 적습니다 (예: 불고기 100g 5,000원(1인분 200g 10,000원)). 그릇으로 파는 메뉴라 대상이 아니면 넘어가도 됩니다.\n고기 가격 표시: 식품위생법 시행규칙 별표 17 제7호 터목(식육은 100그램당 가격, 1인분 가격도 적으면 1인분 중량을 함께. 찾기 쉬운 생활법령정보 '음식점 운영')\n\n5. 알레르기 유발물질 (법정 19종 가운데 들어갈 수 있는 것)\n| 메뉴 | 들어갈 수 있는 것(근거) | 사장님이 없다고 적은 것 |\n|---|---|---|\n| 삼겹살 | 대두(800선), 돼지고기(메뉴 이름) | - |\n| 돼지갈비 | 돼지고기(메뉴 이름) | - |\n| 차돌된장찌개 | 대두(메뉴 이름), 쇠고기(메뉴 이름) | - |\n| 물냉면 | 메밀(800선), 쇠고기(사장님) | - |\n| 공기밥 | 찾은 것 없음 | - |\n\n(메뉴 이름)·(800선)은 일반 조리법으로 짐작한 것입니다. 가게 조리법과 다르면 재료 메모에 '땅콩 없음'처럼 적어 주세요. 간장·고추장·된장에는 밀이 들어가는 경우가 많고, 아황산류는 글로 알 수 없습니다.\n알레르기 유발물질: 식품 등의 표시·광고에 관한 법률 시행규칙 별표 2의 19종\n\n6. 손님 질문에 답할 정보\n\n비어 있는 것: 영업시간·쉬는 날, 표에 없는 메뉴의 재료 메모(돼지갈비), 가게 안내(주문 방법, 결제, 주차 등)\n태블릿은 이 글에 적힌 것만 손님에게 답합니다. 적혀 있지 않은 것은 '직원에게 물어봐 주세요'로 답합니다.\n\n원산지 표시 대상: 농수산물의 원산지 표시 등에 관한 법률 시행령 제3조제5항(2026-10-22 시행본)\n기준: 한식진흥원 「한식메뉴 외국어표기 길라잡이 800선」 (공공데이터포털 15129784, 2023-06-01 판, 요리 800개).",
   "staff": "",
   "data": null
  },
  {
   "id": "menu",
   "label": "외국어 메뉴판",
   "icon": "languages",
   "run": "0922#m1",
   "about": "메뉴판 글이나 사진을 넣으면 800선 표기에 맞춰 고치고, 잘못된 영어 이름은 어디가 틀렸는지 함께 알려 줍니다.",
   "guest": "1. 영어 메뉴판\nKimchi Stew (Kimchijjigae) · 9,000 won\nBeef Bone Soup (Gomtang) · 12,000 won\nBeef Tartare (Yukhoe) · 30,000 won\nHot Stone Pot Bibimbap (Dolsotbibimbap) · 9,000 won\nSeafood and Green Onion Pancake (Haemulpajeon) · 16,000 won\n*Rose Tteokbokki (Rose Tteokbokki) · 8,000 won\n\n앞에 *가 붙은 줄은 공식 표에 없어 AI가 옮긴 표기입니다. 메뉴판에 쓰기 전에 확인해 주세요.\n\n2. 고친 메뉴\n곰탕: Bear Soup → Beef Bone Soup\n무엇이 문제인가: 'Bear Soup'은 곰(동물)으로 끓인 국으로 읽힙니다.\n어떤 음식인가: 소고기와 사골, 도가니 등을 솥에 넣고 오랜 시간 푹 고아 만든 음식이다. 대표적인 슬로푸드이며 단백질과 칼슘이 풍부해 산모와 노약자에게 좋은 음식이다.\n손님용 설명: A thick soup made of beef, shank bones, and knucklebones gently simmered for hours. Rich in protein and calcium, gomtang (beef bone soup) is a great restorative food for postpartum mothers and elderly patients.\n육회: Six Times → Beef Tartare\n무엇이 문제인가: 'Six Times'는 '여섯 번'이라는 뜻으로, 육회(Yukhoe)가 아니라 횟수로 읽힙니다.\n어떤 음식인가: 소의 살코기를 가늘게 썰어 간장이나 고추장을 넣고 다진 마늘, 참기름, 설탕으로 버무린 다음 채 썬 배와 함께 먹는 날 음식이다. 계란노른자를 곁들여 섞어 먹기도 한다.\n손님용 설명: Thinly-sliced lean cut of raw beef seasoned with soy sauce or gochujang, sesame oil, and sugar and mixed with julienned Asian pear. It is sometimes topped with an egg yolk.\n해물파전: Seafood Pancake → Seafood and Green Onion Pancake\n무엇이 문제인가: 뜻은 통하지만 표의 공식 표기와 다릅니다. 파가 들어간 것이 드러나지 않습니다.\n어떤 음식인가: 밀가루 반죽에 길쭉길쭉하게 썬 쪽파와 오징어, 새우, 조갯살, 굴 등을 넣어 부친 음식이다. 초간장을 곁들여 찍어 먹는다.\n손님용 설명: Julienned, tender young green onion stems folded into a flour batter with squid, clam meat, and oysters and pan-fried. Served with a soy vinaigrette dipping sauce.\n3. 새로 적은 메뉴의 손님용 설명\nHot Stone Pot Bibimbap: Bibimbap served in a sizzling hot stone pot. The crispy rice at the bottom, mixed with various toppings and gochujang, remains piping hot until the end of the meal.\n한국어 설명: 뜨거운 돌솥에 밥을 담고 갖은 나물과 고기볶음을 얹은 뒤 고추장에 비벼 먹는 음식이다. 돌솥의 열기로 밥을 다 먹을 때까지 온도가 따뜻하게 유지된다.\n4. 기준\n\n기준: 한식진흥원 「한식메뉴 외국어표기 길라잡이 800선」 (공공데이터포털 15129784, 2023-06-01 판, 요리 800개).",
   "staff": "",
   "data": null
  },
  {
   "id": "review",
   "label": "외국어 리뷰 답글",
   "icon": "message",
   "run": "0910#v1",
   "about": "외국어 리뷰를 한국어로 요약하고, 사장님 메모에 적힌 조치만 넣어 리뷰를 쓴 언어로 답글 초안을 씁니다. 올리는 일은 사장님이 합니다.",
   "guest": "(데모 가게 정보로 답합니다)\n\n리뷰 요약(한국어)\n\n좋았던 점: 불고기가 아주 맛있었다.\n아쉬운 점: 김치찌개가 너무 짰고, 테이블을 기다리는 데 30분이 걸렸다.\n\n답글 초안(영어)\nThank you so much for your kind words about our Bulgogi! We're sorry that the Kimchi Stew was too salty and that you had to wait 30 minutes for a table. We have slightly reduced the saltiness of the Kimchi Stew. On weekend lunch, we also take reservations by phone. We hope to welcome you again soon.\n\n답글 뜻(한국어)\n불고기를 좋게 말씀해 주셔서 감사합니다. 김치찌개가 너무 짰고 테이블을 30분 기다리신 점 죄송합니다. 김치찌개 간을 조금 줄였습니다. 주말 점심에는 전화 예약을 받습니다. 다시 뵙기를 바랍니다.\n\n사장님 확인: 없음\n\n답글은 사장님이 리뷰 사이트에 직접 올려 주세요. 이 도우미는 글을 올리지 않습니다.",
   "staff": "",
   "data": null
  },
  {
   "id": "notice",
   "label": "임시 공지",
   "icon": "megaphone",
   "run": "0910#g2",
   "about": "품절이나 영업시간 같은 공지를 다섯 개 언어로 옮깁니다. 메뉴 이름은 800선 표기를 씁니다.",
   "guest": "(데모 가게 정보로 답합니다)\n\n한국어: 오늘 해물파전은 재료가 떨어져 주문할 수 없습니다. 저녁 영업은 17:30부터입니다.\nEnglish: Today, the Seafood and Green Onion Pancake (해물파전) is sold out and cannot be ordered. Dinner service starts at 17:30.\n日本語: 本日、海鮮とねぎのチヂミ（해물파전）は材料がなくなり、ご注文いただけません。夕方の営業は17:30からです。\n简体中文: 今天海鲜葱煎饼（해물파전）食材已用完，无法点单。晚间营业从17:30开始。\n繁體中文: 今天海鮮蔥煎餅（해물파전）食材已用完，無法點餐。晚間營業從17:30開始。\n\n태블릿 첫 화면이나 가게 문에 붙여 쓰세요.",
   "staff": "",
   "data": null
  },
  {
   "id": "regulars",
   "label": "단골 소식",
   "icon": "users",
   "run": "0922#n1",
   "about": "새 메뉴나 휴무 소식을 단골마다 그 사람의 언어로, 피하는 재료까지 살펴 씁니다. 보내는 일은 사장님이 합니다.",
   "guest": "(데모 가게 정보로 답합니다)\n\n아이샤 (영어): Hello Aisha! From December 20, we are adding a new dish, *Rose Tteokbokki (로제떡볶이). It contains pork sausage, so we don't recommend it for you. Our Seafood and Green Onion Pancake (해물파전) is still available, and the shop notes list squid and shrimp but no pork. This Monday we will be open as usual. 사장님 확인: 로제떡볶이는 돼지고기 소시지가 들어가서 권하지 않았습니다. 해물파전은 가게 글에 돼지고기가 없지만 교차 오염은 알 수 없어, 아이샤 님께 직원에게 확인하시라고 안내하는 문장은 넣지 않았습니다. 필요하면 추가해 주세요.\n유키 (일본어): ユキさん、こんにちは！12月20日から新メニュー*ロゼトッポッキ (로제떡볶이)が登場します。辛さは控えめ（店の記載：少し辛い）です。もっと辛いものがお好みなら、テナガダコ炒め (낙지볶음)は辛い味付けの料理です（一般的な作り方での情報で、お店により異なる場合があります）。今週の月曜日は休まず営業します。 사장님 확인: 유키 님이 피하는 재료는 없어서 제한 없이 권했습니다. 로제떡볶이는 우유와 돼지고기 소시지가 들어가는데 일본어 초안에는 넣지 않았습니다. 필요하면 추가해 주세요.\n\n사장님 확인: 지금 가게 정보는 데모 가게입니다. 데모 가게는 \"매주 월요일 쉼\"으로 적혀 있어 \"이번 주 월요일은 문을 연다\"는 소식과 어긋납니다. 실제 가게 정보 글을 넣고 다시 확인해 주세요. 로제떡볶이는 800선에 없는 메뉴라 일본어·영어 이름에 * 를 붙였습니다.\n\n보내기는 사장님이 카카오톡 채널이나 문자로 직접 해 주세요. 이 도우미는 메시지를 보내지 않습니다.",
   "staff": "",
   "data": null
  },
  {
   "id": "own_diet",
   "label": "다른 가게 정보로 묻기",
   "icon": "store",
   "run": "0922#h3-5",
   "about": "다른 가게(골목 고깃집)의 가게 정보를 함께 넣은 경우입니다. 시연용 가게가 아니라 넣은 정보로 답합니다.",
   "guest": "不能点的菜(含有您要避开的食材)\n\n烤五花肉 (삼겹살):含猪肉(根据菜名)\n돼지갈비:含猪肉(根据菜名)\n大酱汤 (된장찌개):含海鲜(蛤蜊),这是店家写的;店家写明没有肉,但您对虾过敏,需要向店员确认\n冷面 (물냉면):含牛肉(牛肉高汤,店家所写)\n\n需要店员确认的菜: 无\n\n在店家文字和一般做法中没有找到您要避开的食材的菜:\n\n米饭 (공기밥) · 1,000韩元 这不代表可以放心食用,点餐前请务必向店员确认。\n\n请注意:\n\n素食:鱼干、牛骨高汤以及泡菜中的腌鱼酱,店家信息里没有写,无法得知,请向店员确认。\n过敏:只查了法定19种致敏物质。酱油、辣酱、大酱中常含有小麦和大豆。是否使用同一油或炊具(交叉污染)无法确定,请向店员确认。",
   "staff": "STAFF 직원용: 락토오보 채식 + 새우 알레르기 손님이 먹을 메뉴를 물음. 공기밥만 걸리는 재료 없음. 된장찌개 바지락 외 새우 포함 여부, 육수·김치 젓갈 성분, 교차 오염을 확인해 줄 것.",
   "data": null
  },
  {
   "id": "own_unit",
   "label": "주문 단위·먹는 법",
   "icon": "store",
   "run": "0910#u1",
   "about": "가게 정보의 '2인분 이상', '고기는 2인분부터' 같은 안내를 찾아 손님의 언어로 답합니다.",
   "guest": "2人でいらっしゃる場合、*豚カルビ (돼지갈비) は「2人前以上」でのご注文です。お店の案内では「お肉は2人前からご注文いただけます」とあります。2人で1人前だけの注文については、スタッフにご確認ください。1人1メニューのお願いもあります。\n\nサムギョプサル (삼겹살) の食べ方：豚の腹部の肉は赤身と脂身が交互に3層になっているため、柔らかく味も良い。そのまま焼いて、塩や合わせ味噌をつけて食べたり、野菜で包んで食べる。",
   "staff": "STAFF 직원용: 2명이 돼지갈비 1인분만 주문 가능한지 물음(가게 안내: 고기 2인분부터, 돼지갈비 2인분 이상). 가능 여부를 직원이 확인해 줄 것. 삼겹살 먹는 법은 800선 설명대로 답함.",
   "data": null
  }
 ]
};
