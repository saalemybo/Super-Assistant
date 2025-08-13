from app.data.schemas import PlanRequest, PlanResponse
from app.tools import calendar_tool
from app.planner import propose_blocks
from app.verifier import compute_diff

def run_plan(req: PlanRequest) -> PlanResponse:
    # 1) Pull context
    existing = calendar_tool.list_events(req.date_iso, tz="")

    # 2) Plan
    draft = propose_blocks(req.date_iso, req.goals)

    # 3) Verify → diff
    diff = compute_diff(draft.blocks, existing)

    # 4) Apply if allowed
    requires_approval = diff.risky and not req.approve
    message = "Draft proposed."
    if req.approve or not diff.risky:
        for b in diff.creates:
            if not calendar_tool.find_agent_event(b.title, b.start_iso, b.end_iso):
                calendar_tool.create_event(
                    title=b.title,
                    start_iso=b.start_iso,
                    end_iso=b.end_iso,
                    description="Planned by agent",
                )
        if diff.risky and req.approve:
            message = "Applied with approval despite conflicts."
        else:
            message = "Applied safely."

    return PlanResponse(draft=draft, diff=diff, requires_approval=requires_approval, message=message)
