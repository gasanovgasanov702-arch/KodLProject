from celery import Celery

from app.config import settings

celery_app = Celery("medvision", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    task_routes={
        "app.workers.tasks.run_identify": {"queue": "ml"},
        "app.workers.tasks.run_etl": {"queue": "etl"},
    },
)


@celery_app.task(name="app.workers.tasks.run_etl")
def run_etl_task(sources: list[str]):
    from app.etl.run import run_etl
    return run_etl(sources)


@celery_app.task(name="app.workers.tasks.run_identify")
def run_identify_task(image_path: str, user_id: str | None = None):
    import asyncio
    import uuid
    from app.database import async_session
    from app.ml.pipeline import IdentifyPipeline

    async def _run():
        pipeline = IdentifyPipeline()
        async with async_session() as db:
            uid = uuid.UUID(user_id) if user_id else None
            return await pipeline.run(db, image_path, uid)

    return asyncio.run(_run())
