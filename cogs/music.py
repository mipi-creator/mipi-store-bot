import discord, asyncio, yt_dlp
from discord.ext import commands
from config import *
from emojis import E, PE
from utils.database import *
from cogs.panel import embed

YTDL = {"format": "bestaudio/best", "quiet": True, "no_warnings": True, "default_search": "ytsearch", "source_address": "0.0.0.0"}
FFMPEG = {"before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5", "options": "-vn"}

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.queue = {}
        self.now = {}

    async def play_next(self, guild, channel):
        q = self.queue.get(guild.id, [])
        vc = guild.voice_client
        if not q or not vc:
            self.now.pop(guild.id, None)
            return
        judul, url = q.pop(0)
        self.now[guild.id] = judul
        src = discord.FFmpegPCMAudio(url, **FFMPEG)
        vc.play(src, after=lambda e: asyncio.run_coroutine_threadsafe(self.play_next(guild, channel), self.bot.loop))
        await channel.send(embed=embed(f"{E('music')} SEKARANG DIPUTAR", f"**{judul}**", PURPLE))

    async def putar(self, guild, channel, member, cari):
        if not member.voice:
            return f"{E('error')} Masuk voice dulu!"
        if not guild.voice_client:
            await member.voice.channel.connect()
        await channel.send(f"{E('loading')} Nyari **{cari}**...")
        try:
            with yt_dlp.YoutubeDL(YTDL) as ydl:
                info = ydl.extract_info(cari, download=False)
                if "entries" in info: info = info["entries"][0]
        except Exception:
            return f"{E('error')} Lagunya gak ketemu, coba judul lain yaa"
        self.queue.setdefault(guild.id, []).append((info.get("title", cari), info["url"]))
        if not guild.voice_client.is_playing() and not guild.voice_client.is_paused():
            await self.play_next(guild, channel)
            return None
        return f"{E('music')} Masuk antrian: **{info.get('title')}**"

    @commands.command()
    async def musicpanel(self, ctx):
        if not is_admin(ctx.author): return
        await ctx.message.delete()
        e = embed(f"{E('music')} PANEL MUSIK Mipi Store",
            f"Pilih menu di dropdown bawah {E('toko')}\n\n"
            f"{E('music')} **Putar Lagu** - cari lagu dari YouTube\n"
            f"{E('loading')} **Skip / Pause / Lanjut** - atur lagu yang jalan\n"
            f"{E('pricelist')} **Antrian** - liat lagu berikutnya\n"
            f"{E('close')} **Stop** - berhentiin musik\n\n"
            f"Masuk voice dulu sebelum putar lagu yaa.", PURPLE)
        await ctx.send(embed=e, view=MusicPanel(self))

    @commands.command(aliases=["p"])
    async def play(self, ctx, *, cari):
        hasil = await self.putar(ctx.guild, ctx.channel, ctx.author, cari)
        if hasil: await ctx.send(hasil)

    @commands.command(aliases=["s"])
    async def skip(self, ctx):
        if ctx.voice_client and ctx.voice_client.is_playing():
            ctx.voice_client.stop()
            await ctx.send(f"{E('music')} Skip!")

    @commands.command()
    async def pause(self, ctx):
        if ctx.voice_client and ctx.voice_client.is_playing():
            ctx.voice_client.pause()
            await ctx.send(f"{E('loading')} Musik di-pause")

    @commands.command()
    async def lanjut(self, ctx):
        if ctx.voice_client and ctx.voice_client.is_paused():
            ctx.voice_client.resume()
            await ctx.send(f"{E('music')} Musik dilanjut")

    @commands.command()
    async def stop(self, ctx):
        self.queue[ctx.guild.id] = []
        self.now.pop(ctx.guild.id, None)
        if ctx.voice_client: await ctx.voice_client.disconnect()
        await ctx.send(f"{E('music')} Musik berhenti {E('toko')}")

    @commands.command(aliases=["q"])
    async def queue_cmd(self, ctx):
        await ctx.send(embed=self.embed_antrian(ctx.guild))

    def embed_antrian(self, guild):
        q = self.queue.get(guild.id, [])
        sekarang = self.now.get(guild.id)
        if not sekarang and not q:
            return embed(f"{E('music')} ANTRIAN", "Antrian kosong, putar lagu dulu yuk", PURPLE)
        lines = []
        if sekarang:
            lines.append(f"{E('music')} **Sekarang:** {sekarang}\n")
        lines += [f"**{n}.** {j}" for n, (j, u) in enumerate(q, 1)]
        return embed(f"{E('music')} ANTRIAN", "\n".join(lines), PURPLE)

    @commands.command()
    async def join(self, ctx):
        if ctx.author.voice:
            if not ctx.voice_client:
                await ctx.author.voice.channel.connect()
            await ctx.send(f"{E('music')} Masuk voice!")
        else:
            await ctx.send(f"{E('error')} Masuk voice dulu!")

