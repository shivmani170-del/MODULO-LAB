"""MODULO LAB — Main Flask Application & REST API Server."""

from __future__ import annotations

import os
import threading
import time
from collections import defaultdict, deque
from typing import Any, Callable, Deque, Dict, Optional

from flask import Flask, jsonify, render_template, request
from werkzeug.middleware.proxy_fix import ProxyFix

from applications.calendar import calculate_calendar
from applications.clock import calculate_clock
from applications.isbn import calculate_isbn
from applications.rainfall import SAMPLE_RAINFALL, analyze_rainfall
from applications.scheduling import calculate_scheduling
from applications.seasons import SEASON_PROFILES, calculate_seasons
from mathematics.chinese_remainder import solve_chinese_remainder
from mathematics.common import ValidationError
from mathematics.congruences import check_congruence
from mathematics.diophantine import solve_diophantine
from mathematics.euler import calculate_euler
from mathematics.fermat import calculate_fermat
from mathematics.linear_congruences import solve_linear_congruence
from mathematics.modular import calculate_modular
from mathematics.polynomial import solve_polynomial
from mathematics.quiz import check_quiz_answer, get_quiz_questions
from mathematics.rsa import rsa_decrypt, rsa_encrypt, rsa_generate
from mathematics.wilson import calculate_wilson


CONTENT_SECURITY_POLICY = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; "
    "font-src 'self'; "
    "connect-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "form-action 'self'; "
    "frame-ancestors 'none'"
)


class RateLimiter:
    """Small thread-safe sliding-window limiter (per client IP) for the calculation API."""

    def __init__(self, limit: int, window_seconds: int = 60) -> None:
        self.limit = limit
        self.window = window_seconds
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str) -> Optional[int]:
        """Return None if allowed, otherwise the number of seconds to wait."""
        if self.limit <= 0:
            return None
        now = time.monotonic()
        with self._lock:
            hits = self._hits[key]
            while hits and now - hits[0] >= self.window:
                hits.popleft()
            if len(hits) >= self.limit:
                return max(1, int(self.window - (now - hits[0])) + 1)
            hits.append(now)
            if len(self._hits) > 5000:  # keep memory bounded
                for stale in [k for k, v in self._hits.items() if not v or now - v[-1] >= self.window]:
                    self._hits.pop(stale, None)
            return None


