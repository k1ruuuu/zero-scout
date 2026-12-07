"""Optional stdio MCP endpoint for local records; no remote or shell tools."""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .local_tools import calculate_cvss, prepare_report, validate_record

mcp = FastMCP("zero-scout-review")

@mcp.tool()
def validate_local_record(kind: str, record: dict) -> dict:
    """Validate supplied finding, validation or evidence metadata; no file access."""
    return validate_record(kind, record)

@mcp.tool()
def cvss_score(vector: str) -> dict:
    """Calculate CVSS 3.1 or 4.0 from an explicitly supplied vector."""
    return calculate_cvss(vector)

@mcp.tool()
def prepare_review_report(bundle: dict) -> dict:
    """Assemble a review draft from supplied records; never submit or attach files."""
    return prepare_report(bundle)

if __name__ == "__main__":
    mcp.run(transport="stdio")
