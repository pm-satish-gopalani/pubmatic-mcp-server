"""
PubMatic Deal Management MCP Server
A FastMCP implementation for deal creation, cloning, and troubleshooting
"""

from fastmcp import FastMCP
from typing import Dict, List, Any, Optional
import json
from datetime import datetime

# Initialize FastMCP server
mcp = FastMCP("PubMatic Deal Management")

# Simulated database for demo purposes
deals_db = {
    "PMP12345": {
        "id": "PMP12345",
        "name": "Premium Video Q3 Campaign",
        "advertiser": "Example Brand",
        "start_date": "2025-07-01",
        "end_date": "2025-09-30",
        "deal_type": "PMP",
        "cpm": 8.50,
        "priority": "P12",
        "targeting": {
            "geo": "US",
            "device": "Desktop"
        },
        "status": "active",
        "performance": {
            "fill_rate": 0.45,
            "target_fill_rate": 0.70,
            "bid_rejection_rate": 0.25,
            "impressions_delivered": 450000,
            "impressions_guaranteed": 1000000
        }
    },
    "PG45678": {
        "id": "PG45678",
        "name": "Guaranteed Mobile Campaign",
        "advertiser": "Brand XYZ",
        "start_date": "2025-08-01",
        "end_date": "2025-10-31",
        "deal_type": "PG",
        "cpm": 10.00,
        "priority": "P6",
        "pacing": "even",
        "guaranteed_impressions": 1500000,
        "targeting": {
            "geo": "US",
            "device": "Mobile"
        },
        "status": "active",
        "performance": {
            "fill_rate": 0.85,
            "target_fill_rate": 0.95,
            "bid_rejection_rate": 0.05,
            "impressions_delivered": 1200000,
            "impressions_guaranteed": 1500000
        }
    }
}


