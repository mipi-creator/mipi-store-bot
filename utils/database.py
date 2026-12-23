import json, os
from datetime import datetime, timezone, timedelta
from config import *

WITA = timezone(timedelta(hours=8))

def load(path, default):
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(path):
        save(path, default)
        return json.loads(json.dumps(default))
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return json.loads(json.dumps(default))

def save(path, data):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def get_cfg():
    c = load(CFG_FILE, CFG_DEFAULT)
    for k, v in CFG_DEFAULT.items():
        c.setdefault(k, v)
    return c

def get_pay():
    p = load(PAY_FILE, PAY_DEFAULT)
    for k, v in PAY_DEFAULT.items():
        p.setdefault(k, v)
    return p

def get_pl(): return load(PL_FILE, PRICELIST_DEFAULT)
def get_stock(): return load(STOCK_FILE, STOCK_DEFAULT)
def get_promo(): return load(PROMO_FILE, PROMO_DEFAULT)
def get_saldo(): return load(SALDO_FILE, {})
def get_level(): return load(LEVEL_FILE, {})
def get_orders(): return load(ORDER_FILE, [])

def is_admin(user):
    return user.id in ADMIN_IDS or getattr(user, "guild_permissions", None) and user.guild_permissions.administrator

def rp(n):
    return "Rp " + f"{int(n):,}".replace(",", ".")

def now_str():
    return datetime.now(WITA).strftime("%d/%m/%Y %H:%M WITA")

def today_str():
    return datetime.now(WITA).strftime("%Y-%m-%d")

def next_counter(path):
    d = load(path, {"count": 0})
    d["count"] += 1
    save(path, d)
    return d["count"]
