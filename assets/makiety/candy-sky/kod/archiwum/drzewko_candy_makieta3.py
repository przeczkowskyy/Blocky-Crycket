# drzewko_candy_makieta3.py (wersja 3: warianty kolorów WARIANT=1..4, wzmocnione jasne ikony, kot w HERO; wersja 2: ceny w licu heksa, ikony wyrównane, animacja napełniania) <arkusz.png> <tlo_gry.jpg> <repo> <katalog_wyjscia>
# Makieta okna drzewka umiejętności (zakładka Player, Wojownik) w stylu Candy Sky. Części z arkusza (białe tło): okno, sześć heksów,
# dwie pigułki zakładek. Okno wydłużone w pionie programem, plaster w tle narysowany tak, żeby heksy drzewka leżały w jego oczkach.
# Układ węzłów jak w src/shared/SkillTreeData.luau (x = 1.5 q, y = sqrt3 (r + q/2)). Ikony: assets/processed/DrzewkoHeksy. Nic nie trafia do gry.
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import re, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from scipy import ndimage

TU = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(TU, 'fonty')
ark_p, tlo_p, repo, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
AP = os.path.join(repo, 'assets', 'processed')
INK, CIEMNY = (16, 14, 20), (30, 52, 86)
SQ3 = math.sqrt(3)

WAR = int(os.environ.get('WARIANT', '0'))
PETS = os.environ.get('ZAKLADKA') == 'pets'
TLO_WN = {3: (34, 48, 98), 4: (112, 176, 234)}.get(WAR, (168, 211, 242))
LINIA_WN = {3: (56, 76, 138), 4: (142, 198, 244)}.get(WAR, (196, 228, 249))
# ---------- części z arkusza ----------
ark = Image.open(ark_p).convert('RGB')
S = ark.width / 1600.0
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
    im = Image.fromarray(np.dstack([np.asarray(ark)[sl], (cz[sl] == i).astype(np.uint8) * 255]), 'RGBA')
    im.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(0.8)))
    czesci.append(dict(im=im, x=sl[1].start, y=sl[0].start, w=w, h=h, pole=w * h))
czesci.sort(key=lambda c: -c['pole'])
okno_c = czesci[0]
reszta = czesci[1:]
heksy = sorted([c for c in reszta if c['w'] < 1.4 * c['h']], key=lambda c: c['x'])[:6]
pigulki = sorted([c for c in reszta if c['w'] > 2.5 * c['h']], key=lambda c: c['y'])[:2]
assert len(heksy) == 6 and len(pigulki) == 2, (len(heksy), len(pigulki))
H_BLADY, H_NIEB, H_ZLOTY, H_SZARY, H_ZIEL, H_FIOL = [c['im'] for c in heksy]
P_ZOLTA, P_NIEB = [c['im'] for c in pigulki]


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


# ---------- okno: wydłużone w pionie, wnętrze z własnym plastrem ----------
EK_W, EK_H = 1920, 1080
OK_W, OK_H = 1740, 1000                      # okno na ekranie razem z banerem i przyciskiem X
k = OK_W / okno_c['w']
okno0 = okno_c['im']
ox, oy = okno_c['x'], okno_c['y']
wys0 = round(okno0.height * k)
okno_m = okno0.resize((OK_W, wys0), Image.LANCZOS)
dod = OK_H - wys0
ys = int((400 * S - oy) * k)                 # gładki pas w połowie wysokości ramki
okno = Image.new('RGBA', (OK_W, OK_H), (0, 0, 0, 0))
okno.paste(okno_m.crop((0, 0, OK_W, ys)), (0, 0))
okno.paste(okno_m.crop((0, ys, OK_W, ys + 1)).resize((OK_W, dod)), (0, ys))
okno.paste(okno_m.crop((0, ys, OK_W, wys0)), (0, ys + dod))
from x_czysty import wyczysc_x
okno, GUZIK_X, GUZIK_XY = wyczysc_x(okno)      # Paweł 8.12: X jako osobna, czysto wycięta część, bez cienia i białego piksela
okno.alpha_composite(GUZIK_X, GUZIK_XY)


def wo(x1600, y1600, dol=False):             # punkt arkusza (skala 1600) -> piksel okna
    return (x1600 * S - ox) * k, (y1600 * S - oy) * k + (dod if dol else 0)


wx0, wy0 = wo(97, 179)
wx1, wy1 = wo(1501, 598, dol=True)
WN = tuple(int(v) for v in (wx0, wy0, wx1, wy1))   # wnętrze okna
maska_wn = Image.new('L', okno.size, 0)
ImageDraw.Draw(maska_wn).rounded_rectangle(WN, radius=18, fill=255)
pole = Image.new('RGBA', okno.size, TLO_WN + (255,))
dpole = ImageDraw.Draw(pole)

R = 96 if os.environ.get('ZAKLADKA') == 'pets' else 74                                        # promień heksa (środek–narożnik) na ekranie
ODST = 5                                      # szczelina między heksami
KX, KY = 1.5 * R + ODST * 0.87, SQ3 * R + ODST
SR = (WN[0] + (WN[2] - WN[0]) * 0.44, WN[1] + 22 + 1.5 * KY + SQ3 * R / 2)
if PETS:   # małe drzewko: środek zakładki na środku okna
    SR = (WN[0] + (WN[2] - WN[0]) * 0.5, (WN[1] + WN[3]) / 2 - 0.5 * KY)   # środek heksa HERO: drzewko mieści się w oknie w pionie


def srodek(q, r):
    return SR[0] + KX * q, SR[1] + KY * (r + q / 2)


