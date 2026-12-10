"""글 속 옛 이름(정부 기관, 시도·시군구)을 표와 맞대어 찾는다.

결과에는 표에 있는 글자(옛 이름, 지금 이름, 바뀐 날, 근거)와 코드가 센 숫자만 담는다.
글에서 읽은 낱말은 결과에 싣지 않는다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

from .names_table import AGENCY_RULES, REGION_RULES, TABLE_BASIS, Rule

MAX_TEXT = 20000
MAX_ROWS = 40
_HANGUL = "가-힣"
_JOSA = set("은는이가을를의에와과도로만께랑")
_TAIL_WORDS = (
    "장관", "차관", "청장", "처장", "위원장", "고시", "훈령", "예규", "공고", "소속", "소관", "산하",
    "에서", "에게", "으로", "이나", "까지", "부터", "보다", "처럼", "이라", "라는", "측", "등",
)
P_YEAR = re.compile(r"(?<!\d)((?:19|20)\d{2})(?:\s*년|\s*[.\-/]\s*(\d{1,2})\s*[.\-/]\s*(\d{1,2}))?")
P_YMD_KOR = re.compile(r"(?<!\d)((?:19|20)\d{2})\s*년\s*(\d{1,2})\s*월(?:\s*(\d{1,2})\s*일)?")


@dataclass
class Hit:
    pos: int
    line: int
    rule: Rule
    verdict: str


def _right_ok(text: str, end: int) -> bool:
    """이름 바로 뒤가 낱말 경계인지 본다."""
    if end >= len(text):
        return True
    ch = text[end]
    if not ("가" <= ch <= "힣"):
        return True
    for w in _TAIL_WORDS:
        if text.startswith(w, end):
            return True
    if ch == "장":  # 통계청장, 특허청장 같은 직함
        nxt = text[end + 1 : end + 2]
        return nxt == "" or not ("가" <= nxt <= "힣") or nxt in _JOSA
    if ch == "령":  # 환경부령
        nxt = text[end + 1 : end + 2]
        return nxt == "" or not ("가" <= nxt <= "힣") or nxt in _JOSA
    return ch in _JOSA


def _past_note(text: str, start: int, end: int, changed: date) -> str | None:
    """이름 가까이에 바뀐 날보다 앞선 연도·날짜가 있으면 알려 준다."""
    line_start = text.rfind("\n", 0, start) + 1
    line_end = text.find("\n", end)
    if line_end == -1:
        line_end = len(text)
    lo, hi = max(line_start, start - 30), min(line_end, end + 15)
    window = text[lo:hi]
    best: tuple[int, date | None, int] | None = None  # (거리, 날짜, 연도)
    for m in P_YMD_KOR.finditer(window):
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3) or 1)
        try:
            dt = date(y, mo, d)
        except ValueError:
            continue
        dist = min(abs(lo + m.start() - start), abs(lo + m.end() - end))
        if best is None or dist < best[0]:
            best = (dist, dt, y)
    for m in P_YEAR.finditer(window):
        y = int(m.group(1))
        dt = None
        if m.group(2) and m.group(3):
            try:
                dt = date(y, int(m.group(2)), int(m.group(3)))
            except ValueError:
                dt = None
        dist = min(abs(lo + m.start() - start), abs(lo + m.end() - end))
        if best is None or dist < best[0] or (dist == best[0] and best[1] is None and dt is not None):
            best = (dist, dt, y)
    if best is None:
        return None
    _, dt, y = best
    if dt is not None:
        return "past" if dt < changed else None
    if y < changed.year:
        return "past"
    if y == changed.year:
        return "same-year"
    return None


def find_names(text: str) -> list[Hit]:
    hits: list[Hit] = []
    taken: list[tuple[int, int]] = []

    def overlaps(a: int, b: int) -> bool:
        return any(not (b <= s or a >= e) for s, e in taken)

    # 지역(주소 꼴)을 먼저 본다. 더 긴 표현이 먼저 잡히게 표 순서대로.
    for rule in REGION_RULES:
        for m in rule.pattern.finditer(text):
            a, b = m.start(), m.end()
            if overlaps(a, b):
                continue
            taken.append((a, b))
            hits.append(Hit(a, 0, rule, rule.verdict))
    for rule in AGENCY_RULES:
        for m in rule.pattern.finditer(text):
            a, b = m.start(), m.end()
            if overlaps(a, b) or not _right_ok(text, b):
                continue
            taken.append((a, b))
            verdict = rule.verdict
            note = _past_note(text, a, b, rule.changed)
            if note == "past":
                verdict = "과거 서술로 보임"
            elif note == "same-year" and verdict == "바꿈":
                verdict = "확인 필요"
            hits.append(Hit(a, 0, rule, verdict))
    hits.sort(key=lambda h: h.pos)
    # 줄 번호(빈 줄 제외)
    line_no, idx, cur = 0, 0, 0
    starts: list[tuple[int, int]] = []
    for raw in text.split("\n"):
        if raw.strip():
            line_no += 1
        starts.append((cur, line_no if raw.strip() else max(line_no, 1)))
        cur += len(raw) + 1
    for h in hits:
        while idx + 1 < len(starts) and starts[idx + 1][0] <= h.pos:
            idx += 1
        h.line = starts[idx][1]
    return hits


def check_names_report(text: str) -> str:
    if not isinstance(text, str) or not text.strip():
        return "[바뀐 이름 대조]\n글이 비어 있습니다. 살펴볼 공고문이나 안내문을 넣어 주세요."
    truncated = len(text) > MAX_TEXT
    if truncated:
        text = text[:MAX_TEXT]
    hits = find_names(text)
    n_change = sum(1 for h in hits if h.verdict == "바꿈")
    n_check = sum(1 for h in hits if h.verdict == "확인 필요")
    n_past = sum(1 for h in hits if h.verdict == "과거 서술로 보임")
    out: list[str] = ["[바뀐 이름 대조]"]
    out.append(
        f"찾은 옛 이름 {len(hits)}곳 · 바꿀 곳 {n_change}곳 · 확인할 곳 {n_check}곳 · "
        f"과거 서술로 보이는 곳 {n_past}곳"
    )
    if hits:
        out.append("")
        out.append("| 번호 | 글에 쓴 이름 | 지금 이름 | 바뀐 날 | 결과 | 위치 | 근거 |")
        out.append("|---|---|---|---|---|---|---|")
        for i, h in enumerate(hits[:MAX_ROWS], start=1):
            r = h.rule
            out.append(
                f"| {i} | {r.old} | {r.new} | {r.changed.isoformat()} | {h.verdict} | {h.line}번째 줄 | {r.basis} |"
            )
        notes: list[str] = []
        if n_check:
            notes.append("'확인 필요'는 하나가 둘로 나뉘었거나 바뀐 해와 같은 연도가 가까이 적힌 경우입니다. 맞는 쪽을 골라 주세요.")
        if n_past:
            notes.append("'과거 서술로 보임'은 가까이에 바뀐 날보다 앞선 연도·날짜가 적혀 있어 옛 이름을 그대로 둘 수 있는 경우입니다.")
        if len(hits) > MAX_ROWS:
            notes.append(f"찾은 곳이 많아 앞의 {MAX_ROWS}곳만 표에 실었습니다.")
        if notes:
            out.append("")
            out.extend(notes)
    if truncated:
        out.append(f"글이 길어 앞의 {MAX_TEXT}자만 읽었습니다.")
    out.append("")
    out.append(
        f"이 표가 다루는 이름: 2023년 이후 이름이 바뀌거나 나뉜 중앙행정기관·검찰 기관·위원회 {len(AGENCY_RULES)}곳, "
        f"시도·시군구 {len(REGION_RULES)}건 (기준일 {TABLE_BASIS}). 표에 없는 이름은 살피지 않았습니다."
    )
    return "\n".join(out)
