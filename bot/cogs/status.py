import asyncio
import logging
from typing import Any

import discord
from discord import app_commands
from discord.ext import commands, tasks

from bot.core.config import settings
from bot.core.status import get_status

logger = logging.getLogger(__name__)

SERVER_HOST = "Soushin-Server.aternos.me"
EMBED_COLOR = 0xFF4254


def _is_online(status: dict[str, Any]) -> bool:
    return bool(status.get("online"))

class Status(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    async def cog_load(self) -> None:
        self.update_status_vc.start()

    async def cog_unload(self) -> None:
        self.update_status_vc.cancel()

    @tasks.loop(minutes=15)
    async def update_status_vc(self) -> None:
        status_channel = self.bot.get_channel(settings.SERVER_STATUS_VC_ID)
        player_channel = self.bot.get_channel(settings.SERVER_PLAYER_VC_ID)

        if not isinstance(status_channel, discord.VoiceChannel):
            logger.warning(
                "Server Status voice channel %s not found.",
                settings.SERVER_STATUS_VC_ID,
            )
            return

        if not isinstance(player_channel, discord.VoiceChannel):
            logger.warning(
                "Player count voice channel %s not found.",
                settings.SERVER_PLAYER_VC_ID,
            )
            return

        status = await asyncio.to_thread(get_status)
        if status is None:
            logger.warning("Failed to fetch Minecraft server status.")
            return

        if _is_online(status):
            online_players = status.get("onlinePlayers", 0)
            new_name_status = "Server Status: 🟢 Online"
            new_name_players = f"Players: {online_players}"
        else:
            new_name_status = "Server Status: 🔴 Offline"
            new_name_players = "Players: Server Not Online"

        if status_channel.name != new_name_status:
            try:
                await status_channel.edit(name=new_name_status)
            except discord.HTTPException as exc:
                logger.error("Failed to update status voice channel: %s", exc)

        if player_channel.name != new_name_players:
            try:
                await player_channel.edit(name=new_name_players)
            except discord.HTTPException as exc:
                logger.error("Failed to update player count voice channel: %s", exc)

    @update_status_vc.before_loop
    async def before_update_status_vc(self) -> None:
        await self.bot.wait_until_ready()

    @app_commands.command(name="minecraft-status", description="Minecraft Server Status")
    @app_commands.checks.has_role(settings.BPH_ROLE_ID)
    async def minecraft_status(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer()

        status = await asyncio.to_thread(get_status)
        if status is None:
            await interaction.followup.send("Failed to fetch server status.")
            return

        status_label = "🟢 Online" if _is_online(status) else "🔴 Offline"
        online_players = status.get("onlinePlayers", 0)
        max_players = status.get("maxPlayers", 20)
        players = status.get("players") or []
        player_list = ", ".join(players) if players else "No Players"

        description = "\n".join(
            [
                f"**Host:** {SERVER_HOST}",
                f"**Status:** {status_label}",
                f"**Player Count:** {online_players}/{max_players}",
                f"**Players:** {player_list}",
            ]
        )

        embed = discord.Embed(description=description, color=EMBED_COLOR)
        await interaction.followup.send(embed=embed)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Status(bot))
