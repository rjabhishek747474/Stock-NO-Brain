"""
Trading Journal API endpoints.
Notes, reflections, and analysis linked to trades.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.deps import get_current_user_id
from app.models.journal import JournalEntry, JournalTag

router = APIRouter(prefix="/journal", tags=["journal"])


class CreateJournalEntryRequest(BaseModel):
    title: str
    content: str
    trade_id: Optional[str] = None
    symbol: Optional[str] = None
    entry_type: str = "general"  # general, trade_idea, trade_review, lesson, mistake
    mood: Optional[str] = None  # confident, nervous, greedy, fearful, neutral
    tags: Optional[List[str]] = []


class UpdateJournalEntryRequest(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    entry_type: Optional[str] = None
    mood: Optional[str] = None
    tags: Optional[List[str]] = None


@router.post("")
async def create_journal_entry(
    data: CreateJournalEntryRequest,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Create a new journal entry."""
    entry = JournalEntry(
        user_id=UUID(user_id),
        title=data.title,
        content=data.content,
        trade_id=UUID(data.trade_id) if data.trade_id else None,
        symbol=data.symbol.upper() if data.symbol else None,
        entry_type=data.entry_type,
        mood=data.mood,
    )
    
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    
    # Add tags
    for tag_name in (data.tags or []):
        tag = JournalTag(
            entry_id=entry.id,
            tag=tag_name.lower(),
        )
        db.add(tag)
    
    await db.commit()
    
    return {
        "id": str(entry.id),
        "title": entry.title,
        "content": entry.content,
        "trade_id": str(entry.trade_id) if entry.trade_id else None,
        "symbol": entry.symbol,
        "entry_type": entry.entry_type,
        "mood": entry.mood,
        "tags": data.tags or [],
        "created_at": entry.created_at.isoformat(),
    }


@router.get("")
async def list_journal_entries(
    entry_type: Optional[str] = None,
    symbol: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = Query(default=20, le=100),
    offset: int = 0,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """List journal entries with optional filters."""
    query = select(JournalEntry).where(
        JournalEntry.user_id == UUID(user_id)
    ).order_by(desc(JournalEntry.created_at))
    
    if entry_type:
        query = query.where(JournalEntry.entry_type == entry_type)
    
    if symbol:
        query = query.where(JournalEntry.symbol == symbol.upper())
    
    if search:
        query = query.where(
            JournalEntry.title.ilike(f"%{search}%") |
            JournalEntry.content.ilike(f"%{search}%")
        )
    
    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    entries = result.scalars().all()
    
    # Get tags for each entry
    entries_with_tags = []
    for entry in entries:
        tags_query = select(JournalTag.tag).where(JournalTag.entry_id == entry.id)
        tags_result = await db.execute(tags_query)
        tags = [t[0] for t in tags_result.fetchall()]
        
        entries_with_tags.append({
            "id": str(entry.id),
            "title": entry.title,
            "content": entry.content[:200] + "..." if len(entry.content) > 200 else entry.content,
            "trade_id": str(entry.trade_id) if entry.trade_id else None,
            "symbol": entry.symbol,
            "entry_type": entry.entry_type,
            "mood": entry.mood,
            "tags": tags,
            "created_at": entry.created_at.isoformat(),
        })
    
    return {
        "count": len(entries_with_tags),
        "entries": entries_with_tags,
    }


@router.get("/{entry_id}")
async def get_journal_entry(
    entry_id: UUID,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Get a single journal entry."""
    query = select(JournalEntry).where(
        JournalEntry.id == entry_id,
        JournalEntry.user_id == UUID(user_id)
    )
    result = await db.execute(query)
    entry = result.scalar_one_or_none()
    
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    # Get tags
    tags_query = select(JournalTag.tag).where(JournalTag.entry_id == entry.id)
    tags_result = await db.execute(tags_query)
    tags = [t[0] for t in tags_result.fetchall()]
    
    return {
        "id": str(entry.id),
        "title": entry.title,
        "content": entry.content,
        "trade_id": str(entry.trade_id) if entry.trade_id else None,
        "symbol": entry.symbol,
        "entry_type": entry.entry_type,
        "mood": entry.mood,
        "tags": tags,
        "created_at": entry.created_at.isoformat(),
        "updated_at": entry.updated_at.isoformat() if entry.updated_at else None,
    }


@router.put("/{entry_id}")
async def update_journal_entry(
    entry_id: UUID,
    data: UpdateJournalEntryRequest,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Update a journal entry."""
    query = select(JournalEntry).where(
        JournalEntry.id == entry_id,
        JournalEntry.user_id == UUID(user_id)
    )
    result = await db.execute(query)
    entry = result.scalar_one_or_none()
    
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    if data.title is not None:
        entry.title = data.title
    if data.content is not None:
        entry.content = data.content
    if data.entry_type is not None:
        entry.entry_type = data.entry_type
    if data.mood is not None:
        entry.mood = data.mood
    
    entry.updated_at = datetime.utcnow()
    
    # Update tags if provided
    if data.tags is not None:
        # Delete existing tags
        del_query = select(JournalTag).where(JournalTag.entry_id == entry.id)
        del_result = await db.execute(del_query)
        for tag in del_result.scalars().all():
            await db.delete(tag)
        
        # Add new tags
        for tag_name in data.tags:
            tag = JournalTag(
                entry_id=entry.id,
                tag=tag_name.lower(),
            )
            db.add(tag)
    
    await db.commit()
    
    return {"success": True, "message": "Entry updated"}


@router.delete("/{entry_id}")
async def delete_journal_entry(
    entry_id: UUID,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Delete a journal entry."""
    query = select(JournalEntry).where(
        JournalEntry.id == entry_id,
        JournalEntry.user_id == UUID(user_id)
    )
    result = await db.execute(query)
    entry = result.scalar_one_or_none()
    
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    # Delete tags first
    tags_query = select(JournalTag).where(JournalTag.entry_id == entry.id)
    tags_result = await db.execute(tags_query)
    for tag in tags_result.scalars().all():
        await db.delete(tag)
    
    await db.delete(entry)
    await db.commit()
    
    return {"success": True, "message": "Entry deleted"}


@router.get("/stats/summary")
async def get_journal_stats(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Get journal statistics."""
    query = select(JournalEntry).where(JournalEntry.user_id == UUID(user_id))
    result = await db.execute(query)
    entries = result.scalars().all()
    
    # Calculate stats
    total_entries = len(entries)
    type_counts = {}
    mood_counts = {}
    
    for entry in entries:
        type_counts[entry.entry_type] = type_counts.get(entry.entry_type, 0) + 1
        if entry.mood:
            mood_counts[entry.mood] = mood_counts.get(entry.mood, 0) + 1
    
    return {
        "total_entries": total_entries,
        "entries_by_type": type_counts,
        "entries_by_mood": mood_counts,
    }
