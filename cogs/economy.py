import discord, random
from discord.ext import commands
from config import *
from emojis import E, PE
from utils.database import *
from cogs.panel import embed

# ===== POIN (terpisah dari saldo belanja) =====
def data_user(uid):
    lvl = get_level()
    d = lvl.setdefault(str(uid), {"xp": 0, "level": 1, "last_daily": "", "poin": 0})
    return lvl, d

def get_poin(uid):
    return get_level().get(str(uid), {}).get("poin", 0)

def tambah_poin(uid, jumlah):
    lvl, d = data_user(uid)
    d["poin"] = d.get("poin", 0) + jumlah
    save(LEVEL_FILE, lvl)
    return d["poin"]

def bayar_taruhan(uid, taruhan):
    if taruhan <= 0: return False
    if get_poin(uid) < taruhan: return False
    tambah_poin(uid, -taruhan)
    return True

# ===== LOGIKA GAME =====
def main_slot(uid, taruhan):
    simbol = ['vouch', 'toko', 'saldo', 'ticket', 'nitro', 'sultan']
    hasil = [random.choice(simbol) for _ in range(3)]
    tampil = " | ".join(E(s) for s in hasil)
    if hasil[0] == hasil[1] == hasil[2]:
        menang = taruhan * 10
        poin = tambah_poin(uid, menang)
        return f"{tampil}\n\n{E('sultan')} **JACKPOT!** Tiga-tiganya sama!\nMenang **{menang} poin**\nPoin sekarang: **{poin}**"
    if hasil[0] == hasil[1] or hasil[1] == hasil[2] or hasil[0] == hasil[2]:
        menang = taruhan * 2
        poin = tambah_poin(uid, menang)
        return f"{tampil}\n\n{E('done')} **Menang!** Ada dua yang sama\nMenang **{menang} poin**\nPoin sekarang: **{poin}**"
    return f"{tampil}\n\n{E('error')} Kalah, gak ada yang sama\nKehilangan **{taruhan} poin**\nPoin sekarang: **{get_poin(uid)}**"

def main_coinflip(uid, taruhan, pilihan):
    hasil = random.choice(["gambar", "angka"])
    if pilihan == hasil:
        menang = taruhan * 2
        poin = tambah_poin(uid, menang)
        return f"Koinnya keluar **{hasil}** {E('saldo')}\n\n{E('done')} **Menang!** Tebakanmu bener\nMenang **{menang} poin**\nPoin sekarang: **{poin}**"
    return f"Koinnya keluar **{hasil}** {E('saldo')}\n\n{E('error')} Kalah, kamu nebak **{pilihan}**\nKehilangan **{taruhan} poin**\nPoin sekarang: **{get_poin(uid)}**"

def main_suit(uid, taruhan, pilihan):
    bot_pilih = random.choice(["batu", "gunting", "kertas"])
    menang_lawan = {"batu": "gunting", "gunting": "kertas", "kertas": "batu"}
    if pilihan == bot_pilih:
        poin = tambah_poin(uid, taruhan)
        return f"Kamu **{pilihan}** vs Bot **{bot_pilih}**\n\n{E('loading')} **Seri!** Taruhan balik\nPoin sekarang: **{poin}**"
    if menang_lawan[pilihan] == bot_pilih:
        menang = taruhan * 2
        poin = tambah_poin(uid, menang)
        return f"Kamu **{pilihan}** vs Bot **{bot_pilih}**\n\n{E('done')} **Menang!**\nMenang **{menang} poin**\nPoin sekarang: **{poin}**"
    return f"Kamu **{pilihan}** vs Bot **{bot_pilih}**\n\n{E('error')} Kalah\nKehilangan **{taruhan} poin**\nPoin sekarang: **{get_poin(uid)}**"

def main_dadu(uid, taruhan, pilihan):
    hasil = random.randint(1, 6)
    if pilihan == hasil:
        menang = taruhan * 6
        poin = tambah_poin(uid, menang)
        return f"Dadunya keluar **{hasil}** {E('promo')}\n\n{E('sultan')} **Tepat banget!**\nMenang **{menang} poin**\nPoin sekarang: **{poin}**"
    return f"Dadunya keluar **{hasil}** {E('promo')}\n\n{E('error')} Kalah, kamu nebak **{pilihan}**\nKehilangan **{taruhan} poin**\nPoin sekarang: **{get_poin(uid)}**"

