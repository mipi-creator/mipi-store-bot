import discord
from discord.ext import commands
from config import *
from emojis import E, PE
from utils.database import *
from cogs.panel import embed, PricelistView, TicketView

async def tolak(i: discord.Interaction):
    await i.response.send_message(f"{E('error')} Panel ini cuma buat admin yaa {E('toko')}", ephemeral=True)

# ===== FORM-FORM =====
class FormTutup(discord.ui.Modal, title="Tutup Toko"):
    alasan = discord.ui.TextInput(label="Alasan (Opsional)", placeholder="Contoh: Lagi istirahat, buka besok jam 9", required=False)
    async def on_submit(self, i: discord.Interaction):
        cfg = get_cfg(); cfg["shop_status"] = "close"; cfg["status_reason"] = self.alasan.value; save(CFG_FILE, cfg)
        await i.response.send_message(embed=embed(f"{E('close')} TOKO TUTUP", self.alasan.value or "Sampai jumpa besok!", RED))

class FormStock(discord.ui.Modal, title="Atur Stock"):
    kategori = discord.ui.TextInput(label="Kategori", placeholder="Contoh: nitro", required=True)
    jumlah = discord.ui.TextInput(label="Jumlah", placeholder="Contoh: 10", required=True)
    mode = discord.ui.TextInput(label="Mode: set / add", placeholder="set = ganti total, add = nambah", default="set", required=True)
    async def on_submit(self, i: discord.Interaction):
        k = self.kategori.value.lower().strip()
        jumlah = int("".join(c for c in self.jumlah.value if c.isdigit() or c == "-") or 0)
        stock = get_stock()
        stock[k] = stock.get(k, 0) + jumlah if self.mode.value.lower().strip() == "add" else jumlah
        save(STOCK_FILE, stock)
        await i.response.send_message(f"{E('stock')} Stock **{k}** sekarang **{stock[k]}**", ephemeral=True)

class FormSaldo(discord.ui.Modal, title="Atur Saldo Buyer"):
    user_id = discord.ui.TextInput(label="ID User", placeholder="Klik kanan user > Copy User ID", required=True)
    jumlah = discord.ui.TextInput(label="Jumlah", placeholder="Contoh: 50000", required=True)
    mode = discord.ui.TextInput(label="Mode: set / add", placeholder="set = ganti total, add = nambah", default="add", required=True)
    async def on_submit(self, i: discord.Interaction):
        uid = "".join(c for c in self.user_id.value if c.isdigit())
        jumlah = int("".join(c for c in self.jumlah.value if c.isdigit() or c == "-") or 0)
        saldo = get_saldo()
        saldo[uid] = jumlah if self.mode.value.lower().strip() == "set" else saldo.get(uid, 0) + jumlah
        save(SALDO_FILE, saldo)
        await i.response.send_message(f"{E('saldo')} Saldo <@{uid}> sekarang **{rp(saldo[uid])}**", ephemeral=True)

class FormAnnounce(discord.ui.Modal, title="Pengumuman"):
    teks = discord.ui.TextInput(label="Isi Pengumuman", style=discord.TextStyle.paragraph, required=True, max_length=2000)
    async def on_submit(self, i: discord.Interaction):
        await i.channel.send(embed=embed(f"{E('promo')} PENGUMUMAN", self.teks.value, GOLD))
        await i.response.send_message(f"{E('done')} Pengumuman terkirim", ephemeral=True)

class FormBanner(discord.ui.Modal, title="Ganti Banner"):
    url = discord.ui.TextInput(label="Link Gambar", placeholder="https://...", required=True)
    async def on_submit(self, i: discord.Interaction):
        cfg = get_cfg(); cfg["banner"] = self.url.value.strip(); save(CFG_FILE, cfg)
        await i.response.send_message(embed=embed(f"{E('done')} Banner Diganti", self.url.value.strip()), ephemeral=True)

class FormQris(discord.ui.Modal, title="Ganti QRIS"):
    url = discord.ui.TextInput(label="Link Gambar QRIS", placeholder="https://...", required=True)
    async def on_submit(self, i: discord.Interaction):
        p = get_pay(); p["qris_url"] = self.url.value.strip(); save(PAY_FILE, p)
        await i.response.send_message(f"{E('pay')} QRIS diganti!", ephemeral=True)