def wielokat(cx, cy, rr):
    return [(cx + rr * math.cos(math.radians(60 * i)), cy + rr * math.sin(math.radians(60 * i))) for i in range(6)]


for q in range(-9, 10):                       # plaster w tle: oczka dokładnie tam, gdzie mogą stanąć heksy
    for r in range(-9, 10):
        cx, cy = srodek(q, r)
        if WN[0] - R < cx < WN[2] + R and WN[1] - R < cy < WN[3] + R:
            dpole.polygon(wielokat(cx, cy, R - 1), outline=LINIA_WN, width=4)
for sx, sy, sr_ in ((0.06, 0.12, 9), (0.93, 0.2, 11), (0.9, 0.82, 8), (0.1, 0.86, 10), (0.72, 0.08, 6), (0.3, 0.93, 6)):
    gx, gy = WN[0] + (WN[2] - WN[0]) * sx, WN[1] + (WN[3] - WN[1]) * sy
    dpole.polygon([(gx, gy - sr_), (gx + sr_ * 0.28, gy - sr_ * 0.28), (gx + sr_, gy), (gx + sr_ * 0.28, gy + sr_ * 0.28),
                   (gx, gy + sr_), (gx - sr_ * 0.28, gy + sr_ * 0.28), (gx - sr_, gy), (gx - sr_ * 0.28, gy - sr_ * 0.28)], fill=(255, 255, 255))
okno.paste(pole, (0, 0), maska_wn)

# ---------- heksy (wersja 2) ----------
HW, HH = int(2 * R), int(SQ3 * R)
# Lico kafla (płaska część, zmierzona na arkuszu): od 0,12 do 0,84 wysokości; niżej jest rant. Wszystko, co się czyta, leży w licu.
LICO_GORA, LICO_DOL = -0.38, 0.34            # w ułamkach HH od środka kafla
Y_IKONA, BOK_IKONY = -0.185, 0.62            # środek ikony (HH) i bok pola ikony (R) — takie same w każdym heksie
Y_NAZWA1, Y_NAZWA2, Y_DOL = 0.085, 0.045, 0.268


def kafel(im):
    return im.resize((HW, HH), Image.LANCZOS)


K_BLADY, K_NIEB, K_ZLOTY, K_SZARY, K_ZIEL, K_FIOL = [kafel(x) for x in (H_BLADY, H_NIEB, H_ZLOTY, H_SZARY, H_ZIEL, H_FIOL)]


def _hsv(im):
    return np.asarray(im.convert('RGB').convert('HSV')).astype(np.float32)


def barwa_kafla(im):
    h = _hsv(im)
    m = (h[..., 1] > 40) & (h[..., 2] > 90) & (np.asarray(im.getchannel('A')) > 200)
    return float(np.median(h[..., 0][m]))


def przebarw(im, dh=0.0, ms=1.0, mv=1.0):
    """Zmiana barwy kafla bez ruszania czarnego obrysu."""
    h = _hsv(im)
    m = h[..., 2] > 70
    h[..., 0][m] = (h[..., 0][m] + dh) % 256
    h[..., 1][m] = np.clip(h[..., 1][m] * ms, 0, 255)
    h[..., 2][m] = np.clip(h[..., 2][m] * mv, 0, 255)
    w = Image.fromarray(h.astype(np.uint8), 'HSV').convert('RGBA')
    w.putalpha(im.getchannel('A'))
    return w


B0 = barwa_kafla(K_NIEB)
K_FIOL_BL = przebarw(K_BLADY, dh=barwa_kafla(K_FIOL) - B0, ms=1.25)
K_ZIEL_BL = przebarw(K_BLADY, dh=barwa_kafla(K_ZIEL) - B0, ms=1.35)
K_BIALY = przebarw(K_BLADY, ms=0.30, mv=1.05)
K_UKRYTY = przebarw(K_SZARY, mv=0.70) if WAR == 3 else K_SZARY
K_SOON = przebarw(K_SZARY, ms=0.55, mv=1.22)
NIEB, FIOL, ZIEL = (K_BLADY, K_NIEB), (K_FIOL_BL, K_FIOL), (K_ZIEL_BL, K_ZIEL)
PARY = {0: dict(stat=NIEB, income=NIEB, skill=NIEB), 1: dict(stat=NIEB, income=NIEB, skill=FIOL),
        2: dict(stat=NIEB, income=ZIEL, skill=FIOL), 3: dict(stat=NIEB, income=ZIEL, skill=FIOL),
        4: dict(stat=(K_BIALY, K_NIEB), income=(K_BIALY, K_ZIEL), skill=(K_BIALY, K_FIOL))}[WAR]


def kategoria(q, r, nazwa):
    if nazwa in ('FAST HATCH', 'DOUBLE HATCH', 'TRIPLE HATCH', 'LUCKY EGGS', 'AUTO HATCH'):
        return 'skill'
    if nazwa in ('FISH FEAST', 'EGG DEAL'):
        return 'income'
    if nazwa.split(' ')[0] in ('GOLD', 'EXP', 'TREASURE'):
        return 'income'
    if nazwa in ('SKILL SLOT I', 'POWER SLASH', 'SHIELD BLOCK', 'CRUSHING BLOW') or (q, r) in ((0, 3), (1, 2), (-1, 3), (2, 1)):
        return 'skill'
    return 'stat'


GEM = Image.open(os.path.join(AP, 'Gem.png')).convert('RGBA')
GEM = GEM.crop(GEM.getbbox())
_gem = {}


