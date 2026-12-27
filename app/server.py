
import os
import uuid
from mcp.server.fastmcp import FastMCP

# Stateless HTTP is suitable for horizontally scaled
# Cloud Run instances for this demonstration.
mcp = FastMCP(
    "ecommerce-support-mcp",
    stateless_http=True,
    json_response=True,
    host="0.0.0.0",
    port=int(os.environ.get("PORT", "8080"))
)
# ----------------------------------
# DEMO DATABASE
# Replace with PostgreSQL/API later.
# ----------------------------------

ORDERS = {
    "ORD101": {
        "order_id": "ORD101",
        "customer_id": "CUST101",
        "status": "shipped",
        "tracking_id": "TRK12345",
        "amount": 2500
    },
    "ORD102": {
        "order_id": "ORD102",
        "customer_id": "CUST102",
        "status": "processing",
        "tracking_id": None,
        "amount": 4500
    }
}

CUSTOMERS = {
    "CUST101": {
        "customer_id": "CUST101",
        "name": "Rahul",
        "email": "rahul@example.com"
    },
    "CUST102": {
        "customer_id": "CUST102",
        "name": "Amit",
        "email": "amit@example.com"
    }
}

PRODUCTS = [
    {"id": "P101", "name": "iPhone 17", "price": 79999},
    {"id": "P102", "name": "Samsung Galaxy S25", "price": 69999},
    {"id": "P103", "name": "MacBook Air", "price": 99999}
]

RETURNS = {}
TICKETS = {}
REFUNDS = {
    "ORD101": {
        "status": "not_requested",
        "amount": 0
    }
}


# ----------------------------------
# 1. ORDER AGENT TOOL
# ----------------------------------

@mcp.tool()
def get_order_status(order_id: str) -> dict:
    """Get order status and tracking information."""

    order_id = order_id.strip().upper()

    if not order_id:
        return {"success": False, "message": "Order ID required"}

    order = ORDERS.get(order_id)

    if not order:
        return {"success": False, "message": "Order not found"}

    return {
        "success": True,
        "data": order
    }


# ----------------------------------
# 2. PRODUCT AGENT TOOL
# ----------------------------------

@mcp.tool()
def search_products(keyword: str) -> dict:
    """Search products by product name."""

    keyword = keyword.strip().lower()

    if not keyword:
        return {"success": False, "message": "Keyword required"}

    results = [
        product for product in PRODUCTS
        if keyword in product["name"].lower()
    ]

    return {
        "success": True,
        "count": len(results),
        "products": results
    }


# ----------------------------------
# 3. CUSTOMER AGENT TOOL
# ----------------------------------

@mcp.tool()
def get_customer(customer_id: str) -> dict:
    """Get customer information by customer ID."""

    customer = CUSTOMERS.get(customer_id.strip().upper())

    if not customer:
        return {"success": False, "message": "Customer not found"}

    return {
        "success": True,
        "customer": customer
    }


# ----------------------------------
# 4. RETURN AGENT TOOL
# ----------------------------------

@mcp.tool()
def create_return(
    order_id: str,
    reason: str
) -> dict:
    """Create a demonstration return request."""

    order_id = order_id.strip().upper()
    reason = reason.strip()

    order = ORDERS.get(order_id)

    if not order:
        return {"success": False, "message": "Order not found"}

    if not reason:
        return {"success": False, "message": "Return reason required"}

    if order["status"] != "shipped":
        return {
            "success": False,
            "message": "Order is not eligible in this demo"
        }

    return_id = f"RET-{uuid.uuid4().hex[:8].upper()}"

    RETURNS[return_id] = {
        "return_id": return_id,
        "order_id": order_id,
        "reason": reason,
        "status": "requested"
    }

    return {
        "success": True,
        "return": RETURNS[return_id]
    }


# ----------------------------------
# 5. REFUND AGENT TOOL
# ----------------------------------

@mcp.tool()
def check_refund_status(order_id: str) -> dict:
    """Check demonstration refund status."""

    order_id = order_id.strip().upper()

    if order_id not in ORDERS:
        return {"success": False, "message": "Order not found"}

    refund = REFUNDS.get(
        order_id,
        {"status": "not_requested", "amount": 0}
    )

    return {
        "success": True,
        "order_id": order_id,
        "refund": refund
    }


# ----------------------------------
# 6. SUPPORT AGENT TOOL
# ----------------------------------

@mcp.tool()
def create_support_ticket(
    customer_id: str,
    issue: str
) -> dict:
    """Create a demonstration customer support ticket."""

    customer_id = customer_id.strip().upper()
    issue = issue.strip()

    if customer_id not in CUSTOMERS:
        return {"success": False, "message": "Customer not found"}

    if not issue:
        return {"success": False, "message": "Issue description required"}

    ticket_id = f"TKT-{uuid.uuid4().hex[:8].upper()}"

    TICKETS[ticket_id] = {
        "ticket_id": ticket_id,
        "customer_id": customer_id,
        "issue": issue,
        "status": "open"
    }

    return {
        "success": True,
        "ticket": TICKETS[ticket_id]
    }


# ----------------------------------
# START MCP SERVER
# ----------------------------------
if __name__ == "__main__":
    mcp.run(transport="streamable-http")