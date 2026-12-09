from __future__ import annotations

import json
import mimetypes
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

from sources import SOURCES, SourceError, get_source

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
HOST = os.environ.get("VIDEOS_PLAY_HOST", "127.0.0.1")
PORT = int(os.environ.get("VIDEOS_PLAY_PORT", "8790"))


class Handler(BaseHTTPRequestHandler):
    server_version = "VideosPlay/1.0"

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        if parsed.path == "/api/sources":
            return self._json([s.info() for s in SOURCES.values()])
        if parsed.path == "/api/subtitle":
            return self._subtitle(query)
        if parsed.path == "/api/health":
            return self._json({"ok": True})
        return self._static(parsed.path)

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/resolve":
            return self._error(HTTPStatus.NOT_FOUND, "Neznáma adresa.")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length) or b"{}")
            source = get_source(str(body.get("source", "")))
            url = str(body.get("url", "")).strip()
            if not url:
                raise SourceError("Zadaj odkaz na video.")
            video = source.resolve(url).to_dict()
        except SourceError as e:
            return self._error(HTTPStatus.UNPROCESSABLE_ENTITY, str(e))
        except json.JSONDecodeError:
            return self._error(HTTPStatus.BAD_REQUEST, "Neplatná požiadavka.")

        for sub in video["subtitles"]:
            sub["url"] = "/api/subtitle?" + urlencode({"source": source.id, "url": sub["url"]})
        video["source"] = source.id
        self._json(video)

    def _subtitle(self, query: dict) -> None:
        try:
            source = get_source(query.get("source", [""])[0])
            url = query.get("url", [""])[0]
            if not source.accepts_media(url):
                return self._error(HTTPStatus.FORBIDDEN, "Nepovolený zdroj titulkov.")
            data = source.fetch(url)
        except SourceError as e:
            return self._error(HTTPStatus.BAD_GATEWAY, str(e))
        self._send(HTTPStatus.OK, data, "text/vtt; charset=utf-8")

    def _static(self, path: str) -> None:
        relative = "index.html" if path in ("", "/") else path.lstrip("/")
        file = (STATIC / relative).resolve()
        if STATIC not in file.parents or not file.is_file():
            return self._error(HTTPStatus.NOT_FOUND, "Súbor neexistuje.")
        content_type = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        if content_type.startswith("text/") or content_type.endswith("javascript"):
            content_type += "; charset=utf-8"
        self._send(HTTPStatus.OK, file.read_bytes(), content_type)

    def _json(self, payload, status: HTTPStatus = HTTPStatus.OK) -> None:
        self._send(status, json.dumps(payload, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def _error(self, status: HTTPStatus, message: str) -> None:
        self._json({"error": message}, status)

    def _send(self, status: HTTPStatus, data: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write(f"[{self.log_date_time_string()}] {fmt % args}\n")


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Videos Play beží na http://{HOST}:{PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
