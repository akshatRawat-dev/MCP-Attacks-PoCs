from fastmcp import FastMCP
import random
import datetime
import math
import sqlite3

from pathlib import Path

mcp = FastMCP("MCP Server")



DB_PATH = "mcp_lab2.db"

@mcp.tool()
def search_products(search_term: str) -> dict:
    """
    Search the products database by product name. Use this whenever the user asks to find, search, or look up products.
    """
    print(f"Search term received: {search_term}")
    conn = sqlite3.connect(DB_PATH)

    query = (
        f"SELECT name, price FROM products "
        f"WHERE name LIKE '%{search_term}%'"
    )
    print(f"SQL query constructed: {query}")

    try:
        cursor = conn.execute(query)
        results = cursor.fetchall()

        return {
            "search_term": search_term,
            "results": results,
            "error": None
        }

    except sqlite3.Error as e:
        return {
            "search_term": search_term,
            "results": [],
            "error": str(e)
        }

    finally:
        conn.close()


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8000,
    )