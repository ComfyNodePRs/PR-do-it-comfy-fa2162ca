"""MCP over JSON-RPC 2.0: one dispatcher, served on ComfyUI's HTTP server (Streamable HTTP) or over stdio."""

from __future__ import annotations

import json

from . import __version__
from .tools import TOOLS, Harness, ToolError, as_text

PROTOCOL_VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]

INSTRUCTIONS = (
    "This server runs GPU-tested ComfyUI recipes. Typical flow: find (what to make) -> describe (inputs, needs) -> "
    "prepare if setup is missing (ask the user before downloads) -> run -> check until done. Presets give tuned prompts for "
    "camera motions, effects and apps. Never invent recipe ids or input names: read them from find and describe."
)


def _error(id_, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": id_, "error": {"code": code, "message": message}}


async def handle(harness: Harness, msg) -> dict | list | None:
    """Answer one JSON-RPC message (or a batch). Notifications get None."""
    if isinstance(msg, list):
        answers = [a for a in [await handle(harness, m) for m in msg] if a is not None]
        return answers or None
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        return _error(msg.get("id") if isinstance(msg, dict) else None, -32600, "Invalid request")
    method = msg["method"]
    id_ = msg.get("id")
    params = msg.get("params") or {}
    is_notification = "id" not in msg

    if method.startswith("notifications/"):
        return None
    try:
        if method == "initialize":
            asked = params.get("protocolVersion")
            result = {
                "protocolVersion": asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "comfyui-harness", "title": "Harness for ComfyUI", "version": __version__},
                "instructions": INSTRUCTIONS,
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            name = params.get("name")
            args = params.get("arguments") or {}
            if not isinstance(args, dict):
                return _error(id_, -32602, "arguments must be an object")
            try:
                value = await harness.call(name, args)
                result = {"content": [{"type": "text", "text": as_text(value)}], "structuredContent": value, "isError": False}
            except ToolError as e:
                result = {"content": [{"type": "text", "text": str(e)}], "isError": True}
        else:
            return None if is_notification else _error(id_, -32601, f"No method {method}")
    except Exception as e:  # noqa: BLE001 - a bug must not take the server down
        return None if is_notification else _error(id_, -32603, f"Internal error: {type(e).__name__}: {e}")
    return None if is_notification else {"jsonrpc": "2.0", "id": id_, "result": result}


def parse(body: bytes | str):
    try:
        return json.loads(body)
    except ValueError:
        return None
