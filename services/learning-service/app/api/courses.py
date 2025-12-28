"""Courses API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional
from uuid import UUID

from app.core.database import get_db
from app.models.learning import Course, Lesson

router = APIRouter()


@router.get("/courses")
async def list_courses(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """List all published courses."""
    query = select(Course).where(Course.is_published == True).order_by(Course.order)
    
    if category:
        query = query.where(Course.category == category)
    if difficulty:
        query = query.where(Course.difficulty == difficulty)
    
    result = await db.execute(query)
    courses = result.scalars().all()
    
    return {
        "count": len(courses),
        "courses": [
            {
                "id": str(c.id),
                "title": c.title,
                "description": c.description,
                "thumbnail_url": c.thumbnail_url,
                "difficulty": c.difficulty.value if c.difficulty else None,
                "category": c.category,
                "estimated_duration": c.estimated_duration,
                "is_premium": c.is_premium,
            }
            for c in courses
        ],
    }


@router.get("/courses/{course_id}")
async def get_course(course_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get course details with lessons."""
    query = (
        select(Course)
        .options(selectinload(Course.lessons))
        .where(Course.id == course_id)
    )
    result = await db.execute(query)
    course = result.scalar_one_or_none()
    
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    return {
        "id": str(course.id),
        "title": course.title,
        "description": course.description,
        "thumbnail_url": course.thumbnail_url,
        "difficulty": course.difficulty.value if course.difficulty else None,
        "category": course.category,
        "estimated_duration": course.estimated_duration,
        "is_premium": course.is_premium,
        "lessons": [
            {
                "id": str(lesson.id),
                "title": lesson.title,
                "order": lesson.order,
                "estimated_duration": lesson.estimated_duration,
            }
            for lesson in sorted(course.lessons, key=lambda x: x.order)
            if lesson.is_published
        ],
    }


@router.get("/courses/{course_id}/lessons")
async def get_course_lessons(course_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get all lessons for a course."""
    query = (
        select(Lesson)
        .where(Lesson.course_id == course_id, Lesson.is_published == True)
        .order_by(Lesson.order)
    )
    result = await db.execute(query)
    lessons = result.scalars().all()
    
    return {
        "course_id": str(course_id),
        "count": len(lessons),
        "lessons": [
            {
                "id": str(lesson.id),
                "title": lesson.title,
                "order": lesson.order,
                "estimated_duration": lesson.estimated_duration,
                "has_video": bool(lesson.video_url),
            }
            for lesson in lessons
        ],
    }


@router.get("/categories")
async def list_categories(db: AsyncSession = Depends(get_db)):
    """List all course categories."""
    # Predefined categories
    categories = [
        {"id": "basics", "name": "Market Basics", "description": "Learn the fundamentals of stock markets"},
        {"id": "technical", "name": "Technical Analysis", "description": "Chart patterns and indicators"},
        {"id": "fundamental", "name": "Fundamental Analysis", "description": "Company valuation and financials"},
        {"id": "strategies", "name": "Trading Strategies", "description": "Various trading approaches"},
        {"id": "psychology", "name": "Trading Psychology", "description": "Mindset and emotional control"},
        {"id": "risk", "name": "Risk Management", "description": "Protecting your capital"},
    ]
    return {"categories": categories}
