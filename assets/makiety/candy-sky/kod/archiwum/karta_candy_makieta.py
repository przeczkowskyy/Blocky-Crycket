# karta_candy_makieta.py <czesci.png> <makieta_eq.jpg> <repo> <katalog_wyjscia>
# Makieta karty podpowiedzi przedmiotu i menu kołowego (sama sprzedaż) w stylu Candy Sky, nałożona na makietę ekwipunku.
# Części z arkusza (białe tło), napisy Luckiest Guy + Fredoka, plakietki ocen rysowane programem. Nic nie trafia do gry.
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

TU = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(TU, 'fonty')
ark_p, eq_p, repo, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
AP = os.path.join(repo, 'assets', 'processed')
INK, CIEMNY = (16, 14, 20), (30, 52, 86)
BARWY = {'F': (150, 158, 172), 'D': (196, 138, 92), 'C': (98, 208, 110), 'B': (79, 170, 255), 'A': (190, 120, 255), 'S': (255, 198, 60)}

# --- części z arkusza
ark = Image.open(ark_p).convert('RGB')
a = np.asarray(ark).astype(np.int16)
biale, _n = ndimage.label(a.min(axis=2) > 232)
tlo_id = set(int(biale[y, x]) for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1)) if biale[y, x])
tlo = ndimage.binary_dilation(np.isin(biale, list(tlo_id)), iterations=2)
cz, _n = ndimage.label(~tlo)
czesci = []
for i, sl in enumerate(ndimage.find_objects(cz), start=1):
    h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    if h * w < 20000:
        continue
    al = (cz[sl] == i)
    czesci.append(dict(sl=sl, al=al, w=w, h=h, cx=(sl[1].start + w / 2) / ark.width, cy=(sl[0].start + h / 2) / ark.height))
czesci.sort(key=lambda c: c['cx'])
karta_c, ring_c = czesci[0], czesci[1]
ryba_c, iks_c = sorted(czesci[2:], key=lambda c: c['cy'])[:2]


def wytnij(c, dziura=False):
    al = c['al'].copy()
    if dziura:   # otwór pierścienia: biały obszar w środku też przezroczysty
        b = biale[c['sl']]
        srodek = int(b[c['h'] // 2, c['w'] // 2])
        al &= ~ndimage.binary_dilation(b == srodek, iterations=2)
    im = Image.fromarray(np.dstack([np.asarray(ark)[c['sl']], al.astype(np.uint8) * 255]), 'RGBA')
    im.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(0.8)))
    return im


karta0, ring0, ryba0, iks0 = wytnij(karta_c), wytnij(ring_c, True), wytnij(ryba_c), wytnij(iks_c)


def font(nazwa, px, war=None):
    f = ImageFont.truetype(os.path.join(F, nazwa), max(6, int(round(px))))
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


def przebarw(im, h_od, h_do, odcien, s_mn=1.0, v_mn=1.0):
    al = im.getchannel('A')
    hsv = np.asarray(im.convert('RGB').convert('HSV')).astype(np.float32)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = (h > h_od) & (h < h_do) & (s > 70)
    h[m] = odcien / 360.0 * 255.0
    s[m] = np.clip(s[m] * s_mn, 0, 255)
    v[m] = np.clip(v[m] * v_mn, 0, 255)
    w = Image.fromarray(np.dstack([h, s, v]).astype(np.uint8), 'HSV').convert('RGB')
    w.putalpha(al)
    return w


def ikona(sciezka, bok):
    ik = Image.open(os.path.join(AP, sciezka)).convert('RGBA')
    ik = ik.crop(ik.getbbox())
    k = bok / max(ik.size)
    return ik.resize((max(1, round(ik.width * k)), max(1, round(ik.height * k))), Image.LANCZOS)


