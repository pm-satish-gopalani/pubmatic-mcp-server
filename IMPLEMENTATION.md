# PubMatic Deal Management MCP Server Implementation

This directory contains a working implementation of the PubMatic Deal Management MCP Server using the FastMCP Python library.

## Overview

This implementation provides two main tools:

1. **deal_management** - Create and clone programmatic advertising deals (PMP, PG, Preferred, Auction Packages)
2. **deal_troubleshooting** - Diagnose and resolve deal performance issues

## Architecture

```
┌─────────────────────────────────────┐
│  deal_management_client.py          │
│  (MCP Client)                       │
│  - Interactive CLI                  │
│  - Demo Mode                        │
│  - Programmatic API                 │
└──────────────┬──────────────────────┘
               │
               │ MCP Protocol (stdio)
               │
┌──────────────▼──────────────────────┐
│  deal_management_server.py          │
│  (FastMCP Server)                   │
│                                     │
│  Tools:                             │
│  - deal_management()                │
│  - deal_troubleshooting()           │
│                                     │
│  Resources:                         │
│  - server_info()                    │
└─────────────────────────────────────┘
```

## Files

- **deal_management_server.py** - FastMCP server implementation with deal management tools
- **deal_management_client.py** - Client application that consumes the MCP server
- **requirements.txt** - Python dependencies
- **IMPLEMENTATION.md** - This file

## Installation

### Prerequisites

- Python 3.8 or higher
- pip

### Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Running the Server Standalone

The server can be run standalone (it will wait for stdio input):

```bash
python deal_management_server.py
```

### Running the Client (Interactive Mode)

The client automatically starts the server and connects to it:

```bash
python deal_management_client.py
```

This launches an interactive CLI where you can:

- List available tools
- Create new deals
- Clone existing deals
- Troubleshoot deals

#### Interactive Commands

```
list                          - List available tools
create <query>               - Create or clone a deal
troubleshoot <deal_id>       - Troubleshoot a deal
quit                         - Exit the client
```

#### Interactive Examples

```bash
# List tools
list

# Create a new PMP deal
create Create a new PMP deal for advertiser ABC with $8 CPM and priority P12

# Clone a deal
create Clone deal PMP12345 but change the CPM to $9.50

# Troubleshoot a deal
troubleshoot PMP12345

# Exit
quit
```

### Running the Demo

Run a pre-configured demonstration:

```bash
python deal_management_client.py --demo
```

The demo will:
1. Connect to the server
2. List available tools
3. Create a new PMP deal
4. Clone an existing deal
5. Troubleshoot two different deals

## API Reference

### deal_management Tool

**Purpose**: Create or clone programmatic advertising deals

**Parameters**:
- `query` (string): Current input from the user describing the deal operation
- `message_history` (array): Conversation history for context

**Example Queries**:

```python
# Create a new PMP deal
await client.create_deal(
    "Create a new PMP deal for advertiser ABC with $8 CPM and priority P12"
)

# Clone a deal with modifications
await client.create_deal(
    "Clone deal PMP12345 but change the CPM to $9.50 and name it 'Q4 Campaign'"
)

# Create a Programmatic Guaranteed deal
await client.create_deal(
    "Create a new PG deal for advertiser XYZ with $10 CPM, priority P6, 1M guaranteed impressions"
)
```

**Response Format**:

```json
{
  "content": [
    {
      "type": "text",
      "text": "Deal created successfully..."
    }
  ],
  "structuredContent": {
    "deal_info": {
      "id": "PMP1000",
      "name": "ABC Campaign",
      "advertiser": "ABC",
      "deal_type": "PMP",
      "cpm": 8.00,
      "priority": "P12",
      "status": "created"
    }
  }
}
```

### deal_troubleshooting Tool

**Purpose**: Diagnose and resolve deal performance issues

**Parameters**:
- `deal_id` (string): ID of the deal to troubleshoot

**Example Usage**:

```python
# Troubleshoot a deal
await client.troubleshoot_deal("PMP12345")
```

**Response Format**:

```json
{
  "content": [
    {
      "type": "text",
      "text": "Deal analysis completed..."
    }
  ],
  "structuredContent": {
    "deal_info": {
      "id": "PMP12345",
      "name": "Premium Video Q3 Campaign",
      "advertiser": "Example Brand",
      "deal_type": "PMP"
    },
    "performance_summary": {
      "status": "underperforming",
      "primary_issues": ["Low fill rate (45% vs. target 70%)"],
      "health_score": 65
    },
    "root_causes": [
      {
        "issue": "Targeting constraints too narrow",
        "evidence": "Geographic targeting limited..."
      }
    ],
    "recommendations": [
      {
        "action": "Expand geographic targeting..."
      }
    ]
  }
}
```

