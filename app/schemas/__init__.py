"""
Pydantic schemas
"""
from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserInDB,
)
from app.schemas.auth import (
    Token,
    TokenPayload,
    LoginRequest,
    RefreshTokenRequest,
)
from app.schemas.question import (
    QuestionCreate,
    QuestionUpdate,
    QuestionResponse,
    QuestionDetailResponse,
    QuestionListResponse,
    ExcelImportPreview,
    ExcelImportResult,
)
from app.schemas.exam import (
    ExamCreate,
    ExamUpdate,
    ExamResponse,
    ExamDetailResponse,
    ExamListResponse,
    ExamQuestionAdd,
    ExamPublishResponse,
)
from app.schemas.exam_attempt import (
    ExamAttemptCreate,
    ExamAttemptResponse,
    ExamAttemptDetailResponse,
    ExamAttemptWithQuestionsResponse,
    ExamSubmitResponse,
)
from app.schemas.answer import (
    AnswerCreate,
    AnswerUpdate,
    AnswerResponse,
    AnswerGradeRequest,
    AnswerGradeResponse,
)

__all__ = [
    # User
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserInDB",
    # Auth
    "Token",
    "TokenPayload",
    "LoginRequest",
    "RefreshTokenRequest",
    # Question
    "QuestionCreate",
    "QuestionUpdate",
    "QuestionResponse",
    "QuestionDetailResponse",
    "QuestionListResponse",
    "ExcelImportPreview",
    "ExcelImportResult",
    # Exam
    "ExamCreate",
    "ExamUpdate",
    "ExamResponse",
    "ExamDetailResponse",
    "ExamListResponse",
    "ExamQuestionAdd",
    "ExamPublishResponse",
    # ExamAttempt
    "ExamAttemptCreate",
    "ExamAttemptResponse",
    "ExamAttemptDetailResponse",
    "ExamAttemptWithQuestionsResponse",
    "ExamSubmitResponse",
    # Answer
    "AnswerCreate",
    "AnswerUpdate",
    "AnswerResponse",
    "AnswerGradeRequest",
    "AnswerGradeResponse",
]

