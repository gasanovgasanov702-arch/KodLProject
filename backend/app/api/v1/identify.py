from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.ml.pipeline import IdentifyPipeline
from app.schemas import IdentifyResponse

router = APIRouter(prefix="/identify", tags=["Identify"])

_pipeline: IdentifyPipeline | None = None


def get_pipeline() -> IdentifyPipeline:
    global _pipeline
    if _pipeline is None:
        _pipeline = IdentifyPipeline()
    return _pipeline


@router.post("", response_model=IdentifyResponse)
async def identify_drug(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    pipeline: IdentifyPipeline = Depends(get_pipeline),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    import aiofiles
    import os
    import uuid
    from app.config import settings

    os.makedirs(settings.upload_dir, exist_ok=True)
    ext = os.path.splitext(file.filename or "image.jpg")[1] or ".jpg"
    filename = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(settings.upload_dir, filename)

    content = await file.read()
    if len(content) > settings.max_upload_size_mb * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"File too large (max {settings.max_upload_size_mb}MB)")

    async with aiofiles.open(filepath, "wb") as f:
        await f.write(content)

    return await pipeline.run(db, filepath)
