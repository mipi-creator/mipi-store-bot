import discord
from discord.ext import commands
from config import *
from emojis import E
from utils.database import *
from cogs.panel import embed

class Order(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @commands.command()
    async def done(self, ctx, buyer: discord.Member, nominal: int, *, produk):
        if not is_admin(ctx.author): return
        orders = get_orders()
        orders.append({"buyer": buyer.id, "nominal": nominal, "produk": produk, "admin": ctx.author.id, "tanggal": now_str()})
        save(ORDER_FILE, orders)

        # catat ke saldo / top sultan
        saldo = get_saldo()
        saldo[str(buyer.id)] = saldo.get(str(buyer.id), 0) + nominal
        save(SALDO_FILE, saldo)

        num = next_counter(VOUCH_FILE)
        e = embed(f"{E('done')} TRANSAKSI SELESAI #{num:04d}",
            f"{E('buyer')} **Buyer:** {buyer.mention}\n"
            f"{E('produk')} **Produk:** {produk}\n"
            f"{E('nominal')} **Nominal:** {rp(nominal)}\n"
            f"{E('admin')} **Admin:** {ctx.author.mention}\n"
            f"{E('tanggal')} **Tanggal:** {now_str()}\n\n"
            f"Makasih udah order di {SHOP_NAME} 🎀", GREEN)
        await ctx.send(embed=e)

        ch = self.bot.get_channel(VOUCH_CHANNEL_ID)
        if ch: await ch.send(embed=e)
        try:
            await buyer.send(embed=embed(f"{E('vouch')} Makasih udah order!", f"Produk: **{produk}**\nNominal: **{rp(nominal)}**\nDitunggu order berikutnya di {SHOP_NAME} 🎀", GREEN))
        except: pass

    @commands.command()
    async def rep(self, ctx, user: discord.Member, *, alasan="Pelayanan bagus"):
        if user.id == ctx.author.id:
            return await ctx.send(f"{E('error')} Gak bisa rep diri sendiri 😭")
        num = next_counter(REP_FILE)
        e = embed(f"{E('reputation')} REPUTASI #{num:04d}",
            f"{ctx.author.mention} ➜ {user.mention}\n⭐⭐⭐⭐⭐\n\"{alasan}\"", GOLD)
        await ctx.send(embed=e)
        ch = self.bot.get_channel(REPUTATION_CHANNEL_ID)
        if ch: await ch.send(embed=e)

    @commands.command()
    async def promo(self, ctx):
        promos = [p for p in get_promo() if p.get("active")]
        if not promos:
            return await ctx.send(f"{E('promo')} Lagi gak ada promo, pantengin terus ya!")
        lines = [f"**{p['code']}** — {p.get('desc','')} (-{p.get('disc',0)}%)" for p in promos]
        await ctx.send(embed=embed(f"{E('promo')} PROMO AKTIF", "\n".join(lines), GOLD))

async def setup(bot):
    await bot.add_cog(Order(bot))
