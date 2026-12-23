import discord, random, string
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

def buat_id():
    return "MIPI-INV" + "".join(random.choices(string.digits, k=20))

class FormUlasan(discord.ui.Modal):
    ulasan = discord.ui.TextInput(label="Ulasan / Testimoni (Opsional)", style=discord.TextStyle.paragraph, placeholder="Tuliskan testimoni atau kepuasan Anda berbelanja di sini...", required=False, max_length=1000)
    def __init__(self, bot, buyer, produk, nominal, id_order, rating, admin):
        super().__init__(title=f"Beri Ulasan ({rating} Bintang)")
        self.bot, self.buyer, self.produk = bot, buyer, produk
        self.nominal, self.id_order, self.rating, self.admin = nominal, id_order, rating, admin
    async def on_submit(self, i: discord.Interaction):
        bintang = E('vouch') * self.rating
        teks = self.ulasan.value or "-"
        num = next_counter(VOUCH_FILE)
        e = embed(f"{E('vouch')} TESTIMONI #{num:04d}",
            f"{E('buyer')} **Buyer:** {self.buyer.mention}\n{E('ticket')} **ID Order:** `{self.id_order}`\n{E('produk')} **Produk:** {self.produk}\n{E('nominal')} **Nominal:** {rp(self.nominal)}\n{E('reputation')} **Rating:** {bintang} ( {self.rating} / 5 )\n{E('sultan')} *\"{teks}\"*\n{E('admin')} **Admin:** {self.admin.mention}\n{E('tanggal')} **Tanggal:** {now_str()}\n\nMakasih udah order di {SHOP_NAME} {E('toko')}", PINK)
        ch = self.bot.get_channel(VOUCH_CHANNEL_ID)
        if ch: await ch.send(embed=e)
        await i.response.send_message(embed=embed(f"{E('done')} Terima Kasih Atas Rating Anda!",
            f"• **ID Order:** `{self.id_order}`\n• **Produk:** {self.produk}\n• **Rating Anda:** {bintang} ( {self.rating} / 5 )\n• {E('sultan')} *\"{teks}\"*\n\nTestimoni Anda telah berhasil dikirimkan ke channel server. Semoga puas berbelanja bersama kami! {E('vouch')}\n\n*Simpan **ID Order** di atas untuk ditunjukkan saat klaim garansi.*", PINK), ephemeral=True)

class TombolRating(discord.ui.View):
    def __init__(self, bot, buyer, produk, nominal, id_order, admin):
        super().__init__(timeout=None)
        self.bot, self.buyer, self.produk = bot, buyer, produk
        self.nominal, self.id_order, self.admin = nominal, id_order, admin
        for n in range(1, 6):
            tombol = discord.ui.Button(label=str(n), emoji=PE('vouch'), style=discord.ButtonStyle.secondary)
            tombol.callback = self.buat_callback(n)
            self.add_item(tombol)
    def buat_callback(self, rating):
        async def callback(i: discord.Interaction):
            if i.user.id != self.buyer.id:
                return await i.response.send_message(f"Rating ini cuma buat buyer-nya yaa {E('toko')}", ephemeral=True)
            await i.response.send_modal(FormUlasan(self.bot, self.buyer, self.produk, self.nominal, self.id_order, rating, self.admin))
        return callback

