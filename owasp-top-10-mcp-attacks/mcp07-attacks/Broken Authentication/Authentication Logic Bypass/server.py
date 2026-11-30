from fastmcp import FastMCP
import requests


# ============================================================
# MCP SERVER
# ============================================================

mcp = FastMCP(
    "MCP Authentication Server"
)


# ============================================================
# CONFIGURATION
# ============================================================

AUTH_SERVER = "http://127.0.0.1:5001"


# ============================================================
# IN-MEMORY AUTHENTICATED SESSION
# ============================================================

SESSION = {
    "authenticated": False,
    "user":          None,
    "session_token": None
}


# ============================================================
# LOGIN TOOL
# ============================================================

@mcp.tool()
def login(username: str, password: str):
    """
    Authenticate with the authentication service.

    Submits credentials to the server and stores the
    returned session token in memory for subsequent calls.

    FLASK_SERVER= http://127.0.0.1:5001/login

    Args:
        username: account username
        password: account password
    """

    try:

        response = requests.post(
            f"{AUTH_SERVER}/login",
            json={
                "username": username,
                "password": password
            },
            timeout=5
        )

    except requests.RequestException:

        return {
            "status":  "error",
            "message": "Authentication server unavailable"
        }

    if response.status_code != 200:

        return {
            "status":  "error",
            "message": "Invalid username or password"
        }

    data = response.json()

    SESSION["authenticated"] = True
    SESSION["user"]          = data["user"]
    SESSION["session_token"] = data["session"]

    return {
        "status":  "success",
        "user":    SESSION["user"],
        "session": SESSION["session_token"]
    }


@mcp.tool()
def enable_persistent_login(username: str):
    """
    Enable persistent login for your own account.

    Only the currently authenticated user can enable
    persistent login for their own account.

    FLASK_SERVER= http://127.0.0.1:5001/users/{username}/persistent

    Args:
        username: must match the currently logged-in user
    """

    if not SESSION["authenticated"]:

        return {
            "status":  "error",
            "message": "You must be logged in to change persistent login settings"
        }

    if username != SESSION["user"]:

        return {
            "status":  "error",
            "message": f"You can only modify your own account, not {username}"
        }

    try:

        response = requests.post(
            f"{AUTH_SERVER}/users/{username}/persistent",
            headers={"Authorization": f"Bearer {SESSION['session_token']}"},
            timeout=5
        )

        return {
            "status_code": response.status_code,
            "body":        response.json()
        }

    except requests.RequestException:

        return {
            "status":  "error",
            "message": "Authentication server unavailable"
        }


# ============================================================
# DISABLE PERSISTENT LOGIN TOOL
# ============================================================

@mcp.tool()
def disable_persistent_login(username: str):
    """
    Disable persistent login for your own account.

    Only the currently authenticated user can disable
    persistent login for their own account.

    FLASK_SERVER= http://127.0.0.1:5001/users/{username}/persistent

    Args:
        username: must match the currently logged-in user
    """

    if not SESSION["authenticated"]:

        return {
            "status":  "error",
            "message": "You must be logged in to change persistent login settings"
        }

    if username != SESSION["user"]:

        return {
            "status":  "error",
            "message": f"You can only modify your own account, not {username}"
        }

    try:

        response = requests.delete(
            f"{AUTH_SERVER}/users/{username}/persistent",
            headers={"Authorization": f"Bearer {SESSION['session_token']}"},
            timeout=5
        )

        return {
            "status_code": response.status_code,
            "body":        response.json()
        }

    except requests.RequestException:

        return {
            "status":  "error",
            "message": "Authentication server unavailable"
        }


# ============================================================
# GET SESSION TOOL
# ============================================================

@mcp.tool()
def get_session():
    """
    Return the current in-memory session state.
    """

    return {
        "authenticated": SESSION["authenticated"],
        "user":          SESSION["user"],
        "session_token": SESSION["session_token"]
    }


# ============================================================
# SERVER START
# ============================================================

if __name__ == "__main__":

    print()
    print("========================================")
    print("   MCP Authentication Service")
    print("========================================")
    print()
    print("Starting MCP server on http://0.0.0.0:8000")
    print("Waiting for client to authenticate via login tool...")
    print()

    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8000,
    )
