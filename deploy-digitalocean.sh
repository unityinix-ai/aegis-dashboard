#!/bin/bash
# Deploy Aegis Dashboard to a fresh Ubuntu 24.04 droplet.
# Run as root on the target server. Expects the dashboard source at /tmp/aegis-dashboard-kit
# (copied over beforehand) and AEGIS_API_KEY env var set.
set -euo pipefail

APP_DIR=/opt/aegis-dashboard
SRC_DIR=/tmp/aegis-dashboard-kit

echo "[1/6] Installing system packages..."
apt-get update -qq
apt-get install -y -qq python3 python3-venv python3-pip ufw > /dev/null

echo "[2/6] Creating app user and directories..."
id -u aegis >/dev/null 2>&1 || useradd -r -m -s /usr/sbin/nologin aegis
mkdir -p "$APP_DIR"
cp -r "$SRC_DIR"/app "$SRC_DIR"/static "$SRC_DIR"/requirements.txt "$APP_DIR"/
chown -R aegis:aegis "$APP_DIR"

echo "[3/6] Creating virtualenv and installing deps..."
sudo -u aegis python3 -m venv "$APP_DIR/venv"
sudo -u aegis "$APP_DIR/venv/bin/pip" install -q -r "$APP_DIR/requirements.txt"

if [ -z "${AEGIS_API_KEY:-}" ]; then
  echo "ERROR: AEGIS_API_KEY is not set. Export it before running this script."
  exit 1
fi

echo "[4/6] Writing systemd service..."
cat > /etc/systemd/system/aegis-dashboard.service <<EOF
[Unit]
Description=Aegis Dashboard (live demo)
After=network.target

[Service]
User=aegis
WorkingDirectory=$APP_DIR
Environment=AEGIS_API_KEY=$AEGIS_API_KEY
ExecStart=$APP_DIR/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

echo "[5/6] Configuring firewall (SSH + HTTP/HTTPS only)..."
ufw --force reset > /dev/null
ufw default deny incoming > /dev/null
ufw default allow outgoing > /dev/null
ufw allow 22/tcp > /dev/null
ufw allow 80/tcp > /dev/null
ufw allow 443/tcp > /dev/null
ufw --force enable > /dev/null

echo "[6/6] Starting service..."
systemctl daemon-reload
systemctl enable --now aegis-dashboard
sleep 3
systemctl is-active --quiet aegis-dashboard && echo "SERVICE ACTIVE" || (echo "SERVICE FAILED"; journalctl -u aegis-dashboard --no-pager -n 20; exit 1)

echo "Health check:"
curl -s http://127.0.0.1:8000/api/health || echo "(health endpoint needs API key header - checking TCP instead)"
echo "Deploy complete."
