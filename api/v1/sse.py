import asyncio
from fastapi import APIRouter, Depends
from fastapi.sse import EventSourceResponse
from sqlmodel import Session, select
from core.database import get_session
from models.alert import Alert

router = APIRouter()

# SSE para nuevas alertas
@router.get("/sse", response_class=EventSourceResponse)
async def sse_items(session: Session = Depends(get_session)):
    last_id = 0
    while True:
        alerts = session.exec(
            select(Alert)
            .where(Alert.id > last_id)
            .order_by(Alert.id)
            .limit(100)
        ).all()
        for alert in alerts:
            yield alert
            last_id = alert.id

        await asyncio.sleep(2)   