def gem(px):
    px = max(4, int(px))
    if px not in _gem:
        g = GEM.copy()
        g.thumbnail((px, px), Image.LANCZOS)
        _gem[px] = g
    return _gem[px]


# Statystyki: jeden zestaw ikon w całej grze — ten sam co na kartach przedmiotów i w ekwipunku (assets/processed/StatIkony).
STAT_IKONY = {'HexStr': 'StatIkony/Strength', 'HexCon': 'StatIkony/Constitution', 'HexInt': 'StatIkony/Intelligence',
              'HexDex': 'StatIkony/Dexterity', 'HexArmor': 'StatIkony/Armor', 'HexLuck': 'StatIkony/Luck'}
_ik = {}
JASNE = {'HexPowerSlash', 'HexDiveStrike', 'HexAgility', 'HexIceBolt', 'HexManaFlow'}
SUROWE = bool(os.environ.get('SUROWE_IKONY'))


def wzmocnij(im):
    """Jasna ikona na jasnym kaflu: zamknięty czarny obrys wokół całego rysunku (także wokół białych smug), pełne krycie, mocniejszy kolor."""
    a = np.asarray(im.getchannel('A'))
    m = a > 90
    gr = max(3.0, max(im.size) * 0.020)
    odl = ndimage.distance_transform_edt(~m)
    wyn = Image.new('RGBA', im.size, (0, 0, 0, 0))
    wyn.paste(Image.new('RGBA', im.size, INK + (255,)), (0, 0), Image.fromarray(np.clip((gr + 0.5 - odl) * 255, 0, 255).astype(np.uint8)))
    wyn.paste(Image.new('RGBA', im.size, (255, 255, 255, 255)), (0, 0), Image.fromarray((m * 255).astype(np.uint8)))
    wyn.alpha_composite(im)
    h = _hsv(wyn)
    h[..., 1] = np.clip(h[..., 1] * 1.30, 0, 255)
    h[..., 2] = np.where(h[..., 2] > 70, np.clip(h[..., 2] * 0.95, 0, 255), h[..., 2])
    w = Image.fromarray(h.astype(np.uint8), 'HSV').convert('RGBA')
    w.putalpha(wyn.getchannel('A'))
    return w


def kot_medalion():
    """HERO: głowa kota gracza (portret rasy) w okrągłym medalionie z czarnym obrysem."""
    p = Image.open(os.path.join(AP, 'RacePortraits', 'PortraitHuman_v2.png')).convert('RGB')
    w, h = p.size
    rr = int(w * 0.40)
    cx_, cy_ = int(w * 0.50), int(h * 0.43)
    kadr = p.crop((cx_ - rr, cy_ - rr, cx_ + rr, cy_ + rr))
    bok = 2 * rr + 40
    med = Image.new('RGBA', (bok, bok), (0, 0, 0, 0))
    dm = ImageDraw.Draw(med)
    dm.ellipse((0, 0, bok - 1, bok - 1), fill=INK)
    dm.ellipse((9, 9, bok - 10, bok - 10), fill=(255, 255, 255))
    mk = Image.new('L', kadr.size, 0)
    ImageDraw.Draw(mk).ellipse((0, 0, kadr.width - 1, kadr.height - 1), fill=255)
    med.paste(kadr, (20, 20), mk)
    return med



def ikona(nazwa, bok):
    """Ikona wyrównana optycznie: skala wg pola nieprzezroczystych pikseli (nie samej ramki), punkt zaczepienia = środek
    między środkiem ramki a środkiem ciężkości. Zwraca (obraz, ax, ay)."""
    sc = STAT_IKONY.get(nazwa, nazwa if '/' in nazwa else 'DrzewkoHeksy/' + nazwa)
    klucz = (sc, bok)
    if klucz in _ik:
        return _ik[klucz]
    if nazwa == 'HexHero' and not SUROWE:
        im = kot_medalion()
    else:
        im = Image.open(os.path.join(AP, sc + '.png')).convert('RGBA')
    if nazwa in ('HexPowerSlash', 'HexIceBolt', 'HexManaFlow') and not SUROWE:   # Dive Strike i Agility: obrys programem psuje drobne kreski — zostają surowe
        im = wzmocnij(im)
    m = np.asarray(im.getchannel('A')) > 140
    ys, xs = np.where(m)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    sk = min(bok / max(x1 - x0, y1 - y0), 0.76 * bok / math.sqrt(m.sum()))
    ax = (0.5 * (x0 + x1) / 2 + 0.5 * xs.mean()) * sk
    ay = (0.5 * (y0 + y1) / 2 + 0.5 * ys.mean()) * sk
    im2 = im.resize((max(1, round(im.width * sk)), max(1, round(im.height * sk))), Image.LANCZOS)
    _ik[klucz] = (im2, ax, ay)
    return _ik[klucz]


WN_HEKSA = Image.new('L', (HW, HH), 0)
ImageDraw.Draw(WN_HEKSA).polygon(wielokat(HW / 2, HH * 0.48, R * 0.86), fill=255)


def ciecz(ulamek, faza=0.0, ampl=0.0, para=None):
    """Blady kafel, od dołu niebieska „ciecz” do wysokości poziomu; lustro może falować (animacja)."""
    blady, pelny = para or PARY['income']
    if ulamek <= 0.003:
        return blady
    kf = blady.copy()
    y_l = HH * (0.86 - 0.74 * min(1.0, ulamek))
    pts = [(x, y_l + ampl * math.sin(x / HW * 2 * math.pi * 1.5 + faza)) for x in range(-4, HW + 5, 4)]
    m = Image.new('L', kf.size, 0)
    ImageDraw.Draw(m).polygon(pts + [(HW + 4, HH), (-4, HH)], fill=255)
    kf.paste(pelny, (0, 0), m)
    linia = Image.new('L', kf.size, 0)
    ImageDraw.Draw(linia).line(pts, fill=255, width=5)
    kf.paste(Image.new('RGBA', kf.size, (226, 246, 255, 255)), (0, 0), ImageChops.multiply(linia, WN_HEKSA))
    return kf


