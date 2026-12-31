"""受講生・出欠情報の登録、検索、出席率の計算などの業務ロジック(設計書 5.2 参照)。"""

from .models import ATTENDANCE_STATUSES, AttendanceRecord, Student, db


def add_student(student_id: str, name: str) -> Student:
    """受講生を登録する(要件定義書 F2)。"""
    if not student_id:
        raise ValueError("学籍番号を入力してください")
    if not name:
        raise ValueError("氏名を入力してください")
    if exists_student(student_id):
        raise ValueError("すでに登録されています")
    student = Student(student_id=student_id, name=name)
    db.session.add(student)
    db.session.commit()
    return student


def exists_student(student_id: str) -> bool:
    """指定した学籍番号が登録済みか判定する。"""
    return Student.query.filter_by(student_id=student_id).first() is not None


def record_attendance(student_id: str, date, status: str, reason: str | None = None):
    """出欠を1件記録する(要件定義書 F3, F6, F10, F11)。"""
    if not student_id:
        raise ValueError("学籍番号を入力してください")
    if not exists_student(student_id):
        raise ValueError("登録されていません")
    if date is None:
        raise ValueError("日付の形式が正しくありません")
    if status not in ATTENDANCE_STATUSES:
        raise ValueError("出欠区分が正しくありません")
    # 欠席以外のときは理由を保持しない
    record = AttendanceRecord(
        student_id=student_id,
        date=date,
        status=status,
        reason=reason if status == "欠席" else None,
    )
    db.session.add(record)
    db.session.commit()
    return record


def search_by_student_id(student_id: str):
    """学籍番号で出欠記録を検索する(要件定義書 F8)。"""
    return (
        AttendanceRecord.query.filter_by(student_id=student_id)
        .order_by(AttendanceRecord.date)
        .all()
    )


def search_by_date(date):
    """日付で出欠記録を検索する(要件定義書 F9)。"""
    return AttendanceRecord.query.filter_by(date=date).all()


def calculate_attendance_rate(student_id: str) -> float:
    """出席率(出席+遅刻の割合)を計算する(要件定義書 F7)。"""
    records = AttendanceRecord.query.filter_by(student_id=student_id).all()
    if not records:
        return 0.0
    present_or_late = sum(1 for r in records if r.status in ("出席", "遅刻"))
    return round(present_or_late / len(records) * 1000) / 10


def list_all_attendance():
    """出欠記録の一覧を返す(要件定義書 F4)。"""
    return AttendanceRecord.query.order_by(AttendanceRecord.date.desc()).all()


def list_all_students():
    """受講生の一覧を返す(要件定義書 F5)。"""
    return Student.query.order_by(Student.student_id).all()
