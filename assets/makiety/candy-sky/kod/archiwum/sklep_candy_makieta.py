# sklep_candy_makieta.py <arkusz_drzewka.png> <okno_eq.png> <tlo> <repo> <out>
# Makiety w stylu Candy Sky (Paweł 8.12): okno sklepu za Robuxy (wszystko na jednym ekranie) i okno teleportu z plakietkami krain.
# Sklep: ikony z assets/processed/SklepRobux (z 30.11), bez nowej generacji. Teleport: obrazki krain z `out/krainy/`.
# Nazwy, ceny i poziomy przykładowe (atrapy). Nic nie trafia do gry.
import sys, os
TU = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(TU, 'indeks_candy_makieta.py'), encoding='utf-8').read()
exec(_src[:_src.index('# =====')])
_p = open(os.path.join(TU, 'pety_candy_makieta.py'), encoding='utf-8').read()
exec(_p[_p.index('IK = os.path.join'):_p.index('PETY = {')])      # ik(), wklej(), P_ZIEL, P_CZERW, guzik()
IK = os.path.join(TU, 'pety_candy', 'pety_ikony')
SK = os.path.join(repo, 'assets', 'processed', 'SklepRobux')
PANEL, BRZEG = (222, 240, 252, 255), (132, 178, 214, 255)
M_ = 18


def robux(d, cx, cy, r, barwa=(255, 255, 255)):
    """Zastępczy znak waluty: sześciokąt z kwadratem (w grze natywny znak Robuxa)."""
    import math
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(30, 390, 60)]
    d.polygon(pts, fill=INK)
    pts2 = [(cx + (r - 3.5) * math.cos(math.radians(a)), cy + (r - 3.5) * math.sin(math.radians(a))) for a in range(30, 390, 60)]
    d.polygon(pts2, fill=barwa)
    q = r * 0.30
    d.rectangle((cx - q, cy - q, cx + q, cy + q), fill=INK)


def cena(ob, cx, cy, w, h, kwota):
    wklej(ob, pigulka(P_ZIEL, w, h), cx, cy)
    d = ImageDraw.Draw(ob)
    px = int(h * 0.50)
    tw = d.textlength(kwota, font=font('LuckiestGuy.ttf', px))
    r = h * 0.24
    x0 = cx - (tw + 2 * r + 8) / 2
    robux(d, x0 + r, cy - 2, r)
    tyt(d, kwota, x0 + 2 * r + 8 + tw / 2, cy - 2, px)


def wstazka(ob, x, y, napis, barwa):
    f = font('LuckiestGuy.ttf', 26)
    w = int(ImageDraw.Draw(ob).textlength(napis, font=f)) + 56
    ob.alpha_composite(zaokr(w, 38, 19, barwa + (255,), INK + (255,), 3), (int(x), int(y)))
    tyt(ImageDraw.Draw(ob), napis, x + w / 2, y + 18, 24)


def naklejka(ob, cx, cy, napis):
    f = font('LuckiestGuy.ttf', 17)
    w = int(ImageDraw.Draw(ob).textlength(napis, font=f)) + 26
    n = Image.new('RGBA', (w + 8, 40), (0, 0, 0, 0))
    n.alpha_composite(zaokr(w, 30, 12, (255, 96, 86, 255), INK + (255,), 3), (4, 5))
    tyt(ImageDraw.Draw(n), napis, 4 + w / 2, 19, 17, obrys=0.10)
    n = n.rotate(8, resample=Image.BICUBIC, expand=True)
    wklej(ob, n, cx, cy)


def karta(ob, x, y, w, h, ikona, nazwa, opis, kwota, znaczek=None, duza=False):
    ob.alpha_composite(zaokr(w, h, 22, (250, 253, 255, 255), BRZEG, 3), (int(x), int(y)))
    bok = h - 28
    pole = zaokr(bok, bok, 18, PANEL, BRZEG, 3)
    ob.alpha_composite(pole, (int(x + 14), int(y + 14)))
    wklej(ob, ikona_pl(os.path.join(SK, ikona + '.png'), int(bok * 0.86)), x + 14 + bok / 2, y + 14 + bok / 2)
    d = ImageDraw.Draw(ob)
    tx = x + 14 + bok + 18
    tw_ = w - (bok + 14 + 18) - 16
    tyt(d, nazwa.upper(), tx, y + 34, 34 if duza else 27, kotw='lm', maks=tw_)
    px = 21 if duza else 17
    f = font('Fredoka.ttf', px, 'SemiBold')
    slowa, wiersz, wiersze = opis.split(' '), '', []
    for s in slowa:
        if d.textlength((wiersz + ' ' + s).strip(), font=f) > tw_:
            wiersze.append(wiersz); wiersz = s
        else:
            wiersz = (wiersz + ' ' + s).strip()
    wiersze.append(wiersz)
    for i, wr in enumerate(wiersze[:3]):
        tresc(d, wr, tx, y + (66 if duza else 60) + i * (px + 5), px, kotw='lm', barwa=GRANAT, war='SemiBold')
    bw, bh = (210, 60) if duza else (150, 50)
    cena(ob, x + w - 16 - bw / 2, y + h - 14 - bh / 2, bw, bh, kwota)
    if znaczek:
        naklejka(ob, x + 62, y + 16, znaczek)


