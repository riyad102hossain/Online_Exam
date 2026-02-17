"""
Application enums
"""
from enum import Enum


class UserRole(str, Enum):
    """User role enumeration"""
    ADMIN = "ADMIN"
    STUDENT = "STUDENT"


class QuestionType(str, Enum):
    """Question type enumeration"""
    SINGLE_CHOICE = "SINGLE_CHOICE"
    MULTI_CHOICE = "MULTI_CHOICE"
    TEXT = "TEXT"
    IMAGE_UPLOAD = "IMAGE_UPLOAD"


class ExamAttemptStatus(str, Enum):
    """Exam attempt status enumeration"""
    IN_PROGRESS = "IN_PROGRESS"
    SUBMITTED = "SUBMITTED"
    EXPIRED = "EXPIRED"

