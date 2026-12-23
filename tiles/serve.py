"""Serves out/*.pmtiles to the app for local testing.

PMTiles is read with HTTP range requests, which Django's development server does not
support. This is not for production.
"""

import argparse
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

OUT = Path(__file__).parent / "out"
TILESET_PATH = re.compile(r"/([a-z0-9]+\.pmtiles)")
RANGE = re.compile(r"bytes=(\d+)-(\d*)")


class TileHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def end_headers(self):
        # the app is on another port, so the browser needs CORS
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Range, If-Match")
        self.send_header("Access-Control-Expose-Headers", "Content-Range, ETag")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(HTTPStatus.NO_CONTENT)
        self.end_headers()

    def do_GET(self):
        match = TILESET_PATH.fullmatch(self.path.partition("?")[0])
        path = OUT / match[1] if match else None
        if not path or not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        stat = path.stat()
        start, end = 0, stat.st_size - 1
        requested = RANGE.fullmatch(self.headers.get("Range", ""))
        if requested:
            start = int(requested[1])
            end = min(int(requested[2] or end), end)
            if start > end:
                self.send_error(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                return

        self.send_response(HTTPStatus.PARTIAL_CONTENT if requested else HTTPStatus.OK)
        self.send_header("Content-Type", "application/vnd.pmtiles")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("ETag", f'"{stat.st_mtime_ns:x}-{stat.st_size:x}"')
        self.send_header("Cache-Control", "no-cache")
        if requested:
            self.send_header("Content-Range", f"bytes {start}-{end}/{stat.st_size}")
        self.end_headers()
        with path.open("rb") as file:
            file.seek(start)
            self.wfile.write(file.read(end - start + 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=8001)
    port = parser.parse_args().port
    print(f"Serving {OUT} on http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), TileHandler).serve_forever()


if __name__ == "__main__":
    main()
