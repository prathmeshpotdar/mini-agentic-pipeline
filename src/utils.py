import time, json
from datetime import datetime

def now_iso():
    return datetime.utcnow().isoformat() + "Z"

def time_ms():
    return int(time.time() * 1000)

def make_log_entry(component, action, input_obj, output_obj, start_ts, end_ts, extra=None):
    return {
        "ts_start": start_ts,
        "ts_end": end_ts,
        "duration_ms": int((end_ts - start_ts)*1000),
        "component": component,
        "action": action,
        "input": input_obj,
        "output": output_obj,
        "extra": extra or {}
    }

def append_jsonl(path, obj):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
