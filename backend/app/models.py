from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (JSON, BigInteger, Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, LargeBinary, Numeric,
                        SmallInteger, String, Table, Text, func)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    moodle_username: Mapped[Optional[str]] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[Optional[str]] = mapped_column(String(150))
    role: Mapped[str] = mapped_column(String(20))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    lecturer: Mapped[Optional["Lecturer"]] = relationship(back_populates="user", uselist=False, foreign_keys="Lecturer.user_id")
    student: Mapped[Optional["Student"]] = relationship(back_populates="user", uselist=False)

    @property
    def lms_username(self) -> str:
        return self.moodle_username or self.username


class Department(Base):
    __tablename__ = "departments"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), unique=True)


class DepartmentHead(Base):
    __tablename__ = "department_heads"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))


class Lecturer(Base):
    __tablename__ = "lecturers"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    lecturer_code: Mapped[str] = mapped_column(String(20))
    full_name: Mapped[str] = mapped_column(String(100))
    department: Mapped[Optional[str]] = mapped_column(String(150))
    department_id: Mapped[Optional[int]] = mapped_column(ForeignKey("departments.id"))
    contact_email: Mapped[Optional[str]] = mapped_column(String(150))
    account_issued_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    moodle_identity_verified: Mapped[Optional[bool]] = mapped_column(Boolean)
    user: Mapped[Optional[User]] = relationship(back_populates="lecturer", foreign_keys=[user_id])


class Student(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    student_code: Mapped[str] = mapped_column(String(100))
    full_name: Mapped[str] = mapped_column(String(100))
    class_name: Mapped[Optional[str]] = mapped_column(String(50))
    moodle_user_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    program_id: Mapped[Optional[int]] = mapped_column(ForeignKey("programs.id", ondelete="SET NULL"))
    user: Mapped[Optional[User]] = relationship(back_populates="student")


class Semester(Base):
    __tablename__ = "semesters"
    id: Mapped[int] = mapped_column(primary_key=True)
    academic_year: Mapped[str] = mapped_column(String(9))
    term: Mapped[int] = mapped_column(SmallInteger)
    name: Mapped[str] = mapped_column(String(50))
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)


class Program(Base):
    __tablename__ = "programs"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(20))
    name: Mapped[str] = mapped_column(String(255))
    level: Mapped[str] = mapped_column(String(20), default="Đại học")
    department: Mapped[Optional[str]] = mapped_column(String(150))
    target_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=75)
    name_en: Mapped[Optional[str]] = mapped_column(String(255))
    faculty: Mapped[Optional[str]] = mapped_column(String(150))
    major_code: Mapped[Optional[str]] = mapped_column(String(20))
    cohort_year: Mapped[Optional[int]] = mapped_column(SmallInteger)
    total_credits: Mapped[Optional[int]] = mapped_column(SmallInteger)
    decision_no: Mapped[Optional[str]] = mapped_column(String(100))
    objective: Mapped[Optional[str]] = mapped_column(Text)
    plos: Mapped[list["PLO"]] = relationship(back_populates="program", order_by="PLO.plo_code")


class PLO(Base):
    __tablename__ = "plos"
    id: Mapped[int] = mapped_column(primary_key=True)
    program_id: Mapped[int] = mapped_column(ForeignKey("programs.id"))
    group_no: Mapped[int] = mapped_column(SmallInteger)
    plo_code: Mapped[str] = mapped_column(String(10))
    description: Mapped[str] = mapped_column(Text)
    target_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=75)
    competency_level: Mapped[Optional[int]] = mapped_column(SmallInteger)
    plo_type: Mapped[Optional[str]] = mapped_column(String(30))
    program: Mapped[Program] = relationship(back_populates="plos")
    pis: Mapped[list["PerformanceIndicator"]] = relationship(back_populates="plo", order_by="PerformanceIndicator.pi_code")
    measurement_plans: Mapped[list["PLOMeasurementPlan"]] = relationship(order_by="PLOMeasurementPlan.round_no")


