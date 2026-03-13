from web_mouse.database import (
    complete_session,
    create_session,
    export_session,
    get_session,
    insert_events,
    list_sessions,
)
from web_mouse.models import BrowserEvent


class TestCreateSession:
    def test_creates_session(self, tmp_db):
        sid = create_session(tmp_db, "recaptcha")
        assert len(sid) == 16

    def test_session_retrievable(self, tmp_db):
        sid = create_session(tmp_db, "hcaptcha")
        session = get_session(tmp_db, sid)
        assert session is not None
        assert session.captcha_type == "hcaptcha"
        assert session.event_count == 0
        assert session.completed_at is None


class TestInsertEvents:
    def test_insert_and_count(self, tmp_db):
        sid = create_session(tmp_db, "recaptcha")
        events = [
            BrowserEvent(event_type="mousemove", timestamp=1.0, page_timestamp=1700000000000, x=10, y=20),
            BrowserEvent(event_type="click", timestamp=2.0, page_timestamp=1700000000001, x=30, y=40, button=0),
        ]
        count = insert_events(tmp_db, sid, events)
        assert count == 2
        session = get_session(tmp_db, sid)
        assert session.event_count == 2

    def test_insert_empty(self, tmp_db):
        sid = create_session(tmp_db, "recaptcha")
        count = insert_events(tmp_db, sid, [])
        assert count == 0


class TestCompleteSession:
    def test_complete(self, tmp_db):
        sid = create_session(tmp_db, "turnstile")
        ok = complete_session(tmp_db, sid, True)
        assert ok is True
        session = get_session(tmp_db, sid)
        assert session.completed_at is not None
        assert session.captcha_solved is True

    def test_complete_nonexistent(self, tmp_db):
        ok = complete_session(tmp_db, "nonexistent", True)
        assert ok is False


class TestListSessions:
    def test_list_empty(self, tmp_db):
        sessions = list_sessions(tmp_db)
        assert sessions == []

    def test_list_multiple(self, tmp_db):
        create_session(tmp_db, "recaptcha")
        create_session(tmp_db, "hcaptcha")
        sessions = list_sessions(tmp_db)
        assert len(sessions) == 2


class TestExportSession:
    def test_export_with_events(self, tmp_db):
        sid = create_session(tmp_db, "recaptcha")
        events = [
            BrowserEvent(event_type="mousemove", timestamp=1.0, page_timestamp=1700000000000, x=10, y=20),
            BrowserEvent(event_type="click", timestamp=2.0, page_timestamp=1700000000001, x=30, y=40),
        ]
        insert_events(tmp_db, sid, events)
        data = export_session(tmp_db, sid)
        assert data is not None
        assert len(data["events"]) == 2
        assert data["session"]["id"] == sid

    def test_export_nonexistent(self, tmp_db):
        data = export_session(tmp_db, "nope")
        assert data is None
