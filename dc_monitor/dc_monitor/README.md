# Smart Data Center Infrastructure Monitoring

A simple base project that monitors data center racks (temperature, humidity,
power draw, CPU load), stores readings in SQLite, raises threshold alerts and
shows everything on a live web dashboard.

## Features
- Simulated sensors for 4 racks (swap in real SNMP/Modbus/IPMI/MQTT later)
- Warning / critical thresholds per metric, with alert de-duplication
- Live dashboard: rack health cards, trend chart with threshold lines, alert table with acknowledge button
- REST API: `/api/status`, `/api/history/<rack>`, `/api/alerts`, `POST /api/alerts/<id>/ack`

## Run
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open http://localhost:5000

## Structure
| File | Purpose |
|------|---------|
| `app.py` | Flask routes and API |
| `simulator.py` | Sensor simulation thread + alert logic |
| `db.py` | SQLite storage |
| `config.py` | Racks, thresholds, sampling interval |
| `templates/`, `static/` | Dashboard UI (Chart.js loaded from CDN) |

## Ideas to extend
Email/Telegram notifications, user login, real sensor drivers, CSV export,
data retention cleanup, anomaly detection on the readings.
