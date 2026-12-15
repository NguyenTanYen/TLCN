"""Extract CLO definitions and source references from the course outlines."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import pymupdf

CODE = re.compile(r"(?:[GC]\d+(?:\.\d+)?|CLO\d+(?:\.\d+)?)", re.I)
COURSE = re.compile(r"[A-Z]{3,6}\d{6}")
REFERENCE = re.compile(r"\b(?:ELO|PLO|PI)\s*\d+(?:\s*\.\s*\d+)?(?:\s*\(\s*\d+(?:\.\d+)*\s*\))?", re.I)
START = re.compile(r"^\s*\d+\s*\.\s*(?:chuan dau ra(?:\s+(?:cua\s+)?(?:mon hoc|hoc phan))?(?:\s*\(clos?\))?|muc tieu (?:mon hoc|hoc phan)\s*\(clos?\))\s*[.:]?\s*$")
STOP = re.compile(r"^\s*(?:\d+\s*\.\s*)?(?:dao duc khoa hoc|noi dung chi tiet (?:mon hoc|hoc phan)|danh gia sinh vien|tai lieu hoc tap|ke hoach giang day|phuong phap giang day)\s*[:.]?\s*$")
NUMERIC_REF = re.compile(r"\d+(?:\.\d+)+(?:[\s,;]+\d+(?:\.\d+)+)*[\s,;]*")


def plain(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def fold(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
                   if not unicodedata.combining(c))


def lines(page):
    return sorted(
        (line["bbox"][1], plain("".join(span["text"] for span in line["spans"])))
        for block in page.get_text("dict", flags=pymupdf.TEXTFLAGS_TEXT)["blocks"]
        for line in block.get("lines", [])
    )


def extract(doc) -> list[dict]:
    active = False
    result = []
    for page in list(doc)[:8]:
        content = lines(page)
        start = next((y for y, line in content if START.fullmatch(fold(line))), None)
        if start is not None:
            active = True
        if not active:
            continue
        floor = start if start is not None else 0
        stop = next((y for y, line in content if y > floor and STOP.match(fold(line))), page.rect.height)
        for table in page.find_tables(clip=pymupdf.Rect(0, floor, page.rect.width, stop)).tables:
            table_rows = table.extract()
            header = fold(" ".join(plain(x or "") for r in table_rows[:4] for x in r))
            if "noi dung" in header and ("phuong phap danh gia" in header or "phuong phap day hoc" in header):
                return result
            for raw in table_rows:
                cells = [plain(x or "") for x in raw]
                # The objective can be a separate G1 cell to the left of the CLO identifier.
                codes = [(i, re.sub(r"\s+", "", value).upper()) for i, value in enumerate(cells[:4])
                         if CODE.fullmatch(re.sub(r"\s+", "", value))]
                if len(cells) < 2:
                    continue
                if codes and not (result and codes[-1][0] == 0 and not cells[1]
                                  and result[-1]["code"].startswith(codes[-1][1] + ".")):
                    i, code = codes[-1]
                    tail = [c for c in cells[i + 1:] if c]
                elif result and (not cells[0] or (not cells[1] and re.fullmatch(r"G\d+", cells[0]))):
                    code, tail = None, [c for c in cells[1:] if c]
                else:
                    continue
                refs = [plain(m.group()) for c in tail for m in REFERENCE.finditer(c)]
                refs += [c for c in tail if NUMERIC_REF.fullmatch(c)]
                descriptions = [c for c in tail if not REFERENCE.search(c) and not NUMERIC_REF.fullmatch(c)
                                and not re.fullmatch(r"[1-6](?:[\s,–-]+[1-6])*", c)]
                description = plain(" ".join(descriptions))
                if code:
                    if len(description) < 8 or fold(description).startswith("chuan dau ra"):
                        continue
                    result.append({"code": code, "text": description, "refs": list(dict.fromkeys(refs)),
                                   "pages": [page.number + 1]})
                elif description or refs:
                    previous = result[-1]
                    if "sau khi hoc xong" in fold(description) or "nang luc" == fold(description):
                        continue
                    previous["text"] = plain(previous["text"] + " " + description)
                    previous["refs"] = list(dict.fromkeys(previous["refs"] + refs))
                    if page.number + 1 not in previous["pages"]:
                        previous["pages"].append(page.number + 1)
        if stop < page.rect.height:
            break
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outlines", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    documents = {}
    skipped = []
    for path in sorted(args.outlines.rglob("*.pdf")):
        match = COURSE.match(path.name)
        if not match:
            skipped.append(path.name)
            continue
        code = match.group()
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in documents.get(code, {}):
            documents[code][digest]["folders"].append(path.parent.name)
            continue
        with pymupdf.open(path) as doc:
            entries = extract(doc)
        documents.setdefault(code, {})[digest] = {
            "file": path.name, "folders": [path.parent.name], "sha256": digest, "clos": entries,
        }
    output = {"courses": {code: list(copies.values()) for code, copies in sorted(documents.items())},
              "without_course_code": skipped}
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
