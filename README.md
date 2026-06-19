# bp-log

Lightweight blood pressure logging service. Log readings from your phone, terminal, or via API — all data stays in a single CSV file.

## Why

Blood pressure tracking via an AI agent created a new session for every reading. This service handles the mechanical part (append to CSV) without any AI overhead. Use the agent only when you want analysis.

## Architecture

```
Phone (anywhere via Tailscale)
    │
    ├─ Web form  ──→  bp-log service (FastAPI)
    │   POST /bp      Port 8080
    │                  → ~/blood_pressure.csv
    │
    ├─ curl/API  ──→  Same endpoint
    │
    └─ Terminal   ──→  bp fish function
                       Direct CSV append

Analysis: Ask Hermes agent to read the CSV
```

## Quick Start

```bash
# Install
chmod +x install.sh
./install.sh

# Or manually:
python3 -m venv ~/.local/share/bp-log/venv
~/.local/share/bp-log/venv/bin/pip install -r requirements.txt
~/.local/share/bp-log/venv/bin/uvicorn bp_log.service:app --host 0.0.0.0 --port 8080
```

## Usage

### Web UI (phone/desktop)

Open `http://localhost:8080` — clean dark form optimized for mobile. Add to home screen as a PWA-style shortcut.

From phone via Tailscale: `http://<tailscale-ip>:8080`

### API

```bash
# Log a reading (structured)
curl -X POST http://localhost:8080/bp \
  -H "Content-Type: application/json" \
  -d '{"systolic": 120, "diastolic": 80, "pulse": 72}'

# Log a reading (text)
curl -X POST http://localhost:8080/bp \
  -H "Content-Type: application/json" \
  -d '{"text": "120/80 72 after walking"}'

# Recent readings
curl http://localhost:8080/bp?limit=10

# Statistics
curl http://localhost:8080/bp/stats

# Health check
curl http://localhost:8080/health
```

### Terminal (fish function)

Source `bp.fish` or add it to your fish config:

```fish
# In ~/.config/fish/config.fish or your aliases file:
source /path/to/bp-log/bp.fish

# Usage:
bp 120/80 72
bp 120/80 72 "after walking"
bp --recent
bp --recent 20
bp --stats
bp --web
```

## Systemd Service

The install script sets up a user-level systemd service:

```bash
systemctl --user status bp-log    # Check status
systemctl --user restart bp-log   # Restart
journalctl --user -u bp-log -f    # View logs
```

The service binds to `0.0.0.0:8080`. If using Tailscale, it's accessible at `http://<tailscale-ip>:8080`.

## CSV Format

Compatible with the existing `~/blood_pressure.csv`:

```
Date,Time,Systolic,Diastolic,Pulse,Note
2026-06-18,4:13 PM,126,89,81,
```

The service reads and writes to this same file. The agent can still read it for analysis.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Web form (mobile-friendly) |
| POST | `/bp` | Log a reading |
| GET | `/bp` | List readings (query: `limit`, `offset`) |
| GET | `/bp/stats` | Summary statistics |
| GET | `/health` | Health check |

## Project Structure

```
bp-log/
├── bp_log/
│   ├── __init__.py
│   ├── service.py        # FastAPI app
│   ├── models.py         # Pydantic models + text parser
│   └── csv_handler.py    # CSV read/write
├── static/
│   └── index.html        # Mobile web form
├── bp.fish               # Fish shell function
├── bp-log.service        # Systemd unit file
├── install.sh            # Installer script
├── requirements.txt
└── README.md
```
