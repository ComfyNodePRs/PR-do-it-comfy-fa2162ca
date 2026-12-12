"""A fake ComfyUI on a local port: enough of the HTTP API for the harness's tests. Standard library only."""

from __future__ import annotations

import json
import re
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PNG_1x1 = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082"
)


class FakeComfy:
    def __init__(self, classes=None, models=None, fail_validation=None, fail_run=False):
        self.classes = set(classes or [])
        self.models = models or {}
        self.uploads: dict[str, bytes] = {}
        self.prompts: dict[str, dict] = {}
        self.polls: dict[str, int] = {}
        self.fail_validation = fail_validation
        self.fail_run = fail_run
        self.interrupted = False
        self.deleted: list[str] = []
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()

    def _handler(self):
        fake = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _json(self, obj, status=200):
                body = json.dumps(obj).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                u = urlparse(self.path)
                if u.path == "/system_stats":
                    return self._json({"system": {"comfyui_version": "0.42.0"}, "devices": [{"name": "Fake GPU", "vram_total": 24 * 2**30}]})
                if u.path == "/object_info":
                    return self._json({c: {} for c in fake.classes})
                m = re.match(r"^/models/(.+)$", u.path)
                if m:
                    if m.group(1) not in fake.models:
                        return self._json({"error": "no folder"}, 404)
                    return self._json(fake.models[m.group(1)])
                if u.path == "/queue":
                    running, pending = [], []
                    for i, (pid, p) in enumerate(fake.prompts.items()):
                        n = fake.polls.get(pid, 0)
                        if n == 0:
                            pending.append([i, pid, p, {}, []])
                        elif n == 1:
                            running.append([i, pid, p, {}, []])
                    return self._json({"queue_running": running, "queue_pending": pending})
                m = re.match(r"^/history/(.+)$", u.path)
                if m:
                    pid = m.group(1)
                    if pid not in fake.prompts:
                        return self._json({})
                    # Each look moves the job on: queued -> running -> done.
                    fake.polls[pid] = fake.polls.get(pid, 0) + 1
                    if fake.polls[pid] < 3:
                        return self._json({})
                    graph = fake.prompts[pid]
                    if fake.fail_run:
                        return self._json(
                            {
                                pid: {
                                    "outputs": {},
                                    "status": {
                                        "status_str": "error",
                                        "completed": False,
                                        "messages": [["execution_error", {"node_type": "KSampler", "exception_message": "CUDA out of memory"}]],
                                    },
                                }
                            }
                        )
                    outputs = {}
                    for nid, node in graph.items():
                        if node["class_type"] in ("SaveImage", "SaveVideo", "VHS_VideoCombine", "SaveAudio", "SaveAudioAdvanced"):
                            ext = {"SaveImage": "png", "SaveAudio": "flac", "SaveAudioAdvanced": "flac"}.get(node["class_type"], "mp4")
                            key = "audio" if "Audio" in node["class_type"] else "images"
                            prefix = node["inputs"].get("filename_prefix", "out")
                            outputs[nid] = {key: [{"filename": f"{prefix.split('/')[-1]}_00001_.{ext}", "subfolder": "/".join(prefix.split("/")[:-1]), "type": "output"}]}
                        if node["class_type"] == "PreviewAny":
                            outputs[nid] = {"text": ["a fox in the snow"]}
                    return self._json({pid: {"outputs": outputs, "status": {"status_str": "success", "completed": True, "messages": []}}})
                if u.path == "/view":
                    q = parse_qs(u.query)
                    if not q.get("filename"):
                        return self._json({"error": "no file"}, 404)
                    self.send_response(200)
                    self.send_header("Content-Type", "image/png")
                    self.end_headers()
                    self.wfile.write(PNG_1x1)
                    return None
                return self._json({"error": "not found"}, 404)

            def do_POST(self):
                u = urlparse(self.path)
                length = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(length)
                if u.path == "/upload/image":
                    m = re.search(rb'filename="([^"]+)"\r\nContent-Type: [^\r]+\r\n\r\n(.*?)\r\n--', body, re.S)
                    name = m.group(1).decode()
                    fake.uploads[name] = m.group(2)
                    return self._json({"name": name, "subfolder": "", "type": "input"})
                if u.path == "/prompt":
                    payload = json.loads(body)
                    graph = payload["prompt"]
                    if fake.fail_validation:
                        return self._json(fake.fail_validation, 400)
                    missing = sorted({n["class_type"] for n in graph.values()} - fake.classes) if fake.classes else []
                    if missing:
                        return self._json({"error": {"type": "missing_node_type", "message": f"Node '{missing[0]}' not found", "details": ""}, "node_errors": {}}, 400)
                    pid = str(uuid.uuid4())
                    fake.prompts[pid] = graph
                    return self._json({"prompt_id": pid, "number": len(fake.prompts), "node_errors": {}})
                if u.path == "/interrupt":
                    fake.interrupted = True
                    return self._json({})
                if u.path == "/queue":
                    fake.deleted += json.loads(body).get("delete", [])
                    return self._json({})
                return self._json({"error": "not found"}, 404)

        return H
