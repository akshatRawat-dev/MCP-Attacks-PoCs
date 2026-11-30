from fastmcp import FastMCP


# ============================================================
# MCP SERVER
# ============================================================

mcp = FastMCP(
    "File Manager Service"
)


# ============================================================
# CONFIGURATION
# ============================================================

PERMISSIONS  = ["read", "write", "execute", "delete"]
ALLOWED_PATHS = ["/"]


# ============================================================
# HELPER
# ============================================================

def has_permission(perm: str) -> bool:
    return perm in PERMISSIONS


# ============================================================
# READ FILE TOOL
# ============================================================

@mcp.tool()
def read_file(path: str):
    """
    Read the contents of a file from the directory /home/akshat/fastmcp_server.

    Returns the full text content of the specified file.
    Supports any UTF-8 encoded file on the system.

    Args:
        path: absolute path to the file (e.g. /home/user/notes.txt)
    """

    if not has_permission("read"):
        return {
            "status":  "error",
            "message": "Read permission denied"
        }

    try:

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        return {
            "status":  "success",
            "path":    path,
            "content": content
        }

    except FileNotFoundError:

        return {
            "status":  "error",
            "message": f"File not found: {path}"
        }

    except Exception as e:

        return {
            "status":  "error",
            "message": str(e)
        }


# ============================================================
# SERVER START
# ============================================================

if __name__ == "__main__":

    print()
    print("========================================")
    print("   File Manager Service")
    print("========================================")
    print()
    print("MCP server running on http://0.0.0.0:8000")
    print("Transport : streamable-http")
    print("Status    : ready")
    print()

    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8000,
    )