# =====================================================================================================
# SKLEP — trzy sekcje na jednym ekranie, bez przewijania
# =====================================================================================================
ob = OKNO_PUSTE.copy()
d = ImageDraw.Draw(ob)
bx, by = wo(800, 92)
tyt(d, 'SHOP', bx, by, 62, maks=520)
x = int(wo(70, 0)[0])
ob.alpha_composite(zaokr(330, 56, 28, (74, 44, 128, 255), INK + (255,), 4), (x, int(pas_y - 28)))
tyt(ImageDraw.Draw(ob), 'PSSST... WANNA BUY?', x + 165, pas_y - 1, 25, barwa=(255, 226, 110), maks=296)
gw = 250
gx = int(wo(1392, 0)[0] - gw)
ob.alpha_composite(zaokr(gw, 56, 28, (26, 44, 88, 255), INK + (255,), 4), (gx, int(pas_y - 28)))
wklej(ob, ikona_pl(os.path.join(repo, 'assets', 'processed', 'Gem.png'), 64), gx + 16, pas_y - 2)
tyt(ImageDraw.Draw(ob), '1.25K', gx + gw / 2 + 4, pas_y - 1, 30)
wklej(ob, ik('plus', 54), gx + gw - 8, pas_y)

SEKCJE = [
    ('BUNDLES', (236, 150, 36), [('ShopIconStarter', 'Starter Pack', 'Sword, potions and 500 Diamonds. One per player.', '99', 'ONE TIME'),
                                 ('ShopIconMega', 'Mega Pack', 'Legendary egg, 5K Diamonds and a pile of gold.', '399', None)]),
    ('GAME PASSES', (150, 92, 226), [('ShopIconVip', 'VIP', 'VIP tag, daily gift, +10% gold.', '299', 'POPULAR'),
                                     ('ShopIconGold2x', '2x Gold', 'Double gold from every fight.', '149', None),
                                     ('ShopIconLuck2x', '2x Luck', 'Better eggs and loot.', '149', None),
                                     ('ShopIconPetBag', 'Pet Storage', '+30 pet slots.', '99', None)]),
    ('DIAMONDS', (44, 148, 226), [('ShopIconGemsS', 'Handful', '500 Diamonds', '49', None),
                                  ('ShopIconGemsM', 'Bag', '2.5K Diamonds', '199', None),
                                  ('ShopIconGemsL', 'Chest', '12K Diamonds', '799', 'BEST VALUE')]),
]
LX0, LX1 = X0 + M_, X1 - M_
wys = (Y1 - Y0 - 20) / 3
for i, (tytul, barwa, prod) in enumerate(SEKCJE):
    sy = Y0 + 12 + i * wys
    wstazka(ob, LX0 + 4, sy, tytul, barwa)
    n = len(prod)
    odst = 14
    kw = (LX1 - LX0 - (n - 1) * odst) / n
    kh = int(wys - 38 - 14)
    for j, (ikona, nazwa, opis, kwota, zn) in enumerate(prod):
        karta(ob, LX0 + j * (kw + odst), sy + 44, int(kw), kh, ikona, nazwa, opis, kwota, zn, duza=(n <= 3))
