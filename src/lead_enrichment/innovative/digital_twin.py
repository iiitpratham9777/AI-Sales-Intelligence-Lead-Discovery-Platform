"""Persistent company Digital Twin: merge observed signals into a versioned snapshot."""
from datetime import datetime, timezone

def update_twin(twin: dict, signals: dict) -> dict:
    twin = dict(twin or {})
    history = list(twin.get("history", []))
    snapshot = {"timestamp": datetime.now(timezone.utc).isoformat(), "signals": signals}
    history.append(snapshot)
    twin.update(signals)
    twin["history"] = history[-20:]
    twin["last_updated"] = snapshot["timestamp"]
    return twin
