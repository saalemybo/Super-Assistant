import json, os
from typing import Dict, Any

STORE = "./user_memory.json"

DEFAULTS = {
    "preferences": {
        "deep_work_hours": ["08:00-12:00"],
        "buffer_min": 10,
        "gym_default_min": 60,
        "prefer_mornings": True
    }
}

def load() -> Dict[str, Any]:
    if not os.path.exists(STORE):
        save(DEFAULTS)
    with open(STORE, "r") as f:
        return json.load(f)

def save(data: Dict[str, Any]) -> None:
    with open(STORE, "w") as f:
        json.dump(data, f, indent=2)
