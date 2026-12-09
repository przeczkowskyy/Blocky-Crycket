# hud_candy_podglad2.py <arkusz.png> <tlo_gry.jpg> <portret.png> <katalog_wyjscia>
# Wersja 2 podglądu HUD Candy Sky: każdy guzik w swoim kolorze (przebarwienie błękitu programem),
# długi pasek doświadczenia na dole ekranu, bez slotu z bronią. Nic nie trafia do gry.
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

TU = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(TU, 'fonty')
ark_p, tlo_p, portret_p, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
W, H = 1920, 1080
INK = (16, 14, 20)

# --- 1. części z arkusza (białe tło -> przezroczystość)
ark = Image.open(ark_p).convert('RGB')
a = np.asarray(ark).astype(np.int16)
etyk, n = ndimage.label(a.min(axis=2) > 232)
tlo = np.isin(etyk, list(set(int(etyk[y, x]) for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1)) if etyk[y, x])))
tlo = ndimage.binary_dilation(tlo, iterations=2)
alfa = (~tlo).astype(np.uint8) * 255
rgba = np.dstack([np.asarray(ark), alfa])
cz, n = ndimage.label(alfa > 0)
czesci = []
for i, sl in enumerate(ndimage.find_objects(cz), start=1):
    h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    if h * w < 6000:
        continue
    wyc = rgba[sl].copy()
    wyc[..., 3] = np.where(cz[sl] == i, wyc[..., 3], 0)
    im = Image.fromarray(wyc, 'RGBA')
    im.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(0.8)))
    czesci.append(dict(im=im, w=w, h=h, cx=(sl[1].start + w / 2) / ark.width, cy=(sl[0].start + h / 2) / ark.height))
guziki = sorted([c for c in czesci if c['cx'] < 0.36], key=lambda c: c['cy'])
srodek = [c for c in czesci if 0.36 <= c['cx'] < 0.70]
ramka = max(srodek, key=lambda c: c['w'] * c['h'])
pasek = min(srodek, key=lambda c: c['w'] * c['h'])
prawe = sorted([c for c in czesci if c['cx'] >= 0.70], key=lambda c: c['cy'])
pigulki, zakladka = prawe[:2], prawe[2]
assert len(guziki) == 6 and len(srodek) == 2 and len(prawe) == 3


def przebarw(im, odcien, s_mn=1.0, v_mn=1.0):
    """Zamienia błękit części (odcień ok. 170–240 stopni) na podany odcień; ikony, biel i tusz zostają."""
    al = im.getchannel('A')
    hsv = np.asarray(im.convert('RGB').convert('HSV')).astype(np.float32)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = (h > 120) & (h < 172) & (s > 30)
    h[m] = (odcien / 360.0 * 255.0) % 255
    s[m] = np.clip(s[m] * s_mn, 0, 255)
    v[m] = np.clip(v[m] * v_mn, 0, 255)
    wyn = Image.fromarray(np.dstack([h, s, v]).astype(np.uint8), 'HSV').convert('RGB')
    wyn.putalpha(al)
    return wyn


# kolor własny każdego guzika, dobrany do ikony: (napis, odcień w stopniach albo None = błękit bez zmian, nasycenie, jasność)
GUZIKI = [('TELEPORT', 272, 1.05, 0.98), ('EQUIPMENT', 27, 1.50, 1.00), ('SKILLS', 46, 1.65, 1.00),
          ('PETS', 104, 1.30, 0.94), ('INDEX', 350, 1.30, 1.00), ('SHOP', None, 1, 1)]
for g, (nazwa, odc, sm, vm) in zip(guziki, GUZIKI):
    if odc is not None:
        g['im'] = przebarw(g['im'], odc, sm, vm)
    g['im'].save(os.path.join(out, f'czesc_v2_guzik_{nazwa.lower()}.png'))


def font(nazwa, px, war=None):
    f = ImageFont.truetype(os.path.join(F, nazwa), max(6, int(round(px))))
    if war:
        f.set_variation_by_name(war)
    return f


