from pydantic import BaseModel, Field
from typing import List, Optional

class Goal(BaseModel):
    text: str
    duration_min: int = 60
    priority: int = 2  # 1=high, 2=med, 3=low

class PlanRequest(BaseModel):
    date_iso: str  # YYYY-MM-DD (user’s local tz)
    goals: List[Goal]
    include_buffers: bool = True
    approve: bool = False  # if True, commit without asking

class Block(BaseModel):
    title: str
    start_iso: str
    end_iso: str
    source: str = "agent"

class PlanDraft(BaseModel):
    blocks: List[Block] = Field(default_factory=list)
    notes: Optional[str] = None

class ChangeDiff(BaseModel):
    creates: List[Block] = Field(default_factory=list)
    moves: List[Block] = Field(default_factory=list)
    risky: bool = False
    warnings: List[str] = Field(default_factory=list)

class PlanResponse(BaseModel):
    draft: PlanDraft
    diff: ChangeDiff
    requires_approval: bool
    message: str