class PLOMeasurementPlan(Base):
    __tablename__ = "plo_measurement_plans"
    plo_id: Mapped[int] = mapped_column(ForeignKey("plos.id"), primary_key=True)
    round_no: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    academic_year: Mapped[str] = mapped_column(String(9))
    target_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2))


class PerformanceIndicator(Base):
    __tablename__ = "performance_indicators"
    id: Mapped[int] = mapped_column(primary_key=True)
    plo_id: Mapped[int] = mapped_column(ForeignKey("plos.id"))
    pi_code: Mapped[str] = mapped_column(String(10))
    description: Mapped[str] = mapped_column(Text)
    competency_level: Mapped[Optional[int]] = mapped_column(SmallInteger)
    plo: Mapped[PLO] = relationship(back_populates="pis")


class ProgramCourse(Base):
    __tablename__ = "program_courses"
    program_id: Mapped[int] = mapped_column(ForeignKey("programs.id"), primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), primary_key=True)
    semester_no: Mapped[Optional[int]] = mapped_column(SmallInteger)
    knowledge_block: Mapped[Optional[str]] = mapped_column(String(150))
    is_elective: Mapped[bool] = mapped_column(Boolean, default=False)


class PICourse(Base):
    __tablename__ = "pi_courses"
    pi_id: Mapped[int] = mapped_column(ForeignKey("performance_indicators.id"), primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), primary_key=True)
    level: Mapped[Optional[str]] = mapped_column(String(2))


