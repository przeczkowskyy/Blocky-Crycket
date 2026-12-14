#!/usr/bin/env python3
"""Makieta 46: zakładka SKILLS w oknie drzewka (playtest #9, propozycja do akceptacji Pawła).

Okno drzewka Candy Sky (DrzOkno1..4, jak w grze od 9.12) z trzecią zakładką SKILLS: trzy sloty walki (zajęty, pusty,
zamknięty), lista umiejętności klasy (kupione i jeszcze zamknięte w drzewku), karta wybranej umiejętności z liczbami
(D-276: każdy poziom ponad 1 = +10% siły). Wzór układu: przyjęte okno petów (makieta 10).
Tylko istniejące części z assets/processed/ — bez generowania grafik. Nic nie trafia do gry.

    python assets/makiety/candy-sky/kod/zakladka_umiejetnosci_makieta.py [plik_wyjscia.jpg]
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(TU, '..', '..', '..', '..'))
AP = os.path.join(REPO, 'assets', 'processed')
FON = os.path.join(TU, 'fonty')
IKP = os.path.join(TU, 'pety_candy', 'pety_ikony')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, 'assets', 'makiety', 'candy-sky', '46_zakladka_umiejetnosci.jpg')
INK, CIEMNY, SZARY = (16, 14, 20), (30, 52, 86), (96, 124, 160)
FIOLET, ZIELONY, NIEB = (158, 92, 226), (58, 168, 72), (44, 132, 226)


def obraz(*p):
    return Image.open(os.path.join(AP, *p)).convert('RGBA')


def font(nazwa, px, war=None):
    f = ImageFont.truetype(os.path.join(FON, nazwa), max(6, int(round(px))))
    if war:
        f.set_variation_by_name(war)
    return f


def tyt(d, tekst, x, y, px, kotw='mm', maks=None, barwa=(255, 255, 255), obrys=0.085):
    f = font('LuckiestGuy.ttf', px)
    while maks and d.textlength(tekst, font=f) > maks and px > 8:
        px -= 1
        f = font('LuckiestGuy.ttf', px)
    gr = max(2, int(round(px * obrys)))
    yy = y + px * 0.06
    d.text((x, yy + gr), tekst, font=f, fill=INK, anchor=kotw, stroke_width=gr, stroke_fill=INK)
    d.text((x, yy), tekst, font=f, fill=barwa, anchor=kotw, stroke_width=gr, stroke_fill=INK)


def tresc(d, tekst, x, y, px, kotw='lm', barwa=CIEMNY, war='SemiBold'):
    d.text((x, y), tekst, font=font('Fredoka.ttf', px, war), fill=barwa, anchor=kotw)


def skaluj_w(im, w):
    return im.resize((int(round(w)), int(round(im.height * w / im.width))), Image.LANCZOS)


def wklej(ob, im, cx, cy):
    ob.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))


def pigulka(im, w, h):
    """Pigułka rozciągnięta w poziomie: końce (po pół wysokości) bez zmian, środek rozciągnięty."""
    s = im.resize((max(1, int(round(im.width * h / im.height))), int(h)), Image.LANCZOS)
    k = int(h * 0.55)
    w = int(w)
    if w <= 2 * k:
        return s.resize((w, int(h)), Image.LANCZOS)
    out = Image.new('RGBA', (w, int(h)))
    out.paste(s.crop((0, 0, k, s.height)), (0, 0))
    out.paste(s.crop((k, 0, s.width - k, s.height)).resize((w - 2 * k, s.height), Image.LANCZOS), (k, 0))
    out.paste(s.crop((s.width - k, 0, s.width, s.height)), (w - k, 0))
    return out


def ikona(sciezka, bok):
    im = Image.open(sciezka).convert('RGBA')
    im = im.crop(im.getbbox())
    f = bok / max(im.size)
    return im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))), Image.LANCZOS)


def przygas(im, alfa=0.45, szary=0.75):
    a = np.asarray(im).astype(np.float32)
    l = a[..., :3].mean(axis=2, keepdims=True)
    a[..., :3] = a[..., :3] * (1 - szary) + l * szary
    a[..., 3] *= alfa
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def obwodka(im, barwa, gr):
    """Poświata wokół kształtu: obraz poszerzony o gr z każdej strony (wynik ma rozmiar im + 2 gr)."""
    al = Image.new('L', (im.width + 2 * gr, im.height + 2 * gr), 0)
    al.paste(im.getchannel('A').point(lambda v: 255 if v > 128 else 0), (gr, gr))
    al = al.filter(ImageFilter.MaxFilter(gr * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2))
    o = Image.new('RGBA', al.size, barwa + (0,))
    o.putalpha(al)
    return o


def ramka(ob, box, r=26, fill=(232, 243, 252, 240), linia=(150, 196, 232, 255), gr=4):
    w = Image.new('RGBA', ob.size, (0, 0, 0, 0))
    ImageDraw.Draw(w).rounded_rectangle(box, r, fill=fill, outline=linia, width=gr)
    ob.alpha_composite(w)


def kolko(ob, cx, cy, r, fill, napis, px):
    d = ImageDraw.Draw(ob)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=INK, width=3)
    tyt(d, napis, cx, cy - 1, px)


# ---------------------------------------------------------------- tło i okno
geo = json.load(open(os.path.join(AP, 'CandyDrzewko', 'drzewko.json'), encoding='utf-8'))
ekran = Image.open(os.path.join(TU, 'wejscie', 'tlo_miasteczko.jpg')).convert('RGB').resize((1920, 1080), Image.LANCZOS)
ekran = ekran.filter(ImageFilter.GaussianBlur(6))
ekran = Image.blend(ekran, Image.new('RGB', ekran.size, (20, 28, 48)), 0.45).convert('RGBA')

kafle = [obraz('CandyDrzewko', f'DrzOkno{i}.png') for i in range(1, 5)]
tw, th = geo['kafle']
okno = Image.new('RGBA', (tw, th))
okno.paste(kafle[0], (0, 0))
okno.paste(kafle[1], (kafle[0].width, 0))
okno.paste(kafle[2], (0, kafle[0].height))
okno.paste(kafle[3], (kafle[0].width, kafle[0].height))
px0, py0, px1, py1 = geo['panel']
ekran.alpha_composite(okno.resize((px1 - px0, py1 - py0), Image.LANCZOS), (px0, py0))
d = ImageDraw.Draw(ekran)
bx0, by0, bx1, by1 = geo['baner']
tyt(d, 'SKILL TREE', (bx0 + bx1) / 2, (by0 + by1) / 2 - 6, 66)

# zakładki: trzy węższe pigułki (baner zaczyna się na x = 623) — wybrana żółta
zz, zn = obraz('CandyDrzewko', 'DrzZakladkaZolta.png'), obraz('CandyDrzewko', 'DrzZakladkaNiebieska.png')
for i, (napis, akt) in enumerate((('PLAYER', False), ('PETS', False), ('SKILLS', True))):
    cx = 210 + i * 162
    wklej(ekran, pigulka(zz if akt else zn, 152, 54), cx, 141)
    tyt(d, napis, cx, 139, 29, maks=126)

# licznik Diamentów
wklej(ekran, pigulka(obraz('CandyDrzewko', 'DrzLicznik.png'), 196, 58), 1540, 141)
wklej(ekran, skaluj_w(obraz('CandyOkna', 'SklDiament.png'), 58), 1462, 139)
tyt(d, '860', 1560, 139, 34)

# ---------------------------------------------------------------- części wspólne
HEKS = {k: obraz('CandyDrzewko', f'DrzHeks{k}.png') for k in ('Bialy', 'Fioletowy', 'Szary', 'Zloty')}
IK = os.path.join(AP, 'DrzewkoHeksy')
KLODKA = os.path.join(IKP, 'klodka.png')
PTASZEK = os.path.join(IKP, 'ptaszek.png')
DIAM = obraz('CandyOkna', 'SklDiament.png')
LICO = (geo['heks']['lico_gora'] + geo['heks']['lico_dol']) / 2   # środek lica heksa (część wysokości obrazu)


def heks(kolor, cx, cy, w, ikona_nazwa=None, zamkniety=False, zaznaczony=False, cel=False):
    h = skaluj_w(HEKS[kolor], w)
    y0 = cy - h.height * LICO          # cy = środek lica
    if zaznaczony or cel:
        o = obwodka(h, (255, 214, 64) if zaznaczony else (120, 230, 120), 9)
        ekran.alpha_composite(o, (int(cx - w / 2) - 9, int(y0) - 9))
    ekran.alpha_composite(h, (int(cx - w / 2), int(y0)))
    if ikona_nazwa:
        ik = ikona(os.path.join(IK, ikona_nazwa + '.png'), w * 0.50)
        if zamkniety:
            ik = przygas(ik)
        wklej(ekran, ik, cx, cy - w * 0.06)
    if zamkniety:
        wklej(ekran, ikona(KLODKA, w * 0.26), cx + w * 0.24, cy + w * 0.12)
    return y0, y0 + h.height


# ---------------------------------------------------------------- sloty walki
mx0, my0, mx1, my1 = geo['mapa']
L0, L1 = mx0 + 26, 1262
ramka(ekran, (L0, 212, L1, 452))
d = ImageDraw.Draw(ekran)
tyt(d, 'BATTLE SLOTS', L0 + 22, 243, 30, kotw='lm')
tresc(d, '2 / 3 open', L0 + 250, 245, 22, barwa=SZARY)

SLOT_X, SLOT_Y, SLOT_W = (300, 500, 700), 352, 168
# I: zajęty (Power Slash, poziom 3)
heks('Fioletowy', SLOT_X[0], SLOT_Y, SLOT_W, 'HexPowerSlash')
kolko(ekran, SLOT_X[0] - 66, SLOT_Y - 64, 20, (40, 56, 110), 'I', 22)
d = ImageDraw.Draw(ekran)
tyt(d, 'POWER SLASH', SLOT_X[0], SLOT_Y + 52, 19, maks=150)
tyt(d, 'LV 3', SLOT_X[0] + 58, SLOT_Y - 58, 20, barwa=(255, 226, 90))
# II: pusty, cel dla wybranej umiejętności (zielona poświata)
heks('Bialy', SLOT_X[1], SLOT_Y, SLOT_W, cel=True)
kolko(ekran, SLOT_X[1] - 66, SLOT_Y - 64, 20, (40, 56, 110), 'II', 20)
d = ImageDraw.Draw(ekran)
tyt(d, '+', SLOT_X[1], SLOT_Y - 14, 64, barwa=(170, 206, 236))
tyt(d, 'EMPTY', SLOT_X[1], SLOT_Y + 52, 20, barwa=(150, 186, 216))
# III: zamknięty — kupuje się w drzewku (SKILL SLOT III, 30 Diamentów)
heks('Szary', SLOT_X[2], SLOT_Y, SLOT_W)
kolko(ekran, SLOT_X[2] - 66, SLOT_Y - 64, 20, (40, 56, 110), 'III', 17)
wklej(ekran, ikona(KLODKA, 58), SLOT_X[2], SLOT_Y - 18)
d = ImageDraw.Draw(ekran)
tyt(d, 'LOCKED', SLOT_X[2], SLOT_Y + 34, 20, barwa=(214, 222, 232))
wklej(ekran, skaluj_w(DIAM, 26), SLOT_X[2] - 26, SLOT_Y + 60)
tyt(d, '30', SLOT_X[2] + 8, SLOT_Y + 60, 20)

# zasady walki (jak TEAM BONUS w oknie petów)
tyt(d, 'IN BATTLE', 830, 243, 28, kotw='lm', barwa=(255, 214, 64))
for i, t in enumerate(('Active: cast when mana is full', 'Passive: works the whole fight', 'Slots open in the PLAYER tree')):
    y = 290 + i * 54
    ramka(ekran, (826, y - 22, 1236, y + 22), r=20, fill=(255, 255, 255, 255), linia=(190, 140, 236, 255), gr=3)
    tresc(ImageDraw.Draw(ekran), t, 846, y, 21)

# ---------------------------------------------------------------- umiejętności klasy (Wojownik)
ramka(ekran, (L0, 470, L1, 900))
d = ImageDraw.Draw(ekran)
tyt(d, 'WARRIOR SKILLS', L0 + 22, 500, 30, kotw='lm')
tresc(d, '4 / 8 unlocked', L0 + 290, 502, 22, barwa=SZARY)

SKILLE = [  # (ikona, nazwa, podpis, stan)  stan: 'slot' / 'wybrany' / 'mam' / 'zamk'
    ('HexPowerSlash', 'POWER SLASH', 'ACTIVE · LV 3/5', 'slot'),
    ('HexCrushingBlow', 'CRUSHING BLOW', 'ACTIVE · LV 2/5', 'wybrany'),
    ('HexShieldBlock', 'SHIELD BLOCK', 'PASSIVE · LV 1/5', 'mam'),
    ('HexColossus', 'COLOSSUS', 'PASSIVE', 'mam'),
    ('HexStoneSkin', 'STONE SKIN', 'IN TREE', 'zamk'),
    ('HexWarCry', 'WAR CRY', 'IN TREE', 'zamk'),
    ('HexRender', 'ARMOR RENDER', 'IN TREE', 'zamk'),
    ('HexBattleRhythm', 'BATTLE RHYTHM', 'IN TREE', 'zamk'),
]
TW = 148
for i, (ik, nazwa, podpis, stan) in enumerate(SKILLE):
    cx = 300 + (i % 5) * 200
    cy = 592 + (i // 5) * 178
    kolor = 'Szary' if stan == 'zamk' else ('Fioletowy' if stan == 'slot' else 'Bialy')
    heks(kolor, cx, cy, TW, ik, zamkniety=stan == 'zamk', zaznaczony=stan == 'wybrany')
    d = ImageDraw.Draw(ekran)
    if stan == 'slot':
        d.ellipse((cx - 70, cy - 66, cx - 30, cy - 26), fill=(58, 168, 72), outline=INK, width=3)
        wklej(ekran, ikona(PTASZEK, 24), cx - 50, cy - 46)
        kolko(ekran, cx + 52, cy - 50, 16, (40, 56, 110), 'I', 18)
    d = ImageDraw.Draw(ekran)
    barwa = (200, 208, 220) if stan == 'zamk' else (255, 255, 255)
    tyt(d, nazwa, cx, cy + 80, 21, maks=176, barwa=barwa)
    kol = SZARY if stan == 'zamk' else (FIOLET if podpis.startswith('PASSIVE') else NIEB)
    tresc(d, podpis, cx, cy + 102, 18, kotw='mm', barwa=kol)

# dół: podpowiedź i przycisk
tresc(d, 'TAP A SKILL, THEN EQUIP  ·  OR DRAG IT ONTO A SLOT', L0 + 8, 941, 22, barwa=(86, 122, 170), war='Bold')
wklej(ekran, pigulka(obraz('CandyKit', 'CandyPillBlue.png'), 250, 56), 1132, 941)
tyt(ImageDraw.Draw(ekran), 'UNEQUIP ALL', 1132, 938, 26)

# ---------------------------------------------------------------- karta wybranej umiejętności
kg = json.load(open(os.path.join(AP, 'CandyKarta', 'karta.json'), encoding='utf-8'))['karta']
rama = obraz('CandyKarta', 'CandyKartaRama.png')
KX0, KY0, KX1, KY1 = 1284, 210, 1744, 968
k = (KX1 - KX0) / rama.width
sg, sd = kg['slice_gora'], kg['slice_dol']
gora = rama.crop((0, 0, rama.width, sg)).resize((KX1 - KX0, int(sg * k)), Image.LANCZOS)
dol = rama.crop((0, rama.height - sd, rama.width, rama.height)).resize((KX1 - KX0, int(sd * k)), Image.LANCZOS)
srodek_h = (KY1 - KY0) - gora.height - dol.height
srodek = rama.crop((0, sg, rama.width, rama.height - sd)).resize((KX1 - KX0, srodek_h), Image.LANCZOS)
ekran.alpha_composite(gora, (KX0, KY0))
ekran.alpha_composite(srodek, (KX0, KY0 + gora.height))
ekran.alpha_composite(dol, (KX0, KY0 + gora.height + srodek_h))
# nagłówek barwiony na fiolet gałęzi umiejętności
nag = obraz('CandyKarta', 'CandyKartaNaglowek.png')
nx0, ny0, nx1, ny1 = kg['naglowek']
nag = nag.resize((int(nx1 * k), int(ny1 * k)), Image.LANCZOS)   # karta.json: [x, y, szerokość, wysokość]
a = np.asarray(nag).astype(np.float32)
a[..., :3] = a[..., :3] / 255.0 * np.array(FIOLET, dtype=np.float32)
ekran.alpha_composite(Image.fromarray(a.clip(0, 255).astype(np.uint8)), (int(KX0 + nx0 * k), int(KY0 + ny0 * k)))
fy0, fy1 = kg['fiolet']
d = ImageDraw.Draw(ekran)
KCX = (KX0 + KX1) / 2
tyt(d, 'CRUSHING BLOW', KCX, KY0 + (ny0 + ny1 * 0.40) * k, 40, maks=360)
tresc(d, 'ACTIVE  ·  WARRIOR', KCX, KY0 + (ny0 + ny1 * 0.80) * k, 21, kotw='mm', barwa=(240, 228, 255), war='Bold')

top = KY0 + (ny0 + ny1) * k
heks('Bialy', KCX, top + 66, 124, 'HexCrushingBlow')
d = ImageDraw.Draw(ekran)
tyt(d, 'LV 2/5', KCX + 92, top + 26, 24, barwa=(255, 226, 90))

WIERSZE = [  # (etykieta, linie, ikona po prawej)
    ('LEVEL', ['2 / 5  ·  skill power +10%'], None),
    ('MANA', ['100 to cast'], 'HexMana'),
    ('EFFECT', ['Damage 155% of a hit (physical)', 'Armor break 3 turns · 15% stun'], None),
    ('NEXT LEVEL', ['skill power +20%'], 'diam'),
]
y = top + 140
for etyk, linie, ik in WIERSZE:
    h = 40 + 26 * len(linie)
    ramka(ekran, (KX0 + 30, y, KX1 - 30, y + h), r=16, fill=(255, 255, 255, 255), linia=(150, 196, 232, 255), gr=3)
    d = ImageDraw.Draw(ekran)
    tresc(d, etyk, KX0 + 48, y + 17, 16, barwa=SZARY, war='Bold')
    for j, t in enumerate(linie):
        tresc(d, t, KX0 + 48, y + 43 + 26 * j, 21 if j == 0 else 19, barwa=CIEMNY if j == 0 else SZARY)
    if ik == 'HexMana':
        wklej(ekran, ikona(os.path.join(IK, 'HexMana.png'), 38), KX1 - 62, y + h / 2)
    elif ik == 'diam':
        wklej(ekran, skaluj_w(DIAM, 30), KX1 - 104, y + h / 2)
        tyt(ImageDraw.Draw(ekran), '60', KX1 - 64, y + h / 2, 24)
    y += h + 6

# przyciski karty: UPGRADE (skok do heksa w zakładce PLAYER) i EQUIP (do pierwszego wolnego slotu)
d = ImageDraw.Draw(ekran)
by = KY1 - 98
wklej(ekran, pigulka(obraz('CandyKit', 'CandyPillBlue.png'), 160, 60), KX0 + 30 + 80, by)
tyt(ImageDraw.Draw(ekran), 'UPGRADE', KX0 + 30 + 80, by - 3, 25)
wklej(ekran, pigulka(obraz('CandyKit', 'CandyPillGreen.png'), 226, 60), KX1 - 30 - 113, by)
tyt(ImageDraw.Draw(ekran), 'EQUIP', KX1 - 30 - 113, by - 3, 32)

ekran.convert('RGB').save(OUT, quality=92)
print(OUT)
