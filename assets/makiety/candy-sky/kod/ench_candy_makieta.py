# ench_candy_makieta.py <arkusz_drzewka.png> <okno_eq.png> <tlo> <repo> <out> [ktore...]
# Enchanter w Candy Sky, wersja 2 (Paweł 9.12: okno „blade i puste” + wszystkie jego okienka i karty wyniku):
# okno główne, REAL ODDS, księga SPELLS, bęben z napisem trafienia, karty wyniku (zaklęcie i wykuty przedmiot).
# Dane zaklęć z src/shared/KuzniaDane.luau. Nic nie trafia do gry.
import sys, os, math, random
TU = os.path.dirname(os.path.abspath(__file__))
KTORE2 = sys.argv[6:]
sys.argv = sys.argv[:6]
_s = open(os.path.join(TU, 'okna2_candy_makieta.py'), encoding='utf-8').read()
exec(_s[:_s.index('WSZYSTKIE = {')])
random.seed(5)

ZAK = [('VENOM', 'EnchanterZakTrucizna', 'common', 'Poison on %s%% of hits', (10, 15, 20)),
       ('FLAME', 'EnchanterZakOgien', 'common', 'Burn on %s%% of hits', (10, 15, 20)),
       ('SHARPNESS', 'EnchanterZakObrazenia', 'common', '+%s%% weapon damage', (4, 8, 12)),
       ('FROST', 'EnchanterZakLod', 'rare', 'Slow on %s%% of hits', (12, 18, 25)),
       ('BLEED', 'EnchanterZakKrew', 'rare', 'Bleed on %s%% of hits', (12, 18, 25)),
       ('PRECISION', 'EnchanterZakSzansaKryt', 'rare', '+%s%% critical chance', (2, 4, 6)),
       ('BRUTALITY', 'EnchanterZakKrytyk', 'epic', '+%s%% critical damage', (15, 25, 40)),
       ('THUNDER', 'EnchanterZakPiorun', 'epic', 'Magic strike on %s%% of hits', (15, 22, 30)),
       ('PIERCING', 'EnchanterZakPrzebicie', 'epic', 'Ignores %s%% of enemy armor', (8, 14, 20)),
       ('LIFESTEAL', 'EnchanterZakWampiryzm', 'legendary', 'Heals %s%% of damage dealt', (3, 5, 8)),
       ('RADIANCE', 'EnchanterZakSwiatlo', 'legendary', 'Heal on %s%% of hits', (20, 30, 40))]
SZ_RZ = {'common': 0.60, 'rare': 0.28, 'epic': 0.10, 'legendary': 0.02}
ILE_RZ = {r: sum(1 for z in ZAK if z[2] == r) for r in SZ_RZ}
TIERY = [('I', 0.6), ('II', 0.3), ('III', 0.1)]
JASNY_RZ = {'common': (236, 240, 246), 'rare': (120, 190, 255), 'epic': (206, 150, 255), 'legendary': (255, 200, 70)}
BRONIE = [(rz, pl) for rz, pl, _ in PRZEDM if 'szata' not in pl] + [('rare', 'zwiadowca_las_sztylet')]
ZAKLETE = {0: 'EnchanterZakOgien', 2: 'EnchanterZakOgien', 5: 'EnchanterZakTrucizna', 9: 'EnchanterZakPiorun'}


def proc(p):
    p *= 100
    return ('%.1f%%' if p >= 10 else '%.2f%%') % p


def spell_ik(plik, bok):
    return img('Kuznia/' + plik + '.png', bok)


