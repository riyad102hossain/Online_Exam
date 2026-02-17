"""
Unit tests for multi-choice question grading
"""
import pytest
from uuid import uuid4

from app.services.grading_service import grading_service
from app.models.question import Question
from app.models.answer import Answer
from app.utils.enums import QuestionType


def test_grade_multi_choice_all_correct():
    """Test grading when all answers are correct"""
    question = Question(
        id=uuid4(),
        title="Select all even numbers",
        complexity="Class 2",
        type=QuestionType.MULTI_CHOICE,
        options=["1", "2", "3", "4"],
        correct_answers=["2", "4"],
        max_score=2,
        created_by=uuid4()
    )
    
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value=["2", "4"],
        answered_at=None
    )
    
    is_correct, score = grading_service.grade_answer(question, answer, question_score=2)
    
    assert is_correct is True
    assert score == 2


def test_grade_multi_choice_all_wrong():
    """Test grading when all answers are wrong"""
    question = Question(
        id=uuid4(),
        title="Select all even numbers",
        complexity="Class 2",
        type=QuestionType.MULTI_CHOICE,
        options=["1", "2", "3", "4"],
        correct_answers=["2", "4"],
        max_score=2,
        created_by=uuid4()
    )
    
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value=["1", "3"],  # All wrong
        answered_at=None
    )
    
    is_correct, score = grading_service.grade_answer(question, answer, question_score=2)
    
    assert is_correct is False
    assert score == 0


def test_grade_multi_choice_partial_correct():
    """Test grading with partial credit for partially correct answers"""
    question = Question(
        id=uuid4(),
        title="Select all even numbers",
        complexity="Class 2",
        type=QuestionType.MULTI_CHOICE,
        options=["1", "2", "3", "4"],
        correct_answers=["2", "4"],
        max_score=10,
        created_by=uuid4()
    )
    
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value=["2"],  # Only one correct out of two
        answered_at=None
    )
    
    # With partial credit enabled (default)
    is_correct, score = grading_service._grade_multi_choice(
        question,
        answer,
        question_score=10,
        partial_credit=True
    )
    
    assert is_correct is False
    # Score should be: (1 correct - 0 wrong) / 2 total * 10 = 5
    assert score == 5


def test_grade_multi_choice_extra_selections():
    """Test grading when student selects extra wrong answers"""
    question = Question(
        id=uuid4(),
        title="Select all even numbers",
        complexity="Class 2",
        type=QuestionType.MULTI_CHOICE,
        options=["1", "2", "3", "4"],
        correct_answers=["2", "4"],
        max_score=10,
        created_by=uuid4()
    )
    
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value=["2", "4", "3"],  # Two correct, one wrong
        answered_at=None
    )
    
    is_correct, score = grading_service._grade_multi_choice(
        question,
        answer,
        question_score=10,
        partial_credit=True
    )
    
    assert is_correct is False
    # Score: (2 correct - 1 wrong) / 2 total * 10 = 5
    assert score == 5


def test_grade_multi_choice_no_answer():
    """Test grading when no answer is provided"""
    question = Question(
        id=uuid4(),
        title="Select all even numbers",
        complexity="Class 2",
        type=QuestionType.MULTI_CHOICE,
        options=["1", "2", "3", "4"],
        correct_answers=["2", "4"],
        max_score=2,
        created_by=uuid4()
    )
    
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value=None,
        answered_at=None
    )
    
    is_correct, score = grading_service.grade_answer(question, answer, question_score=2)
    
    assert is_correct is False
    assert score == 0


def test_grade_multi_choice_no_partial_credit():
    """Test grading without partial credit (all or nothing)"""
    question = Question(
        id=uuid4(),
        title="Select all even numbers",
        complexity="Class 2",
        type=QuestionType.MULTI_CHOICE,
        options=["1", "2", "3", "4"],
        correct_answers=["2", "4"],
        max_score=10,
        created_by=uuid4()
    )
    
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value=["2"],  # Only one correct
        answered_at=None
    )
    
    # Without partial credit
    is_correct, score = grading_service._grade_multi_choice(
        question,
        answer,
        question_score=10,
        partial_credit=False
    )
    
    assert is_correct is False
    assert score == 0


def test_grade_multi_choice_order_independent():
    """Test that answer order doesn't matter"""
    question = Question(
        id=uuid4(),
        title="Select all even numbers",
        complexity="Class 2",
        type=QuestionType.MULTI_CHOICE,
        options=["1", "2", "3", "4"],
        correct_answers=["2", "4"],
        max_score=2,
        created_by=uuid4()
    )
    
    # Different order
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value=["4", "2"],  # Reversed order
        answered_at=None
    )
    
    is_correct, score = grading_service.grade_answer(question, answer, question_score=2)
    
    assert is_correct is True
    assert score == 2


def test_grade_multi_choice_minimum_score():
    """Test that score cannot be negative"""
    question = Question(
        id=uuid4(),
        title="Question",
        complexity="Class 2",
        type=QuestionType.MULTI_CHOICE,
        options=["A", "B", "C", "D"],
        correct_answers=["A"],
        max_score=10,
        created_by=uuid4()
    )
    
    # Student selects many wrong answers
    answer = Answer(
        id=uuid4(),
        attempt_id=uuid4(),
        question_id=question.id,
        answer_value=["B", "C", "D"],  # All wrong
        answered_at=None
    )
    
    is_correct, score = grading_service._grade_multi_choice(
        question,
        answer,
        question_score=10,
        partial_credit=True
    )
    
    assert is_correct is False
    assert score == 0  # Should not be negative

