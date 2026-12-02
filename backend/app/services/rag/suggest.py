from __future__ import annotations

from dataclasses import dataclass, field

from sqlalchemy.orm import Session, undefer

from ...models import ClassSection, Course, MaterialPage, MaterialPageReview, MaterialPassage, Question, SectionMaterial

RRF_K = 60
DEPTH = 30
PAGES = 3
SNIPPET = 240
MIN_TERMS = 2
LEX_RATIO = 0.6


def fuse(lists: list[tuple[list, float]], k: int = RRF_K) -> list:
    score: dict = {}
    for items, w in lists:
        for r, x in enumerate(items, 1):
            score[x] = score.get(x, 0.0) + w / (k + r)
    return sorted(score, key=lambda x: -score[x])


def query_text(stem: str, correct: list[str]) -> str:
    return stem + "\n" + "\n".join(correct)


def rank_passages(ix, stem: str, correct: list[str], wrong: str | None = None, synonyms=None,
                  wrong_weight: float = 0.0) -> list[int]:
    first = [i for i, _, _ in ix.score(query_text(stem, correct), DEPTH, synonyms)]
    if not wrong or not wrong_weight:
        return first
    return fuse([(first, 1.0), ([i for i, _, _ in ix.score(wrong, DEPTH, synonyms)], wrong_weight)])


def close_pages(pages: list[tuple], margin: float | None, floor: float | None = None) -> list:
    if not pages:
        return []
    top = max(c for _, c in pages)
    return [pg for pg, c in pages if c == top or ((margin is None or c >= top - margin) and (floor is None or c >= floor))]


def pages_of(ranked: list[int], page_of) -> list:
    seen, out = set(), []
    for pid in ranked:
        pg = page_of(pid)
        if pg not in seen:
            seen.add(pg)
            out.append((pg, pid))
    return out


def lexical_gate(scored: list[tuple], pages: list[tuple], page_key, wanted: frozenset = frozenset()) -> list[tuple]:
    by_pid = {pid: (s, set(m)) for pid, s, m in scored}
    best: dict = {}
    for _, pid in pages:
        s, m = by_pid.get(pid, (0.0, set()))
        if wanted and not m & wanted:
            continue
        best[page_key(pid)] = (s, len({t for t in m if "_" not in t}))
    if not best:
        return []
    top, terms = max(best.values())
    if terms < MIN_TERMS:
        return []
    return [(pg, pid) for pg, pid in pages if pg in best and best[pg][0] >= top * LEX_RATIO]


@dataclass
class PageSuggestion:
    material_id: int
    material_title: str
    file_name: str
    url: str | None
    page_no: int
    title: str
    snippet: str
    bboxes: list = field(default_factory=list)
    found_by: str = "bm25"
    cosine: float | None = None
    gate: str = "lexical"
    verdict: str | None = None


def reviews(db: Session, cs_id: int, question_id: int) -> dict:
    return {(r.material_id, r.page_no): r for r in
            db.query(MaterialPageReview).filter_by(class_section_id=cs_id, question_id=question_id).all()}


def gate_pages(pages: list[tuple], best: dict, threshold: float, margin: float | None) -> list[tuple]:
    if not pages or max(best[pg] for pg, _ in pages) < threshold:
        return []
    keep = set(close_pages([(pg, best[pg]) for pg, _ in pages], margin))
    return [(pg, pid) for pg, pid in pages if pg in keep]


def for_question(db: Session, cs_id: int, question: Question, k: int = PAGES) -> list[PageSuggestion]:
    return scan(db, cs_id, question, k)[0]