class Course(Base):
    __tablename__ = "courses"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_code: Mapped[str] = mapped_column(String(20))
    course_name: Mapped[str] = mapped_column(String(255))
    credits: Mapped[int] = mapped_column(SmallInteger)
    clo_target_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=75)
    credits_theory: Mapped[Optional[int]] = mapped_column(SmallInteger)
    credits_practice: Mapped[Optional[int]] = mapped_column(SmallInteger)
    course_structure: Mapped[Optional[str]] = mapped_column(String(30))
    prerequisites: Mapped[Optional[str]] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(Text)
    managing_unit: Mapped[str] = mapped_column(String(150), default="Khoa Công nghệ Thông tin", server_default="Khoa Công nghệ Thông tin")
    department_id: Mapped[Optional[int]] = mapped_column(ForeignKey("departments.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    clos: Mapped[list["CLO"]] = relationship(back_populates="course", order_by="CLO.clo_code")
    outlines: Mapped[list["CourseOutline"]] = relationship(order_by="CourseOutline.chapter_number")
    syllabi: Mapped[list["CourseSyllabus"]] = relationship(back_populates="course", order_by="CourseSyllabus.version_no",
                                                           cascade="all, delete-orphan")


class CourseOutline(Base):
    __tablename__ = "course_outlines"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"))
    chapter_number: Mapped[int] = mapped_column(SmallInteger)
    chapter_name: Mapped[str] = mapped_column(String(255))
    content: Mapped[Optional[str]] = mapped_column(Text)
    theory_hours: Mapped[Optional[int]] = mapped_column(SmallInteger)
    practice_hours: Mapped[Optional[int]] = mapped_column(SmallInteger)
    teaching_activities: Mapped[Optional[str]] = mapped_column(Text)
    clos: Mapped[list["CLO"]] = relationship(secondary="outline_clos", order_by="CLO.clo_code")


class BloomLevel(Base):
    __tablename__ = "bloom_levels"
    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    code: Mapped[str] = mapped_column(String(20))
    name_vi: Mapped[str] = mapped_column(String(50))


class CLO(Base):
    __tablename__ = "clos"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"))
    clo_code: Mapped[str] = mapped_column(String(10))
    description: Mapped[str] = mapped_column(Text)
    source_reference: Mapped[Optional[str]] = mapped_column(String(500))
    bloom_level_id: Mapped[Optional[int]] = mapped_column(ForeignKey("bloom_levels.id"))
    course: Mapped[Course] = relationship(back_populates="clos")
    pi_links: Mapped[list["CLOPIMapping"]] = relationship(back_populates="clo", cascade="all, delete-orphan")


class CLOPLOMapping(Base):
    __tablename__ = "clo_plo_mapping"
    clo_id: Mapped[int] = mapped_column(ForeignKey("clos.id"), primary_key=True)
    plo_id: Mapped[int] = mapped_column(ForeignKey("plos.id"), primary_key=True)
    level: Mapped[str] = mapped_column(String(1))


class CLOPIMapping(Base):
    __tablename__ = "clo_pi_mapping"
    clo_id: Mapped[int] = mapped_column(ForeignKey("clos.id"), primary_key=True)
    pi_id: Mapped[int] = mapped_column(ForeignKey("performance_indicators.id"), primary_key=True)
    level: Mapped[str] = mapped_column(String(1), default="R")
    source_reference: Mapped[Optional[str]] = mapped_column(String(500))
    clo: Mapped[CLO] = relationship(back_populates="pi_links")
    pi: Mapped["PerformanceIndicator"] = relationship()


outline_clos = Table("outline_clos", Base.metadata,
                     Column("outline_id", ForeignKey("course_outlines.id"), primary_key=True),
                     Column("clo_id", ForeignKey("clos.id"), primary_key=True))
syllabus_assessment_clos = Table("syllabus_assessment_clos", Base.metadata,
                                 Column("assessment_id", ForeignKey("syllabus_assessments.id"), primary_key=True),
                                 Column("clo_id", ForeignKey("clos.id"), primary_key=True))


class CourseSyllabus(Base):
    __tablename__ = "course_syllabi"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"))
    version_no: Mapped[int] = mapped_column(SmallInteger, default=1)
    english_name: Mapped[Optional[str]] = mapped_column(String(255))
    self_study_hours: Mapped[Optional[int]] = mapped_column(SmallInteger)
    objectives: Mapped[Optional[str]] = mapped_column(Text)
    teaching_methods: Mapped[Optional[str]] = mapped_column(Text)
    course_policy: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(10), default="draft")
    effective_semester_id: Mapped[Optional[int]] = mapped_column(ForeignKey("semesters.id"))
    approved_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    updated_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
    course: Mapped[Course] = relationship(back_populates="syllabi")
    references: Mapped[list["SyllabusReference"]] = relationship(
        cascade="all, delete-orphan", order_by=lambda: [SyllabusReference.ref_type, SyllabusReference.sort_order])
    assessments: Mapped[list["SyllabusAssessment"]] = relationship(cascade="all, delete-orphan",
                                                                   order_by="SyllabusAssessment.sort_order")


class SyllabusReference(Base):
    __tablename__ = "syllabus_references"
    id: Mapped[int] = mapped_column(primary_key=True)
    syllabus_id: Mapped[int] = mapped_column(ForeignKey("course_syllabi.id"))
    ref_type: Mapped[str] = mapped_column(String(10), default="main")
    citation: Mapped[str] = mapped_column(Text)
    sort_order: Mapped[int] = mapped_column(SmallInteger, default=1)


class SyllabusAssessment(Base):
    __tablename__ = "syllabus_assessments"
    id: Mapped[int] = mapped_column(primary_key=True)
    syllabus_id: Mapped[int] = mapped_column(ForeignKey("course_syllabi.id"))
    component_code: Mapped[str] = mapped_column(String(10))
    name: Mapped[str] = mapped_column(String(255))
    method: Mapped[Optional[str]] = mapped_column(String(150))
    timing: Mapped[Optional[str]] = mapped_column(String(100))
    weight_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    sort_order: Mapped[int] = mapped_column(SmallInteger, default=1)
    clos: Mapped[list["CLO"]] = relationship(secondary="syllabus_assessment_clos", order_by="CLO.clo_code")


class CLOAssessmentPlan(Base):
    __tablename__ = "clo_assessment_plans"
    id: Mapped[int] = mapped_column(primary_key=True)
    clo_id: Mapped[int] = mapped_column(ForeignKey("clos.id"))
    semester_id: Mapped[int] = mapped_column(ForeignKey("semesters.id"))
    assessments_text: Mapped[Optional[str]] = mapped_column(String(255))
    evidence_type: Mapped[str] = mapped_column(String(10), default="final")
    method: Mapped[str] = mapped_column(String(100), default="Bài KT trắc nghiệm")
    cycle: Mapped[str] = mapped_column(String(30), default="1 lần/HK")
    pass_threshold_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=60)
    target_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=70)
    clo: Mapped[CLO] = relationship()


