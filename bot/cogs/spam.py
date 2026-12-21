import logging

import discord
from discord.ext import commands

from bot.core.config import settings

logger = logging.getLogger(__name__)

SPAM_CHANNEL_ID = settings.TARGET_CHANNEL_SPAM_ID
SPAM_CHANNEL_LIST_ID = settings = settings.TARGET_CHANNEL_SPAM_LIST_ID

class Spam(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_ready(self):
        
        target_channel = self.bot.get_channel(SPAM_CHANNEL_ID)
        
        recent_messages = [msg async for msg in target_channel.history(limit=5)]
        already_sent = any(msg.author == self.bot.user for msg in recent_messages)
        if not already_sent:
            embed = discord.Embed(
                title="JANGAN KIRIM PESAN/CHAT DI CHANNEL INI!/DONT CHAT HERE!",
                description="Channel ini digunakan untuk menangkap spam. Siapapun yang mengirim pesan/chat di sini akan di kick", 
                color=16727604)
            await target_channel.send(embed=embed)
    
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        server = message.guild
        
        spam_channel = self.bot.get_channel(SPAM_CHANNEL_ID)
        spam_list_channel = self.bot.get_channel(SPAM_CHANNEL_LIST_ID)

        if spam_channel or spam_list_channel is None:
            try:
                spam_channel = self.bot.get_channel(SPAM_CHANNEL_ID)
                spam_list_channel = self.bot.get_channel(SPAM_CHANNEL_LIST_ID)
            except Exception as e:
                logger.info(f"error : {e}")
                return
        
        if message.author.bot:
            return 
        
        embed = discord.Embed(
            description= f"{message.author.name} has been kicked for spamming",
            color=16727604
            )
        
        embed.set_author(name=server.name, icon_url=server.icon.url)
        embed.set_thumbnail(url = server.icon.url)
        embed.set_footer(
            text=f"Jangan chat di sini entar kena kick",
        )
        
        if message.channel.id == SPAM_CHANNEL_ID:
            await message.author.kick(reason="Spamming/Sending sus links")
            await message.delete()
            await spam_list_channel.send(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(Spam(bot))
