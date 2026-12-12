"""ComfyUI entry point: ComfyUI imports this folder from custom_nodes/ and the harness adds its routes.

The pack adds no nodes. It serves MCP at /harness/mcp and a sidebar panel (web/harness.js).
"""

NODE_CLASS_MAPPINGS: dict = {}
NODE_DISPLAY_NAME_MAPPINGS: dict = {}
WEB_DIRECTORY = "./web"

try:
    from .comfyui_harness.server import setup

    setup()
    print("[harness] MCP at /harness/mcp")
except ImportError as e:  # imported outside ComfyUI (tests, packaging)
    if "server" not in str(e) and "aiohttp" not in str(e):
        raise

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
