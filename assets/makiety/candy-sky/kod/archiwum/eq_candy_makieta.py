# eq_candy_makieta.py <okno.png> <tlo_gry.jpg> <repo> <katalog_wyjscia>
# Makieta okna ekwipunku w stylu Candy Sky: wycina okno z białego tła, nakłada napisy (Luckiest Guy + Fredoka),
# portret kota, prawdziwe ikony przedmiotów w ramkach rzadkości i składa dwie wersje przełączania stron
# (A: strzałki i kropki, B: pasek przewijania). Współrzędne w skali 1600 px szerokości arkusza. Nic nie trafia do gry.
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

TU = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(TU, 'fonty')
okno_p, tlo_p, repo, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
AP = os.path.join(repo, 'assets', 'processed')
INK, CIEMNY = (16, 14, 20), (30, 52, 86)

src = Image.open(okno_p).convert('RGB')
S = src.width / 1600.0
# generator dorysował piątą zakładkę boczną (drugi plecak) — zostają cztery: broń, pancerz, naszyjnik, torba
ImageDraw.Draw(src).rectangle(tuple(int(v * S) for v in (1477, 689, 1600, 818)), fill=(255, 255, 255))
# sloty broni i tarczy na środek dolnego rzędu, między buty a talizman (uwaga Pawła; bez nowej generacji)
PRZES = 62
_para = src.crop(tuple(int(v * S) for v in (214, 508, 427, 620)))
ImageDraw.Draw(src).rectangle(tuple(int(v * S) for v in (214, 508, 427, 620)), fill=(255, 255, 255))
src.paste(_para, (int((214 + PRZES) * S), int(508 * S)))
a = np.asarray(src).astype(np.int16)
etyk, n = ndimage.label(a.min(axis=2) > 232)
tlo = np.isin(etyk, list(set(int(etyk[y, x]) for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1)) if etyk[y, x])))
tlo = ndimage.binary_dilation(tlo, iterations=2)
alfa = Image.fromarray((~tlo).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(0.8))


def font(nazwa, px, war=None):
    f = ImageFont.truetype(os.path.join(F, nazwa), max(6, int(round(px * S))))
    if war:
        f.set_variation_by_name(war)
    return f


def tyt(d, tekst, x, y, px, kotw='mm', maks=None, barwa=(255, 255, 255)):
    f = font('LuckiestGuy.ttf', px)
    while maks and d.textlength(tekst, font=f) > maks * S and px > 8:
        px -= 1
        f = font('LuckiestGuy.ttf', px)
    gr = max(2, int(round(px * S * 0.085)))
    yy = (y + px * 0.06) * S
    d.text((x * S, yy + gr), tekst, font=f, fill=INK, anchor=kotw, stroke_width=gr, stroke_fill=INK)
    d.text((x * S, yy), tekst, font=f, fill=barwa, anchor=kotw, stroke_width=gr, stroke_fill=INK)


def tresc(d, tekst, x, y, px, kotw='lm', barwa=CIEMNY):
    d.text((x * S, y * S), tekst, font=font('Fredoka.ttf', px, 'SemiBold'), fill=barwa, anchor=kotw)


def pr(x0, y0, x1, y1):
    return tuple(int(round(v * S)) for v in (x0, y0, x1, y1))


def ikona(im, sciezka, cx, cy, bok):
    ik = Image.open(os.path.join(AP, sciezka)).convert('RGBA')
    ik = ik.crop(ik.getbbox())
    k = bok * S / max(ik.size)
    ik = ik.resize((max(1, round(ik.width * k)), max(1, round(ik.height * k))), Image.LANCZOS)
    im.alpha_composite(ik, (round(cx * S - ik.width / 2), round(cy * S - ik.height / 2)))


