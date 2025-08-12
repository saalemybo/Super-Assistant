from datetime import datetime, timedelta
from typing import List
from app.data.schemas import Goal, Block, PlanDraft
from app.data import memory_store

def _parse_time(hhmm: str) -> timedelta:
    h, m = map(int, hhmm.split(":"))
    return timedelta(hours=h, minutes=m)

def propose_blocks(date_iso: str, goals: List[Goal]) -> PlanDraft:
    # Simple heuristic: schedule high priority in morning deep-work window, then others.
    prefs = memory_store.load()["preferences"]
    buffer_min = prefs.get("buffer_min", 10)

    current = datetime.fromisoformat(f"{date_iso}T08:00:00")
    end_day = datetime.fromisoformat(f"{date_iso}T18:00:00")

    blocks: List[Block] = []
    for g in sorted(goals, key=lambda x: x.priority):
        start = current + timedelta(minutes=buffer_min)
        end = start + timedelta(minutes=g.duration_min)
        if end > end_day:
            break
        blocks.append(Block(title=g.text, start_iso=start.isoformat(), end_iso=end.isoformat()))
        current = end

    return PlanDraft(blocks=blocks, notes="Heuristic plan; replace with LLM later.")