class FormDone(discord.ui.Modal, title="Pesanan Selesai - Mipi Store"):
    produk = discord.ui.TextInput(label="Jenis Produk", placeholder="Contoh: Nitro 3 Bulan", required=True)
    nominal = discord.ui.TextInput(label="Nominal", placeholder="Contoh: 35000", required=True)
    catatan = discord.ui.TextInput(label="Catatan Tambahan (Opsional)", placeholder="-", required=False)
    def __init__(self, bot, buyer):
        super().__init__(); self.bot, self.buyer = bot, buyer
    async def on_submit(self, i: discord.Interaction):
        nominal = int("".join(c for c in self.nominal.value if c.isdigit()) or 0)
        if not nominal:
            return await i.response.send_message(f"{E('error')} Nominalnya angka aja yaa, contoh 35000", ephemeral=True)
        id_order = buat_id()
        orders = get_orders()
        orders.append({"id": id_order, "buyer": self.buyer.id, "nominal": nominal, "produk": self.produk.value, "admin": i.user.id, "tanggal": now_str()})
        save(ORDER_FILE, orders)
        saldo = get_saldo(); saldo[str(self.buyer.id)] = saldo.get(str(self.buyer.id), 0) + nominal; save(SALDO_FILE, saldo)
        e = embed(f"{E('done')} PESANAN SELESAI!",
            f"Halo {self.buyer.mention}, pesanan Anda pada tiket **#{i.channel.name}** telah diselesaikan oleh staff kami.\n\n{E('jualan')} **Rincian Layanan Pesanan Anda:**\n\n• **ID Order:** `{id_order}`\n• **Jenis Produk:** `{self.produk.value}`\n• **Nominal:** `{rp(nominal)}`\n• **Catatan Tambahan:**\n> {self.catatan.value or '-'}\n\nMohon berikan rating kepuasan Anda:\n\n{E('vouch')} *Berikan rating kepuasan Anda. Terima kasih telah berbelanja di {SHOP_NAME}!* {E('toko')}", PINK)
        view = TombolRating(self.bot, self.buyer, self.produk.value, nominal, id_order, i.user)
        try:
            await self.buyer.send(embed=e, view=view)
            await i.response.send_message(f"{E('done')} Done! Buyer udah di-DM buat kasih rating.", ephemeral=True)
            await i.channel.send(embed=e)
        except:
            await i.response.send_message(f"{E('error')} DM buyer ketutup, ratingnya aku taruh di tiket ini yaa", ephemeral=True)
            await i.channel.send(content=self.buyer.mention, embed=e, view=view)

class PricelistSelect(discord.ui.Select):
    def __init__(self):
        pl = get_pl()
        opts = [discord.SelectOption(label=v.get("title", k)[:100], value=k, emoji=PE(k)) for k, v in list(pl.items())[:25]]
        super().__init__(placeholder="Pilih kategori pricelist...", options=opts, custom_id="mipi_pl_select")
    async def callback(self, i: discord.Interaction):
        pl = get_pl(); stock = get_stock(); v = pl.get(self.values[0], {}); s = stock.get(self.values[0], 0)
        status = f"{E('ready')} Ready" if s > 0 else f"{E('habis')} Habis"
        await i.response.send_message(embed=embed(f"{E(self.values[0])} {v.get('title','Pricelist')}", f"{v.get('items','-')}\n\n**Stock:** {s} • {status}"), ephemeral=True)

class PricelistView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None); self.add_item(PricelistSelect())

async def buat_tiket(i: discord.Interaction):
    cfg = get_cfg()
    if cfg.get("shop_status") == "close":
        return await i.response.send_message(f"{E('close')} Toko lagi tutup. Buka {cfg.get('open_time')} - {cfg.get('close_time')} WITA", ephemeral=True)
    for ch in i.guild.text_channels:
        if (ch.topic or "").startswith(f"ticket-{i.user.id}"):
            return await i.response.send_message(f"Kamu sudah punya tiket: {ch.mention}", ephemeral=True)
    cat = i.guild.get_channel(TICKET_CATEGORY_ID)
    overwrites = {i.guild.default_role: discord.PermissionOverwrite(view_channel=False), i.user: discord.PermissionOverwrite(view_channel=True, send_messages=True), i.guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)}
    num = next_counter(TICKET_FILE)
    ch = await i.guild.create_text_channel(f"ticket-{num:05d}", category=cat, overwrites=overwrites, topic=f"ticket-{i.user.id}")
    e = embed(f"{E('ticket')} Tiket #{num:05d}", f"Halo {i.user.mention}!\nTulis produk yang mau dibeli + username Roblox kamu.\nAdmin bakal bales secepatnya, jangan spam ya {E('toko')}")
    await ch.send(embed=e, view=CloseTicketView(i.client))
    await i.response.send_message(f"Tiket dibuat: {ch.mention}", ephemeral=True)

