import discord
from discord.ext import commands
from config import *
from emojis import E
from utils.database import *
from cogs.panel import embed

class Admin(commands.Cog):
    def __init__(self, bot): self.bot = bot

    async def cog_check(self, ctx):
        return is_admin(ctx.author)

    @commands.command()
    async def buka(self, ctx):
        cfg = get_cfg(); cfg["shop_status"] = "open"; save(CFG_FILE, cfg)
        await ctx.send(embed=embed(f"{E('open')} TOKO BUKA", f"{SHOP_NAME} udah buka! Gas order 🎀", GREEN))

    @commands.command()
    async def tutup(self, ctx, *, alasan=""):
        cfg = get_cfg(); cfg["shop_status"] = "close"; cfg["status_reason"] = alasan; save(CFG_FILE, cfg)
        await ctx.send(embed=embed(f"{E('close')} TOKO TUTUP", alasan or "Sampai jumpa besok!", RED))

    @commands.command()
    async def setstock(self, ctx, kategori, jumlah: int):
        stock = get_stock(); stock[kategori.lower()] = jumlah; save(STOCK_FILE, stock)
        await ctx.send(f"{E('stock')} Stock **{kategori}** = **{jumlah}**")

    @commands.command()
    async def addstock(self, ctx, kategori, jumlah: int):
        stock = get_stock(); k = kategori.lower()
        stock[k] = stock.get(k, 0) + jumlah; save(STOCK_FILE, stock)
        await ctx.send(f"{E('stock')} Stock **{k}** sekarang **{stock[k]}**")

    @commands.command()
    async def addsaldo(self, ctx, user: discord.Member, jumlah: int):
        saldo = get_saldo(); saldo[str(user.id)] = saldo.get(str(user.id), 0) + jumlah; save(SALDO_FILE, saldo)
        await ctx.send(f"{E('saldo')} Saldo {user.mention} +{rp(jumlah)} = **{rp(saldo[str(user.id)])}**")

    @commands.command()
    async def setsaldo(self, ctx, user: discord.Member, jumlah: int):
        saldo = get_saldo(); saldo[str(user.id)] = jumlah; save(SALDO_FILE, saldo)
        await ctx.send(f"{E('saldo')} Saldo {user.mention} = **{rp(jumlah)}**")

    @commands.command()
    async def announce(self, ctx, *, teks):
        await ctx.message.delete()
        await ctx.send(embed=embed(f"{E('promo')} PENGUMUMAN", teks, GOLD))

    @commands.command()
    async def setbanner(self, ctx, url):
        cfg = get_cfg(); cfg["banner"] = url; save(CFG_FILE, cfg)
        await ctx.send(embed=embed("Banner diganti", url))

    @commands.command()
    async def setqris(self, ctx, url):
        p = get_pay(); p["qris_url"] = url; save(PAY_FILE, p)
        await ctx.send(f"{E('pay')} QRIS diganti!")

async def setup(bot):
    await bot.add_cog(Admin(bot))
