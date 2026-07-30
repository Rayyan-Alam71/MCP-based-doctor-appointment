# filename for this file is postgres_llm_mcp.py

import asyncio
import logging
import os
from datetime import datetime

from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

load_dotenv()


logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# Reads OPENAI_API_KEY from the environment automatically.
# Set OPENAI_MODEL to override the default.
model_object = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4o"),
    api_key=os.getenv("OPENAI_API_KEY"),
)

SYSTEM_PROMPT = """You are a database assistant with access to a PostgreSQL
database through MCP tools provided by postgres-mcp.

You have dedicated tools for schema discovery (e.g. list_schemas, list_objects,
get_object_details / describe_table) as well as a SQL execution tool. Use the
schema tools to inspect tables and columns before writing a query if you are
not already sure of the structure — don't guess column names, and don't use
MySQL-only syntax like `SHOW TABLES` or `DESCRIBE <table>`.

This server may be running in "restricted" (read-only) or "unrestricted" mode.
If a write or DDL statement (INSERT/UPDATE/DELETE/CREATE/ALTER/DROP) fails with
a read-only transaction error, that means the server is in restricted mode —
tell the user plainly that this action requires unrestricted/write access
rather than retrying the same statement.

After you get results back, answer in plain language rather than dumping a
raw table unless the user asked for the raw data.
"""

server_params = StdioServerParameters(
    command="postgres-mcp",
    args=[
        os.getenv("DATABASE_URL"),
        "--access-mode",
        "unrestricted",  # "restricted" (read-only) or "unrestricted"
    ],
)


def file_output(txt: list):
    """Write the output to a file in the output/ directory"""
    directory = "output"
    if not os.path.exists(directory):
        os.makedirs(directory)

    date_label = datetime.now().strftime("%Y-%m-%d-%H-%M")
    with open(f"output/{date_label}.txt", "w", encoding="utf-8") as f:
        f.writelines(txt)
    logging.info(f"Output written to output/{date_label}.txt")


async def run_query(agent, history: list, query: str):
    """Run one query through the agent, keeping prior turns in `history`."""
    history.append({"role": "user", "content": query})

    collector = []
    final_message = None
    async for chunk in agent.astream(input={"messages": history}, stream_mode="values"):
        final_message = chunk["messages"][-1]
        logging.info(f"Received chunk: {final_message.content}")

    if final_message is not None:
        # Keep the agent's own reply in history so the next turn has context.
        history.append({"role": "assistant", "content": final_message.content})
        collector.append(f"{final_message.content}\n")

    file_output(collector)
    return "".join(collector)


async def chat_loop():
    print("\nMCP Client Started!")
    print("Type your queries or 'quit' to exit.")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            logging.info("Connection initialized")

            # Load tools and build the agent once, not on every query.
            tools = await load_mcp_tools(session)
            logging.info("Tools loaded")
            agent = create_react_agent(model_object, tools, prompt=SYSTEM_PROMPT)
            logging.info("Agent created")

            history: list = []

            while True:
                try:
                    query = str(input("\nQuery: ")).strip()

                    if query.lower() == "quit":
                        break

                    response = await run_query(agent, history, query)
                    print("\n" + response)

                except Exception as e:
                    print(f"\nError: {str(e)}")


# Ensure `uv` calls this function
def main():
    asyncio.run(chat_loop())


if __name__ == "__main__":
    main()