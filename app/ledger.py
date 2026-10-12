import sqlite3
import json
import hashlib
from typing import List, Optional
from datetime import datetime, timezone
from app.models import LedgerEntry, EventType, SeverityLevel


class AegisLedger:
    def __init__(self, db_path: str = "audit/aegis_ledger.db"):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS ledger (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    action TEXT NOT NULL,
                    details TEXT NOT NULL,
                    prev_hash TEXT,
                    entry_hash TEXT NOT NULL
                )
            """)
            conn.commit()

    def _calculate_hash(
        self,
        prev_hash: str,
        timestamp: str,
        event_type: str,
        actor: str,
        action: str,
        details_str: str,
    ) -> str:
        payload = f"{prev_hash}{timestamp}{event_type}{actor}{action}{details_str}"
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def get_last_entry(self) -> Optional[dict]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM ledger ORDER BY id DESC LIMIT 1")
            row = cursor.fetchone()
            return dict(row) if row else None

    def record_entry(
        self,
        event_type: EventType,
        severity: SeverityLevel,
        actor: str,
        action: str,
        details: dict,
    ) -> LedgerEntry:
        last_entry = self.get_last_entry()
        prev_hash = last_entry["entry_hash"] if last_entry else "0" * 64
        timestamp = datetime.now(timezone.utc).isoformat()
        details_str = json.dumps(details, sort_keys=True)

        entry_hash = self._calculate_hash(
            prev_hash, timestamp, event_type.value, actor, action, details_str
        )

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO ledger (timestamp, event_type, severity, actor, action, details, prev_hash, entry_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    timestamp,
                    event_type.value,
                    severity.value,
                    actor,
                    action,
                    details_str,
                    prev_hash,
                    entry_hash,
                ),
            )
            entry_id = cursor.lastrowid
            conn.commit()

        return LedgerEntry(
            id=entry_id,
            timestamp=timestamp,
            event_type=event_type,
            severity=severity,
            actor=actor,
            action=action,
            details=details,
            prev_hash=prev_hash,
            entry_hash=entry_hash,
        )

    def get_entries(self, limit: int = 50) -> List[LedgerEntry]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM ledger ORDER BY id DESC LIMIT ?", (limit,)
            )
            rows = cursor.fetchall()
            entries = []
            for row in rows:
                r = dict(row)
                r["details"] = json.loads(r["details"])
                entries.append(LedgerEntry(**r))
            return entries

    def verify_integrity(self) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM ledger ORDER BY id ASC")
            rows = cursor.fetchall()
            expected_prev = "0" * 64

            for row in rows:
                r = dict(row)
                calc_hash = self._calculate_hash(
                    expected_prev,
                    r["timestamp"],
                    r["event_type"],
                    r["actor"],
                    r["action"],
                    r["details"],
                )
                if calc_hash != r["entry_hash"] or r["prev_hash"] != expected_prev:
                    return False
                expected_prev = r["entry_hash"]
        return True
