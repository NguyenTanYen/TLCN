from __future__ import annotations

import threading
from functools import lru_cache
from pathlib import Path

from sqlalchemy.orm import Session

from .search import fold, syllables

DIR = Path(__file__).with_name("synonyms")
_END = ""
MAX_BYTES = 48 * 1024


class Synonyms:
    def __init__(self, groups: list[list[str]]):
        self.groups = [[p[0] for p in (syllables(x) for x in g) if len(p) == 1 and p[0]] for g in groups]
        self.groups = [g for g in self.groups if len(g) >= 2]
        self._tries: dict[bool, dict] = {}

    def _phrases(self, g: int, plain_query: bool) -> list[list[str]]:
        return [[fold(w) for w in p] for p in self.groups[g]] if plain_query else self.groups[g]

    def _trie(self, plain_query: bool) -> dict:
        if plain_query not in self._tries:
            root: dict = {}
            for g in range(len(self.groups)):
                for p in self._phrases(g, plain_query):
                    node = root
                    for w in p:
                        node = node.setdefault(w, {})
                    node.setdefault(_END, g)
            self._tries[plain_query] = root
        return self._tries[plain_query]

    def find(self, ws: list[str], plain_query: bool = False) -> list[tuple[int, int, list[list[str]]]]:
        root, out, i = self._trie(plain_query), [], 0
        while i < len(ws):
            node, best, j = root, None, i
            while j < len(ws) and ws[j] in node:
                node = node[ws[j]]
                j += 1
                if _END in node:
                    best = (j, node[_END])
            if best:
                end, g = best
                out.append((i, end, [p for p in self._phrases(g, plain_query) if p != ws[i:end]]))
                i = end
            else:
                i += 1
        return out


def parse(text: str) -> Synonyms:
    groups = [[x.strip() for x in line.split("|") if x.strip()]
              for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    return Synonyms(groups)


def validate(text: str, previous: str | None = None) -> str:
    content = "\n".join(text.removeprefix("\ufeff").splitlines()).strip()
    try:
        size = len(content.encode("utf-8"))
    except UnicodeEncodeError as exc:
        raise ValueError("Từ điển phải dùng mã hóa UTF-8.") from exc
    if size > MAX_BYTES or any(ord(c) < 32 and c not in "\n\t" for c in content):
        raise ValueError("Từ điển phải là văn bản UTF-8, tối đa 48 KB.")
    existing = {line.strip() for line in (previous or "").splitlines()}
    count = 0
    for i, line in enumerate(content.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        phrases = [syllables(item.strip()) for item in line.split("|")]
        usable = {tuple(parts[0]) for parts in phrases if len(parts) == 1 and parts[0]}
        if line.strip() not in existing:
            if any(len(parts) != 1 or not parts[0] for parts in phrases):
                raise ValueError(f"Dòng {i} có cụm trống hoặc chứa dấu phân cách trong cụm.")
            if len(usable) < 2:
                raise ValueError(f"Dòng {i} cần ít nhất hai cụm khác nhau, cách nhau bằng dấu |.")
        if len(usable) >= 2:
            count += 1
    if not count:
        raise ValueError("Từ điển cần ít nhất một nhóm thuật ngữ.")
    return content


_cache: dict[str, tuple[float, Synonyms]] = {}
_lock = threading.Lock()
_custom = lru_cache(maxsize=32)(parse)


def _path(course_code: str | None) -> Path | None:
    if not course_code or any(ch in course_code for ch in "/\\:"):
        return None
    return DIR / f"{course_code}.txt"


def default_text(course_code: str) -> str | None:
    path = _path(course_code)
    if path is None:
        return None
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None


def for_course(course_code: str | None, override: str | None = None) -> Synonyms | None:
    if override is not None:
        return _custom(override)
    path = _path(course_code)
    if path is None:
        return None
    try:
        mtime = path.stat().st_mtime
    except OSError:
        return None
    with _lock:
        got = _cache.get(course_code)
        if got and got[0] == mtime:
            return got[1]
    syn = parse(path.read_text(encoding="utf-8"))
    with _lock:
        _cache[course_code] = (mtime, syn)
    return syn


def for_section(db: Session, cs_id: int) -> Synonyms | None:
    from ...models import ClassSection, Course

    row = (db.query(Course.course_code, Course.rag_synonyms)
           .join(ClassSection, ClassSection.course_id == Course.id).filter(ClassSection.id == cs_id).one_or_none())
    return for_course(*row) if row else None
