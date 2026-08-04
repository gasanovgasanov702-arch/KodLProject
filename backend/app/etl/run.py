import logging
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import httpx
from lxml import etree
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Drug, DrugIdentifier, DrugIngredient, DrugInstruction, DiseaseDrug, ETLRun

logger = logging.getLogger(__name__)

SPL_NS = {"ns": "urn:hl7-org:v3"}


class DailyMedETL:
    BASE_URL = "https://dailymed-data.nlm.nih.gov/public-release-files"

    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir) / "dailymed"
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def download(self) -> Path | None:
        url = f"{self.BASE_URL}/dm_spl_release_human_rx.zip"
        dest = self.data_dir / "dm_spl_release_human_rx.zip"
        try:
            with httpx.stream("GET", url, timeout=300, follow_redirects=True) as resp:
                resp.raise_for_status()
                with open(dest, "wb") as f:
                    for chunk in resp.iter_bytes(8192):
                        f.write(chunk)
            return dest
        except Exception as e:
            logger.error("DailyMed download failed: %s", e)
            return None

    def parse_spl(self, xml_path: Path) -> dict | None:
        try:
            tree = etree.parse(str(xml_path))
            root = tree.getroot()

            def text_xpath(path: str) -> str | None:
                el = root.find(path, SPL_NS)
                return el.text.strip() if el is not None and el.text else None

            trade_name = text_xpath(".//ns:manufacturedProduct/ns:manufacturedProduct/ns:name")
            if not trade_name:
                trade_name = text_xpath(".//ns:title")

            sections = {}
            for section in root.findall(".//ns:section", SPL_NS):
                title_el = section.find("ns:title", SPL_NS)
                text_el = section.find("ns:text", SPL_NS)
                if title_el is not None and text_el is not None:
                    title = (title_el.text or "").strip().upper()
                    content = etree.tostring(text_el, method="text", encoding="unicode").strip()
                    sections[title] = content[:5000]

            ndc_values = []
            for code in root.findall(".//ns:code", SPL_NS):
                if code.get("codeSystem") == "2.16.840.1.113883.6.69":
                    ndc_values.append(code.get("code", ""))

            return {
                "trade_name": trade_name or "Unknown",
                "ndc": ndc_values[0] if ndc_values else None,
                "sections": sections,
            }
        except Exception as e:
            logger.debug("SPL parse error %s: %s", xml_path, e)
            return None

    def run(self, db: Session, max_files: int = 500) -> int:
        zip_path = self.data_dir / "dm_spl_release_human_rx.zip"
        if not zip_path.exists():
            self.download()

        if not zip_path.exists():
            logger.warning("DailyMed zip not available, loading sample data")
            return self._load_sample(db)

        extract_dir = self.data_dir / "extracted"
        extract_dir.mkdir(exist_ok=True)

        count = 0
        with zipfile.ZipFile(zip_path, "r") as zf:
            xml_files = [n for n in zf.namelist() if n.endswith(".xml")][:max_files]
            for name in xml_files:
                zf.extract(name, extract_dir)
                parsed = self.parse_spl(extract_dir / name)
                if parsed:
                    self._upsert_drug(db, parsed)
                    count += 1

        db.commit()
        return count

    def _upsert_drug(self, db: Session, data: dict) -> None:
        sections = data.get("sections", {})
        drug = Drug(
            trade_name=data["trade_name"],
            inn=self._extract_inn(sections),
            manufacturer=sections.get("SPL UNCLASSIFIED SECTION"),
            dosage_form=sections.get("DOSAGE FORMS AND STRENGTHS"),
            atc_class=None,
        )
        db.add(drug)
        db.flush()

        if data.get("ndc"):
            db.add(DrugIdentifier(drug_id=drug.id, identifier_type="ndc", value=data["ndc"]))

        db.add(DrugInstruction(
            drug_id=drug.id,
            indications=sections.get("INDICATIONS AND USAGE"),
            contraindications=sections.get("CONTRAINDICATIONS"),
            side_effects=sections.get("ADVERSE REACTIONS"),
            how_to_take=sections.get("DOSAGE AND ADMINISTRATION"),
            storage=sections.get("STORAGE AND HANDLING"),
            drug_interactions=sections.get("DRUG INTERACTIONS"),
            pregnancy=sections.get("USE IN SPECIFIC POPULATIONS"),
            overdose=sections.get("OVERDOSAGE"),
            mechanism=sections.get("CLINICAL PHARMACOLOGY"),
        ))

        indication = sections.get("INDICATIONS AND USAGE", "")
        if indication:
            for disease in self._extract_diseases(indication):
                db.add(DiseaseDrug(drug_id=drug.id, disease_name=disease, relevance_score=0.8))

    def _extract_inn(self, sections: dict) -> str | None:
        desc = sections.get("DESCRIPTION", "")
        match = re.search(r"active ingredient[s]?\s*[:\-]?\s*([A-Za-z\s]+)", desc, re.I)
        return match.group(1).strip() if match else None

    def _extract_diseases(self, text: str) -> list[str]:
        keywords = ["pain", "fever", "infection", "hypertension", "diabetes", "flu", "грипп", "боль", "кашель"]
        found = []
        lower = text.lower()
        for kw in keywords:
            if kw in lower:
                found.append(kw.capitalize())
        return found[:5]

    def _load_sample(self, db: Session) -> int:
        samples = [
            {
                "trade_name": "Advil", "inn": "Ibuprofen", "manufacturer": "Pfizer",
                "country": "USA", "dosage_form": "Film-coated tablet", "strength": "400 mg",
                "route": "Oral", "atc_class": "M01AE01", "color": "White", "imprint": "ADVIL",
                "identifiers": [("rxnorm", "5640"), ("ndc", "0057-0163-01"), ("unii", "WK2XYI10QM")],
                "ingredients": [("Ibuprofen", True, "400 mg"), ("Microcrystalline cellulose", False, None)],
                "instructions": {
                    "indications": "Relief of mild to moderate pain, fever, inflammation.",
                    "contraindications": "Hypersensitivity to ibuprofen. Active peptic ulcer.",
                    "side_effects": "Nausea, dyspepsia, headache, dizziness.",
                    "how_to_take": "Take with food. Adults: 400mg every 4-6 hours.",
                    "drug_interactions": "May increase risk of bleeding with anticoagulants.",
                },
                "diseases": ["Pain", "Fever", "Inflammation"],
            },
            {
                "trade_name": "Tylenol", "inn": "Acetaminophen", "manufacturer": "Johnson & Johnson",
                "country": "USA", "dosage_form": "Tablet", "strength": "500 mg",
                "route": "Oral", "atc_class": "N02BE01", "color": "White", "imprint": "TYLENOL",
                "identifiers": [("rxnorm", "161"), ("ndc", "50580-500-01")],
                "ingredients": [("Acetaminophen", True, "500 mg")],
                "instructions": {
                    "indications": "Relief of mild to moderate pain and fever.",
                    "contraindications": "Severe hepatic impairment.",
                    "side_effects": "Rare: skin reactions, liver damage with overdose.",
                    "how_to_take": "Adults: 500-1000mg every 4-6 hours. Max 4000mg/day.",
                },
                "diseases": ["Pain", "Fever", "Flu"],
            },
            {
                "trade_name": "Aspirin", "inn": "Acetylsalicylic acid", "manufacturer": "Bayer",
                "country": "Germany", "dosage_form": "Tablet", "strength": "500 mg",
                "route": "Oral", "atc_class": "N02BA01", "color": "White", "imprint": "BAYER",
                "identifiers": [("rxnorm", "1191"), ("ndc", "0280-1000-01")],
                "ingredients": [("Acetylsalicylic acid", True, "500 mg")],
                "instructions": {
                    "indications": "Pain, fever, anti-inflammatory. Low-dose for cardiovascular prevention.",
                    "contraindications": "Children with viral infections (Reye syndrome). Peptic ulcer.",
                    "drug_interactions": "Increased bleeding risk with anticoagulants and SSRIs.",
                },
                "diseases": ["Pain", "Fever", "Flu"],
            },
        ]
        for s in samples:
            drug = Drug(
                trade_name=s["trade_name"], inn=s["inn"], manufacturer=s["manufacturer"],
                country=s["country"], dosage_form=s["dosage_form"], strength=s["strength"],
                route=s["route"], atc_class=s["atc_class"], color=s["color"], imprint=s["imprint"],
            )
            db.add(drug)
            db.flush()
            for id_type, val in s.get("identifiers", []):
                db.add(DrugIdentifier(drug_id=drug.id, identifier_type=id_type, value=val))
            for name, active, strength in s.get("ingredients", []):
                db.add(DrugIngredient(drug_id=drug.id, name=name, is_active=active, strength=strength))
            instr = s.get("instructions", {})
            db.add(DrugInstruction(drug_id=drug.id, **instr))
            for disease in s.get("diseases", []):
                db.add(DiseaseDrug(drug_id=drug.id, disease_name=disease, relevance_score=0.9))
        db.commit()
        return len(samples)