def main_tebak(uid, taruhan, pilihan):
    hasil = random.randint(1, 10)
    if pilihan == hasil:
        menang = taruhan * 8
        poin = tambah_poin(uid, menang)
        return f"Angkanya **{hasil}** {E('sultan')}\n\n{E('done')} **Bener banget!**\nMenang **{menang} poin**\nPoin sekarang: **{poin}**"
    if abs(pilihan - hasil) == 1:
        poin = tambah_poin(uid, taruhan)
        return f"Angkanya **{hasil}**, kamu nebak **{pilihan}**\n\n{E('loading')} **Dikit lagi!** Selisih 1, taruhan balik\nPoin sekarang: **{poin}**"
    return f"Angkanya **{hasil}**, kamu nebak **{pilihan}**\n\n{E('error')} Kalah\nKehilangan **{taruhan} poin**\nPoin sekarang: **{get_poin(uid)}**"

# ===== FORM GAME DARI PANEL =====
class FormGame(discord.ui.Modal):
    taruhan = discord.ui.TextInput(label="Taruhan Poin", placeholder="Contoh: 100", required=True)
    pilihan = discord.ui.TextInput(label="Pilihan (kosongkan buat Slot)", placeholder="gambar/angka, batu/gunting/kertas, atau angka", required=False)
    def __init__(self, game):
        super().__init__(title=f"Main {game.title()}")
        self.game = game
    async def on_submit(self, i: discord.Interaction):
        taruhan = int("".join(c for c in self.taruhan.value if c.isdigit()) or 0)
        pilihan = self.pilihan.value.lower().strip()
        if not bayar_taruhan(i.user.id, taruhan):
            return await i.response.send_message(f"{E('error')} Poin kamu gak cukup. Poin kamu **{get_poin(i.user.id)}**, ambil `!daily` dulu yaa", ephemeral=True)
        if self.game == "slot":
            teks = main_slot(i.user.id, taruhan)
        elif self.game == "coinflip":
            if pilihan not in ["gambar", "angka"]:
                tambah_poin(i.user.id, taruhan)
                return await i.response.send_message(f"{E('error')} Pilihannya isi `gambar` atau `angka` yaa", ephemeral=True)
            teks = main_coinflip(i.user.id, taruhan, pilihan)
        elif self.game == "suit":
            if pilihan not in ["batu", "gunting", "kertas"]:
                tambah_poin(i.user.id, taruhan)
                return await i.response.send_message(f"{E('error')} Pilihannya isi `batu`, `gunting`, atau `kertas` yaa", ephemeral=True)
            teks = main_suit(i.user.id, taruhan, pilihan)
        elif self.game == "dadu":
            if not pilihan.isdigit() or not 1 <= int(pilihan) <= 6:
                tambah_poin(i.user.id, taruhan)
                return await i.response.send_message(f"{E('error')} Pilihannya isi angka 1-6 yaa", ephemeral=True)
            teks = main_dadu(i.user.id, taruhan, int(pilihan))
        else:
            if not pilihan.isdigit() or not 1 <= int(pilihan) <= 10:
                tambah_poin(i.user.id, taruhan)
                return await i.response.send_message(f"{E('error')} Pilihannya isi angka 1-10 yaa", ephemeral=True)
            teks = main_tebak(i.user.id, taruhan, int(pilihan))
        await i.response.send_message(embed=embed(f"{E('promo')} {self.game.upper()}", f"{i.user.mention}\n\n{teks}", GOLD))

class GameSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Slot", value="slot", emoji=PE('vouch'), description="3 sama menang 10x, 2 sama menang 2x"),
            discord.SelectOption(label="Coinflip", value="coinflip", emoji=PE('saldo'), description="Tebak gambar/angka, menang 2x"),
            discord.SelectOption(label="Suit", value="suit", emoji=PE('toko'), description="Batu gunting kertas lawan bot, menang 2x"),
            discord.SelectOption(label="Dadu", value="dadu", emoji=PE('promo'), description="Tebak angka dadu 1-6, menang 6x"),
            discord.SelectOption(label="Tebak Angka", value="tebak", emoji=PE('sultan'), description="Tebak angka 1-10, menang 8x"),
            discord.SelectOption(label="Cek Poin", value="poin", emoji=PE('nominal'), description="Liat poin kamu sekarang"),
            discord.SelectOption(label="Daily", value="daily", emoji=PE('done'), description="Ambil poin harian gratis"),
        ]
        super().__init__(placeholder="Pilih game...", options=options, custom_id="mipi_game_select")
    async def callback(self, i: discord.Interaction):
        pilihan = self.values[0]
        if pilihan == "poin":
            return await i.response.send_message(embed=embed(f"{E('nominal')} POIN", f"{i.user.mention}\n**{get_poin(i.user.id)} poin**", GOLD), ephemeral=True)
        if pilihan == "daily":
            lvl, d = data_user(i.user.id)
            if d.get("last_daily") == today_str():
                return await i.response.send_message(f"{E('error')} Daily udah diambil hari ini, besok lagi ya!", ephemeral=True)
            reward = get_cfg().get("daily_reward", 100)
            d["last_daily"] = today_str(); save(LEVEL_FILE, lvl)
            poin = tambah_poin(i.user.id, reward)
            return await i.response.send_message(embed=embed(f"{E('promo')} DAILY", f"{i.user.mention} dapet **{reward} poin**!\nPoin sekarang **{poin}**", GREEN))
        await i.response.send_modal(FormGame(pilihan))

class GamePanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(GameSelect())

class Economy(commands.Cog):
    def __init__(self, bot): self.bot = bot

    @commands.command()
    async def gamepanel(self, ctx):
        if not is_admin(ctx.author): return
        await ctx.message.delete()
        e = embed(f"{E('promo')} PANEL GAME Mipi Store",
            f"Pilih game di dropdown bawah {E('toko')}\n\n"
            f"{E('vouch')} **Slot** - 3 sama 10x, 2 sama 2x\n"
            f"{E('saldo')} **Coinflip** - tebak gambar/angka, 2x\n"
            f"{E('toko')} **Suit** - lawan bot, 2x\n"
            f"{E('promo')} **Dadu** - tebak 1-6, 6x\n"
            f"{E('sultan')} **Tebak Angka** - tebak 1-10, 8x\n\n"
            f"Belum punya poin? Ambil **Daily** dulu di dropdown yang sama.", GOLD)
        await ctx.send(embed=e, view=GamePanel())

    @commands.command(aliases=["bal", "balance"])
    async def saldo(self, ctx, user: discord.Member = None):
        user = user or ctx.author
        s = get_saldo().get(str(user.id), 0)
        await ctx.send(embed=embed(f"{E('saldo')} SALDO", f"{user.mention}\n**{rp(s)}**\n{E('nominal')} Poin game: **{get_poin(user.id)}**", GOLD))

    @commands.command()
    async def poin(self, ctx, user: discord.Member = None):
        user = user or ctx.author
        await ctx.send(embed=embed(f"{E('nominal')} POIN", f"{user.mention}\n**{get_poin(user.id)} poin**", GOLD))

    @commands.command()
    async def daily(self, ctx):
        lvl, d = data_user(ctx.author.id)
        if d.get("last_daily") == today_str():
            return await ctx.send(f"{E('error')} Daily udah diambil hari ini, besok lagi ya!")
        reward = get_cfg().get("daily_reward", 100)
        d["last_daily"] = today_str(); save(LEVEL_FILE, lvl)
        poin = tambah_poin(ctx.author.id, reward)
        await ctx.send(embed=embed(f"{E('promo')} DAILY", f"{ctx.author.mention} dapet **{reward} poin**!\nPoin sekarang **{poin}**", GREEN))

    @commands.command()
    async def slot(self, ctx, taruhan: int = 10):
        if not bayar_taruhan(ctx.author.id, taruhan):
            return await ctx.send(f"{E('error')} Poin gak cukup, poin kamu **{get_poin(ctx.author.id)}**")
        await ctx.send(embed=embed(f"{E('vouch')} SLOT", f"{ctx.author.mention}\n\n{main_slot(ctx.author.id, taruhan)}", GOLD))

    @commands.command()
    async def coinflip(self, ctx, taruhan: int = 10, pilihan: str = "gambar"):
        pilihan = pilihan.lower()
        if pilihan not in ["gambar", "angka"]:
            return await ctx.send(f"{E('error')} Contoh: `!coinflip 100 gambar`")
        if not bayar_taruhan(ctx.author.id, taruhan):
            return await ctx.send(f"{E('error')} Poin gak cukup, poin kamu **{get_poin(ctx.author.id)}**")
        await ctx.send(embed=embed(f"{E('saldo')} COINFLIP", f"{ctx.author.mention}\n\n{main_coinflip(ctx.author.id, taruhan, pilihan)}", GOLD))

    @commands.command()
    async def suit(self, ctx, taruhan: int = 10, pilihan: str = "batu"):
        pilihan = pilihan.lower()
        if pilihan not in ["batu", "gunting", "kertas"]:
            return await ctx.send(f"{E('error')} Contoh: `!suit 100 batu`")
        if not bayar_taruhan(ctx.author.id, taruhan):
            return await ctx.send(f"{E('error')} Poin gak cukup, poin kamu **{get_poin(ctx.author.id)}**")
        await ctx.send(embed=embed(f"{E('toko')} SUIT", f"{ctx.author.mention}\n\n{main_suit(ctx.author.id, taruhan, pilihan)}", GOLD))

    @commands.command()
    async def dadu(self, ctx, taruhan: int = 10, pilihan: int = 6):
        if not 1 <= pilihan <= 6:
            return await ctx.send(f"{E('error')} Contoh: `!dadu 100 6`")
        if not bayar_taruhan(ctx.author.id, taruhan):
            return await ctx.send(f"{E('error')} Poin gak cukup, poin kamu **{get_poin(ctx.author.id)}**")
        await ctx.send(embed=embed(f"{E('promo')} DADU", f"{ctx.author.mention}\n\n{main_dadu(ctx.author.id, taruhan, pilihan)}", GOLD))

    @commands.command()
    async def tebak(self, ctx, taruhan: int = 10, pilihan: int = 7):
        if not 1 <= pilihan <= 10:
            return await ctx.send(f"{E('error')} Contoh: `!tebak 100 7`")
        if not bayar_taruhan(ctx.author.id, taruhan):
            return await ctx.send(f"{E('error')} Poin gak cukup, poin kamu **{get_poin(ctx.author.id)}**")
        await ctx.send(embed=embed(f"{E('sultan')} TEBAK ANGKA", f"{ctx.author.mention}\n\n{main_tebak(ctx.author.id, taruhan, pilihan)}", GOLD))

    @commands.command(aliases=["lvl", "rank"])
    async def level(self, ctx, user: discord.Member = None):
        user = user or ctx.author
        d = get_level().get(str(user.id), {"xp": 0, "level": 1})
        await ctx.send(embed=embed(f"{E('sultan')} LEVEL", f"{user.mention}\nLevel **{d.get('level',1)}** • XP **{d.get('xp',0)}**\n{E('nominal')} Poin: **{get_poin(user.id)}**", PURPLE))

    @commands.command(aliases=["topsultan", "lb", "leaderboard"])
    async def top(self, ctx):
        saldo = get_saldo()
        urut = sorted(saldo.items(), key=lambda x: x[1], reverse=True)[:10]
        if not urut:
            return await ctx.send(f"{E('error')} Belum ada sultan")
        medali = [E('sultan'), E('vouch'), E('reputation')]
        lines = []
        for n, (uid, s) in enumerate(urut, 1):
            m = medali[n-1] if n <= 3 else f"**#{n}**"
            lines.append(f"{m} <@{uid}> - **{rp(s)}**")
        await ctx.send(embed=embed(f"{E('sultan')} TOP SULTAN {SHOP_NAME}", "\n".join(lines), GOLD))

    @commands.command()
    async def toppoin(self, ctx):
        lvl = get_level()
        urut = sorted(lvl.items(), key=lambda x: x[1].get("poin", 0), reverse=True)[:10]
        urut = [(uid, d) for uid, d in urut if d.get("poin", 0) > 0]
        if not urut:
            return await ctx.send(f"{E('error')} Belum ada yang punya poin, ambil `!daily` dulu")
        medali = [E('sultan'), E('vouch'), E('reputation')]
        lines = []
        for n, (uid, d) in enumerate(urut, 1):
            m = medali[n-1] if n <= 3 else f"**#{n}**"
            lines.append(f"{m} <@{uid}> - **{d.get('poin',0)} poin**")
        await ctx.send(embed=embed(f"{E('nominal')} TOP POIN GAME", "\n".join(lines), GOLD))

    @commands.Cog.listener()
    async def on_message(self, msg):
        if msg.author.bot or not msg.guild: return
        lvl, d = data_user(msg.author.id)
        d["xp"] = d.get("xp", 0) + random.randint(5, 15)
        need = d.get("level", 1) * 100
        if d["xp"] >= need:
            d["xp"] -= need; d["level"] = d.get("level", 1) + 1
            d["poin"] = d.get("poin", 0) + 50
            await msg.channel.send(f"{E('sultan')} {msg.author.mention} naik ke **Level {d['level']}**! Dapet bonus **50 poin** {E('vouch')}")
        save(LEVEL_FILE, lvl)

    @commands.Cog.listener()
    async def on_member_join(self, member):
        reward = get_cfg().get("join_reward", 50)
        tambah_poin(member.id, reward)

async def setup(bot):
    bot.add_view(GamePanel())
    await bot.add_cog(Economy(bot))
