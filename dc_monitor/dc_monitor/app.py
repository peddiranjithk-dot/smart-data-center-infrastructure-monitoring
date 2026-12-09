"""Smart Data Center Infrastructure Monitoring - Flask app."""
from flask import Flask, jsonify, render_template, abort

import db
import simulator
from config import RACKS, THRESHOLDS, UNITS

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html", racks=RACKS, thresholds=THRESHOLDS, units=UNITS)


@app.route("/api/status")
def status():
    """Latest reading for every rack with per-metric health level."""
    out = []
    for r in db.latest_per_rack():
        r["levels"] = {m: simulator.classify(m, r[m]) for m in THRESHOLDS}
        order = {"ok": 0, "warning": 1, "critical": 2}
        r["overall"] = max(r["levels"].values(), key=lambda l: order[l])
        out.append(r)
    return jsonify(out)


@app.route("/api/history/<rack>")
def history(rack):
    if rack not in RACKS:
        abort(404)
    return jsonify(db.history(rack, 60))


@app.route("/api/alerts")
def alerts():
    return jsonify(db.recent_alerts(30))


@app.route("/api/alerts/<int:alert_id>/ack", methods=["POST"])
def ack(alert_id):
    db.ack_alert(alert_id)
    return jsonify({"ok": True})


if __name__ == "__main__":
    db.init_db()
    simulator.start()
    app.run(host="0.0.0.0", port=5000, debug=False)
