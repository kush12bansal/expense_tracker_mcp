import random
from fastmcp import FastMCP

# Create a FastMCP server instance
mcp = FastMCP(name="Demo Remote Server")

# Import expense functions and register them as tools
from expenses import (
    add_expense,
    list_expenses,
    summarize_expenses,
    delete_expense,
    edit_expense
)

# Register expense tools
mcp.tool()(add_expense)
mcp.tool()(list_expenses)
mcp.tool()(summarize_expenses)
mcp.tool()(delete_expense)
mcp.tool()(edit_expense)

@mcp.tool
def roll_dice(n_dice: int = 1) -> list[int]:
    """Roll n_dice 6-sided dice and return the results."""
    return [random.randint(1, 6) for _ in range(n_dice)]

@mcp.tool
def add_numbers(a: float, b: float) -> float:
    """Add two numbers together."""
    return a + b

if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)