from fastapi import APIRouter
from views import alerts

router = APIRouter()

router.include_router(alerts.router, tags=["Alerts"])