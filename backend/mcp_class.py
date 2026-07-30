"""
MCP Client class for handling PostgreSQL database interactions via MCP.
Each request creates its own MCP session and agent.
"""

import asyncio
import logging
import os
from typing import List, Dict, Any, Optional

from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

load_dotenv()

# Logging configuration
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# LLM model object (shared across instances)
model_object = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL", "gpt-4o"),
    api_key=os.getenv("OPENAI_API_KEY"),
)

# System prompt for the agent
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

# Server parameters for connecting to the PostgreSQL MCP server
server_params = StdioServerParameters(
    command="postgres-mcp",
    args=[
        os.getenv("DATABASE_URL"),
        "--access-mode",
        "unrestricted",  # "restricted" (read-only) or "unrestricted"
    ],
)


class MCPClient:
    """
    MCP client that creates a new session and agent for each request.
    """

    async def process_query(
        self, query: str, history: Optional[List[Dict[str, str]]] = None
    ) -> tuple[str, List[Dict[str, str]]]:
        """
        Process a single query using a fresh MCP session and agent.

        Args:
            query: The user's query string.
            history: Optional list of conversation history dicts with 'role' and 'content'.

        Returns:
            Tuple of (response string, updated history list).
        """
        if history is None:
            history = []

        # Add user query to history
        history.append({"role": "user", "content": query})

        try:
            # Create a new MCP session for this request
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    logger.info("MCP connection initialized for request")

                    # Load tools and create agent for this session
                    tools = await load_mcp_tools(session)
                    logger.info(f"Loaded {len(tools)} tools")
                    agent = create_react_agent(
                        model_object, tools, prompt=SYSTEM_PROMPT
                    )
                    logger.info("Agent created")

                    # Run the query through the agent
                    collector = []
                    final_message = None
                    async for chunk in agent.astream(
                        input={"messages": history}, stream_mode="values"
                    ):
                        final_message = chunk["messages"][-1]
                        logger.info(f"Received chunk: {final_message.content}")

                    if final_message is not None:
                        # Append agent's response to history
                        history.append(
                            {"role": "assistant", "content": final_message.content}
                        )
                        collector.append(f"{final_message.content}\n")

                    response = "".join(collector)
                    logger.info("Query processed successfully")
                    return response.strip(), history

        except Exception as e:
            logger.error(f"Error processing query: {e}")
            # Re-raise the exception to be handled by the caller
            raise