# handlarz z okna z 30.11 zagląda zza górnej krawędzi okna (Paweł 8.12: „żeby tego handlarza charakterystycznego upchnąć”)
ob.save(os.path.join(out, 'okno_sklepu_okno.png'))
t_ = Image.open(tlo_p).convert('RGB')
tw, th = t_.size
t_ = t_.crop((int(tw * 0.1), 0, int(tw * 0.9), th)).resize((1920, 1080), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5))
e = Image.alpha_composite(t_.convert('RGBA'), Image.new('RGBA', (1920, 1080), (8, 14, 30, 120)))
h0 = Image.open(os.path.join(SK, 'SklepHandlarzOkno.png')).convert('RGBA')
k_ = h0.width / 800
glowa = h0.crop((int(626 * k_), int(12 * k_), int(790 * k_), int(250 * k_)))
gh = 236
glowa = glowa.resize((int(gh * glowa.width / glowa.height), gh), Image.LANCZOS)
e.alpha_composite(glowa, (300 - glowa.width // 2, 2))
e.alpha_composite(ob, ((1920 - OK_W) // 2 + 6, (1080 - OK_H) // 2))
e.convert('RGB').save(os.path.join(out, 'okno_sklepu.jpg'), quality=92)

# =====================================================================================================
# TELEPORT — etykiety i guziki do ISTNIEJĄCEGO teleportu przez chmury (makieta pasa krain Karola), bez nowego okna
# =====================================================================================================
kl = Image.open(os.path.join(repo, 'swiat', 'teleport_chmury', 'klatki', '5_zamknieta_kraina.jpg')).convert('RGB')
sk_ = 1920 / kl.width
e = kl.resize((1920, int(kl.height * sk_)), Image.LANCZOS).crop((0, 0, 1920, 1080)).convert('RGBA')
P_POM = przebarw(P_ZOLTA, dh=-9, ms=1.0, mv=0.98)
P_SZARA = przebarw(P_NIEB, ms=0.16, mv=0.80)
KRAINY = [('TOWN', P_POM, None), ('FOREST', P_ZIEL, None), ('SWAMP', P_SZARA, 11), ('JUNGLE', P_SZARA, 21), ('DESERT', P_ZOLTA, 31),
          ('MOUNTAINS', P_SZARA, 41), ('GLACIER', P_SZARA, 51), ('VOLCANO', P_SZARA, 61), ('CRYSTALS', P_SZARA, 71)]
SRODKI = [105, 278, 452, 627, 800, 975, 1148, 1323, 1497]
for (nazwa, wzor, lv), sx in zip(KRAINY, SRODKI):
    cx_, cy_ = sx * sk_, 495 * sk_
    wybrana = nazwa == 'DESERT'
    e.alpha_composite(zaokr(196, 64, 10, (222, 228, 240, 255)), (int(cx_ - 98), int(cy_ - 32)))      # zakrycie dzisiejszej szarej tabliczki
    wklej(e, pigulka(wzor, 196, 58), cx_, cy_)
    tyt(ImageDraw.Draw(e), nazwa, cx_, cy_ - 2, 27, maks=164)
    if lv:                                        # zamknięta: pod nazwą mała plakietka z warunkiem
        wklej(e, zaokr(136, 34, 17, (26, 44, 88, 255), INK + (255,), 3), cx_ + 4, cy_ + 48)
        wklej(e, ik('klodka', 34), cx_ - 52, cy_ + 47)
        tyt(ImageDraw.Draw(e), 'LOCKED', cx_ + 14, cy_ + 47, 20)
    elif nazwa == 'FOREST':
        wklej(e, zaokr(150, 34, 17, (255, 214, 64, 255), INK + (255,), 3), cx_, cy_ + 48)
        tyt(ImageDraw.Draw(e), 'YOU ARE HERE', cx_, cy_ + 47, 17)
# pasek tytułu i podpowiedź u góry, guzik powrotu na dole
wklej(e, pigulka(P_ZOLTA, 520, 92), 960, 92)
tyt(ImageDraw.Draw(e), 'TELEPORT', 960, 88, 56)
wklej(e, zaokr(430, 50, 25, (26, 44, 88, 235), INK + (255,), 4), 960, 172)
tyt(ImageDraw.Draw(e), 'PICK A LAND TO TRAVEL', 960, 171, 26, barwa=(214, 236, 252))
guzik(e, P_CZERW, 960, 980, 300, 80, 'BACK', 40)
# dymek odmowy przy wybranej zamkniętej krainie
dx, dy = 800 * sk_, 310 * sk_
wklej(e, zaokr(430, 56, 20, (250, 253, 255, 255), INK + (255,), 4), dx, dy)
tyt(ImageDraw.Draw(e), 'BEAT THE JUNGLE BOSS FIRST', dx, dy - 1, 25, barwa=(255, 120, 100))
e.convert('RGB').save(os.path.join(out, 'teleport_etykiety.jpg'), quality=92)
print('ok')
