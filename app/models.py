from datetime import datetime, timezone
from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class SeverityLevel(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class EventType(str, Enum):
    AUTH_SUCCESS = "AUTH_SUCCESS"
    AUTH_FAILURE = "AUTH_FAILURE"
    POLICY_VIOLATION = "POLICY_VIOLATION"
    SYSTEM_ALERT = "SYSTEM_ALERT"
    LEDGER_RECORD = "LEDGER_RECORD"


class SecurityRule(BaseModel):
    rule_id: str
    name: str
    enabled: bool = True
    action: str  # "ALLOW", "BLOCK", "LOG"


class SecurityEvaluationRequest(BaseModel):
    source_ip: str
    endpoint: str
    payload: Dict[str, Any] = Field(default_factory=dict)


class SecurityEvaluationResponse(BaseModel):
    allowed: bool
    reason: str
    rule_triggered: Optional[str] = None


class LedgerEntry(BaseModel):
    id: Optional[int] = None
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    event_type: EventType
    severity: SeverityLevel
    actor: str
    action: str
    details: Dict[str, Any] = Field(default_factory=dict)
    prev_hash: Optional[str] = None
    entry_hash: Optional[str] = None
