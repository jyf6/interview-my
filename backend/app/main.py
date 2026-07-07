from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.schemas.api import CreateSessionRequest, DebugState, SendTurnRequest, SendTurnResponse, SessionDetail, SessionSummary
from app.services.engine import InterviewEngine
from app.services.stages import STAGE_BY_ID
from app.services.store import Store

app = FastAPI(title="Interview MVP API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

store = Store()
engine = InterviewEngine(store)


def to_summary(session: dict) -> SessionSummary:
    return SessionSummary(
        id=session["id"],
        interviewee_id=session["interviewee_id"],
        current_stage=session["current_stage"],
        status=session["status"],
        created_at=session["created_at"],
        updated_at=session["updated_at"],
    )


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/interview/sessions", response_model=SessionDetail)
def create_session(payload: CreateSessionRequest) -> SessionDetail:
    session = engine.create_session(payload.interviewee_id)
    return SessionDetail(session=to_summary(session), state=session["state"], turns=store.list_turns(session["id"]))


@app.get("/api/interview/sessions", response_model=list[SessionSummary])
def list_sessions() -> list[SessionSummary]:
    return [to_summary(session) for session in store.list_sessions()]


@app.get("/api/interview/sessions/{session_id}", response_model=SessionDetail)
def get_session(session_id: str) -> SessionDetail:
    try:
        session = store.get_session(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc
    return SessionDetail(session=to_summary(session), state=session["state"], turns=store.list_turns(session_id))


@app.post("/api/interview/sessions/{session_id}/turns", response_model=SendTurnResponse)
def send_turn(session_id: str, payload: SendTurnRequest) -> SendTurnResponse:
    try:
        result = engine.handle_turn(session_id, payload.content, payload.client_action)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc
    return SendTurnResponse(**result)


@app.post("/api/interview/sessions/{session_id}/skip", response_model=SendTurnResponse)
def skip_topic(session_id: str) -> SendTurnResponse:
    try:
        result = engine.handle_turn(session_id, "跳过这个话题", "skip_topic")
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc
    return SendTurnResponse(**result)


@app.get("/api/admin/interviews/{session_id}/debug-state", response_model=DebugState)
def get_debug_state(session_id: str) -> DebugState:
    try:
        session = store.get_session(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc
    return DebugState(
        session=to_summary(session),
        state=session["state"],
        turns=store.list_turns(session_id),
        events=store.list_events(session_id),
        fact_cards=store.list_fact_cards(session_id),
        conflicts=store.list_conflicts(session_id),
    )


@app.get("/api/stages")
def list_stages() -> list[dict[str, str]]:
    return [{"stage_id": stage.stage_id, "label": stage.label, "description": stage.description} for stage in STAGE_BY_ID.values()]