class FormNomorTicket(discord.ui.Modal, title="Atur Nomor Ticket"):
    angka = discord.ui.TextInput(label="Nomor Terakhir", placeholder="Contoh: 50, nanti tiket berikutnya 00051", required=True)
    async def on_submit(self, i: discord.Interaction):
        angka = int("".join(c for c in self.angka.value if c.isdigit()) or 0)
        set_counter(TICKET_FILE, angka)
        await i.response.send_message(
            f"{E('ticket')} Nomor ticket diatur ke **{angka:05d}**\n"
            f"Tiket berikutnya bakal jadi **ticket-{angka+1:05d}**", ephemeral=True)

# ===== TAMBAH / HAPUS ITEM PRICELIST =====
class FormTambahItem(discord.ui.Modal, title="Tambah Item Pricelist"):
    kategori = discord.ui.TextInput(label="Kategori", placeholder="Contoh: robux", required=True)
    nama = discord.ui.TextInput(label="Nama Item", placeholder="Contoh: 100 Robux", required=True)
    harga = discord.ui.TextInput(label="Harga", placeholder="Contoh: Rp15.000", required=True)
    async def on_submit(self, i: discord.Interaction):
        pl = get_pl()
        k = self.kategori.value.lower().strip()
        if k not in pl:
            return await i.response.send_message(f"{E('error')} Kategori `{k}` gak ada. Kategori yang ada: {', '.join(pl.keys())}", ephemeral=True)
        baris = f"• {self.nama.value.strip()} - {self.harga.value.strip()}"
        items = pl[k].get("items", "").strip()
        pl[k]["items"] = f"{items}\n{baris}" if items and items != "-" else baris
        save(PL_FILE, pl)
        await i.response.send_message(f"{E('done')} **{self.nama.value.strip()}** ditambahin ke pricelist **{pl[k].get('title', k)}**", ephemeral=True)

class HapusItemSelect(discord.ui.Select):
    def __init__(self, kategori):
        self.kategori = kategori
        pl = get_pl()
        lines = [l.strip() for l in pl[kategori].get("items", "").split("\n") if l.strip() and l.strip() != "-"]
        options = [discord.SelectOption(label=l[:100], value=str(idx)) for idx, l in enumerate(lines[:25])]
        super().__init__(placeholder="Pilih item yang mau dihapus...", options=options)
    async def callback(self, i: discord.Interaction):
        pl = get_pl()
        lines = [l.strip() for l in pl[self.kategori].get("items", "").split("\n") if l.strip() and l.strip() != "-"]
        dihapus = lines.pop(int(self.values[0]))
        pl[self.kategori]["items"] = "\n".join(lines) if lines else "-"
        save(PL_FILE, pl)
        await i.response.send_message(f"{E('close')} **{dihapus}** dihapus dari pricelist **{pl[self.kategori].get('title', self.kategori)}**", ephemeral=True)

class HapusKategoriSelect(discord.ui.Select):
    def __init__(self):
        pl = get_pl()
        options = [discord.SelectOption(label=v.get("title", k)[:100], value=k, emoji=PE(k)) for k, v in list(pl.items())[:25]]
        super().__init__(placeholder="Pilih kategori dulu...", options=options)
    async def callback(self, i: discord.Interaction):
        view = discord.ui.View(timeout=120)
        view.add_item(HapusItemSelect(self.values[0]))
        await i.response.send_message(f"Sekarang pilih item di **{self.values[0]}** yang mau dihapus:", view=view, ephemeral=True)

