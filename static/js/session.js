"use strict";

window.Session = (function () {
  let currentSessionId = null;
  let captchaType = null;
  let loopMode = true;

  function getCaptchaType() {
    var el = document.getElementById("captcha-container");
    return el ? el.dataset.captchaType : null;
  }

  async function createSession() {
    captchaType = getCaptchaType();
    if (!captchaType) return;
    var resp = await fetch("/api/sessions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ captcha_type: captchaType }),
    });
    var data = await resp.json();
    currentSessionId = data.session_id;
    Sender.setSession(currentSessionId);
    Tracker.start();
    Sender.start();
    updateSessionDisplay();
    setStatus("recording");
  }

  async function completeSession(solved) {
    if (!currentSessionId) return;
    Tracker.stop();
    Sender.stop();
    setStatus(solved ? "solved" : "failed");
    await fetch("/api/sessions/" + currentSessionId + "/complete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ captcha_solved: solved }),
    });
    if (loopMode) {
      setTimeout(function () {
        resetCaptchaWidget();
        createSession();
      }, 1000);
    }
  }

  function resetCaptchaWidget() {
    switch (captchaType) {
      case "recaptcha":
        if (typeof grecaptcha !== "undefined") {
          grecaptcha.reset();
        }
        break;
      case "hcaptcha":
        if (typeof hcaptcha !== "undefined") {
          hcaptcha.reset();
        }
        break;
      case "turnstile":
        if (typeof turnstile !== "undefined") {
          turnstile.reset();
        }
        break;
      case "geetest":
        break;
    }
  }

  function updateSessionDisplay() {
    var el = document.getElementById("session-id");
    if (el) el.textContent = currentSessionId || "-";
  }

  function setStatus(status) {
    var el = document.getElementById("status-indicator");
    if (!el) return;
    el.className = "status " + status;
    el.textContent = status;
  }

  function setLoopMode(enabled) {
    loopMode = enabled;
  }

  function onCaptchaSolved() {
    completeSession(true);
  }

  function init() {
    if (getCaptchaType()) {
      createSession();
    }

    var loopToggle = document.getElementById("loop-toggle");
    if (loopToggle) {
      loopToggle.addEventListener("change", function () {
        setLoopMode(this.checked);
      });
    }

    var manualBtn = document.getElementById("manual-complete");
    if (manualBtn) {
      manualBtn.addEventListener("click", function () {
        completeSession(true);
      });
    }
  }

  window.onCaptchaSolved = function () {
    completeSession(true);
  };

  document.addEventListener("DOMContentLoaded", init);

  return {
    createSession: createSession,
    completeSession: completeSession,
    setLoopMode: setLoopMode,
  };
})();
