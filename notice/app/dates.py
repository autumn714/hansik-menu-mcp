"""글 속 날짜를 읽어 요일·기간 일수·공휴일을 달력으로 검산한다.

실행할 때의 시각, 난수, 바깥 호출을 쓰지 않는다. 같은 글이면 늘 같은 결과가 나온다.
결과에는 코드가 만든 값(정규화한 날짜, 요일 한 글자, 숫자, 표의 공휴일 이름)만 담는다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta

from .holidays import HOLIDAYS, TABLE_BASIS, TABLE_YEARS, holiday_label, in_table, is_business_day

WEEK = "월화수목금토일"  # date.weekday(): 0 = 월요일
BASE_YEARS = (2026, 2027)  # 글에 연도가 하나도 없을 때 견주어 보는 해
MAX_TEXT = 20000
MAX_DATES = 60
MAX_RANGES = 30

_Y = r"(?:19|20)\d{2}"
P_FULL_KOR = re.compile(rf"(?<!\d)(?P<y>{_Y})\s*년(?:도)?\s*(?P<m>\d{{1,2}})\s*월\s*(?P<d>\d{{1,2}})\s*일")
P_FULL_NUM = re.compile(
    rf"(?<![\d.\-/])(?P<y>{_Y})\s*(?P<sep>[.\-/])\s*(?P<m>\d{{1,2}})\s*(?P=sep)\s*(?P<d>\d{{1,2}})(?!\d)(?:\s*\.)?"
)
P_YY_NUM = re.compile(
    r"(?<![\d.\-/])'?(?P<y>\d{2})\s*\.\s*(?P<m>\d{1,2})\s*\.\s*(?P<d>\d{1,2})(?!\d)(?:\s*\.)?"
)
P_MD_KOR = re.compile(r"(?<!\d)(?P<m>\d{1,2})\s*월\s*(?P<d>\d{1,2})\s*일")
P_MD_NUM = re.compile(r"(?<![\d.\-/])(?P<m>\d{1,2})\s*[./]\s*(?P<d>\d{1,2})(?!\d)(?:\s*\.)?")
P_D_ONLY = re.compile(r"(?<!\d)(?P<d>\d{1,2})(?!\d)(?P<suf>\s*일|\s*\.)?")

P_WD_PAREN = re.compile(
    r"[ \t ]{0,2}[(（\[][ \t]*(?P<wd>[월화수목금토일])(?:요일)?[ \t]*(?:[)）\]]|(?=,[ \t]*(?:\d|오전|오후)))"
)
P_WD_BARE = re.compile(r"[ \t ]{0,2}(?P<wd>[월화수목금토일])요일")

_TIME = r"(?:(?:오전|오후|낮|밤|저녁|아침)[ \t]*)?\d{1,2}[ \t]*(?::[ \t]*\d{2}|시(?:[ \t]*\d{1,2}[ \t]*분|[ \t]*반)?)"
P_RANGE_SEP = re.compile(rf"[ \t ]*(?:{_TIME})?[ \t ]*(?:[~∼～〜\-–—―]|부터)[ \t ]*")
P_AFTER_END = re.compile(rf"[ \t ,]*(?:{_TIME})?[ \t ]*(?:까지)?[ \t ,:]*")
P_DAYS_PAREN = re.compile(r"[(（\[][ \t]*(?:총[ \t]*)?(?P<n>\d{1,3})[ \t]*일[ \t]*간?[ \t]*[)）\]]")
P_DAYS_GAN = re.compile(r"(?:총[ \t]*)?(?P<n>\d{1,3})[ \t]*일[ \t]*간")
P_DAYS_TOTAL = re.compile(r"총[ \t]*(?P<n>\d{1,3})[ \t]*일(?!\d)")
P_WEEKS = re.compile(r"[(（\[]?[ \t]*(?:총[ \t]*)?(?P<n>\d{1,2})[ \t]*주[ \t]*간[ \t]*[)）\]]?")
P_NIGHTS = re.compile(r"[(（\[]?[ \t]*(?P<n>\d{1,2})[ \t]*박[ \t]*(?P<d>\d{1,2})[ \t]*일[ \t]*[)）\]]?")


@dataclass
class Tok:
    start: int
    end: int
    kind: str  # full | md | d
    y: int | None
    m: int | None
    d: int
    wd: str | None = None
    value: date | None = None
    invalid: bool = False
    assumed: bool = False  # 연도(또는 달)를 앞뒤 날짜에서 가져옴
    range_start: "Tok | None" = None  # 이 날짜가 기간의 끝이면 그 시작


@dataclass
class Rng:
    a: Tok
    b: Tok
    written_days: int | None = None
    written_nights: int | None = None


def _attach_weekday(text: str, tok: Tok) -> None:
    for pat in (P_WD_PAREN, P_WD_BARE):
        m = pat.match(text, tok.end)
        if m:
            tok.wd = m.group("wd")
            tok.end = m.end()
            return


def _match_date(text: str, pos: int, *, range_end: bool, allow_day_only: bool = False) -> Tok | None:
    """pos 에서 시작하는 날짜 하나를 읽는다. 못 읽으면 None."""
    m = P_FULL_KOR.match(text, pos) or P_FULL_NUM.match(text, pos)
    if m:
        tok = Tok(pos, m.end(), "full", int(m.group("y")), int(m.group("m")), int(m.group("d")))
        _attach_weekday(text, tok)
        return tok
    m = P_YY_NUM.match(text, pos)
    if m and 20 <= int(m.group("y")) <= 39:
        tok = Tok(pos, m.end(), "full", 2000 + int(m.group("y")), int(m.group("m")), int(m.group("d")))
        _attach_weekday(text, tok)
        if tok.wd or range_end:
            return tok
    m = P_MD_KOR.match(text, pos)
    if m:
        tok = Tok(pos, m.end(), "md", None, int(m.group("m")), int(m.group("d")))
        _attach_weekday(text, tok)
        return tok
    m = P_MD_NUM.match(text, pos)
    if m and 1 <= int(m.group("m")) <= 12 and 1 <= int(m.group("d")) <= 31:
        tok = Tok(pos, m.end(), "md", None, int(m.group("m")), int(m.group("d")))
        _attach_weekday(text, tok)
        if tok.wd or range_end:
            return tok
    if allow_day_only:
        m = P_D_ONLY.match(text, pos)
        if m and 1 <= int(m.group("d")) <= 31:
            tok = Tok(pos, m.end(), "d", None, None, int(m.group("d")))
            had_suffix = m.group("suf") is not None
            _attach_weekday(text, tok)
            nxt = text[tok.end : tok.end + 1]
            blocked = nxt.isdigit() or nxt in (":", "시", "분", "명", "개", "회", "차", "호", "층", "번")
            if (tok.wd or had_suffix) and not blocked:
                return tok
    return None


def _read_days_note(text: str, pos: int, rng: Rng) -> None:
    m0 = P_AFTER_END.match(text, pos)
    p = m0.end() if m0 else pos
    m = P_NIGHTS.match(text, p)
    if m:
        rng.written_nights = int(m.group("n"))
        rng.written_days = int(m.group("d"))
        return
    for pat in (P_DAYS_PAREN, P_DAYS_GAN, P_DAYS_TOTAL):
        m = pat.match(text, p)
        if m:
            rng.written_days = int(m.group("n"))
            return
    m = P_WEEKS.match(text, p)
    if m:
        rng.written_days = int(m.group("n")) * 7


def scan(text: str) -> tuple[list[Tok], list[Rng]]:
    toks: list[Tok] = []
    rngs: list[Rng] = []
    pos, n = 0, len(text)
    while pos < n:
        ch = text[pos]
        if not (ch.isdigit() or ch == "'"):
            pos += 1
            continue
        tok = _match_date(text, pos, range_end=False)
        if tok is None:
            # 숫자 덩어리 하나를 통째로 건너뛴다 (가운데에서 다시 맞추지 않게)
            pos += 1
            while pos < n and text[pos].isdigit():
                pos += 1
            continue
        toks.append(tok)
        pos = tok.end
        sep = P_RANGE_SEP.match(text, pos)
        if sep and sep.end() > pos and sep.group(0).strip():
            tail = _match_date(text, sep.end(), range_end=True, allow_day_only=True)
            if tail is not None:
                tail.range_start = tok
                toks.append(tail)
                rng = Rng(tok, tail)
                _read_days_note(text, tail.end, rng)
                rngs.append(rng)
                pos = tail.end
    return toks, rngs


def _safe_date(y: int, m: int, d: int) -> date | None:
    try:
        return date(y, m, d)
    except ValueError:
        return None


def _resolve(toks: list[Tok]) -> tuple[int | None, bool]:
    """연도를 채운다. (글에 연도가 없어 고른 해, 연도 없음 여부) 를 돌려준다."""
    has_year = any(t.kind == "full" for t in toks)
    picked: int | None = None
    if not has_year and toks:
        best, best_hits = None, 0
        for y in BASE_YEARS:
            hits = 0
            for t in toks:
                if t.kind == "md" and t.wd:
                    v = _safe_date(y, t.m or 0, t.d)
                    if v and WEEK[v.weekday()] == t.wd:
                        hits += 1
            if hits > best_hits:
                best, best_hits = y, hits
        picked = best

    first_full = next((t for t in toks if t.kind == "full"), None)
    prev: Tok | None = None
    for t in toks:
        if t.kind == "full":
            y, m = t.y, t.m
        elif t.kind == "md":
            m = t.m
            t.assumed = True
            a = t.range_start
            if a is not None and a.value is not None:
                y = a.value.year
                if a.value.month >= 10 and (m or 0) <= 3:
                    y += 1
            elif prev is not None and prev.value is not None:
                y = prev.value.year
                if prev.value.month >= 10 and (m or 0) <= 3 and (m, t.d) < (prev.value.month, prev.value.day):
                    y += 1
            elif first_full is not None:
                y = first_full.y
            else:
                y = picked
        else:  # 날만 적힌 기간 끝
            t.assumed = True
            a = t.range_start
            if a is None or a.value is None:
                y, m = None, None
            else:
                y, m = a.value.year, a.value.month
                if t.d <= a.value.day:
                    m += 1
                    if m == 13:
                        y, m = y + 1, 1
        if y is None or m is None:
            t.value = None
        else:
            t.value = _safe_date(y, m, t.d)
            if t.value is None:
                t.invalid = True
                t.y, t.m = y, m
        if t.value is not None:
            prev = t
    return picked, (not has_year)


def _fmt(d: date) -> str:
    return d.isoformat()


def _holiday_cell(d: date) -> str:
    label = holiday_label(d)
    if label:
        return label
    if d.weekday() == 5:
        return "토요일"
    if d.weekday() == 6:
        return "일요일"
    if not in_table(d):
        return "표 범위 밖"
    return "-"


def check_dates_report(text: str) -> str:
    """날짜 검산 결과를 글로 만든다."""
    if not isinstance(text, str) or not text.strip():
        return "[날짜 검산]\n글이 비어 있습니다. 검산할 공고문이나 안내문을 넣어 주세요."
    truncated = len(text) > MAX_TEXT
    if truncated:
        text = text[:MAX_TEXT]

    toks, rngs = scan(text)
    if not toks:
        return (
            "[날짜 검산]\n읽은 날짜 0개.\n"
            "읽는 꼴: 2027. 1. 15.(금) / 2027-01-15 / 2027년 1월 15일 / 1월 15일 / 1. 15.(금) / 1/15(금)."
        )
    picked, no_year = _resolve(toks)

    shown = toks[:MAX_DATES]
    index = {id(t): i + 1 for i, t in enumerate(toks)}
    wrong_wd = bad_date = 0
    rows: list[str] = []
    unresolved: list[str] = []
    for i, t in enumerate(shown, start=1):
        if t.invalid:
            bad_date += 1
            rows.append(f"| {i} | {t.y}년 {t.m}월 {t.d}일 | {t.wd or '-'} | - | 달력에 없는 날짜 | - |")
            continue
        if t.value is None:
            if t.m is not None:
                parts = []
                for y in BASE_YEARS:
                    v = _safe_date(y, t.m, t.d)
                    if v:
                        parts.append(f"{y}년이면 {WEEK[v.weekday()]}요일")
                unresolved.append(f"- {i}번: {t.m}월 {t.d}일 (" + ", ".join(parts) + ")")
                rows.append(f"| {i} | {t.m}월 {t.d}일 | {t.wd or '-'} | - | 연도를 알 수 없음 | - |")
            else:
                rows.append(f"| {i} | {t.d}일 | {t.wd or '-'} | - | 읽지 못함 | - |")
            continue
        real = WEEK[t.value.weekday()]
        if t.wd is None:
            verdict = "요일 표기 없음"
        elif t.wd == real:
            verdict = "맞음"
        else:
            verdict = f"다름 (달력은 {real}요일)"
            wrong_wd += 1
        rows.append(f"| {i} | {_fmt(t.value)} | {t.wd or '-'} | {real} | {verdict} | {_holiday_cell(t.value)} |")

    wrong_rng = 0
    rrows: list[str] = []
    for j, r in enumerate(rngs[:MAX_RANGES], start=1):
        a, b = r.a.value, r.b.value
        ia, ib = index[id(r.a)], index[id(r.b)]
        if a is None or b is None:
            rrows.append(f"| {j} | {ia}번 ~ {ib}번 | - | - | - | 날짜를 읽지 못해 계산하지 않음 |")
            continue
        if b < a:
            wrong_rng += 1
            rrows.append(f"| {j} | {_fmt(a)} ~ {_fmt(b)} | {_w(r)} | - | - | 끝 날짜가 시작 날짜보다 앞섬 |")
            continue
        days = (b - a).days + 1
        if in_table(a) and in_table(b):
            biz = sum(1 for k in range(days) if is_business_day(a + timedelta(days=k)))
            biz_cell = f"{biz}일"
        else:
            biz, biz_cell = None, "표 범위 밖"
        if r.written_days is None:
            verdict = "일수 표기 없음"
        elif r.written_days == days and (r.written_nights is None or r.written_nights == days - 1):
            verdict = "맞음"
        elif r.written_nights is None and biz is not None and r.written_days == biz:
            verdict = "평일 수와 같음"
        else:
            verdict = f"다름 (달력은 {days}일)"
            wrong_rng += 1
        rrows.append(f"| {j} | {_fmt(a)} ~ {_fmt(b)} | {_w(r)} | {days}일 | {biz_cell} | {verdict} |")

    out: list[str] = []
    out.append("[날짜 검산]")
    out.append(
        f"읽은 날짜 {len(toks)}개 · 요일이 다른 곳 {wrong_wd}개 · 달력에 없는 날짜 {bad_date}개 · "
        f"일수가 다른 기간 {wrong_rng}개"
    )
    out.append("")
    out.append("| 번호 | 날짜 | 적힌 요일 | 달력 요일 | 결과 | 휴일 |")
    out.append("|---|---|---|---|---|---|")
    out.extend(rows)
    if rrows:
        out.append("")
        out.append("| 번호 | 기간 | 적힌 일수 | 달력 일수 | 평일 수 | 결과 |")
        out.append("|---|---|---|---|---|---|")
        out.extend(rrows)
    notes: list[str] = []
    if no_year and picked is not None:
        notes.append(
            f"글에 연도가 없어 요일이 가장 많이 맞는 {picked}년으로 계산했습니다. "
            "다른 해의 글이면 연도를 적어 다시 넣어 주세요."
        )
    if unresolved:
        notes.append("연도를 알 수 없는 날짜:")
        notes.extend(unresolved)
    if any(t.assumed and t.value is not None for t in shown) and not (no_year and picked is not None):
        notes.append("연도가 생략된 날짜는 바로 앞에 나온 날짜의 연도로 계산했습니다.")
    if len(toks) > MAX_DATES:
        notes.append(f"날짜가 많아 앞의 {MAX_DATES}개만 표에 실었습니다.")
    if truncated:
        notes.append(f"글이 길어 앞의 {MAX_TEXT}자만 읽었습니다.")
    if notes:
        out.append("")
        out.extend(notes)
    out.append("")
    out.append(
        "번호는 글에 나온 순서입니다. 기간의 일수는 시작일과 끝 날을 모두 셉니다. "
        "평일 수는 토·일요일과 공휴일을 뺀 날입니다."
    )
    out.append(
        f"공휴일 기준: 관공서의 공휴일에 관한 규정, {TABLE_YEARS[0]}~{TABLE_YEARS[-1]}년 "
        f"(기준일 {TABLE_BASIS}, 등록 {len(HOLIDAYS)}일)."
    )
    return "\n".join(out)


def _w(r: Rng) -> str:
    if r.written_days is None:
        return "-"
    if r.written_nights is not None:
        return f"{r.written_nights}박 {r.written_days}일"
    return f"{r.written_days}일"
