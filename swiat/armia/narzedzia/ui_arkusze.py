# Części interfejsu z arkuszy wygenerowanych w Higgsfield (grafika/ui/*.webp) → cztery obrazki 1024 px i spis wycinków dla Ui.luau.
# python -B narzedzia/ui_arkusze.py
import os, sys, json
import numpy as np
from PIL import Image
TU = os.path.dirname(os.path.abspath(__file__))
ZR = os.path.join(TU, '..', 'grafika', 'ui')
WYNIK = os.path.join(TU, '..', '..', 'postacie', 'wynik', 'armia')
OBRYS = np.array([38, 22, 42], float)
a = np.array(Image.open(os.path.join(ZR, 'ui_czesci.webp')).convert('RGBA')).astype(float)

def hx(s): return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
def mix(x, y, u): return x * (1 - u) + y * u
BIEL = np.array([255, 255, 255], float)
def rampa(baza, jasno=0.0):
    b = hx(baza) if isinstance(baza, str) else baza
    ciemny = mix(b, np.array([60, 10, 70], float), 0.42) * 0.86
    st = [(0, OBRYS), (52, OBRYS), (118, mix(ciemny, OBRYS, 0.45)), (150, ciemny), (182, mix(b, ciemny, 0.62)), (208, mix(b, ciemny, 0.16)), (222, b), (234, mix(b, BIEL, 0.16 + jasno)), (246, mix(b, BIEL, 0.5)), (255, mix(b, BIEL, 0.92))]
    x = np.array([s[0] for s in st]); lut = np.stack([np.interp(np.arange(256), x, [s[1][k] for s in st]) for k in range(3)], 1)
    return lut
def koloruj(im, baza):
    L = np.clip(im[..., 0] * .3 + im[..., 1] * .59 + im[..., 2] * .11, 0, 255).astype(int)
    o = im.copy(); o[..., :3] = rampa(baza)[L]
    return o
def wytnij(x0, y0, x1, y1): return a[y0:y1, x0:x1].copy()
def skala(im, w, h=None):
    h = h or round(im.shape[0] * w / im.shape[1])
    # premnożone alfa, żeby brzegi nie łapały obcego koloru
    p = im.copy(); al = p[..., 3:4] / 255; p[..., :3] *= al
    kan = [np.array(Image.fromarray(p[..., k].astype(np.float32), 'F').resize((w, h), Image.LANCZOS)) for k in range(4)]
    q = np.clip(np.stack(kan, 2), 0, 255); al = np.maximum(q[..., 3:4] / 255, 1e-3)
    q[..., :3] = np.clip(q[..., :3] / al, 0, 255)
    q[..., :3][q[..., 3] < 2] = OBRYS
    return q
class Ark:
    def __init__(s, nazwa): s.nazwa = nazwa; s.im = np.zeros((1024, 1024, 4)); s.im[..., :3] = OBRYS; s.spis = {}
    def wstaw(s, id, im, x, y):
        h, w = im.shape[:2]; assert x + w <= 1024 and y + h <= 1024, (s.nazwa, id, x, y, w, h)
        s.im[y:y + h, x:x + w] = im; s.spis[id] = [x, y, w, h]
    def zapisz(s): Image.fromarray(np.clip(s.im, 0, 255).round().astype(np.uint8), 'RGBA').save(os.path.join(WYNIK, s.nazwa + '.png'), optimize=True)

######## okno: bez taśm i bez uszu, żeby dało się rozciągać
b = a.copy()
def przenies(x0, x1, y0, y1, dx, dy, m=14):
    # kopiuje czysty kawałek (przesunięty o dx, dy) w to miejsce, z miękkim szwem
    zr = a[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
    w = np.ones((y1 - y0, x1 - x0, 1))
    if dy: r = np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1]); w *= np.clip(r / m, 0, 1)[:, None, None]
    if dx: r = np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]); w *= np.clip(r / m, 0, 1)[None, :, None]
    b[y0:y1, x0:x1] = b[y0:y1, x0:x1] * (1 - w) + zr * w