def create_app(test_config: Optional[Dict[str, Any]] = None) -> Flask:
    app = Flask(__name__)
    # Bound incoming request bodies to reduce accidental or abusive memory use.
    app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024
    app.json.sort_keys = False
    # Short browser caching for CSS/JS keeps pages fast without serving stale files for long.
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 600
    app.config["RATE_LIMIT_PER_MINUTE"] = int(os.environ.get("RATE_LIMIT_PER_MINUTE", "120"))
    if test_config:
        app.config.update(test_config)

    # Render terminates TLS at a proxy: trust one hop so client IP and scheme are correct.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)  # type: ignore[assignment]
    limiter = RateLimiter(app.config["RATE_LIMIT_PER_MINUTE"])

    @app.after_request
    def add_security_headers(response):
        """Apply baseline browser security headers to pages and API responses."""
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=()",
        )
        response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        response.headers.setdefault("Content-Security-Policy", CONTENT_SECURITY_POLICY)
        if request.is_secure:
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.before_request
    def throttle_api_calls():
        """Protect the calculation endpoints from accidental floods or abuse."""
        if request.method == "POST" and request.path.startswith("/api/"):
            wait = limiter.check(request.remote_addr or "unknown")
            if wait is not None:
                response = jsonify({"ok": False, "error": "Too many requests. Please wait a moment and try again."})
                response.status_code = 429
                response.headers["Retry-After"] = str(wait)
                return response
        return None

    def _error_response(status: int, title: str, message: str):
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": message}), status
        return render_template("error.html", status=status, title=title, message=message, active_nav=""), status

    @app.errorhandler(404)
    def not_found(_error):
        return _error_response(404, "Page not found", "That page does not exist. Use the menu to continue exploring MODULO LAB.")

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return _error_response(405, "Method not allowed", "This URL does not support that request method.")

    @app.errorhandler(500)
    def server_error(_error):
        return _error_response(500, "Something went wrong", "An unexpected error occurred. Please try again.")

    @app.route("/healthz")
    def healthz():
        return jsonify({"status": "ok"}), 200

    @app.errorhandler(413)
    def request_too_large(_error):
        return jsonify({"ok": False, "error": "Request body is too large (maximum 1 MB)."}), 413

    def _run_handler(handler: Callable[[Dict[str, Any]], Dict[str, Any]]):
        payload = request.get_json(silent=True)
        if payload is None:
            payload = {}
        if not isinstance(payload, dict):
            return jsonify({"ok": False, "error": "Request body must be a JSON object."}), 400
        try:
            result = handler(payload)
            return jsonify(result), 200
        except ValidationError as exc:
            return jsonify({"ok": False, "error": str(exc)}), 400
        except Exception:  # pragma: no cover - defensive fallback
            # Keep internal exception details in server logs, not in public responses.
            app.logger.exception("Unhandled calculation error on %s", request.path)
            return jsonify({"ok": False, "error": "The calculation could not be completed. Check the inputs and try again."}), 500

    # ------------------------------------------------------------------
    # Page Routes (covering all 20 navigation items)
    # ------------------------------------------------------------------
    @app.route("/")
    def index():
        return render_template("index.html", active_nav="home")

    @app.route("/introduction")
    def introduction():
        return render_template("introduction.html", active_nav="introduction")

    @app.route("/concepts")
    def concepts():
        return render_template("concepts.html", active_nav="concepts")

    @app.route("/calculators")
    def calculators():
        tool = request.args.get("tool", "modular")
        nav_map = {
            "modular": "congruence",
            "congruence": "congruence",
            "linear-congruence": "linear-congruence",
            "polynomial": "polynomial",
            "diophantine": "diophantine",
            "crt": "crt",
            "euler": "euler",
            "wilson": "wilson",
            "fermat": "fermat",
        }
        return render_template(
            "calculators.html",
            active_nav=nav_map.get(tool, "congruence"),
            initial_tool=tool,
        )

    @app.route("/rsa")
    def rsa_page():
        return render_template("rsa.html", active_nav="rsa")

    @app.route("/applications")
    def applications_page():
        tool = request.args.get("tool", "all")
        nav_map = {
            "all": "applications",
            "calendar": "applications",
            "seasons": "seasons",
            "rainfall": "rainfall",
            "clock": "clock",
            "scheduling": "scheduling",
            "isbn": "applications",
        }
        return render_template(
            "applications.html",
            active_nav=nav_map.get(tool, "applications"),
            initial_tool=tool,
            rainfall_presets=SAMPLE_RAINFALL,
            season_profiles=list(SEASON_PROFILES.keys()),
        )

    @app.route("/simulations")
    def simulations_page():
        sim = request.args.get("sim", "circular_mod")
        return render_template("simulations.html", active_nav="simulations", initial_sim=sim)

    @app.route("/quiz")
    def quiz_page():
        return render_template("quiz.html", active_nav="quiz")

    @app.route("/conclusion")
    def conclusion_page():
        return render_template("conclusion.html", active_nav="conclusion")

    # ------------------------------------------------------------------
    # Mathematical API Endpoints
    # ------------------------------------------------------------------
    @app.route("/api/modular", methods=["POST"])
    def api_modular():
        return _run_handler(calculate_modular)

    @app.route("/api/congruence", methods=["POST"])
    def api_congruence():
        return _run_handler(check_congruence)

    @app.route("/api/linear-congruence", methods=["POST"])
    def api_linear_congruence():
        return _run_handler(solve_linear_congruence)

    @app.route("/api/polynomial", methods=["POST"])
    def api_polynomial():
        return _run_handler(solve_polynomial)

    @app.route("/api/diophantine", methods=["POST"])
    def api_diophantine():
        return _run_handler(solve_diophantine)

    @app.route("/api/chinese-remainder", methods=["POST"])
    def api_crt():
        return _run_handler(solve_chinese_remainder)

    @app.route("/api/euler", methods=["POST"])
    def api_euler():
        return _run_handler(calculate_euler)

    @app.route("/api/wilson", methods=["POST"])
    def api_wilson():
        return _run_handler(calculate_wilson)

    @app.route("/api/fermat", methods=["POST"])
    def api_fermat():
        return _run_handler(calculate_fermat)

    # ------------------------------------------------------------------
    # RSA Laboratory API Endpoints
    # ------------------------------------------------------------------
    @app.route("/api/rsa/generate", methods=["POST"])
    def api_rsa_generate():
        return _run_handler(rsa_generate)

    @app.route("/api/rsa/encrypt", methods=["POST"])
    def api_rsa_encrypt():
        return _run_handler(rsa_encrypt)

    @app.route("/api/rsa/decrypt", methods=["POST"])
    def api_rsa_decrypt():
        return _run_handler(rsa_decrypt)

    # ------------------------------------------------------------------
    # Real-Life Applications API Endpoints
    # ------------------------------------------------------------------
    @app.route("/api/calendar", methods=["POST"])
    def api_calendar():
        return _run_handler(calculate_calendar)

    @app.route("/api/seasons", methods=["POST"])
    def api_seasons():
        return _run_handler(calculate_seasons)

    @app.route("/api/rainfall", methods=["POST"])
    def api_rainfall():
        return _run_handler(analyze_rainfall)

    @app.route("/api/clock", methods=["POST"])
    def api_clock():
        return _run_handler(calculate_clock)

    @app.route("/api/scheduling", methods=["POST"])
    def api_scheduling():
        return _run_handler(calculate_scheduling)

    @app.route("/api/isbn", methods=["POST"])
    def api_isbn():
        return _run_handler(calculate_isbn)

    # ------------------------------------------------------------------
    # Practice & Quiz Endpoints
    # ------------------------------------------------------------------
    @app.route("/api/quiz/questions", methods=["GET"])
    def api_quiz_questions():
        difficulty = request.args.get("difficulty", "all")
        return jsonify({"ok": True, "questions": get_quiz_questions(difficulty)})

    @app.route("/api/quiz/check", methods=["POST"])
    def api_quiz_check():
        payload = request.get_json(silent=True) or {}
        if not isinstance(payload, dict):
            return jsonify({"ok": False, "error": "Request body must be a JSON object."}), 400
        res = check_quiz_answer(str(payload.get("id", "")), payload.get("answer", ""))
        return jsonify(res), (200 if res.get("ok") else 400)

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
