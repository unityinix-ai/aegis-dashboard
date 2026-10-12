import os
import logging
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Header
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import List, Optional

from app.models import (
    SecurityEvaluationRequest,
    SecurityEvaluationResponse,
    LedgerEntry,
    EventType,
    SeverityLevel,
)
from app.ledger import AegisLedger
from app.aegis import AegisEngine

log = logging.getLogger("aegis")

# Ensure audit directory exists
os.makedirs("audit", exist_ok=True)

app = FastAPI(title="Aegis Dashboard API", version="1.0.0")

# Serve static assets
app.mount("/static", StaticFiles(directory="static"), name="static")

ledger = AegisLedger()
aegis = AegisEngine()

API_KEY = os.environ.get("AEGIS_API_KEY")
if not API_KEY:
    log.warning(
        "AEGIS_API_KEY is not set — API routes are OPEN. "
        "Set AEGIS_API_KEY in production."
    )


async def require_api_key(x_api_key: Optional[str] = Header(default=None)):
    """Require the API key on protected routes when one is configured."""
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_json(message)


manager = ConnectionManager()


@app.get("/")
async def read_index():
    return FileResponse("static/index.html")


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "aegis": aegis.get_status()}


@app.post(
    "/api/security/evaluate",
    response_model=SecurityEvaluationResponse,
    dependencies=[],
)
async def evaluate_security(
    req: SecurityEvaluationRequest,
    x_api_key: Optional[str] = Header(default=None),
):
    await require_api_key(x_api_key)
    result = aegis.evaluate_request(req)

    # Record event in audit ledger
    severity = SeverityLevel.INFO if result.allowed else SeverityLevel.CRITICAL
    event_type = EventType.AUTH_SUCCESS if result.allowed else EventType.POLICY_VIOLATION

    entry = ledger.record_entry(
        event_type=event_type,
        severity=severity,
        actor=req.source_ip,
        action=f"EVALUATE {req.endpoint}",
        details={
            "allowed": result.allowed,
            "reason": result.reason,
            "rule": result.rule_triggered,
        },
    )

    # Broadcast log over websocket
    await manager.broadcast(entry.model_dump())
    return result


@app.get("/api/ledger", response_model=List[LedgerEntry])
async def get_ledger_logs(
    limit: int = 50, x_api_key: Optional[str] = Header(default=None)
):
    await require_api_key(x_api_key)
    return ledger.get_entries(limit=limit)


@app.get("/api/ledger/verify")
async def verify_ledger(x_api_key: Optional[str] = Header(default=None)):
    await require_api_key(x_api_key)
    is_valid = ledger.verify_integrity()
    return {"integrity_valid": is_valid}


@app.websocket("/ws/audit")
async def websocket_audit_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()  # Keepalive listener
    except WebSocketDisconnect:
        manager.disconnect(websocket)
