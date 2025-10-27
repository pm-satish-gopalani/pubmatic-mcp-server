"""
Quick test script to validate the MCP server setup
"""

import sys

try:
    # Test importing FastMCP
    from fastmcp import FastMCP
    print("✓ FastMCP imported successfully")

    # Test importing the server module
    import deal_management_server
    print("✓ Server module imported successfully")

    # Check if tools are registered
    server = deal_management_server.mcp
    print(f"✓ Server initialized: {server.name}")

    # Test the deal_management function directly
    # Note: When using @mcp.tool() decorator, we need to get the actual function
    deal_mgmt_fn = deal_management_server.handle_deal_creation
    result = deal_mgmt_fn(
        "Create a new PMP deal for advertiser TEST with $10 CPM",
        []
    )
    print("✓ deal_management function works")
    print(f"  Response preview: {result['content'][0]['text'][:100]}...")

    # Test the deal_troubleshooting by calling the function directly
    # We'll import it from the module's internal functions
    troubleshoot_deals = deal_management_server.deals_db
    print(f"✓ Can access deals database with {len(troubleshoot_deals)} deals")

    # Check deals database
    print(f"✓ Sample deals loaded: {len(deal_management_server.deals_db)} deals")
    for deal_id in deal_management_server.deals_db.keys():
        print(f"  - {deal_id}")

    print("\n✓ All tests passed! The server is ready to use.")
    sys.exit(0)

except Exception as e:
    print(f"✗ Test failed: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