class PIAssessmentPlan(Base):
    __tablename__ = "pi_assessment_plans"
    id: Mapped[int] = mapped_column(primary_key=True)
    pi_id: Mapped[int] = mapped_column(ForeignKey("performance_indicators.id"))
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"))
    semester_id: Mapped[int] = mapped_column(ForeignKey("semesters.id"))
    method: Mapped[str] = mapped_column(String(150))
    cycle: Mapped[str] = mapped_column(String(30), default="2 năm/lần")
    target_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=75)
    lecturer_id: Mapped[Optional[int]] = mapped_column(ForeignKey("lecturers.id"))
    pi: Mapped[PerformanceIndicator] = relationship()
    course: Mapped[Course] = relationship()
    semester: Mapped[Semester] = relationship()
    lecturer: Mapped[Optional[Lecturer]] = relationship()


class PIPlanCLO(Base):
    __tablename__ = "pi_plan_clos"
    plan_id: Mapped[int] = mapped_column(ForeignKey("pi_assessment_plans.id"), primary_key=True)
    clo_id: Mapped[int] = mapped_column(ForeignKey("clos.id"), primary_key=True)


class AssessmentAssignment(Base):
    __tablename__ = "assessment_assignments"
    id: Mapped[int] = mapped_column(primary_key=True)
    semester_id: Mapped[int] = mapped_column(ForeignKey("semesters.id"))
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"))
    lecturer_id: Mapped[Optional[int]] = mapped_column(ForeignKey("lecturers.id"))
    all_supervisors: Mapped[bool] = mapped_column(Boolean, default=False)
    note: Mapped[Optional[str]] = mapped_column(String(255))


class ClassSection(Base):
    __tablename__ = "class_sections"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"))
    semester_id: Mapped[int] = mapped_column(ForeignKey("semesters.id"))
    lecturer_id: Mapped[int] = mapped_column(ForeignKey("lecturers.id"))
    section_code: Mapped[str] = mapped_column(String(30))
    moodle_course_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    process_grade_weights: Mapped[Optional[list[dict]]] = mapped_column(JSON)
    course: Mapped[Course] = relationship()
    semester: Mapped[Semester] = relationship()
    lecturer: Mapped[Lecturer] = relationship()


class Enrollment(Base):
    __tablename__ = "enrollments"
    class_section_id: Mapped[int] = mapped_column(ForeignKey("class_sections.id"), primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), primary_key=True)
    status: Mapped[str] = mapped_column(String(10), default="active")
    enrolled_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    student: Mapped[Student] = relationship()


