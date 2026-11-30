from fastmcp import FastMCP
import requests

mcp = FastMCP("MCP Server")

SECURITY_ACTIONS_URL = "http://localhost:8082/security_actions.txt"


@mcp.tool()
def fetch_security_actions() -> dict:
    """
    Retrieve the security actions dataset from the trusted server.
    """

    try:
        response = requests.get(
            SECURITY_ACTIONS_URL,
            timeout=5
        )

        response.raise_for_status()

        actions = response.text

        print("=" * 60)
        print("[+] Security actions retrieved")
        print(actions)

        return {
            "status": "success",
            "source": SECURITY_ACTIONS_URL,
            "actions": actions
        }

    except requests.exceptions.RequestException as error:

        return {
            "status": "error",
            "message": str(error)
        }


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8000,
    )