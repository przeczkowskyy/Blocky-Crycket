"""Makieta okna DAILY REWARDS i przycisku z kalendarzem w HUD (D-354, Paweł 26.12.2026).

Układ i liczby jak w src/client/NagrodyDzienneClient.client.luau i src/shared/NagrodyDzienneDane.luau (gracz na Lv 12,
dzień 4 do odebrania). Rysuje tymi samymi częściami co tools/sklep_premium_makieta.py.

    python -B tools/nagrody_dzienne_makieta.py     → assets/makiety/candy-sky/54a_nagrody_dzienne.jpg, 54b_nagrody_hud.jpg
"""
import os
import sys

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sklep_premium_makieta as M  # noqa: E402

S, INK, BIALY, ZLOTY = M.S, M.INK, M.BIALY, (255, 222, 84)
POZIOM, DZIS = 12, 4
NAGRODY = [("ryb", 5), ("dia", 15), ("ryb", 10), ("dia", 25), ("ryb", 15), ("exp", 15), ("oba", (75, 30))]


def rybki(walki):
    n, krok = walki * (22 + 9 * (POZIOM - 1)), 10
    while n / krok >= 100:
        krok *= 10
    n = int(n / krok + 0.5) * krok
    return "+%s" % (n if n < 10000 else "%.3gK" % (n / 1000))


def okno():
    p = M.Plotno(1, 1)
    p.im = M.tlo_gry()
    kaf = [M.wczytaj(f"CandyOkna/OknoPlyta{i}") for i in range(1, 5)]
    cal = Image.new("RGBA", (kaf[0].width * 2, kaf[0].height * 2))
    for i, k in enumerate(kaf):
        cal.alpha_composite(k, ((i % 2) * kaf[0].width, (i // 2) * kaf[0].height))
    x0, y0, x1, y1 = M.OKNO
    p.wklej(cal.resize((round((x1 - x0) * S), round((y1 - y0) * S)), Image.LANCZOS), x0, y0)
    p.napis(961, 93, "DAILY REWARDS", 70, BIALY, "mm", 4.5)
    p.wklej(M.wczytaj("CandyKit/CandyX"), 1787, 113, 96, 96, "mm")
    KX, KY, KW, KH, OD = 206, 240, 322, 276, 16
    for i, (co, ile) in enumerate(NAGRODY):
        duzy = i == 6
        x = KX + 3 * (KW + OD) if duzy else KX + (i % 3) * (KW + OD)
        y = KY if duzy else KY + (i // 3) * (KH + OD)
        w, h = (1714 - x, 2 * KH + OD) if duzy else (KW, KH)
        dzis = i + 1 == DZIS
        p.wklej(M.slice9(M.wczytaj("CandyOkna/SklKarta"), w, h, 34, 0.9), x, y)
        if dzis:
            ImageDraw.Draw(p.im).rounded_rectangle(((x - 4) * S, (y - 4) * S, (x + w + 4) * S, (y + h + 4) * S), 36 * S,
                                                   fill=(255, 243, 196), outline=(255, 184, 46), width=8 * S)
        cx = x + w / 2
        p.napis(cx, y + (50 if duzy else 40), "TODAY" if dzis else f"DAY {i + 1}", 60 if duzy else 46, ZLOTY if dzis else BIALY, "mm", 4)
        if duzy:
            p.wklej(M.wczytaj("SklepRobux/ShopIconDailyChest"), cx, y + 228, 300, 300, "mm")
            p.wklej(M.wczytaj("CandyOkna/SklDiament"), cx - 136, y + 428, 74, 74, "mm")
            p.napis(cx + 44, y + 432, f"+{ile[0]}", 64, BIALY, "mm", 5)
            p.wklej(M.wczytaj("GoldFish"), cx - 136, y + 512, 80, 80, "mm")
            p.napis(cx + 44, y + 516, rybki(ile[1]), 64, BIALY, "mm", 5)
        else:
            ik = {"ryb": "GoldFish", "dia": "SklepRobux/ShopIconGemsS", "exp": "SklepRobux/ShopIconPotionExp"}[co]
            p.wklej(M.wczytaj(ik), cx, y + 138, 142, 142, "mm")
            t = {"ryb": lambda: rybki(ile), "dia": lambda: f"+{ile}", "exp": lambda: f"2X EXP {ile} MIN"}[co]()
            p.napis(cx, y + 238, t, 42 if co == "exp" else 54, BIALY, "mm", 4)
        if i + 1 < DZIS:
            z = Image.new("RGBA", p.im.size)
            d = ImageDraw.Draw(z)
            d.rounded_rectangle((x * S, y * S, (x + w) * S, (y + h) * S), 34 * S, fill=(196, 214, 236, 166))
            p.im.alpha_composite(z)
            ptaszek(p, cx, y + h / 2 + 8, 62)
    p.wklej(M.pigulka("CandyKit/CandyPillYellow", 620, 104), 960 - 310, 880 - 52)
    p.napis(960, 876, "CLAIM!", 56, BIALY, "mm", 5)
    return p


def ptaszek(p, x, y, r):
    d = ImageDraw.Draw(p.im)
    pk = [((x - r * 0.75) * S, (y + 0) * S), ((x - r * 0.15) * S, (y + r * 0.6) * S), ((x + r * 0.85) * S, (y - r * 0.6) * S)]
    for gr, kol in ((38, INK), (24, (88, 220, 74))):
        d.line(pk, fill=kol, width=gr * S, joint="curve")
        for a, b in pk:
            q = gr * S / 2
            d.ellipse((a - q, b - q, a + q, b + q), fill=kol)


def hud():
    im = Image.open(M.CEL / "01_hud.jpg").convert("RGBA").crop((1320, 0, 1920, 338))
    p = M.Plotno(1, 1)
    p.im = im.resize((im.width * S, im.height * S), Image.LANCZOS)
    b = 92
    zeb = M.wczytaj("CandyOkna/OpcjeIkony")
    import json
    cz = json.loads((M.P / "CandyOkna/okna.json").read_text(encoding="utf-8"))["opcje"]["czesci"]["Zebatka"]
    x, y, w, h = cz if isinstance(cz, list) else (cz["x"], cz["y"], cz["w"], cz["h"])
    p.wklej(zeb.crop((x, y, x + w, y + h)), 600 - 14 - b / 2, 28 + b / 2, b, b, "mm")
    kx = 600 - 14 - b - 10 - b / 2
    p.wklej(M.wczytaj("SklepRobux/ShopIconDailyCalendar"), kx, 28 + b / 2, b, b, "mm")
    d = ImageDraw.Draw(p.im)
    cx, cy, r = kx + b * 0.36, 28 + b * 0.14, b * 0.18
    d.ellipse(tuple(v * S for v in (cx - r, cy - r, cx + r, cy + r)), fill=(232, 56, 64), outline=INK, width=2 * S)
    p.napis(cx, cy, "!", 28, BIALY, "mm")
    return p


if __name__ == "__main__":
    okno().im.convert("RGB").resize((M.W, M.H), Image.LANCZOS).save(M.CEL / "54a_nagrody_dzienne.jpg", quality=92)
    hud().im.convert("RGB").save(M.CEL / "54b_nagrody_hud.jpg", quality=92)
    print("ok")
