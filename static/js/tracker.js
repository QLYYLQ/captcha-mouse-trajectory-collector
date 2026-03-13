"use strict";

window.Tracker = (function () {
  const buffer = [];
  let rafPending = false;
  let lastMoveEvent = null;
  let lastScrollEvent = null;
  let active = false;

  function makeEvent(type, extra) {
    return Object.assign(
      {
        event_type: type,
        timestamp: performance.now(),
        page_timestamp: Date.now(),
      },
      extra
    );
  }

  function push(evt) {
    buffer.push(evt);
  }

  function onMouseMove(e) {
    lastMoveEvent = e;
    if (!rafPending) {
      rafPending = true;
      requestAnimationFrame(function () {
        rafPending = false;
        if (lastMoveEvent) {
          push(
            makeEvent("mousemove", {
              x: lastMoveEvent.clientX,
              y: lastMoveEvent.clientY,
              page_x: lastMoveEvent.pageX,
              page_y: lastMoveEvent.pageY,
            })
          );
          lastMoveEvent = null;
        }
      });
    }
  }

  function onMouseDown(e) {
    push(
      makeEvent("mousedown", {
        x: e.clientX,
        y: e.clientY,
        page_x: e.pageX,
        page_y: e.pageY,
        button: e.button,
      })
    );
  }

  function onMouseUp(e) {
    push(
      makeEvent("mouseup", {
        x: e.clientX,
        y: e.clientY,
        page_x: e.pageX,
        page_y: e.pageY,
        button: e.button,
      })
    );
  }

  function onClick(e) {
    push(
      makeEvent("click", {
        x: e.clientX,
        y: e.clientY,
        page_x: e.pageX,
        page_y: e.pageY,
        button: e.button,
      })
    );
  }

  function onScroll() {
    lastScrollEvent = true;
    if (!rafPending) {
      rafPending = true;
      requestAnimationFrame(function () {
        rafPending = false;
        if (lastScrollEvent) {
          push(
            makeEvent("scroll", {
              scroll_x: window.scrollX,
              scroll_y: window.scrollY,
            })
          );
          lastScrollEvent = null;
        }
      });
    }
  }

  function onKeyDown(e) {
    push(makeEvent("keydown", { key: e.key, code: e.code }));
  }

  function onKeyUp(e) {
    push(makeEvent("keyup", { key: e.key, code: e.code }));
  }

  function onFocus() {
    push(makeEvent("focus"));
  }

  function onBlur() {
    push(makeEvent("blur"));
  }

  function onResize() {
    push(
      makeEvent("resize", {
        width: window.innerWidth,
        height: window.innerHeight,
      })
    );
  }

  function setupIframeTracking() {
    document.querySelectorAll("iframe").forEach(function (iframe) {
      iframe.addEventListener("mouseenter", function () {
        push(
          makeEvent("iframe_mouseenter", {
            meta: { iframe_src: iframe.src || "unknown" },
          })
        );
      });
      iframe.addEventListener("mouseleave", function () {
        push(
          makeEvent("iframe_mouseleave", {
            meta: { iframe_src: iframe.src || "unknown" },
          })
        );
      });
    });
  }

  function start() {
    if (active) return;
    active = true;
    document.addEventListener("mousemove", onMouseMove, { passive: true });
    document.addEventListener("mousedown", onMouseDown);
    document.addEventListener("mouseup", onMouseUp);
    document.addEventListener("click", onClick);
    window.addEventListener("scroll", onScroll, { passive: true });
    document.addEventListener("keydown", onKeyDown);
    document.addEventListener("keyup", onKeyUp);
    window.addEventListener("focus", onFocus);
    window.addEventListener("blur", onBlur);
    window.addEventListener("resize", onResize);
    setupIframeTracking();
    push(
      makeEvent("tracker_start", {
        width: window.innerWidth,
        height: window.innerHeight,
      })
    );
  }

  function stop() {
    if (!active) return;
    active = false;
    document.removeEventListener("mousemove", onMouseMove);
    document.removeEventListener("mousedown", onMouseDown);
    document.removeEventListener("mouseup", onMouseUp);
    document.removeEventListener("click", onClick);
    window.removeEventListener("scroll", onScroll);
    document.removeEventListener("keydown", onKeyDown);
    document.removeEventListener("keyup", onKeyUp);
    window.removeEventListener("focus", onFocus);
    window.removeEventListener("blur", onBlur);
    window.removeEventListener("resize", onResize);
    push(makeEvent("tracker_stop"));
  }

  function flush() {
    const events = buffer.splice(0, buffer.length);
    return events;
  }

  function count() {
    return buffer.length;
  }

  return { start: start, stop: stop, flush: flush, count: count };
})();
