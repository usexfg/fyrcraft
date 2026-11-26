#!/usr/bin/env python3
"""
MCP Server for Fuego Codebase Mapper.
Exposes file search, function search, stats, file tree, and dependency tools.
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

from .mapper import CodebaseMapper


class FuegoCodebaseMapperMCP:
    def __init__(self, root_path: str = "/Users/aejt/fuego"):
        if not HAS_MCP:
            raise ImportError("mcp package not installed. Run: pip install mcp")
        self.server = Server("fuego-codebase-mapper")
        self.mapper = CodebaseMapper(root_path)
        self._setup_handlers()

    def _setup_handlers(self):
        @self.server.list_tools()
        async def handle_list_tools() -> List[types.Tool]:
            return [
                types.Tool(
                    name="scan_codebase",
                    description="Scan the Fuego codebase and index all files, functions, and classes into the database",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "force_rescan": {
                                "type": "boolean",
                                "description": "Force rescan even if files haven't changed",
                                "default": False
                            }
                        }
                    }
                ),
                types.Tool(
                    name="get_codebase_stats",
                    description="Get statistics about the codebase: file counts, line counts, language distribution",
                    inputSchema={"type": "object", "properties": {}}
                ),
                types.Tool(
                    name="search_files",
                    description="Search for files in the codebase by name or path pattern",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Search query (filename or path pattern)"},
                            "limit": {"type": "integer", "description": "Maximum results (default: 20)"}
                        },
                        "required": ["query"]
                    }
                ),
                types.Tool(
                    name="search_functions",
                    description="Search for functions in the codebase by name",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "description": "Function name to search for"},
                            "limit": {"type": "integer", "description": "Maximum results (default: 20)"}
                        },
                        "required": ["name"]
                    }
                ),
                types.Tool(
                    name="get_file_tree",
                    description="Get hierarchical file tree of the codebase directory structure",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "depth": {"type": "integer", "description": "Maximum depth to traverse (default: 3)"}
                        }
                    }
                ),
                types.Tool(
                    name="find_files_by_type",
                    description="Find all files of a specific type/extension in the codebase",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "file_type": {
                                "type": "string",
                                "description": "File extension filter (e.g. .cpp, .go, .py, .h)"
                            },
                            "limit": {"type": "integer", "description": "Maximum results (default: 20)"}
                        },
                        "required": ["file_type"]
                    }
                ),
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: dict) -> List[types.TextContent]:
            try:
                result = self._dispatch(name, arguments)
                if isinstance(result, (dict, list)):
                    text = json.dumps(result, indent=2)
                elif isinstance(result, str):
                    text = result
                else:
                    text = str(result)
                return [types.TextContent(type="text", text=text)]
            except Exception as e:
                return [types.TextContent(type="text", text=f"Error: {str(e)}")]

    def _dispatch(self, name: str, args: dict) -> Any:
        if name == "scan_codebase":
            force = args.get("force_rescan", False)
            if force or self.mapper.get_stats()["total_files"] == 0:
                self.mapper.scan_codebase()
                return {"status": "ok", "message": "Codebase scan complete."}
            return {"status": "ok", "message": "Codebase already scanned. Use force_rescan=true to rescan."}

        elif name == "get_codebase_stats":
            stats = self.mapper.get_stats()
            return {
                "total_files": stats["total_files"],
                "total_lines": stats["total_lines"],
                "total_functions": stats["total_functions"],
                "languages": stats["files_by_language"]
            }

        elif name == "search_files":
            results = self.mapper.search_files(args["query"], args.get("limit", 20))
            return {"results": results, "count": len(results)}

        elif name == "search_functions":
            results = self.mapper.search_functions(args["name"], args.get("limit", 20))
            return {"results": results, "count": len(results)}

        elif name == "get_file_tree":
            depth = args.get("depth", 3)
            return {"tree": self.mapper.get_file_tree(depth)}

        elif name == "find_files_by_type":
            self.mapper.cursor.execute(
                "SELECT path, lines, language FROM files WHERE file_type = ? ORDER BY path LIMIT ?",
                (args["file_type"], args.get("limit", 20))
            )
            results = [{"path": r[0], "lines": r[1], "language": r[2]} for r in self.mapper.cursor.fetchall()]
            return {"results": results, "count": len(results)}

        raise ValueError(f"Unknown tool: {name}")

    async def run(self):
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream, write_stream,
                InitializationOptions(
                    server_name="fuego-codebase-mapper",
                    server_version="1.0.0",
                    capabilities=types.ServerCapabilities()
                )
            )


def main():
    server = FuegoCodebaseMapperMCP()
    asyncio.run(server.run())

if __name__ == "__main__":
    main()
