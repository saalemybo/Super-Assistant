from fastapi import FastAPI
from app.data.schemas import PlanRequest, PlanResponse
from app.orchestrator import run_plan

app = FastAPI(title="Agent Planner")

@app.post("/plan", response_model=PlanResponse)
def plan(req: PlanRequest):
    return run_plan(req)
