from fastapi import APIRouter
from api.v1 import alerts, sse

router = APIRouter()

router.include_router(alerts.router, tags=["Alerts"])
router.include_router(sse.router, tags=["SSE"])