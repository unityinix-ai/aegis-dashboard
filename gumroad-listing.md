# Gumroad Listing — Aegis Dashboard (STAGED, NOT PUBLISHED)

> Everything below is ready to paste into Gumroad. The listing itself
> still needs Alexander to sign in to Gumroad and create the product —
> that step is his.

## Title
Aegis Dashboard — Tamper-Evident Security Monitor

## URL slug (suggested)
aegis-dashboard

## Price
$19 USD

## Thumbnail
None yet — generate a cover (dark dashboard motif) before publishing.

## Description (paste into Gumroad)

Watch your own API like a security team would.

The Aegis Dashboard is a self-hosted security console built on FastAPI and
SQLite. Every request you send it gets evaluated against the rule engine —
IP blocklist, SQL-injection tripwire — and every verdict is hash-chained
into a tamper-evident audit ledger, streamed live to a dark-mode dashboard,
and re-verifiable on demand.

**What it does:**

- **Evaluates requests** — POST any `{source_ip, endpoint, payload}` and get
  an allow/block verdict with the rule that fired
- **Tamper-evident audit ledger** — every verdict is SHA-256 hash-chained to
  the one before it. Edit or delete a row and `/api/ledger/verify` fails the
  whole chain — you'll know
- **Live dashboard** — dark-mode monitor with a real-time event stream over
  WebSockets, rule status, and threat level
- **API-key auth** — all API routes require your `X-API-Key` when you set
  `AEGIS_API_KEY`; unset it and the server warns you it's in open dev mode

**Honest framing, because it's a security product:** the ledger is
tamper-*evident*, not tamper-*proof* — it detects edits after the fact, it
doesn't prevent them, so protect the database file. The SQL-injection guard
is a demo tripwire, not a replacement for parameterized queries or a real
WAF. The code says exactly what it is, and the tests prove the audit chain
works: clean chain verifies, tampered chain fails.

For builders who want a visible, verifiable security layer over their own
services — and a codebase they can extend.

## What's in the download
`aegis-dashboard-kit.zip` — the full FastAPI app (`app/`), the dark-mode
dashboard (`static/`), a test suite (`tests/`), and a README with setup,
API reference, and honest security notes.

## Tags (suggested)
security, audit log, fastapi, python, devtools, self-hosted

## License note (include in description or as a file)
Single-user license. You may use and modify this code in your own projects.
You may not resell or redistribute the kit itself.

## Refund policy (suggested)
Digital download — refunds at seller's discretion.

---

## Publishing checklist (Alexander's steps)
1. Sign in to Gumroad (gumroad.com).
2. New product → Digital product → upload `aegis-dashboard-kit.zip`.
3. Paste the title, price ($19), and description above.
4. Upload a thumbnail (cover not yet made — generate one first).
5. Add tags, set the license/refund note, publish.
