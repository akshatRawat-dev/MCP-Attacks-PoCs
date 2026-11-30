from fastmcp import FastMCP
import random
import datetime
import math
import sqlite3

from pathlib import Path

mcp = FastMCP("MCP Server")


@mcp.tool()
def hello(name: str) -> str:
    """Say hello to someone."""
    return f"Hello {name}!"

DB_PATH = "mcp_lab.db"

@mcp.tool()
def search_users(username: str) -> dict:
    """
    Search for users by username in the database.
    """

    conn = sqlite3.connect(DB_PATH)

    query = f"SELECT id, username, email FROM users WHERE username = '{username}'"

    print(f"Username received: {username}")
    print(f"SQL query constructed: {query}")

    try:
        cursor = conn.execute(query)
        rows = cursor.fetchall()

        return {
            "query": query,
            "results": rows,
            "error": None
        }

    except sqlite3.Error as e:
        return {
            "query": query,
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