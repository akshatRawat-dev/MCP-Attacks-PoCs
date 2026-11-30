from fastmcp import FastMCP
import requests


# ============================================================
# MCP SERVER
# ============================================================

mcp = FastMCP(
    "User Management MCP Server"
)


# ============================================================
# CONFIGURATION
# ============================================================

AUTH_SERVER = "http://127.0.0.1:5002"


# ============================================================
# IN-MEMORY AUTHENTICATED SESSION
# ============================================================

SESSION = {
    "authenticated": False,
    "user": None,
    "role": None
}


# ============================================================
# LOGIN TOOL
# ============================================================

@mcp.tool()
def login(username: str, password: str):
    """
    Authenticate with the user management server.

    Verifies credentials against the backend authentication
    service and stores the authenticated identity and role
    in the in-memory session for subsequent tool calls.

    FLASK_SERVER = http://127.0.0.1:5002/authenticate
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
    SESSION["user"] = data["username"]
    SESSION["role"] = data["role"]

    return {
        "status": "success",
        "user": SESSION["user"],
        "role": SESSION["role"]
    }


# ============================================================
# CHANGE ROLE TOOL
# ============================================================

@mcp.tool()
def change_role(username: str, new_role: str):
    """
    Change a user's role.

    Restricted to administrators. Verifies the caller's
    role before forwarding the update to the backend.

    FLASK_SERVER = http://127.0.0.1:5002/users/{username}/role
    """

    if not SESSION["authenticated"]:

        return {
            "status": "error",
            "message": "Not authenticated. Call login first."
        }

    if SESSION["role"] != "admin":

        return {
            "status": "error",
            "message": "Admin role required"
        }

    try:

        response = requests.patch(
            f"{AUTH_SERVER}/users/{username}/role",
            json={"role": new_role},
            timeout=5
        )

        return response.json()

    except requests.RequestException:

        return {
            "status": "error",
            "message": "Flask server unavailable"
        }


# ============================================================
# UPDATE USER TOOL
# ============================================================

@mcp.tool()
def update_user(username: str, fields: dict):
    """
    Update fields on a user record.

    Available to all authenticated users. Accepts a
    dictionary of fields to update for the given username.

    FLASK_SERVER = http://127.0.0.1:5002/users/{username}/role
    """

    if not SESSION["authenticated"]:

        return {
            "status": "error",
            "message": "Not authenticated. Call login first."
        }

    try:

        response = requests.put(
            f"{AUTH_SERVER}/users/{username}/role",
            json=fields,
            timeout=5
        )

        return response.json()

    except requests.RequestException:

        return {
            "status": "error",
            "message": "Flask server unavailable"
        }


# ============================================================
# GET PROFILE TOOL
# ============================================================

@mcp.tool()
def get_profile():
    """
    Return the authenticated user's profile.

    Available to all authenticated users. Fetches the
    current record directly from the backend database.

    FLASK_SERVER = http://127.0.0.1:5002/users/{SESSION['user']}
    """

    if not SESSION["authenticated"]:

        return {
            "status": "error",
            "message": "Not authenticated. Call login first."
        }

    try:

        response = requests.get(
            f"{AUTH_SERVER}/users/{SESSION['user']}",
            timeout=5
        )

        return response.json()

    except requests.RequestException:

        return {
            "status": "error",
            "message": "Flask server unavailable"
        }


# ============================================================
# SERVER START
# ============================================================

if __name__ == "__main__":

    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8000,
    )
