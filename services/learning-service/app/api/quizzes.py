"""Quizzes API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel
from typing import List

from app.core.database import get_db
from app.models.learning import Quiz, QuizQuestion, QuizAttempt, UserProgress

router = APIRouter()


class QuizSubmission(BaseModel):
    answers: List[int]  # List of selected option indices


@router.get("/quizzes/{quiz_id}")
async def get_quiz(quiz_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get quiz with questions."""
    query = (
        select(Quiz)
        .options(selectinload(Quiz.questions))
        .where(Quiz.id == quiz_id)
    )
    result = await db.execute(query)
    quiz = result.scalar_one_or_none()
    
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    return {
        "id": str(quiz.id),
        "lesson_id": str(quiz.lesson_id),
        "title": quiz.title,
        "description": quiz.description,
        "passing_score": quiz.passing_score,
        "questions": [
            {
                "id": str(q.id),
                "question": q.question,
                "options": q.options,
                "order": q.order,
                # Don't include correct_answer here!
            }
            for q in sorted(quiz.questions, key=lambda x: x.order)
        ],
    }


@router.post("/quizzes/{quiz_id}/submit")
async def submit_quiz(
    quiz_id: UUID,
    submission: QuizSubmission,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Submit quiz answers and get results."""
    query = (
        select(Quiz)
        .options(selectinload(Quiz.questions))
        .where(Quiz.id == quiz_id)
    )
    result = await db.execute(query)
    quiz = result.scalar_one_or_none()
    
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    
    questions = sorted(quiz.questions, key=lambda x: x.order)
    
    if len(submission.answers) != len(questions):
        raise HTTPException(
            status_code=400,
            detail=f"Expected {len(questions)} answers, got {len(submission.answers)}"
        )
    
    # Calculate score
    correct = 0
    results = []
    for i, (question, answer) in enumerate(zip(questions, submission.answers)):
        is_correct = answer == question.correct_answer
        if is_correct:
            correct += 1
        results.append({
            "question_id": str(question.id),
            "your_answer": answer,
            "correct_answer": question.correct_answer,
            "is_correct": is_correct,
            "explanation": question.explanation,
        })
    
    score = int((correct / len(questions)) * 100)
    passed = score >= quiz.passing_score
    
    # Save attempt
    attempt = QuizAttempt(
        user_id=UUID(x_user_id),
        quiz_id=quiz_id,
        answers=submission.answers,
        score=score,
        passed=passed,
    )
    db.add(attempt)
    
    # Update progress if passed
    if passed:
        progress = UserProgress(
            user_id=UUID(x_user_id),
            quiz_id=quiz_id,
            is_completed=True,
            score=score,
            completed_at=datetime.utcnow(),
        )
        db.add(progress)
    
    await db.commit()
    
    return {
        "quiz_id": str(quiz_id),
        "score": score,
        "passing_score": quiz.passing_score,
        "passed": passed,
        "correct_count": correct,
        "total_questions": len(questions),
        "results": results,
    }
