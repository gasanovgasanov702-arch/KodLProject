import logging

logger = logging.getLogger(__name__)

DISCLAIMER = "Информация носит справочный характер и не заменяет консультацию врача."


class AIRecommender:
    def generate(self, drug_data: dict, ocr_text: str = "") -> dict:
        trade_name = drug_data.get("trade_name", "препарат")
        inn = drug_data.get("inn", "")
        indications = ""
        instructions = drug_data.get("instructions")
        if instructions:
            indications = getattr(instructions, "indications", None) or ""
            if isinstance(instructions, dict):
                indications = instructions.get("indications", "")

        purpose = drug_data.get("purpose") or indications or "лечения различных заболеваний"
        inn_text = f" ({inn})" if inn else ""

        summary = f"Это лекарство «{trade_name}»{inn_text} используется для {purpose[:200]}."
        usual_use = f"Обычно применяется при {purpose[:150]}." if purpose else None

        cautions = []
        if instructions:
            contra = getattr(instructions, "contraindications", None) or ""
            if isinstance(instructions, dict):
                contra = instructions.get("contraindications", "")
            if contra:
                cautions.append(contra[:150])

        caution = f"Следует соблюдать осторожность: {cautions[0]}." if cautions else \
            "Следует соблюдать осторожность при наличии хронических заболеваний и приёмe других препаратов."

        return {
            "summary": summary,
            "usual_use": usual_use,
            "caution": caution,
            "disclaimer": DISCLAIMER,
        }
