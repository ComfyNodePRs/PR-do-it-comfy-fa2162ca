import asyncio
import base64
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from comfyui_harness import mcp, recipes
from comfyui_harness.comfy import ComfyClient
from comfyui_harness.server import origin_allowed, token_ok
from comfyui_harness.tools import Harness, image_size

from .fake_comfy import PNG_1x1, FakeComfy

ROOT = Path(__file__).resolve().parent.parent


def png(width, height):
    """A PNG header with the given size (enough for the size sniffer and the fake upload)."""
    import struct
    import zlib

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IEND", b"")


def classes_of(*ids):
    out = set()
    for i in ids:
        out |= {n["class_type"] for n in recipes.workflow(i).values()}
    return out


def models_of(*ids):
    out = {}
    for i in ids:
        for m in recipes.card(i)["needs"]["models"]:
            out.setdefault(m["folder"], []).append(m["file"])
    return out


class Rpc:
    def __init__(self, harness):
        self.h = harness
        self.n = 0

    def __call__(self, method, params=None):
        self.n += 1
        return asyncio.run(mcp.handle(self.h, {"jsonrpc": "2.0", "id": self.n, "method": method, "params": params or {}}))

    def tool(self, name, **args):
        res = self("tools/call", {"name": name, "arguments": args})["result"]
        if res["isError"]:
            raise AssertionError(res["content"][0]["text"])
        return res["structuredContent"]

    def tool_error(self, name, **args):
        res = self("tools/call", {"name": name, "arguments": args})["result"]
        assert res["isError"], res
        return res["content"][0]["text"]


IDS = ("flux1-schnell-t2i", "wan22-i2v-14b")


