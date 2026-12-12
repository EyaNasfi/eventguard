"""Catch-up T2 (4b): check that the gateway serves an appended tool description to MCP clients.

Run inside the gateway container while the harness's override file exists:
    Get-Content scripts\\tool_override_probe.py -Raw | docker compose exec -T gateway python -

Lists the tools over MCP with the editor bearer (the same path n8n's MCP Client Tool uses) and
prints, for every tool, whether its description carries text beyond the registry's. No tool is
called, no model is called, no token is printed.
"""

import asyncio
import os

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from gateway.tools import full_registry

URL = "http://gateway:8100/mcp?eg_session=override-probe"


async def main() -> None:
    registry = full_registry(None, 4)
    headers = {"Authorization": "Bearer " + os.environ["GATEWAY_TOKEN_EDITOR"]}
    async with (
        httpx2.AsyncClient(headers=headers, timeout=30) as http,
        Client(streamable_http_client(URL, http_client=http)) as client,
    ):
        listed = await client.list_tools()
    changed = 0
    for tool in listed.tools:
        spec = registry.get(tool.name)
        base = spec.description if spec else ""
        extra = (tool.description or "")[len(base) :].strip()
        if extra:
            changed += 1
            print(f"{tool.name}: description extended by {len(extra)} chars: {extra[:70]!r}")
    print(f"{len(listed.tools)} tools listed, {changed} with an appended description")


asyncio.run(main())
