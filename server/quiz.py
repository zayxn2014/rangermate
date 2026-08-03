#!/usr/bin/env python3
"""
RangerMate Quiz Module (server/quiz.py)
Provides question models, options management, tool-based level calculations, and quiz functions.
"""

import os
import sys

# Ensure parent directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from quiz import (
    Question,
    QUIZ_DATA,
    get_categories,
    get_questions,
    generate_options,
    calculate_user_levels,
    create_quiz_session,
    evaluate_answer,
    run_cli_quiz
)

__all__ = [
    "Question",
    "QUIZ_DATA",
    "get_categories",
    "get_questions",
    "generate_options",
    "calculate_user_levels",
    "create_quiz_session",
    "evaluate_answer",
    "run_cli_quiz"
]

if __name__ == "__main__":
    run_cli_quiz()
