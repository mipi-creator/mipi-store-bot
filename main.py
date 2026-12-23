import discord, os, asyncio
from discord.ext import commands, tasks
from config import *
from emojis import E
from utils.database import *
from cogs.panel import embed

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

COGS = ["cogs.panel", "cogs.admin", "cogs.economy", "cogs.order", "cogs.music"]

@bot.event
async def on_ready():
    print(f"✅ {bot.user} online!")
    if not status_loop.is_running(): status_loop.start()
    # bot nongkrong di voice 24/7 kalau VOICE_CHANNEL_ID diisi
    if VOICE_CHANNEL_ID:
        ch = bot.get_channel(VOICE_CHANNEL_ID)
        if ch and not ch.guild.voice_client:
            try: await ch.connect()
            except Exception as e: print("Voice gagal:", e)

@tasks.loop(minutes=5)
async def status_loop():
    cfg = get_cfg()
    teks = f"{SHOP_NAME} {'BUKA 🟢' if cfg.get('shop_status')=='open' else 'TUTUP 🔴'} | !help"
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name=teks))

@bot.command()
async def help(ctx):
    e = embed(f"{E('toko')} {SHOP_NAME}",
        f"{E('pricelist')} `!pricelist` — liat harga\n"
        f"{E('pay')} `!pay` — pembayaran QRIS\n"
        f"{E('stock')} `!stock` — cek stock\n"
        f"{E('promo')} `!promo` — promo aktif\n"
        f"{E('saldo')} `!saldo` `!daily` — saldo & harian\n"
        f"{E('sultan')} `!top` `!level` — top sultan & level\n"
        f"{E('vouch')} `!rep @user alasan` — kasih reputasi\n"
        f"{E('music')} `!play lagu` `!skip` `!stop` — musik")
    await ctx.send(embed=e)

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound): return
    print(error)
    await ctx.send(f"{E('error')} Error: `{error}`")

async def main():
    for cog in COGS:
        await bot.load_extension(cog)
        print(f"📦 {cog} loaded")
    await bot.start(TOKEN)

if __name__ == "__main__":
    asyncio.run(main())
