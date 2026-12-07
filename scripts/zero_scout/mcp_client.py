"""Fixed local stdio MCP client for the review server."""
from __future__ import annotations

import asyncio
import sys
from typing import Any

from .manifest import ROOT

ALLOWED = frozenset({"validate_local_record", "cvss_score", "prepare_review_report"})


async def _call(tool: str, arguments: dict[str, Any]) -> dict:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    config = StdioServerParameters(
        command=sys.executable, args=["-P", "-m", "zero_scout.mcp_server"],
        env={"PYTHONPATH": str(ROOT / "scripts")}, cwd=str(ROOT),
    )
    async with stdio_client(config) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            discovered = await session.list_tools()
            if {entry.name for entry in discovered.tools} != ALLOWED:
                raise ValueError("unexpected local MCP capability set")
            result = await session.call_tool(tool, arguments)
            return {"ok": not result.isError,
                    "content": [item.model_dump(mode="json") for item in result.content]}


def call_local_review(tool: str, arguments: dict[str, Any]) -> dict:
    if tool not in ALLOWED or not isinstance(arguments, dict):
        raise ValueError("unsupported local tool or invalid arguments")
    try:
        return asyncio.run(asyncio.wait_for(_call(tool, arguments), timeout=30))
    except TimeoutError as exc:
        raise ValueError("local MCP request timed out") from exc
