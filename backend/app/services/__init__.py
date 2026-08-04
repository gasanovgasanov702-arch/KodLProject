import time
from uuid import UUID

from sqlalchemy import func, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Drug, DrugAnalog, DrugIdentifier, DrugInteraction, DiseaseDrug, DrugInstruction
from app.schemas import (
    AnalogSchema,
    AnalogsResponse,
    CompareFieldSchema,
    CompareResponse,
    DiseaseDrugsResponse,
    DrugSchema,
    InteractionCheckResponse,
    InteractionResultSchema,
    SearchResponse,
    SearchResultSchema,
)


class DrugService:
    @staticmethod
    async def get_by_id(db: AsyncSession, drug_id: UUID) -> Drug | None:
        result = await db.execute(
            select(Drug)
            .options(
                selectinload(Drug.identifiers),
                selectinload(Drug.ingredients),
                selectinload(Drug.instructions),
            )
            .where(Drug.id == drug_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_analogs(db: AsyncSession, drug_id: UUID) -> AnalogsResponse:
        result = await db.execute(
            select(DrugAnalog)
            .options(
                selectinload(DrugAnalog.analog_drug).selectinload(Drug.identifiers),
                selectinload(DrugAnalog.analog_drug).selectinload(Drug.ingredients),
                selectinload(DrugAnalog.analog_drug).selectinload(Drug.instructions),
            )
            .where(DrugAnalog.drug_id == drug_id)
        )
        analogs = result.scalars().all()
        grouped: dict[str, list[AnalogSchema]] = {
            "full": [],
            "partial": [],
            "by_active_ingredient": [],
            "cheaper": [],
            "expensive": [],
            "popular": [],
        }
        for a in analogs:
            if a.analog_type in grouped:
                grouped[a.analog_type].append(
                    AnalogSchema(
                        drug=DrugSchema.model_validate(a.analog_drug),
                        analog_type=a.analog_type,
                        score=a.score,
                    )
                )
        return AnalogsResponse(drug_id=drug_id, analogs=grouped)

    @staticmethod
    async def compare(db: AsyncSession, drug_id_a: UUID, drug_id_b: UUID) -> CompareResponse | None:
        drug_a = await DrugService.get_by_id(db, drug_id_a)
        drug_b = await DrugService.get_by_id(db, drug_id_b)
        if not drug_a or not drug_b:
            return None

        schema_a = DrugSchema.model_validate(drug_a)
        schema_b = DrugSchema.model_validate(drug_b)
        compare_fields = [
            "trade_name", "inn", "manufacturer", "country", "dosage_form",
            "strength", "route", "pharmacologic_class", "atc_class", "color", "imprint",
        ]
        fields = []
        for field in compare_fields:
            val_a = getattr(schema_a, field)
            val_b = getattr(schema_b, field)
            fields.append(CompareFieldSchema(
                field=field,
                value_a=val_a,
                value_b=val_b,
                is_different=val_a != val_b,
            ))
        return CompareResponse(drug_a=schema_a, drug_b=schema_b, fields=fields)


class SearchService:
    @staticmethod
    async def search(
        db: AsyncSession,
        query: str,
        search_type: str | None = None,
        limit: int = 20,
    ) -> SearchResponse:
        start = time.perf_counter()
        q = query.strip()
        if not q:
            return SearchResponse(query=q, results=[], total=0, took_ms=0)

        if search_type in ("ndc", "rxnorm", "atc", "barcode", "unii"):
            stmt = (
                select(Drug, DrugIdentifier.value)
                .join(DrugIdentifier, Drug.id == DrugIdentifier.drug_id)
                .where(
                    DrugIdentifier.identifier_type == search_type,
                    DrugIdentifier.value.ilike(f"%{q}%"),
                )
                .limit(limit)
            )
        else:
            stmt = (
                select(Drug)
                .where(
                    or_(
                        Drug.trade_name.ilike(f"%{q}%"),
                        Drug.inn.ilike(f"%{q}%"),
                        Drug.manufacturer.ilike(f"%{q}%"),
                        Drug.company.ilike(f"%{q}%"),
                        Drug.atc_class.ilike(f"%{q}%"),
                    )
                )
                .order_by(
                    func.similarity(Drug.trade_name, q).desc().nulls_last(),
                )
                .limit(limit)
            )

        result = await db.execute(stmt)
        rows = result.all()
        results = []
        for row in rows:
            drug = row[0] if isinstance(row, tuple) else row
            results.append(SearchResultSchema(
                id=drug.id,
                trade_name=drug.trade_name,
                inn=drug.inn,
                manufacturer=drug.manufacturer,
                strength=drug.strength,
                score=1.0,
            ))

        took_ms = (time.perf_counter() - start) * 1000
        return SearchResponse(query=q, results=results, total=len(results), took_ms=round(took_ms, 2))

    @staticmethod
    async def search_by_disease(db: AsyncSession, disease: str, limit: int = 20) -> DiseaseDrugsResponse:
        stmt = (
            select(Drug, DiseaseDrug.relevance_score)
            .join(DiseaseDrug, Drug.id == DiseaseDrug.drug_id)
            .where(DiseaseDrug.disease_name.ilike(f"%{disease}%"))
            .order_by(DiseaseDrug.relevance_score.desc().nulls_last())
            .limit(limit)
        )
        result = await db.execute(stmt)
        drugs = [
            SearchResultSchema(
                id=row.Drug.id,
                trade_name=row.Drug.trade_name,
                inn=row.Drug.inn,
                manufacturer=row.Drug.manufacturer,
                strength=row.Drug.strength,
                score=row.relevance_score,
            )
            for row in result
        ]
        return DiseaseDrugsResponse(disease=disease, drugs=drugs)


class InteractionService:
    @staticmethod
    async def check(db: AsyncSession, drug_ids: list[UUID]) -> InteractionCheckResponse:
        interactions = []
        for i, id_a in enumerate(drug_ids):
            for id_b in drug_ids[i + 1:]:
                stmt = select(DrugInteraction).where(
                    or_(
                        (DrugInteraction.drug_a_id == id_a) & (DrugInteraction.drug_b_id == id_b),
                        (DrugInteraction.drug_a_id == id_b) & (DrugInteraction.drug_b_id == id_a),
                    )
                )
                result = await db.execute(stmt)
                for inter in result.scalars():
                    drug_a = await DrugService.get_by_id(db, inter.drug_a_id)
                    drug_b = await DrugService.get_by_id(db, inter.drug_b_id)
                    interactions.append(InteractionResultSchema(
                        drug_a=drug_a.trade_name if drug_a else str(inter.drug_a_id),
                        drug_b=drug_b.trade_name if drug_b else str(inter.drug_b_id),
                        severity=inter.severity,
                        description=inter.description,
                    ))

        summary = None
        if interactions:
            severe = [i for i in interactions if i.severity in ("major", "severe")]
            if severe:
                summary = f"Обнаружено {len(severe)} серьёзных взаимодействий. Рекомендуется проконсультироваться с врачом."
            else:
                summary = f"Обнаружено {len(interactions)} возможных взаимодействий. Соблюдайте осторожность."

        return InteractionCheckResponse(interactions=interactions, ai_summary=summary)

    @staticmethod
    async def rebuild_search_index(db: AsyncSession) -> None:
        await db.execute(text("""
            UPDATE drugs SET search_vector =
                setweight(to_tsvector('english', coalesce(trade_name, '')), 'A') ||
                setweight(to_tsvector('english', coalesce(inn, '')), 'A') ||
                setweight(to_tsvector('english', coalesce(manufacturer, '')), 'B') ||
                setweight(to_tsvector('english', coalesce(company, '')), 'B')
        """))
        await db.execute(text(
            "CREATE INDEX IF NOT EXISTS idx_drugs_search_vector ON drugs USING GIN (search_vector)"
        ))
