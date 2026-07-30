"""
Doctor Appointment & Reporting Assistant - Backend Main Application

This FastAPI application exposes a /chat endpoint that uses the MCPClient class
(from mcp_class.py) to handle appointment-related queries. Each request creates
its own MCP session and agent.
"""

import asyncio
import sys
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

# Import our MCP client class
from mcp_class import MCPClient

# Initialize FastAPI app
app = FastAPI(
    title="Doctor Appointment & Reporting Assistant",
    description="MCP-powered chat interface for appointment scheduling and reporting",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class ChatRequest(BaseModel):
    query: str
    history: Optional[List[Dict[str, str]]] = None

class ChatResponse(BaseModel):
    response: str
    history: List[Dict[str, str]]

# Create a single MCPClient instance (stateless, safe to reuse)
mcp_client = MCPClient()

@app.get("/")
async def root():
    """Root endpoint for health check"""
    return {
        "message": "Doctor Appointment & Reporting Assistant MCP Server",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint - always healthy if server is running"""
    return {"status": "healthy"}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Chat endpoint for appointment-related queries.

    Args:
        request: Contains the user's query and optional conversation history

    Returns:
        ChatResponse: The agent's response and updated conversation history
    """
    try:
        # Use provided history or start with empty list
        history = request.history if request.history is not None else []

        # Process the query using the MCP client (creates new session each call)
        response, updated_history = await mcp_client.process_query(
            query=request.query,
            history=history
        )

        # Return response and updated history
        return ChatResponse(
            response=response,
            history=updated_history
        )
    except Exception as e:
        # Log the error (in a real app, use proper logging)
        print(f"Error processing chat request: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    # Set event loop policy for Windows if needed
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("RELOAD", "True").lower() == "true"
    )