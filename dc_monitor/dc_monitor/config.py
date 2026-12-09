"""Central configuration: racks, sampling interval and alert thresholds."""

DB_PATH = "monitor.db"
SAMPLE_INTERVAL_SEC = 3          # how often the simulator produces readings

RACKS = ["Rack-A1", "Rack-A2", "Rack-B1", "Rack-B2"]

# metric -> (warning, critical)  -- values at or above trigger the alert level
THRESHOLDS = {
    "temperature": (28.0, 32.0),   # deg C (inlet temperature)
    "humidity":    (60.0, 70.0),   # % RH
    "power":       (4.5, 5.5),     # kW per rack
    "cpu_load":    (80.0, 92.0),   # % average server CPU
}

UNITS = {
    "temperature": "°C",
    "humidity": "%",
    "power": "kW",
    "cpu_load": "%",
}
