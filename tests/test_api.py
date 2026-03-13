import pytest


class TestCreateSession:
    async def test_create_session(self, client):
        resp = await client.post("/api/sessions", json={"captcha_type": "recaptcha"})
        assert resp.status_code == 200
        data = resp.json()
        assert "session_id" in data


class TestPostEvents:
    async def test_post_events(self, client):
        resp = await client.post("/api/sessions", json={"captcha_type": "recaptcha"})
        sid = resp.json()["session_id"]

        events = [
            {"event_type": "mousemove", "timestamp": 1.0, "page_timestamp": 1700000000000, "x": 10, "y": 20},
            {"event_type": "click", "timestamp": 2.0, "page_timestamp": 1700000000001, "x": 30, "y": 40},
        ]
        resp = await client.post("/api/events", json={"session_id": sid, "events": events})
        assert resp.status_code == 200
        assert resp.json()["inserted"] == 2


class TestCompleteSession:
    async def test_complete(self, client):
        resp = await client.post("/api/sessions", json={"captcha_type": "hcaptcha"})
        sid = resp.json()["session_id"]

        resp = await client.post(f"/api/sessions/{sid}/complete", json={"captcha_solved": True})
        assert resp.status_code == 200

    async def test_complete_nonexistent(self, client):
        resp = await client.post("/api/sessions/nonexistent/complete", json={"captcha_solved": True})
        assert resp.status_code == 404


class TestListSessions:
    async def test_list(self, client):
        await client.post("/api/sessions", json={"captcha_type": "recaptcha"})
        await client.post("/api/sessions", json={"captcha_type": "hcaptcha"})

        resp = await client.get("/api/sessions")
        assert resp.status_code == 200
        assert len(resp.json()["sessions"]) == 2


class TestExportSession:
    async def test_export(self, client):
        resp = await client.post("/api/sessions", json={"captcha_type": "recaptcha"})
        sid = resp.json()["session_id"]

        events = [
            {"event_type": "mousemove", "timestamp": 1.0, "page_timestamp": 1700000000000, "x": 10, "y": 20},
        ]
        await client.post("/api/events", json={"session_id": sid, "events": events})

        resp = await client.get(f"/api/sessions/{sid}/export")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["events"]) == 1
        assert data["session"]["id"] == sid

    async def test_export_nonexistent(self, client):
        resp = await client.get("/api/sessions/nonexistent/export")
        assert resp.status_code == 404


class TestPages:
    async def test_index(self, client):
        resp = await client.get("/")
        assert resp.status_code == 200
        assert "CAPTCHA" in resp.text

    async def test_captcha_page(self, client):
        resp = await client.get("/captcha/recaptcha")
        assert resp.status_code == 200

    async def test_sessions_page(self, client):
        resp = await client.get("/sessions")
        assert resp.status_code == 200

    async def test_invalid_captcha_type(self, client):
        resp = await client.get("/captcha/invalid")
        assert resp.status_code == 404
