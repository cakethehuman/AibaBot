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
        if self.sent_startup:
            return

        target_channel = self.bot.get_channel(SPAM_CHANNEL_ID)
        if target_channel:
            await target_channel.send("Bot is online!")
            self.sent_startup = True
    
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
            await message.delete()
            await spam_list_channel.send(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(Spam(bot))
