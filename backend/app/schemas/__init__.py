from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class DrugIdentifierSchema(BaseModel):
    identifier_type: str
    value: str

    model_config = {"from_attributes": True}


class DrugIngredientSchema(BaseModel):
    name: str
    is_active: bool = True
    strength: str | None = None

    model_config = {"from_attributes": True}


class DrugInstructionSchema(BaseModel):
    purpose: str | None = None
    mechanism: str | None = None
    pharmacology: str | None = None
    pharmacokinetics: str | None = None
    indications: str | None = None
    contraindications: str | None = None
    side_effects: str | None = None
    overdose: str | None = None
    pregnancy: str | None = None
    breastfeeding: str | None = None
    children: str | None = None
    elderly: str | None = None
    driving: str | None = None
    alcohol: str | None = None
    drug_interactions: str | None = None
    how_to_take: str | None = None
    max_dosage: str | None = None
    missed_dose: str | None = None
    storage: str | None = None
    shelf_life: str | None = None

    model_config = {"from_attributes": True}


class DrugSchema(BaseModel):
    id: UUID
    trade_name: str
    inn: str | None = None
    manufacturer: str | None = None
    company: str | None = None
    country: str | None = None
    dosage_form: str | None = None
    strength: str | None = None
    route: str | None = None
    pharmacologic_class: str | None = None
    atc_class: str | None = None
    color: str | None = None
    size: str | None = None
    imprint: str | None = None
    packaging_image_url: str | None = None
    tablet_image_url: str | None = None
    identifiers: list[DrugIdentifierSchema] = []
    ingredients: list[DrugIngredientSchema] = []
    instructions: DrugInstructionSchema | None = None

    model_config = {"from_attributes": True}


class CandidateSchema(BaseModel):
    drug_id: UUID
    trade_name: str
    inn: str | None = None
    confidence: float
    packaging_image_url: str | None = None


class AIRecommendationSchema(BaseModel):
    summary: str
    usual_use: str | None = None
    caution: str | None = None
    disclaimer: str = "Информация носит справочный характер и не заменяет консультацию врача."


class IdentifyResponse(BaseModel):
    status: str
    confidence: float | None = None
    quality_tips: list[str] = []
    candidates: list[CandidateSchema] = []
    drug: DrugSchema | None = None
    ai_recommendation: AIRecommendationSchema | None = None
    scan_id: UUID | None = None


class SearchResultSchema(BaseModel):
    id: UUID
    trade_name: str
    inn: str | None = None
    manufacturer: str | None = None
    strength: str | None = None
    score: float | None = None


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultSchema]
    total: int
    took_ms: float


class AnalogSchema(BaseModel):
    drug: DrugSchema
    analog_type: str
    score: float | None = None


class AnalogsResponse(BaseModel):
    drug_id: UUID
    analogs: dict[str, list[AnalogSchema]]


class InteractionCheckRequest(BaseModel):
    drug_ids: list[UUID] = Field(min_length=2)


class InteractionResultSchema(BaseModel):
    drug_a: str
    drug_b: str
    severity: str
    description: str


class InteractionCheckResponse(BaseModel):
    interactions: list[InteractionResultSchema]
    ai_summary: str | None = None
    disclaimer: str = "Информация носит справочный характер и не заменяет консультацию врача."


class CompareRequest(BaseModel):
    drug_id_a: UUID
    drug_id_b: UUID


class CompareFieldSchema(BaseModel):
    field: str
    value_a: str | None
    value_b: str | None
    is_different: bool


class CompareResponse(BaseModel):
    drug_a: DrugSchema
    drug_b: DrugSchema
    fields: list[CompareFieldSchema]


class DiseaseDrugsResponse(BaseModel):
    disease: str
    drugs: list[SearchResultSchema]


class ScanHistorySchema(BaseModel):
    id: UUID
    drug_id: UUID | None
    confidence: float | None
    created_at: datetime
    drug: DrugSchema | None = None

    model_config = {"from_attributes": True}


class FavoriteSchema(BaseModel):
    id: UUID
    drug_id: UUID
    created_at: datetime
    drug: DrugSchema | None = None

    model_config = {"from_attributes": True}


class MessageResponse(BaseModel):
    message: str