def scan(db: Session, cs_id: int, question: Question, k: int = PAGES) -> tuple[list[PageSuggestion], dict | None]:
    from ...config import settings
    from . import duplicate, relevance, search, semantic, synonyms
    from .search import tokens

    correct = [o.content for o in question.options if o.is_correct]
    if not correct:
        return [], None
    code = (db.query(Course.course_code).join(ClassSection, ClassSection.course_id == Course.id)
            .filter(ClassSection.id == cs_id).scalar())
    ix, syn = search.section_index(db, cs_id), synonyms.for_course(code)
    ranked = rank_passages(ix, question.content, correct, synonyms=syn)
    lexical = set(ranked)
    try:
        dense = [pid for pid, _ in semantic.dense_top(db, cs_id, query_text(question.content, correct), DEPTH)]
    except Exception:
        dense = []
    if dense:
        ranked = (ranked + [pid for pid in dense if pid not in lexical])[:DEPTH]
    if not ranked:
        return [], None
    rows = {p.id: (p, pg, m) for p, pg, m in
            db.query(MaterialPassage, MaterialPage, SectionMaterial)
            .join(MaterialPage, MaterialPage.id == MaterialPassage.page_id)
            .join(SectionMaterial, SectionMaterial.id == MaterialPassage.material_id)
            .options(undefer(MaterialPassage.embedding))
            .filter(MaterialPassage.id.in_(ranked), SectionMaterial.class_section_id == cs_id,
                    SectionMaterial.status == "ready")}
    off = relevance.off_topic_ids(db, cs_id) | duplicate.duplicates(db, cs_id).keys()
    page_key = lambda i: (rows[i][2].id, rows[i][1].page_no)
    seen_reviews = reviews(db, cs_id, question.id)
    rejected = {k for k, r in seen_reviews.items() if r.verdict == "reject"}
    live = [pid for pid in ranked if pid in rows and rows[pid][2].id not in off and page_key(pid) not in rejected]
    if not live:
        return [], None
    pages = pages_of(live, page_key)[:k]
    cos = semantic.scores(query_text(question.content, correct), [rows[pid][0].embedding for pid in live])
    best: dict = {}
    closest = None
    if cos is not None:
        for pid, c in zip(live, cos):
            best[page_key(pid)] = max(best.get(page_key(pid), -1.0), float(c))
        candidates = pages
        pages = gate_pages(pages, best, settings.rag_min_similarity, settings.rag_page_margin)
        if not pages and candidates:
            key, pid = max(candidates, key=lambda x: best[x[0]])
            p, pg, m = rows[pid]
            closest = {"material_id": m.id, "material_title": m.title, "page_no": pg.page_no, "title": p.title,
                       "cosine": round(best[key], 3), "threshold": settings.rag_min_similarity}
    else:
        query = query_text(question.content, correct)
        wanted = frozenset(t for t in tokens(query) if relevance.specific(t))
        pages = lexical_gate(ix.score(query, DEPTH, syn), pages, page_key, wanted)
    out = []
    for key, pid in pages:
        p, pg, m = rows[pid]
        url = f"{m.moodle_file_url}#page={pg.page_no}" if m.moodle_file_url else None
        r = seen_reviews.get(key)
        out.append(PageSuggestion(m.id, m.title, m.file_name, url, pg.page_no, p.title, p.body[:SNIPPET], p.bboxes,
                                  "bm25" if pid in lexical else "embedding",
                                  round(best[key], 3) if key in best else None,
                                  "cosine" if cos is not None else "lexical", r.verdict if r else None))
    return out, closest


def scan_questions(db: Session, cs_id: int, question_ids: list[int], k: int = PAGES) -> dict[int, tuple]:
    qs = db.query(Question).filter(Question.id.in_(question_ids)).all() if question_ids else []
    return {q.id: scan(db, cs_id, q, k) for q in qs}


def for_questions(db: Session, cs_id: int, question_ids: list[int], k: int = PAGES) -> dict[int, list]:
    return {qid: found[0] for qid, found in scan_questions(db, cs_id, question_ids, k).items()}


CHECK_PAGES = 12


POOL_EXTRA = 4
EXCERPT = 600


