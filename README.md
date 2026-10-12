# Aegis Dashboard

A real-time security monitoring and cryptographically verifiable audit logging
application built with **FastAPI** and **SQLite**.

What you bought: a self-hosted security console. Point it at your own request
traffic, and every evaluation is hash-chained into a tamper-evident audit
ledger, streamed live to a dark-mode dashboard over WebSockets, and
re-verifiable on demand.

## Quickstart

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set an API key (required for production):
   ```bash
   export AEGIS_API_KEY="your-secret-key"
   ```
   All `/api/*` routes require it as the `X-API-Key` header. The dashboard
   has a key field (top right) that remembers it in your browser. If the
   variable is unset, the API runs open and logs a warning — dev mode only.
3. Run the server:
   ```bash
   uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
   Bind to `127.0.0.1` for local use. Expose `0.0.0.0` only behind a firewall
   or reverse proxy you trust.
4. Open the dashboard at http://localhost:8000
5. Run the tests:
   ```bash
   python tests/run_tests.py
   ```

## API

- `GET /api/health` — service + engine status
- `POST /api/security/evaluate` — evaluate a request
  `{source_ip, endpoint, payload}`; the verdict is hash-chained into the
  ledger and broadcast over WebSocket
- `GET /api/ledger?limit=50` — recent ledger entries
- `GET /api/ledger/verify` — recompute the full hash chain;
  `{"integrity_valid": true/false}`
- `WS /ws/audit` — live broadcast of new ledger entries

## What's inside

- `app/aegis.py` — evaluation engine: IP blocklist (R001), SQL-injection
  heuristic tripwire (R002), plus a declared rate-limit rule (R003, log-only)
- `app/ledger.py` — tamper-evident log ledger using SHA-256 hash chaining
  (`prev_hash` + payload); edit or delete any row and `/api/ledger/verify`
  fails the whole chain
- `app/main.py` — FastAPI routing, WebSocket streaming, static file delivery
- `static/index.html` — dark-mode dashboard with live event stream

## Security notes (read before deploying)

- All `/api/*` routes require the `X-API-Key` header when `AEGIS_API_KEY` is
  set. Without it the API runs open (dev mode) and logs a warning at startup.
- The ledger is tamper-*evident*, not tamper-*proof*: hash chaining detects
  edits and deletions after the fact; it does not prevent them. Protect the
  SQLite file and restrict DB access accordingly.
- The SQL-injection guard is a simple substring tripwire for demos — it is
  not a substitute for parameterized queries or a real WAF.
- The `/ws/audit` stream does not require the API key; the ledger entries it
  carries contain no secrets, but bind to localhost if that bothers you.
