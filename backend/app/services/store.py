from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, db_path: str = "data/interview.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                create table if not exists sessions (
                    id text primary key,
                    interviewee_id text,
                    current_stage text not null,
                    status text not null,
                    state_json text not null,
                    created_at text not null,
                    updated_at text not null
                );

                create table if not exists turns (
                    id text primary key,
                    session_id text not null,
                    stage_id text not null,
                    speaker text not null,
                    content text not null,
                    meta_json text not null,
                    created_at text not null
                );

                create table if not exists events (
                    id text primary key,
                    session_id text not null,
                    type text not null,
                    payload_json text not null,
                    created_at text not null
                );

                create table if not exists fact_cards (
                    id text primary key,
                    session_id text not null,
                    stage_id text not null,
                    type text not null,
                    content text not null,
                    confidence real not null,
                    source_turn_ids_json text not null,
                    meta_json text not null,
                    created_at text not null
                );

                create table if not exists conflicts (
                    id text primary key,
                    session_id text not null,
                    status text not null,
                    conflict_type text not null,
                    description text not null,
                    meta_json text not null,
                    created_at text not null
                );
                """
            )

    def create_session(self, interviewee_id: str | None, state: dict[str, Any]) -> dict[str, Any]:
        session_id = str(uuid.uuid4())
        created_at = now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                insert into sessions (id, interviewee_id, current_stage, status, state_json, created_at, updated_at)
                values (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    interviewee_id,
                    state["current_stage"],
                    "active",
                    json.dumps(state, ensure_ascii=False),
                    created_at,
                    created_at,
                ),
            )
        return self.get_session(session_id)

    def get_session(self, session_id: str) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute("select * from sessions where id = ?", (session_id,)).fetchone()
        if row is None:
            raise KeyError(session_id)
        data = dict(row)
        data["state"] = json.loads(data.pop("state_json"))
        return data

    def list_sessions(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("select * from sessions order by updated_at desc").fetchall()
        sessions = []
        for row in rows:
            data = dict(row)
            data["state"] = json.loads(data.pop("state_json"))
            sessions.append(data)
        return sessions

    def update_session_state(self, session_id: str, state: dict[str, Any], status: str = "active") -> None:
        with self._connect() as conn:
            conn.execute(
                """
                update sessions set current_stage = ?, status = ?, state_json = ?, updated_at = ?
                where id = ?
                """,
                (
                    state["current_stage"],
                    status,
                    json.dumps(state, ensure_ascii=False),
                    now_iso(),
                    session_id,
                ),
            )

    def add_turn(
        self,
        session_id: str,
        stage_id: str,
        speaker: str,
        content: str,
        meta: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        turn_id = str(uuid.uuid4())
        created_at = now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                insert into turns (id, session_id, stage_id, speaker, content, meta_json, created_at)
                values (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    turn_id,
                    session_id,
                    stage_id,
                    speaker,
                    content,
                    json.dumps(meta or {}, ensure_ascii=False),
                    created_at,
                ),
            )
        return {
            "id": turn_id,
            "session_id": session_id,
            "stage_id": stage_id,
            "speaker": speaker,
            "content": content,
            "meta": meta or {},
            "created_at": created_at,
        }

    def list_turns(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "select * from turns where session_id = ? order by created_at asc",
                (session_id,),
            ).fetchall()
        turns = []
        for row in rows:
            data = dict(row)
            data["meta"] = json.loads(data.pop("meta_json"))
            turns.append(data)
        return turns

    def add_event(self, session_id: str, event_type: str, payload: dict[str, Any]) -> dict[str, Any]:
        event_id = str(uuid.uuid4())
        created_at = now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                insert into events (id, session_id, type, payload_json, created_at)
                values (?, ?, ?, ?, ?)
                """,
                (event_id, session_id, event_type, json.dumps(payload, ensure_ascii=False), created_at),
            )
        return {"id": event_id, "session_id": session_id, "type": event_type, "payload": payload, "created_at": created_at}

    def list_events(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "select * from events where session_id = ? order by created_at asc",
                (session_id,),
            ).fetchall()
        events = []
        for row in rows:
            data = dict(row)
            data["payload"] = json.loads(data.pop("payload_json"))
            events.append(data)
        return events

    def add_fact_card(
        self,
        session_id: str,
        stage_id: str,
        fact_type: str,
        content: str,
        confidence: float,
        source_turn_ids: list[str],
        meta: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        fact_id = str(uuid.uuid4())
        created_at = now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                insert into fact_cards
                (id, session_id, stage_id, type, content, confidence, source_turn_ids_json, meta_json, created_at)
                values (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fact_id,
                    session_id,
                    stage_id,
                    fact_type,
                    content,
                    confidence,
                    json.dumps(source_turn_ids, ensure_ascii=False),
                    json.dumps(meta or {}, ensure_ascii=False),
                    created_at,
                ),
            )
        return {
            "id": fact_id,
            "session_id": session_id,
            "stage_id": stage_id,
            "type": fact_type,
            "content": content,
            "confidence": confidence,
            "source_turn_ids": source_turn_ids,
            "meta": meta or {},
            "created_at": created_at,
        }

    def list_fact_cards(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "select * from fact_cards where session_id = ? order by created_at desc",
                (session_id,),
            ).fetchall()
        cards = []
        for row in rows:
            data = dict(row)
            data["source_turn_ids"] = json.loads(data.pop("source_turn_ids_json"))
            data["meta"] = json.loads(data.pop("meta_json"))
            cards.append(data)
        return cards

    def list_conflicts(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "select * from conflicts where session_id = ? order by created_at desc",
                (session_id,),
            ).fetchall()
        conflicts = []
        for row in rows:
            data = dict(row)
            data["meta"] = json.loads(data.pop("meta_json"))
            conflicts.append(data)
        return conflicts
