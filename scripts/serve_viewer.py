#!/usr/bin/env python3
"""Local HTTP server for the Heavy-Duty 2-Axis Motorized Az/El Mount 3D viewer.

Serves the `docs/` directory on http://127.0.0.1:8088 with proper MIME types
for binary/ASCII `.stl` CAD meshes and disabled caching for rapid CAD iteration.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import mimetypes
import socketserver
import threading
import webbrowser
from pathlib import Path


def register_mime_types() -> None:
    mimetypes.add_type("model/stl", ".stl")
    mimetypes.add_type("model/gltf-binary", ".glb")
    mimetypes.add_type("application/javascript", ".js")
    mimetypes.add_type("application/javascript", ".mjs")
    mimetypes.add_type("text/css", ".css")
    mimetypes.add_type("application/json", ".json")
    mimetypes.add_type("image/svg+xml", ".svg")


class ViewerHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".stl": "model/stl",
        ".glb": "model/gltf-binary",
        ".js": "application/javascript",
        ".mjs": "application/javascript",
        ".css": "text/css",
        ".html": "text/html; charset=utf-8",
        ".json": "application/json",
        ".svg": "image/svg+xml",
        ".png": "image/png",
    }

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, must-revalidate")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

    def copyfile(self, source, outputfile) -> None:
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def log_message(self, format: str, *args) -> None:
        print(f"[Az/El Viewer] {self.address_string()} - {format % args}")


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Serve docs/ for the Motorized Az/El Mount Three.js 3D Viewer."
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8088, help="Bind port (default: 8088)")
    parser.add_argument(
        "--open", action="store_true", help="Open default web browser automatically"
    )
    args = parser.parse_args()

    register_mime_types()
    repo_root = Path(__file__).resolve().parent.parent
    docs_dir = repo_root / "docs"
    if not docs_dir.is_dir():
        raise SystemExit(f"Error: docs directory not found at {docs_dir}")

    handler = functools.partial(ViewerHTTPRequestHandler, directory=str(docs_dir))
    url = f"http://{args.host}:{args.port}/"

    print("=" * 64)
    print("  Heavy-Duty 2-Axis Motorized Az/El Mount — 3D CAD Viewer")
    print(f"  Serving : {docs_dir}")
    print(f"  URL     : {url}")
    print("  Stop    : Press Ctrl+C")
    print("=" * 64)

    with ReusableTCPServer((args.host, args.port), handler) as httpd:
        if args.open:
            threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[Az/El Viewer] Server stopped.")


if __name__ == "__main__":
    main()