async def setup(bot):
    await bot.add_cog(Music(bot))
    bot.add_view(MusicPanel(bot.get_cog("Music")))

# ===== PANEL DROPDOWN MUSIK =====
class FormPutar(discord.ui.Modal, title="Putar Lagu"):
    lagu = discord.ui.TextInput(label="Judul Lagu / Link YouTube", placeholder="Contoh: Hindia - Evaluasi", required=True)
    def __init__(self, music):
        super().__init__()
        self.music = music
    async def on_submit(self, i: discord.Interaction):
        await i.response.send_message(f"{E('loading')} Oke, lagi dicariin lagunya...", ephemeral=True)
        hasil = await self.music.putar(i.guild, i.channel, i.user, self.lagu.value)
        if hasil:
            await i.channel.send(hasil)

class MusicSelect(discord.ui.Select):
    def __init__(self, music):
        self.music = music
        options = [
            discord.SelectOption(label="Putar Lagu", value="play", emoji=PE('music'), description="Cari lagu dari YouTube"),
            discord.SelectOption(label="Skip", value="skip", emoji=PE('loading'), description="Lewatin lagu yang lagi jalan"),
            discord.SelectOption(label="Pause", value="pause", emoji=PE('loading'), description="Jeda musik sebentar"),
            discord.SelectOption(label="Lanjut", value="lanjut", emoji=PE('music'), description="Lanjutin musik yang di-pause"),
            discord.SelectOption(label="Antrian", value="queue", emoji=PE('pricelist'), description="Liat lagu sekarang dan berikutnya"),
            discord.SelectOption(label="Join Voice", value="join", emoji=PE('music'), description="Panggil bot masuk voice kamu"),
            discord.SelectOption(label="Stop", value="stop", emoji=PE('close'), description="Berhentiin musik dan keluar voice"),
        ]
        super().__init__(placeholder="Pilih menu musik...", options=options, custom_id="mipi_music_select")
    async def callback(self, i: discord.Interaction):
        pilihan = self.values[0]
        vc = i.guild.voice_client
        if pilihan == "play":
            return await i.response.send_modal(FormPutar(self.music))
        if pilihan == "queue":
            return await i.response.send_message(embed=self.music.embed_antrian(i.guild), ephemeral=True)
        if pilihan == "join":
            if not i.user.voice:
                return await i.response.send_message(f"{E('error')} Masuk voice dulu!", ephemeral=True)
            if not vc:
                await i.user.voice.channel.connect()
            return await i.response.send_message(f"{E('music')} Masuk voice!", ephemeral=True)
        if not vc:
            return await i.response.send_message(f"{E('error')} Bot lagi gak di voice, putar lagu dulu yaa", ephemeral=True)
        if pilihan == "skip":
            if vc.is_playing(): vc.stop()
            await i.response.send_message(f"{E('music')} Skip!")
        elif pilihan == "pause":
            if vc.is_playing(): vc.pause()
            await i.response.send_message(f"{E('loading')} Musik di-pause")
        elif pilihan == "lanjut":
            if vc.is_paused(): vc.resume()
            await i.response.send_message(f"{E('music')} Musik dilanjut")
        elif pilihan == "stop":
            self.music.queue[i.guild.id] = []
            self.music.now.pop(i.guild.id, None)
            await vc.disconnect()
            await i.response.send_message(f"{E('music')} Musik berhenti {E('toko')}")

class MusicPanel(discord.ui.View):
    def __init__(self, music):
        super().__init__(timeout=None)
        self.add_item(MusicSelect(music))
