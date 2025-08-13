from fastapi import FastAPI, HTTPException, Query
from app.data.schemas import PlanRequest, PlanResponse
from app.orchestrator import run_plan
from app.jobs.daily_brief import send_daily_brief
import os
from datetime import date

app = FastAPI(title="Agent Planner")

@app.get("/")
def health():
    return {"ok": True, "service": "agent-planner"}

@app.post("/plan", response_model=PlanResponse)
def plan(req: PlanRequest):
    return run_plan(req)

@app.post("/jobs/daily-brief")
def jobs_daily_brief(date_iso: str | None = None, key: str | None = Query(default=None)):
    expected = os.getenv("DAILY_BRIEF_KEY")
    if expected and key != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")
    if not date_iso:
        date_iso = str(date.today())
    msg_id = send_daily_brief(date_iso)
    return {"ok": True, "messageId": msg_id}
