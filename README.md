# Discord Materials MCP (read-only)

A Python + SQLite message index and MCP server for authorized Discord channels. Designed to help identify defective materials, RMA returns, and pending pickups, with links to source messages.

**Security:** Use a real Discord bot installed by a server admin. Never automate a personal user token ("self-bot"), publish a bot token, or upload company messages to a public repository. The bot sees only channels where it has been granted access. Ask the server owner before indexing company data. No send/delete tools are included.

## Windows PowerShell setup

```powershell
git clone https://github.com/Nyaw1212/discrodmcp.git
cd discrodmcp
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

In `.env`, set `DISCORD_BOT_TOKEN` and preferably the Mayer server ID in `DISCORD_GUILD_IDS`. Obtain the token from the Discord Developer Portal's **Bot** page; enable **Message Content Intent** in its privileged intents. An administrator must install the bot with **View Channels** and **Read Message History** in the relevant channels. Keep `.env` private.

One-time import (default most recent 500 messages per accessible text channel):

```powershell
.\.venv\Scripts\python.exe discord_sync.py
```

Repeat that command to update the index. This initial version does not perform continuous sync, does not import private threads or forum posts, and does not inspect image contents. Older messages beyond the limit are not indexed. A message can be found only if already imported and accessible to the bot.

Test the MCP stdio server:

```powershell
.\.venv\Scripts\python.exe mcp_server.py
```

It will appear idle: this is correct because it communicates over standard input/output with an MCP client. Press Ctrl+C to stop. To test interactively, use MCP Inspector:

```powershell
npx -y @modelcontextprotocol/inspector .\.venv\Scripts\python.exe mcp_server.py
```

## MCP client configuration

For an MCP client that supports stdio, configure its command as the **absolute path** to `.venv\Scripts\python.exe` and its argument as the **absolute path** to `mcp_server.py`. Example for a clone at `C:\Users\YourName\discrodmcp`:

```json
{
  "mcpServers": {
    "discord-materials": {
      "command": "C:\\Users\\YourName\\discrodmcp\\.venv\\Scripts\\python.exe",
      "args": ["C:\\Users\\YourName\\discrodmcp\\mcp_server.py"],
      "env": {"DISCORD_DB_PATH": "C:\\Users\\YourName\\discrodmcp\\discord.db"}
    }
  }
}
```

For ChatGPT Desktop, use its supported local MCP plugin install flow when available to your account. The `.mcp.json` in this repo is a reference for compatible clients and is **not**, by itself, a ChatGPT installation. See the official [ChatGPT plugin guidance](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt).

## Search behavior

Call `list_channels`, `search_messages`, `get_message_context`, and `get_index_status`. The database stores messages and attachment URLs locally. Search is simple case-insensitive keyword matching (OR across words), not semantic AI search. Do not conclude a material is pending without checking subsequent messages for completion. Source links are returned in `jump_url`.

## Limitations

- This MVP indexes **up to N latest messages per accessible text channel** at each sync; it does not index forum threads or private thread histories.
- It is **not live**; rerun `discord_sync.py` to refresh. Searches cover the locally indexed data only.
- It does not retrieve image contents or analyze attached photos.
- Discord permissions apply. It cannot search private employee DMs.
- Keep the repo public only for source code, never for secrets or the message database.
