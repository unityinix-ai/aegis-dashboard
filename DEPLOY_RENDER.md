# Deploy the Aegis Dashboard — free, Render

FastAPI + static assets. One free Render web service, no card.

**His-hand setup** (render.com → New → Web Service → connect
`unityinix-ai/aegis-dashboard`, Plan: **Free**):
- Runtime: **Docker** (auto-detected from the Dockerfile).
- **Environment → Environment Variables** — add:
  - `AEGIS_API_KEY` = a long random string. Without it, the API routes are
    OPEN (the app warns at boot). This is the dashboard's front door — set it.
- Deploy. Health check: `/` should serve the dashboard.

**Sleep caveat:** free tier sleeps after ~15 min idle (30–50s cold start).
Add the public URL to `~/workspace/product/aurora-license-server/deploy/warm-urls.txt`
and the Paimon alarm cron's silent warm-ping keeps it awake inside the free
750 hrs/month allowance.

**Verified pre-deploy:** 10/10 hardening tests passed (API-key auth).
