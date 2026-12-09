# drzewko_candy_makieta2.py (wersja 2: ceny w licu heksa, ikony wyrównane, animacja napełniania) <arkusz.png> <tlo_gry.jpg> <repo> <katalog_wyjscia>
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
pole = Image.new('RGBA', okno.size, (168, 211, 242, 255))
dpole = ImageDraw.Draw(pole)

R = 74                                        # promień heksa (środek–narożnik) na ekranie
ODST = 5                                      # szczelina między heksami
KX, KY = 1.5 * R + ODST * 0.87, SQ3 * R + ODST
SR = (WN[0] + (WN[2] - WN[0]) * 0.44, WN[1] + 22 + 1.5 * KY + SQ3 * R / 2)   # środek heksa HERO: drzewko mieści się w oknie w pionie


def srodek(q, r):
    return SR[0] + KX * q, SR[1] + KY * (r + q / 2)


def wielokat(cx, cy, rr):
    return [(cx + rr * math.cos(math.radians(60 * i)), cy + rr * math.sin(math.radians(60 * i))) for i in range(6)]


for q in range(-9, 10):                       # plaster w tle: oczka dokładnie tam, gdzie mogą stanąć heksy
    for r in range(-9, 10):
        cx, cy = srodek(q, r)
        if WN[0] - R < cx < WN[2] + R and WN[1] - R < cy < WN[3] + R:
            dpole.polygon(wielokat(cx, cy, R - 1), outline=(196, 228, 249), width=4)
for sx, sy, sr_ in ((0.06, 0.12, 9), (0.93, 0.2, 11), (0.9, 0.82, 8), (0.1, 0.86, 10), (0.72, 0.08, 6), (0.3, 0.93, 6)):
    gx, gy = WN[0] + (WN[2] - WN[0]) * sx, WN[1] + (WN[3] - WN[1]) * sy
    dpole.polygon([(gx, gy - sr_), (gx + sr_ * 0.28, gy - sr_ * 0.28), (gx + sr_, gy), (gx + sr_ * 0.28, gy + sr_ * 0.28),
                   (gx, gy + sr_), (gx - sr_ * 0.28, gy + sr_ * 0.28), (gx - sr_, gy), (gx - sr_ * 0.28, gy - sr_ * 0.28)], fill=(255, 255, 255))
okno.paste(pole, (0, 0), maska_wn)