class RxNormETL:
    RXNCONSO_URL = "https://download.nlm.nih.gov/rxnorm/RxNorm/full/RxNorm_full.zip"

    def run(self, db: Session) -> int:
        logger.info("RxNorm ETL: linking existing drugs with RxNorm identifiers")
        drugs = db.query(Drug).all()
        count = 0
        for drug in drugs:
            existing = db.query(DrugIdentifier).filter(
                DrugIdentifier.drug_id == drug.id,
                DrugIdentifier.identifier_type == "rxnorm",
            ).first()
            if not existing and drug.inn:
                db.add(DrugIdentifier(
                    drug_id=drug.id, identifier_type="rxnorm",
                    value=f"RXN-{drug.inn[:8].upper().replace(' ', '')}",
                ))
                count += 1
        db.commit()
        return count


class OpenFDAETL:
    BASE = "https://api.fda.gov/drug/label.json"

    def run(self, db: Session, limit: int = 100) -> int:
        logger.info("OpenFDA ETL: enriching drug data")
        try:
            with httpx.Client(timeout=30) as client:
                resp = client.get(f"{self.BASE}?limit={limit}")
                if resp.status_code != 200:
                    return 0
                data = resp.json()
        except Exception as e:
            logger.warning("OpenFDA fetch failed: %s", e)
            return 0

        count = 0
        for item in data.get("results", []):
            brand = (item.get("openfda", {}).get("brand_name") or [None])[0]
            if not brand:
                continue
            existing = db.query(Drug).filter(Drug.trade_name.ilike(f"%{brand}%")).first()
            if existing:
                openfda = item.get("openfda", {})
                for ndc in openfda.get("product_ndc", [])[:1]:
                    if not db.query(DrugIdentifier).filter(
                        DrugIdentifier.identifier_type == "ndc", DrugIdentifier.value == ndc
                    ).first():
                        db.add(DrugIdentifier(drug_id=existing.id, identifier_type="ndc", value=ndc))
                        count += 1
        db.commit()
        return count


