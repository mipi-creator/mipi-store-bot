# ===== EMOJI MIPI STORE =====
# Ganti pakai emoji Nitro: <:nama:id>  atau gerak: <a:nama:id>
# Cara ambil: ketik \:namaemoji: di Discord, copy hasilnya

EMOJI = {
    "ticket": "<a:ticket2:1584644586410737785>",
    "pricelist": "<a:label:1585122784630022154>",
    "pay": "<:pay:1584321991215947926>",
    "saldo": "<a:duit2:1584939574642352198>",
    "stock": "<a:box:1585126510770131055>",
    "promo": "<:promo:1580555700495716352>",
    "sultan": "<a:dm:1584937348028829756>",
    "vouch": "<a:star:1585127527712817202>",
    "reputation": "<a:emoji_74:1585125805153853481>",
    "admin": "<a:adminmp:1585128532625850460>",
    "jualan": "<a:Keranjang:1584642751960457376>",
    "toko": "<a:emoji_2:1577198135183282369>",
    "music": "<a:music:1585134287257206784>",
    "vilog": "<a:robux1:1585524561498345594>",
    "send": "<a:robux1:1585524561498345594>",
    "payout": "<a:robux1:1585524561498345594>",
    "nitro": "<a:nitro1:1584936583990214656>",
    "serverboost": "<a:boost:1584641413235212449>",
    "limited": "<a:cris1:1584939500721672222>",
    "offsale": "<a:cris:1584936505296814080>",
    "robloxplus": "<:robloxplus:1585124907384307793>",
    "jasabot": "<:bot_dc:1580555027758579722>",
    "jasasetup": "<a:box:1585126510770131055>",
    "perbaikidc": "<:coding:1580556130009088040>",
    "done": "<a:emoji_74:1585125820815507546>",
    "habis": "<a:sold:1585140561437007992>",
    "ready": "<a:HXboxopen:980789202839027772>",
    "error": "<a:awas:1584937507987136573>",
    "loading": "<a:loading:1585142205675208746>",
    "buyer": "<a:rmb:1584937578811891794>",
    "produk": "<a:box:1585126510770131055>",
    "nominal": "<a:moni:1584937797750493345>",
    "tanggal": "<:date:1585147960692310177>",
    "open": "<a:emoji_85:1585142233034653786> ",
    "close": "<a:loading:1585142205675208746> ",
}

def E(k):
    return EMOJI.get(k, "<a:partic:1584937646319476766>")

def PE(k):
    import discord
    v = EMOJI.get(k, "<a:partic:1584937646319476766>")
    try:
        return discord.PartialEmoji.from_str(v)
    except:
        return v