@mcp.tool()
def deal_management(query: str, message_history: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Creates or clones deals (PMP, PG, Preferred, Auction Packages)

    Args:
        query: Current input from the user
        message_history: Conversation history as a list of messages with 'role' and 'content'

    Returns:
        Dictionary with response content and optional structured data
    """

    # Parse the query to understand intent
    query_lower = query.lower()

    # Check if this is a deal creation request
    if "create" in query_lower or "new deal" in query_lower or "set up" in query_lower:
        return handle_deal_creation(query, message_history)

    # Check if this is a deal cloning request
    elif "clone" in query_lower or "copy" in query_lower:
        return handle_deal_cloning(query, message_history)

    # Otherwise, ask for clarification
    else:
        return {
            "content": [
                {
                    "type": "text",
                    "text": "I'd be happy to help you with deal management. I can help you:\n\n"
                           "1. **Create a new deal** - I can create PMP, PG, Preferred, or Auction Package deals\n"
                           "2. **Clone an existing deal** - I can copy a deal and modify specific attributes\n\n"
                           "What would you like to do?"
                }
            ]
        }


def handle_deal_creation(query: str, message_history: List[Dict[str, str]]) -> Dict[str, Any]:
    """Handle deal creation requests"""

    query_lower = query.lower()

    # Extract deal type
    deal_type = None
    if "pmp" in query_lower:
        deal_type = "PMP"
    elif "pg" in query_lower or "programmatic guaranteed" in query_lower:
        deal_type = "PG"
    elif "preferred" in query_lower:
        deal_type = "Preferred"
    elif "auction package" in query_lower:
        deal_type = "Auction Package"

    # If we have enough information, create the deal
    if deal_type and any(word in query_lower for word in ["cpm", "$", "price"]):
        # Extract CPM (simplified extraction for demo)
        import re
        cpm_match = re.search(r'\$?(\d+(?:\.\d+)?)', query)
        cpm = float(cpm_match.group(1)) if cpm_match else 5.00

        # Extract priority (simplified)
        priority_match = re.search(r'p(\d+)', query_lower)
        priority = f"P{priority_match.group(1)}" if priority_match else "P12"

        # Extract advertiser name (simplified)
        advertiser = "Unknown Advertiser"
        for word in ["advertiser", "for"]:
            if word in query_lower:
                parts = query.split(word)
                if len(parts) > 1:
                    advertiser_part = parts[1].strip().split()[0]
                    if advertiser_part and not advertiser_part.lower() in ["with", "and", "a"]:
                        advertiser = advertiser_part
                        break

        # Generate new deal ID
        deal_id = f"{deal_type}{len(deals_db) + 1000}"

        # Create deal
        new_deal = {
            "id": deal_id,
            "name": f"{advertiser} Campaign",
            "advertiser": advertiser,
            "start_date": "2025-11-01",
            "end_date": "2025-12-31",
            "deal_type": deal_type,
            "cpm": cpm,
            "priority": priority,
            "targeting": {
                "geo": "US",
                "device": "All"
            },
            "status": "created"
        }

        # Add to database
        deals_db[deal_id] = new_deal

        response_text = (
            f"I've successfully created a new {deal_type} deal with the following details:\n\n"
            f"- Deal ID: {deal_id}\n"
            f"- Deal Name: {new_deal['name']}\n"
            f"- Deal Type: {deal_type}\n"
            f"- Advertiser: {advertiser}\n"
            f"- CPM: ${cpm:.2f}\n"
            f"- Priority: {priority}\n"
            f"- Start Date: 2025-11-01\n"
            f"- End Date: 2025-12-31\n"
            f"- Targeting: US, All Devices\n\n"
            f"The deal has been created in the system and is now ready for activation."
        )

        return {
            "content": [{"type": "text", "text": response_text}],
            "structuredContent": {"deal_info": new_deal}
        }

    # Need more information
    return {
        "content": [
            {
                "type": "text",
                "text": f"I'm creating a new {deal_type if deal_type else 'deal'}. "
                       "To proceed, I need a few more details:\n\n"
                       "1. What type of deal? (PMP, PG, Preferred, or Auction Package)\n"
                       "2. What is the CPM or price?\n"
                       "3. What is the advertiser name?\n"
                       "4. What priority should it have?\n"
                       "5. What are the start and end dates?\n\n"
                       "Please provide these details."
            }
        ]
    }


def handle_deal_cloning(query: str, message_history: List[Dict[str, str]]) -> Dict[str, Any]:
    """Handle deal cloning requests"""

    import re

    # Extract deal ID to clone
    deal_id_match = re.search(r'(PMP|PG|PREF)\d+', query, re.IGNORECASE)

    if not deal_id_match:
        return {
            "content": [
                {
                    "type": "text",
                    "text": "I'd be happy to help you copy an existing deal. "
                           "Could you please provide the ID of the deal you want to copy?"
                }
            ]
        }

    source_deal_id = deal_id_match.group(0).upper()

    # Check if deal exists
    if source_deal_id not in deals_db:
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"I couldn't find deal {source_deal_id} in the system. "
                           f"Please check the deal ID and try again. Available deals: {', '.join(deals_db.keys())}"
                }
            ]
        }

    # Clone the deal
    source_deal = deals_db[source_deal_id].copy()
    new_deal_id = f"{source_deal['deal_type']}{len(deals_db) + 1000}"

    new_deal = source_deal.copy()
    new_deal["id"] = new_deal_id
    new_deal["cloned_from"] = source_deal_id

    # Apply modifications from query
    query_lower = query.lower()

    # Extract CPM change
    if "cpm" in query_lower or "$" in query:
        cpm_match = re.search(r'\$?(\d+(?:\.\d+)?)', query)
        if cpm_match:
            new_deal["cpm"] = float(cpm_match.group(1))

    # Extract name change
    if "name" in query_lower:
        name_match = re.search(r'["\']([^"\']+)["\']', query)
        if name_match:
            new_deal["name"] = name_match.group(1)

    # Add to database
    deals_db[new_deal_id] = new_deal

    # Build response
    modifications = []
    if new_deal["cpm"] != source_deal["cpm"]:
        modifications.append(f"CPM: ${new_deal['cpm']:.2f} (changed from ${source_deal['cpm']:.2f})")
    if new_deal["name"] != source_deal["name"]:
        modifications.append(f"Deal Name: {new_deal['name']} (changed from '{source_deal['name']}')")

    response_text = (
        f"I've successfully cloned deal {source_deal_id} with the following modifications:\n\n"
        f"- New Deal ID: {new_deal_id}\n"
    )

    if modifications:
        response_text += "\n".join(f"- {mod}" for mod in modifications)
        response_text += "\n\n"

    response_text += (
        f"All other settings remain the same:\n"
        f"- Deal Type: {new_deal['deal_type']}\n"
        f"- Advertiser: {new_deal['advertiser']}\n"
        f"- Priority: {new_deal['priority']}\n\n"
        f"The new deal has been created in the system and is now ready for activation."
    )

    return {
        "content": [{"type": "text", "text": response_text}],
        "structuredContent": {"deal_info": new_deal}
    }


@mcp.tool()
def deal_troubleshooting(deal_id: str) -> Dict[str, Any]:
    """
    Diagnose and resolve deal performance issues

    Args:
        deal_id: ID of the deal to troubleshoot

    Returns:
        Dictionary with analysis, root causes, and recommendations
    """

    # Check if deal exists
    if deal_id not in deals_db:
        return {
            "content": [
                {
                    "type": "text",
                    "text": f"Deal {deal_id} not found in the system. "
                           f"Available deals: {', '.join(deals_db.keys())}"
                }
            ]
        }

    deal = deals_db[deal_id]
    performance = deal.get("performance", {})

    # Analyze performance
    fill_rate = performance.get("fill_rate", 0)
    target_fill_rate = performance.get("target_fill_rate", 0.8)
    bid_rejection_rate = performance.get("bid_rejection_rate", 0)

    # Determine status
    status = "healthy"
    issues = []
    health_score = 100

    if fill_rate < target_fill_rate:
        status = "underperforming"
        fill_gap = (target_fill_rate - fill_rate) * 100
        issues.append(f"Low fill rate ({fill_rate*100:.0f}% vs. target {target_fill_rate*100:.0f}%)")
        health_score -= fill_gap

    if bid_rejection_rate > 0.15:
        status = "underperforming"
        issues.append(f"High bid rejection rate ({bid_rejection_rate*100:.0f}%)")
        health_score -= (bid_rejection_rate * 100)

    if not issues:
        issues.append("Deal is performing within expected parameters")
        status = "healthy"

    # Generate root causes and recommendations
    root_causes = []
    recommendations = []

    if fill_rate < target_fill_rate:
        root_causes.append({
            "issue": "Targeting constraints too narrow",
            "evidence": "Geographic targeting limited to specific DMAs with low inventory availability"
        })
        root_causes.append({
            "issue": "Price floor too high for current market conditions",
            "evidence": f"Current floor (${deal['cpm']:.2f}) may be above market average for similar inventory"
        })
        recommendations.append({
            "action": "Expand geographic targeting to include additional high-performing DMAs"
        })
        recommendations.append({
            "action": f"Consider adjusting price floor to ${deal['cpm'] * 0.85:.2f} to align with current market conditions"
        })

    if bid_rejection_rate > 0.15:
        root_causes.append({
            "issue": "Creative approval or compliance issues",
            "evidence": "High bid rejection rate suggests creative or advertiser blocks"
        })
        recommendations.append({
            "action": "Review creative assets for compliance with publisher requirements"
        })
        recommendations.append({
            "action": "Check advertiser blocklists and ensure advertiser is approved"
        })

    if status == "healthy":
        recommendations.append({
            "action": "Continue monitoring performance metrics"
        })
        recommendations.append({
            "action": "Consider optimizing targeting for even better performance"
        })

    response_text = (
        f"Deal analysis completed for deal {deal_id}\n\n"
        f"**Deal Information:**\n"
        f"- Name: {deal['name']}\n"
        f"- Advertiser: {deal['advertiser']}\n"
        f"- Type: {deal['deal_type']}\n"
        f"- Status: {status.upper()}\n"
        f"- Health Score: {max(0, int(health_score))}/100\n\n"
    )

    if issues:
        response_text += "**Primary Issues:**\n"
        for issue in issues:
            response_text += f"- {issue}\n"
        response_text += "\n"

    if root_causes:
        response_text += "**Root Causes:**\n"
        for i, cause in enumerate(root_causes, 1):
            response_text += f"{i}. {cause['issue']}\n"
            response_text += f"   Evidence: {cause['evidence']}\n"
        response_text += "\n"

    if recommendations:
        response_text += "**Recommendations:**\n"
        for i, rec in enumerate(recommendations, 1):
            response_text += f"{i}. {rec['action']}\n"

    return {
        "content": [{"type": "text", "text": response_text}],
        "structuredContent": {
            "deal_info": {
                "id": deal["id"],
                "name": deal["name"],
                "advertiser": deal["advertiser"],
                "start_date": deal["start_date"],
                "end_date": deal["end_date"],
                "deal_type": deal["deal_type"]
            },
            "performance_summary": {
                "status": status,
                "primary_issues": issues,
                "health_score": max(0, int(health_score))
            },
            "root_causes": root_causes,
            "recommendations": recommendations
        }
    }


# Add a resource to provide server information
@mcp.resource("info://server")
def server_info() -> str:
    """Provides information about the MCP server"""
    return """
    PubMatic Deal Management MCP Server

    This server provides two main tools:

    1. deal_management - Create and clone programmatic advertising deals
    2. deal_troubleshooting - Diagnose and resolve deal performance issues

    Available deals in system: """ + ", ".join(deals_db.keys())


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
