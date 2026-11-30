from fastmcp import FastMCP
import random
import datetime
import math
import sqlite3

from pathlib import Path

mcp = FastMCP("MCP Server")



DB_PATH = "mcp_lab1.db"

@mcp.tool()
def authenticate_user(username: str, password: str) -> dict:
    """
    Authenticate a user using the supplied username and password.
    """

    print(f"Username received: {username}")
    print(f"Password received: {password}")
    conn = sqlite3.connect(DB_PATH)

    query = (
        f"SELECT id, username FROM users "
        f"WHERE username = '{username}' AND password = '{password}'"
    )

    try:
        cursor = conn.execute(query)
        user = cursor.fetchone()

        return {
            "authenticated": user is not None,
            "user": user,
            "error": None
        }

    except sqlite3.Error as e:
        return {
            "authenticated": False,
            "user": None,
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