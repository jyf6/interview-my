from typing import Any, Literal

from pydantic import BaseModel, Field


class CreateSessionRequest(BaseModel):
    interviewee_id: str | None = None


class SessionSummary(BaseModel):
    id: str
    interviewee_id: str | None = None
    current_stage: str
    status: str
    created_at: str
    updated_at: str


class SendTurnRequest(BaseModel):
    content: str = Field(min_length=1)
    client_action: Literal["message", "skip_topic"] = "message"


class SendTurnResponse(BaseModel):
    turn_id: str
    assistant_reply: str
    current_stage: str
    stage_label: str
    stage_progress: dict[str, Any]
    state: dict[str, Any]


class SessionDetail(BaseModel):
    session: SessionSummary
    state: dict[str, Any]
    turns: list[dict[str, Any]]


class DebugState(BaseModel):
    session: SessionSummary
    state: dict[str, Any]
    turns: list[dict[str, Any]]
    events: list[dict[str, Any]]
    fact_cards: list[dict[str, Any]]
    conflicts: list[dict[str, Any]]
