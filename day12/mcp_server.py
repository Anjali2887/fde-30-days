"""Chapter 5: the same bank tools, offered through MCP (Model Context Protocol).
Any MCP client can now discover and call them, without knowing this code.
Setup:  python -m pip install "mcp>=2,<3"     Self-test:  python mcp_client_test.py
"""
from mcp.server.mcpserver import MCPServer

from bank_tools import NoArgs, RecentTransactionsArgs, REGISTRY

mcp = MCPServer("example-bank")
CUSTOMER_ID = "C1001"  # in a real server this comes from the authenticated session


@mcp.tool()
def get_balance() -> dict:
    """Get the current account balance of the logged-in customer."""
    return REGISTRY["get_balance"][0](CUSTOMER_ID, NoArgs())


@mcp.tool()
def get_recent_transactions(limit: int = 3) -> dict:
    """List the logged-in customer's most recent transactions (1 to 5)."""
    return REGISTRY["get_recent_transactions"][0](CUSTOMER_ID, RecentTransactionsArgs(limit=limit))


if __name__ == "__main__":
    mcp.run()  # talks to the client over stdin/stdout
