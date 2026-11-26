#!/usr/bin/env python3
"""
MCP Server for Fuego Blockchain Specialist.
Exposes CD interest, atomic swap, fee distribution, P2P, and crypto analysis tools.
"""
import sys
import json
import asyncio
from typing import Any, Dict, List

try:
    from mcp.server import Server
    from mcp.server.models import InitializationOptions
    import mcp.server.stdio
    import mcp.types as types
    HAS_MCP = True
except ImportError:
    HAS_MCP = False

from .calculator import CDInterestCalculator
from .swaps import AtomicSwapAnalyzer
from .p2p import P2PConsensusAnalyzer
from .crypto import CryptographicPrimitives
from .fees import FeeDistributionAnalyzer


class FuegoBlockchainSpecialistMCP:
    def __init__(self):
        if not HAS_MCP:
            raise ImportError("mcp package not installed. Run: pip install mcp")
        self.server = Server("fuego-blockchain-specialist")
        self.cd_calc = CDInterestCalculator()
        self.swap_analyzer = AtomicSwapAnalyzer()
        self.p2p_analyzer = P2PConsensusAnalyzer()
        self.crypto_analyzer = CryptographicPrimitives()
        self.fee_analyzer = FeeDistributionAnalyzer()
        self._setup_handlers()

    def _setup_handlers(self):
        @self.server.list_tools()
        async def handle_list_tools() -> List[types.Tool]:
            return [
                types.Tool(
                    name="calculate_cd_interest",
                    description="Calculate CD interest accumulated over a range of epochs given epoch fee rates",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "amount": {"type": "integer", "description": "CD amount in atomic units"},
                            "creation_height": {"type": "integer", "description": "Block height when CD was created"},
                            "current_height": {"type": "integer", "description": "Current block height"},
                            "epoch_fee_rates": {"type": "array", "items": {"type": "integer"}, "description": "List of epoch fee rates"}
                        },
                        "required": ["amount", "creation_height", "current_height", "epoch_fee_rates"]
                    }
                ),
                types.Tool(
                    name="estimate_apy",
                    description="Estimate Annual Percentage Yield based on current epoch swap fees and total CD locked",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "current_epoch_fee": {"type": "integer", "description": "Swap fees in current epoch (atomic units)"},
                            "total_cd_locked": {"type": "integer", "description": "Total XFG locked in CDs (atomic units)"}
                        },
                        "required": ["current_epoch_fee", "total_cd_locked"]
                    }
                ),
                types.Tool(
                    name="calculate_epoch_fee_rate",
                    description="Calculate the epoch fee rate from swap fees and total CD locked",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "epoch_swap_fees": {"type": "integer", "description": "Total swap fees in epoch (atomic units)"},
                            "total_cd_locked": {"type": "integer", "description": "Total XFG locked in CDs (atomic units)"}
                        },
                        "required": ["epoch_swap_fees", "total_cd_locked"]
                    }
                ),
                types.Tool(
                    name="analyze_swap_fee",
                    description="Calculate swap fee and net amount for an XFG atomic swap",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "xfg_amount": {"type": "integer", "description": "XFG amount in atomic units"}
                        },
                        "required": ["xfg_amount"]
                    }
                ),
                types.Tool(
                    name="validate_swap_state_transition",
                    description="Validate atomic swap state machine transition",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "current_state": {"type": "integer", "description": "Current state ID (10-16)"},
                            "target_state": {"type": "integer", "description": "Target state ID (10-16)"}
                        },
                        "required": ["current_state", "target_state"]
                    }
                ),
                types.Tool(
                    name="get_swap_state_name",
                    description="Get human-readable name for a swap state ID",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "state_id": {"type": "integer", "description": "State ID (10-16)"}
                        },
                        "required": ["state_id"]
                    }
                ),
                types.Tool(
                    name="analyze_peer_connections",
                    description="Analyze P2P network health from peer count",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "peer_count": {"type": "integer", "description": "Number of connected peers"},
                            "target_count": {"type": "integer", "description": "Target connections (default: 8)"}
                        },
                        "required": ["peer_count"]
                    }
                ),
                types.Tool(
                    name="analyze_epoch_distribution",
                    description="Analyze how epoch swap fees are distributed between CD holders and treasury",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "epoch_swap_fees": {"type": "integer", "description": "Total swap fees in epoch (atomic units)"},
                            "total_cd_locked": {"type": "integer", "description": "Total XFG locked in CDs (atomic units)"}
                        },
                        "required": ["epoch_swap_fees", "total_cd_locked"]
                    }
                ),
                types.Tool(
                    name="analyze_adaptor_signature",
                    description="Analyze adaptor signature protocol used in atomic swaps",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "protocol": {"type": "string", "description": "Protocol name (default: COMIT)"}
                        }
                    }
                ),
                types.Tool(
                    name="list_crypto_primitives",
                    description="List all cryptographic primitives used in Fuego",
                    inputSchema={"type": "object", "properties": {}}
                ),
                types.Tool(
                    name="analyze_cd_scenario",
                    description="Run a complete CD interest scenario analysis with APY estimation",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "amount": {"type": "integer", "description": "CD amount in atomic units"},
                            "creation_height": {"type": "integer", "description": "Block height when CD was created"},
                            "current_height": {"type": "integer", "description": "Current block height"},
                            "epoch_fee_rates": {"type": "array", "items": {"type": "integer"}, "description": "List of epoch fee rates"}
                        },
                        "required": ["amount", "creation_height", "current_height", "epoch_fee_rates"]
                    }
                )
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: dict) -> List[types.TextContent]:
            try:
                result = self._dispatch(name, arguments)
                text = json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)
                return [types.TextContent(type="text", text=text)]
            except Exception as e:
                return [types.TextContent(type="text", text=f"Error: {str(e)}")]

    def _dispatch(self, name: str, args: dict) -> Any:
        if name == "calculate_cd_interest":
            return self.cd_calc.calculate_cd_interest(
                args["amount"], args["creation_height"], args["current_height"], args["epoch_fee_rates"]
            )
        elif name == "estimate_apy":
            return self.cd_calc.estimate_apy(args["current_epoch_fee"], args["total_cd_locked"])
        elif name == "calculate_epoch_fee_rate":
            return self.cd_calc.calculate_epoch_fee_rate(args["epoch_swap_fees"], args["total_cd_locked"])
        elif name == "analyze_swap_fee":
            fee, net = self.swap_analyzer.analyze_swap_fee(args["xfg_amount"])
            return {"fee_amount": fee, "net_amount": net}
        elif name == "validate_swap_state_transition":
            return self.swap_analyzer.analyze_swap_state_transition(args["current_state"], args["target_state"])
        elif name == "get_swap_state_name":
            return self.swap_analyzer.get_state_name(args["state_id"])
        elif name == "analyze_peer_connections":
            return self.p2p_analyzer.analyze_peer_connections(args["peer_count"], args.get("target_count", 8))
        elif name == "analyze_epoch_distribution":
            return self.fee_analyzer.analyze_epoch_distribution(args["epoch_swap_fees"], args["total_cd_locked"])
        elif name == "analyze_adaptor_signature":
            return self.crypto_analyzer.analyze_adaptor_signature(args.get("protocol", "COMIT"))
        elif name == "list_crypto_primitives":
            return self.crypto_analyzer.list_primitives()
        elif name == "analyze_cd_scenario":
            interest = self.cd_calc.calculate_cd_interest(
                args["amount"], args["creation_height"], args["current_height"], args["epoch_fee_rates"]
            )
            epochs = len(args["epoch_fee_rates"])
            return {
                "cd_amount": args["amount"],
                "creation_height": args["creation_height"],
                "current_height": args["current_height"],
                "epochs_elapsed": epochs,
                "accumulated_interest": interest,
                "total_value": args["amount"] + interest,
            }
        raise ValueError(f"Unknown tool: {name}")

    async def run(self):
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream, write_stream,
                InitializationOptions(
                    server_name="fuego-blockchain-specialist",
                    server_version="1.0.0",
                    capabilities=types.ServerCapabilities()
                )
            )


def main():
    server = FuegoBlockchainSpecialistMCP()
    asyncio.run(server.run())

if __name__ == "__main__":
    main()
