"""Local HTTP server for the Patient Lab Literacy & Clinician Review Tool."""

import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict
from urllib.parse import urlparse

from synthetic_reports import SYNTHETIC_REPORTS
from workflow import ReviewStateStore


STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
STORE = ReviewStateStore()

_MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
}


def create_handler(store: ReviewStateStore):
    """Create a request handler bound to a specific ReviewStateStore instance."""

    class LabLiteracyHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            # Keep server output concise.
            return

        def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
            body = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _send_file(self, filepath: str) -> None:
            if not os.path.isfile(filepath):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "File not found"})
                return
            _, ext = os.path.splitext(filepath)
            content_type = _MIME_TYPES.get(ext, "application/octet-stream")
            with open(filepath, "rb") as f:
                data = f.read()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _read_json_body(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(raw.decode("utf-8"))

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path

            if path == "/" or path == "/index.html":
                self._send_file(os.path.join(STATIC_DIR, "index.html"))
                return

            if path.startswith("/static/"):
                rel = path[len("/static/"):]
                safe_path = os.path.normpath(os.path.join(STATIC_DIR, rel))
                if not safe_path.startswith(STATIC_DIR):
                    self._send_json(HTTPStatus.FORBIDDEN, {"error": "Forbidden path"})
                    return
                self._send_file(safe_path)
                return

            if path == "/api/health":
                self._send_json(HTTPStatus.OK, {"status": "ok"})
                return

            if path == "/api/reports":
                summaries = [
                    {
                        "report_id": r["report_id"],
                        "title": r["title"],
                        "patient_alias": r["patient_alias"],
                        "collected_date": r["collected_date"],
                        "ordering_clinician": r["ordering_clinician"],
                        "item_count": len(r["items"]),
                    }
                    for r in SYNTHETIC_REPORTS
                ]
                self._send_json(HTTPStatus.OK, {"reports": summaries})
                return

            if path.startswith("/api/reports/"):
                report_id = path[len("/api/reports/"):].strip("/")
                try:
                    payload = store.get_all_levels_summary(report_id)
                    self._send_json(HTTPStatus.OK, payload)
                except KeyError as exc:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
                return

            if path.startswith("/api/share/"):
                parts = [p for p in path[len("/api/share/"):].split("/") if p]
                if len(parts) != 2:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Expected /api/share/<report_id>/<level>"})
                    return
                report_id, level = parts
                try:
                    record = store.get_record(report_id, level)
                except (KeyError, ValueError) as exc:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
                    return
                if not record["share_unlocked"]:
                    self._send_json(
                        HTTPStatus.FORBIDDEN,
                        {
                            "error": "Sharing is locked until a clinician approves this explanation.",
                            "status": record["status"],
                        },
                    )
                    return
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "report_id": report_id,
                        "level": level,
                        "approved_by": record["reviewer"],
                        "reviewed_at": record["reviewed_at"],
                        "text": record["text"],
                        "readability": record["readability"],
                        "comparison": record["comparison"],
                        "preservation": record["evaluation"]["preservation"],
                    },
                )
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found"})

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path

            try:
                body = self._read_json_body()
            except json.JSONDecodeError:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON body"})
                return

            if path == "/api/draft/update":
                report_id = body.get("report_id", "")
                level = body.get("level", "")
                text = body.get("text", "")
                try:
                    record = store.update_draft(report_id, level, text)
                    self._send_json(HTTPStatus.OK, {"record": record})
                except (KeyError, ValueError) as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            if path == "/api/draft/reset":
                report_id = body.get("report_id", "")
                level = body.get("level", "")
                try:
                    record = store.reset_draft(report_id, level)
                    self._send_json(HTTPStatus.OK, {"record": record})
                except (KeyError, ValueError) as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            if path == "/api/review":
                report_id = body.get("report_id", "")
                level = body.get("level", "")
                decision = body.get("decision", "")
                reviewer = body.get("reviewer", "")
                review_notes = body.get("review_notes", "")
                edited_text = body.get("text")
                try:
                    record = store.submit_review(
                        report_id=report_id,
                        level=level,
                        decision=decision,
                        reviewer=reviewer,
                        review_notes=review_notes,
                        edited_text=edited_text,
                    )
                    self._send_json(HTTPStatus.OK, {"record": record})
                except (KeyError, ValueError) as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found"})

    return LabLiteracyHandler


def run_server(host: str = "127.0.0.1", port: int = 8050) -> None:
    server = ThreadingHTTPServer((host, port), create_handler(STORE))
    print(f"Lab Literacy Tool running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
