"""
Unit tests for single-choice question grading
"""
import pytest
from uuid import uuid4

from app.services.grading_service import grading_service
from app.models.question import Question
from app.models.answer import Answer
from app.utils.enums import QuestionType


def test_grade_single_choice_correct():
    """Test grading a correct single-choice answer"""
    # Create question
    question = Question(
        id=uuid4(),
        title="What is 2+2?",
        complexity="Class 1",
        type=QuestionType.SINGLE_CHOICE,
        options=["2", "3", "4", "5"],
        correct_answers="4",
        max_score=1,
        created_by=uuid4()
    )
    
    # Create answer
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value="4",
        answered_at=None
    )
    
    # Grade
    is_correct, score = grading_service.grade_answer(question, answer, question_score=1)
    
    # Assertions
    assert is_correct is True
    assert score == 1


def test_grade_single_choice_incorrect():
    """Test grading an incorrect single-choice answer"""
    question = Question(
        id=uuid4(),
        title="What is 2+2?",
        complexity="Class 1",
        type=QuestionType.SINGLE_CHOICE,
        options=["2", "3", "4", "5"],
        correct_answers="4",
        max_score=1,
        created_by=uuid4()
    )
    
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value="3",  # Wrong answer
        answered_at=None
    )
    
    is_correct, score = grading_service.grade_answer(question, answer, question_score=1)
    
    assert is_correct is False
    assert score == 0


def test_grade_single_choice_no_answer():
    """Test grading when no answer is provided"""
    question = Question(
        id=uuid4(),
        title="What is 2+2?",
        complexity="Class 1",
        type=QuestionType.SINGLE_CHOICE,
        options=["2", "3", "4", "5"],
        correct_answers="4",
        max_score=1,
        created_by=uuid4()
    )
    
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value=None,  # No answer
        answered_at=None
    )
    
    is_correct, score = grading_service.grade_answer(question, answer, question_score=1)
    
    assert is_correct is False
    assert score == 0


def test_grade_single_choice_custom_score():
    """Test grading with custom score (not default 1)"""
    question = Question(
        id=uuid4(),
        title="Hard question",
        complexity="Class 5",
        type=QuestionType.SINGLE_CHOICE,
        options=["A", "B", "C", "D"],
        correct_answers="B",
        max_score=5,
        created_by=uuid4()
    )
    
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value="B",
        answered_at=None
    )
    
    # Grade with custom score of 10
    is_correct, score = grading_service.grade_answer(question, answer, question_score=10)
    
    assert is_correct is True
    assert score == 10


def test_grade_single_choice_case_sensitive():
    """Test that grading is case-sensitive (string comparison)"""
    question = Question(
        id=uuid4(),
        title="Question",
        complexity="Class 1",
        type=QuestionType.SINGLE_CHOICE,
        options=["apple", "Apple", "APPLE"],
        correct_answers="apple",
        max_score=1,
        created_by=uuid4()
    )
    
    # Test exact match
    answer_correct = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value="apple",
        answered_at=None
    )
    
    is_correct, score = grading_service.grade_answer(question, answer_correct, question_score=1)
    assert is_correct is True
    assert score == 1
    
    # Test different case
    answer_wrong = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value="Apple",
        answered_at=None
    )
    
    is_correct, score = grading_service.grade_answer(question, answer_wrong, question_score=1)
    assert is_correct is False
    assert score == 0

