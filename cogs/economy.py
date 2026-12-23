import discord, random
from discord.ext import commands
from config import *
from emojis import E
from utils.database import *
from cogs.panel import embed

class Economy(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @commands.command(aliases=["bal", "balance"])
    async def saldo(self, ctx, user: discord.Member = None):
        user = user or ctx.author
        s = get_saldo().get(str(user.id), 0)
        await ctx.send(embed=embed(f"{E('saldo')} SALDO", f"{user.mention}\n**{rp(s)}**", GOLD))

    @commands.command()
    async def daily(self, ctx):
        lvl = get_level(); uid = str(ctx.author.id)
        d = lvl.setdefault(uid, {"xp": 0, "level": 1, "last_daily": ""})
        if d.get("last_daily") == today_str():
            return await ctx.send(f"{E('error')} Daily udah diambil hari ini, besok lagi ya!")
        cfg = get_cfg(); reward = cfg.get("daily_reward", 100)
        d["last_daily"] = today_str(); save(LEVEL_FILE, lvl)
        saldo = get_saldo(); saldo[uid] = saldo.get(uid, 0) + reward; save(SALDO_FILE, saldo)
        await ctx.send(embed=embed(f"{E('promo')} DAILY", f"{ctx.author.mention} dapet **{rp(reward)}**!\nSaldo sekarang **{rp(saldo[uid])}**", GREEN))

    @commands.command(aliases=["lvl", "rank"])
    async def level(self, ctx, user: discord.Member = None):
        user = user or ctx.author
        d = get_level().get(str(user.id), {"xp": 0, "level": 1})
        await ctx.send(embed=embed(f"{E('sultan')} LEVEL", f"{user.mention}\nLevel **{d.get('level',1)}** • XP **{d.get('xp',0)}**", PURPLE))

    @commands.command(aliases=["topsultan", "lb", "leaderboard"])
    async def top(self, ctx):
        saldo = get_saldo()
        urut = sorted(saldo.items(), key=lambda x: x[1], reverse=True)[:10]
        if not urut:
            return await ctx.send("Belum ada sultan 😭")
        lines = []
        medal = ["🥇", "🥈", "🥉"]
        for n, (uid, s) in enumerate(urut, 1):
            m = medal[n-1] if n <= 3 else f"**#{n}**"
            lines.append(f"{m} <@{uid}> — **{rp(s)}**")
        await ctx.send(embed=embed(f"{E('sultan')} TOP SULTAN {SHOP_NAME}", "\n".join(lines), GOLD))

    @commands.Cog.listener()
    async def on_message(self, msg):
        if msg.author.bot or not msg.guild: return
        lvl = get_level(); uid = str(msg.author.id)
        d = lvl.setdefault(uid, {"xp": 0, "level": 1, "last_daily": ""})
        d["xp"] = d.get("xp", 0) + random.randint(5, 15)
        need = d.get("level", 1) * 100
        if d["xp"] >= need:
            d["xp"] -= need; d["level"] = d.get("level", 1) + 1
            await msg.channel.send(f"🎉 {msg.author.mention} naik ke **Level {d['level']}**!")
        save(LEVEL_FILE, lvl)

    @commands.Cog.listener()
    async def on_member_join(self, member):
        cfg = get_cfg(); reward = cfg.get("join_reward", 50)
        saldo = get_saldo(); saldo[str(member.id)] = saldo.get(str(member.id), 0) + reward; save(SALDO_FILE, saldo)

async def setup(bot):
    await bot.add_cog(Economy(bot))
