import asyncio
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.sse import EventSourceResponse

from config import settings

from typing import Annotated
from sqlmodel import Field, Session, SQLModel, create_engine, select
from contextlib import asynccontextmanager


# Modelos
class Alert(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str
    description: str
    severity: str = Field(index=True)

# Conexión a Base de datos SQLite
sqlite_url = f"sqlite:///{settings.database_url}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

# Ciclo de vida de la app
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


# Intancia de la app
app = FastAPI(lifespan=lifespan)

html = """
<!DOCTYPE html>
<html>
    <head>
        <title>Pulso | Live notifications</title>
    </head>
    <body>
        <h1>Alerts</h1>
        <ul id='messages'>
        </ul>
        <script>
            var evtSource = new EventSource("/alerts/stream");
            evtSource.onmessage = function (e) {
                // var newElement = document.createElement("li");

                // newElement.innerHTML = "message: " + e.data;
                // eventList.appendChild(newElement);
                console.log(e)
            };

            evtSource.addEventListener("done", function(e) {
                console.log(e)
                evtSource.close();
            });
        </script>
    </body>
</html>
"""

# Vista principal (raíz)
@app.get("/")
def get():
    return HTMLResponse(html)

# SSE Stream para nuevas alertas
@app.get("/alerts/stream", response_class=EventSourceResponse)
async def sse_items(session: SessionDep):
    cursor = 0
    while True:
        alerts = session.exec(
            select(Alert)
            .where(Alert.id > cursor)
            .order_by(Alert.id)
            .limit(100)
        ).all()
        for alert in alerts:
            yield alert
            cursor = alert.id

        await asyncio.sleep(2)

# Crear nueva alerta
@app.post("/alerts/")
def create_alert(alert: Alert, session: SessionDep) -> Alert:
    session.add(alert)
    session.commit()
    session.refresh(alert)
    return alert

# Obtener todas las alertas
@app.get("/alerts/")
def read_alerts(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
) -> list[Alert]:
    alerts = session.exec(select(Alert).offset(offset).limit(limit)).all()
    return alerts

# Obtener una alerta
@app.get("/alerts/{alert_id}")
def read_alert(alert_id: int, session: SessionDep) -> Alert:
    alert = session.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert

# Eliminar una alerta
@app.delete("/alerts/{alert_id}")
def delete_alert(alert_id: int, session: SessionDep):
    alert = session.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    session.delete(alert)
    session.commit()
    return {"ok": True}
    