# ===== DROPDOWN MEGA PANEL =====
class AdminSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Buka Toko", value="buka", emoji=PE('open'), description="Buka toko, buyer bisa bikin tiket"),
            discord.SelectOption(label="Tutup Toko", value="tutup", emoji=PE('close'), description="Tutup toko + alasan"),
            discord.SelectOption(label="Atur Stock", value="stock", emoji=PE('stock'), description="Set / tambah stock kategori"),
            discord.SelectOption(label="Atur Saldo", value="saldo", emoji=PE('saldo'), description="Set / tambah saldo buyer"),
            discord.SelectOption(label="Tambah Item", value="tambah_item", emoji=PE('pricelist'), description="Tambah item ke pricelist, contoh 100 Robux"),
            discord.SelectOption(label="Hapus Item", value="hapus_item", emoji=PE('close'), description="Hapus item dari pricelist, tinggal pilih"),
            discord.SelectOption(label="Atur Nomor Ticket", value="nomor_ticket", emoji=PE('ticket'), description="Set nomor tiket terakhir, contoh 50 jadi berikutnya 00051"),
            discord.SelectOption(label="Announce", value="announce", emoji=PE('promo'), description="Kirim pengumuman di channel ini"),
            discord.SelectOption(label="Ganti Banner", value="banner", description="Ganti gambar banner embed"),
            discord.SelectOption(label="Ganti QRIS", value="qris", emoji=PE('pay'), description="Ganti gambar QRIS pembayaran"),
            discord.SelectOption(label="Post Pricelist", value="post_pl", emoji=PE('pricelist'), description="Posting pricelist di channel ini"),
            discord.SelectOption(label="Post Ticket", value="post_ticket", emoji=PE('ticket'), description="Posting panel tiket di channel ini"),
        ]
        super().__init__(placeholder="Pilih menu admin...", options=options, custom_id="mipi_admin_select")

    async def callback(self, i: discord.Interaction):
        if not is_admin(i.user): return await tolak(i)
        pilihan = self.values[0]

        if pilihan == "buka":
            cfg = get_cfg(); cfg["shop_status"] = "open"; save(CFG_FILE, cfg)
            await i.response.send_message(embed=embed(f"{E('open')} TOKO BUKA", f"{SHOP_NAME} udah buka! Gas order 🎀", GREEN))
        elif pilihan == "tutup":
            await i.response.send_modal(FormTutup())
        elif pilihan == "stock":
            await i.response.send_modal(FormStock())
        elif pilihan == "saldo":
            await i.response.send_modal(FormSaldo())
        elif pilihan == "tambah_item":
            await i.response.send_modal(FormTambahItem())
        elif pilihan == "hapus_item":
            view = discord.ui.View(timeout=120)
            view.add_item(HapusKategoriSelect())
            await i.response.send_message("Pilih kategori item yang mau dihapus:", view=view, ephemeral=True)
        elif pilihan == "nomor_ticket":
            await i.response.send_modal(FormNomorTicket())
        elif pilihan == "announce":
            await i.response.send_modal(FormAnnounce())
        elif pilihan == "banner":
            await i.response.send_modal(FormBanner())
        elif pilihan == "qris":
            await i.response.send_modal(FormQris())
        elif pilihan == "post_pl":
            await i.channel.send(embed=embed(f"{E('pricelist')} PRICELIST {SHOP_NAME}", "Pilih kategori di dropdown bawah buat liat harga"), view=PricelistView())
            await i.response.send_message(f"{E('done')} Pricelist diposting di channel ini", ephemeral=True)
        elif pilihan == "post_ticket":
            await i.channel.send(embed=embed(f"{E('ticket')} PUSAT TIKET", "Mau order? Klik tombol di bawah buat bikin tiket.\n**Jangan DM admin**, semua transaksi lewat tiket biar aman."), view=TicketView(i.client))
            await i.response.send_message(f"{E('done')} Panel tiket diposting di channel ini", ephemeral=True)

class AdminPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(AdminSelect())

class Admin(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @commands.command()
    async def adminpanel(self, ctx):
        if not is_admin(ctx.author): return
        await ctx.message.delete()
        cfg = get_cfg()
        status = f"{E('open')} BUKA" if cfg.get("shop_status") == "open" else f"{E('close')} TUTUP"
        e = embed(f"{E('admin')} MEGA PANEL ADMIN",
            f"Status toko sekarang: **{status}**\n\n"
            f"Pilih menu di dropdown bawah, gak usah ketik command lagi {E('toko')}", BLUE)
        await ctx.send(embed=e, view=AdminPanel())

async def setup(bot):
    bot.add_view(AdminPanel())
    await bot.add_cog(Admin(bot))
