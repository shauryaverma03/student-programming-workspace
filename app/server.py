"""Student Lab: a dependency-free web interface for three curated Python programs."""

import argparse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import platform
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit

STATIC = Path(__file__).resolve().parent / "static"
EXERCISES = {
    "hello": {"name": "Hello, world", "file": "hello.py", "description": "Your first line of Python. A small program with a big beginning."},
    "calculator": {"name": "Calculator", "file": "calculator.py", "description": "Turn two numbers into an answer with four basic operations."},
    "even-odd": {"name": "Even or odd", "file": "even_odd.py", "description": "Explore integers, remainders, and a little bit of logic."},
}
RUN_SLOTS = threading.BoundedSemaphore(4)


def execute(workspace, exercise, values):
    """Execute only the selected, trusted file; user values are stdin, never code."""
    if exercise not in EXERCISES:
        raise ValueError("Choose an available exercise.")
    if not isinstance(values, dict):
        raise ValueError("Inputs must be an object.")
    fields = {"hello": [], "calculator": ["first", "second", "operation"], "even-odd": ["number"]}[exercise]
    inputs = []
    for field in fields:
        value = values.get(field)
        if not isinstance(value, str) or len(value) > 128 or "\n" in value or "\r" in value:
            raise ValueError("Provide a single value (up to 128 characters) for each input.")
        inputs.append(value)
    start = time.perf_counter()
    result = subprocess.run(
        [sys.executable, "-I", str(workspace / EXERCISES[exercise]["file"])],
        input="\n".join(inputs) + ("\n" if inputs else ""),
        capture_output=True, text=True, timeout=3, check=False, cwd=workspace,
    )
    return {"exercise": exercise, "stdout": result.stdout, "stderr": result.stderr,
            "exit_code": result.returncode, "duration_ms": round((time.perf_counter() - start) * 1000),
            "timestamp": datetime.now(timezone.utc).isoformat()}


class LabServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, workspace, environment):
        self.workspace = Path(workspace).resolve()
        self.environment = environment
        super().__init__(address, LabHandler)


class LabHandler(BaseHTTPRequestHandler):
    server_version = "StudentLab/1.0"

    def respond(self, status, data, mime="application/json; charset=utf-8"):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        cache = "public, max-age=86400" if self.path.startswith("/vendor/pyodide/") else "no-store"
        self.send_header("Cache-Control", cache)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/status":
            try:
                git = subprocess.run(["git", "--version"], capture_output=True, text=True, timeout=2, check=False)
                git_version = git.stdout.strip() if git.returncode == 0 else None
            except (OSError, subprocess.TimeoutExpired):
                git_version = None
            files = {key: (self.server.workspace / value["file"]).is_file() for key, value in EXERCISES.items()}
            self.respond(200, {"environment": self.server.environment, "python": platform.python_version(),
                               "git": git_version, "platform": platform.system(), "exercises": files,
                               "ready": all(files.values()), "server_time": datetime.now(timezone.utc).isoformat()})
        elif path == "/api/exercises":
            try:
                self.respond(200, [{"id": key, **value, "source": (self.server.workspace / value["file"]).read_text()}
                                   for key, value in EXERCISES.items()])
            except OSError:
                self.respond(503, {"error": "Exercise files are missing. Run the workspace setup."})
        else:
            assets = {"/": ("index.html", "text/html; charset=utf-8"),
                      "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                      "/styles.css": ("styles.css", "text/css; charset=utf-8"),
                      "/favicon.svg": ("favicon.svg", "image/svg+xml")}
            assets["/python-worker.js"] = ("python-worker.js", "text/javascript; charset=utf-8")
            runtime_files = {"pyodide.mjs": "text/javascript", "pyodide.asm.mjs": "text/javascript",
                             "pyodide.asm.wasm": "application/wasm", "python_stdlib.zip": "application/zip",
                             "pyodide-lock.json": "application/json"}
            for name, mime in runtime_files.items():
                assets[f"/vendor/pyodide/{name}"] = (f"vendor/pyodide/{name}", mime)
            if path not in assets:
                self.respond(404, {"error": "Page not found."})
                return
            name, mime = assets[path]
            try:
                self.respond(200, (STATIC / name).read_bytes(), mime)
            except OSError:
                self.respond(503, {"error": "Browser runtime missing. Run python3 scripts/vendor_pyodide.py."})

    def do_POST(self):
        if urlsplit(self.path).path != "/api/run":
            self.respond(404, {"error": "Endpoint not found."})
            return
        origin = self.headers.get("Origin")
        if origin and urlsplit(origin).netloc != self.headers.get("Host"):
            self.respond(403, {"error": "Use the lab interface to run programs."})
            return
        if self.headers.get_content_type() != "application/json":
            self.respond(415, {"error": "Send JSON input."})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4096:
                raise ValueError("Request must contain between 1 and 4096 bytes.")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict) or not isinstance(data.get("exercise"), str):
                raise ValueError("Choose an available exercise.")
            if not RUN_SLOTS.acquire(blocking=False):
                self.respond(429, {"error": "The lab is busy. Try again shortly."})
                return
            try:
                result = execute(self.server.workspace, data["exercise"], data.get("inputs", {}))
            finally:
                RUN_SLOTS.release()
            self.respond(200, result)
        except (ValueError, UnicodeDecodeError) as error:
            self.respond(400, {"error": str(error)})
        except subprocess.TimeoutExpired:
            self.respond(408, {"error": "The program exceeded the three-second time limit."})
        except OSError:
            self.respond(503, {"error": "The workspace is unavailable. Check the server setup."})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8000, type=int)
    parser.add_argument("--workspace", type=Path, default=Path(__file__).resolve().parents[1] / "ansible" / "files")
    parser.add_argument("--environment", choices=["local", "aws"], default="local")
    args = parser.parse_args()
    server = LabServer((args.host, args.port), args.workspace, args.environment)
    print(f"Student Lab is running at http://{args.host}:{server.server_port} ({args.environment})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
