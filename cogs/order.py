import discord
from discord.ext import commands
from config import *
from emojis import E
from utils.database import *
from cogs.panel import embed

class Order(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @commands.command()
    async def rep(self, ctx, user: discord.Member, *, alasan="Pelayanan bagus"):
        if user.id == ctx.author.id:
            return await ctx.send(f"{E('error')} Gak bisa rep diri sendiri")
        num = next_counter(REP_FILE)
        e = embed(f"{E('reputation')} REPUTASI #{num:04d}",
            f"{ctx.author.mention} ➜ {user.mention}\n{E('vouch') * 5}\n\"{alasan}\"", GOLD)
        await ctx.send(embed=e)
        ch = self.bot.get_channel(REPUTATION_CHANNEL_ID)
        if ch: await ch.send(embed=e)

async def setup(bot):
    await bot.add_cog(Order(bot))
