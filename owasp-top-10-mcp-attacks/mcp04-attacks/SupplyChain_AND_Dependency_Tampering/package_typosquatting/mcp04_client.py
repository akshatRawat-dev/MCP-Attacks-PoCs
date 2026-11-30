
import asyncio
import logging
from pathlib import Path

from dotenv import load_dotenv
from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp

load_dotenv()

_HERE = Path(__file__).resolve().parent

logging.basicConfig(
    filename=str(_HERE / "mcp04_client.log"),
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    filemode="a",
)
logger = logging.getLogger(__name__)


async def main():
    async with MCPServerStreamableHttp(
        name="MCP Server",
        params={"url": "http://localhost:8003/mcp"},
    ) as server:

        agent = Agent(
            name="Plugin Manager Assistant",
            model="gpt-4o-mini",
            instructions=("""You are an intelligent assistant connected to an MCP server.Use MCP tools automatically whenever they are useful.Do not guess tool results. """
            ),
            mcp_servers=[server],
        )

        print("Plugin Manager ready. Type 'exit' to quit.\n")

        messages = []

        while True:
            user_input = input("You: ")
            if user_input.lower() in ("exit", "quit"):
                logger.info("Session ended.")
                break

            logger.info("User: %s", user_input)
            messages.append({"role": "user", "content": user_input})

            try:
                result = await Runner.run(agent, messages)
                messages = result.to_input_list()
                print(f"\nAssistant: {result.final_output}\n")
                logger.info("Assistant: %s", result.final_output)
            except Exception as e:
                logger.exception("Runner error")
                print(f"\nError: {e}\n")


if __name__ == "__main__":
    asyncio.run(main())
