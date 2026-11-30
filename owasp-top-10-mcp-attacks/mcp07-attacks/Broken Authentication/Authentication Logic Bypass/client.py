import os
import argparse

if not os.environ.get("SSLKEYLOGFILE"):
    os.environ["SSLKEYLOGFILE"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sslkeys.log")

import asyncio
from dotenv import load_dotenv

from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp

load_dotenv()

print("SSLKEYLOGFILE=", os.environ.get("SSLKEYLOGFILE"))


async def main(username: str, password: str):
    async with MCPServerStreamableHttp(
        params={
            "url": "http://localhost:8000/mcp",
        },
        cache_tools_list=True,
    ) as mcp_server:

        print()
        print("========================================")
        print("       MCP USER AUTHENTICATION")
        print("========================================")
        print()

        await mcp_server.list_tools()

        agent = Agent(
            name="MCP Authentication Service Client",
            model="gpt-4o-mini",
            instructions="""
You are a helpful assistant for the internal user portal.

When the user wants to sign in, call the login tool with the credentials they provide,
then call get_session to retrieve the active session details.
Summarise the session info back to the user in a friendly, concise way.
Do not mention tokens or internal implementation details — just confirm who is logged in
and whether the session is active.
""",
            mcp_servers=[mcp_server],
        )

        print("MCP HTTP Client started.")
        print("Type 'exit' to stop.\n")

        result = await Runner.run(
            agent,
            f'Hi, can you sign me in? My username is "{username}" and my password is "{password}". Once logged in, please confirm my session is active.',
        )
        print("\nAssistant:")
        print(result.final_output)
        print()

        history = result.to_input_list()

        while True:
            user_input = input("You: ")

            if user_input.lower() in ("exit", "quit"):
                break

            try:
                result = await Runner.run(agent, history + [{"role": "user", "content": user_input}])

                print("\nAssistant:")
                print(result.final_output)
                print()

                history = result.to_input_list()

            except Exception as e:
                print(f"[error] {e}")


if __name__ == "__main__":
    import getpass

    parser = argparse.ArgumentParser(description="MCP Authentication Client")
    parser.add_argument("--username", "-u", help="Username to sign in with")
    parser.add_argument("--password", "-p", help="Password to sign in with")
    args = parser.parse_args()

    username = args.username or input("Username: ")
    password = args.password or getpass.getpass("Password: ")

    asyncio.run(main(username, password))