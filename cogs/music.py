import discord, asyncio, yt_dlp
from discord.ext import commands
from config import *
from emojis import E
from utils.database import *
from cogs.panel import embed

YTDL = {"format": "bestaudio/best", "quiet": True, "no_warnings": True, "default_search": "ytsearch", "source_address": "0.0.0.0"}
FFMPEG = {"before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5", "options": "-vn"}

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.queue = {}

    async def play_next(self, ctx):
        q = self.queue.get(ctx.guild.id, [])
        if not q or not ctx.voice_client: return
        judul, url = q.pop(0)
        src = discord.FFmpegPCMAudio(url, **FFMPEG)
        ctx.voice_client.play(src, after=lambda e: asyncio.run_coroutine_threadsafe(self.play_next(ctx), self.bot.loop))
        await ctx.send(embed=embed(f"{E('music')} SEKARANG DIPUTAR", f"**{judul}**", PURPLE))

    @commands.command(aliases=["p"])
    async def play(self, ctx, *, cari):
        if not ctx.author.voice:
            return await ctx.send(f"{E('error')} Masuk voice dulu!")
        if not ctx.voice_client:
            await ctx.author.voice.channel.connect()
        await ctx.send(f"{E('loading')} Nyari **{cari}**...")
        with yt_dlp.YoutubeDL(YTDL) as ydl:
            info = ydl.extract_info(cari, download=False)
            if "entries" in info: info = info["entries"][0]
        self.queue.setdefault(ctx.guild.id, []).append((info.get("title", cari), info["url"]))
        if not ctx.voice_client.is_playing():
            await self.play_next(ctx)
        else:
            await ctx.send(f"{E('music')} Masuk antrian: **{info.get('title')}**")

    @commands.command(aliases=["s"])
    async def skip(self, ctx):
        if ctx.voice_client and ctx.voice_client.is_playing():
            ctx.voice_client.stop()
            await ctx.send(f"{E('music')} Skip!")

    @commands.command()
    async def stop(self, ctx):
        self.queue[ctx.guild.id] = []
        if ctx.voice_client: await ctx.voice_client.disconnect()
        await ctx.send(f"{E('music')} Musik berhenti, dadah 👋")

    @commands.command(aliases=["q"])
    async def queue_cmd(self, ctx):
        q = self.queue.get(ctx.guild.id, [])
        if not q: return await ctx.send("Antrian kosong")
        lines = [f"**{n}.** {j}" for n, (j, u) in enumerate(q, 1)]
        await ctx.send(embed=embed(f"{E('music')} ANTRIAN", "\n".join(lines), PURPLE))

    @commands.command()
    async def join(self, ctx):
        if ctx.author.voice:
            await ctx.author.voice.channel.connect()
            await ctx.send(f"{E('music')} Masuk voice!")

async def setup(bot):
    await bot.add_cog(Music(bot))