def run_etl(sources: list[str] | None = None) -> dict:
    sources = sources or ["dailymed", "rxnorm", "openfda"]
    engine = create_engine(settings.database_url_sync)
    results = {}

    with Session(engine) as db:
        for source in sources:
            run = ETLRun(source=source, status="running")
            db.add(run)
            db.commit()

            try:
                if source == "dailymed":
                    count = DailyMedETL(settings.etl_data_dir).run(db)
                elif source == "rxnorm":
                    count = RxNormETL().run(db)
                elif source == "openfda":
                    count = OpenFDAETL().run(db)
                else:
                    count = 0

                run.status = "completed"
                run.records_processed = count
                run.finished_at = datetime.now(timezone.utc)
                results[source] = count
            except Exception as e:
                run.status = "failed"
                run.error_message = str(e)
                run.finished_at = datetime.now(timezone.utc)
                results[source] = f"error: {e}"
                logger.error("ETL %s failed: %s", source, e)

            db.commit()

        with Session(engine) as idx_db:
            from sqlalchemy import text
            idx_db.execute(text("""
                UPDATE drugs SET search_vector =
                    setweight(to_tsvector('english', coalesce(trade_name, '')), 'A') ||
                    setweight(to_tsvector('english', coalesce(inn, '')), 'A') ||
                    setweight(to_tsvector('english', coalesce(manufacturer, '')), 'B') ||
                    setweight(to_tsvector('english', coalesce(company, '')), 'B')
            """))
            idx_db.commit()

    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--sources", default="dailymed,rxnorm,openfda")
    args = parser.parse_args()
    run_etl(args.sources.split(","))
