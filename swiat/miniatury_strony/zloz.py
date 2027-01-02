# -*- coding: utf-8 -*-
"""Miniatury strony gry: jedna czynność gracza na obrazek, modele i ikony z gry, zero generowania.

    python -B swiat/miniatury_strony/zloz.py <folder z częściami> <folder wyjścia> [numer …]
"""
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
W_, WY = sys.argv[1], sys.argv[2]
W, H = 1920, 1080
GRANAT = (28, 18, 58)
FONT = os.path.join(REPO, "assets/fonts/LuckiestGuy-Regular.ttf")
IK = os.path.join(REPO, "assets/processed/")


def obrys(a, r, kolor=GRANAT):
    """Gruby kontur naklejki wokół postaci."""
    im = Image.new("RGBA", (a.width + 2 * r + 4, a.height + 2 * r + 4))
    im.paste(a, (r + 2, r + 2))
    m = im.getchannel("A")
    g = m.filter(ImageFilter.GaussianBlur(r / 2)).point(lambda v: min(255, max(0, (v - 14) * 9)))
    t = Image.new("RGBA", im.size, kolor + (255,))
    t.putalpha(ImageChops.lighter(g, m))
    return Image.alpha_composite(t, im)


def wez(n, wys=None, szer=None, lustro=False, kat=0, r=7, jasno=1.0, nasyc=1.0):
    a = Image.open(n if os.path.isabs(n) else os.path.join(W_, n + ".png")).convert("RGBA")
    a = a.crop(a.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
    s = wys / a.height if wys else szer / a.width
    a = a.resize((max(1, round(a.width * s)), max(1, round(a.height * s))), Image.LANCZOS)
    if jasno != 1 or nasyc != 1:
        al = a.getchannel("A")
        a = ImageEnhance.Color(ImageEnhance.Brightness(a.convert("RGB")).enhance(jasno)).enhance(nasyc).convert("RGBA")
        a.putalpha(al)
    if lustro:
        a = a.transpose(Image.FLIP_LEFT_RIGHT)
    if kat:
        a = a.rotate(kat, Image.BICUBIC, expand=True)
    return obrys(a, r) if r else a


def daj(t, a, x, y, cien=False, blask=None):
    """Środek obrazka w (x, y); z cieniem y to stopy."""
    if cien:
        c = Image.new("RGBA", t.size)
        b = a.width * .36
        ImageDraw.Draw(c).ellipse((x - b, y - b * .2, x + b, y + b * .2), fill=(30, 30, 70, 120))
        t.alpha_composite(c.filter(ImageFilter.GaussianBlur(12)))
        y -= a.height / 2 - 12
    if blask:
        k, r = blask
        g = Image.new("RGBA", t.size, k + (0,))
        m = Image.new("L", t.size)
        m.paste(a.getchannel("A"), (round(x - a.width / 2), round(y - a.height / 2)))
        g.putalpha(m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * 1.7))))
        t.alpha_composite(g)
    p = Image.new("RGBA", t.size)
    p.paste(a, (round(x - a.width / 2), round(y - a.height / 2)))
    t.alpha_composite(p)


def tlo(n, rozm=5, jasno=1.0, nasyc=1.45, przytnij=None):
    a = Image.open(os.path.join(W_, n + ".png")).convert("RGB")
    if przytnij:
        a = a.crop(przytnij)
    a = a.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(rozm))
    return ImageEnhance.Color(ImageEnhance.Brightness(a).enhance(jasno)).enhance(nasyc).convert("RGBA")


def promienie(t, x, y, kolor=(255, 255, 255), moc=90, ile=18, r=2200, gasnie=900):
    p = Image.new("L", t.size)
    d = ImageDraw.Draw(p)
    for i in range(ile):
        a = 2 * math.pi * i / ile
        b = math.pi / ile * .5
        d.polygon([(x, y), (x + r * math.cos(a - b), y + r * math.sin(a - b)), (x + r * math.cos(a + b), y + r * math.sin(a + b))], fill=moc)
    m = Image.radial_gradient("L").resize((2 * gasnie, 2 * gasnie)).point(lambda v: max(0, 255 - int(v * 1.42)))
    g = Image.new("L", t.size)
    g.paste(m, (round(x - gasnie), round(y - gasnie)))
    o = Image.new("RGBA", t.size, kolor + (0,))
    o.putalpha(ImageChops.multiply(p.filter(ImageFilter.GaussianBlur(2)), g))
    t.alpha_composite(o)
    o.putalpha(g.point(lambda v: int(v * .55)) if moc > 120 else g.point(lambda v: int(v * .12)))
    t.alpha_composite(o)


