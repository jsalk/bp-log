#!/usr/bin/env bash
# install.sh — set up bp-log service
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$HOME/.local/share/bp-log/venv"
SERVICE_DIR="$HOME/.config/systemd/user"

echo "=== bp-log installer ==="

# Create venv
echo "Creating venv at $VENV_DIR ..."
mkdir -p "$(dirname "$VENV_DIR")"
python3 -m venv "$VENV_DIR"
"$VENV_DIR/bin/pip" install --quiet --upgrade pip
"$VENV_DIR/bin/pip" install --quiet -r "$SCRIPT_DIR/requirements.txt"

# Install systemd service
echo "Installing systemd user service ..."
mkdir -p "$SERVICE_DIR"
cp "$SCRIPT_DIR/bp-log.service" "$SERVICE_DIR/bp-log.service"

systemctl --user daemon-reload
systemctl --user enable bp-log.service
systemctl --user start bp-log.service

echo ""
echo "=== Done ==="
echo "Service running: systemctl --user status bp-log"
echo "Web UI: http://localhost:8080"
echo "API:    POST http://localhost:8080/bp"
echo "        GET  http://localhost:8080/bp?limit=20"
echo "        GET  http://localhost:8080/bp/stats"
echo ""
echo "From phone (via Tailscale): http://<tailscale-ip>:8080"
