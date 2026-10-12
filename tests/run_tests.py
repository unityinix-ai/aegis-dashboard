"""Aegis Dashboard test suite. Run: python tests/run_tests.py (from project root)."""
import os
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ledger import AegisLedger
from app.aegis import AegisEngine
from app.models import EventType, SeverityLevel, SecurityEvaluationRequest

passed = failed = 0


def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
        print(f"  PASS {name}")
    else:
        failed += 1
        print(f"  FAIL {name}")


print("ledger — hash chain")
db = os.path.join(tempfile.mkdtemp(), "test.db")
ledger = AegisLedger(db_path=db)
e1 = ledger.record_entry(EventType.SYSTEM_ALERT, SeverityLevel.INFO, "tester", "BOOT", {"v": 1})
e2 = ledger.record_entry(EventType.POLICY_VIOLATION, SeverityLevel.CRITICAL, "10.0.0.99", "EVAL /x", {"allowed": False})
check("records stored", len(ledger.get_entries()) == 2)
check("chain links prev_hash", e2.prev_hash == e1.entry_hash)
check("genesis prev is zeros", e1.prev_hash == "0" * 64)
check("verify_integrity passes", ledger.verify_integrity() is True)

print("ledger — tamper evidence")
conn = sqlite3.connect(db)
conn.execute("UPDATE ledger SET action='FORGED' WHERE id=1")
conn.commit()
conn.close()
check("edit detected", ledger.verify_integrity() is False)
conn = sqlite3.connect(db)
conn.execute("DELETE FROM ledger WHERE id=2")
conn.commit()
conn.close()
check("deletion detected", ledger.verify_integrity() is False)

print("engine — verdicts")
eng = AegisEngine()
r_ok = eng.evaluate_request(SecurityEvaluationRequest(source_ip="192.168.1.10", endpoint="/api/v1/auth", payload={"user": "admin"}))
r_sqli = eng.evaluate_request(SecurityEvaluationRequest(source_ip="192.168.1.10", endpoint="/api/v1/auth", payload={"q": "' OR 1=1 --"}))
r_ip = eng.evaluate_request(SecurityEvaluationRequest(source_ip="10.0.0.99", endpoint="/x", payload={}))
check("clean request allowed", r_ok.allowed is True)
check("sqli blocked by R002", (not r_sqli.allowed) and r_sqli.rule_triggered == "R002")
check("blacklisted ip blocked by R001", (not r_ip.allowed) and r_ip.rule_triggered == "R001")
check("all blocklist IPs are valid IPv4", all(
    len(p.split(".")) == 4 and all(0 <= int(o) <= 255 for o in p.split("."))
    for p in eng.blocked_ips
))

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
