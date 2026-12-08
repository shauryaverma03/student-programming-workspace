"""Exercise the real HTTP server and Python subprocesses without external packages."""

import http.client
import json
from pathlib import Path
import sys
import threading
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from server import LabServer

WORKSPACE = Path(__file__).resolve().parents[1] / "ansible" / "files"


class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = LabServer(("127.0.0.1", 0), WORKSPACE, "local")
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def request(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        conn.request(method, path, body, headers or {})
        response = conn.getresponse()
        status, data = response.status, response.read()
        conn.close()
        return status, data

    def run_program(self, exercise, inputs):
        status, data = self.request("POST", "/api/run", json.dumps({"exercise": exercise, "inputs": inputs}), {"Content-Type": "application/json"})
        self.assertEqual(status, 200, data)
        return json.loads(data)

    def test_dashboard_assets(self):
        for path in ["/", "/styles.css", "/app.js", "/favicon.svg", "/python-worker.js"]:
            with self.subTest(path=path):
                status, body = self.request("GET", path)
                self.assertEqual(status, 200)
                self.assertTrue(body)

    def test_browser_runtime_assets(self):
        for name, mime in [("pyodide.mjs", "text/javascript"), ("pyodide.asm.mjs", "text/javascript"),
                           ("pyodide.asm.wasm", "application/wasm"), ("python_stdlib.zip", "application/zip"),
                           ("pyodide-lock.json", "application/json")]:
            with self.subTest(name=name):
                conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
                conn.request("GET", f"/vendor/pyodide/{name}")
                response = conn.getresponse()
                data = response.read()
                self.assertEqual(response.status, 200)
                self.assertEqual(response.getheader("Content-Type"), mime)
                self.assertTrue(data)
                if name.endswith("wasm"):
                    self.assertEqual(data[:4], b"\x00asm")
                if name.endswith("json"):
                    self.assertIsInstance(json.loads(data), dict)
                conn.close()
        self.assertEqual(self.request("GET", "/vendor/pyodide/../../server.py")[0], 404)

    def test_live_status_and_source(self):
        status, data = self.request("GET", "/api/status")
        self.assertEqual(status, 200)
        health = json.loads(data)
        self.assertEqual(health["environment"], "local")
        self.assertTrue(health["ready"])
        status, data = self.request("GET", "/api/exercises")
        self.assertEqual(status, 200)
        exercises = json.loads(data)
        self.assertEqual(len(exercises), 3)
        for item in exercises:
            self.assertEqual(item["source"], (WORKSPACE / item["file"]).read_text())

    def test_real_program_execution(self):
        result = self.run_program("hello", {})
        self.assertEqual(result["exit_code"], 0)
        self.assertIn("Hello from my automated workspace!", result["stdout"])
        result = self.run_program("calculator", {"first": "2.5", "second": "4", "operation": "*"})
        self.assertEqual(result["exit_code"], 0)
        self.assertIn("Result: 10", result["stdout"])
        result = self.run_program("even-odd", {"number": "-3"})
        self.assertEqual(result["exit_code"], 0)
        self.assertIn("-3 is odd.", result["stdout"])

    def test_program_errors_remain_visible(self):
        for exercise, inputs, expected in [
            ("calculator", {"first": "2", "second": "0", "operation": "/"}, "Cannot divide by zero"),
            ("calculator", {"first": "nan", "second": "2", "operation": "+"}, "Enter finite numbers only"),
            ("even-odd", {"number": "hello"}, "Enter a valid integer"),
        ]:
            with self.subTest(exercise=exercise, inputs=inputs):
                result = self.run_program(exercise, inputs)
                self.assertEqual(result["exit_code"], 1)
                self.assertIn(expected, result["stderr"])

    def test_request_validation(self):
        for payload in [None, [], {"exercise": "../../etc/passwd"}, {"exercise": []},
                        {"exercise": "calculator", "inputs": []},
                        {"exercise": "calculator", "inputs": {"first": "2\n3", "second": "4", "operation": "+"}}]:
            with self.subTest(payload=payload):
                status, _ = self.request("POST", "/api/run", json.dumps(payload), {"Content-Type": "application/json"})
                self.assertEqual(status, 400)
        status, _ = self.request("POST", "/api/run", "{" , {"Content-Type": "application/json"})
        self.assertEqual(status, 400)
        status, _ = self.request("POST", "/api/run", "x" * 4097, {"Content-Type": "application/json"})
        self.assertEqual(status, 400)

    def test_no_arbitrary_files_or_cross_origin_execution(self):
        for path in ["/server.py", "/../README.md", "/api/missing"]:
            self.assertEqual(self.request("GET", path)[0], 404)
        self.assertEqual(self.request("POST", "/api/run", "{}", {"Content-Type": "text/plain"})[0], 415)
        self.assertEqual(self.request("POST", "/api/run", "{}", {"Content-Type": "application/json", "Origin": "https://example.com"})[0], 403)


if __name__ == "__main__":
    unittest.main()
