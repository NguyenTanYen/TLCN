from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import text
from sqlalchemy.orm import Session

from .database import get_db
from .models import ClassSection, DepartmentHead, Exam, User
from .security import decode_token

bearer = HTTPBearer(auto_error=False)


def current_user(cred: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)) -> User:
    if not cred:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Chưa đăng nhập")
    try:
        data = decode_token(cred.credentials)
    except Exception:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Phiên đăng nhập không hợp lệ hoặc đã hết hạn")
    user = db.get(User, int(data["sub"]))
    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Tài khoản không tồn tại hoặc bị khóa")
    return user


def require(*roles: str):
    def dep(user: User = Depends(current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Không có quyền thực hiện chức năng này")
        return user
    return dep


academic_user = require("admin", "lecturer", "student")


def head_department(db: Session, user: User, *, lock: bool = False) -> int:
    assignment = db.get(DepartmentHead, user.id, with_for_update=lock)
    if user.role != "department_head" or assignment is None:
        raise HTTPException(403, "Tài khoản chưa được giao bộ môn phụ trách")
    return assignment.department_id


LECTURER_ONLY_MSG = ("Soạn câu hỏi, ra đề và chấm bài là việc của giảng viên phụ trách – "
                     "tài khoản Bộ môn chỉ xem và giám sát kết quả")


def lecturer_only(user: User = Depends(current_user)) -> User:
    if user.role != "lecturer":
        raise HTTPException(status.HTTP_403_FORBIDDEN, LECTURER_ONLY_MSG)
    return user


def check_section_access(db: Session, user: User, cs_id: int) -> ClassSection:
    cs = db.get(ClassSection, cs_id)
    if not cs:
        raise HTTPException(404, "Không tìm thấy lớp học phần")
    if user.role != "admin" and (user.role != "lecturer" or not user.lecturer or cs.lecturer_id != user.lecturer.id):
        raise HTTPException(403, "Bạn không phụ trách lớp học phần này")
    return cs


def check_course_access(db: Session, user: User, course_id: int) -> None:
    from sqlalchemy import text
    if not db.execute(text("SELECT 1 FROM courses WHERE id=:c"), {"c": course_id}).scalar():
        raise HTTPException(404, "Không tìm thấy môn học")
    if user.role == "admin":
        return
    lid = user.lecturer.id if user.lecturer else None
    ok = lid and db.execute(text("""SELECT 1 FROM class_sections WHERE course_id=:c AND lecturer_id=:l
                                    UNION SELECT 1 FROM assessment_assignments WHERE course_id=:c AND (lecturer_id=:l OR all_supervisors=1) LIMIT 1"""),
                            {"c": course_id, "l": lid}).scalar()
    if not ok:
        raise HTTPException(403, "Bạn không phụ trách môn học này")


def get_exam_for(db: Session, user: User, exam_id: int, allow_template: bool = False) -> Exam:
    exam = db.get(Exam, exam_id)
    if not exam:
        raise HTTPException(404, "Không tìm thấy bài kiểm tra")
    if exam.class_section_id is None:
        check_course_access(db, user, exam.course_id)
        if not allow_template:
            raise HTTPException(409, "Đây là đề của môn, chưa giao cho lớp học phần – hãy bấm \"Giao cho lớp HP / Xuất\" để chọn lớp trước")
        return exam
    check_section_access(db, user, exam.class_section_id)
    return exam


def require_reviewed_paper(db: Session, exam: Exam) -> None:
    if exam.exam_type != "paper" or exam.moodle_offlinequiz_id:
        return
    db.refresh(exam, with_for_update=True)
    if db.execute(text("SELECT id FROM scan_sheets WHERE exam_id=:e AND status='review' LIMIT 1 FOR UPDATE"),
                  {"e": exam.id}).scalar() is not None:
        raise HTTPException(409, "Còn phiếu chờ soát. Hãy sửa hoặc xóa phiếu trước khi chốt kết quả.")


def check_moodle_course(db: Session, user: User, cs: ClassSection, course_id: int) -> None:
    from .services import moodle
    check_moodle_identity(db, user)
    if cs.moodle_course_id and int(cs.moodle_course_id) != int(course_id):
        raise HTTPException(409, f"Lớp học phần đã gắn với khóa học Moodle {cs.moodle_course_id}")
    if not moodle.moodle_available():
        raise HTTPException(502, "Lỗi kết nối LMS: không đọc được CSDL Moodle")
    if not moodle.course_exists(db, course_id):
        raise HTTPException(404, f"Không có khóa học Moodle id = {course_id}")
    other = db.execute(text("SELECT section_code FROM class_sections WHERE moodle_course_id=:m AND id<>:cs"),
                       {"m": course_id, "cs": cs.id}).scalar()
    if other:
        raise HTTPException(409, f"Khóa học Moodle {course_id} đã gắn với lớp học phần {other}")
    if user.role != "admin" and not moodle.is_course_teacher(db, user.lms_username, course_id):
        raise HTTPException(403, f"Tài khoản {user.lms_username} không phải giảng viên của khóa học Moodle {course_id}")


def check_moodle_identity(db: Session, user: User) -> None:
    from .services import moodle
    lec = user.lecturer
    if not lec or lec.moodle_identity_verified is None:
        return
    if lec.moodle_identity_verified and moodle.moodle_available():
        identity = db.execute(text(f"""SELECT 1 FROM {moodle._t('user')}
            WHERE username=:u AND idnumber=:code AND email=:email AND deleted=0 AND suspended=0 LIMIT 1"""),
            {"u": user.lms_username, "code": lec.lecturer_code, "email": user.email}).scalar()
        if identity:
            return
    raise HTTPException(409, "Cần xác minh lại tài khoản giảng viên trên Moodle")
