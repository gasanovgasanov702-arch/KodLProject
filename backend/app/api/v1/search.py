from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import DrugSchema, SearchResponse
from app.services import DrugService, SearchService

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("", response_model=SearchResponse)
async def search_drugs(
    q: str = Query(..., min_length=1),
    type: str | None = Query(None, alias="type"),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await SearchService.search(db, q, type, limit)


@router.get("/disease/{disease_name}")
async def search_by_disease(
    disease_name: str,
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await SearchService.search_by_disease(db, disease_name, limit)