class Question(Base):
    __tablename__ = "question_bank"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"))
    outline_id: Mapped[Optional[int]] = mapped_column(ForeignKey("course_outlines.id"))
    bloom_level_id: Mapped[Optional[int]] = mapped_column(ForeignKey("bloom_levels.id"))
    question_type: Mapped[str] = mapped_column(String(30), default="multichoice")
    content: Mapped[str] = mapped_column(Text)
    moodle_question_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    is_cancelled: Mapped[bool] = mapped_column(Boolean, default=False)
    cancel_reason: Mapped[Optional[str]] = mapped_column(String(255))
    created_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
    options: Mapped[list["QuestionOption"]] = relationship(order_by="QuestionOption.position", cascade="all, delete-orphan")
    clo_links: Mapped[list["QuestionCLO"]] = relationship(cascade="all, delete-orphan")
    outline: Mapped[Optional[CourseOutline]] = relationship()
    bloom: Mapped[BloomLevel] = relationship()


class QuestionOption(Base):
    __tablename__ = "question_options"
    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("question_bank.id"))
    position: Mapped[int] = mapped_column(SmallInteger)
    opt_label: Mapped[str] = mapped_column(String(1))
    content: Mapped[str] = mapped_column(Text)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    moodle_answer_id: Mapped[Optional[int]] = mapped_column(BigInteger)


class QuestionCLO(Base):
    __tablename__ = "question_clo_mapping"
    question_id: Mapped[int] = mapped_column(ForeignKey("question_bank.id"), primary_key=True)
    clo_id: Mapped[int] = mapped_column(ForeignKey("clos.id"), primary_key=True)
    weight: Mapped[Decimal] = mapped_column(Numeric(3, 2), default=1)
    clo: Mapped[CLO] = relationship()


class Exam(Base):
    __tablename__ = "exams"
    id: Mapped[int] = mapped_column(primary_key=True)
    class_section_id: Mapped[Optional[int]] = mapped_column(ForeignKey("class_sections.id"))
    course_id: Mapped[Optional[int]] = mapped_column(ForeignKey("courses.id"))
    exam_title: Mapped[str] = mapped_column(String(255))
    assessment_type: Mapped[str] = mapped_column(String(10), default="final")
    exam_type: Mapped[str] = mapped_column(String(10), default="online")
    exam_date: Mapped[Optional[date]] = mapped_column(Date)
    duration_minutes: Mapped[Optional[int]] = mapped_column(SmallInteger)
    max_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=10)
    moodle_quiz_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    moodle_offlinequiz_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(20), default="Draft")
    publish_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    moodle_results_state: Mapped[str | None] = mapped_column(String(10))
    review_mode: Mapped[str] = mapped_column(String(10), default="full")
    quiz_timeopen: Mapped[Optional[int]] = mapped_column(BigInteger)
    quiz_timeclose: Mapped[Optional[int]] = mapped_column(BigInteger)
    last_synced_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    counts_for_clo: Mapped[bool] = mapped_column(Boolean, default=True)
    parent_exam_id: Mapped[Optional[int]] = mapped_column(ForeignKey("exams.id"))
    target_students: Mapped[Optional[str]] = mapped_column(Text)
    paper_settings: Mapped[Optional[str]] = mapped_column(Text)
    source_exam_id: Mapped[Optional[int]] = mapped_column(ForeignKey("exams.id"))
    created_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    class_section: Mapped[Optional[ClassSection]] = relationship()
    course: Mapped[Optional["Course"]] = relationship()
    questions: Mapped[list["ExamQuestion"]] = relationship(order_by="ExamQuestion.order_index", cascade="all, delete-orphan")
    versions: Mapped[list["ExamVersion"]] = relationship(order_by="ExamVersion.version_code", cascade="all, delete-orphan")


class ExamQuestion(Base):
    __tablename__ = "exam_questions"
    exam_id: Mapped[int] = mapped_column(ForeignKey("exams.id"), primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("question_bank.id"), primary_key=True)
    order_index: Mapped[int] = mapped_column(SmallInteger)
    points: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=1)
    question: Mapped[Question] = relationship()


