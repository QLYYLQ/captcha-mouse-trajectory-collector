import pytest
from pydantic import ValidationError

from web_mouse.models import BrowserEvent, EventBatch, SessionComplete, SessionCreate


class TestBrowserEvent:
    def test_minimal_event(self):
        e = BrowserEvent(event_type="click", timestamp=123.456, page_timestamp=1700000000000)
        assert e.event_type == "click"
        assert e.x is None

    def test_mouse_event(self):
        e = BrowserEvent(
            event_type="mousemove",
            timestamp=100.0,
            page_timestamp=1700000000000,
            x=100.5,
            y=200.3,
            page_x=100.5,
            page_y=500.3,
        )
        assert e.x == 100.5
        assert e.page_y == 500.3

    def test_keyboard_event(self):
        e = BrowserEvent(
            event_type="keydown",
            timestamp=100.0,
            page_timestamp=1700000000000,
            key="Enter",
            code="Enter",
        )
        assert e.key == "Enter"

    def test_scroll_event(self):
        e = BrowserEvent(
            event_type="scroll",
            timestamp=100.0,
            page_timestamp=1700000000000,
            scroll_x=0,
            scroll_y=150.5,
        )
        assert e.scroll_y == 150.5

    def test_missing_required_fields(self):
        with pytest.raises(ValidationError):
            BrowserEvent(event_type="click")

    def test_meta_field(self):
        e = BrowserEvent(
            event_type="custom",
            timestamp=100.0,
            page_timestamp=1700000000000,
            meta={"iframe_src": "example.com"},
        )
        assert e.meta["iframe_src"] == "example.com"


class TestEventBatch:
    def test_valid_batch(self):
        batch = EventBatch(
            session_id="abc123",
            events=[
                BrowserEvent(event_type="click", timestamp=1.0, page_timestamp=1700000000000),
                BrowserEvent(event_type="mousemove", timestamp=2.0, page_timestamp=1700000000001),
            ],
        )
        assert len(batch.events) == 2

    def test_empty_batch(self):
        batch = EventBatch(session_id="abc123", events=[])
        assert len(batch.events) == 0


class TestSessionCreate:
    def test_valid(self):
        s = SessionCreate(captcha_type="recaptcha")
        assert s.captcha_type == "recaptcha"

    def test_missing_type(self):
        with pytest.raises(ValidationError):
            SessionCreate()


class TestSessionComplete:
    def test_default_solved(self):
        s = SessionComplete()
        assert s.captcha_solved is True

    def test_explicit_false(self):
        s = SessionComplete(captcha_solved=False)
        assert s.captcha_solved is False
