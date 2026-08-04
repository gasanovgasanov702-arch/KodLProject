from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import InteractionCheckRequest, InteractionCheckResponse
from app.services import InteractionService

router = APIRouter(prefix="/interactions", tags=["Interactions"])


@router.post("/check", response_model=InteractionCheckResponse)
async def check_interactions(
    body: InteractionCheckRequest,
    db: AsyncSession = Depends(get_db),
):
    return await InteractionService.check(db, body.drug_ids)