przenies(80, 290, 648, 822, 0, -174); przenies(1020, 1316, 648, 822, 0, -174)
gora = (80, 262)
przenies(150, 470, gora[0], gora[1], 320, 0); przenies(925, 1215, gora[0], gora[1], -290, 0)
b[:206, :1340, 3] = 0
okno = b[210:1250, 92:1300]
O = Ark('ui_okno'); ok = skala(okno, 1020); O.wstaw('okno', ok, 0, 0)
y = ok.shape[0] + 6
uL = a[84:252, 186:462].copy(); uP = a[84:252, 930:1206].copy()
def ucho(u):
    # dół ucha chowa się za ramką okna
    return skala(u, 226)
O.wstaw('uchoL', ucho(uL), 0, y); O.wstaw('uchoP', ucho(uP), 230, y)
t = wytnij(96, 1318, 1002, 1536); L = t[..., :3].mean(2); ciemne = L < 95
t[..., :3] = np.where(ciemne[..., None], t[..., :3], np.clip(t[..., :3] / np.array([236, 224, 192]) * 246, 0, 255))
O.wstaw('tasma', skala(t, 550), 462, y)
O.zapisz()

######## przyciski w dziesięciu kolorach, okrągłe z uszami, pasek, krzyżyk
KOL = {'ziel': '#4FDB4B', 'nieb': '#35ADFF', 'pom': '#FF9524', 'czer': '#FF4F63', 'fiol': '#A265FF', 'zolty': '#FFCB2B', 'roz': '#FF70AF', 'szary': '#BDB4C2', 'morski': '#22CDBB', 'krem': '#FFE3B5'}
G = Ark('ui_guziki'); g = wytnij(98, 1612, 740, 1950)
for i, (k, c) in enumerate(KOL.items()): G.wstaw('g_' + k, skala(koloruj(g, c), 320), (i % 3) * 330, (i // 3) * 174)
r = wytnij(1250, 1588, 1586, 1950)
for i, k in enumerate(['pom', 'zolty', 'szary', 'nieb', 'czer']): G.wstaw('o_' + k, skala(koloruj(r, KOL[k]), 198), i * 204, 700)
G.wstaw('krzyzyk', skala(wytnij(1514, 952, 1822, 1262), 170), 340, 522)
G.wstaw('metka', skala(wytnij(1668, 1552, 1918, 1964), 104), 520, 522)
G.wstaw('pasek', skala(wytnij(1058, 1326, 1960, 1530), 450), 0, 918)
G.zapisz()

######## karty: ramka w kolorze rzadkości, jasne pole na obrazek, ciemny podpis
K = Ark('ui_karty'); k0 = wytnij(1378, 98, 1958, 902); H, W = k0.shape[:2]
Y, X = np.mgrid[0:H, 0:W]
def maska(x0, y0, x1, y1, r, m=3):
    dx = np.maximum(np.maximum(x0 + r - X, X - (x1 - r)), 0); dy = np.maximum(np.maximum(y0 + r - Y, Y - (y1 - r)), 0)
    return np.clip((r - np.hypot(dx, dy)) / m, 0, 1)[..., None]
pole = maska(1434 - 1378, 156 - 98, 1899 - 1378, 623 - 98, 26); podpis = maska(1434 - 1378, 657 - 98, 1900 - 1378, 836 - 98, 26)
def karta(ramka, tlo, dol, tecza=False):
    o = koloruj(k0, ramka)
    if tecza:
        import colorsys
        for xs in range(0, W, 4):
            for ys in range(0, H, 4):
                h = ((xs / W + ys / H) * .55) % 1; c = np.array(colorsys.hsv_to_rgb(h, .62, 1)) * 255
                Lx = np.clip(k0[ys:ys + 4, xs:xs + 4, :3].mean(2), 0, 255).astype(int); o[ys:ys + 4, xs:xs + 4, :3] = rampa(c)[Lx]
    L = k0[..., :3].mean(2, keepdims=True) / 206
    t = np.clip(hx(tlo) * L * (1.08 - .26 * (Y / H * 1.6))[..., None], 0, 255)
    d = np.clip(hx(dol) * (k0[..., :3].mean(2, keepdims=True) / 240), 0, 255)
    o[..., :3] = o[..., :3] * (1 - pole) + t * pole
    o[..., :3] = o[..., :3] * (1 - podpis) + d * podpis
    return o
KARTY = {
    'common': ('#CFC8C2', '#F0EBE6', '#5B5163'), 'uncommon': ('#55CF5C', '#BDF2B4', '#1F6B3A'), 'rare': ('#36A3FF', '#B5E0FF', '#174F9E'), 'epic': ('#A85CFF', '#E3C8FF', '#532299'),
    'legendary': ('#FFA62B', '#FFE4A3', '#A84B0E'), 'mythic': ('#FF4F9C', '#FFC4E0', '#94125A'), 'secret': ('#4A3463', '#8A62C0', '#1D1026'), 'cien': ('#8D8097', '#A99DB3', '#5A4C66'),
    'zloty': ('#FFC21F', '#FFF0A8', '#A86400'), 'teczowy': ('#FF8AC0', '#FFF6FF', '#5A3C8C'),
}
for i, (n, (r_, t_, d_)) in enumerate(KARTY.items()): K.wstaw('k_' + n, skala(karta(r_, t_, d_, n == 'teczowy'), 236), (i % 4) * 246, (i // 4) * 336)
K.zapisz()

######## ikony ról i reszta: komórki 256 px, każda wyśrodkowana
im = Image.open(os.path.join(ZR, 'ui_ikony.webp')).convert('RGBA')
NAZWY = ['r_tank', 'r_walka', 'r_kryt', 'r_strzal', 'r_leczy', 'r_wzmacnia', 'r_bomba', 'i_para', 'i_mega', 'i_czaszka', 'i_puchar', 'i_portal', 'i_stoper', 'i_mapa', 'i_perk', 'i_kopa']
I = Image.new('RGBA', (1024, 1024), (38, 22, 42, 0)); spis = {}
for i, n in enumerate(NAZWY):
    k = im.crop(((i % 4) * 512, (i // 4) * 512, (i % 4) * 512 + 512, (i // 4) * 512 + 512))
    bb = k.getchannel('A').point(lambda v: 255 if v > 30 else 0).getbbox(); k = k.crop(bb)
    s = 244 / max(k.size); q = skala(np.array(k).astype(float), max(1, round(k.size[0] * s)), max(1, round(k.size[1] * s)))
    k = Image.fromarray(q.round().astype(np.uint8), 'RGBA'); x, yy = (i % 4) * 256, (i // 4) * 256
    I.paste(k, (x + (256 - k.size[0]) // 2, yy + (256 - k.size[1]) // 2)); spis[n] = [11, x, yy]
I.save(os.path.join(WYNIK, 'ikony11.png'), optimize=True)

with open(os.path.join(TU, '..', 'gra', 'klient', 'DaneUi.luau'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('-- Plik z narzedzia/ui_arkusze.py: wycinki { x, y, szerokość, wysokość } z arkuszy interfejsu i ikony { arkusz, x, y }. Nie poprawiać ręcznie.\nreturn {\n')
    for nazwa, A in (('okno', O), ('guziki', G), ('karty', K)):
        f.write('\t%s = { ' % nazwa + ', '.join('%s = { %d, %d, %d, %d }' % (k, *v) for k, v in A.spis.items()) + ' },\n')
    f.write('\tikony = { ' + ', '.join('%s = { %d, %d, %d }' % (k, *v) for k, v in spis.items()) + ' },\n}\n')
print('gotowe', {n: os.path.getsize(os.path.join(WYNIK, n + '.png')) // 1024 for n in ('ui_okno', 'ui_guziki', 'ui_karty', 'ikony11')})
