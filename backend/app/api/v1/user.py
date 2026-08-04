from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Favorite, ScanHistory
from app.schemas import DrugSchema, FavoriteSchema, MessageResponse, ScanHistorySchema

router = APIRouter(prefix="/user", tags=["User"])


@router.get("/history", response_model=list[ScanHistorySchema])
async def get_history(
    user_id: UUID | None = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(ScanHistory)
        .options(selectinload(ScanHistory.user))
        .order_by(ScanHistory.created_at.desc())
        .limit(limit)
    )
    if user_id:
        stmt = stmt.where(ScanHistory.user_id == user_id)
    result = await db.execute(stmt)
    history = result.scalars().all()

    items = []
    for h in history:
        drug = None
        if h.drug_id:
            from app.services import DrugService
            d = await DrugService.get_by_id(db, h.drug_id)
            if d:
                drug = DrugSchema.model_validate(d)
        items.append(ScanHistorySchema(
            id=h.id, drug_id=h.drug_id, confidence=h.confidence,
            created_at=h.created_at, drug=drug,
        ))
    return items


@router.get("/favorites", response_model=list[FavoriteSchema])
async def get_favorites(user_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Favorite).where(Favorite.user_id == user_id).order_by(Favorite.created_at.desc())
    )
    favs = result.scalars().all()
    items = []
    for f in favs:
        from app.services import DrugService
        drug = await DrugService.get_by_id(db, f.drug_id)
        items.append(FavoriteSchema(
            id=f.id, drug_id=f.drug_id, created_at=f.created_at,
            drug=DrugSchema.model_validate(drug) if drug else None,
        ))
    return items


@router.post("/favorites/{drug_id}", response_model=MessageResponse)
async def add_favorite(drug_id: UUID, user_id: UUID, db: AsyncSession = Depends(get_db)):
    fav = Favorite(user_id=user_id, drug_id=drug_id)
    db.add(fav)
    return MessageResponse(message="Added to favorites")


@router.delete("/favorites/{drug_id}", response_model=MessageResponse)
async def remove_favorite(drug_id: UUID, user_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Favorite).where(Favorite.user_id == user_id, Favorite.drug_id == drug_id)
    )
    fav = result.scalar_one_or_none()
    if not fav:
        raise HTTPException(status_code=404, detail="Favorite not found")
    await db.delete(fav)
    return MessageResponse(message="Removed from favorites")