def gradient(w, h, gora, dol, r):
    g = np.zeros((h, w, 4), 'uint8')
    t = np.linspace(0, 1, h)[:, None]
    for i in range(3):
        g[..., i] = (gora[i] + (dol[i] - gora[i]) * t).astype('uint8')
    g[..., 3] = 255
    m = Image.new('L', (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=r * 2, fill=255)
    wy = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    wy.paste(Image.fromarray(g, 'RGBA'), (0, 0), m.resize((w, h), Image.LANCZOS))
    return wy


def karta_candy(w, h, r=44):
    k = gradient(w, h, (196, 230, 253), (136, 194, 240), r)
    k.alpha_composite(zaokr(w - 24, h - 24, r - 10, (0, 0, 0, 0), (255, 255, 255, 120), 3), (12, 12))
    k.alpha_composite(zaokr(w, h, r, (0, 0, 0, 0), INK + (255,), 6))
    return k


def promienie(bok, n, obrot, barwa, alfa, r_max):
    im = Image.new('RGBA', (bok, bok), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    c = bok / 2.0
    for i in range(n):
        a0 = obrot + i * 360.0 / n
        dd.pieslice((c - r_max, c - r_max, c + r_max, c + r_max), a0, a0 + 180.0 / n, fill=barwa + (alfa,))
    yy, xx = np.mgrid[0:bok, 0:bok]
    f = np.clip(1 - (np.hypot(xx - c, yy - c) / r_max) ** 2.2, 0, 1)
    a = np.array(im)
    a[..., 3] = (a[..., 3] * f).astype('uint8')
    return Image.fromarray(a, 'RGBA')


def gwiazdka(e, x, y, r, barwa=(255, 255, 255), alfa=1.0):
    k = 3
    im = Image.new('RGBA', (int(2 * r * k) + 2, int(2 * r * k) + 2), (0, 0, 0, 0))
    c = r * k
    pts = []
    for i in range(8):
        a = math.radians(i * 45)
        rr = c if i % 2 == 0 else c * 0.3
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    ImageDraw.Draw(im).polygon(pts, fill=barwa + (int(255 * alfa),))
    e.alpha_composite(im.resize((max(2, int(2 * r)), max(2, int(2 * r))), Image.LANCZOS), (int(x - r), int(y - r)))


def poswiata_im(im, barwa, rozm, moc=1.0):
    """Miękka poświata pod obrazem (z jego sylwetki)."""
    p = 40
    s = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0))
    s.alpha_composite(sylwetka(im, barwa), (p, p))
    s = s.filter(ImageFilter.GaussianBlur(rozm))
    if moc != 1.0:
        s.putalpha(s.split()[3].point(lambda v: int(min(255, v * moc))))
    return s


def ksiazka_ik(bok=60):
    k = 3
    ks = Image.new('RGBA', (60 * k, 48 * k), (0, 0, 0, 0))
    dk = ImageDraw.Draw(ks)
    for lewa in (True, False):
        xs_ = [4, 30, 30, 4] if lewa else [56, 30, 30, 56]
        pts = [(xs_[0] * k, 6 * k), (xs_[1] * k, 12 * k), (xs_[2] * k, 44 * k), (xs_[3] * k, 38 * k)]
        dk.polygon(pts, fill=(250, 253, 255, 255))
        dk.line(pts + [pts[0]], fill=INK + (255,), width=3 * k, joint='curve')
        for j in range(3):
            x0_, x1_ = (9, 25) if lewa else (35, 51)
            y0_ = 16 + j * 7
            dk.line((x0_ * k, (y0_ + (0 if lewa else 3.5)) * k, x1_ * k, (y0_ + (3.5 if lewa else 0)) * k), fill=(150, 186, 216, 255), width=2 * k)
    return ks.resize((bok, int(bok * 0.8)), Image.LANCZOS)


def znaczek_zaklecia(ob, cx, cy, r, plik):
    kolo(ob, cx, cy, r, (255, 255, 255), gr=3)
    wklej(ob, spell_ik(plik, int(r * 1.5)), cx, cy)


