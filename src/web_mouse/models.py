from pydantic import BaseModel, Field


class BrowserEvent(BaseModel):
    event_type: str
    timestamp: float = Field(description="performance.now() high-res relative time in ms")
    page_timestamp: float = Field(description="Date.now() absolute time in ms")
    x: float | None = None
    y: float | None = None
    page_x: float | None = None
    page_y: float | None = None
    button: int | None = None
    key: str | None = None
    code: str | None = None
    scroll_x: float | None = None
    scroll_y: float | None = None
    width: int | None = None
    height: int | None = None
    meta: dict | None = None


class EventBatch(BaseModel):
    session_id: str
    events: list[BrowserEvent]


class SessionCreate(BaseModel):
    captcha_type: str


class SessionComplete(BaseModel):
    captcha_solved: bool = True


class SessionInfo(BaseModel):
    id: str
    captcha_type: str
    created_at: str
    completed_at: str | None = None
    captcha_solved: bool | None = None
    event_count: int = 0
