from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from web_mouse.config import settings
from web_mouse.database import (
    complete_session,
    create_session,
    export_session,
    insert_events,
    list_sessions,
)
from web_mouse.models import EventBatch, SessionComplete, SessionCreate

router = APIRouter(prefix="/api")


@router.post("/sessions")
async def api_create_session(body: SessionCreate):
    session_id = create_session(settings.db_path, body.captcha_type)
    return {"session_id": session_id}


@router.post("/events")
async def api_post_events(body: EventBatch):
    count = insert_events(settings.db_path, body.session_id, body.events)
    return {"inserted": count}


@router.post("/sessions/{session_id}/complete")
async def api_complete_session(session_id: str, body: SessionComplete):
    ok = complete_session(settings.db_path, session_id, body.captcha_solved)
    if not ok:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"status": "completed"}


@router.get("/sessions")
async def api_list_sessions():
    sessions = list_sessions(settings.db_path)
    return {"sessions": [s.model_dump() for s in sessions]}


@router.get("/sessions/{session_id}/export")
async def api_export_session(session_id: str):
    data = export_session(settings.db_path, session_id)
    if data is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return JSONResponse(
        content=data,
        headers={"Content-Disposition": f'attachment; filename="session_{session_id}.json"'},
    )