def diagnose(db: Session, cs_id: int, question: Question, limit: int = CHECK_PAGES, raw: bool = True,
             sheet: bool = False) -> dict:
    """Dựng danh sách trang ứng viên của một câu để kiểm chứng.

    raw=True (mặc định): không loại các trang GV đã bấm "Sai", để số đo phản ánh đúng mô hình chứ không phản ánh
    việc GV đã sửa tay. Các bộ lọc của chính hệ thống (ngoài chủ đề, trùng lặp) vẫn áp dụng.
    sheet=True: thêm liên kết, đoạn trích dài và tối đa POOL_EXTRA trang do embedding tìm ra bất kể cổng/biên, để
    phiếu gán nhãn có cả trang mà hệ thống không gợi ý (nhờ đó đo được trang đúng bị bỏ sót)."""
    from ...config import settings
    from . import duplicate, relevance, search, semantic, synonyms
    from .search import tokens

    correct = [o.content for o in question.options if o.is_correct]
    out = {"question_id": question.id, "content": question.content, "correct": correct, "pages": [],
           "mode": None, "shown": []}
    if not correct:
        return out
    query = query_text(question.content, correct)
    code = (db.query(Course.course_code).join(ClassSection, ClassSection.course_id == Course.id)
            .filter(ClassSection.id == cs_id).scalar())
    ix, syn = search.section_index(db, cs_id), synonyms.for_course(code)
    scored = ix.score(query, DEPTH, syn)
    ranked = [pid for pid, _, _ in scored]
    lexical = set(ranked)
    bm25 = {pid: s for pid, s, _ in scored}
    try:
        dense = [pid for pid, _ in semantic.dense_top(db, cs_id, query, DEPTH)]
    except Exception:
        dense = []
    if dense:
        ranked = (ranked + [pid for pid in dense if pid not in lexical])[:DEPTH]
    if not ranked:
        return out
    rows = {p.id: (p, pg, m) for p, pg, m in
            db.query(MaterialPassage, MaterialPage, SectionMaterial)
            .join(MaterialPage, MaterialPage.id == MaterialPassage.page_id)
            .join(SectionMaterial, SectionMaterial.id == MaterialPassage.material_id)
            .options(undefer(MaterialPassage.embedding))
            .filter(MaterialPassage.id.in_(ranked), SectionMaterial.class_section_id == cs_id,
                    SectionMaterial.status == "ready")}
    off = relevance.off_topic_ids(db, cs_id) | duplicate.duplicates(db, cs_id).keys()
    page_key = lambda i: (rows[i][2].id, rows[i][1].page_no)
    seen_reviews = reviews(db, cs_id, question.id)
    rejected = set() if raw else {k for k, r in seen_reviews.items() if r.verdict == "reject"}
    live = [pid for pid in ranked if pid in rows and rows[pid][2].id not in off and page_key(pid) not in rejected]
    if not live:
        return out
    cos = semantic.scores(query, [rows[pid][0].embedding for pid in live])
    best: dict = {}
    score: dict = {}
    first: dict = {}
    if cos is not None:
        for pid, c in zip(live, cos):
            best[page_key(pid)] = max(best.get(page_key(pid), -1.0), float(c))
    for pid in live:
        key = page_key(pid)
        score[key] = max(score.get(key, 0.0), bm25.get(pid, 0.0))
        first.setdefault(key, pid)
    ordered = pages_of(live, page_key)
    out["mode"] = "cosine" if cos is not None else "lexical"
    top = ordered[:PAGES]
    if cos is not None:
        shown = gate_pages(top, best, settings.rag_min_similarity, settings.rag_page_margin)
    else:
        wanted = frozenset(t for t in tokens(query) if relevance.specific(t))
        shown = lexical_gate(scored, top, page_key, wanted)
    shown_keys = {key for key, _ in shown}
    def entry(rank, key, pid, cosine, found_by, bm25=None):
        p, pg, m = rows[pid]
        r = seen_reviews.get(key)
        e = {"rank": rank, "material_id": m.id, "material_title": m.title, "page_no": pg.page_no,
             "title": p.title, "snippet": p.body[:SNIPPET], "bm25": bm25, "found_by": found_by,
             "cosine": round(cosine, 3) if cosine is not None else None,
             "shown": key in shown_keys, "verdict": r.verdict if r else None}
        if sheet:
            e["url"] = f"{m.moodle_file_url}#page={pg.page_no}" if m.moodle_file_url else None
            e["excerpt"] = p.body[:EXCERPT]
        return e

    for rank, (key, pid) in enumerate(ordered[:limit], 1):
        out["pages"].append(entry(rank, key, pid, best.get(key), "bm25" if first[key] in lexical else "embedding",
                                  round(score[key], 2) if key in score and score[key] else None))
    out["shown"] = [{"material_id": k[0], "page_no": k[1]} for k, _ in shown]
    if sheet:
        out["pool"] = _pool_extra(db, cs_id, query, rows, page_key, {k for k, _ in ordered[:limit]}, off, entry)
    return out


def _pool_extra(db: Session, cs_id: int, query: str, rows: dict, page_key, have: set, off, entry) -> list[dict]:
    """Trang embedding xếp cao nhất mà danh sách ứng viên chưa có (không qua cổng cos, không qua biên)."""
    from . import semantic
    try:
        dense = semantic.dense_top(db, cs_id, query, POOL_EXTRA * 4, margin=2.0, floor=-1.0)
    except Exception:
        return []
    missing = [pid for pid, _ in dense if pid not in rows]
    if missing:
        for p, pg, m in (db.query(MaterialPassage, MaterialPage, SectionMaterial)
                         .join(MaterialPage, MaterialPage.id == MaterialPassage.page_id)
                         .join(SectionMaterial, SectionMaterial.id == MaterialPassage.material_id)
                         .options(undefer(MaterialPassage.embedding))
                         .filter(MaterialPassage.id.in_(missing), SectionMaterial.class_section_id == cs_id,
                                 SectionMaterial.status == "ready")):
            rows[p.id] = (p, pg, m)
    out, seen = [], set(have)
    for pid, c in dense:
        if pid not in rows or rows[pid][2].id in off:
            continue
        key = page_key(pid)
        if key in seen:
            continue
        seen.add(key)
        out.append(entry(None, key, pid, c, "embedding"))
        if len(out) >= POOL_EXTRA:
            break
    return out
