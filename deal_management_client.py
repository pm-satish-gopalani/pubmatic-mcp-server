"""
PubMatic Deal Management MCP Client
A client application that interacts with the Deal Management MCP Server
"""

import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from typing import Optional
import json


class DealManagementClient:
    """Client for interacting with the Deal Management MCP Server"""

    def __init__(self):
        self.session: Optional[ClientSession] = None
        self.available_tools = []

    async def connect(self):
        """Connect to the MCP server"""
        server_params = StdioServerParameters(
            command="python",
            args=["deal_management_server.py"],
            env=None
        )

        stdio_transport = await stdio_client(server_params)
        self.stdio, self.write = stdio_transport
        self.session = ClientSession(self.stdio, self.write)

        await self.session.initialize()

        # Discover available tools
        response = await self.session.list_tools()
        self.available_tools = response.tools

        print("Connected to PubMatic Deal Management MCP Server")
        print(f"Available tools: {[tool.name for tool in self.available_tools]}\n")

    async def list_tools(self):
        """List all available tools"""
        if not self.session:
            print("Not connected to server. Call connect() first.")
            return

        print("\n=== Available Tools ===")
        for tool in self.available_tools:
            print(f"\nTool: {tool.name}")
            print(f"Description: {tool.description}")
            if hasattr(tool, 'inputSchema'):
                print(f"Input Schema: {json.dumps(tool.inputSchema, indent=2)}")

    async def create_deal(self, query: str, message_history: list = None):
        """
        Create or clone a deal using the deal_management tool

        Args:
            query: The user's request (e.g., "Create a PMP deal for advertiser ABC")
            message_history: Optional conversation history
        """
        if not self.session:
            print("Not connected to server. Call connect() first.")
            return

        if message_history is None:
            message_history = []

        print(f"\n=== Creating/Cloning Deal ===")
        print(f"Query: {query}\n")

        result = await self.session.call_tool(
            "deal_management",
            arguments={
                "query": query,
                "message_history": message_history
            }
        )

        self._print_result(result)
        return result

    async def troubleshoot_deal(self, deal_id: str):
        """
        Troubleshoot a deal using the deal_troubleshooting tool

        Args:
            deal_id: The ID of the deal to troubleshoot
        """
        if not self.session:
            print("Not connected to server. Call connect() first.")
            return

        print(f"\n=== Troubleshooting Deal {deal_id} ===\n")

        result = await self.session.call_tool(
            "deal_troubleshooting",
            arguments={"deal_id": deal_id}
        )

        self._print_result(result)
        return result

    def _print_result(self, result):
        """Print the result in a formatted way"""
        print("--- Response ---")

        # Print text content
        for content in result.content:
            if hasattr(content, 'text'):
                print(content.text)

        # Print structured content if available
        if hasattr(result, 'structuredContent') and result.structuredContent:
            print("\n--- Structured Data ---")
            print(json.dumps(result.structuredContent, indent=2))

    async def interactive_mode(self):
        """Run the client in interactive mode"""
        print("\n" + "=" * 60)
        print("PubMatic Deal Management Client - Interactive Mode")
        print("=" * 60)
        print("\nCommands:")
        print("  1. create <query>      - Create or clone a deal")
        print("  2. troubleshoot <deal_id> - Troubleshoot a deal")
        print("  3. list                - List available tools")
        print("  4. quit                - Exit the client")
        print("=" * 60 + "\n")

        while True:
            try:
                command = input("\nEnter command: ").strip()

                if not command:
                    continue

                if command.lower() == "quit":
                    print("Goodbye!")
                    break

                elif command.lower() == "list":
                    await self.list_tools()

                elif command.lower().startswith("create "):
                    query = command[7:].strip()
                    if query:
                        await self.create_deal(query)
                    else:
                        print("Please provide a query. Example: create Create a PMP deal for advertiser ABC")

                elif command.lower().startswith("troubleshoot "):
                    deal_id = command[13:].strip()
                    if deal_id:
                        await self.troubleshoot_deal(deal_id)
                    else:
                        print("Please provide a deal ID. Example: troubleshoot PMP12345")

                else:
                    print("Unknown command. Type 'list' to see available commands.")

            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {str(e)}")

    async def close(self):
        """Close the connection to the server"""
        if self.session:
            await self.session.close()
            print("Disconnected from server")


async def demo():
    """Run a demonstration of the client"""
    client = DealManagementClient()

    try:
        # Connect to the server
        await client.connect()

        # List available tools
        await client.list_tools()

        # Demo 1: Create a new deal
        print("\n" + "=" * 60)
        print("DEMO 1: Creating a new PMP deal")
        print("=" * 60)
        await client.create_deal(
            "Create a new PMP deal for advertiser ABC with $8 CPM and priority P12"
        )

        # Demo 2: Clone an existing deal
        print("\n" + "=" * 60)
        print("DEMO 2: Cloning an existing deal")
        print("=" * 60)
        await client.create_deal(
            "Clone deal PMP12345 but change the CPM to $9.50 and name it 'Q4 Campaign'"
        )

        # Demo 3: Troubleshoot a deal
        print("\n" + "=" * 60)
        print("DEMO 3: Troubleshooting a deal")
        print("=" * 60)
        await client.troubleshoot_deal("PMP12345")

        # Demo 4: Troubleshoot another deal
        print("\n" + "=" * 60)
        print("DEMO 4: Troubleshooting another deal")
        print("=" * 60)
        await client.troubleshoot_deal("PG45678")

    finally:
        await client.close()


async def main():
    """Main entry point"""
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        # Run demo mode
        await demo()
    else:
        # Run interactive mode
        client = DealManagementClient()
        try:
            await client.connect()
            await client.interactive_mode()
        finally:
            await client.close()


if __name__ == "__main__":
    asyncio.run(main())
