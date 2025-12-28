"""Thesis API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from pydantic import BaseModel
from typing import Optional, List
import httpx

from app.core.database import get_db
from app.core.config import settings
from app.models.thesis import InvestmentThesis, ThesisStatus

router = APIRouter()


class CreateThesisRequest(BaseModel):
    symbol: str
    title: Optional[str] = None
    auto_generate: bool = True


class UpdateThesisRequest(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    investment_rationale: Optional[dict] = None
    key_risks: Optional[dict] = None
    valuation_assessment: Optional[dict] = None
    catalysts: Optional[dict] = None
    entry_price: Optional[float] = None
    target_price: Optional[float] = None
    stop_loss_price: Optional[float] = None
    time_horizon: Optional[str] = None


@router.post("")
async def create_thesis(
    data: CreateThesisRequest,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Create a new investment thesis."""
    user_id = UUID(x_user_id)
    symbol = data.symbol.upper()
    
    # Auto-generate content from research service
    company_overview = None
    research_score = None
    score_breakdown = None
    
    if data.auto_generate:
        try:
            async with httpx.AsyncClient() as client:
                # Get stock info
                info_resp = await client.get(
                    f"{settings.MARKET_SERVICE_URL}/api/market/stocks/{symbol}",
                    timeout=30.0,
                )
                if info_resp.status_code == 200:
                    info = info_resp.json()
                    company_overview = {
                        "name": info.get("name"),
                        "sector": info.get("sector"),
                        "industry": info.get("industry"),
                        "description": info.get("description"),
                    }
                
                # Get score
                score_resp = await client.get(
                    f"{settings.RESEARCH_SERVICE_URL}/api/ticker/{symbol}/score",
                    timeout=30.0,
                )
                if score_resp.status_code == 200:
                    score_data = score_resp.json()
                    research_score = score_data.get("overall_score")
                    score_breakdown = score_data.get("category_scores")
        except Exception as e:
            pass  # Continue without auto-generation
    
    thesis = InvestmentThesis(
        user_id=user_id,
        symbol=symbol,
        title=data.title or f"Investment Thesis: {symbol}",
        company_overview=company_overview,
        research_score=research_score,
        score_breakdown=score_breakdown,
        status=ThesisStatus.DRAFT,
    )
    db.add(thesis)
    await db.commit()
    await db.refresh(thesis)
    
    return {
        "id": str(thesis.id),
        "symbol": thesis.symbol,
        "title": thesis.title,
        "company_overview": thesis.company_overview,
        "research_score": thesis.research_score,
        "status": thesis.status.value,
        "created_at": thesis.created_at.isoformat(),
    }


@router.get("")
async def list_theses(
    status: Optional[str] = None,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """List all investment theses."""
    user_id = UUID(x_user_id)
    
    query = select(InvestmentThesis).where(InvestmentThesis.user_id == user_id).order_by(InvestmentThesis.updated_at.desc())
    
    if status:
        query = query.where(InvestmentThesis.status == ThesisStatus(status))
    
    result = await db.execute(query)
    theses = result.scalars().all()
    
    return {
        "count": len(theses),
        "theses": [
            {
                "id": str(t.id),
                "symbol": t.symbol,
                "title": t.title,
                "research_score": t.research_score,
                "status": t.status.value,
                "updated_at": t.updated_at.isoformat(),
            }
            for t in theses
        ],
    }


@router.get("/{thesis_id}")
async def get_thesis(
    thesis_id: UUID,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific thesis with all content."""
    user_id = UUID(x_user_id)
    
    query = select(InvestmentThesis).where(
        InvestmentThesis.id == thesis_id,
        InvestmentThesis.user_id == user_id,
    )
    result = await db.execute(query)
    thesis = result.scalar_one_or_none()
    
    if not thesis:
        raise HTTPException(status_code=404, detail="Thesis not found")
    
    return {
        "id": str(thesis.id),
        "symbol": thesis.symbol,
        "title": thesis.title,
        "summary": thesis.summary,
        "company_overview": thesis.company_overview,
        "investment_rationale": thesis.investment_rationale,
        "key_risks": thesis.key_risks,
        "valuation_assessment": thesis.valuation_assessment,
        "catalysts": thesis.catalysts,
        "entry_price": thesis.entry_price,
        "target_price": thesis.target_price,
        "stop_loss_price": thesis.stop_loss_price,
        "time_horizon": thesis.time_horizon,
        "position_size_percent": thesis.position_size_percent,
        "research_score": thesis.research_score,
        "score_breakdown": thesis.score_breakdown,
        "evidence": thesis.evidence,
        "status": thesis.status.value,
        "created_at": thesis.created_at.isoformat(),
        "updated_at": thesis.updated_at.isoformat(),
    }


@router.put("/{thesis_id}")
async def update_thesis(
    thesis_id: UUID,
    data: UpdateThesisRequest,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Update a thesis."""
    user_id = UUID(x_user_id)
    
    query = select(InvestmentThesis).where(
        InvestmentThesis.id == thesis_id,
        InvestmentThesis.user_id == user_id,
    )
    result = await db.execute(query)
    thesis = result.scalar_one_or_none()
    
    if not thesis:
        raise HTTPException(status_code=404, detail="Thesis not found")
    
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(thesis, key, value)
    
    await db.commit()
    await db.refresh(thesis)
    
    return {"success": True, "id": str(thesis.id)}


@router.post("/{thesis_id}/activate")
async def activate_thesis(
    thesis_id: UUID,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Activate a thesis (mark as active investment)."""
    user_id = UUID(x_user_id)
    
    query = select(InvestmentThesis).where(
        InvestmentThesis.id == thesis_id,
        InvestmentThesis.user_id == user_id,
    )
    result = await db.execute(query)
    thesis = result.scalar_one_or_none()
    
    if not thesis:
        raise HTTPException(status_code=404, detail="Thesis not found")
    
    thesis.status = ThesisStatus.ACTIVE
    await db.commit()
    
    return {"success": True, "status": "active"}


@router.delete("/{thesis_id}")
async def delete_thesis(
    thesis_id: UUID,
    x_user_id: str = Header(..., alias="X-User-ID"),
    db: AsyncSession = Depends(get_db),
):
    """Delete or archive a thesis."""
    user_id = UUID(x_user_id)
    
    query = select(InvestmentThesis).where(
        InvestmentThesis.id == thesis_id,
        InvestmentThesis.user_id == user_id,
    )
    result = await db.execute(query)
    thesis = result.scalar_one_or_none()
    
    if not thesis:
        raise HTTPException(status_code=404, detail="Thesis not found")
    
    thesis.status = ThesisStatus.ARCHIVED
    await db.commit()
    
    return {"success": True, "message": "Thesis archived"}