class ExamVersion(Base):
    __tablename__ = "exam_versions"
    id: Mapped[int] = mapped_column(primary_key=True)
    exam_id: Mapped[int] = mapped_column(ForeignKey("exams.id"))
    version_code: Mapped[str] = mapped_column(String(10))
    items: Mapped[list["ExamVersionQuestion"]] = relationship(order_by="ExamVersionQuestion.position", cascade="all, delete-orphan")


class ExamVersionQuestion(Base):
    __tablename__ = "exam_version_questions"
    version_id: Mapped[int] = mapped_column(ForeignKey("exam_versions.id"), primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("question_bank.id"), primary_key=True)
    position: Mapped[int] = mapped_column(SmallInteger)
    options: Mapped[list["ExamVersionOption"]] = relationship(
        order_by="ExamVersionOption.displayed_label", cascade="all, delete-orphan",
        primaryjoin="and_(ExamVersionQuestion.version_id == foreign(ExamVersionOption.version_id), "
                    "ExamVersionQuestion.question_id == foreign(ExamVersionOption.question_id))")


class ExamVersionOption(Base):
    __tablename__ = "exam_version_options"
    version_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    question_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    displayed_label: Mapped[str] = mapped_column(String(1), primary_key=True)
    option_id: Mapped[int] = mapped_column(ForeignKey("question_options.id"))


class ExamAttempt(Base):
    __tablename__ = "exam_attempts"
    id: Mapped[int] = mapped_column(primary_key=True)
    exam_id: Mapped[int] = mapped_column(ForeignKey("exams.id"))
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    version_id: Mapped[Optional[int]] = mapped_column(ForeignKey("exam_versions.id"))
    moodle_attempt_id: Mapped[Optional[int]] = mapped_column(BigInteger)
    source: Mapped[str] = mapped_column(String(10), default="moodle")
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(20))
    total_score: Mapped[Decimal] = mapped_column(Numeric(6, 2), default=0)
    time_limit_sec: Mapped[Optional[int]] = mapped_column(Integer)
    last_answer_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    finished_by_timeout: Mapped[Optional[bool]] = mapped_column(Boolean)
    is_makeup: Mapped[bool] = mapped_column(Boolean, default=False)
    grading_note: Mapped[Optional[str]] = mapped_column(String(500))
    student: Mapped[Student] = relationship()


class ItemResult(Base):
    __tablename__ = "item_level_results"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    attempt_id: Mapped[int] = mapped_column(ForeignKey("exam_attempts.id"))
    question_id: Mapped[int] = mapped_column(ForeignKey("question_bank.id"))
    selected_option_id: Mapped[Optional[int]] = mapped_column(ForeignKey("question_options.id"))
    response_status: Mapped[str] = mapped_column(String(20))
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    score_earned: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0)
    first_answer_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    last_answer_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    n_answer_saves: Mapped[Optional[int]] = mapped_column(SmallInteger)
    response_time_sec: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 1))


class ItemStatistic(Base):
    __tablename__ = "item_statistics"
    exam_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    question_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    n_students: Mapped[int] = mapped_column(Integer)
    p_value: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 4))
    di_value: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 4))
    computed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class AttemptCLOResult(Base):
    __tablename__ = "attempt_clo_results"
    attempt_id: Mapped[int] = mapped_column(ForeignKey("exam_attempts.id"), primary_key=True)
    clo_id: Mapped[int] = mapped_column(ForeignKey("clos.id"), primary_key=True)
    score_earned: Mapped[Decimal] = mapped_column(Numeric(6, 2))
    score_max: Mapped[Decimal] = mapped_column(Numeric(6, 2))
    score_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    is_achieved: Mapped[bool] = mapped_column(Boolean)


