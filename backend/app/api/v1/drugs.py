from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import AnalogsResponse, CompareRequest, CompareResponse, DrugSchema
from app.services import DrugService

router = APIRouter(prefix="/drugs", tags=["Drugs"])


@router.get("/{drug_id}", response_model=DrugSchema)
async def get_drug(drug_id: UUID, db: AsyncSession = Depends(get_db)):
    drug = await DrugService.get_by_id(db, drug_id)
    if not drug:
        raise HTTPException(status_code=404, detail="Drug not found")
    return DrugSchema.model_validate(drug)


@router.get("/{drug_id}/analogs", response_model=AnalogsResponse)
async def get_analogs(drug_id: UUID, db: AsyncSession = Depends(get_db)):
    drug = await DrugService.get_by_id(db, drug_id)
    if not drug:
        raise HTTPException(status_code=404, detail="Drug not found")
    return await DrugService.get_analogs(db, drug_id)


@router.post("/compare", response_model=CompareResponse)
async def compare_drugs(body: CompareRequest, db: AsyncSession = Depends(get_db)):
    result = await DrugService.compare(db, body.drug_id_a, body.drug_id_b)
    if not result:
        raise HTTPException(status_code=404, detail="One or both drugs not found")
    return result
