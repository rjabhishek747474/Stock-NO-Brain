"""Progress tracking API endpoints."""

from fastapi import APIRouter, Depends, Header
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel

from app.core.database import get_db
from app.models.learning import UserProgress, Course, Lesson

router = APIRouter()


class ProgressUpdate(BaseModel):
    lesson_id: str
    time_spent: int = 0  # seconds


@router.get("/progress")
async def get_user_progress(
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Get overall learning progress for the user."""
    user_id = UUID(x_user_id)
    
    # Get completed lessons
    query = select(UserProgress).where(
        UserProgress.user_id == user_id,
        UserProgress.lesson_id.isnot(None),
        UserProgress.is_completed == True,
    )
    result = await db.execute(query)
    completed_lessons = result.scalars().all()
    
    # Get total lessons
    total_query = select(func.count(Lesson.id)).where(Lesson.is_published == True)
    total_result = await db.execute(total_query)
    total_lessons = total_result.scalar() or 0
    
    # Calculate total time spent
    time_query = select(func.sum(UserProgress.time_spent)).where(
        UserProgress.user_id == user_id
    )
    time_result = await db.execute(time_query)
    total_time = time_result.scalar() or 0
    
    return {
        "completed_lessons": len(completed_lessons),
        "total_lessons": total_lessons,
        "completion_percentage": int((len(completed_lessons) / total_lessons * 100)) if total_lessons > 0 else 0,
        "total_time_spent": total_time,
        "lessons": [str(p.lesson_id) for p in completed_lessons],
    }


@router.get("/progress/{course_id}")
async def get_course_progress(
    course_id: UUID,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Get progress for a specific course."""
    user_id = UUID(x_user_id)
    
    # Get course lessons
    lessons_query = select(Lesson).where(
        Lesson.course_id == course_id,
        Lesson.is_published == True,
    )
    lessons_result = await db.execute(lessons_query)
    lessons = lessons_result.scalars().all()
    lesson_ids = [l.id for l in lessons]
    
    # Get completed lessons for this course
    progress_query = select(UserProgress).where(
        UserProgress.user_id == user_id,
        UserProgress.lesson_id.in_(lesson_ids),
        UserProgress.is_completed == True,
    )
    progress_result = await db.execute(progress_query)
    completed = progress_result.scalars().all()
    completed_ids = {p.lesson_id for p in completed}
    
    return {
        "course_id": str(course_id),
        "completed_lessons": len(completed),
        "total_lessons": len(lessons),
        "completion_percentage": int((len(completed) / len(lessons) * 100)) if lessons else 0,
        "lessons": [
            {
                "id": str(l.id),
                "title": l.title,
                "is_completed": l.id in completed_ids,
            }
            for l in sorted(lessons, key=lambda x: x.order)
        ],
    }


@router.post("/progress/lesson")
async def update_lesson_progress(
    data: ProgressUpdate,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Mark a lesson as completed or update time spent."""
    user_id = UUID(x_user_id)
    lesson_id = UUID(data.lesson_id)
    
    # Check for existing progress
    query = select(UserProgress).where(
        UserProgress.user_id == user_id,
        UserProgress.lesson_id == lesson_id,
    )
    result = await db.execute(query)
    progress = result.scalar_one_or_none()
    
    if progress:
        progress.time_spent += data.time_spent
        progress.is_completed = True
        progress.completed_at = datetime.utcnow()
    else:
        progress = UserProgress(
            user_id=user_id,
            lesson_id=lesson_id,
            is_completed=True,
            time_spent=data.time_spent,
            completed_at=datetime.utcnow(),
        )
        db.add(progress)
    
    await db.commit()
    
    return {
        "success": True,
        "lesson_id": str(lesson_id),
        "is_completed": True,
    }
