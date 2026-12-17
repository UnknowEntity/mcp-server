import sys
from contextlib import asynccontextmanager
from typing import Annotated

import uvicorn
from mcp.server import MCPServer
from pydantic import Field
from starlette.middleware.cors import CORSMiddleware


@asynccontextmanager
async def app_lifespan(server: MCPServer):
    # Runs when the server starts
    print("MCP Server started!", file=sys.stderr, flush=True)
    yield
    # Runs when the server stops
    print("MCP Server shutting down...", file=sys.stderr, flush=True)


mcp = MCPServer("Game", lifespan=app_lifespan)


@mcp.tool()
def throw_dice(
    number_of_dice: Annotated[int, Field(description="Number of dice to throw.")],
) -> list[int]:
    """Throw a number of dice and return the individual results."""
    import random

    result = [random.randint(1, 6) for _ in range(number_of_dice)]
    print(result)
    return result


app = mcp.streamable_http_app()

# Wrap with CORS for browser-based clients (like MCP Inspector)
app = CORSMiddleware(
    app,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["Mcp-Session-Id"],
)

if __name__ == "__main__":
    # Runs over stdio by default
    print("Starting the MCP server...")
    uvicorn.run(app, host="127.0.0.1", port=3001)
