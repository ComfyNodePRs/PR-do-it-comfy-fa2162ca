"""A small client for ComfyUI's HTTP API. Standard library only, so the stdio server runs with nothing installed."""

from __future__ import annotations

import asyncio
import json
import mimetypes
import ssl
import urllib.error
import urllib.parse
import urllib.request
import uuid

DEFAULT_URL = "http://127.0.0.1:8188"


class ComfyError(RuntimeError):
    def __init__(self, message: str, status: int | None = None, body=None):
        super().__init__(message)
        self.status = status
        self.body = body


class ComfyClient:
    def __init__(self, base_url: str = DEFAULT_URL, timeout: float = 30.0, headers: dict | None = None, loopback_tls: bool = False):
        self.base = base_url.rstrip("/")
        self.timeout = timeout
        self.headers = headers or {}
        self.client_id = uuid.uuid4().hex
        # ComfyUI started with --tls-keyfile talking to itself on 127.0.0.1: its certificate names another host.
        self._ssl = None
        if loopback_tls:
            self._ssl = ssl.create_default_context()
            self._ssl.check_hostname = False
            self._ssl.verify_mode = ssl.CERT_NONE

    # -- plumbing ------------------------------------------------------------------------------------------------------

    def _request(self, method: str, path: str, body: bytes | None = None, content_type: str | None = None, raw: bool = False):
        req = urllib.request.Request(self.base + path, data=body, method=method)
        for k, v in self.headers.items():
            req.add_header(k, v)
        if content_type:
            req.add_header("Content-Type", content_type)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=self._ssl) as res:
                data = res.read()
        except urllib.error.HTTPError as e:
            data = e.read()
            try:
                parsed = json.loads(data)
            except ValueError:
                parsed = data.decode(errors="replace")[:500]
            raise ComfyError(f"ComfyUI answered {e.code} to {method} {path}", e.code, parsed) from None
        except (urllib.error.URLError, OSError) as e:
            raise ComfyError(f"Can't reach ComfyUI at {self.base}: {getattr(e, 'reason', e)}") from None
        if raw:
            return data
        return json.loads(data) if data else None

    async def _call(self, *args, **kwargs):
        return await asyncio.to_thread(self._request, *args, **kwargs)

    async def get(self, path: str):
        return await self._call("GET", path)

    async def post_json(self, path: str, payload: dict):
        return await self._call("POST", path, json.dumps(payload).encode(), "application/json")

    # -- API -----------------------------------------------------------------------------------------------------------

    async def system_stats(self) -> dict:
        return await self.get("/system_stats")

    async def object_info(self) -> dict:
        return await self.get("/object_info")

    async def models(self, folder: str) -> list[str]:
        try:
            return await self.get(f"/models/{urllib.parse.quote(folder)}") or []
        except ComfyError as e:
            if e.status == 404:
                return []
            raise

    async def upload(self, name: str, data: bytes, overwrite: bool = True) -> str:
        """Put a file in ComfyUI's input folder (images, clips and sounds all go through /upload/image)."""
        boundary = uuid.uuid4().hex
        ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
        parts = [
            f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: {ctype}\r\n\r\n'.encode(),
            data,
            f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="type"\r\n\r\ninput'.encode(),
            f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\n{"true" if overwrite else "false"}'.encode(),
            f"\r\n--{boundary}--\r\n".encode(),
        ]
        res = await self._call("POST", "/upload/image", b"".join(parts), f"multipart/form-data; boundary={boundary}")
        sub = res.get("subfolder") or ""
        return f"{sub}/{res['name']}" if sub else res["name"]

    async def queue_prompt(self, graph: dict, extra: dict | None = None) -> dict:
        payload = {"prompt": graph, "client_id": self.client_id}
        if extra:
            payload["extra_data"] = extra
        return await self.post_json("/prompt", payload)

    async def queue(self) -> dict:
        return await self.get("/queue")

    async def history(self, prompt_id: str) -> dict:
        return (await self.get(f"/history/{urllib.parse.quote(prompt_id)}")) or {}

    async def interrupt(self) -> None:
        await self.post_json("/interrupt", {})

    async def delete_from_queue(self, prompt_id: str) -> None:
        await self.post_json("/queue", {"delete": [prompt_id]})

    def view_url(self, filename: str, subfolder: str = "", type_: str = "output") -> str:
        qs = urllib.parse.urlencode({"filename": filename, "subfolder": subfolder, "type": type_})
        return f"{self.base}/view?{qs}"

    async def view(self, filename: str, subfolder: str = "", type_: str = "output") -> bytes:
        qs = urllib.parse.urlencode({"filename": filename, "subfolder": subfolder, "type": type_})
        return await self._call("GET", f"/view?{qs}", raw=True)
