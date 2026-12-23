import discord
from discord.ext import commands
from config import *
from emojis import E, PE
from utils.database import *

def embed(title, desc="", color=PINK):
    cfg = get_cfg()
    e = discord.Embed(title=title, description=desc, color=color)
    e.set_image(url=cfg.get("banner", BANNER))
    e.set_footer(text=f"{cfg.get('shop_name', SHOP_NAME)} • {now_str()}")
    return e

class PricelistSelect(discord.ui.Select):
    def __init__(self):
        pl = get_pl()
        opts = []
        for k, v in list(pl.items())[:25]:
            opts.append(discord.SelectOption(label=v.get("title", k)[:100], value=k, emoji=PE(k) if k in ["vilog","send","payout","nitro","serverboost","limited","offsale","robloxplus","jasabot","jasasetup","perbaikidc"] else "🏷️"))
        super().__init__(placeholder="Pilih kategori pricelist...", options=opts, custom_id="mipi_pl_select")
    async def callback(self, i: discord.Interaction):
        pl = get_pl(); stock = get_stock()
        v = pl.get(self.values[0], {})
        s = stock.get(self.values[0], 0)
        status = f"{E('ready')} Ready" if s > 0 else f"{E('habis')} Habis"
        e = embed(f"{E(self.values[0])} {v.get('title','Pricelist')}", f"{v.get('items','-')}\n\n**Stock:** {s} • {status}")
        await i.response.send_message(embed=e, ephemeral=True)

class PricelistView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(PricelistSelect())

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Buat Tiket", emoji="🎫", style=discord.ButtonStyle.success, custom_id="mipi_ticket_btn")
    async def buat(self, i: discord.Interaction, b: discord.ui.Button):
        cfg = get_cfg()
        if cfg.get("shop_status") == "close":
            return await i.response.send_message(f"{E('close')} Toko lagi tutup. Buka {cfg.get('open_time')} - {cfg.get('close_time')} WITA", ephemeral=True)
        for ch in i.guild.text_channels:
            if ch.topic == f"ticket-{i.user.id}":
                return await i.response.send_message(f"Kamu sudah punya tiket: {ch.mention}", ephemeral=True)
        cat = i.guild.get_channel(TICKET_CATEGORY_ID)
        overwrites = {i.guild.default_role: discord.PermissionOverwrite(view_channel=False), i.user: discord.PermissionOverwrite(view_channel=True, send_messages=True), i.guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)}
        num = next_counter(TICKET_FILE)
        ch = await i.guild.create_text_channel(f"ticket-{num:04d}-{i.user.name}"[:90], category=cat, overwrites=overwrites, topic=f"ticket-{i.user.id}")
        e = embed(f"{E('ticket')} Tiket #{num:04d}", f"Halo {i.user.mention}!\nTulis produk yang mau dibeli + username Roblox kamu.\nAdmin bakal bales secepatnya, jangan spam ya 🎀")
        await ch.send(embed=e, view=CloseTicketView())
        await i.response.send_message(f"Tiket dibuat: {ch.mention}", ephemeral=True)

class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Tutup Tiket", emoji="🔒", style=discord.ButtonStyle.danger, custom_id="mipi_close_btn")
    async def tutup(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.send_message("Tiket ditutup dalam 5 detik...")
        import asyncio; await asyncio.sleep(5)
        await i.channel.delete()

class Panel(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @commands.command()
    async def pricelist(self, ctx):
        e = embed(f"{E('pricelist')} PRICELIST {SHOP_NAME}", "Pilih kategori di dropdown bawah buat liat harga 👇")
        await ctx.send(embed=e, view=PricelistView())

    @commands.command()
    async def ticketpanel(self, ctx):
        if not is_admin(ctx.author): return
        e = embed(f"{E('ticket')} PUSAT TIKET", "Mau order? Klik tombol di bawah buat bikin tiket.\n**Jangan DM admin**, semua transaksi lewat tiket biar aman.")
        await ctx.send(embed=e, view=TicketView())

    @commands.command()
    async def pay(self, ctx):
        p = get_pay()
        e = embed(f"{E('pay')} PEMBAYARAN", f"**QRIS {p.get('qris_name', SHOP_NAME)}**\n{p.get('note','')}", BLUE)
        e.set_image(url=p.get("qris_url", BANNER))
        await ctx.send(embed=e)

    @commands.command()
    async def stock(self, ctx):
        stock = get_stock(); pl = get_pl()
        lines = []
        for k, v in pl.items():
            s = stock.get(k, 0)
            lines.append(f"{E(k)} **{v.get('title',k)}**: {s} {'✅' if s>0 else '❌ Habis'}")
        await ctx.send(embed=embed(f"{E('stock')} STOCK {SHOP_NAME}", "\n".join(lines) or "Kosong"))

async def setup(bot):
    bot.add_view(PricelistView()); bot.add_view(TicketView()); bot.add_view(CloseTicketView())
    await bot.add_cog(Panel(bot))
