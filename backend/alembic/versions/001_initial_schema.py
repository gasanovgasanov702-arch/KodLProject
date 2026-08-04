"""Initial schema

Revision ID: 001
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    op.execute('CREATE EXTENSION IF NOT EXISTS "pg_trgm"')
    op.execute('CREATE EXTENSION IF NOT EXISTS "vector"')

    op.create_table(
        "users",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("email", sa.String(255), unique=True, nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255)),
        sa.Column("is_active", sa.Boolean(), default=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "drugs",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("trade_name", sa.String(500), nullable=False),
        sa.Column("inn", sa.String(500)),
        sa.Column("manufacturer", sa.String(500)),
        sa.Column("company", sa.String(500)),
        sa.Column("country", sa.String(100)),
        sa.Column("dosage_form", sa.String(200)),
        sa.Column("strength", sa.String(200)),
        sa.Column("route", sa.String(200)),
        sa.Column("pharmacologic_class", sa.String(500)),
        sa.Column("atc_class", sa.String(50)),
        sa.Column("color", sa.String(100)),
        sa.Column("size", sa.String(100)),
        sa.Column("imprint", sa.String(200)),
        sa.Column("packaging_image_url", sa.String(1000)),
        sa.Column("tablet_image_url", sa.String(1000)),
        sa.Column("search_vector", sa.dialects.postgresql.TSVECTOR()),
        sa.Column("metadata_json", sa.dialects.postgresql.JSONB()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("idx_drugs_trade_name", "drugs", ["trade_name"])
    op.create_index("idx_drugs_inn", "drugs", ["inn"])

    op.create_table(
        "drug_identifiers",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("drug_id", sa.UUID(), sa.ForeignKey("drugs.id", ondelete="CASCADE")),
        sa.Column("identifier_type", sa.String(50)),
        sa.Column("value", sa.String(500)),
        sa.UniqueConstraint("identifier_type", "value"),
    )

    op.create_table(
        "drug_ingredients",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("drug_id", sa.UUID(), sa.ForeignKey("drugs.id", ondelete="CASCADE")),
        sa.Column("name", sa.String(500)),
        sa.Column("is_active", sa.Boolean(), default=True),
        sa.Column("strength", sa.String(200)),
    )

    op.create_table(
        "drug_instructions",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("drug_id", sa.UUID(), sa.ForeignKey("drugs.id", ondelete="CASCADE"), unique=True),
        sa.Column("purpose", sa.Text()),
        sa.Column("mechanism", sa.Text()),
        sa.Column("indications", sa.Text()),
        sa.Column("contraindications", sa.Text()),
        sa.Column("side_effects", sa.Text()),
        sa.Column("overdose", sa.Text()),
        sa.Column("pregnancy", sa.Text()),
        sa.Column("breastfeeding", sa.Text()),
        sa.Column("children", sa.Text()),
        sa.Column("elderly", sa.Text()),
        sa.Column("driving", sa.Text()),
        sa.Column("alcohol", sa.Text()),
        sa.Column("drug_interactions", sa.Text()),
        sa.Column("how_to_take", sa.Text()),
        sa.Column("max_dosage", sa.Text()),
        sa.Column("missed_dose", sa.Text()),
        sa.Column("storage", sa.Text()),
        sa.Column("shelf_life", sa.Text()),
        sa.Column("pharmacology", sa.Text()),
        sa.Column("pharmacokinetics", sa.Text()),
    )

    op.create_table(
        "drug_images",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("drug_id", sa.UUID(), sa.ForeignKey("drugs.id", ondelete="CASCADE")),
        sa.Column("image_type", sa.String(50)),
        sa.Column("url", sa.String(1000)),
        sa.Column("embedding", Vector(512)),
    )

    op.create_table(
        "scan_history",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("user_id", sa.UUID(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("drug_id", sa.UUID(), sa.ForeignKey("drugs.id", ondelete="SET NULL")),
        sa.Column("image_path", sa.String(1000)),
        sa.Column("confidence", sa.Float()),
        sa.Column("result_json", sa.dialects.postgresql.JSONB()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "favorites",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("user_id", sa.UUID(), sa.ForeignKey("users.id", ondelete="CASCADE")),
        sa.Column("drug_id", sa.UUID(), sa.ForeignKey("drugs.id", ondelete="CASCADE")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "drug_id"),
    )

    op.create_table(
        "etl_runs",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("source", sa.String(100)),
        sa.Column("status", sa.String(50)),
        sa.Column("records_processed", sa.Integer(), default=0),
        sa.Column("error_message", sa.Text()),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
    )


def downgrade() -> None:
    for table in ["etl_runs", "favorites", "scan_history", "drug_images",
                  "drug_instructions", "drug_ingredients", "drug_identifiers", "drugs", "users"]:
        op.drop_table(table)
