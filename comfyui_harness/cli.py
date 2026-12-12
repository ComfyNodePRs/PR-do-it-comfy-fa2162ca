"""comfyui-harness: the MCP server over stdio, for agents that start local servers (Claude Code, Codex, Cursor...).

    uvx comfyui-harness                         # stdio MCP, ComfyUI at http://127.0.0.1:8188
    uvx comfyui-harness --comfy http://gpu-box:8188
    uvx comfyui-harness find "image to video"    # the tools from a shell
    uvx comfyui-harness run flux1-schnell-t2i prompt="a red fox in snow" --wait 300 --save ./out
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys

from . import __version__, mcp
from .comfy import DEFAULT_URL, ComfyClient
from .tools import Harness, ToolError, as_text


async def serve_stdio(harness: Harness) -> None:
    loop = asyncio.get_running_loop()
    reader = asyncio.StreamReader()
    await loop.connect_read_pipe(lambda: asyncio.StreamReaderProtocol(reader), sys.stdin)
    out = sys.stdout

    async def answer(line: bytes) -> None:
        msg = mcp.parse(line)
        if msg is None:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            reply = await mcp.handle(harness, msg)
        if reply is not None:
            out.write(json.dumps(reply, ensure_ascii=False) + "\n")
            out.flush()

    pending = set()
    while True:
        line = await reader.readline()
        if not line:
            break
        if not line.strip():
            continue
        # Calls run side by side, so a long check(wait=...) doesn't hold up a ping.
        task = asyncio.create_task(answer(line))
        pending.add(task)
        task.add_done_callback(pending.discard)
    if pending:
        await asyncio.gather(*pending, return_exceptions=True)


def _value(text: str):
    try:
        return json.loads(text)
    except ValueError:
        return text


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="comfyui-harness", description="Harness for ComfyUI: GPU-tested recipes for AI agents.")
    ap.add_argument("--comfy", default=os.environ.get("COMFYUI_URL", DEFAULT_URL), help="ComfyUI address (env COMFYUI_URL)")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("serve", help="MCP over stdio (the default)")
    f = sub.add_parser("find", help="search recipes")
    f.add_argument("query", nargs="*")
    f.add_argument("--does")
    f.add_argument("--vram", type=float)
    d = sub.add_parser("describe", help="show a recipe card")
    d.add_argument("recipe")
    p = sub.add_parser("prepare", help="what a recipe still needs")
    p.add_argument("recipe")
    r = sub.add_parser("run", help="run a recipe: name=value inputs")
    r.add_argument("recipe", nargs="?", help="recipe id (leave out with --preset)")
    r.add_argument("inputs", nargs="*", help="name=value (values are JSON when they parse)")
    r.add_argument("--preset")
    r.add_argument("--wait", type=float, default=0)
    r.add_argument("--save")
    c = sub.add_parser("check", help="where a job is")
    c.add_argument("job")
    c.add_argument("--wait", type=float, default=0)
    c.add_argument("--save")
    s = sub.add_parser("presets", help="browse presets")
    s.add_argument("query", nargs="*")
    s.add_argument("--kind", choices=["motions", "effects", "apps"])
    args = ap.parse_args(argv)

    headers = {}
    if os.environ.get("COMFYUI_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['COMFYUI_TOKEN']}"
    harness = Harness(client=ComfyClient(args.comfy, headers=headers, timeout=60), mode="stdio")

    if args.cmd in (None, "serve"):
        asyncio.run(serve_stdio(harness))
        return 0

    if args.cmd == "run":
        if args.recipe and "=" in args.recipe:     # `run --preset x image=a.jpg`
            args.inputs.insert(0, args.recipe)
            args.recipe = None
        if not args.recipe and not args.preset:
            ap.error("run needs a recipe id or --preset")

    calls = {
        "find": lambda: ("find", {"query": " ".join(args.query) or None, "does": args.does, "max_vram_gb": args.vram}),
        "describe": lambda: ("describe", {"recipe": args.recipe}),
        "prepare": lambda: ("prepare", {"recipe": args.recipe}),
        "run": lambda: (
            "run",
            {
                "recipe": None if args.preset else args.recipe,
                "preset": args.preset,
                "inputs": {k: _value(v) for k, v in (i.split("=", 1) for i in args.inputs if "=" in i)},
                "wait": args.wait,
                "save_to": args.save,
            },
        ),
        "check": lambda: ("check", {"job": args.job, "wait": args.wait, "save_to": args.save}),
        "presets": lambda: ("presets", {"kind": args.kind, "query": " ".join(args.query) or None}),
    }
    name, call_args = calls[args.cmd]()
    call_args = {k: v for k, v in call_args.items() if v not in (None, "")}
    try:
        print(as_text(asyncio.run(harness.call(name, call_args))))
        return 0
    except ToolError as e:
        print(str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
