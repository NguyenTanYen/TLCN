from __future__ import annotations

import logging
import os
import threading
import time

import numpy as np
from sqlalchemy import bindparam, update
from sqlalchemy.orm import Session

from ...config import settings
from ...models import MaterialPassage, SectionMaterial

log = logging.getLogger(__name__)

_model = None
_loaded = False
_retry_at = 0.0
_RETRY_SECONDS = 300
_lock = threading.Lock()


def model_name() -> str:
    return settings.rag_embed_model


def _load():
    global _model, _loaded, _retry_at
    with _lock:
        if not _loaded and time.monotonic() >= _retry_at:
            _loaded = True
            if model_name():
                os.environ.setdefault("USE_TF", "0")
                try:
                    from sentence_transformers import SentenceTransformer
                except ImportError as ex:
                    log.warning("Cổng ngữ nghĩa tắt (%s) – gợi ý học liệu chỉ dùng BM25", ex)
                    return None
                try:
                    _model = SentenceTransformer(model_name(), device="cpu")
                except Exception as ex:
                    _loaded, _retry_at = False, time.monotonic() + _RETRY_SECONDS
                    log.warning("Chưa nạp được MiniLM (%s: %s) – tạm chỉ dùng BM25, thử lại sau %d phút",
                                type(ex).__name__, ex, _RETRY_SECONDS // 60)
        return _model


def enabled() -> bool:
    return _load() is not None


def encode(texts: list[str]) -> np.ndarray | None:
    m = _load()
    if m is None:
        return None
    return m.encode(texts, batch_size=32, normalize_embeddings=True, convert_to_numpy=True).astype(np.float32)


def pack(v: np.ndarray) -> bytes:
    return v.astype(np.float16).tobytes()


def unpack(b: bytes) -> np.ndarray:
    return np.frombuffer(b, dtype=np.float16).astype(np.float32)


def scores(query: str, embeddings: list[bytes | None]) -> list[float] | None:
    from .search import looks_english, plain
    if not embeddings or not all(embeddings) or (plain(query) and not looks_english(query)):
        return None
    q = encode([query])
    if q is None:
        return None
    vs = [unpack(b) for b in embeddings]
    if any(v.shape[0] != q.shape[1] for v in vs):
        return None
    return [float(v @ q[0]) for v in vs]


def related(query: str, embeddings: list[bytes | None], threshold: float | None = None) -> bool:
    threshold = settings.rag_min_similarity if threshold is None else threshold
    s = scores(query, embeddings)
    return s is None or max(s) >= threshold


_dense_cache: dict = {}
_faiss_cache: dict = {}


def _top(cs_id: int, mat: np.ndarray, q: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    k = min(k, len(mat))
    if settings.rag_index == "faiss":
        try:
            import faiss
        except ImportError:
            log.warning("RAG_INDEX=faiss nhưng chưa cài faiss-cpu, dùng NumPy")
        else:
            got = _faiss_cache.get(cs_id)
            if got is None or got[0] is not mat:
                index = faiss.IndexFlatIP(mat.shape[1])
                index.add(np.ascontiguousarray(mat, dtype=np.float32))
                got = _faiss_cache[cs_id] = (mat, index)
            scores, order = got[1].search(np.ascontiguousarray(q, dtype=np.float32)[None, :], k)
            return order[0], scores[0]
    cos = mat @ q
    order = np.argsort(-cos)[:k]
    return order, cos[order]


def _matrix(db: Session, cs_id: int):
    name = model_name()
    mats = db.query(SectionMaterial.id, SectionMaterial.indexed_at).filter(
        SectionMaterial.class_section_id == cs_id, SectionMaterial.status == "ready",
        SectionMaterial.embed_model == name).order_by(SectionMaterial.id).all()
    key = (name, tuple((i, str(t)) for i, t in mats))
    got = _dense_cache.get(cs_id)
    if got and got[0] == key:
        return got[1], got[2]
    if not mats:
        return [], None
    rows = (db.query(MaterialPassage.id, MaterialPassage.embedding)
            .filter(MaterialPassage.material_id.in_([i for i, _ in mats]), MaterialPassage.embedding.isnot(None))
            .order_by(MaterialPassage.id).all())
    db.rollback()
    if not rows:
        return [], None
    ids = [r[0] for r in rows]
    mat = np.stack([unpack(r[1]) for r in rows])
    _dense_cache[cs_id] = (key, ids, mat)
    return ids, mat


def dense_info(db: Session, cs_id: int, query: str) -> dict:
    out = {"enabled": bool(enabled()), "model": model_name(), "vectors": 0, "top_cos": None,
           "gate_threshold": settings.rag_min_similarity, "search_threshold": settings.rag_search_similarity}
    if not out["enabled"]:
        return out
    ids, mat = _matrix(db, cs_id)
    out["vectors"] = len(ids)
    if mat is None or not query.strip():
        return out
    q = encode([query])
    if q is not None and q.shape[1] == mat.shape[1]:
        out["top_cos"] = round(float(np.max(mat @ q[0])), 3)
    return out


def dense_top(db: Session, cs_id: int, query: str, k: int = 30, margin: float | None = None,
              floor: float | None = None) -> list[tuple[int, float]]:
    from .search import looks_english, plain
    if not query.strip() or (plain(query) and not looks_english(query)) or not enabled():
        return []
    ids, mat = _matrix(db, cs_id)
    if mat is None:
        return []
    q = encode([query])
    if q is None or q.shape[1] != mat.shape[1]:
        return []
    order, cos = _top(cs_id, mat, q[0], k)
    top = float(cos[0])
    if top < (settings.rag_min_similarity if floor is None else floor):
        return []
    margin = settings.rag_page_margin if margin is None else margin
    return [(ids[i], float(c)) for i, c in zip(order, cos) if c >= top - margin]


def embed_missing(db: Session, cs_id: int) -> int:
    if not enabled():
        return 0
    from .search import _doc_text
    name = model_name()
    todo = [(i, at) for i, at in db.query(SectionMaterial.id, SectionMaterial.indexed_at)
            .filter(SectionMaterial.class_section_id == cs_id, SectionMaterial.status == "ready",
                    (SectionMaterial.embed_model.is_(None)) | (SectionMaterial.embed_model != name))]
    db.rollback()
    total = 0
    for mid, stamp in todo:
        rows = db.query(MaterialPassage.id, MaterialPassage.title, MaterialPassage.breadcrumb, MaterialPassage.caption,
                        MaterialPassage.body, MaterialPassage.vlm_desc).filter(MaterialPassage.material_id == mid).all()
        db.rollback()
        vecs = encode([_doc_text(t, b, c, body, v) for _, t, b, c, body, v in rows]) if rows else []
        if rows:
            db.connection().execute(
                update(MaterialPassage).where(MaterialPassage.id == bindparam("b_id"))
                .values(embedding=bindparam("b_emb")),
                [{"b_id": pid, "b_emb": pack(v)} for (pid, *_), v in zip(rows, vecs)])
        n = db.execute(update(SectionMaterial).where(SectionMaterial.id == mid, SectionMaterial.indexed_at == stamp,
                                                     SectionMaterial.status == "ready")
                       .values(embed_model=name)).rowcount
        if n:
            db.commit()
            total += len(rows)
        else:
            db.rollback()
    return total