class Tools(unittest.TestCase):
    def setUp(self):
        self.fake = FakeComfy(classes=classes_of(*IDS), models=models_of(*IDS)).__enter__()
        self.rpc = Rpc(Harness(client=ComfyClient(self.fake.url), mode="stdio"))

    def tearDown(self):
        self.fake.__exit__()

    def test_protocol(self):
        init = self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t"}})
        self.assertEqual(init["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(init["result"]["serverInfo"]["name"], "comfyui-harness")
        self.assertIsNone(asyncio.run(mcp.handle(self.rpc.h, {"jsonrpc": "2.0", "method": "notifications/initialized"})))
        names = [t["name"] for t in self.rpc("tools/list")["result"]["tools"]]
        self.assertEqual(names, ["find", "describe", "prepare", "run", "check", "presets"])
        self.assertEqual(self.rpc("nope")["error"]["code"], -32601)
        self.assertEqual(self.rpc("ping")["result"], {})

    def test_find_reports_the_gpu(self):
        out = self.rpc.tool("find", query="text to image", limit=3)
        self.assertEqual(out["gpu"]["vramGb"], 24.0)
        self.assertTrue(all(r["status"] == "ready" for r in out["recipes"]))

    def test_describe_checks_setup(self):
        out = self.rpc.tool("describe", recipe="flux1-schnell-t2i")
        self.assertNotIn("bind", out)
        self.assertTrue(out["setup"]["ready_to_run"], out["setup"])
        # Take a model away: describe and prepare name it, with its link.
        self.fake.models["vae"] = []
        out = self.rpc.tool("describe", recipe="flux1-schnell-t2i")
        self.assertFalse(out["setup"]["ready_to_run"])
        plan = self.rpc.tool("prepare", recipe="flux1-schnell-t2i")
        self.assertTrue(any(s.get("folder") == "vae" and s["url"].startswith("https://") for s in plan["steps"]))
        self.assertIn("only when the harness is served by ComfyUI", self.rpc.tool_error("prepare", recipe="flux1-schnell-t2i", download=True))

    def test_run_and_check(self):
        out = self.rpc.tool("run", recipe="flux1-schnell-t2i", inputs={"prompt": "a red fox in snow", "aspect_ratio": "1:1"})
        self.assertEqual(out["status"], "queued")
        job = out["job"]
        graph = self.fake.prompts[job]
        card = recipes.card("flux1-schnell-t2i")
        node, inp = card["bind"]["prompt"][0]
        self.assertEqual(graph[node]["inputs"][inp], "a red fox in snow")
        with tempfile.TemporaryDirectory() as d:
            done = self.rpc.tool("check", job=job, wait=10, save_to=d)
            self.assertEqual(done["status"], "done")
            self.assertEqual(done["outputs"][0]["kind"], "image")
            self.assertIn("/view?", done["outputs"][0]["url"])
            self.assertEqual(Path(done["outputs"][0]["saved"]).read_bytes(), PNG_1x1)

    def test_media_upload_and_auto_shape(self):
        pic = png(720, 1280)
        url = "data:image/png;base64," + base64.b64encode(pic).decode()
        out = self.rpc.tool("run", recipe="wan22-i2v-14b", inputs={"prompt": "she turns", "image": url, "aspect_ratio": "auto", "resolution": "480p", "duration": 3})
        self.assertLess(out["values"]["width"], out["values"]["height"])
        self.assertEqual(out["values"]["frames"], 49)
        self.assertEqual(len(self.fake.uploads), 1)
        name = next(iter(self.fake.uploads))
        self.assertTrue(name.startswith("harness_") and name.endswith(".png"))
        # stdio: a local path works too.
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            f.write(png(1280, 720))
        try:
            out = self.rpc.tool("run", recipe="wan22-i2v-14b", inputs={"prompt": "x", "image": f.name, "aspect_ratio": "auto", "resolution": "480p"})
            self.assertGreater(out["values"]["width"], out["values"]["height"])
        finally:
            os.unlink(f.name)

    def test_http_mode_refuses_paths(self):
        rpc = Rpc(Harness(client=ComfyClient(self.fake.url), mode="inside"))
        msg = rpc.tool_error("run", recipe="wan22-i2v-14b", inputs={"prompt": "x", "image": "/etc/passwd"})
        self.assertIn("can't read paths", msg)
        msg = rpc.tool_error("run", recipe="wan22-i2v-14b", inputs={"prompt": "x", "image": "https://example.com/a.png"})
        self.assertIn("download the file first", msg)

    def test_preset_fills_recipe_and_prompt(self):
        preset = next(p for p in recipes.presets("motions") if p["recipe"] == "wan22-i2v-14b")
        url = "data:image/png;base64," + base64.b64encode(png(640, 640)).decode()
        out = self.rpc.tool("run", preset=preset["id"], inputs={"prompt": "A lighthouse at dusk", "image": url})
        self.assertEqual(out["recipe"], "wan22-i2v-14b")
        graph = self.fake.prompts[out["job"]]
        node, inp = recipes.card("wan22-i2v-14b")["bind"]["prompt"][0]
        self.assertTrue(graph[node]["inputs"][inp].startswith("A lighthouse at dusk. "))
        listed = self.rpc.tool("presets", kind="motions", query="dolly")
        self.assertTrue(listed["presets"])

    def test_errors_explain(self):
        self.assertIn("Unknown inputs", self.rpc.tool_error("run", recipe="flux1-schnell-t2i", inputs={"prompt": "x", "nope": 1}))
        self.assertIn("No recipe", self.rpc.tool_error("describe", recipe="not-a-recipe"))
        self.assertIn("doesn't take", self.rpc.tool_error("find", banana=1))
        self.fake.fail_validation = {
            "error": {"type": "prompt_outputs_failed_validation", "message": "Prompt outputs failed validation"},
            "node_errors": {
                "10": {
                    "class_type": "VAELoader",
                    "errors": [{"message": "Value not in list", "extra_info": {"input_name": "vae_name", "received_value": recipes.card("flux1-schnell-t2i")["needs"]["models"][-1]["file"]}}],
                }
            },
        }
        self.assertIn("Missing model", self.rpc.tool_error("run", recipe="flux1-schnell-t2i", inputs={"prompt": "x"}))

    def test_failed_run_and_cancel(self):
        self.fake.fail_run = True
        job = self.rpc.tool("run", recipe="flux1-schnell-t2i", inputs={"prompt": "x"})["job"]
        done = self.rpc.tool("check", job=job, wait=10)
        self.assertEqual(done["status"], "failed")
        self.assertIn("out of memory", done["error"])
        job = self.rpc.tool("run", recipe="flux1-schnell-t2i", inputs={"prompt": "y"})["job"]
        self.assertEqual(self.rpc.tool("check", job=job, cancel=True)["status"], "cancelled")
        self.assertEqual(self.fake.deleted, [job])


class Guard(unittest.TestCase):
    def test_origin(self):
        self.assertTrue(origin_allowed(None, "127.0.0.1:8188"))
        self.assertTrue(origin_allowed("http://127.0.0.1:8188", "127.0.0.1:8188"))
        self.assertTrue(origin_allowed("http://localhost:3000", "127.0.0.1:8188"))
        self.assertFalse(origin_allowed("https://evil.example", "127.0.0.1:8188"))
        self.assertFalse(origin_allowed("http://localhost:3000", "gpu.lan:8188"))

    def test_token(self):
        os.environ.pop("HARNESS_TOKEN", None)
        self.assertTrue(token_ok(None))
        os.environ["HARNESS_TOKEN"] = "s3cret"
        try:
            self.assertFalse(token_ok(None))
            self.assertFalse(token_ok("Bearer wrong"))
            self.assertTrue(token_ok("Bearer s3cret"))
            # Fallbacks for agents that can't send Authorization: a custom header or ?key=
            self.assertTrue(token_ok(None, "s3cret"))
            self.assertTrue(token_ok(None, None, None, "s3cret"))
            self.assertFalse(token_ok(None, "wrong", "", None))
            self.assertFalse(token_ok("", ""))
        finally:
            del os.environ["HARNESS_TOKEN"]

    def test_image_size(self):
        self.assertEqual(image_size(png(1920, 1080)), (1920, 1080))
        self.assertIsNone(image_size(b"not a picture"))


class Stdio(unittest.TestCase):
    def test_serves_mcp_over_stdio(self):
        with FakeComfy(classes=classes_of(*IDS), models=models_of(*IDS)) as fake:
            lines = [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "t"}}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "find", "arguments": {"does": "t2i", "limit": 2}}},
            ]
            proc = subprocess.run(
                [sys.executable, "-m", "comfyui_harness.cli", "--comfy", fake.url],
                input="\n".join(json.dumps(l) for l in lines) + "\n",
                capture_output=True,
                text=True,
                cwd=ROOT,
                timeout=30,
            )
        answers = {a["id"]: a for a in map(json.loads, proc.stdout.splitlines())}
        self.assertEqual(set(answers), {1, 2}, proc.stderr)
        self.assertEqual(len(answers[2]["result"]["structuredContent"]["recipes"]), 2)


if __name__ == "__main__":
    unittest.main()