# --- karta podpowiedzi w pełnej rozdzielczości arkusza (potem zmniejszana), współrzędne jako ułamki karty
def karta(zaklecie=False):
    k = przebarw(karta0, 45, 82, 275, 0.85, 1.0)        # nagłówek w kolorze rzadkości: epicki = fiolet
    w, h0 = k.size
    dod = 0
    ys = int(h0 * 0.768)                                # tuż pod czwartym wierszem, jeszcze w białym polu
    if zaklecie:                                        # karta rośnie w dół (w grze: 9-slice), dochodzi blok zaklęcia
        dod = int(h0 * 0.225)
        n = Image.new('RGBA', (w, h0 + dod), (0, 0, 0, 0))
        n.paste(k.crop((0, 0, w, ys)), (0, 0))
        n.paste(k.crop((0, ys, w, ys + 1)).resize((w, dod)), (0, ys))
        n.paste(k.crop((0, ys, w, h0)), (0, ys + dod))
        k = n
    d = ImageDraw.Draw(k)
    tyt(d, 'JUNGLE STAFF', w * 0.5, h0 * 0.092, w * 0.105, maks=w * 0.78)
    tresc(d, 'EPIC  ·  JUNGLE', w * 0.5, h0 * 0.152, w * 0.052, kotw='mm', barwa=(246, 232, 255))
    wiersze = [('A', 'DAMAGE', '42'), ('B', 'INTELLIGENCE', '31'), ('S', 'LUCK', '12'), ('C', 'DEXTERITY', '9')]
    for i, (lit, nazwa, liczba) in enumerate(wiersze):
        cy = h0 * (0.278 + i * 0.1385)
        bok = w * 0.118
        x0 = w * 0.135
        d.rounded_rectangle((x0, cy - bok / 2, x0 + bok, cy + bok / 2), radius=bok * 0.24, fill=INK)
        g = bok * 0.09
        c = BARWY[lit]
        d.rounded_rectangle((x0 + g, cy - bok / 2 + g, x0 + bok - g, cy + bok / 2 - g), radius=bok * 0.18, fill=tuple(int(v * 0.74) for v in c))
        d.rounded_rectangle((x0 + g, cy - bok / 2 + g, x0 + bok - g, cy + bok / 2 - g * 2.1), radius=bok * 0.18, fill=c)
        tyt(d, lit, x0 + bok / 2, cy - bok * 0.03, bok * 0.62, obrys=0.10)
        tresc(d, nazwa, x0 + bok + w * 0.035, cy, w * 0.056)
        tyt(d, liczba, w * 0.865, cy, w * 0.072, kotw='rm')
    if zaklecie:   # blok zaklęcia: nazwa z tierem w kolorze zaklęcia i opis działania (teksty z KuzniaDane)
        y0, y1 = ys - h0 * 0.006, ys + dod - h0 * 0.022
        d.rounded_rectangle((w * 0.10, y0, w * 0.90, y1), radius=w * 0.035, fill=(224, 249, 232), outline=(46, 160, 96), width=max(2, int(w * 0.007)))
        tyt(d, 'ENCHANT: POISON II', w * 0.5, y0 + h0 * 0.045, w * 0.060, maks=w * 0.72, barwa=(126, 240, 150))
        for n_, linia in enumerate(('On hit: a chance to poison', 'the enemy (damage over time).')):
            tresc(d, linia, w * 0.5, y0 + h0 * (0.100 + n_ * 0.046), w * 0.046, kotw='mm', barwa=(28, 86, 58), war='Medium')
    tresc(d, 'REQUIRES LEVEL 12', w * 0.5, h0 * 0.895 + dod, w * 0.052, kotw='mm', barwa=(60, 96, 140))
    return k


def menu(sr):
    """Menu kołowe o średnicy sr: dwa pola — SELL (góra) i CANCEL (dół), w otworze ikona przedmiotu."""
    s = sr / ring0.width
    r = ring0.copy()
    d = ImageDraw.Draw(r)
    w = r.width
    c = w / 2
    r_zew, r_otw = w * 0.487, w * 0.232
    for kat in (0, 180):   # podziałki między polami (w grze rysuje je kod)
        ca = math.cos(math.radians(kat))
        d.line((c + ca * (r_otw + w * 0.012), c, c + ca * (r_zew - w * 0.012), c), fill=INK, width=int(w * 0.02))
        d.line((c + ca * (r_otw + w * 0.016), c, c + ca * (r_zew - w * 0.016), c), fill=(255, 255, 255), width=int(w * 0.008))
    r_pola = (r_zew + r_otw) / 2
    # SELL: nowa rybka i cena
    ry = ryba0.resize((int(w * 0.17), int(w * 0.17 * ryba0.height / ryba0.width)), Image.LANCZOS)
    r.alpha_composite(ry, (int(c - w * 0.185), int(c - r_pola - ry.height / 2 + w * 0.012)))
    tyt(d, 'SELL', c + w * 0.075, c - r_pola - w * 0.022, w * 0.068)
    tyt(d, '+120', c + w * 0.075, c - r_pola + w * 0.045, w * 0.052, barwa=(255, 221, 90))
    # CANCEL
    ix = iks0.resize((int(w * 0.105), int(w * 0.105)), Image.LANCZOS)
    r.alpha_composite(ix, (int(c - w * 0.185), int(c + r_pola - ix.height / 2)))
    tyt(d, 'CANCEL', c + w * 0.06, c + r_pola - w * 0.004, w * 0.058)
    r = r.resize((sr, round(sr * r.height / r.width)), Image.LANCZOS)
    return r


eq = Image.open(eq_p).convert('RGBA')
PRZEDMIOT = (1302, 456)        # fioletowy kostur w plecaku na makiecie ekwipunku
KOSTUR = 'IkonyPrzedmiotow/kot_mag_dzungla_kostur.png'


