"""
Unit tests for Excel parser service
"""
import pytest
import pandas as pd
from pathlib import Path
import tempfile
import os

from app.services.excel_parser import excel_parser_service
from app.utils.enums import QuestionType


@pytest.mark.asyncio
async def test_parse_valid_excel():
    """Test parsing a valid Excel file"""
    # Create test Excel data
    data = {
        "title": ["What is 2+2?", "Select all even numbers"],
        "description": ["Basic math", "Number theory"],
        "complexity": ["Class 1", "Class 2"],
        "type": ["SINGLE_CHOICE", "MULTI_CHOICE"],
        "options": ['["2","3","4","5"]', '["1","2","3","4"]'],
        "correct_answers": ['4', '["2","4"]'],
        "max_score": [1, 2],
        "tags": ["math,basic", "math,logic"]
    }
    
    df = pd.DataFrame(data)
    
    # Save to temporary Excel file
    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
        df.to_excel(tmp.name, index=False, engine='openpyxl')
        tmp_path = tmp.name
    
    try:
        # Parse Excel
        result = await excel_parser_service.parse_excel(tmp_path)
        
        # Assertions
        assert result.total_rows == 2
        assert result.valid_count == 2
        assert result.error_count == 0
        assert len(result.valid_questions) == 2
        assert len(result.errors) == 0
        
        # Check first question
        q1 = result.valid_questions[0]
        assert q1.title == "What is 2+2?"
        assert q1.type == QuestionType.SINGLE_CHOICE
        assert q1.options == ["2", "3", "4", "5"]
        assert q1.correct_answers == "4"
        assert q1.max_score == 1
        
        # Check second question
        q2 = result.valid_questions[1]
        assert q2.title == "Select all even numbers"
        assert q2.type == QuestionType.MULTI_CHOICE
        assert q2.options == ["1", "2", "3", "4"]
        assert q2.correct_answers == ["2", "4"]
        assert q2.max_score == 2
        
    finally:
        # Clean up
        os.unlink(tmp_path)


@pytest.mark.asyncio
async def test_parse_excel_missing_columns():
    """Test parsing Excel with missing required columns"""
    # Create Excel with missing columns
    data = {
        "title": ["Question 1"],
        "complexity": ["Class 1"],
        # Missing 'type' column
    }
    
    df = pd.DataFrame(data)
    
    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
        df.to_excel(tmp.name, index=False, engine='openpyxl')
        tmp_path = tmp.name
    
    try:
        result = await excel_parser_service.parse_excel(tmp_path)
        
        # Should report missing columns
        assert result.error_count == 1
        assert result.valid_count == 0
        assert "Missing required columns" in result.errors[0]["error"]
        
    finally:
        os.unlink(tmp_path)


@pytest.mark.asyncio
async def test_parse_excel_invalid_question_type():
    """Test parsing Excel with invalid question type"""
    data = {
        "title": ["Question 1"],
        "description": ["Test"],
        "complexity": ["Class 1"],
        "type": ["INVALID_TYPE"],  # Invalid type
        "options": ['["A","B"]'],
        "correct_answers": ['"A"'],
        "max_score": [1],
        "tags": ["test"]
    }
    
    df = pd.DataFrame(data)
    
    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
        df.to_excel(tmp.name, index=False, engine='openpyxl')
        tmp_path = tmp.name
    
    try:
        result = await excel_parser_service.parse_excel(tmp_path)
        
        # Should report invalid question type
        assert result.error_count == 1
        assert result.valid_count == 0
        assert "Invalid question type" in result.errors[0]["error"]
        
    finally:
        os.unlink(tmp_path)


@pytest.mark.asyncio
async def test_parse_excel_missing_title():
    """Test parsing Excel with missing title"""
    data = {
        "title": [""],  # Empty title
        "description": ["Test"],
        "complexity": ["Class 1"],
        "type": ["SINGLE_CHOICE"],
        "options": ['["A","B"]'],
        "correct_answers": ['A'],
        "max_score": [1],
        "tags": ["test"]
    }
    
    df = pd.DataFrame(data)
    
    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
        df.to_excel(tmp.name, index=False, engine='openpyxl')
        tmp_path = tmp.name
    
    try:
        result = await excel_parser_service.parse_excel(tmp_path)
        
        # Should report missing title
        assert result.error_count == 1
        assert result.valid_count == 0
        assert "Title is required" in result.errors[0]["error"]
        
    finally:
        os.unlink(tmp_path)


@pytest.mark.asyncio
async def test_parse_excel_invalid_json():
    """Test parsing Excel with invalid JSON in options"""
    data = {
        "title": ["Question 1"],
        "description": ["Test"],
        "complexity": ["Class 1"],
        "type": ["SINGLE_CHOICE"],
        "options": ['invalid json'],  # Invalid JSON
        "correct_answers": ['A'],
        "max_score": [1],
        "tags": ["test"]
    }
    
    df = pd.DataFrame(data)
    
    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
        df.to_excel(tmp.name, index=False, engine='openpyxl')
        tmp_path = tmp.name
    
    try:
        result = await excel_parser_service.parse_excel(tmp_path)
        
        # Should report JSON error
        assert result.error_count == 1
        assert result.valid_count == 0
        
    finally:
        os.unlink(tmp_path)


@pytest.mark.asyncio
async def test_parse_excel_partial_valid():
    """Test parsing Excel with some valid and some invalid rows"""
    data = {
        "title": ["Valid question", ""],  # Second has no title
        "description": ["Test", "Test"],
        "complexity": ["Class 1", "Class 1"],
        "type": ["SINGLE_CHOICE", "SINGLE_CHOICE"],
        "options": ['["A","B"]', '["A","B"]'],
        "correct_answers": ['A', 'A'],
        "max_score": [1, 1],
        "tags": ["test", "test"]
    }
    
    df = pd.DataFrame(data)
    
    with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
        df.to_excel(tmp.name, index=False, engine='openpyxl')
        tmp_path = tmp.name
    
    try:
        result = await excel_parser_service.parse_excel(tmp_path)
        
        # Should have one valid and one error
        assert result.total_rows == 2
        assert result.valid_count == 1
        assert result.error_count == 1
        assert len(result.valid_questions) == 1
        assert len(result.errors) == 1
        
    finally:
        os.unlink(tmp_path)

