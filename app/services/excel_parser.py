"""
Excel parsing and validation service
"""
import pandas as pd
from typing import Any
from pathlib import Path

from app.schemas.question import QuestionCreate, ExcelImportPreview
from app.utils.enums import QuestionType
from app.utils.validators import validate_json_field, parse_tags


class ExcelParserService:
    """Service for parsing and validating Excel files"""
    
    REQUIRED_COLUMNS = [
        "title",
        "complexity",
        "type",
    ]
    
    OPTIONAL_COLUMNS = [
        "description",
        "options",
        "correct_answers",
        "max_score",
        "tags"
    ]
    
    async def parse_excel(self, file_path: str) -> ExcelImportPreview:
        """
        Parse Excel file and validate questions
        
        Args:
            file_path: Path to Excel file
            
        Returns:
            ExcelImportPreview with valid questions and errors
        """
        try:
            # Read Excel file
            df = pd.read_excel(file_path, engine='openpyxl')
        except Exception as e:
            return ExcelImportPreview(
                valid_questions=[],
                errors=[{"row": 0, "error": f"Failed to read Excel file: {str(e)}"}],
                total_rows=0,
                valid_count=0,
                error_count=1
            )
        
        # Validate columns
        missing_columns = [col for col in self.REQUIRED_COLUMNS if col not in df.columns]
        if missing_columns:
            return ExcelImportPreview(
                valid_questions=[],
                errors=[{
                    "row": 0,
                    "error": f"Missing required columns: {', '.join(missing_columns)}"
                }],
                total_rows=0,
                valid_count=0,
                error_count=1
            )
        
        valid_questions = []
        errors = []
        
        # Process each row
        for idx, row in df.iterrows():
            row_num = idx + 2  # Excel row number (1-indexed + header)
            
            try:
                question_data = self._parse_row(row)
                
                # Validate using Pydantic schema
                question = QuestionCreate(**question_data)
                valid_questions.append(question)
                
            except Exception as e:
                errors.append({
                    "row": row_num,
                    "error": str(e)
                })
        
        return ExcelImportPreview(
            valid_questions=valid_questions,
            errors=errors,
            total_rows=len(df),
            valid_count=len(valid_questions),
            error_count=len(errors)
        )
    
    def _parse_row(self, row: pd.Series) -> dict[str, Any]:
        """
        Parse a single row from Excel
        
        Args:
            row: Pandas Series representing a row
            
        Returns:
            Dictionary with parsed question data
            
        Raises:
            ValueError: If row data is invalid
        """
        # Parse required fields
        title = str(row.get("title", "")).strip()
        if not title or title == "nan":
            raise ValueError("Title is required")
        
        complexity = str(row.get("complexity", "")).strip()
        if not complexity or complexity == "nan":
            raise ValueError("Complexity is required")
        
        question_type_str = str(row.get("type", "")).strip().upper()
        if not question_type_str or question_type_str == "nan":
            raise ValueError("Type is required")
        
        # Validate question type
        try:
            question_type = QuestionType(question_type_str)
        except ValueError:
            raise ValueError(
                f"Invalid question type: {question_type_str}. "
                f"Must be one of: {', '.join([t.value for t in QuestionType])}"
            )
        
        # Parse optional fields
        description = row.get("description")
        if pd.isna(description):
            description = None
        else:
            description = str(description).strip()
        
        # Parse options (JSON field)
        options = None
        if question_type in [QuestionType.SINGLE_CHOICE, QuestionType.MULTI_CHOICE]:
            options_value = row.get("options")
            if pd.notna(options_value):
                options = validate_json_field(options_value)
        
        # Parse correct answers
        correct_answers = None
        if question_type in [QuestionType.SINGLE_CHOICE, QuestionType.MULTI_CHOICE]:
            answers_value = row.get("correct_answers")
            if pd.notna(answers_value):
                # Convert to string to handle numeric values
                answers_str = str(answers_value).strip()
                
                if question_type == QuestionType.SINGLE_CHOICE:
                    # For single choice, always treat as plain string
                    # This handles both text ("Paris") and numeric ("4") answers
                    correct_answers = answers_str
                else:
                    # For multi choice, must be valid JSON array
                    try:
                        correct_answers = validate_json_field(answers_str)
                    except ValueError:
                        raise ValueError(
                            f"Multi-choice correct_answers must be a JSON array like "
                            f'["answer1","answer2"]. Got: {answers_str}'
                        )
        
        # Parse max_score
        max_score = row.get("max_score", 1)
        if pd.isna(max_score):
            max_score = 1
        else:
            try:
                max_score = int(max_score)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid max_score: {max_score}")
        
        # Parse tags
        tags_value = row.get("tags")
        tags = parse_tags(tags_value) if pd.notna(tags_value) else []
        
        return {
            "title": title,
            "description": description,
            "complexity": complexity,
            "type": question_type,
            "options": options,
            "correct_answers": correct_answers,
            "max_score": max_score,
            "tags": tags if tags else None
        }


# Create service instance
excel_parser_service = ExcelParserService()