def podswietl(p):
    d = ImageDraw.Draw(p)
    x, y = PRZEDMIOT
    d.rounded_rectangle((x - 57, y - 57, x + 57, y + 57), radius=22, outline=(255, 255, 255), width=5)
    d.rounded_rectangle((x - 61, y - 61, x + 61, y + 61), radius=25, outline=INK, width=3)


# --- obraz 1: karta podpowiedzi przy najechanym przedmiocie
K = karta()
k_szer = 232
k_mala = K.resize((k_szer, round(k_szer * K.height / K.width)), Image.LANCZOS)
p1 = eq.copy()
podswietl(p1)
p1.alpha_composite(k_mala, (PRZEDMIOT[0] + 44, PRZEDMIOT[1] + 52))
p1.convert('RGB').save(os.path.join(out, 'karta_podpowiedzi_w_eq.jpg'), quality=92)
print('karta na ekranie:', k_mala.size, '=', round(100 * k_mala.width / 1920, 1), '% szerokości,', round(100 * k_mala.height / 1080, 1), '% wysokości')

# --- obraz 2: menu kołowe sprzedaży wokół przedmiotu
p2 = Image.alpha_composite(eq, Image.new('RGBA', eq.size, (8, 14, 30, 96)))
M = menu(330)
p2.alpha_composite(M, (PRZEDMIOT[0] - M.width // 2, PRZEDMIOT[1] - M.height // 2))
ik = ikona(KOSTUR, 104)
p2.alpha_composite(ik, (PRZEDMIOT[0] - ik.width // 2, PRZEDMIOT[1] - ik.height // 2))
p2.convert('RGB').save(os.path.join(out, 'menu_kolowe_w_eq.jpg'), quality=92)

# --- obraz 3: zbliżenie obu elementów (2x), żeby ocenić wielkość liter i symboli
zb = Image.new('RGBA', (1500, 900), (58, 66, 96, 255))
kz = K.resize((464, round(464 * K.height / K.width)), Image.LANCZOS)
zb.alpha_composite(kz, (120, (900 - kz.height) // 2))
Mz = menu(660)
zb.alpha_composite(Mz, (730, (900 - Mz.height) // 2))
ikz = ikona(KOSTUR, 208)
zb.alpha_composite(ikz, (730 + Mz.width // 2 - ikz.width // 2, 450 - ikz.height // 2))
zb.convert('RGB').save(os.path.join(out, 'karta_i_menu_zblizenie.jpg'), quality=92)
K.save(os.path.join(out, 'karta.png'))
print('ok')

# --- obrazy z zaklęciem: karta w ekwipunku i porównanie bez / z zaklęciem
KZ = karta(True)
kz_mala = KZ.resize((k_szer, round(k_szer * KZ.height / KZ.width)), Image.LANCZOS)
p3 = eq.copy()
podswietl(p3)
p3.alpha_composite(kz_mala, (PRZEDMIOT[0] + 44, PRZEDMIOT[1] + 52))
p3.convert('RGB').save(os.path.join(out, 'karta_z_zakleciem_w_eq.jpg'), quality=92)
print('karta z zaklęciem na ekranie:', kz_mala.size, '=', round(100 * kz_mala.height / 1080, 1), '% wysokości')
por = Image.new('RGBA', (1160, 1010), (58, 66, 96, 255))
dp = ImageDraw.Draw(por)
fn = font('Montserrat.ttf', 30, 'Bold')
for i, (obr, pod) in enumerate(((K, 'bez zaklęcia'), (KZ, 'z zaklęciem — karta rośnie w dół'))):
    o = obr.resize((440, round(440 * obr.height / obr.width)), Image.LANCZOS)
    por.alpha_composite(o, (70 + i * 560, 80))
    dp.text((70 + i * 560 + 220, 40), pod, font=fn, fill=(255, 214, 90), anchor='mm')
por.convert('RGB').save(os.path.join(out, 'karta_bez_i_z_zakleciem.jpg'), quality=92)
print('ok zaklęcie')


# ===== runda 2 (uwagi Pawła): mniejsze menu kołowe, ikonki statystyk po liczbie, dwie wersje karty do porównania =====
# ikonki statystyk wycięte z wygenerowanego okna ekwipunku (bez nowej generacji)
_okno = Image.open(os.path.join(TU, 'eq_candy', 'okno2.png')).convert('RGB')
_S = _okno.width / 1600.0


def ikona_statu(kx, ky):
    r = _okno.crop(tuple(int(v * _S) for v in (kx + 4, ky - 26, kx + 56, ky + 26)))
    b = np.asarray(r).astype(np.int16)
    rog = b[2, 2]
    blisko = (np.abs(b - rog).sum(axis=2) < 60)
    e, _n = ndimage.label(blisko)
    ids = set(int(e[y, x]) for y, x in ((1, 1), (1, -2), (-2, 1), (-2, -2)) if e[y, x])
    t = ndimage.binary_dilation(np.isin(e, list(ids)), iterations=1)
    # wnętrze kafelka ma inny odcień niż panel dookoła: zalanie także od punktu przy prawej krawędzi wycinka
    hh, ww = b.shape[:2]
    wn = (np.abs(b - b[hh // 2, ww - 3]).sum(axis=2) < 46)
    e2, _n2 = ndimage.label(wn)
    t |= ndimage.binary_dilation(e2 == int(e2[hh // 2, ww - 3]), iterations=2)
    m = ~t
    # sama ikona: bez cienkich skrawków ramki kafelka (otwarcie, największa plama, odbudowa w obrębie maski)
    zi, _k = ndimage.label(ndimage.binary_opening(m, iterations=4))
    if _k:
        rozm = ndimage.sum(np.ones_like(zi), zi, range(1, _k + 1))
        m = ndimage.binary_dilation(zi == (1 + int(np.argmax(rozm))), iterations=6) & m
    im = Image.fromarray(np.dstack([np.asarray(r), m.astype(np.uint8) * 255]), 'RGBA')
    im.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(0.6)))
    return im.crop(im.getbbox())


IK = {'DAMAGE': ikona_statu(113, 715), 'INTELLIGENCE': ikona_statu(478, 715), 'DEXTERITY': ikona_statu(113, 775), 'LUCK': ikona_statu(296, 775)}
SKROTY_IK = {'DMG': 'DAMAGE', 'INT': 'INTELLIGENCE', 'DEX': 'DEXTERITY'}
WIERSZE = [('A', 'DAMAGE', '42'), ('B', 'INTELLIGENCE', '31'), ('S', 'LUCK', '12'), ('C', 'DEXTERITY', '9')]
MIETA, MIETA_C = (126, 240, 150), (28, 86, 58)


WYRAZNA_KROPKA = False


def liczba_z_kropka(d, tekst, x_prawy, y, px, obrys=0.065, odstep=0.07):
    """Liczba wyrównana do prawej, znak po znaku: wokół kropki i przecinka dodatkowy odstęp, obrys cieńszy, żeby kropka nie znikała."""
    f = font('LuckiestGuy.ttf', px)
    gr = max(2, int(round(px * obrys)))
    szer = [d.textlength(z, font=f) + (px * odstep * 2 if z in '.,' else px * odstep * 2.4 if z == '-' else 0) for z in tekst]
    x = x_prawy - sum(szer)
    poz = []
    for z, s in zip(tekst, szer):
        poz.append((z, x + (px * odstep if z in '.,' else px * odstep * 1.2 if z == '-' else 0)))
        x += s
    yy = y + px * 0.06
    for z, xx in poz:
        d.text((xx, yy + gr), z, font=f, fill=INK, anchor='lm', stroke_width=gr, stroke_fill=INK)
        d.text((xx, yy), z, font=f, fill=INK, anchor='lm', stroke_width=gr, stroke_fill=INK)
    for z, xx in poz:
        d.text((xx, yy), z, font=f, fill=(255, 255, 255), anchor='lm')
    return x_prawy - sum(szer) - gr


def wiersz(k, d, w, cy, lit, nazwa, liczba, bok, px_nazwy, px_liczby):
    x0 = w * 0.135
    d.rounded_rectangle((x0, cy - bok / 2, x0 + bok, cy + bok / 2), radius=bok * 0.24, fill=INK)
    g = bok * 0.09
    c = BARWY[lit]
    d.rounded_rectangle((x0 + g, cy - bok / 2 + g, x0 + bok - g, cy + bok / 2 - g), radius=bok * 0.18, fill=tuple(int(v * 0.74) for v in c))
    d.rounded_rectangle((x0 + g, cy - bok / 2 + g, x0 + bok - g, cy + bok / 2 - g * 2.1), radius=bok * 0.18, fill=c)
    tyt(d, lit, x0 + bok / 2, cy - bok * 0.03, bok * 0.62, obrys=0.10)
    ik = IK[SKROTY_IK.get(nazwa, nazwa)]
    # ikonka dopasowana do pisma „objętościowo”: każda ma tę samą powierzchnię farby co kwadrat o boku ok. 0,8 wysokości cyfr,
    # a najdłuższy bok najwyżej 1,15 wysokości cyfr; wszystkie stoją w jednej kolumnie o stałej szerokości
    pole = float((np.asarray(ik)[..., 3] > 128).sum())
    s_ik = math.sqrt((px_liczby * 0.80) ** 2 / pole)
    s_ik = min(s_ik, px_liczby * 1.15 / max(ik.size))
    ik = ik.resize((max(1, round(ik.width * s_ik)), max(1, round(ik.height * s_ik))), Image.LANCZOS)
    kol = px_liczby * 1.15
    k.alpha_composite(ik, (int(w * 0.875 - kol / 2 - ik.width / 2), int(cy - ik.height / 2)))
    f_n = font('Fredoka.ttf', px_nazwy, 'SemiBold')
    wolne = (w * 0.875 - kol - w * 0.012) - (x0 + bok + w * 0.03 + d.textlength(nazwa, font=f_n)) - w * 0.03
    px_min = px_liczby * 0.72
    px_start = px_liczby
    while px_liczby > px_min and d.textlength(liczba, font=font('LuckiestGuy.ttf', px_liczby)) * 1.08 > wolne:
        px_liczby -= 0.5
    if os.environ.get('POMIAR'):
        print('wiersz', nazwa, liczba, 'liczba', str(round(100 * px_liczby / px_start)) + '% wielkości')
    if WYRAZNA_KROPKA:
        lewa = liczba_z_kropka(d, liczba, w * 0.875 - kol - w * 0.012, cy, px_liczby)
        # nazwa mieści się przed liczbą: przy długiej nazwie pismo maleje (w grze: pole o stałej szerokości z TextScaled)
        px_n = px_nazwy
        while d.textlength(nazwa, font=font('Fredoka.ttf', px_n, 'SemiBold')) > lewa - w * 0.02 - (x0 + bok + w * 0.03) and px_n > 8:
            px_n -= 0.5
        tresc(d, nazwa, x0 + bok + w * 0.03, cy, px_n)
    else:
        tyt(d, liczba, w * 0.875 - kol - w * 0.012, cy, px_liczby, kotw='rm')
        tresc(d, nazwa, x0 + bok + w * 0.03, cy, px_nazwy)


def karta_A():
    """Rubryki jak dotąd; zaklęcie w dolnej pigułce zamiast wymaganego poziomu (poziom w linii pod nazwą)."""
    k = przebarw(karta0, 45, 82, 275, 0.85, 1.0)
    w, h0 = k.size
    d = ImageDraw.Draw(k)
    tyt(d, 'JUNGLE STAFF', w * 0.5, h0 * 0.092, w * 0.105, maks=w * 0.78)
    tresc(d, 'EPIC  ·  JUNGLE  ·  LV 12', w * 0.5, h0 * 0.152, w * 0.050, kotw='mm', barwa=(246, 232, 255))
    for i, (lit, nazwa, liczba) in enumerate(WIERSZE):
        wiersz(k, d, w, h0 * (0.278 + i * 0.1385), lit, nazwa, liczba, w * 0.118, w * 0.054, w * 0.072)
    tyt(d, 'ENCHANT: POISON II', w * 0.5, h0 * 0.893, w * 0.060, maks=w * 0.74, barwa=MIETA)
    return k


def karta_B(wiersze=None, stopka=True):
    """Bez rubryk: statystyki jedna pod drugą na białym polu, pod nimi zaklęcie z opisem; poziom zostaje w dolnej pigułce."""
    k = przebarw(karta0, 45, 82, 275, 0.85, 1.0)
    w, h0 = k.size
    d = ImageDraw.Draw(k)
    d.rectangle((w * 0.085, h0 * 0.215, w * 0.915, h0 * 0.778), fill=(255, 255, 255))     # rubryki zamalowane bielą karty
    tyt(d, 'JUNGLE STAFF', w * 0.5, h0 * 0.092, w * 0.105, maks=w * 0.78)
    tresc(d, 'EPIC  ·  JUNGLE', w * 0.5, h0 * 0.152, w * 0.052, kotw='mm', barwa=(246, 232, 255))
    for i, (lit, nazwa, liczba) in enumerate(wiersze or WIERSZE):
        wiersz(k, d, w, h0 * (0.262 + i * 0.090), lit, nazwa, liczba, w * 0.100, w * 0.054, w * 0.068)
    d.line((w * 0.13, h0 * 0.608, w * 0.87, h0 * 0.608), fill=(190, 218, 242), width=max(2, int(w * 0.007)))
    tyt(d, 'ENCHANT: POISON II', w * 0.5, h0 * 0.652, w * 0.058, maks=w * 0.72, barwa=MIETA)
    for n_, linia in enumerate(('On hit: a chance to poison', 'the enemy (damage over time).')):
        tresc(d, linia, w * 0.5, h0 * (0.703 + n_ * 0.042), w * 0.044, kotw='mm', barwa=MIETA_C, war='Medium')
    if stopka:
        tresc(d, 'REQUIRES LEVEL 12', w * 0.5, h0 * 0.895, w * 0.052, kotw='mm', barwa=(60, 96, 140))
    else:   # bez rubryki poziomu: wycięty pas z pigułką, dół ramki dosunięty pod białe pole
        y1, y2 = int(h0 * 0.806), int(h0 * 0.948)
        n = Image.new('RGBA', (w, h0 - (y2 - y1)), (0, 0, 0, 0))
        n.paste(k.crop((0, 0, w, y1)), (0, 0))
        n.paste(k.crop((0, y2, w, h0)), (0, y1))
        k = n
    return k


KA, KB = karta_A(), karta_B()
por = Image.new('RGBA', (1160, 930), (58, 66, 96, 255))
dp = ImageDraw.Draw(por)
fn = font('Montserrat.ttf', 26, 'Bold')
for i, (obr, pod) in enumerate(((KA, 'A — rubryki, zaklęcie w dolnej pigułce'), (KB, 'B — bez rubryk, zaklęcie z opisem'))):
    o = obr.resize((440, round(440 * obr.height / obr.width)), Image.LANCZOS)
    por.alpha_composite(o, (70 + i * 560, 96))
    dp.text((70 + i * 560 + 220, 48), pod, font=fn, fill=(255, 214, 90), anchor='mm')
por.convert('RGB').save(os.path.join(out, 'karta_A_i_B.jpg'), quality=92)

for nazwa_pl, obr in (('A', KA), ('B', KB)):
    m = obr.resize((k_szer, round(k_szer * obr.height / obr.width)), Image.LANCZOS)
    p = eq.copy()
    podswietl(p)
    p.alpha_composite(m, (PRZEDMIOT[0] + 44, PRZEDMIOT[1] + 52))
    p.convert('RGB').save(os.path.join(out, f'karta_{nazwa_pl}_w_eq.jpg'), quality=92)

# mniejsze menu kołowe (było 330 px na ekranie 1080p)
SR = 232
p4 = Image.alpha_composite(eq, Image.new('RGBA', eq.size, (8, 14, 30, 96)))
M2 = menu(SR)
p4.alpha_composite(M2, (PRZEDMIOT[0] - M2.width // 2, PRZEDMIOT[1] - M2.height // 2))
ik2 = ikona(KOSTUR, int(104 * SR / 330))
p4.alpha_composite(ik2, (PRZEDMIOT[0] - ik2.width // 2, PRZEDMIOT[1] - ik2.height // 2))
p4.convert('RGB').save(os.path.join(out, 'menu_kolowe_male_w_eq.jpg'), quality=92)
print('ok runda 2; menu', SR, 'px =', round(100 * SR / 1080, 1), '% wysokości ekranu')

# zbliżenie samej karty B po poprawce ikonek
zb = Image.new('RGBA', (640, 960), (58, 66, 96, 255))
o = KB.resize((500, round(500 * KB.height / KB.width)), Image.LANCZOS)
zb.alpha_composite(o, (70, (960 - o.height) // 2))
zb.convert('RGB').save(os.path.join(out, 'karta_B_zblizenie.jpg'), quality=92)


# ===== runda 3 (pytanie Pawła): duże liczby w statystykach — pełny zapis i skrót z literą K =====
DUZE_PELNE = [('A', 'DAMAGE', '12,450'), ('B', 'INTELLIGENCE', '8,300'), ('S', 'LUCK', '1,250'), ('C', 'DEXTERITY', '940')]
DUZE_K = [('A', 'DAMAGE', '12.4K'), ('B', 'INTELLIGENCE', '8.3K'), ('S', 'LUCK', '1.2K'), ('C', 'DEXTERITY', '940')]
KP, KK = karta_B(DUZE_PELNE), karta_B(DUZE_K)
WYRAZNA_KROPKA = True
KW = karta_B(DUZE_K)
WYRAZNA_KROPKA = False
por = Image.new('RGBA', (2260, 930), (58, 66, 96, 255))
dp = ImageDraw.Draw(por)
for i, (obr, pod) in enumerate(((KB, 'małe liczby (jak dotąd)'), (KP, 'pełny zapis: 12,450'), (KK, 'skrót: 12.4K'), (KW, 'skrót z wyraźną kropką'))):
    o = obr.resize((440, round(440 * obr.height / obr.width)), Image.LANCZOS)
    por.alpha_composite(o, (70 + i * 560, 96))
    dp.text((70 + i * 560 + 220, 48), pod, font=fn, fill=(255, 214, 90), anchor='mm')
por.convert('RGB').save(os.path.join(out, 'karta_B_duze_liczby.jpg'), quality=92)
m = KW.resize((k_szer, round(k_szer * KW.height / KW.width)), Image.LANCZOS)
p = eq.copy()
podswietl(p)
p.alpha_composite(m, (PRZEDMIOT[0] + 44, PRZEDMIOT[1] + 52))
p.convert('RGB').save(os.path.join(out, 'karta_B_K_w_eq.jpg'), quality=92)
# pomiar: ile miejsca zostaje między nazwą a liczbą w najciaśniejszym wierszu (w ułamku szerokości karty)
_w = KB.width
_d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
for zest, opis in ((DUZE_PELNE, 'pelne'), (DUZE_K, 'K')):
    for lit, nazwa, liczba in zest:
        kon = _w * 0.135 + _w * 0.100 + _w * 0.03 + _d.textlength(nazwa, font=font('Fredoka.ttf', _w * 0.054, 'SemiBold'))
        pocz = _w * 0.875 - _w * 0.068 * 1.15 - _w * 0.012 - _d.textlength(liczba, font=font('LuckiestGuy.ttf', _w * 0.068)) - _w * 0.068 * 0.085
        print(opis, nazwa, liczba, 'odstep % szer. karty:', round(100 * (pocz - kon) / _w, 1))

# porównanie w rozmiarze ekranowym (powiększone 3x bez wygładzania): zwykły skrót i skrót z wyraźną kropką
pas = Image.new('RGBA', (2 * 232 * 3 + 90, 250 * 3 + 60), (58, 66, 96, 255))
for i, obr in enumerate((KK, KW)):
    mm = obr.resize((k_szer, round(k_szer * obr.height / obr.width)), Image.LANCZOS).crop((0, 0, 232, 250))
    pas.alpha_composite(mm.resize((232 * 3, 250 * 3), Image.NEAREST), (30 + i * (232 * 3 + 30), 30))
pas.convert('RGB').save(os.path.join(out, 'karta_B_K_rozmiar_ekranowy.jpg'), quality=92)


# ===== runda 4 (uwagi Pawła): bez rubryki wymaganego poziomu; obrażenia broni jako przedział (D-196) =====
PRZEDZIAL = [('A', 'DAMAGE', '38-46'), ('B', 'INTELLIGENCE', '31'), ('S', 'LUCK', '12'), ('C', 'DEXTERITY', '9')]
PRZEDZIAL_K = [('A', 'DAMAGE', '12.4K-13.1K'), ('B', 'INTELLIGENCE', '8.3K'), ('S', 'LUCK', '1.2K'), ('C', 'DEXTERITY', '940')]
KN = karta_B(PRZEDZIAL, stopka=False)
WYRAZNA_KROPKA = True
KNK = karta_B(PRZEDZIAL_K, stopka=False)
WYRAZNA_KROPKA = False
por = Image.new('RGBA', (1700, 930), (58, 66, 96, 255))
dp = ImageDraw.Draw(por)
for i, (obr, pod) in enumerate(((KB, 'było: z rubryką poziomu'), (KN, 'teraz: bez rubryki, obrażenia 38-46'), (KNK, 'to samo z dużymi liczbami'))):
    o = obr.resize((440, round(440 * obr.height / obr.width)), Image.LANCZOS)
    por.alpha_composite(o, (70 + i * 560, 96))
    dp.text((70 + i * 560 + 220, 48), pod, font=fn, fill=(255, 214, 90), anchor='mm')
por.convert('RGB').save(os.path.join(out, 'karta_B_bez_poziomu.jpg'), quality=92)
for nazwa_pl, obr in (('', KN), ('_duze', KNK)):
    m = obr.resize((k_szer, round(k_szer * obr.height / obr.width)), Image.LANCZOS)
    p = eq.copy()
    podswietl(p)
    p.alpha_composite(m, (PRZEDMIOT[0] + 44, PRZEDMIOT[1] + 52))
    p.convert('RGB').save(os.path.join(out, f'karta_B_bez_poziomu{nazwa_pl}_w_eq.jpg'), quality=92)
print('karta bez rubryki na ekranie:', m.size, '=', round(100 * m.height / 1080, 1), '% wysokości; było', round(100 * k_szer * KB.height / KB.width / 1080, 1))


# ===== runda 5 (Paweł): skrócone nazwy statystyk na kartach broni, próba wartości 10.95K =====
os.environ['POMIAR'] = '1'
WYRAZNA_KROPKA = True
print('-- skróty, 10.95K'); K1 = karta_B([('A', 'DMG', '10.95K-11.2K'), ('B', 'INT', '10.95K'), ('S', 'LUCK', '10.95K'), ('C', 'DEX', '940')], stopka=False)
print('-- skróty, przedział z jedną literą'); K2 = karta_B([('A', 'DMG', '10.95-11.2K'), ('B', 'INT', '10.95K'), ('S', 'LUCK', '10.95K'), ('C', 'DEX', '940')], stopka=False)
print('-- pełne nazwy, 10.95K'); K0 = karta_B([('A', 'DAMAGE', '10.95K-11.2K'), ('B', 'INTELLIGENCE', '10.95K'), ('S', 'LUCK', '10.95K'), ('C', 'DEXTERITY', '940')], stopka=False)
WYRAZNA_KROPKA = False
del os.environ['POMIAR']
por = Image.new('RGBA', (1700, 840), (58, 66, 96, 255))
dp = ImageDraw.Draw(por)
for i, (obr, pod) in enumerate(((K0, 'pełne nazwy'), (K1, 'skróty: DMG, INT, DEX'), (K2, 'skróty + przedział 10.95-11.2K'))):
    o = obr.resize((440, round(440 * obr.height / obr.width)), Image.LANCZOS)
    por.alpha_composite(o, (70 + i * 560, 96))
    dp.text((70 + i * 560 + 220, 48), pod, font=fn, fill=(255, 214, 90), anchor='mm')
por.convert('RGB').save(os.path.join(out, 'karta_B_skroty_10k.jpg'), quality=92)
m = K2.resize((k_szer, round(k_szer * K2.height / K2.width)), Image.LANCZOS)
p = eq.copy()
podswietl(p)
p.alpha_composite(m, (PRZEDMIOT[0] + 44, PRZEDMIOT[1] + 52))
p.convert('RGB').save(os.path.join(out, 'karta_B_skroty_w_eq.jpg'), quality=92)


# ===== runda 6: warianty do planszy dylematów (karta bez zaklęcia, za niski poziom, menu z samym SELL, 3 i 4 cyfry) =====
def karta_B2(wiersze, zaklecie=True, za_niski=None):
    k = karta_B(wiersze, stopka=False)
    w, h0 = k.width, karta0.height
    d = ImageDraw.Draw(k)
    if za_niski:   # czerwona plakietka na styku nagłówka i białego pola — tylko gdy poziom gracza jest za niski
        py, ph, pw = h0 * 0.205, h0 * 0.044, w * 0.64
        d.rounded_rectangle((w / 2 - pw / 2, py - ph / 2, w / 2 + pw / 2, py + ph / 2), radius=ph / 2, fill=(232, 64, 72), outline=INK, width=max(2, int(w * 0.008)))
        tyt(d, f'NEED LEVEL {za_niski}', w / 2, py, ph * 0.62)
    if not zaklecie:   # bez bloku zaklęcia karta jest krótsza
        y1, y2 = int(h0 * 0.592), int(h0 * 0.772)
        n = Image.new('RGBA', (w, k.height - (y2 - y1)), (0, 0, 0, 0))
        n.paste(k.crop((0, 0, w, y1)), (0, 0))
        n.paste(k.crop((0, y2, w, k.height)), (0, y1))
        k = n
    return k


def menu_sam_sell(sr):
    r = ring0.copy()
    d = ImageDraw.Draw(r)
    w = r.width
    c = w / 2
    r_pola = (w * 0.487 + w * 0.232) / 2
    tyt(d, 'SELL', c, c - r_pola, w * 0.080)
    ry = ryba0.resize((int(w * 0.15), int(w * 0.15 * ryba0.height / ryba0.width)), Image.LANCZOS)
    r.alpha_composite(ry, (int(c - w * 0.17), int(c + r_pola - ry.height / 2)))
    tyt(d, '+120', c + w * 0.055, c + r_pola, w * 0.068, barwa=(255, 221, 90))
    return r.resize((sr, round(sr * r.height / r.width)), Image.LANCZOS)


WYRAZNA_KROPKA = True
ZW = [('A', 'DMG', '38-46'), ('B', 'INT', '31'), ('S', 'LUCK', '12'), ('C', 'DEX', '9')]
karta_B2(ZW).save(os.path.join(out, 'd_karta_zwykla.png'))
karta_B2(ZW, za_niski=15).save(os.path.join(out, 'd_karta_za_niski.png'))
karta_B2(ZW, zaklecie=False).save(os.path.join(out, 'd_karta_bez_zaklecia.png'))
karta_B2([('A', 'DMG', '10.9K-11.2K'), ('B', 'INT', '10.9K'), ('S', 'LUCK', '1.25K'), ('C', 'DEX', '940')]).save(os.path.join(out, 'd_karta_3cyfry.png'))
karta_B2([('A', 'DMG', '10.95-11.2K'), ('B', 'INT', '10.95K'), ('S', 'LUCK', '1.25K'), ('C', 'DEX', '940')]).save(os.path.join(out, 'd_karta_4cyfry.png'))
WYRAZNA_KROPKA = False
for nazwa_pl, fn_menu in (('a', menu), ('b', menu_sam_sell)):
    p5 = Image.alpha_composite(eq, Image.new('RGBA', eq.size, (8, 14, 30, 96)))
    M5 = fn_menu(232)
    p5.alpha_composite(M5, (PRZEDMIOT[0] - M5.width // 2, PRZEDMIOT[1] - M5.height // 2))
    ik5 = ikona(KOSTUR, int(104 * 232 / 330))
    p5.alpha_composite(ik5, (PRZEDMIOT[0] - ik5.width // 2, PRZEDMIOT[1] - ik5.height // 2))
    p5.crop((PRZEDMIOT[0] - 300, PRZEDMIOT[1] - 230, PRZEDMIOT[0] + 300, PRZEDMIOT[1] + 230)).convert('RGB').save(os.path.join(out, f'd_menu_{nazwa_pl}.jpg'), quality=92)
print('ok runda 6')
