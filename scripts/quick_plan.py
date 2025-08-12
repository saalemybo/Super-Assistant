import requests, json, datetime as dt

payload = {
  "date_iso": (dt.datetime.now().date().isoformat()),
  "goals": [
    {"text":"MCAT practice set", "duration_min":90, "priority":1},
    {"text":"Gym", "duration_min":60, "priority":2},
    {"text":"Inbox zero", "duration_min":30, "priority":3}
  ],
  "include_buffers": True,
  "approve": False
}

print("POST /plan (no approval)...")
r = requests.post("http://localhost:8000/plan", json=payload)
print(json.dumps(r.json(), indent=2))