## Pre-loaded Sample Data

The server comes with pre-loaded sample deals for testing:

### PMP12345
- **Name**: Premium Video Q3 Campaign
- **Advertiser**: Example Brand
- **Type**: PMP
- **CPM**: $8.50
- **Status**: Underperforming (45% fill rate vs 70% target)

### PG45678
- **Name**: Guaranteed Mobile Campaign
- **Advertiser**: Brand XYZ
- **Type**: PG (Programmatic Guaranteed)
- **CPM**: $10.00
- **Status**: Healthy (85% fill rate)

## Programmatic Usage

You can also use the client programmatically in your own Python code:

```python
import asyncio
from deal_management_client import DealManagementClient

async def main():
    client = DealManagementClient()

    try:
        # Connect to server
        await client.connect()

        # Create a deal
        result = await client.create_deal(
            "Create a new PMP deal for advertiser ABC with $8 CPM and priority P12"
        )

        # Troubleshoot a deal
        result = await client.troubleshoot_deal("PMP12345")

    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())
```

## Deal Types and Requirements

### PMP (Private Marketplace)
- **Pricing**: First Price, Second Price, or Fixed Price
- **Priority**: P11-P15
- **Example**: Private auction with select buyers

### PG (Programmatic Guaranteed)
- **Pricing**: Fixed Price only
- **Priority**: P5-P7
- **Additional Requirements**: Pacing, guaranteed impressions
- **Example**: Guaranteed delivery campaign

### Preferred
- **Pricing**: Fixed Price only
- **Priority**: P8-P10
- **Example**: Priority access without guaranteed delivery

### Auction Packages
- **Pricing**: Variable based on auction dynamics
- **Priority**: Configurable
- **Example**: Bundled inventory packages

## Troubleshooting

### Common Issues

1. **Module not found errors**
   ```bash
   pip install -r requirements.txt
   ```

2. **Server not starting**
   - Ensure no other instance is running
   - Check Python version (3.8+)

3. **Connection errors**
   - The client automatically starts the server
   - Ensure deal_management_server.py is in the same directory

## Development

### Adding New Tools

To add a new tool to the server:

```python
@mcp.tool()
def your_new_tool(param1: str, param2: int) -> Dict[str, Any]:
    """
    Your tool description

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Dictionary with response content
    """
    # Your implementation
    return {
        "content": [{"type": "text", "text": "Result"}],
        "structuredContent": {"data": "value"}
    }
```

### Adding New Resources

To add a new resource:

```python
@mcp.resource("resource://your-resource")
def your_resource() -> str:
    """Provides information about something"""
    return "Resource content"
```

## Testing

### Running Tests Manually

Test the deal creation:
```bash
python deal_management_client.py
> create Create a new PMP deal for advertiser TEST with $10 CPM and priority P12
```

Test deal troubleshooting:
```bash
python deal_management_client.py
> troubleshoot PMP12345
```

### Demo Mode

The quickest way to test all functionality:
```bash
python deal_management_client.py --demo
```

## Architecture Details

### Communication Flow

1. **Client Start**: Client process starts and launches server as subprocess
2. **Server Start**: Server initializes FastMCP and registers tools
3. **Connection**: Client connects to server via stdio transport
4. **Tool Discovery**: Client queries available tools
5. **Tool Execution**: Client calls tools with parameters
6. **Response**: Server processes and returns structured results

### Data Flow

```
User Input → Client → MCP Protocol → Server → Tool Handler → Response
     ↑                                                           │
     └───────────────────── Formatted Output ←──────────────────┘
```

## Integration with AI Assistants

This server can be integrated with AI assistants like Claude Desktop or ChatGPT Desktop by configuring them to use the MCP server:

### Claude Desktop Configuration

Add to your Claude Desktop config:

```json
{
  "mcpServers": {
    "pubmatic-deals": {
      "command": "python",
      "args": ["/path/to/deal_management_server.py"]
    }
  }
}
```

### Direct API Integration

You can also build custom applications that directly call the server using the MCP protocol.

## Future Enhancements

Possible improvements:
- Add authentication and API key validation
- Implement persistent database storage
- Add more deal types and configurations
- Enhance natural language understanding
- Add real-time performance monitoring
- Implement webhook notifications
- Add batch operations support

## License

See main repository LICENSE file.

## Support

For questions or issues, please refer to the main repository documentation or contact your PubMatic representative.
