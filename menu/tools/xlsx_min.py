"""XLSX 를 표준 라이브러리만으로 읽는다(값만). 믿지 못할 파일용: 수식·매크로를 실행하지 않는다."""

from __future__ import annotations

import re
import zipfile
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
RNS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
MAX_MEMBER = 50 * 1024 * 1024


def _read(z: zipfile.ZipFile, name: str) -> bytes:
    info = z.getinfo(name)
    if info.file_size > MAX_MEMBER:
        raise ValueError(f"member too large: {name} {info.file_size}")
    return z.read(name)


def _si_text(si: ET.Element) -> str:
    """공유 문자열 하나의 글. 후리가나(rPh)는 뺀다."""
    parts: list[str] = []
    for child in si:
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "t":
            parts.append(child.text or "")
        elif tag == "r":
            for t in child:
                if t.tag.rsplit("}", 1)[-1] == "t":
                    parts.append(t.text or "")
    return "".join(parts)


def col_index(ref: str) -> int:
    m = re.match(r"([A-Z]+)", ref)
    n = 0
    for ch in m.group(1):
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def load(path: str) -> dict:
    out: dict = {"sheets": []}
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        out["members"] = names
        shared: list[str] = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(_read(z, "xl/sharedStrings.xml"))
            shared = [_si_text(si) for si in root.findall("m:si", NS)]
        wb = ET.fromstring(_read(z, "xl/workbook.xml"))
        rels = ET.fromstring(_read(z, "xl/_rels/workbook.xml.rels"))
        rel_map = {r.get("Id"): r.get("Target") for r in rels}
        for s in wb.find("m:sheets", NS):
            rid = s.get(RNS + "id")
            target = rel_map.get(rid, "")
            target = target.lstrip("/")
            if not target.startswith("xl/"):
                target = "xl/" + target
            ws = ET.fromstring(_read(z, target))
            rows: list[tuple[int, dict[int, str]]] = []
            for row in ws.iter("{%s}row" % NS["m"]):
                rnum = int(row.get("r", "0"))
                cells: dict[int, str] = {}
                for c in row.findall("m:c", NS):
                    ref = c.get("r", "")
                    t = c.get("t")
                    v = c.find("m:v", NS)
                    val = ""
                    if t == "s" and v is not None and v.text is not None:
                        val = shared[int(v.text)]
                    elif t == "inlineStr":
                        is_ = c.find("m:is", NS)
                        val = _si_text(is_) if is_ is not None else ""
                    elif v is not None and v.text is not None:
                        val = v.text
                    if c.find("m:f", NS) is not None:
                        out.setdefault("formulas", 0)
                        out["formulas"] += 1
                    if val != "":
                        cells[col_index(ref)] = val
                rows.append((rnum, cells))
            merges = [m.get("ref") for m in ws.iter("{%s}mergeCell" % NS["m"])]
            dim = ws.find("m:dimension", NS)
            out["sheets"].append(
                {
                    "name": s.get("name"),
                    "state": s.get("state") or "visible",
                    "dimension": dim.get("ref") if dim is not None else None,
                    "rows": rows,
                    "merges": merges,
                }
            )
    return out