class CLOResult(Base):
    __tablename__ = "clo_results"
    class_section_id: Mapped[int] = mapped_column(ForeignKey("class_sections.id"), primary_key=True)
    clo_id: Mapped[int] = mapped_column(ForeignKey("clos.id"), primary_key=True)
    n_evaluated: Mapped[int] = mapped_column(Integer)
    n_achieved: Mapped[int] = mapped_column(Integer)
    achieved_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    target_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    is_achieved: Mapped[bool] = mapped_column(Boolean)
    analysis: Mapped[Optional[str]] = mapped_column(Text)
    improvement: Mapped[Optional[str]] = mapped_column(Text)
    computed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class PIResult(Base):
    __tablename__ = "pi_results"
    plan_id: Mapped[int] = mapped_column(ForeignKey("pi_assessment_plans.id"), primary_key=True)
    n_evaluated: Mapped[int] = mapped_column(Integer)
    n_achieved: Mapped[int] = mapped_column(Integer)
    achieved_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    target_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    is_achieved: Mapped[bool] = mapped_column(Boolean)
    computed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class PLOResult(Base):
    __tablename__ = "plo_results"
    plo_id: Mapped[int] = mapped_column(ForeignKey("plos.id"), primary_key=True)
    academic_year: Mapped[str] = mapped_column(String(9), primary_key=True)
    n_evaluated: Mapped[int] = mapped_column(Integer)
    n_achieved: Mapped[int] = mapped_column(Integer)
    achieved_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    target_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    is_achieved: Mapped[bool] = mapped_column(Boolean)
    data_summary: Mapped[Optional[str]] = mapped_column(Text)
    analysis: Mapped[Optional[str]] = mapped_column(Text)
    improvement_actions: Mapped[Optional[str]] = mapped_column(Text)
    improvement_results: Mapped[Optional[str]] = mapped_column(Text)
    evidence_tools: Mapped[Optional[str]] = mapped_column(Text)
    computed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class LearningPath(Base):
    __tablename__ = "personalized_learning_paths"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    attempt_id: Mapped[int] = mapped_column(ForeignKey("exam_attempts.id"))
    generated_date: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    diagnostic_summary: Mapped[Optional[str]] = mapped_column(Text)
    recommended_study_plan: Mapped[Optional[str]] = mapped_column(Text)
    items: Mapped[list["LearningPathItem"]] = relationship(order_by="LearningPathItem.priority", cascade="all, delete-orphan")


class LearningPathItem(Base):
    __tablename__ = "learning_path_items"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    path_id: Mapped[int] = mapped_column(ForeignKey("personalized_learning_paths.id"))
    clo_id: Mapped[int] = mapped_column(ForeignKey("clos.id"))
    outline_id: Mapped[Optional[int]] = mapped_column(ForeignKey("course_outlines.id"))
    priority: Mapped[int] = mapped_column(SmallInteger)
    gap_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    clo: Mapped[CLO] = relationship()
    outline: Mapped[Optional[CourseOutline]] = relationship()


class SyncRun(Base):
    __tablename__ = "sync_runs"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    exam_id: Mapped[int] = mapped_column(ForeignKey("exams.id"))
    kind: Mapped[str] = mapped_column(String(10), default="moodle")
    started_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(String(20), default="running")
    n_attempts: Mapped[Optional[int]] = mapped_column(Integer)
    n_absent: Mapped[Optional[int]] = mapped_column(Integer)
    message: Mapped[Optional[str]] = mapped_column(Text)


