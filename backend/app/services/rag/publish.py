from __future__ import annotations

import hashlib

from sqlalchemy.orm import Session

from ...models import ClassSection, SectionMaterial
from .. import lms
from . import index, sync


class PublishError(RuntimeError):
    pass


def check_pdf(data: bytes) -> None:
    if not data:
        raise PublishError("Tệp rỗng")
    if len(data) > index.MAX_BYTES:
        raise PublishError(f"Tệp quá lớn ({len(data) // 1048576} MB, tối đa {index.MAX_BYTES // 1048576} MB)")
    if data[:4] != b"%PDF":
        raise PublishError("Chỉ nạp được PDF, PowerPoint (pptx, ppt, odp), Word (docx, doc, odt) hoặc rtf – hãy xuất tệp sang một trong các định dạng này")


def _ready_to_push(cs: ClassSection) -> None:
    if not cs.moodle_course_id:
        raise PublishError("Lớp chưa gắn khóa học Moodle")
    if not lms.configured():
        raise PublishError("Chưa cấu hình kết nối Moodle (MOODLE_URL, MOODLE_WS_TOKEN)")


def has_origin(db: Session, cs_id: int, origin_hash: str) -> bool:
    return db.query(SectionMaterial.id).filter(SectionMaterial.class_section_id == cs_id,
                                               SectionMaterial.origin_hash == origin_hash,
                                               SectionMaterial.status != "excluded").first() is not None


def push_original(cs: ClassSection, data: bytes, filename: str, title: str, week: int) -> None:
    _ready_to_push(cs)
    try:
        lms.add_resource(int(cs.moodle_course_id), title, filename, data, week)
    except lms.MoodleWSError as ex:
        raise PublishError(str(ex)) from ex


def push_to_class(db: Session, cs: ClassSection, data: bytes, filename: str, title: str, material_type: str,
                  week: int, user_id: int | None, resource_name: str | None = None, origin_name: str | None = None,
                  origin_hash: str | None = None, *, relevance_ok: bool = False) -> dict:
    _ready_to_push(cs)
    digest = hashlib.sha1(data).hexdigest()
    have = db.query(SectionMaterial).filter_by(class_section_id=cs.id, content_hash=digest).first()
    if have and have.status != "excluded":
        raise PublishError("Lớp đã có học liệu này")
    if origin_hash and has_origin(db, cs.id, origin_hash):
        raise PublishError("Lớp đã có học liệu từ cùng tệp gốc này")
    try:
        res = lms.add_resource(int(cs.moodle_course_id), resource_name or title, filename, data, week)
    except lms.MoodleWSError as ex:
        raise PublishError(str(ex)) from ex
    sync.sync_section(db, cs, user_id)
    m = db.query(SectionMaterial).filter_by(class_section_id=cs.id, content_hash=digest).first()
    if not m:
        raise PublishError("Đã đăng lên Moodle nhưng hệ thống chưa thấy tệp (chủ đề đang ẩn, hoặc khóa đã có tệp trùng tên "
                           "nhưng nội dung khác) – kiểm tra khóa học trên Moodle rồi bấm \"Đồng bộ từ Moodle\"")
    m.material_type, m.title, m.title_custom = material_type, title.strip()[:255], True
    if relevance_ok:
        m.relevance_ok = True
        if m.status == "rejected":
            m.status, m.error = "ready", None
    if origin_hash:
        m.origin_name, m.origin_hash = (origin_name or "")[:255] or None, origin_hash
    if m.status in ("excluded", "missing"):
        m.status, m.error = "pending", None
    db.commit()
    index.enqueue(cs.id)
    return {"material_id": m.id, "created": bool(res.get("created", True)),
            "note": "Đã đăng lên Moodle và đang nạp" if res.get("created", True) else "Tệp đã có trên Moodle – đã chọn làm học liệu"}


def fetch_bytes(m: SectionMaterial) -> bytes:
    try:
        data, _ = lms.download(index.download_url(m))
    except (lms.MoodleWSError, index.MaterialError) as ex:
        raise PublishError(str(ex)) from ex
    check_pdf(data)
    if hashlib.sha1(data).hexdigest() != m.content_hash:
        raise PublishError("Nội dung tải về không khớp tệp trên Moodle – hãy đồng bộ lại lớp nguồn")
    return data
