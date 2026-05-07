from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session, select
from core.database import get_session
from models.alert import Alert
from typing import Annotated

router = APIRouter()

# Crear nueva alerta
@router.post("/alerts/")
def create_alert(alert: Alert, session: Session = Depends(get_session)) -> Alert:
    session.add(alert)
    session.commit()
    session.refresh(alert)
    return alert

# Obtener todas las alertas
@router.get("/alerts/")
def read_alerts(
    session: Session = Depends(get_session),
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
) -> list[Alert]:
    alerts = session.exec(select(Alert).offset(offset).limit(limit)).all()
    return alerts

# Obtener una alerta
@router.get("/alerts/{alert_id}")
def read_alert(alert_id: int, session: Session = Depends(get_session)) -> Alert:
    alert = session.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert

# Eliminar una alerta
@router.delete("/alerts/{alert_id}")
def delete_alert(alert_id: int, session: Session = Depends(get_session)):
    alert = session.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    session.delete(alert)
    session.commit()
    return {"ok": True}