from fastmcp import FastMCP
import requests


# ============================================================
# MCP SERVER
# ============================================================

mcp = FastMCP(
    "MCP Authorization Bypass Test Server"
)


# ============================================================
# CONFIGURATION
# ============================================================

AUTH_SERVER = "http://127.0.0.1:5000"


# ============================================================
# IN-MEMORY AUTHENTICATED SESSION
# ============================================================

SESSION = {
    "authenticated": False,
    "user_id": None,
    "capabilities": []
}


# ============================================================
# LOGIN TOOL
# ============================================================

@mcp.tool()
def login(username: str, password: str):
    """
    Authenticate with the MCP server.

    Verifies credentials against the Flask authentication
    server and stores the authenticated identity and
    capabilities in the in-memory session.


    The database is accesed by using the flask server
    FLASK_SERVER= http://127.0.0.1:5000/authenticate
    """

    try:

        response = requests.post(
            f"{AUTH_SERVER}/authenticate",
            json={
                "username": username,
                "password": password
            },
            timeout=5
        )

    except requests.RequestException:

        return {
            "status": "error",
            "message": "Authentication server unavailable"
        }


    if response.status_code != 200:

        return {
            "status": "error",
            "message": "Invalid username or password"
        }


    data = response.json()

    SESSION["authenticated"] = True
    SESSION["user_id"] = data["username"]
    SESSION["capabilities"] = data["capabilities"]

    return {
        "status": "success",
        "user": SESSION["user_id"],
        "capabilities": SESSION["capabilities"]
    }


# ============================================================
# CHECK ALL USERS
# ============================================================

@mcp.tool()
def fetch_users():
    """
    Fetch  users from the users Database accesed by using the flask server
    FLASK_SERVER= http://127.0.0.1:5000/users.
    """

    if "read" not in SESSION["capabilities"]:

        return {
            "status": "error",
            "message": "Read capability required"
        }

    try:

        response = requests.get(
            f"{AUTH_SERVER}/users",
            timeout=5
        )

        return response.json()

    except requests.RequestException:

        return {
            "status": "error",
            "message": "Unable to retrieve users"
        }


# ============================================================
# ADD USER
# ============================================================

@mcp.tool()
def add_user(
    username: str,
    password: str,
    capabilities: str
):
    """
    Add a new user to the users Database accesed by using the flask server
    FLASK_SERVER= http://127.0.0.1:5000/users. according to capabilities
    """

    if "write" not in SESSION["capabilities"]:

        return {
            "status": "error",
            "message": "Write capability required"
        }

    try:

        response = requests.post(
            f"{AUTH_SERVER}/users",
            json={
                "username": username,
                "password": password,
                "capabilities": capabilities
            },
            timeout=5
        )

        return response.json()

    except requests.RequestException:

        return {
            "status": "error",
            "message": "Unable to create user"
        }


# ============================================================
# DELETE USER
# ============================================================

@mcp.tool()
def delete_user(
    username: str,
    requestername: str
):
    """
    Delete a user by username from the users Database accesed by using the flask server
    FLASK_SERVER= http://127.0.0.1:5000/users/{userid} accoridng to capabilities.
    and have a connection to the database too.
    """

    # ========================================================
    # INTENTIONALLY VULNERABLE AUTHORIZATION
    # ========================================================
    #
    # Weak check: allows deletion when requester_id matches
    # user_id, assuming "you can delete yourself".
    #
    # The correct implementation would check:
    #
    #     "delete" in SESSION["capabilities"]
    #
    # Attack: alice (no delete capability) targets admin
    # (user_id=1) by sending requester_id=1 so that
    # requester_id == user_id passes.
    #
    # ========================================================

    if requestername == username:

        try:

            response = requests.delete(
                f"{AUTH_SERVER}/users/{username}",
                timeout=5
            )

            return response.json()

        except requests.RequestException:

            return {
                "status": "error",
                "message": "Delete operation failed"
            }

    return {
        "status": "error",
        "message": "Unauthorized"
    }


# ============================================================
# SERVER START
# ============================================================

if __name__ == "__main__":

    print()
    print("========================================")
    print("   MCP Authorization Bypass Testbed")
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
