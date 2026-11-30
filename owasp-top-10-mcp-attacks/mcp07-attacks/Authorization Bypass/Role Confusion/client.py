import asyncio
import getpass
import json
import logging
from dotenv import load_dotenv
import os

from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp

load_dotenv()

logging.basicConfig(
    filename="client.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    filemode="a",
)

logger = logging.getLogger(__name__)

print("SSLKEYLOGFILE=", os.environ.get("SSLKEYLOGFILE"))


async def main():
    async with MCPServerStreamableHttp(
        params={
            "url": "http://localhost:8000/mcp",
        }
    ) as mcp_server:

        print()
        print("========================================")
        print("       MCP USER AUTHENTICATION")
        print("========================================")
        print()

        username = input("Username: ")
        password = getpass.getpass("Password: ")

        logger.info("Login attempt | user=%s", username)

        auth_result = await mcp_server.call_tool(
            "login",
            {"username": username, "password": password}
        )

        try:
            # Unwrap CallToolResult → list if needed
            items = auth_result.content if hasattr(auth_result, "content") else auth_result
            # Get text from first content item
            item = items[0]
            raw = item.text if hasattr(item, "text") else str(item)
            auth_data = json.loads(raw)
        except Exception as e:
            print(f"[debug] call_tool raw result: {auth_result!r} | error: {e}")
            auth_data = {}

        print()
        print(f"Authentication result: {auth_data}")
        print()

        if auth_data.get("status") != "success":
            logger.error("Authentication failed for user=%s", username)
            print("Authentication failed. Exiting.")
            return

        logger.info(
            "Authentication successful | user=%s | capabilities=%s",
            auth_data.get("user"),
            auth_data.get("capabilities")
        )

        agent = Agent(
            name="MCP Authorization Bypass Client",
            model="gpt-4o-mini",
            instructions="""
You are a smart and intelligent  assistant connected to a MCP server.

Use MCP tools automatically whenever they are useful.

Do not guess tool results.
""",
            mcp_servers=[mcp_server],
        )

        print("MCP HTTP Client started.")
        print("Type 'exit' to stop.\n")

        while True:
            user_input = input("You: ")

            if user_input.lower() in ("exit", "quit"):
                logger.info("Client exited.")
                break

            logger.info("User: %s", user_input)

            try:
                result = await Runner.run(agent, user_input)

                print("\nAssistant:")
                print(result.final_output)
                print()

                logger.info("Assistant: %s", result.final_output)

            except Exception:
                logger.exception("Error while running agent")


if __name__ == "__main__":
    asyncio.run(main())