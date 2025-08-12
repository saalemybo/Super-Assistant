from typing import List
from app.data.schemas import Block, ChangeDiff

def compute_diff(planned: List[Block], existing: List[dict]) -> ChangeDiff:
    # MVP: create-only if no overlap; flag risky if overlaps found
    def overlaps(p: Block, ev: dict) -> bool:
        s1, e1 = p.start_iso, p.end_iso
        s2, e2 = ev["start"].get("dateTime") or ev["start"].get("date"),
        # Handle allDay as no-go for simplicity
        if isinstance(s2, tuple): s2 = s2[0]
        s2 = ev["start"].get("dateTime", ev["start"].get("date"))
        e2 = ev["end"].get("dateTime", ev["end"].get("date"))
        if not s2 or not e2: return True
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