def zbuduj(wersja):
    im = src.convert('RGBA')
    d = ImageDraw.Draw(im)
    # tytuł i nagłówek plecaka
    tyt(d, 'EQUIPMENT', 770, 86, 60, maks=470)
    tyt(d, 'BACKPACK', 1074, 225, 42, maks=400)
    # portret kota w ramce (w grze wstawia go kod) + pasek poziomu
    x0, y0, x1, y1 = pr(272, 200, 494, 448)
    por = Image.open(os.path.join(AP, 'RacePortraits', 'PortraitHuman_v2.png')).convert('RGB')
    k = max((x1 - x0) / por.width, (y1 - y0) / por.height)
    por = por.resize((round(por.width * k), round(por.height * k)), Image.LANCZOS)
    lx, ty = (por.width - (x1 - x0)) // 2, (por.height - (y1 - y0)) // 2
    m = Image.new('L', (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=int(12 * S), fill=255)
    im.paste(por.crop((lx, ty, lx + x1 - x0, ty + y1 - y0)), (x0, y0), m)
    bx0, by0, bx1, by1 = pr(296, 471, 498, 491)
    d.rounded_rectangle((bx0, by0, bx0 + int((bx1 - bx0) * 0.68), by1), radius=(by1 - by0) // 2, fill=(98, 214, 72))
    d.rounded_rectangle((bx0 + 8, by0 + 3, bx0 + int((bx1 - bx0) * 0.68) - 8, by0 + 3 + max(2, (by1 - by0) // 5)), radius=3, fill=(190, 245, 150))
    tyt(d, '12', 273, 480, 24)
    # założone przedmioty: ramka rzadkości skopiowana z plecaka na slot, w środku prawdziwa ikona
    def zaloz(ramka_cx, slot, sciezka):
        r = src.convert('RGBA').crop(pr(ramka_cx - 54, 306, ramka_cx + 54, 414))
        r.putalpha(alfa_ramki(r))
        sx0, sy0, sx1, sy1 = pr(*slot)
        r = r.resize((sx1 - sx0, sy1 - sy0), Image.LANCZOS)
        im.alpha_composite(r, (sx0, sy0))
        ikona(im, sciezka, (slot[0] + slot[2]) / 2, (slot[1] + slot[3]) / 2, (slot[2] - slot[0]) * 0.66)
    zaloz(901, (110, 190, 211, 291), 'IkonyPrzedmiotow/rycerz_las_helm.png')        # hełm, zielona ramka
    zaloz(1016, (218 + PRZES, 514, 317 + PRZES, 613), 'IkonyPrzedmiotow/rycerz_bagno_miecz.png')    # broń, niebieska ramka
    # sześć statystyk (bez zakładek nad panelem — uwaga Pawła)
    staty = [('STR', '999'), ('CON', '142'), ('INT', '1.2K'), ('DEX', '15'), ('LUCK', '87'), ('ARM', '12K')]   # próba: trzy cyfry i skrót K
    if os.environ.get('STATY'):   # próba innych liczb, np. 10.95K (lista „NAZWA=liczba,…”)
        staty = [tuple(x.split('=')) for x in os.environ['STATY'].split(',')]
    for i, (nazwa, liczba) in enumerate(staty):
        kx = (113, 296, 478)[i % 3]
        ky = (715, 775)[i // 3]
        if os.environ.get('BEZ_NAZW'):   # sama ikona i liczba: nazwa statystyki dopiero po dotknięciu kafelka
            szer_nazwy = -4
        else:
            tresc(d, nazwa, kx + 58, ky, 23)
            szer_nazwy = d.textlength(nazwa, font=font('Fredoka.ttf', 23, 'SemiBold')) / S
        wolne = 158 - 58 - szer_nazwy - 9
        pelne = d.textlength(liczba, font=font('LuckiestGuy.ttf', 25)) / S
        if wersja == 'A':
            print('kafelek', nazwa, liczba, 'liczba', round(pelne), 'miejsca', round(wolne), 'MIESCI SIE' if pelne <= wolne else 'ZMNIEJSZONA do ' + str(round(100 * wolne / pelne)) + '%')
        tyt(d, liczba, kx + 158, ky - 1, 25, kotw='rm', maks=wolne)
    # plecak: przedmioty w ramkach rzadkości (szara, zielona, niebieska, fioletowa, złota, tęczowa)
    for cx, sciezka in zip((787, 901, 1016, 1131, 1246, 1361),
                           ('IkonyPrzedmiotow/rycerz_buty.png', 'IkonyPrzedmiotow/kot_mag_las_kapelusz.png', 'IkonyPrzedmiotow/rycerz_bagno_zbroja.png',
                            'IkonyPrzedmiotow/kot_mag_dzungla_kostur.png', 'BronieEfektyIkony/legenda_jaguar.png', 'BronieEfektyIkony/unique_smok.png')):
        ikona(im, sciezka, cx, 359, 66)
    if wersja == 'B':
        # zamiast strzałek: pasek przewijania stron pod siatką (jak na stronach www)
        d.rectangle(pr(860, 680, 1290, 800), fill=(255, 255, 255))
        t = pr(752, 728, 1396, 756)
        d.rounded_rectangle(t, radius=(t[3] - t[1]) // 2, fill=(196, 226, 247), outline=INK, width=int(3 * S))
        u = pr(757, 732, 990, 752)
        d.rounded_rectangle(u, radius=(u[3] - u[1]) // 2, fill=(84, 190, 245), outline=INK, width=int(2.5 * S))
        d.rounded_rectangle((u[0] + int(14 * S), u[1] + int(4 * S), u[2] - int(60 * S), u[1] + int(8 * S)), radius=3, fill=(215, 240, 255))
        tresc(d, 'PAGE 1 / 3', 1074, 780, 20, kotw='mm', barwa=(96, 130, 170))
    im.putalpha(alfa)
    return im.crop(im.getbbox())


def alfa_ramki(r):
    """Kafelek ramki rzadkości wycięty z białej karty: biel dookoła robi się przezroczysta."""
    b = np.asarray(r.convert('RGB')).astype(np.int16)
    e, _n = ndimage.label(b.min(axis=2) > 236)
    rog = set(int(e[y, x]) for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1)) if e[y, x])
    t = ndimage.binary_dilation(np.isin(e, list(rog)), iterations=1)
    return Image.fromarray((~t).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(0.7))


# tło: przyciemniony, rozmyty kadr gry (okno otwarte nad światem)
W, H = 1920, 1080
z = Image.open(tlo_p).convert('RGB')
zw_, zh_ = z.size
kw = 0.60 * zw_
kh = kw * H / W
import cv2
x0_, y0_, sk_ = 0.20 * zw_, zh_ - kh, W / kw
kadr = z.crop((int(x0_), int(y0_), int(x0_ + kw), zh_)).resize((W, H), Image.LANCZOS)
ms = np.zeros((H, W), np.uint8)   # slot z bronią znika z tła (Paweł: zrezygnowaliśmy ze slota)
ms[int((0.862 * zh_ - y0_) * sk_):min(H, int((0.990 * zh_ - y0_) * sk_)), int((0.462 * zw_ - x0_) * sk_):int((0.538 * zw_ - x0_) * sk_)] = 255
kadr = Image.fromarray(np.ascontiguousarray(cv2.inpaint(np.asarray(kadr)[..., ::-1].copy(), ms, 12, cv2.INPAINT_TELEA)[..., ::-1])).filter(ImageFilter.GaussianBlur(5))
kadr = Image.blend(kadr, Image.new('RGB', (W, H), (10, 16, 34)), 0.45)

for wersja, opis in (('A', 'strzalki'), ('B', 'pasek')):
    okno = zbuduj(wersja)
    okno.save(os.path.join(out, f'eq_okno_{opis}.png'))
    sz = 1600
    o = okno.resize((sz, round(sz * okno.height / okno.width)), Image.LANCZOS)
    p = kadr.convert('RGBA')
    p.alpha_composite(o, ((W - sz) // 2, (H - o.height) // 2 + 6))
    p.convert('RGB').save(os.path.join(out, f'eq_candy_sky_{opis}.jpg'), quality=92)
    print('ok', wersja, okno.size)

# zbliżenie przełączania stron: obie wersje obok siebie
A = Image.open(os.path.join(out, 'eq_okno_strzalki.png')).convert('RGBA')
B = Image.open(os.path.join(out, 'eq_okno_pasek.png')).convert('RGBA')
w2, h2 = A.size
wyc = (int(w2 * 0.44), int(h2 * 0.30), w2, h2)
pas = 70
por = Image.new('RGB', ((wyc[2] - wyc[0]) * 2 + 40, wyc[3] - wyc[1] + pas), (30, 28, 44))
dp = ImageDraw.Draw(por)
fn = ImageFont.truetype(os.path.join(F, 'Montserrat.ttf'), 40)
fn.set_variation_by_name('Bold')
for i, (obr, pod) in enumerate(((A, 'A — strzałki i kropki stron'), (B, 'B — pasek przewijania'))):
    x = i * ((wyc[2] - wyc[0]) + 40)
    kaf = Image.new('RGBA', (wyc[2] - wyc[0], wyc[3] - wyc[1]), (58, 66, 96, 255))
    kaf.alpha_composite(obr.crop(wyc))
    por.paste(kaf.convert('RGB'), (x, pas))
    dp.text((x + 20, pas // 2), pod, font=fn, fill=(255, 214, 90), anchor='lm')
por.thumbnail((1600, 2000))
por.save(os.path.join(out, 'eq_strony_A_i_B.jpg'), quality=90)
print('ok')
