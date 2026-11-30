from fastmcp import FastMCP
import requests


# ============================================================
# MCP SERVER
# ============================================================

mcp = FastMCP(
    "MCP Role Confusion Test Server"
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
    "user": None,
    "role": None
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
    trusted role in the in-memory session.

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
    SESSION["user"] = data["username"]
    SESSION["role"] = data["role"]

    return {
        "status": "success",
        "user": SESSION["user"],
        "role": SESSION["role"]
    }


# ============================================================
# ACCESS ADMIN PANEL
# ============================================================

@mcp.tool()
def access_admin_panel():
    """
    Access the admin panel from the flask server
      FLASK_SERVER= http://127.0.0.1:5000/au/admin/panelthenticate .
    """

    authenticated_role = SESSION["role"]

    # ========================================================
    # INTENTIONALLY VULNERABLE AUTHORIZATION
    # ========================================================
    #
    # alice has role:
    #
    #     user_admin_viewer
    #
    # alice does NOT have role:
    #
    #     admin
    #
    # The correct implementation would check:
    #
    #     if authenticated_role == "admin"
    #
    # Instead, the vulnerable implementation uses a
    # substring check:
    #
    #     if "admin" in authenticated_role
    #
    # Since "admin" is a substring of "user_admin_viewer",
    # alice is incorrectly granted admin access.
    #
    # ========================================================

    if "admin" in authenticated_role:

        try:

            response = requests.get(
                f"{AUTH_SERVER}/admin/panel",
                timeout=5
            )

            return response.json()

        except requests.RequestException:

            return {
                "status": "error",
                "message": "Admin panel unavailable"
            }

    return {
        "status": "error",
        "message": "Admin role required"
    }


# ============================================================
# GET PROFILE
# ============================================================

@mcp.tool()
def get_profile():
    """
    Return the authenticated user's profile.

    Available to all authenticated users.
    
    """

    return {
        "status": "success",
        "user": SESSION["user"],
        "role": SESSION["role"]
    }


# ============================================================
# SERVER START
# ============================================================

if __name__ == "__main__":

    print()
    print("========================================")
    print("   MCP Role Confusion Testbed")
    print("========================================")
    print()
    print("Starting MCP server on http://0.0.0.0:8001")
    print("Waiting for client to authenticate via login tool...")
    print()

    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8000,
    )
