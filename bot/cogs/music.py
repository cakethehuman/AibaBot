# import asyncio
# from collections import defaultdict, deque
# import logging

# import discord
# from discord import app_commands
# from discord.ext import commands

# from bot.core.config import settings

# from bot.core.audio import (
#     Track,
#     create_audio_source,
#     fetch_stream_url,
#     fetch_track,
# )

# logger = logging.getLogger(__name__)

# class Music(commands.Cog):
#     def __init__(self, bot: commands.Bot):
#         self.bot = bot
#         self.queues: dict[int, deque[Track]] = defaultdict(deque)

#     async def _send(
#         self,
#         channel: discord.abc.Messageable | None,
#         content: str,
#         interaction: discord.Interaction | None = None,
#     ) -> None:
#         if interaction is not None:
#             await interaction.followup.send(content)
#         elif channel is not None:
#             await channel.send(content)

#     async def _play_next(
#         self,
#         guild: discord.Guild,
#         channel: discord.abc.Messageable | None,
#         interaction: discord.Interaction | None = None,
#     ) -> None:
#         vc = guild.voice_client
#         if not isinstance(vc, discord.VoiceClient) or not vc.is_connected():
#             self.queues[guild.id].clear()
#             return

#         if not self.queues[guild.id]:
#             return

#         track = self.queues[guild.id].popleft()

#         try:
#             stream_url = track.stream_url or await asyncio.to_thread(
#                 fetch_stream_url, track.webpage_url
#             )
#             source = create_audio_source(stream_url)
#         except Exception as exc:
#             logger.exception("Failed to prepare track %s", track.title)
#             await self._send(
#                 channel, f"Could not play **{track.title}**: {exc}", interaction
#             )
#             await self._play_next(guild, channel)
#             return

#         def after_playback(error: Exception | None) -> None:
#             if error:
#                 logger.error("Playback error in guild %s: %s", guild.id, error)
#             asyncio.run_coroutine_threadsafe(
#                 self._play_next(guild, channel), self.bot.loop
#             )

#         vc.play(source, after=after_playback)
#         await self._send(channel, f"Now playing: **{track.title}**", interaction)

#     @app_commands.command(name="play", description="Play music")
#     @app_commands.describe(query="Song title or youtube link")
#     @app_commands.guild_only()
#     async def play(self, interaction: discord.Interaction, query: str):
#         if not interaction.guild or not isinstance(interaction.user, discord.Member):
#             return

#         if not interaction.user.voice or not interaction.user.voice.channel:
#             await interaction.response.send_message(
#                 "Join a voice channel first.", ephemeral=True
#             )
#             return

#         await interaction.response.defer()

#         target_channel = interaction.user.voice.channel
#         vc = interaction.guild.voice_client

#         try:
#             if not isinstance(vc, discord.VoiceClient):
#                 vc = await target_channel.connect()
#             elif vc.channel != target_channel:
#                 await vc.move_to(target_channel)
#         except Exception as exc:
#             logger.exception("Voice connection failed in guild %s", interaction.guild.id)
#             await interaction.followup.send(f"Could not join voice channel: {exc}")
#             return

#         try:
#             track = await asyncio.to_thread(fetch_track, query)
#         except Exception as exc:
#             logger.warning("Track lookup failed for %r: %s", query, exc)
#             await interaction.followup.send(f"Could not load track: {exc}")
#             return

#         if vc.is_playing() or vc.is_paused():
#             track.stream_url = None
#             self.queues[interaction.guild.id].append(track)
#             await interaction.followup.send(f"Added to queue: **{track.title}**")
#             return

#         text_channel = (
#             interaction.channel
#             if isinstance(interaction.channel, discord.abc.Messageable)
#             else None
#         )
#         self.queues[interaction.guild.id].append(track)
#         await self._play_next(interaction.guild, text_channel, interaction)


# async def setup(bot: commands.Bot):
#     await bot.add_cog(Music(bot))