def y_lustra(ulamek):
    return HH * (0.86 - 0.74 * ulamek) - HH / 2


def dwie_linie(nazwa):
    if len(nazwa) <= 10 or ' ' not in nazwa:
        return [nazwa]
    cz_ = nazwa.split(' ')
    naj = min(range(1, len(cz_)), key=lambda i: abs(len(' '.join(cz_[:i])) - len(' '.join(cz_[i:]))))
    return [' '.join(cz_[:naj]), ' '.join(cz_[naj:])]


def kafel_stanu(stan, szcz, kat='stat'):
    para = PARY[kat]
    if stan == 'czesc':
        return ciecz(szcz[0] / szcz[1], para=para)
    return {'start': K_ZLOTY, 'max': para[1], 'wolny': para[0], 'ukryty': K_UKRYTY, 'soon': K_SOON}[stan]


def tresc_heksa(ob, cx, cy, ik, nazwa, stan, szcz, znaczek_px=None):
    """Zawartość heksa w stałej siatce: ikona, nazwa (1–2 linie), na dole cena / MAX / OPEN — wszystko w licu kafla."""
    d = ImageDraw.Draw(ob)
    if stan == 'ukryty':
        tyt(d, '?', cx, cy - HH * 0.02, R * 0.80, barwa=(226, 236, 248), obrys=0.07)
        return
    im, ax, ay = ikona(ik, int(R * BOK_IKONY))
    BN = (255, 255, 255)
    if stan == 'soon':   # widać, ale jeszcze nie da się kupić: przygaszona ikona i napis SOON
        BN = (216, 226, 240)
        sz_ = im.convert('LA').convert('RGBA')
        sz_.putalpha(im.getchannel('A'))
        im = Image.blend(im, sz_, 0.6)
        im.putalpha(im.getchannel('A').point(lambda v: v * 170 // 255))
    ob.alpha_composite(im, (int(round(cx - ax)), int(round(cy + HH * Y_IKONA - ay))))
    linie = dwie_linie(nazwa)
    if len(linie) == 2:
        for i, l in enumerate(linie):
            tyt(d, l, cx, cy + HH * (Y_NAZWA2 + 0.102 * i), R * 0.168, maks=R * (1.22 - 0.10 * i), barwa=BN)
    else:
        tyt(d, nazwa, cx, cy + HH * Y_NAZWA1, R * 0.205, maks=R * 1.22, barwa=BN)
    y_d = cy + HH * Y_DOL
    if stan == 'start':
        tyt(d, 'OPEN', cx, y_d, R * 0.185, barwa=(255, 246, 170))
    elif stan == 'max':
        tyt(d, 'MAX', cx, y_d, R * 0.20, barwa=(255, 221, 90))
    elif stan == 'soon':
        tyt(d, 'SOON', cx, y_d, R * 0.185, barwa=(198, 212, 232))
    else:
        cena = szcz[2] if stan == 'czesc' else szcz
        if cena is not None:
            px = R * 0.185
            g = gem(R * 0.21)
            sz = g.width + 4 + d.textlength(str(cena), font=font('LuckiestGuy.ttf', px))
            assert sz <= R * 0.90, (nazwa, cena, sz)          # cena mieści się w licu na tej wysokości
            ob.alpha_composite(g, (int(cx - sz / 2), int(y_d - g.height / 2)))
            tyt(d, str(cena), cx - sz / 2 + g.width + 4, y_d, px, kotw='lm', barwa=(190, 240, 255))
    if stan == 'czesc':   # licznik poziomu w rogu, w całości na własnym kaflu (nie wchodzi na sąsiada)
        tyt(d, f'{szcz[0]}/{szcz[1]}', cx + R * 0.44, cy - HH * 0.285, znaczek_px or R * 0.20, barwa=(255, 221, 90))


# węzły Wojownika: (q, r, ikona, nazwa, stan, szczegół) — stan: start | max | czesc (poziom, maks, cena) | wolny (cena) | ukryty
WEZLY = [
    (0, 0, 'HexHero', 'HERO', 'start', None),
    (-1, 0, 'HexStr', 'STR I', 'czesc', (3, 5, 60)), (-1, 1, 'HexCon', 'CON I', 'czesc', (2, 5, 45)),
    (-1, -1, 'HexInt', 'INT I', 'wolny', 20), (-2, 0, 'HexDex', 'DEX I', 'wolny', 20),
    (-2, 1, 'HexArmor', 'ARMOR I', 'wolny', 20), (-2, 2, 'HexLuck', 'LUCK I', 'max', None),
    (-3, 1, None, '', 'ukryty', None), (-3, 2, None, '', 'ukryty', None), (-3, 3, None, '', 'ukryty', None),
    (1, -1, 'HexGold', 'GOLD I', 'czesc', (2, 5, 45)), (1, 0, 'HexExp', 'EXP I', 'czesc', (1, 5, 30)),
    (2, -1, 'HexTreasure', 'TREASURE', 'wolny', 20), (2, -2, 'HexGold', 'GOLD II', 'wolny', 20), (2, 0, 'HexExp', 'EXP II', 'wolny', 20),
    (0, 1, 'HexSkillSlot', 'SKILL SLOT I', 'max', None), (0, 2, 'HexPowerSlash', 'POWER SLASH', 'wolny', 20),
    (1, 1, 'HexShieldBlock', 'SHIELD BLOCK', 'wolny', 20), (-1, 2, 'HexCrushingBlow', 'CRUSHING BLOW', 'wolny', 20),
    (0, 3, None, '', 'ukryty', None), (1, 2, None, '', 'ukryty', None), (-1, 3, None, '', 'ukryty', None), (2, 1, None, '', 'ukryty', None),
]
WYBRANY = (0, 2)
if PETS:   # zakładka Pets jak w SkillTreeData.luau: jajka (prawo), pojemność (lewo), dochód (dół); sześć węzłów ma dziś znacznik SOON
    WEZLY = [
        (0, 0, 'HexPets', 'PETS', 'start', None),
        (1, -1, 'HexEggFast', 'FAST HATCH', 'czesc', (2, 3, 40)), (1, 0, 'HexEggDouble', 'DOUBLE HATCH', 'max', None),
        (2, 0, 'HexEggTriple', 'TRIPLE HATCH', 'wolny', 120), (2, -1, 'HexEggLucky', 'LUCKY EGGS', 'soon', None), (2, -2, 'HexEggAuto', 'AUTO HATCH', 'soon', None),
        (-1, 0, 'HexPetBag', 'PET BAG I', 'czesc', (3, 5, 60)), (-1, 1, 'HexPetSlot', 'PET SLOT', 'soon', None),
        (-2, 0, 'HexPetCrates', 'PET BAG II', 'wolny', 80), (-2, 1, 'HexPetPen', 'BIGGER PEN', 'soon', None),
        (0, 1, 'HexFish', 'FISH FEAST', 'soon', None), (0, 2, 'HexEggDeal', 'EGG DEAL', 'soon', None),
    ]

warstwa = Image.new('RGBA', okno.size, (0, 0, 0, 0))
for q, r, ik, nazwa, stan, szcz in WEZLY:
    cx, cy = srodek(q, r)
    warstwa.alpha_composite(kafel_stanu(stan, szcz, kategoria(q, r, nazwa)), (int(cx - HW / 2), int(cy - HH / 2)))
okno.paste(warstwa, (0, 0), Image.composite(warstwa.getchannel('A'), Image.new('L', okno.size, 0), maska_wn))
for q, r, ik, nazwa, stan, szcz in WEZLY:
    cx, cy = srodek(q, r)
    tresc_heksa(okno, cx, cy, ik, nazwa, stan, szcz)
d = ImageDraw.Draw(okno)
BEZ = bool(os.environ.get('BEZ_DYMKA'))
cx, cy = srodek(*WYBRANY)
if not BEZ:
    d.polygon(wielokat(cx, cy, R + 3), outline=(255, 255, 255), width=6)
    d.polygon(wielokat(cx, cy, R + 7), outline=INK, width=3)

# ---------- nagłówek, zakładki, licznik, podpowiedź sterowania ----------
bx, by = wo(800, 92)
tyt(d, 'SKILL TREE', bx, by, 62, maks=520)
pas_y = (wo(0, 128)[1])
ph = 62
for i, (pg, napis) in enumerate(((P_NIEB, 'PLAYER'), (P_ZOLTA, 'PETS')) if PETS else ((P_ZOLTA, 'PLAYER'), (P_NIEB, 'PETS'))):
    p = pg.resize((int(ph * pg.width / pg.height * 0.80), ph), Image.LANCZOS)
    px_ = int(wo(70, 0)[0] + i * (p.width + 12))
    okno.alpha_composite(p, (px_, int(pas_y - ph / 2)))
    tyt(d, napis, px_ + p.width / 2, pas_y, 30, barwa=(255, 255, 255) if pg is P_ZOLTA else (214, 236, 252))
pig = Image.open(os.path.join(TU, 'hud_candy', 'czesc_pigulka_diamenty.png')).convert('RGBA')
pig = pig.resize((int(60 * pig.width / pig.height), 60), Image.LANCZOS)
pgx = int(wo(1392, 0)[0] - pig.width)
LICZNIK_GEM = (pgx + pig.width * 0.2, pas_y)


def rysuj_licznik(ob, tekst, px=30, barwa=(255, 255, 255)):
    ob.alpha_composite(pig, (pgx, int(pas_y - 30)))
    tyt(ImageDraw.Draw(ob), tekst, pgx + pig.width * 0.62, pas_y, px, barwa=barwa)


rysuj_licznik(okno, '860')
d = ImageDraw.Draw(okno)
tresc(d, 'DRAG TO MOVE  ·  PINCH TO ZOOM', WN[2] - 28, WN[3] - 26, 22, kotw='rm', barwa=(150, 176, 226) if WAR == 3 else (78, 122, 172))

# ---------- dymek węzła (część karty podpowiedzi z arkusza karty, bez nowej generacji) ----------
kark = Image.open(os.path.join(TU, 'karta_candy', 'czesci.png')).convert('RGB')
ka = np.asarray(kark).astype(np.int16)
kb, _ = ndimage.label(ka.min(axis=2) > 232)
kt = ndimage.binary_dilation(np.isin(kb, list(set(int(kb[y, x]) for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1)) if kb[y, x]))), iterations=2)
kc, _ = ndimage.label(~kt)
sl = min((s for s in ndimage.find_objects(kc) if (s[0].stop - s[0].start) * (s[1].stop - s[1].start) > 20000), key=lambda s: s[1].start)
ki = int(kc[(sl[0].start + sl[0].stop) // 2, sl[1].start + 6]) or int(np.bincount(kc[sl].ravel())[1:].argmax() + 1)
karta0 = Image.fromarray(np.dstack([np.asarray(kark)[sl], (kc[sl] == ki).astype(np.uint8) * 255]), 'RGBA')
w0, h0 = karta0.size
gora, dol = karta0.crop((0, 0, w0, int(h0 * 0.42))), karta0.crop((0, int(h0 * 0.806), w0, h0))
dym = Image.new('RGBA', (w0, gora.height + dol.height), (0, 0, 0, 0))
dym.paste(gora, (0, 0))
dym.paste(dol, (0, gora.height))
dd = ImageDraw.Draw(dym)
dd.rectangle((w0 * 0.085, h0 * 0.215, w0 * 0.915, gora.height + h0 * 0.012), fill=(255, 255, 255))
# nagłówek: zielony z arkusza -> żółty jak banery
hsv = np.asarray(dym.convert('RGB').convert('HSV')).astype(np.int16)
m = (hsv[..., 0] > 45) & (hsv[..., 0] < 82) & (hsv[..., 1] > 40)
hsv[..., 0][m] = 32
hsv[..., 1][m] = np.clip(hsv[..., 1][m] * 1.25, 0, 255)
hsv[..., 2][m] = np.clip(hsv[..., 2][m] * 1.06, 0, 255)
alfa = dym.getchannel('A')
dym = Image.fromarray(hsv.astype(np.uint8), 'HSV').convert('RGBA')
dym.putalpha(alfa)
dd = ImageDraw.Draw(dym)
tyt(dd, 'POWER SLASH', w0 * 0.13, h0 * 0.105, w0 * 0.098, kotw='lm', maks=w0 * 0.52)
tyt(dd, '0/5', w0 * 0.875, h0 * 0.105, w0 * 0.080, kotw='rm', barwa=(255, 246, 170))
tresc(dd, 'ACTIVE SKILL', w0 * 0.5, h0 * 0.158, w0 * 0.048, kotw='mm', barwa=(120, 84, 10))
tresc(dd, 'Damage: 206% of a hit', w0 * 0.5, h0 * 0.268, w0 * 0.060, kotw='mm')
tresc(dd, '+10% per level', w0 * 0.5, h0 * 0.345, w0 * 0.060, kotw='mm', barwa=(36, 140, 84))
py = gora.height + h0 * (0.895 - 0.806)
g = gem(int(w0 * 0.085))
dym.alpha_composite(g, (int(w0 * 0.16), int(py - g.height / 2)))
tresc(dd, '20', w0 * 0.16 + g.width + w0 * 0.02, py, w0 * 0.066, barwa=(30, 110, 170), war='Bold')
tresc(dd, 'HOLD TO UPGRADE', w0 * 0.86, py, w0 * 0.050, kotw='rm', barwa=(60, 96, 140))
DS = 300
dym_m = dym.resize((DS, round(DS * dym.height / dym.width)), Image.LANCZOS)
cx, cy = srodek(*WYBRANY)
if not BEZ:
    okno.alpha_composite(dym_m, (int(cx + R * 0.86), int(cy - dym_m.height * 0.62)))

okno.save(os.path.join(out, 'drzewko_okno.png'))

# ---------- ekran ----------
tlo_im = Image.open(tlo_p).convert('RGB')
tw, th = tlo_im.size
tlo_im = tlo_im.crop((int(tw * 0.1), 0, int(tw * 0.9), th)).resize((EK_W, EK_H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5))
ekran = Image.alpha_composite(tlo_im.convert('RGBA'), Image.new('RGBA', (EK_W, EK_H), (8, 14, 30, 120)))
ekran.alpha_composite(okno, ((EK_W - OK_W) // 2 + 6, (EK_H - OK_H) // 2))
if WAR:
    ekran.convert('RGB').save(os.path.join(out, f'drzewko_wariant_{WAR}' + ('_pets' if PETS else '') + '.jpg'), quality=92)
    cx, cy = srodek(0, 0.5 if PETS else 1)
    x0, y0 = int((EK_W - OK_W) // 2 + 6 + cx - 560), int((EK_H - OK_H) // 2 + cy - 330)
    ekran.crop((x0, y0, x0 + 1120, y0 + 660)).convert('RGB').save(os.path.join(out, f'drzewko_wariant_{WAR}' + ('_pets' if PETS else '') + '_zblizenie.jpg'), quality=92)
    sys.exit(0)
ekran.convert('RGB').save(os.path.join(out, 'drzewko_candy_sky_bez_dymka.jpg' if BEZ else 'drzewko_candy_sky.jpg'), quality=92)
if BEZ:
    cx, cy = srodek(0, 1)
    x0, y0 = int((EK_W - OK_W) // 2 + 6 + cx - 560), int((EK_H - OK_H) // 2 + cy - 330)
    ekran.crop((x0, y0, x0 + 1120, y0 + 660)).convert('RGB').save(os.path.join(out, 'drzewko_zblizenie.jpg'), quality=92)
print('ok; heks', HW, 'x', HH, 'px; okno', okno.size)

# ---------- wszystkie ikony węzłów na jasnych kaflach (kontrola stylu i ustawienia) ----------
if BEZ:
    zr = open(os.path.join(repo, 'src', 'shared', 'SkillTreeData.luau'), encoding='utf-8').read()
    wpisy, bylo = [('HexHero', 'HERO'), ('HexPets', 'PETS')], {'HexHero', 'HexPets'}
    for ik_, nz in re.findall(r'\{\s*"\w+",\s*-?\d+,\s*-?\d+,\s*"[^"]*",\s*"(Hex\w+)",\s*"([^"]+)"', zr):
        if ik_ not in bylo:
            bylo.add(ik_)
            for dl, kr in (('STRENGTH', 'STR'), ('CONSTITUTION', 'CON'), ('INTELLIGENCE', 'INT'), ('DEXTERITY', 'DEX')):
                nz = nz.replace(dl, kr)
            wpisy.append((ik_, nz))
    KOL = 10
    wier = (len(wpisy) + KOL - 1) // KOL
    pl = Image.new('RGBA', (KOL * (HW + 12) + 12, wier * (HH + 12) + 12), (168, 211, 242, 255))
    for i, (ik_, nz) in enumerate(wpisy):
        cx, cy = 12 + (i % KOL) * (HW + 12) + HW / 2, 12 + (i // KOL) * (HH + 12) + HH / 2
        pl.alpha_composite(K_FIOL_BL if (ik_ in JASNE and os.environ.get('NA_FIOLECIE')) else K_BLADY, (int(cx - HW / 2), int(cy - HH / 2)))
        try:
            tresc_heksa(pl, cx, cy, ik_, nz, 'wolny', 20)
        except FileNotFoundError:
            tyt(ImageDraw.Draw(pl), 'BRAK ' + ik_, cx, cy, 14, barwa=(255, 120, 120))
    pl.convert('RGB').save(os.path.join(out, 'ikony_na_heksach.jpg'), quality=90)
    print('ikon:', len(wpisy))

# ---------- animacja napełniania: Diamenty lecą z licznika, liczba spada po trochu ----------
if BEZ and os.environ.get('ANIMACJA'):
    import random
    random.seed(7)
    CEL = (2, -1)                                  # TREASURE: 0/5 -> 1/5 za 20 Diamentów
    wz = [w for w in WEZLY if (w[0], w[1]) == CEL][0]
    hx, hy = srodek(*CEL)
    CENA, STAN0, N = 20, 860, 10
    T0, ODS, LOT, T_K, T_END, FPS = 0.45, 0.10, 0.50, 1.95, 3.1, 20
    wyloty = [T0 + i * ODS for i in range(N)]
    cele = [(hx + random.uniform(-20, 20), random.choice((-1, 1)) * random.uniform(60, 150), random.uniform(-70, 10), random.uniform(-70, 70)) for _ in range(N)]
    box = (int(hx - 320), int(pas_y - 78), OK_W - 8, int(hy + 215))
    box = (box[0], box[1], box[0] + (box[2] - box[0]) // 2 * 2, box[1] + (box[3] - box[1]) // 2 * 2)

    def warstwa_pusta():
        return Image.new('RGBA', okno.size, (0, 0, 0, 0))

    def klatka(t):
        ob = okno.copy()
        wyszlo = sum(1 for w in wyloty if t >= w)
        doszlo = sum(min(1.0, max(0.0, (t - (w + LOT)) / 0.10)) for w in wyloty)
        po = t >= T_K
        trzyma = T0 - 0.12 <= t < T_K
        # heks: ciecz rośnie z każdym Diamentem, lustro faluje mocniej tuż po trafieniu
        swiezo = max([0.0] + [1 - (t - (w + LOT)) / 0.25 for w in wyloty if 0 <= t - (w + LOT) < 0.25])
        u = 0.2 if po else 0.2 * doszlo / N
        ampl = (1.5 + 4.0 * swiezo) if not po else max(0.0, 3.0 * (1 - (t - T_K) / 0.6))
        ob.alpha_composite(ciecz(u, t * 16, ampl), (int(hx - HW / 2), int(hy - HH / 2)))
        zostalo = CENA - int(round(CENA * doszlo / N))
        if po:
            puls = max(0.0, 1 - (t - T_K) / 0.28)
            tresc_heksa(ob, hx, hy, wz[2], wz[3], 'czesc', (1, 5, 30), znaczek_px=R * 0.20 * (1 + 0.7 * puls))
        else:
            tresc_heksa(ob, hx, hy, wz[2], wz[3], 'wolny', zostalo if zostalo > 0 else None)
        dk = ImageDraw.Draw(ob)
        if trzyma:
            dk.polygon(wielokat(hx, hy, R + 3), outline=(255, 255, 255), width=6)
            dk.polygon(wielokat(hx, hy, R + 7), outline=INK, width=3)
        # licznik: spada o porcję w chwili, gdy Diament z niego wylatuje
        mig = any(0 <= t - w < 0.07 for w in wyloty)
        rysuj_licznik(ob, str(STAN0 - (CENA // N) * wyszlo), px=34 if mig else 30, barwa=(255, 236, 150) if mig else (255, 255, 255))
        if 0 < wyszlo and t < T_K + 0.45:
            tyt(dk, f'-{(CENA // N) * wyszlo}', pgx - 12, pas_y, 26, kotw='rm', barwa=(255, 138, 138))
        fx = warstwa_pusta()
        dfx = ImageDraw.Draw(fx)
        # kropelki po trafieniu
        for i, w in enumerate(wyloty):
            dt = t - (w + LOT)
            if 0 <= dt < 0.22 and not po:
                yl = hy + y_lustra(0.2 * (i + 1) / N)
                for znak in (-1, 1):
                    kx_, ky_ = cele[i][0] + znak * (6 + 60 * dt), yl - 70 * dt + 240 * dt * dt
                    rr = 4 * (1 - dt / 0.22) + 1
                    dfx.ellipse((kx_ - rr, ky_ - rr, kx_ + rr, ky_ + rr), fill=(226, 246, 255, 235))
        # Diamenty w locie: łuk Béziera z licznika do lustra cieczy, z krótkim ogonem
        for i, w in enumerate(wyloty):
            for ogon, alfa in ((0.07, 70), (0.035, 130), (0.0, 255)):
                p = (t - ogon - w) / LOT
                if not 0 <= p < 1:
                    continue
                tau = p ** 1.5
                x0_, y0_ = LICZNIK_GEM
                x2_, y2_ = cele[i][0], hy + y_lustra(0.2 * (i + 1) / N)
                x1_, y1_ = (x0_ + x2_) / 2 + cele[i][3], (y0_ + y2_) / 2 + cele[i][2] - abs(cele[i][1]) * 0.6
                bx_ = (1 - tau) ** 2 * x0_ + 2 * (1 - tau) * tau * x1_ + tau ** 2 * x2_
                by_ = (1 - tau) ** 2 * y0_ + 2 * (1 - tau) * tau * y1_ + tau ** 2 * y2_
                roz = (34 + 22 * math.sin(math.pi * p)) * (1 - 0.40 * p) * (1.0 if ogon == 0 else 0.8)
                g = gem(roz).rotate(-300 * p + 40 * i, expand=True, resample=Image.BICUBIC)
                if alfa < 255:
                    g = g.copy()
                    g.putalpha(g.getchannel('A').point(lambda v, a=alfa: v * a // 255))
                fx.alpha_composite(g, (int(bx_ - g.width / 2), int(by_ - g.height / 2)))
        # palec
        if trzyma:
            px_, py_ = hx + 58, hy + 66
            dfx.ellipse((px_ - 30, py_ - 30, px_ + 30, py_ + 30), fill=(255, 255, 255, 95), outline=(255, 255, 255, 230), width=4)
        # finał: błysk, pierścień, iskry z Diamentów
        if po:
            e = (t - T_K) / 0.45
            if e < 1:
                a_ = int(255 * (1 - e))
                dfx.polygon(wielokat(hx, hy, R + 6 + 46 * e), outline=(255, 255, 255, a_), width=max(2, int(8 * (1 - e))))
                for j in range(10):
                    kat = math.radians(36 * j + 12)
                    gx_, gy_ = hx + math.cos(kat) * (R * 0.7 + 95 * e), hy + math.sin(kat) * (R * 0.7 + 95 * e) + 60 * e * e
                    g = gem(22 * (1 - 0.6 * e)).copy()
                    g.putalpha(g.getchannel('A').point(lambda v, a=a_: v * a // 255))
                    fx.alpha_composite(g, (int(gx_ - g.width / 2), int(gy_ - g.height / 2)))
            if e < 0.3:
                bl = Image.new('RGBA', (HW, HH), (255, 255, 255, int(170 * (1 - e / 0.3))))
                fx.paste(bl, (int(hx - HW / 2), int(hy - HH / 2)), ImageChops.multiply(WN_HEKSA, bl.getchannel('A')))
        ob = Image.alpha_composite(ob, fx)
        tlo_k = Image.new('RGBA', ob.size, (26, 38, 66, 255))
        return Image.alpha_composite(tlo_k, ob).crop(box).convert('RGB')

    klatki = [klatka(i / FPS) for i in range(int(T_END * FPS))]
    W_G = 900
    H_G = round(W_G * klatki[0].height / klatki[0].width / 2) * 2
    male = [k.resize((W_G, H_G), Image.LANCZOS) for k in klatki]
    pal = [m.quantize(colors=200, method=Image.MEDIANCUT) for m in male]
    pal[0].save(os.path.join(out, 'animacja_napelniania.gif'), save_all=True, append_images=pal[1:], duration=1000 // FPS, loop=0)
    try:
        import cv2
        vw = cv2.VideoWriter(os.path.join(out, 'animacja_napelniania.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W_G, H_G))
        for m in male + male[-1:] * 8:
            vw.write(cv2.cvtColor(np.asarray(m), cv2.COLOR_RGB2BGR))
        vw.release()
    except Exception as ex:
        print('mp4 pominięte:', ex)
    # plansza czterech chwil
    chwile = [(0.30, '1. Przed: licznik 860, cena 20'), (1.05, '2. Trzymasz palec: Diamenty z licznika do heksa'), (1.80, '3. Licznik spadł o 20, ciecz dochodzi'), (2.60, '4. Poziom 1/5, nowa cena')]
    kw, kh = 940, round(940 * klatki[0].height / klatki[0].width)
    pls = Image.new('RGB', (2 * kw + 30, 2 * (kh + 56) + 10), (20, 28, 48))
    dp = ImageDraw.Draw(pls)
    for i, (tt, pod) in enumerate(chwile):
        k_ = klatki[int(tt * FPS)].resize((kw, kh), Image.LANCZOS)
        x_, y_ = 10 + (i % 2) * (kw + 10), 10 + (i // 2) * (kh + 56)
        pls.paste(k_, (x_, y_))
        tresc(dp, pod, x_ + 8, y_ + kh + 26, 30, barwa=(236, 244, 255))
    pls.save(os.path.join(out, 'animacja_cztery_chwile.jpg'), quality=90)
    print('animacja:', len(klatki), 'klatek', male[0].size, os.path.getsize(os.path.join(out, 'animacja_napelniania.gif')) // 1024, 'KB')
