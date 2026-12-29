"""Read-only Discord message search tools. No Discord token required to query local index."""
import json
from dotenv import load_dotenv

load_dotenv()
from mcp.server.fastmcp import FastMCP
from db import search, channels, context, stats

mcp = FastMCP("Discord Materials Search")

@mcp.tool()
def search_messages(query: str, limit: int = 50, guild_id: str = "", author: str = "") -> str:
    """Search locally indexed Discord messages across authorized channels.
    Supports words, names, defective-material terms, RMA, pickup and collections.
    Matches any query word; results are latest-first. Verify pickup status against later conversation context.
    """
    return json.dumps(search(query, limit, guild_id or None, author or None), ensure_ascii=False)

@mcp.tool()
def list_channels() -> str:
    """List indexed Discord channels and how many messages were imported."""
    return json.dumps(channels(), ensure_ascii=False)

@mcp.tool()
def get_message_context(message_id: str, before: int = 10, after: int = 10) -> str:
    """Read nearby messages in a channel to verify pickup status and follow-ups."""
    return json.dumps(context(message_id, before, after), ensure_ascii=False)

@mcp.tool()
def get_index_status() -> str:
    """Report the locally indexed message count and newest message timestamp."""
    return json.dumps(stats(), ensure_ascii=False)

if __name__ == "__main__":
    mcp.run(transport="stdio")