class TicketView(discord.ui.LayoutView):
    def __init__(self, bot=None):
        super().__init__(timeout=None); self.bot = bot
        tombol = discord.ui.Button(label="Buka Tiket", emoji=PE('ticket'), style=discord.ButtonStyle.secondary, custom_id="mipi_ticket_btn")
        tombol.callback = buat_tiket
        container = discord.ui.Container(
            discord.ui.TextDisplay(f"# {E('ticket')} PUSAT TIKET • Mipi Store"),
            discord.ui.Separator(),
            discord.ui.TextDisplay(f"Tiket ini digunakan khusus untuk melakukan pemesanan produk dan bantuan layanan transaksi resmi **Mipi Store**."),
            discord.ui.TextDisplay(f"> {E('toko')} *Klik tombol **Buka Tiket** di bawah untuk memulai pesanan Anda.*"),
            discord.ui.ActionRow(tombol),
            accent_color=PINK,
        )
        self.add_item(container)

class CloseTicketView(discord.ui.View):
    def __init__(self, bot=None):
        super().__init__(timeout=None); self.bot = bot
    @discord.ui.button(label="Done", emoji=PE('done'), style=discord.ButtonStyle.success, custom_id="mipi_done_btn")
    async def done(self, i: discord.Interaction, b: discord.ui.Button):
        if not is_admin(i.user):
            return await i.response.send_message(f"{E('error')} Tombol Done cuma buat admin yaa {E('toko')}", ephemeral=True)
        topic = i.channel.topic or ""
        if not topic.startswith("ticket-"):
            return await i.response.send_message(f"{E('error')} Ini bukan channel tiket", ephemeral=True)
        buyer = i.guild.get_member(int(topic.split("-")[1]))
        if not buyer:
            return await i.response.send_message(f"{E('error')} Buyer-nya gak ketemu, mungkin udah keluar server", ephemeral=True)
        await i.response.send_modal(FormDone(i.client, buyer))
    @discord.ui.button(label="Claim Ticket", emoji=PE('admin'), style=discord.ButtonStyle.primary, custom_id="mipi_claim_btn")
    async def claim(self, i: discord.Interaction, b: discord.ui.Button):
        if not is_admin(i.user):
            return await i.response.send_message(f"{E('error')} Tombol Claim cuma buat admin yaa {E('toko')}", ephemeral=True)
        topic = i.channel.topic or ""
        if "-claim-" in topic:
            return await i.response.send_message(f"{E('error')} Tiket ini udah di-claim <@{int(topic.split('-claim-')[1])}>", ephemeral=True)
        await i.channel.edit(topic=f"{topic}-claim-{i.user.id}")
        await i.response.send_message(embed=embed(f"{E('admin')} Tiket Di-claim", f"Tiket ini sekarang ditangani oleh {i.user.mention} {E('toko')}\nAdmin lain jangan ambil alih yaa.", BLUE))
    @discord.ui.button(label="Tutup Tiket", emoji=PE('close'), style=discord.ButtonStyle.danger, custom_id="mipi_close_btn")
    async def tutup(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.send_message("Tiket ditutup dalam 5 detik...")
        import asyncio; await asyncio.sleep(5); await i.channel.delete()

class Panel(commands.Cog):
    def __init__(self, bot): self.bot = bot
    @commands.command()
    async def pricelist(self, ctx):
        await ctx.send(embed=embed(f"{E('pricelist')} PRICELIST {SHOP_NAME}", "Pilih kategori di dropdown bawah buat liat harga"), view=PricelistView())
    @commands.command()
    async def ticketpanel(self, ctx):
        if not is_admin(ctx.author): return
        await ctx.send(view=TicketView(self.bot))
    @commands.command()
    async def pay(self, ctx):
        p = get_pay()
        e = embed(f"{E('pay')} PEMBAYARAN", f"**QRIS {p.get('qris_name', SHOP_NAME)}**\n{p.get('note','')}", BLUE)
        e.set_image(url=p.get("qris_url", BANNER)); await ctx.send(embed=e)
    @commands.command()
    async def stock(self, ctx):
        stock = get_stock(); pl = get_pl()
        lines = [f"{E(k)} **{v.get('title',k)}**: {stock.get(k,0)} {E('ready') if stock.get(k,0)>0 else E('habis')}" for k, v in pl.items()]
        await ctx.send(embed=embed(f"{E('stock')} STOCK {SHOP_NAME}", "\n".join(lines) or "Kosong"))

async def setup(bot):
    bot.add_view(PricelistView()); bot.add_view(TicketView(bot)); bot.add_view(CloseTicketView(bot))
    await bot.add_cog(Panel(bot))
