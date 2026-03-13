"use strict";

window.Sender = (function () {
  let sessionId = null;
  let intervalId = null;
  let totalSent = 0;
  const FLUSH_INTERVAL = 500;
  const FLUSH_THRESHOLD = 200;

  function setSession(id) {
    sessionId = id;
    totalSent = 0;
  }

  function send(events) {
    if (!sessionId || events.length === 0) return;
    const payload = JSON.stringify({
      session_id: sessionId,
      events: events,
    });
    fetch("/api/events", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: payload,
      keepalive: true,
    }).catch(function (err) {
      console.error("Failed to send events:", err);
    });
    totalSent += events.length;
    updateStatus();
  }

  function tick() {
    if (Tracker.count() >= FLUSH_THRESHOLD || Tracker.count() > 0) {
      send(Tracker.flush());
    }
  }

  function start() {
    if (intervalId) return;
    intervalId = setInterval(tick, FLUSH_INTERVAL);
    window.addEventListener("beforeunload", onUnload);
  }

  function stop() {
    if (intervalId) {
      clearInterval(intervalId);
      intervalId = null;
    }
    send(Tracker.flush());
    window.removeEventListener("beforeunload", onUnload);
  }

  function onUnload() {
    var events = Tracker.flush();
    if (events.length === 0 || !sessionId) return;
    var payload = JSON.stringify({
      session_id: sessionId,
      events: events,
    });
    navigator.sendBeacon(
      "/api/events",
      new Blob([payload], { type: "application/json" })
    );
  }

  function updateStatus() {
    var el = document.getElementById("event-count");
    if (el) el.textContent = totalSent;
  }

  function getTotalSent() {
    return totalSent;
  }

  return {
    setSession: setSession,
    start: start,
    stop: stop,
    getTotalSent: getTotalSent,
  };
})();
