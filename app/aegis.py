from typing import List
from app.models import SecurityEvaluationRequest, SecurityEvaluationResponse, SecurityRule


class AegisEngine:
    def __init__(self):
        self.blocked_ips: set = {"203.0.113.99", "10.0.0.99"}
        self.rules: List[SecurityRule] = [
            SecurityRule(rule_id="R001", name="Block Malicious IP", action="BLOCK"),
            SecurityRule(rule_id="R002", name="SQL Injection Guard", action="BLOCK"),
            SecurityRule(rule_id="R003", name="Rate Limit Threshold", action="LOG"),
        ]

    def evaluate_request(self, req: SecurityEvaluationRequest) -> SecurityEvaluationResponse:
        # Check IP blacklist
        if req.source_ip in self.blocked_ips:
            return SecurityEvaluationResponse(
                allowed=False,
                reason=f"IP {req.source_ip} is blacklisted by Aegis Shield.",
                rule_triggered="R001",
            )

        # Check payload basic SQLi heuristic
        payload_str = str(req.payload).lower()
        sqli_patterns = ["union select", "drop table", "--", "1=1"]
        if any(pattern in payload_str for pattern in sqli_patterns):
            return SecurityEvaluationResponse(
                allowed=False,
                reason="SQL injection pattern detected in payload.",
                rule_triggered="R002",
            )

        return SecurityEvaluationResponse(
            allowed=True, reason="Request passed all Aegis security checks."
        )

    def get_status(self) -> dict:
        return {
            "status": "ACTIVE",
            "active_rules": len([r for r in self.rules if r.enabled]),
            "blocked_ips_count": len(self.blocked_ips),
            "threat_level": "LOW",
        }
