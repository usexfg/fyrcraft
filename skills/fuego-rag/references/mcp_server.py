#!/usr/bin/env python3
"""
MCP Server for Fuego RAG System.
Exposes document indexing, keyword search, and context retrieval tools.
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

from .rag import FuegoRAGSystem


class FuegoRAGMCP:
    def __init__(self, project_root: str = "/Users/aejt/fuego"):
        if not HAS_MCP:
            raise ImportError("mcp package not installed. Run: pip install mcp")
        self.server = Server("fuego-rag")
        self.rag = FuegoRAGSystem(project_root)
        self._setup_handlers()

    def _setup_handlers(self):
        @self.server.list_tools()
        async def handle_list_tools() -> List[types.Tool]:
            return [
                types.Tool(
                    name="build_index",
                    description="Discover documents, read them, and build the searchable chunk index",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of documents to index (default: 50)"
                            }
                        }
                    }
                ),
                types.Tool(
                    name="search",
                    description="Search indexed chunks by keyword relevance to a query",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Search query"},
                            "top_k": {"type": "integer", "description": "Number of results (default: 5)"}
                        },
                        "required": ["query"]
                    }
                ),
                types.Tool(
                    name="generate_context",
                    description="Search and return an LLM-ready context prompt with source references",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Query to search and build context for"},
                            "top_k": {"type": "integer", "description": "Number of chunks (default: 5)"}
                        },
                        "required": ["query"]
                    }
                ),
                types.Tool(
                    name="get_index_stats",
                    description="Get statistics about the current RAG index",
                    inputSchema={"type": "object", "properties": {}}
                ),
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: dict) -> List[types.TextContent]:
            try:
                result = self._dispatch(name, arguments)
                if isinstance(result, str):
                    text = result
                else:
                    text = json.dumps(result, indent=2)
                return [types.TextContent(type="text", text=text)]
            except Exception as e:
                return [types.TextContent(type="text", text=f"Error: {str(e)}")]

    def _dispatch(self, name: str, args: dict) -> Any:
        if name == "build_index":
            result = self.rag.build_index(limit=args.get("limit", 50))
            return {"status": "ok", "documents": result["documents"], "chunks": result["chunks"]}

        elif name == "search":
            chunks = self.rag.search_chunks(args["query"], args.get("top_k", 5))
            return {
                "query": args["query"],
                "results": [
                    {"path": c["path"], "type": c["type"], "preview": c["content"][:300]}
                    for c in chunks
                ],
                "count": len(chunks)
            }

        elif name == "generate_context":
            chunks = self.rag.search_chunks(args["query"], args.get("top_k", 5))
            prompt = self.rag.generate_response(args["query"], chunks)
            return {"query": args["query"], "context_prompt": prompt}

        elif name == "get_index_stats":
            return {
                "documents_indexed": len(self.rag.documents),
                "chunks_indexed": len(self.rag.chunks)
            }

        raise ValueError(f"Unknown tool: {name}")

    async def run(self):
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream, write_stream,
                InitializationOptions(
                    server_name="fuego-rag",
                    server_version="1.0.0",
                    capabilities=types.ServerCapabilities()
                )
            )


def main():
    server = FuegoRAGMCP()
    asyncio.run(server.run())

if __name__ == "__main__":
    main()
