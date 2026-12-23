import os

# ===== TOKEN (isi di hosting, JANGAN tulis di sini) =====
TOKEN = os.getenv("DISCORD_TOKEN")
VOICE_CHANNEL_ID = int(os.getenv("VOICE_CHANNEL_ID", "0"))
SPOTIFY_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

# ===== ADMIN & CHANNEL =====
ADMIN_IDS = []  # isi ID Discord lu di sini
LOG_CHANNEL_ID = 1577221997166067754
VOUCH_CHANNEL_ID = 1577220207313682434
REPUTATION_CHANNEL_ID = 1577220129840955422
TICKET_CATEGORY_ID = 1577220968865079338
STATUS_SHOP_CHANNEL_ID = 1577218560084934740
OPERATIONAL_CHANNEL_ID = 1577218742008418365
TOP_SULTAN_CHANNEL_ID = 1577219956251164722

# ===== TOKO =====
SHOP_NAME = "MIPI STORE"
BANNER = "https://raw.githubusercontent.com/mipistore/mipi-music-bot/main/IMG_7920.jpeg"
OPEN_TIME = "08:00"
CLOSE_TIME = "23:00"

# ===== WARNA =====
PINK = 0xFF70A6
BLUE = 0x5865F2
DARK = 0x2B2D31
GREEN = 0x57F287
GOLD = 0xFEE75C
RED = 0xED4245
PURPLE = 0x9B59B6

# ===== FILE DATA =====
DATA_DIR = "data"
PL_FILE = "data/pricelist.json"
CFG_FILE = "data/config.json"
PAY_FILE = "data/pay_config.json"
STOCK_FILE = "data/stock.json"
PROMO_FILE = "data/promo.json"
LEVEL_FILE = "data/level.json"
SALDO_FILE = "data/saldo.json"
ORDER_FILE = "data/orders.json"
TICKET_FILE = "data/ticket_counter.json"
VOUCH_FILE = "data/vouch_counter.json"
REP_FILE = "data/reputation_counter.json"
AFK_FILE = "data/afk.json"
WARN_FILE = "data/warn.json"
BLACKLIST_FILE = "data/blacklist.json"
GIVE_FILE = "data/giveaway.json"
TOP_SULTAN_MSG_FILE = "data/topsultan_msg.json"
STATUS_MSG_FILE = "data/status_msg.json"
OPERATIONAL_MSG_FILE = "data/operational_msg.json"

# ===== DATA AWAL =====
CFG_DEFAULT = {"banner": BANNER, "dm_promo_on": True, "dm_review_on": True, "promo_text": "Halo! Lagi cari Robux murah dan aman? MIPI STORE tempatnya!", "shop_name": SHOP_NAME, "maintenance": False, "join_reward": 50, "daily_reward": 100, "shop_status": "open", "open_time": OPEN_TIME, "close_time": CLOSE_TIME, "status_reason": ""}
PAY_DEFAULT = {"qris_url": BANNER, "qris_name": SHOP_NAME, "note": "Kirim bukti TF ke tiket! Jangan TF sebelum admin konfirmasi!"}
STOCK_DEFAULT = {"vilog": 10000, "send": 10000, "payout": 5000, "nitro": 5, "offsale": 20, "limited": 10, "serverboost": 100, "robloxplus": 50, "jasabot": 999, "jasasetup": 999, "perbaikidc": 999}
PROMO_DEFAULT = [{"code": "MIPI10", "disc": 10, "desc": "Diskon 10 persen All Item", "active": True}]
PRICELIST_DEFAULT = {
    "vilog": {"title": "Robux Vilog", "emoji": "📁", "items": "100 Robux - Rp 18.500\n500 Robux - Rp 80.000\n1000 Robux - Rp 160.000"},
    "send": {"title": "Robux Send", "emoji": "📁", "items": "100 Robux - Rp 15.500\n500 Robux - Rp 73.000\n1000 Robux - Rp 145.000"},
    "payout": {"title": "Robux Payout", "emoji": "📁", "items": "500 Robux - Rp 67.500\n1000 Robux - Rp 135.000\nMin Order 500 | Rate 135"},
    "nitro": {"title": "Nitro Boost - Via Login", "emoji": "💎", "items": "Nitro Boost 1 Bulan - HABIS\nNitro Boost 3 Bulan - Rp 35.000"},
}
