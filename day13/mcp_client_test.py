"""Chapter 5: a tiny MCP client. It starts mcp_server.py, lists its tools and calls one.
No model is involved: this shows the protocol on its own.  Run:  python mcp_client_test.py
"""
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    server = StdioServerParameters(command=sys.executable, args=["mcp_server.py"])
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Tools the server offers:")
            for tool in tools.tools:
                print(f"  {tool.name}: {tool.description}")
            result = await session.call_tool("get_recent_transactions", {"limit": 2})
            print("\nResult of get_recent_transactions(limit=2):")
            print(" ", result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
