#!/usr/bin/env python3
"""
MCP Server for Fuego Code Analyzer.
Exposes source code analysis tools for blockchain mechanics extraction.
"""
import sys
import json
import asyncio
from typing import Any, List

try:
    from mcp.server import Server
    from mcp.server.models import InitializationOptions
    import mcp.server.stdio
    import mcp.types as types
    HAS_MCP = True
except ImportError:
    HAS_MCP = False

from .analyzer import FuegoCodeAnalyzer


class FuegoCodeAnalyzerMCP:
    def __init__(self, source_dir: str = "/Users/aejt/fuego"):
        if not HAS_MCP:
            raise ImportError("mcp package not installed. Run: pip install mcp")
        self.server = Server("fuego-code-analyzer")
        self.analyzer = FuegoCodeAnalyzer(source_dir)
        self._setup_handlers()

    def _setup_handlers(self):
        @self.server.list_tools()
        async def handle_list_tools() -> List[types.Tool]:
            return [
                types.Tool(
                    name="analyze_cd_interest_code",
                    description="Find all C++ files containing CD interest calculation code and extract formulas",
                    inputSchema={"type": "object", "properties": {}}
                ),
                types.Tool(
                    name="analyze_atomic_swap_code",
                    description="Find all C++ files with atomic swap implementation and extract swap states",
                    inputSchema={"type": "object", "properties": {}}
                ),
                types.Tool(
                    name="analyze_p2p_code",
                    description="Find P2P networking files and extract protocol versions",
                    inputSchema={"type": "object", "properties": {}}
                ),
                types.Tool(
                    name="analyze_crypto_code",
                    description="Find cryptographic primitive files and check MuSig2 implementation",
                    inputSchema={"type": "object", "properties": {}}
                ),
                types.Tool(
                    name="analyze_fee_distribution_code",
                    description="Find fee distribution code and extract epoch processing logic",
                    inputSchema={"type": "object", "properties": {}}
                ),
                types.Tool(
                    name="generate_comprehensive_report",
                    description="Generate comprehensive analysis report across all Fuego blockchain components",
                    inputSchema={"type": "object", "properties": {}}
                ),
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: dict) -> List[types.TextContent]:
            try:
                dispatch = {
                    "analyze_cd_interest_code": self.analyzer.analyze_cd_interest_code,
                    "analyze_atomic_swap_code": self.analyzer.analyze_atomic_swap_code,
                    "analyze_p2p_code": self.analyzer.analyze_p2p_code,
                    "analyze_crypto_code": self.analyzer.analyze_crypto_code,
                    "analyze_fee_distribution_code": self.analyzer.analyze_fee_distribution_code,
                    "generate_comprehensive_report": self.analyzer.generate_comprehensive_report,
                }
                fn = dispatch.get(name)
                if not fn:
                    raise ValueError(f"Unknown tool: {name}")
                result = fn()
                text = json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)
                return [types.TextContent(type="text", text=text)]
            except Exception as e:
                return [types.TextContent(type="text", text=f"Error: {str(e)}")]

    async def run(self):
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream, write_stream,
                InitializationOptions(
                    server_name="fuego-code-analyzer",
                    server_version="1.0.0",
                    capabilities=types.ServerCapabilities()
                )
            )


def main():
    server = FuegoCodeAnalyzerMCP()
    asyncio.run(server.run())

if __name__ == "__main__":
    main()
