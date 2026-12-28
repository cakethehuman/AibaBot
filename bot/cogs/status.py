import asyncio
import io
import logging
from typing import Any

import discord
from discord import app_commands
from discord.ext import commands, tasks

from bot.core.config import settings
from bot.core.status import get_status

logger = logging.getLogger(__name__)


def _is_online(data: dict[str, Any]) -> bool:
    if not data.get("online"):
        return False

    players = data.get("players") or {}
    version = data.get("version") or {}
    motd = ((data.get("motd") or {}).get("clean") or "").lower()
    version_name = (version.get("name_clean") or "").lower()

    if (
        players.get("max", 0) == 0
        or version.get("protocol", -1) < 0
        or "offline" in motd
        or "offline" in version_name
    ):
        return False

    return True


class Status(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    async def cog_load(self) -> None:
        self.update_status_vc.start()

    async def cog_unload(self) -> None:
        self.update_status_vc.cancel()

    @tasks.loop(minutes=15)
    async def update_status_vc(self) -> None:
        target_channel = self.bot.get_channel(settings.PLAYER_COUNT_VC_ID)
        if not isinstance(target_channel, discord.VoiceChannel):
            logger.warning("Player count voice channel %s not found.", settings.PLAYER_COUNT_VC_ID)
            return

        text, _ = await asyncio.to_thread(get_status)
        if text is None:
            logger.warning("Failed to fetch Minecraft server status.")
            return

        if _is_online(text):
            online_players = (text.get("players") or {}).get("online", 0)
            new_name = f"Server Status: 🟢 Online ({online_players})"
        else:
            new_name = "Server Status: 🔴 Offline"

        if target_channel.name != new_name:
            try:
                await target_channel.edit(name=new_name)
            except discord.HTTPException as exc:
                logger.error("Failed to update status voice channel: %s", exc)

    @update_status_vc.before_loop
    async def before_update_status_vc(self) -> None:
        await self.bot.wait_until_ready()

    @app_commands.command(name="minecraft-status", description="Minecraft Server Status")
    @app_commands.checks.has_role(settings.BPH_ROLE_ID)
    async def minecraft_status(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer()

        text, image = await asyncio.to_thread(get_status)
        if text is None:
            await interaction.followup.send("Failed to fetch server status.")
            return

        online = _is_online(text)
        host = text.get("host", "Unknown")
        players = text.get("players") or {}
        status_line = (
            f"🟢 Online ({players.get('online', 0)}/{players.get('max', 0)})"
            if online
            else "🔴 Offline"
        )

        embed = discord.Embed(
            description=f"Host: {host}\nStatus: {status_line}",
            color=16727604,
        )

        if image is not None:
            file = discord.File(fp=io.BytesIO(image), filename="status.png")
            embed.set_image(url="attachment://status.png")
            await interaction.followup.send(embed=embed, file=file)
        else:
            await interaction.followup.send(embed=embed)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Status(bot))
