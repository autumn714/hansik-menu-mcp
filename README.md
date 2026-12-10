# 메뉴판 표기 대조 · 공고문 검산 MCP 서버

Be My Agent 빌더에 올려 쓰는 MCP 서버 두 개가 들어 있다. 둘 다 판정을 코드와 저장소 안의 표로만 하고, 바깥으로 나가는 호출이 없다. 같은 글을 넣으면 늘 같은 결과가 나온다.

| 서버 | 폴더 | 하는 일 |
|---|---|---|
| hansik-menu | `menu/` | 한글 메뉴 이름을 한식진흥원 표와 맞대어 로마자·영어·일본어·중국어 표기를 찾고, 메뉴판에 적힌 외국어 표기가 표와 같은지 견준다 |
| notice-check | `notice/` | 공고문·안내문의 날짜와 요일, 기간 일수, 공휴일, 바뀐 기관·지역 이름을 검산한다 |

## hansik-menu

도구는 `check_menu(text)` 하나다.

- 넣는 글: 한 줄에 메뉴 하나. 이름 뒤에 외국어 표기와 가격을 함께 적어도 된다. 예) `곰탕 Bear Soup 12,000`
- 돌려주는 글: 메뉴마다 표의 한글 이름, 로마자·영어·일본어·중국어 간체·번체 표기, 적힌 외국어 표기가 표와 같은지, 가격.
- 표에 없는 이름은 `표에 없음`으로 적는다. 번역을 새로 만들지 않는다. 이름의 일부만 표에 있으면 참고 표에 따로 싣는다.
- 결과에는 표의 값, 순번, 정수 가격, 정해 둔 낱말만 나간다. 넣은 글을 되돌려 주지 않는다.

### 표의 출처

- 한식진흥원 「한식메뉴 외국어표기 길라잡이 800선」, 공공데이터포털 자료 번호 15129784, 2023-06-01 판, 이용허락범위 제한 없음.
- 받은 XLSX 를 `menu/tools/build_table.py` 로 `menu/app/data/hansik800.json` 으로 바꿨다. 요리 800개의 이름 칸 여섯 개(한글, 로마자, 영어, 일본어, 중국어 간체, 중국어 번체)와 분류만 실었다.
- 값은 원문 그대로다. 앞뒤 공백과 특수 공백만 정리했다. 원문 영어 표기에 낱말이 붙어 있는 줄도 고치지 않았고, 그런 줄은 결과에 따로 알린다.

## notice-check

도구는 `check_notice(text)`, `check_dates(text)`, `check_names(text)` 세 개다.

- 날짜: 글에 적힌 날짜의 요일이 달력과 맞는지, `~` 로 이은 기간의 일수가 맞는지, 토·일요일이나 공휴일에 걸리는지.
- 이름: 2023년 이후 이름이 바뀌거나 나뉜 중앙행정기관과 시도·시군구의 옛 이름이 글에 있는지.
- 공휴일 표(`notice/app/holidays.py`)와 이름 표(`notice/app/names_table.py`)는 저장소 안에 있다.

## 실행

```
docker build -f Dockerfile.menu -t hansik-menu .
docker run --rm -p 8000:8000 hansik-menu

docker build -f Dockerfile.notice -t notice-check .
docker run --rm -p 8000:8000 notice-check
```

- 전송: Streamable HTTP(상태 없음, JSON 응답), 경로 `/mcp`, 포트 8000. 상태 확인은 `GET /health`.
- 환경 변수와 비밀값이 없어도 뜬다. 컨테이너는 루트가 아닌 사용자(10001)로 돈다.
- 잘못된 요청에 대한 오류 글은 고정 문장으로 바꿔 내보낸다(`app/guard.py`). 요청에 든 값이 오류 글에 실려 되돌아가지 않게 하려는 것이다.

## 시험

```
cd menu   && python -m tests.test_menu
cd notice && python -m tests.test_dates && python -m tests.test_names
```

`mcp` 패키지 없이 표준 라이브러리만으로 돈다.
