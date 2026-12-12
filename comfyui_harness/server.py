"""Routes on ComfyUI's own HTTP server: /harness/mcp (MCP, Streamable HTTP) and a small read-only API for the panel."""

from __future__ import annotations

import dataclasses
import hmac
import json
import os
from urllib.parse import urlparse

from . import __version__, mcp, recipes
from .comfy import ComfyClient
from .tools import Harness

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "[::1]"}


def _loopback() -> ComfyClient:
    port, tls = 8188, False
    try:
        from comfy.cli_args import args  # type: ignore

        port = int(args.port)
        tls = bool(getattr(args, "tls_keyfile", None))
    except Exception:  # noqa: BLE001 - outside ComfyUI (tests)
        pass
    scheme = "https" if tls else "http"
    return ComfyClient(f"{scheme}://127.0.0.1:{port}", loopback_tls=tls, timeout=60)


def origin_allowed(origin: str | None, host: str | None) -> bool:
    """Browsers send Origin; a page on another site must not drive the GPU (DNS rebinding, drive-by POSTs)."""
    if not origin:
        return True  # agents and CLIs don't send one
    try:
        o = urlparse(origin)
    except ValueError:
        return False
    if o.netloc and host and o.netloc.lower() == host.lower():
        return True
    return (o.hostname or "") in LOCAL_HOSTS and (urlparse(f"//{host}").hostname or "") in LOCAL_HOSTS


def token_ok(header: str | None, *others: str | None) -> bool:
    """`header` is Authorization (Bearer). `others` are the fallbacks some agents need: a custom header
    (X-API-Key, X-Harness-Token) or, for clients that take only a URL, the `?key=` query value."""
    token = os.environ.get("HARNESS_TOKEN")
    if not token:
        return True
    given = [(header or "").removeprefix("Bearer ").strip(), *((o or "").strip() for o in others)]
    return any(g and hmac.compare_digest(g.encode(), token.encode()) for g in given)


def setup(prompt_server=None) -> Harness:
    from aiohttp import web

    if prompt_server is None:
        import server  # type: ignore  # ComfyUI's server module

        prompt_server = server.PromptServer.instance
    try:
        import folder_paths  # type: ignore
    except ImportError:
        folder_paths = None

    harness = Harness(client=_loopback(), mode="inside", folder_paths=folder_paths)
    routes = prompt_server.routes

    def guard(request):
        if not origin_allowed(request.headers.get("Origin"), request.host):
            return web.json_response({"error": "Cross-site requests are refused"}, status=403)
        if not token_ok(
            request.headers.get("Authorization"),
            request.headers.get("X-API-Key"),
            request.headers.get("X-Harness-Token"),
            request.query.get("key"),
        ):
            return web.json_response({"error": "Missing or wrong bearer token (HARNESS_TOKEN)"}, status=401)
        return None

    @routes.post("/harness/mcp")
    async def mcp_post(request):
        refused = guard(request)
        if refused:
            return refused
        msg = mcp.parse(await request.read())
        if msg is None:
            return web.json_response({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}, status=400)
        # Forward the caller's cookie so a ComfyUI behind a login still answers its own loopback calls.
        h = harness
        if request.headers.get("Cookie"):
            client = _loopback()
            client.headers["Cookie"] = request.headers["Cookie"]
            h = dataclasses.replace(harness, client=client)
        answer = await mcp.handle(h, msg)
        if answer is None:
            return web.Response(status=202)
        return web.json_response(answer, dumps=lambda o: json.dumps(o, ensure_ascii=False))

    @routes.get("/harness/mcp")
    async def mcp_get(request):
        # No server-initiated stream: every answer comes back on its POST.
        return web.Response(status=405, headers={"Allow": "POST"})

    @routes.delete("/harness/mcp")
    async def mcp_delete(request):
        return web.Response(status=405, headers={"Allow": "POST"})

    @routes.get("/harness/status")
    async def status(request):
        idx = recipes.index()
        return web.json_response(
            {
                "name": "Harness for ComfyUI",
                "version": __version__,
                "mcp": "/harness/mcp",
                "recipes": len(idx),
                "ready": sum(1 for r in idx if r["status"] == "ready"),
                "tested_on": recipes.comfy_pin(),
                "token": bool(os.environ.get("HARNESS_TOKEN")),
            }
        )

    @routes.get("/harness/recipes")
    async def recipe_index(request):
        return web.json_response({"recipes": recipes.index()})

    @routes.get("/harness/recipes/{rid}")
    async def recipe_card(request):
        try:
            return web.json_response(recipes.public_card(recipes.card(request.match_info["rid"])))
        except recipes.RecipeError as e:
            return web.json_response({"error": str(e)}, status=404)

    @routes.get("/harness/recipes/{rid}/workflow")
    async def recipe_workflow(request):
        try:
            return web.json_response(recipes.workflow(request.match_info["rid"]))
        except recipes.RecipeError as e:
            return web.json_response({"error": str(e)}, status=404)

    return harness
