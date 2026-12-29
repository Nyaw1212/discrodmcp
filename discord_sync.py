"""One-shot historical synchronization for channels an authorized bot can read."""
import asyncio
import json
import os

import discord
from dotenv import load_dotenv
from db import upsert_messages, stats

load_dotenv()
token = os.getenv("DISCORD_BOT_TOKEN")
if not token:
    raise SystemExit("Missing DISCORD_BOT_TOKEN in local .env")
allowed = {x.strip() for x in os.getenv("DISCORD_GUILD_IDS", "").split(",") if x.strip()}
limit = max(1, int(os.getenv("DISCORD_HISTORY_LIMIT", "500")))

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

def serialize(m):
    return {
        "id": str(m.id), "guild_id": str(m.guild.id), "guild_name": m.guild.name,
        "channel_id": str(m.channel.id), "channel_name": str(m.channel),
        "author_id": str(m.author.id), "author_name": str(m.author),
        "created_at": m.created_at.isoformat(),
        "edited_at": m.edited_at.isoformat() if m.edited_at else None,
        "content": m.content or "", "jump_url": m.jump_url,
        "reply_to_id": str(m.reference.message_id) if m.reference and m.reference.message_id else None,
        "attachments": json.dumps([{"filename": a.filename, "url": a.url} for a in m.attachments]),
    }

@client.event
async def on_ready():
    try:
        print(f"Connected as {client.user}. Guilds visible: {len(client.guilds)}")
        for guild in client.guilds:
            if allowed and str(guild.id) not in allowed:
                continue
            print(f"\nServer: {guild.name} ({guild.id})")
            for channel in guild.channels:
                if not isinstance(channel, (discord.TextChannel, discord.ForumChannel)):
                    continue
                if not isinstance(channel, discord.TextChannel):
                    print(f"  SKIP forum {channel.name}; threads require separate synchronization")
                    continue
                permissions = channel.permissions_for(guild.me)
                if not (permissions.view_channel and permissions.read_message_history):
                    continue
                try:
                    messages = [serialize(m) async for m in channel.history(limit=limit, oldest_first=False)]
                    if messages:
                        upsert_messages(messages)
                    print(f"  #{channel.name}: {len(messages)} messages")
                except (discord.Forbidden, discord.HTTPException) as exc:
                    print(f"  SKIP #{channel.name}: {exc}")
        print("\nFinished:", stats())
    finally:
        await client.close()

client.run(token, log_handler=None)