def napis(d, tekst, x, y, px, kotw='mm', maks=None, barwa=(255, 255, 255)):
    f = font('LuckiestGuy.ttf', px)
    while maks and d.textlength(tekst, font=f) > maks and px > 10:
        px -= 1
        f = font('LuckiestGuy.ttf', px)
    gr = max(2, int(round(px * 0.09)))
    yy = y + px * 0.06
    d.text((x, yy + gr * 1.1), tekst, font=f, fill=INK, anchor=kotw, stroke_width=gr, stroke_fill=INK)
    d.text((x, yy), tekst, font=f, fill=barwa, anchor=kotw, stroke_width=gr, stroke_fill=INK)


def wklej(plotno, im, x, y, w):
    h = round(w * im.height / im.width)
    plotno.alpha_composite(im.resize((w, h), Image.LANCZOS), (x, y))
    return x, y, w, h


def dlugi_pasek(szer, wys):
    """Pasek doświadczenia rozciągnięty w poziomie: końce bez zmian, środek wydłużony (jak 9-slice w grze)."""
    src = pasek['im']
    k = wys / src.height
    lewy, prawy = round(src.width * 0.36), round(src.width * 0.86)
    L = src.crop((0, 0, lewy, src.height)).resize((round(lewy * k), wys), Image.LANCZOS)
    P = src.crop((prawy, 0, src.width, src.height)).resize((round((src.width - prawy) * k), wys), Image.LANCZOS)
    S = src.crop((lewy, 0, prawy, src.height)).resize((szer - L.width - P.width, wys), Image.LANCZOS)
    b = Image.new('RGBA', (szer, wys), (0, 0, 0, 0))
    b.paste(L, (0, 0)); b.paste(S, (L.width, 0)); b.paste(P, (L.width + S.width, 0))
    return b