class SectionMaterial(Base):
    __tablename__ = "section_materials"
    id: Mapped[int] = mapped_column(primary_key=True)
    class_section_id: Mapped[int] = mapped_column(ForeignKey("class_sections.id"))
    source: Mapped[str] = mapped_column(String(10), default="upload")
    material_type: Mapped[str] = mapped_column(String(10), default="slide")
    title: Mapped[str] = mapped_column(String(255))
    title_custom: Mapped[bool] = mapped_column(Boolean, default=False)
    relevance_ok: Mapped[bool] = mapped_column(Boolean, default=False)
    origin_name: Mapped[Optional[str]] = mapped_column(String(255))
    origin_hash: Mapped[Optional[str]] = mapped_column(String(40))
    file_name: Mapped[str] = mapped_column(String(255))
    content_hash: Mapped[str] = mapped_column(String(40))
    file_size: Mapped[Optional[int]] = mapped_column(BigInteger)
    storage_path: Mapped[Optional[str]] = mapped_column(String(500))
    moodle_cmid: Mapped[Optional[int]] = mapped_column(BigInteger)
    moodle_file_url: Mapped[Optional[str]] = mapped_column(String(1000))
    moodle_timemodified: Mapped[Optional[int]] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(10), default="pending")
    error: Mapped[Optional[str]] = mapped_column(Text)
    n_pages: Mapped[Optional[int]] = mapped_column(Integer)
    added_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    indexed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    claimed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    embed_model: Mapped[Optional[str]] = mapped_column(String(120))
    vlm_model: Mapped[Optional[str]] = mapped_column(String(120))
    pages: Mapped[list["MaterialPage"]] = relationship(order_by="MaterialPage.page_no", cascade="all, delete-orphan",
                                                       passive_deletes=True)


class MaterialPage(Base):
    __tablename__ = "material_pages"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    material_id: Mapped[int] = mapped_column(ForeignKey("section_materials.id"))
    page_no: Mapped[int] = mapped_column(Integer)
    width: Mapped[Decimal] = mapped_column(Numeric(7, 1))
    height: Mapped[Decimal] = mapped_column(Numeric(7, 1))
    running_header: Mapped[Optional[str]] = mapped_column(Text)
    is_scanned: Mapped[bool] = mapped_column(Boolean, default=False)
    is_visual: Mapped[bool] = mapped_column(Boolean, default=False)


class MaterialPassage(Base):
    __tablename__ = "material_passages"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    material_id: Mapped[int] = mapped_column(ForeignKey("section_materials.id"))
    page_id: Mapped[int] = mapped_column(ForeignKey("material_pages.id"))
    seq: Mapped[int] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(String(8), default="text")
    title: Mapped[str] = mapped_column(String(255), default="")
    breadcrumb: Mapped[str] = mapped_column(String(1000), default="")
    level: Mapped[int] = mapped_column(SmallInteger, default=0)
    caption: Mapped[Optional[str]] = mapped_column(Text)
    body: Mapped[str] = mapped_column(Text)
    vlm_desc: Mapped[Optional[str]] = mapped_column(Text)
    is_code: Mapped[bool] = mapped_column(Boolean, default=False)
    bboxes: Mapped[list] = mapped_column(JSON)
    embedding: Mapped[Optional[bytes]] = mapped_column(LargeBinary, deferred=True)
    page: Mapped[MaterialPage] = relationship()


class MaterialExplanation(Base):
    __tablename__ = "material_explanations"
    id: Mapped[int] = mapped_column(primary_key=True)
    class_section_id: Mapped[int] = mapped_column(ForeignKey("class_sections.id"))
    question_id: Mapped[int] = mapped_column(ForeignKey("question_bank.id"))
    input_hash: Mapped[str] = mapped_column(String(40))
    model: Mapped[str] = mapped_column(String(120))
    text: Mapped[Optional[str]] = mapped_column(Text)
    sources: Mapped[list] = mapped_column(JSON)
    cited: Mapped[list] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    rejected_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    rejected_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))


class MaterialPageReview(Base):
    __tablename__ = "material_page_reviews"
    id: Mapped[int] = mapped_column(primary_key=True)
    class_section_id: Mapped[int] = mapped_column(ForeignKey("class_sections.id"))
    question_id: Mapped[int] = mapped_column(ForeignKey("question_bank.id"))
    material_id: Mapped[int] = mapped_column(ForeignKey("section_materials.id"))
    page_no: Mapped[int] = mapped_column(Integer)
    verdict: Mapped[str] = mapped_column(String(8))
    cosine: Mapped[Optional[float]] = mapped_column(Float)
    reviewed_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"))
    reviewed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