def pigulka_rz(ob, cx, cy, w, h, rz, napis, px):
    ob.alpha_composite(zaokr(w, h, h // 2, KOLOR_RZ[rz] + (255,), INK + (255,), 3), (int(cx - w / 2), int(cy - h / 2)))
    ob.alpha_composite(zaokr(w - 28, 5, 2, (255, 255, 255, 80)), (int(cx - w / 2 + 14), int(cy - h / 2 + 6)))
    tyt(ImageDraw.Draw(ob), napis, cx, cy + 1, px, maks=w - 16)


# ============================================================ 24 enchanter, wersja 2
def okno_enchantera():
    ob = okno_z('ENCHANTER')
    d = ImageDraw.Draw(ob)
    wl = 520
    wp = WI - wl - 3 * M
    xl, y, h = X0 + M, Y0 + M, HI - 2 * M
    xp = xl + wl + M
    # lewa: bronie
    karta(ob, xl, y, wl, h)
    tyt(d, 'YOUR WEAPONS', xl + wl / 2, y + 48, 38)
    for i in range(16):
        cx, cy = xl + wl / 2 - 174 + (i % 4) * 116, y + 150 + (i // 4) * 116
        if i < len(BRONIE):
            przedmiot(ob, cx, cy, 104, BRONIE[i][0], BRONIE[i][1], wybrany=(i == 0))
            if i in ZAKLETE:
                znaczek_zaklecia(ob, cx + 32, cy + 30, 21, ZAKLETE[i])
        else:
            ob.alpha_composite(ramka9(PUSTY, 104, 'pusty'), (int(cx - 52), int(cy - 52)))
    ob.alpha_composite(zaokr(380, 46, 23, (226, 250, 224, 255), ZIEL + (255,), 3), (int(xl + wl / 2 - 190), int(y + h - 76)))
    tresc(d, 'WEAPONS ONLY   -   13 owned', xl + wl / 2, y + h - 53, 21, kotw='mm', barwa=(30, 96, 44))
    # prawa: scena maga na fioletowym panelu
    pan = gradient(wp, h, (92, 62, 186), (160, 118, 238), 24)
    for _ in range(70):                                            # gwiezdny pył
        gwiazdka(pan, random.uniform(20, wp - 20), random.uniform(20, h - 20), random.uniform(2, 7), (255, 255, 255), random.uniform(0.25, 0.8))
    pan.alpha_composite(zaokr(wp, h, 24, (0, 0, 0, 0), (52, 34, 128, 255), 4))
    ob.alpha_composite(pan, (xp, y))
    scx, scy = xp + 318, y + 300
    sw = Image.new('RGBA', (700, 620), (0, 0, 0, 0))                # słup światła i poświata kręgu
    ds = ImageDraw.Draw(sw)
    ds.polygon([(250, 40), (450, 40), (560, 470), (140, 470)], fill=(110, 240, 230, 70))
    ds.ellipse((90, 380, 610, 560), fill=(110, 240, 230, 150))
    ob.alpha_composite(sw.filter(ImageFilter.GaussianBlur(34)), (scx - 350, scy - 330))
    stol = img('Kuznia/EnchanterStol.png', 640)
    wklej(ob, stol, scx, scy + 96)
    bron = img('IkonyPrzedmiotow/kot_mag_las_kostur.png', 250).rotate(-20, resample=Image.BICUBIC, expand=True)
    pb = poswiata_im(bron, (150, 255, 244), 14, 1.6)
    wklej(ob, pb, scx, scy - 78)
    wklej(ob, bron, scx, scy - 78)
    for gx, gy, gr_ in ((-150, -150, 16), (140, -190, 12), (176, -40, 18), (-190, -20, 11), (-90, -236, 9), (60, -260, 13), (-226, -110, 8), (226, -130, 9)):
        gwiazdka(ob, scx + gx, scy + gy, gr_, (255, 255, 255) if gr_ % 2 else (170, 255, 244), 0.95)
    tyt(d, 'STICK WAND', scx, y + 520, 46, barwa=(150, 210, 255))
    guzik(ob, P_ZIEL, scx, y + h - 92, 470, 108, 'ENCHANT', 52)
    wklej(ob, spell_ik('EnchanterZakSwiatlo', 60), scx - 176, y + h - 94)
    wklej(ob, spell_ik('EnchanterZakSwiatlo', 60), scx + 176, y + h - 94)
    # prawa kolumna: obecne zaklęcie, szanse, przyciski
    kx, kw = xp + wp - 372, 340
    ob.alpha_composite(zaokr(kw, 316, 26, BIALY, INK + (255,), 4), (kx, y + 28))
    wklej(ob, pigulka(P_NIEB, 250, 46), kx + kw / 2, y + 30)
    tyt(d, 'CURRENT SPELL', kx + kw / 2, y + 30, 23)
    kafel(ob, kx + kw / 2, y + 132, 124, 'common', spell_ik('EnchanterZakOgien', 92), True)
    tyt(d, 'FLAME I', kx + kw / 2, y + 222, 38)
    pigulka_rz(ob, kx + kw / 2, y + 262, 220, 34, 'common', 'COMMON  -  TIER I', 18)
    tresc(d, 'Burn on 10% of hits', kx + kw / 2, y + 300, 22, kotw='mm', barwa=CIEMNY)
    tresc(d, 'A new spell replaces it', kx + kw / 2, y + 326, 18, kotw='mm', barwa=NIEB_TXT)
    ob.alpha_composite(zaokr(kw, 196, 26, BIALY, INK + (255,), 4), (kx, y + 372))
    wklej(ob, pigulka(P_NIEB, 250, 46), kx + kw / 2, y + 374)
    tyt(d, 'SPELL CHANCES', kx + kw / 2, y + 374, 23)
    for i, (rz, napis) in enumerate((('common', 'COMMON 60%'), ('rare', 'RARE 28%'), ('epic', 'EPIC 10%'), ('legendary', 'LEGEND 2%'))):
        pigulka_rz(ob, kx + 90 + (i % 2) * 160, y + 440 + (i // 2) * 62, 150, 46, rz, napis, 19)
    for i, (napis, kol) in enumerate((('ODDS', (64, 150, 232)), ('SPELLS', (158, 92, 226)))):
        bx = kx + 92 + i * 156
        kolo(ob, bx, y + h - 106, 44, kol)
        if i == 0:
            tyt(d, '?', bx, y + h - 104, 52)
        else:
            wklej(ob, ksiazka_ik(58), bx, y + h - 106)
        tyt(d, napis, bx, y + h - 44, 22)
    return ob


def enchanter2():
    return ekran(okno_enchantera(), 'enchanter')


def przyciemnione():
    e = enchanter2()
    return Image.alpha_composite(e.filter(ImageFilter.GaussianBlur(3)), Image.new('RGBA', (1920, 1080), (10, 14, 44, 160)))


def zamknij_napis(e, y):
    tresc(ImageDraw.Draw(e), 'TAP ANYWHERE TO CLOSE', 960, y, 20, kotw='mm', barwa=(60, 96, 140))


# ============================================================ 30 REAL ODDS
def szanse():
    e = przyciemnione()
    d = ImageDraw.Draw(e)
    w, h = 1240, 900
    x, y = 960 - w // 2, 110
    e.alpha_composite(karta_candy(w, h), (x, y))
    guzik(e, P_ZOLTA, 960, y + 6, 420, 84, 'REAL ODDS', 42)
    # lewa: które zaklęcie
    lw = 700
    e.alpha_composite(zaokr(lw, h - 150, 26, BIALY, INK + (255,), 4), (x + 36, y + 78))
    wklej(e, pigulka(P_NIEB, 280, 46), x + 36 + lw / 2, y + 80)
    tyt(d, 'WHICH SPELL', x + 36 + lw / 2, y + 80, 24)
    rh = (h - 150 - 56) / 11.0
    for i, (nazwa, plik, rz, _, _) in enumerate(ZAK):
        ry = y + 78 + 44 + i * rh
        if i and ZAK[i - 1][2] != rz:
            d.line((x + 64, ry, x + 36 + lw - 28, ry), fill=(206, 228, 246, 255), width=3)
        kafel(e, x + 96, ry + rh / 2, int(rh - 8), rz, spell_ik(plik, int(rh * 0.62)), True)
        tyt(d, nazwa, x + 144, ry + rh / 2 + 1, 30, kotw='lm', barwa=JASNY_RZ[rz])
        pigulka_rz(e, x + 36 + lw - 250, ry + rh / 2, 150, 34, rz, rz.upper(), 17)
        tyt(d, proc(SZ_RZ[rz] / ILE_RZ[rz]), x + 36 + lw - 36, ry + rh / 2 + 1, 32, kotw='rm')
    # prawa: który poziom
    px_, pw_ = x + 36 + lw + 24, w - lw - 96
    e.alpha_composite(zaokr(pw_, 330, 26, BIALY, INK + (255,), 4), (px_, y + 78))
    wklej(e, pigulka(P_NIEB, 320, 46), px_ + pw_ / 2, y + 80)
    tyt(d, 'WHICH TIER', px_ + pw_ / 2, y + 80, 24)
    for i, (naz, sz) in enumerate(TIERY):
        ry = y + 150 + i * 84
        kolo(e, px_ + 66, ry + 34, 32, (255, 214, 86))
        tyt(d, naz, px_ + 66, ry + 36, 30)
        tyt(d, 'TIER ' + naz, px_ + 116, ry + 36, 30, kotw='lm')
        tyt(d, proc(sz), px_ + pw_ - 30, ry + 36, 32, kotw='rm')
    e.alpha_composite(zaokr(pw_, 190, 26, (226, 240, 252, 255), BRZEG, 3), (px_, y + 432))
    wklej(e, przebarw(ik('gwiazda', 60), ms=0.0, mv=1.0), px_ + pw_ / 2, y + 486)
    tresc(d, 'Luck does not change', px_ + pw_ / 2, y + 548, 24, kotw='mm', barwa=CIEMNY)
    tresc(d, 'these odds (yet).', px_ + pw_ / 2, y + 580, 24, kotw='mm', barwa=CIEMNY)
    wklej(e, spell_ik('EnchanterZakSzansaKryt', 130), px_ + pw_ / 2, y + 742)
    zamknij_napis(e, y + h - 36)
    zapisz(e, 'enchanter_szanse')


# ============================================================ 31 księga SPELLS
def ksiega():
    e = przyciemnione()
    d = ImageDraw.Draw(e)
    w, h = 1640, 940
    x, y = 960 - w // 2, 96
    e.alpha_composite(karta_candy(w, h), (x, y))
    guzik(e, P_ZOLTA, 960, y + 6, 360, 84, 'SPELLS', 42)
    wklej(e, ksiazka_ik(64), 960 - 128, y + 4)
    kw_, rh = (w - 72 - 24) // 2, 126
    for i, (nazwa, plik, rz, wzor, wart) in enumerate(ZAK):
        kol, wi = (0, i) if i < 6 else (1, i - 6)
        rx, ry = x + 36 + kol * (kw_ + 24), y + 66 + wi * (rh + 10)
        e.alpha_composite(zaokr(kw_, rh, 24, BIALY, INK + (255,), 4), (rx, ry))
        e.alpha_composite(zaokr(12, rh - 28, 6, KOLOR_RZ[rz] + (255,)), (rx + 12, ry + 14))
        kafel(e, rx + 86, ry + rh / 2, 100, rz, spell_ik(plik, 72), True)
        tyt(d, nazwa, rx + 152, ry + 40, 36, kotw='lm', barwa=JASNY_RZ[rz])
        pigulka_rz(e, rx + kw_ - 232, ry + 40, 150, 36, rz, rz.upper(), 18)
        tyt(d, proc(SZ_RZ[rz] / ILE_RZ[rz]), rx + kw_ - 26, ry + 41, 32, kotw='rm')
        for j, naz in enumerate(('I', 'II', 'III')):
            kolo(e, rx + 170 + j * 44, ry + 90, 17, (255, 214, 86), gr=3)
            tyt(d, naz, rx + 170 + j * 44, ry + 91, 17)
        tresc(d, wzor % ' / '.join(str(v) for v in wart), rx + 300, ry + 90, 23, barwa=CIEMNY)
    rx, ry = x + 36 + kw_ + 24, y + 66 + 5 * (rh + 10)
    e.alpha_composite(zaokr(kw_, rh, 24, (226, 240, 252, 255), BRZEG, 3), (rx, ry))
    tresc(d, 'One spell per weapon.', rx + kw_ / 2, ry + 46, 24, kotw='mm', barwa=CIEMNY)
    tresc(d, 'A new spell replaces the old one.', rx + kw_ / 2, ry + 82, 22, kotw='mm', barwa=NIEB_TXT)
    zamknij_napis(e, y + h - 34)
    zapisz(e, 'enchanter_ksiega')


def plytka_bebna(nazwa, plik, rz, bok):
    kol = KOLOR_RZ[rz]
    p = gradient(bok, bok, tuple(min(255, c + 60) for c in kol), tuple(int(c * 0.78) for c in kol), 26)
    p.alpha_composite(zaokr(bok - 20, 10, 5, (255, 255, 255, 90)), (10, 10))
    p.alpha_composite(zaokr(bok, bok, 26, (0, 0, 0, 0), INK + (255,), 5))
    ikona = spell_ik(plik, int(bok * 0.60))
    wklej(p, poswiata_im(ikona, (255, 255, 255), 8, 0.7), bok // 2, int(bok * 0.42))
    wklej(p, ikona, bok // 2, int(bok * 0.42))
    tyt(ImageDraw.Draw(p), nazwa, bok / 2, bok * 0.85, bok * 0.13, maks=bok - 20)
    return p


# ============================================================ 32 bęben i napis trafienia
def beben():
    e = tlo_ekranu(110, 5)
    d = ImageDraw.Draw(e)
    # napis rzadkiego trafienia nad sceną
    pr = promienie(1100, 16, 6, (206, 150, 255), 150, 540)
    e.alpha_composite(pr, (960 - 550, 330 - 550))
    for gx, gy, gr_ in ((-420, -90, 22), (400, -130, 18), (-300, 120, 14), (330, 110, 20), (-520, 30, 12), (520, -10, 14), (-160, -190, 12), (150, 180, 12)):
        gwiazdka(e, 960 + gx, 330 + gy, gr_, (255, 255, 255) if gr_ % 4 else (255, 232, 150), 0.95)
    tyt(d, 'EPIC SPELL!', 960, 330, 140, barwa=(214, 160, 255))
    wklej(e, spell_ik('EnchanterZakPiorun', 150), 960 - 520, 330)
    wklej(e, spell_ik('EnchanterZakPiorun', 150).transpose(Image.FLIP_LEFT_RIGHT), 960 + 520, 330)
    # bęben u dołu
    bw, bh, bok = 1500, 300, 210
    bx, by = 960 - bw // 2, 700
    e.alpha_composite(zaokr(bw, bh, 44, (8, 14, 30, 120)).filter(ImageFilter.GaussianBlur(8)), (bx, by + 12))
    e.alpha_composite(karta_candy(bw, bh, 44), (bx, by))
    okn = Image.new('RGBA', (bw - 60, bh - 56), (0, 0, 0, 0))
    okn.alpha_composite(zaokr(bw - 60, bh - 56, 28, (26, 40, 92, 255)))
    tasma = [ZAK[3], ZAK[1], ZAK[8], ZAK[0], ZAK[7], ZAK[2], ZAK[5], ZAK[10], ZAK[4]]
    krok = bok + 18
    for i, (nazwa, plik, rz, _, _) in enumerate(tasma):
        cxp = (bw - 60) // 2 + (i - 4) * krok
        pl = plytka_bebna(nazwa, plik, rz, bok)
        if i != 4:
            pl.putalpha(pl.split()[3].point(lambda v: int(v * 0.86)))
        okn.alpha_composite(pl, (int(cxp - bok / 2), (bh - 56 - bok) // 2)) if -bok < cxp - bok / 2 < bw else None
    m = Image.new('L', okn.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, okn.width - 1, okn.height - 1), radius=28, fill=255)
    okn.putalpha(Image.composite(okn.split()[3], Image.new('L', okn.size, 0), m))
    e.alpha_composite(okn, (bx + 30, by + 28))
    e.alpha_composite(zaokr(bw - 60, bh - 56, 28, (0, 0, 0, 0), INK + (255,), 5), (bx + 30, by + 28))
    # ramka środka i wskaźniki
    e.alpha_composite(zaokr(bok + 28, bok + 28, 34, (0, 0, 0, 0), INK + (255,), 14), (960 - bok // 2 - 14, by + bh // 2 - bok // 2 - 14))
    e.alpha_composite(zaokr(bok + 20, bok + 20, 30, (0, 0, 0, 0), ZOLTY + (255,), 8), (960 - bok // 2 - 10, by + bh // 2 - bok // 2 - 10))
    for gora in (True, False):
        k = 3
        t = Image.new('RGBA', (70 * k, 56 * k), (0, 0, 0, 0))
        pts = [(6 * k, 6 * k), (64 * k, 6 * k), (35 * k, 50 * k)]
        ImageDraw.Draw(t).polygon(pts, fill=ZOLTY + (255,))
        ImageDraw.Draw(t).line(pts + [pts[0]], fill=INK + (255,), width=5 * k, joint='curve')
        t = t.resize((70, 56), Image.LANCZOS)
        if not gora:
            t = t.transpose(Image.FLIP_TOP_BOTTOM)
        wklej(e, t, 960, by + (4 if gora else bh - 4))
    zapisz(e, 'enchanter_beben')


def karta_wyniku(e, cx, y, rz, ikona_im, nazwa, podtytul, linie, nowy=False):
    d = ImageDraw.Draw(e)
    w, h = 620, 830
    x = cx - w // 2
    e.alpha_composite(zaokr(w, h, 44, (8, 14, 30, 120)).filter(ImageFilter.GaussianBlur(10)), (x, y + 14))
    k = karta_candy(w, h)
    pr = promienie(600, 14, 10, JASNY_RZ[rz], 170, 300)
    k.alpha_composite(pr, (w // 2 - 300, 214 - 300))
    k.alpha_composite(zaokr(w, h, 44, (0, 0, 0, 0), INK + (255,), 6))
    e.alpha_composite(k, (x, y))
    kafel(e, cx, y + 214, 320, rz, ikona_im, True)
    for gx, gy, gr_ in ((-200, -150, 16), (206, -120, 20), (-214, 60, 12), (196, 110, 14)):
        gwiazdka(e, cx + gx, y + 214 + gy, gr_)
    if nowy:
        zn = Image.new('RGBA', (170, 64), (0, 0, 0, 0))
        zn.alpha_composite(zaokr(170, 64, 32, (232, 62, 62, 255), INK + (255,), 4))
        tyt(ImageDraw.Draw(zn), 'NEW!', 85, 33, 34)
        wklej(e, zn.rotate(-12, resample=Image.BICUBIC, expand=True), cx + 146, y + 70)
    tyt(d, nazwa, cx, y + 418, 50, barwa=JASNY_RZ[rz], maks=w - 60)
    pigulka_rz(e, cx, y + 474, 340, 42, rz, podtytul, 21)
    ph = 190
    e.alpha_composite(zaokr(w - 80, ph, 24, BIALY, INK + (255,), 4), (x + 40, y + 512))
    if isinstance(linie, str):
        tresc(d, linie, cx, y + 512 + ph / 2, 28, kotw='mm', barwa=CIEMNY)
    else:
        rh = (ph - 20) / float(len(linie))
        for i, (oc, plik, skrot, wart) in enumerate(linie):
            ry = y + 522 + i * rh + rh / 2
            zeton(e, x + 86, ry, 22, oc)
            wklej(e, img('StatIkony/' + plik + '.png', 40), x + 142, ry)
            tyt(d, skrot, x + 174, ry + 1, 30, kotw='lm')
            tyt(d, '+%d' % wart, x + w - 70, ry + 1, 30, kotw='rm', barwa=(130, 232, 120))
    guzik(e, P_ZIEL, cx, y + h - 64, 280, 84, 'OK', 44)


# ============================================================ 33 karty wyniku
def karty():
    e = tlo_ekranu(130, 6)
    d = ImageDraw.Draw(e)
    karta_wyniku(e, 560, 110, 'epic', spell_ik('EnchanterZakPiorun', 230), 'THUNDER II', 'EPIC  -  TIER II', 'Magic strike on 22% of hits')
    karta_wyniku(e, 1360, 110, 'rare', img('IkonyPrzedmiotow/kot_mag_las_kostur.png', 240), 'STICK WAND', 'RARE  -  WEAPON',
                 [('C', 'Damage', 'DMG', 7), ('D', 'Intelligence', 'INT', 6), ('F', 'Strength', 'STR', 3)], nowy=True)
    tyt(d, 'ENCHANTER: SPELL RESULT', 560, 1000, 28)
    tyt(d, 'FORGE: ITEM DROP', 1360, 1000, 28)
    zapisz(e, 'karty_wyniku')


WSZ2 = {'enchanter': enchanter2, 'szanse': szanse, 'ksiega': ksiega, 'beben': beben, 'karty': karty}
for n in (KTORE2 or list(WSZ2)):
    WSZ2[n]()
