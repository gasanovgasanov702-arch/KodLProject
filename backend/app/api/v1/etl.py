from fastapi import APIRouter, BackgroundTasks

from app.schemas import MessageResponse

router = APIRouter(prefix="/etl", tags=["ETL"])


@router.post("/trigger", response_model=MessageResponse)
async def trigger_etl(
    background_tasks: BackgroundTasks,
    sources: str = "dailymed,rxnorm,openfda",
):
    from app.etl.run import run_etl
    source_list = [s.strip() for s in sources.split(",")]
    background_tasks.add_task(run_etl, source_list)
    return MessageResponse(message=f"ETL started for sources: {', '.join(source_list)}")