def zloz(tlo_img):
    p = tlo_img.convert('RGBA')
    d = ImageDraw.Draw(p)
    # ramka portretu z portretem kota (w grze wstawia go kod)
    fx, fy, fw, fh = wklej(p, ramka['im'], 40, 28, 140)
    wn = (fx + round(fw * 0.105), fy + round(fh * 0.09), fx + round(fw * 0.895), fy + round(fh * 0.905))
    pw, ph = wn[2] - wn[0], wn[3] - wn[1]
    por = Image.open(portret_p).convert('RGB')
    k = max(pw / por.width, ph / por.height)
    por = por.resize((round(por.width * k), round(por.height * k)), Image.LANCZOS)
    lx, ty = (por.width - pw) // 2, (por.height - ph) // 2
    maska = Image.new('L', (pw, ph), 0)
    ImageDraw.Draw(maska).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=round(pw * 0.11), fill=255)
    p.paste(por.crop((lx, ty, lx + pw, ty + ph)), (wn[0], wn[1]), maska)
    # liczniki walut obok ramki
    for i, (c, liczba) in enumerate(zip(pigulki, ('32 027', '120'))):
        x, y, w, h = wklej(p, c['im'], fx + fw + 12, fy + 6 + i * 82, 244)
        napis(d, liczba, x + w * 0.62, y + h * 0.5, h * 0.50, maks=w * 0.56)
    # kolumna sześciu guzików, każdy w swoim kolorze
    gy = fy + fh + 16
    for g, (tekst, *_r) in zip(guziki, GUZIKI):
        x, y, w, h = wklej(p, g['im'], 40, gy, 272)
        napis(d, tekst, x + w * 0.635, y + h * 0.5, h * 0.40, maks=w * 0.58)
        gy += h + 8
    # zakładka szuflady questów
    zw = 78
    zh = round(zw * zakladka['h'] / zakladka['w'])
    wklej(p, zakladka['im'], W - zw + 3, round(H * 0.46) - zh // 2, zw)
    # długi pasek doświadczenia na dole ekranu, pośrodku
    bw, bh = 820, 66
    bx, by = (W - bw) // 2, H - 16 - bh
    pb = dlugi_pasek(bw, bh)
    p.alpha_composite(pb, (bx, by))
    pa = np.asarray(pb).astype(np.int16)
    tor = (pa[..., 3] > 200) & (pa[..., 2] > pa[..., 0] + 18) & (pa[..., 2] < 120) & (pa[..., 0] < 70)
    ys, xs = np.where(tor)
    tx0, tx1, ty0, ty1 = xs.min(), xs.max(), ys.min(), ys.max()
    dl = int((tx1 - tx0) * 0.68)
    wyp = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    dw = ImageDraw.Draw(wyp)
    r = (ty1 - ty0) // 2
    dw.rounded_rectangle((tx0, ty0, tx0 + dl, ty1), radius=r, fill=(98, 214, 72, 255))
    dw.rounded_rectangle((tx0 + r, ty0 + 4, tx0 + dl - r, ty0 + 4 + max(2, (ty1 - ty0) // 5)), radius=3, fill=(190, 245, 150, 255))
    wyp.putalpha(Image.fromarray(np.where(tor, np.asarray(wyp)[..., 3], 0).astype(np.uint8)))
    p.alpha_composite(wyp, (bx, by))
    p.alpha_composite(pb.crop((0, 0, round(bh * 1.02), bh)), (bx, by))   # żółty znaczek poziomu z powrotem na wierzch
    napis(d, '12', bx + bh * 0.50, by + bh * 0.50, bh * 0.50)
    napis(d, '340 / 500 XP', bx + (tx0 + tx1) / 2, by + (ty0 + ty1) / 2 - 1, (ty1 - ty0) * 0.66)
    return p.convert('RGB'), by


# --- 2. tło: kadr zrzutu z gry bez starego HUD; slot z bronią usunięty z obrazu (Paweł 7.12: „zrezygnowaliśmy ze slota z bronią”)
import cv2
z = Image.open(tlo_p).convert('RGB')
zw_, zh_ = z.size
kw = 0.60 * zw_
kh = kw * H / W
x0, y0 = 0.20 * zw_, zh_ - kh
sk = W / kw
kadr0 = z.crop((int(x0), int(y0), int(x0 + kw), zh_)).resize((W, H), Image.LANCZOS)
maska = np.zeros((H, W), np.uint8)
sx0, sx1 = int((0.462 * zw_ - x0) * sk), int((0.538 * zw_ - x0) * sk)
sy0, sy1 = int((0.862 * zh_ - y0) * sk), min(H, int((0.990 * zh_ - y0) * sk))
maska[sy0:sy1, sx0:sx1] = 255
bez = cv2.inpaint(np.asarray(kadr0)[..., ::-1].copy(), maska, 12, cv2.INPAINT_TELEA)[..., ::-1]
kadr = Image.fromarray(np.ascontiguousarray(bez)).filter(ImageFilter.GaussianBlur(2.2))

po, by = zloz(kadr)
po.save(os.path.join(out, 'hud_candy_sky_v2.jpg'), quality=92)

# --- 3. porównanie: wersja 1 (wszystkie błękitne, pasek pod ramką) i wersja 2
v1p = os.path.join(out, 'hud_candy_sky_podglad.jpg')
if os.path.exists(v1p):
    v1 = Image.open(v1p).convert('RGB')
    pas = 64
    por = Image.new('RGB', (W, pas + H + pas + H), (30, 28, 44))
    dp = ImageDraw.Draw(por)
    fn = font('Montserrat.ttf', 30, 'Bold')
    dp.text((24, pas // 2), 'WERSJA 2 — każdy guzik w swoim kolorze, długi pasek XP na dole ekranu', font=fn, fill=(255, 214, 90), anchor='lm')
    por.paste(po, (0, pas))
    dp.text((24, pas + H + pas // 2), 'WERSJA 1 — wszystkie guziki błękitne, pasek XP pod ramką gracza', font=fn, fill=(255, 214, 90), anchor='lm')
    por.paste(v1, (0, pas + H + pas))
    por.thumbnail((1600, 4000))
    por.save(os.path.join(out, 'hud_v2_i_v1.jpg'), quality=90)
po.crop((0, 0, 640, 820)).save(os.path.join(out, 'hud_candy_sky_v2_zblizenie.jpg'), quality=92)
po.crop((400, 760, 1520, 1080)).save(os.path.join(out, 'hud_candy_sky_v2_dol.jpg'), quality=92)
print('ok')
