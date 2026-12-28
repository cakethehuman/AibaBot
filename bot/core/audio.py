# from dataclasses import dataclass
# import discord
# import yt_dlp

# YTDL_OPTIONS = {
#     "format": "bestaudio/best",
#     "noplaylist": True,
#     "quiet": True,
#     "no_warnings": True,
#     "default_search": "ytsearch",
# }

# FFMPEG_OPTIONS = {
#     "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
#     "options": "-vn",
# }


# @dataclass
# class Track:
#     title: str
#     webpage_url: str
#     duration: int | float | None = None
#     stream_url: str | None = None


# def _extract_entry(query: str) -> dict:
#     with yt_dlp.YoutubeDL(YTDL_OPTIONS) as ytdl:
#         info = ytdl.extract_info(query, download=False)
#     if not info:
#         raise ValueError("No media information returned.")
#     if "entries" in info:
#         entries = [entry for entry in info["entries"] if entry]
#         if not entries:
#             raise ValueError("No results found.")
#         return entries[0]
#     return info


# def fetch_track(query: str) -> Track:
#     entry = _extract_entry(query)
#     stream_url = entry.get("url")
#     if not stream_url:
#         raise ValueError("Could not retrieve audio stream URL.")
#     return Track(
#         title=entry.get("title", "Unknown track"),
#         webpage_url=entry.get("webpage_url") or query,
#         duration=entry.get("duration"),
#         stream_url=stream_url,
#     )


# def fetch_stream_url(webpage_url: str) -> str:
#     entry = _extract_entry(webpage_url)
#     stream_url = entry.get("url")
#     if not stream_url:
#         raise ValueError("Could not retrieve audio stream URL.")
#     return stream_url


# def create_audio_source(stream_url: str) -> discord.FFmpegOpusAudio:
#     return discord.FFmpegOpusAudio(stream_url, **FFMPEG_OPTIONS)
