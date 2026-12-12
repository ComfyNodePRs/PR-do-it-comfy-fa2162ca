"""The routes on ComfyUI's aiohttp server, against the fake ComfyUI. Skipped when aiohttp isn't installed."""

import json
import os
import sys
import types
import unittest

try:
    from aiohttp import web
    from aiohttp.test_utils import AioHTTPTestCase
except ImportError:  # pragma: no cover
    web = None
    AioHTTPTestCase = unittest.TestCase

from .fake_comfy import FakeComfy
from .test_tools import IDS, classes_of, models_of


class FakePromptServer:
    def __init__(self):
        self.routes = web.RouteTableDef()


@unittest.skipIf(web is None, "aiohttp not installed")
class Routes(AioHTTPTestCase):
    async def get_application(self):
        self.fake = FakeComfy(classes=classes_of(*IDS), models=models_of(*IDS)).__enter__()
        # The harness reaches ComfyUI on 127.0.0.1:<--port>: point that at the fake.
        cli_args = types.ModuleType("comfy.cli_args")
        cli_args.args = types.SimpleNamespace(port=int(self.fake.url.rsplit(":", 1)[1]), tls_keyfile=None)
        sys.modules["comfy"] = types.ModuleType("comfy")
        sys.modules["comfy.cli_args"] = cli_args
        from comfyui_harness.server import setup

        ps = FakePromptServer()
        setup(ps)
        app = web.Application()
        app.add_routes(ps.routes)
        return app

    async def asyncTearDown(self):
        await super().asyncTearDown()
        self.fake.__exit__()
        for m in ("comfy.cli_args", "comfy"):
            sys.modules.pop(m, None)

    async def rpc(self, method, params=None, headers=None, id_=1):
        body = {"jsonrpc": "2.0", "method": method, "params": params or {}}
        if id_ is not None:
            body["id"] = id_
        return await self.client.post("/harness/mcp", data=json.dumps(body), headers={"Content-Type": "application/json", **(headers or {})})

    async def test_mcp_round_trip(self):
        res = await self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t"}})
        self.assertEqual(res.status, 200)
        self.assertEqual((await res.json())["result"]["serverInfo"]["name"], "comfyui-harness")
        res = await self.rpc("notifications/initialized", id_=None)
        self.assertEqual(res.status, 202)
        res = await self.rpc("tools/call", {"name": "run", "arguments": {"recipe": "flux1-schnell-t2i", "inputs": {"prompt": "a fox"}, "wait": 10}})
        out = (await res.json())["result"]["structuredContent"]
        self.assertEqual(out["status"], "done")
        self.assertTrue(out["outputs"][0]["url"].startswith(self.fake.url))

    async def test_refuses_other_sites(self):
        res = await self.rpc("ping", headers={"Origin": "https://evil.example"})
        self.assertEqual(res.status, 403)
        res = await self.client.post("/harness/mcp", data="{not json")
        self.assertEqual(res.status, 400)
        self.assertEqual((await self.client.get("/harness/mcp")).status, 405)

    async def test_token(self):
        os.environ["HARNESS_TOKEN"] = "t0k"
        try:
            self.assertEqual((await self.rpc("ping")).status, 401)
            self.assertEqual((await self.rpc("ping", headers={"Authorization": "Bearer t0k"})).status, 200)
            self.assertEqual((await self.rpc("ping", headers={"X-API-Key": "t0k"})).status, 200)
            self.assertEqual((await self.rpc("ping", headers={"X-API-Key": "nope"})).status, 401)
            body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping"})
            res = await self.client.post("/harness/mcp?key=t0k", data=body, headers={"Content-Type": "application/json"})
            self.assertEqual(res.status, 200)
        finally:
            del os.environ["HARNESS_TOKEN"]

    async def test_panel_api(self):
        status = await (await self.client.get("/harness/status")).json()
        self.assertEqual(status["mcp"], "/harness/mcp")
        self.assertGreater(status["ready"], 100)
        card = await (await self.client.get("/harness/recipes/flux1-schnell-t2i")).json()
        self.assertNotIn("bind", card)
        wf = await (await self.client.get("/harness/recipes/flux1-schnell-t2i/workflow")).json()
        self.assertTrue(all("class_type" in n for n in wf.values()))
        self.assertEqual((await self.client.get("/harness/recipes/nope")).status, 404)


if __name__ == "__main__":
    unittest.main()
