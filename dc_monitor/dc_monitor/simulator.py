"""Background thread that simulates sensor readings and raises alerts.

Replace `read_sensors()` with real SNMP / Modbus / IPMI / MQTT calls
to monitor actual hardware.
"""
import random
import threading
import time

import db
from config import RACKS, SAMPLE_INTERVAL_SEC, THRESHOLDS

# running "state" so values drift smoothly instead of jumping randomly
_state = {
    r: {"temperature": 24.0, "humidity": 45.0, "power": 3.5, "cpu_load": 55.0}
    for r in RACKS
}


def _drift(value, low, high, step):
    value += random.uniform(-step, step)
    return max(low, min(high, value))


def read_sensors(rack):
    s = _state[rack]
    s["temperature"] = _drift(s["temperature"], 19, 38, 0.8)
    s["humidity"] = _drift(s["humidity"], 30, 75, 1.2)
    s["power"] = _drift(s["power"], 2.0, 6.5, 0.25)
    s["cpu_load"] = _drift(s["cpu_load"], 15, 99, 5.0)
    # occasional heat spike to demonstrate alerts
    if random.random() < 0.03:
        s["temperature"] = min(38, s["temperature"] + random.uniform(4, 8))
    return {k: round(v, 2) for k, v in s.items()}


def classify(metric, value):
    warn, crit = THRESHOLDS[metric]
    if value >= crit:
        return "critical"
    if value >= warn:
        return "warning"
    return "ok"


def _check_alerts(rack, reading):
    for metric in THRESHOLDS:
        level = classify(metric, reading[metric])
        if level == "ok":
            continue
        last = db.last_alert_for(rack, metric)
        # avoid flooding: only raise if no open alert at same level exists
        if last and not last["acknowledged"] and last["level"] == level:
            continue
        db.add_alert(rack, metric, reading[metric], level)


def _loop():
    while True:
        for rack in RACKS:
            r = read_sensors(rack)
            db.add_reading(rack, r["temperature"], r["humidity"], r["power"], r["cpu_load"])
            _check_alerts(rack, r)
        time.sleep(SAMPLE_INTERVAL_SEC)


def start():
    t = threading.Thread(target=_loop, daemon=True)
    t.start()
    return t