def napis(txt, rozm, gora=(255, 240, 70), dol=(255, 140, 20), ob=None, kat=0):
    f = ImageFont.truetype(FONT, rozm)
    ob = ob or max(6, rozm // 9)
    b = f.getbbox(txt, stroke_width=ob)
    w, h = b[2] - b[0] + 20, b[3] - b[1] + 20 + rozm // 12
    o = (10 - b[0], 10 - b[1])
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for k in range(rozm // 12, -1, -1):                                       # gruby spód jak w logo
        d.text((o[0], o[1] + k), txt, font=f, fill=GRANAT, stroke_width=ob, stroke_fill=GRANAT)
    m = Image.new("L", (w, h))
    ImageDraw.Draw(m).text(o, txt, font=f, fill=255)
    bb = m.getbbox()
    g = Image.new("RGBA", (w, h))
    dg = ImageDraw.Draw(g)
    for y in range(h):
        u = min(1, max(0, (y - bb[1]) / (bb[3] - bb[1])))
        dg.line((0, y, w, y), fill=tuple(round(gora[i] + (dol[i] - gora[i]) * u) for i in range(3)) + (255,))
    im.paste(g, (0, 0), m)
    return im.rotate(kat, Image.BICUBIC, expand=True) if kat else im


def tytul(t, txt, rozm=190, y=135, kat=2):
    a = napis(txt, rozm)
    if a.width > W - 110:
        a = napis(txt, int(rozm * (W - 110) / a.width))
    daj(t, a.rotate(kat, Image.BICUBIC, expand=True), W / 2, y)


def strzalka(dl, gr=120, kolor=((255, 226, 60), (255, 130, 20)), kat=0):
    s, k = 4, gr
    im = Image.new("L", (dl * s, k * 2 * s))
    ImageDraw.Draw(im).polygon([(x * s, y * s) for x, y in ((20, k * .62), (dl - k, k * .62), (dl - k, 14), (dl - 14, k), (dl - k, 2 * k - 14), (dl - k, k * 1.38), (20, k * 1.38))], fill=255)
    m = im.resize((dl, k * 2), Image.LANCZOS)
    g = Image.new("RGBA", m.size)
    d = ImageDraw.Draw(g)
    for y in range(m.height):
        u = y / m.height
        d.line((0, y, dl, y), fill=tuple(round(kolor[0][i] + (kolor[1][i] - kolor[0][i]) * u) for i in range(3)) + (255,))
    g.putalpha(m)
    return obrys(g, 12).rotate(kat, Image.BICUBIC, expand=True)


def gwiazda(r, ile, kolor, wn=.62, ziarno=1):
    """Komiksowy wybuch."""
    rn, n = random.Random(ziarno), 2 * r + 8
    im = Image.new("RGBA", (n * 2, n * 2), kolor + (0,))
    p = []
    for i in range(ile * 2):
        q = 2 * r * (rn.uniform(.86, 1) if i % 2 == 0 else wn * rn.uniform(.92, 1.05))
        a = math.pi * i / ile
        p.append((n + q * math.cos(a), n + q * math.sin(a)))
    ImageDraw.Draw(im).polygon(p, fill=kolor + (255,))
    return im.resize((n, n), Image.LANCZOS)


def iskry(t, x, y, ile=40, r=(120, 420), kol=((255, 240, 140), (255, 180, 40), (255, 255, 255)), ziarno=3, gora=False):
    rn = random.Random(ziarno)
    w = Image.new("RGBA", t.size)
    d = ImageDraw.Draw(w)
    for _ in range(ile):
        a = rn.uniform(-math.pi, 0) if gora else rn.uniform(0, 2 * math.pi)
        q, dl, g = rn.uniform(*r), rn.uniform(18, 60), rn.randint(5, 11)
        d.line((x + q * math.cos(a), y + q * math.sin(a), x + (q + dl) * math.cos(a), y + (q + dl) * math.sin(a)), fill=rn.choice(kol) + (255,), width=g)
    t.alpha_composite(w.filter(ImageFilter.GaussianBlur(9)))
    t.alpha_composite(w)


def smuga(t, x, y, r, a0, a1, kolor=(255, 190, 50), gr=90):
    """Łuk zamachu: gruby w środku, cienki na końcach."""
    w = Image.new("RGBA", t.size)
    d = ImageDraw.Draw(w)
    for k, (ko, g) in enumerate(((kolor, gr), ((255, 255, 255), gr * .45))):
        zew, wew = [], []
        for i in range(61):
            u = i / 60
            a = math.radians(a0 + (a1 - a0) * u)
            s = g * math.sin(math.pi * u) / 2
            zew.append((x + (r + s) * math.cos(a), y + (r + s) * math.sin(a)))
            wew.append((x + (r - s) * math.cos(a), y + (r - s) * math.sin(a)))
        d.polygon(zew + wew[::-1], fill=ko + (255,))
    t.alpha_composite(w.filter(ImageFilter.GaussianBlur(14)))
    t.alpha_composite(w)


def skl(n, r=170, kat=0):
    return wez(IK + "Kuznia/KuzniaSkl%s.png" % n, wys=r, kat=kat, r=6)


def ocena(n, r):
    return Image.open(IK + "CandyKuznia/Ocena%s.png" % n).convert("RGBA").resize((round(r * (1.46 if n == "SSS" else 1)), r), Image.LANCZOS)


def winieta(t, moc=90):
    m = Image.radial_gradient("L").resize((W, H)).point(lambda v: int(max(0, v - 120) / 135 * moc))
    o = Image.new("RGBA", t.size, GRANAT + (0,))
    o.putalpha(m)
    t.alpha_composite(o)


# ------------------------------------------------------------------ sceny
def walka(t):
    promienie(t, 1130, 640, moc=100)
    daj(t, wez("p_lesny_slime_trafienie5", wys=640, kat=-9, lustro=False, nasyc=1.1), 1385, 1010, cien=True)
    daj(t, wez("kot_goly_mlot13", wys=720, lustro=True, jasno=1.08), 590, 1040, cien=True)
    daj(t, gwiazda(210, 12, (255, 150, 30)), 1045, 770)
    daj(t, gwiazda(140, 11, (255, 245, 190), ziarno=4), 1045, 770)
    iskry(t, 1045, 770, 34, (150, 330))


def s2():
    t = tlo("las")
    walka(t)
    daj(t, obrys(gwiazda(165, 13, (255, 90, 50), .78, 7), 10), 1690, 405)
    daj(t, napis("-974", 120, (255, 255, 255), (255, 236, 120), kat=8), 1690, 405)
    for n, x, y, k in (("KulaSlime", 1120, 385, 12), ("KulaSlime", 1330, 300, -14), ("KulaSlime", 1800, 700, 20)):
        daj(t, skl(n, 130, k), x, y, blask=((255, 255, 200), 14))
    tytul(t, "FIGHT MONSTERS!")
    return t


def s3():
    t = tlo("kuznia", 4, .95)
    promienie(t, 1010, 560, (255, 200, 90), 130, gasnie=1000)
    daj(t, wez("kowadlo", szer=700, jasno=1.1), 1040, 1050, cien=True)
    daj(t, wez("miecz", wys=600, kat=-38, r=9), 1020, 520, blask=((90, 240, 255), 34))
    iskry(t, 1030, 690, 46, (130, 430), gora=True)
    daj(t, wez("kot_goly_mlot4", wys=740, jasno=1.1), 1570, 1040, cien=True)
    for n, x, y, k in (("KulaSlime", 190, 420, -8), ("Grzyb", 400, 560, 8), ("KielWilka", 190, 720, 0)):
        daj(t, skl(n, 220, k), x, y, blask=((255, 255, 210), 18))
    daj(t, strzalka(330, 95), 640, 660)
    tytul(t, "FORGE YOUR GEAR!")
    return t


def s4():
    t = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(t)
    for y in range(H):
        u = y / H
        d.line((0, y, W, y), fill=(round(70 + 60 * u), round(60 + 20 * u), round(190 + 40 * u), 255))
    promienie(t, 1530, 600, (255, 220, 255), 150, gasnie=1150)
    daj(t, wez("kot_goly_stoi", wys=560, jasno=1.1), 285, 1035, cien=True)
    daj(t, ocena("F", 190).rotate(8, Image.BICUBIC, expand=True), 130, 400)
    daj(t, wez("kot_smok_wiwat20", wys=880, jasno=1.25, r=9), 1530, 1060, cien=True)
    daj(t, strzalka(680, 160, kat=14), 840, 650)
    for i, n in enumerate(("D", "B", "S")):
        daj(t, ocena(n, 120 + 16 * i), 615 + 165 * i, 706 - 41 * i)
    daj(t, ocena("SSS", 250).rotate(-8, Image.BICUBIC, expand=True), 1705, 900, blask=((255, 255, 255), 24))
    iskry(t, 1530, 600, 30, (430, 620), ((255, 255, 255), (150, 245, 255), (255, 200, 255)))
    tytul(t, "UPGRADE TO SSS!")
    return t


def s5():
    t = tlo("las", 7, 1.05, przytnij=(300, 150, 1620, 892))
    promienie(t, 960, 560, (255, 250, 170), 130)
    daj(t, wez("pet2", wys=660), 375, 1040, cien=True)
    daj(t, wez("pet1", wys=600), 1555, 1040, cien=True)
    daj(t, wez("jajko", wys=760, jasno=1.25, nasyc=1.2, r=9), 965, 1050, cien=True, blask=((255, 236, 120), 40))
    iskry(t, 965, 620, 34, (400, 560))
    tytul(t, "HATCH PETS!")
    return t


def s6():
    t = tlo("bagno", 5, .92)
    promienie(t, 1330, 520, (255, 120, 90), 120, gasnie=1100)
    daj(t, wez("boss", wys=980, jasno=1.08, nasyc=1.15, r=9), 1350, 1075, cien=True)
    daj(t, wez("kot_smok_atak13", wys=600, lustro=True, jasno=1.25, r=8), 480, 1045, cien=True)
    daj(t, gwiazda(150, 12, (120, 235, 255)), 905, 850)
    daj(t, gwiazda(95, 11, (255, 255, 255), ziarno=4), 905, 850)
    iskry(t, 905, 850, 28, (110, 260), ((255, 255, 255), (120, 235, 255)))
    a = napis("BEAT THE", 165)
    b = napis("BOSS!", 260, (255, 120, 80), (225, 25, 40))
    daj(t, a.rotate(3, Image.BICUBIC, expand=True), 470, 130)
    daj(t, b.rotate(3, Image.BICUBIC, expand=True), 470, 325)
    return t


def s1():
    """Okładka: cała pętla gry na jednym obrazku."""
    wyc = []
    a = tlo("las")
    promienie(a, 470, 640, moc=100)
    daj(a, wez("p_lesny_slime_trafienie5", wys=350, kat=-9), 505, 985, cien=True)
    daj(a, wez("kot_goly_mlot13", wys=480, lustro=True, jasno=1.1), 222, 1000, cien=True)
    daj(a, gwiazda(105, 12, (255, 150, 30)), 400, 845)
    daj(a, gwiazda(66, 11, (255, 245, 190), ziarno=4), 400, 845)
    for n, x, y, k in (("KulaSlime", 560, 545, 10), ("KulaSlime", 440, 455, -10)):
        daj(a, skl(n, 115, k), x, y, blask=((255, 255, 200), 14))
    wyc.append(a)
    b = tlo("kuznia", 4, .95)
    promienie(b, 960, 640, (255, 190, 80), 150, gasnie=700)
    daj(b, wez("kowadlo", szer=480, jasno=1.15), 960, 1040, cien=True)
    daj(b, wez("miecz", wys=520, kat=-30), 960, 580, blask=((90, 240, 255), 30))
    iskry(b, 965, 770, 34, (90, 280), gora=True)
    wyc.append(b)
    c = tlo("bagno", 5)
    promienie(c, 1590, 620, (255, 250, 190), 150)
    daj(c, wez("kot_smok_wiwat20", wys=720, jasno=1.25, r=8), 1590, 1050, cien=True)
    wyc.append(c)
    t = wyc[0]
    gr = [(735, 655), (1290, 1210)]                                            # skośne cięcia: x u góry, x na dole
    for im, (g, dl) in zip(wyc[1:], gr):
        m = Image.new("L", (W, H))
        ImageDraw.Draw(m).polygon([(g, 0), (W, 0), (W, H), (dl, H)], fill=255)
        t.paste(im, (0, 0), m)
    d = ImageDraw.Draw(t)
    for g, dl in gr:
        d.line((g, -10, dl, H + 10), fill=GRANAT + (255,), width=34)
        d.line((g, -10, dl, H + 10), fill=(255, 255, 255, 255), width=16)
    for txt, x, r in (("FIGHT", 355, 180), ("FORGE", 1005, 160), ("LEVEL UP", 1600, 138)):
        daj(t, napis(txt, r).rotate(3, Image.BICUBIC, expand=True), x, 140)
    for x in (695, 1250):
        daj(t, strzalka(210, 85), x, 560)
    return t


SCENY = {"1": ("1_fight_forge_level_up", s1), "2": ("2_fight_monsters", s2), "3": ("3_forge_your_gear", s3), "4": ("4_upgrade_to_sss", s4), "5": ("5_hatch_pets", s5), "6": ("6_beat_the_boss", s6)}
os.makedirs(WY, exist_ok=True)
for k in sys.argv[3:] or SCENY:
    n, f = SCENY[k]
    im = f()
    im.convert("RGB").save(os.path.join(WY, n + ".jpg"), quality=93)
    print(n, flush=True)
