# app/verifier.py
from typing import List
from datetime import datetime, timezone
from app.data.schemas import Block, ChangeDiff

def _ev_times(ev: dict):
    s = ev.get("start", {})
    e = ev.get("end", {})
    sdt = s.get("dateTime") or s.get("date")   # all-day returns YYYY-MM-DD
    edt = e.get("dateTime") or e.get("date")
    return sdt, edt

def _to_dt_utc(s: str | None):
    """Parse Google/RFC3339 or YYYY-MM-DD into aware UTC datetimes."""
    if not s:
        return None
    # All-day: YYYY-MM-DD → treat as start/end at UTC midnight
    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        return datetime.fromisoformat(s + "T00:00:00").replace(tzinfo=timezone.utc)
    try:
        if s.endswith("Z"):
            # RFC3339 Z → convert to +00:00 for fromisoformat
            return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None

def compute_diff(planned: List[Block], existing: List[dict]) -> ChangeDiff:
    def overlaps(p: Block, ev: dict) -> bool:
        s1 = _to_dt_utc(p.start_iso)
        e1 = _to_dt_utc(p.end_iso)
        s2_str, e2_str = _ev_times(ev)
        s2 = _to_dt_utc(s2_str)
        e2 = _to_dt_utc(e2_str)
        if not s1 or not e1 or not s2 or not e2:
            # If we can't parse, err on the side of caution
            return True
        # No overlap if one ends at/before the other starts
        return not (e1 <= s2 or s1 >= e2)

    risky = False
    warnings: List[str] = []
    creates: List[Block] = []

    for p in planned:
        conflict = any(overlaps(p, ev) for ev in existing)
        if conflict:
            risky = True
            warnings.append(f"Conflict detected for '{p.title}' at {p.start_iso}.")
        else:
            creates.append(p)

    return ChangeDiff(creates=creates, moves=[], risky=risky, warnings=warnings)
