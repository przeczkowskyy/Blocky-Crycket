# walka_candy_makieta.py <arkusz> <okno_eq> <tlo> <repo> <out> [ktore...]
# Makiety Candy Sky (Paweł 9.12): UI walki Karola (ekran walki i części) oraz szuflada questów w HUD.
# Układ według dzisiejszej gry: swiat/test_walki2/zrodla/InterfejsWalki2.luau, src/client/QuestyClient.client.luau.
import sys, os, math, random
TU = os.path.dirname(os.path.abspath(__file__))
KTORE3 = sys.argv[6:]
sys.argv = sys.argv[:6]
_e = open(os.path.join(TU, 'ench_candy_makieta.py'), encoding='utf-8').read()
exec(_e[:_e.index('WSZ2 = {')])

REPO_RAP = os.path.join(repo, 'panel', 'dane', 'raporty')
KADR_WALKI = os.path.join(REPO_RAP, 'r-20261117-174747-d626', 'zrzut_3.jpg')
NAVY = (34, 52, 104)


def tlo_walki(rozmyj_calosc=0, przyciemnij=0):
    """Kadr walki z gry (las, Mag vs Leśny Troll) na 1920x1080; stare UI wymazane (inpaint OpenCV) — nowe leży w tym miejscu."""
    import cv2
    a = np.array(Image.open(KADR_WALKI).convert('RGB'))[:, :, ::-1].copy()
    m = np.zeros(a.shape[:2], 'uint8')
    for x0, y0, x1, y1 in ((22, 24, 556, 154), (592, 36, 694, 148), (724, 22, 1258, 154), (796, 142, 916, 192),
                           (26, 596, 416, 700), (894, 596, 994, 694), (996, 594, 1256, 698)):
        m[y0:y1, x0:x1] = 255
    a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
    t = Image.fromarray(a[:, :, ::-1]).resize((1920, 1080), Image.LANCZOS)
    if rozmyj_calosc:
        t = t.filter(ImageFilter.GaussianBlur(rozmyj_calosc))
    e = t.convert('RGBA')
    if przyciemnij:
        e = Image.alpha_composite(e, Image.new('RGBA', (1920, 1080), (8, 14, 30, przyciemnij)))
    return e


def jasniej(k, o):
    return tuple(max(0, min(255, c + o)) for c in k)


def pasek_hp(ob, x, y, w, h, ulamek, duch, kol, prawa=False, napis=''):
    """Pasek życia: granatowy tor, „duch” świeżo straconego życia (jasny), wypełnienie z połyskiem."""
    ob.alpha_composite(zaokr(w, h, h // 2, NAVY + (255,), INK + (255,), 5), (int(x), int(y)))
    iw, ih = w - 12, h - 12
    def kawal(u0, u1, barwa_g, barwa_d):
        if u1 <= u0:
            return
        fw = max(ih, int(iw * (u1 - u0)))
        g = gradient(fw, ih, barwa_g, barwa_d, ih // 2)
        px = x + 6 + (iw - int(iw * u1) if prawa else int(iw * u0))
        ob.alpha_composite(g, (int(px), int(y + 6)))
    kawal(0, duch, (255, 244, 196), (255, 214, 120))
    kawal(0, ulamek, jasniej(kol, 60), jasniej(kol, -30))
    fw = max(ih, int(iw * ulamek))
    ob.alpha_composite(zaokr(max(8, fw - ih), max(3, ih // 5), 3, (255, 255, 255, 120)),
                       (int(x + 6 + ih / 2 + (iw - fw if prawa else 0)), int(y + 9)))
    if napis:
        tyt(ImageDraw.Draw(ob), napis, x + w / 2, y + h / 2 + 1, int(h * 0.60))


def efekt(ob, cx, cy, bok, ikona_im, kol, tury=None, znaczek=None):
    """Ikona aktywnego efektu: cukierkowy kafelek w barwie efektu, licznik tur w rogu, stos/procent w pigułce."""
    ob.alpha_composite(gradient(bok, bok, jasniej(kol, 70), kol, int(bok * 0.28)), (int(cx - bok / 2), int(cy - bok / 2)))
    ob.alpha_composite(zaokr(bok, bok, int(bok * 0.28), (0, 0, 0, 0), INK + (255,), 4), (int(cx - bok / 2), int(cy - bok / 2)))
    ob.alpha_composite(zaokr(int(bok * 0.6), max(3, bok // 14), 2, (255, 255, 255, 110)), (int(cx - bok * 0.3), int(cy - bok / 2 + 6)))
    wklej(ob, ikona_im.resize((int(bok * 0.70), int(bok * 0.70)), Image.LANCZOS), cx, cy)
    d = ImageDraw.Draw(ob)
    if tury is not None:
        r = int(bok * 0.21)
        kolo(ob, cx + bok * 0.40, cy + bok * 0.40, r, NAVY, gr=3)
        tyt(d, str(tury), cx + bok * 0.40, cy + bok * 0.41, int(r * 1.3))
    if znaczek:
        fp = int(bok * 0.34)
        tw = int(d.textlength(znaczek, font=font('LuckiestGuy.ttf', fp))) + 22
        ph = int(bok * 0.42)
        ob.alpha_composite(zaokr(tw, ph, ph // 2, (255, 255, 255, 255), INK + (255,), 3), (int(cx - tw / 2), int(cy - bok / 2 - ph * 0.75)))
        tresc(d, znaczek, cx, cy - bok / 2 - ph * 0.75 + ph / 2, fp, kotw='mm', barwa=(30, 44, 90), war='Bold')


def zak(plik):
    return Image.open(os.path.join(AP, 'Kuznia', plik + '.png')).convert('RGBA')


def stat_ik(plik):
    return Image.open(os.path.join(AP, 'StatIkony', plik + '.png')).convert('RGBA')


def gwiazdki_im(bok=120):
    im = Image.new('RGBA', (bok, bok), (0, 0, 0, 0))
    for (x, y, r) in ((0.5, 0.38, 0.26), (0.24, 0.68, 0.17), (0.76, 0.70, 0.17)):
        gwiazdka(im, x * bok, y * bok, r * bok + 4, INK)
        gwiazdka(im, x * bok, y * bok, r * bok, (255, 224, 74))
    return im


EFEKTY = {   # nazwa: (ikona, barwa)
    'POISON': (lambda: zak('EnchanterZakTrucizna'), (88, 190, 70)),
    'BURN': (lambda: zak('EnchanterZakOgien'), (255, 128, 40)),
    'BLEED': (lambda: zak('EnchanterZakKrew'), (226, 56, 74)),
    'SLOW': (lambda: zak('EnchanterZakLod'), (90, 190, 250)),
    'STUN': (lambda: gwiazdki_im(), (150, 120, 240)),
    'BARRIER': (lambda: stat_ik('Block'), (80, 150, 240)),
    'STONE SKIN': (lambda: stat_ik('Armor'), (150, 160, 176)),
    'FOCUS': (lambda: zak('EnchanterZakKrytyk'), (255, 196, 46)),
    'ARMOR BREAK': (lambda: zak('EnchanterZakPrzebicie'), (196, 110, 70)),
}


def ef(ob, cx, cy, bok, nazwa, tury=None, znaczek=None):
    f, kol = EFEKTY[nazwa]
    efekt(ob, cx, cy, bok, f(), kol, tury, znaczek)


def portret(plik, bok):
    return w_ramce(Image.open(plik).convert('RGBA'), bok)


def karta_walczacego(ob, prawa, nazwa, lv, hp, hp_max, duch, port_plik, ranga=None, efekty=()):
    d = ImageDraw.Draw(ob)
    W, H, Y = 720, 132, 26
    x = 1920 - 34 - W if prawa else 34
    ob.alpha_composite(karta_candy(W, H, 40), (x, Y))
    pb = 168
    px = x + W - pb / 2 + 6 if prawa else x + pb / 2 - 6
    wklej(ob, portret(port_plik, pb), px, Y + H / 2 + 8)
    tx = x + W - pb - 18 if prawa else x + pb + 18
    tyt(d, nazwa, tx, Y + 36, 36, kotw='rm' if prawa else 'lm', maks=360)
    tw = d.textlength(nazwa, font=font('LuckiestGuy.ttf', 36))
    lx = tx - min(tw, 360) - 16 - 108 if prawa else tx + min(tw, 360) + 16
    ob.alpha_composite(zaokr(108, 42, 21, (255, 214, 70, 255), INK + (255,), 4), (int(lx), Y + 15))
    tyt(d, 'LV %d' % lv, lx + 54, Y + 37, 25)
    if ranga:
        rx = lx - 132 if prawa else lx + 120
        kol = (158, 92, 226) if ranga == 'BOSS' else (79, 170, 255)
        ob.alpha_composite(zaokr(120, 42, 21, kol + (255,), INK + (255,), 4), (int(rx), Y + 15))
        tyt(d, ranga, rx + 60, Y + 37, 24)
    bw = W - pb - 40
    bx = x + 22 if prawa else x + pb + 18
    kol = (232, 70, 86) if prawa else (86, 206, 92)
    pasek_hp(ob, bx, Y + 66, bw, 50, hp / float(hp_max), duch, kol, prawa, '%d / %d' % (hp, hp_max))
    for i, (n, t, z) in enumerate(efekty):
        ex = (x + W - pb - 40 - i * 96) if prawa else (x + pb + 40 + i * 96)
        ef(ob, ex, Y + H + 52, 76, n, t, z)


def vs(ob, cx, cy, tura):
    b = 150
    im = Image.new('RGBA', (b * 3, b * 3), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    c = b * 1.5
    r = b * 1.25
    pts = [(c, c - r), (c + r, c), (c, c + r), (c - r, c)]
    dd.polygon(pts, fill=(255, 112, 70, 255))
    r2 = r * 0.80
    dd.polygon([(c, c - r2), (c + r2, c), (c, c + r2 * 0.2), (c - r2, c)], fill=(255, 168, 96, 255))
    dd.line(pts + [pts[0]], fill=INK + (255,), width=int(b * 0.13), joint='curve')
    im = im.resize((b, b), Image.LANCZOS)
    wklej(ob, poswiata_im(im, (255, 210, 120), 14, 0.8), cx, cy)
    wklej(ob, im, cx, cy)
    tyt(ImageDraw.Draw(ob), 'VS', cx, cy + 3, 56)
    ob.alpha_composite(zaokr(150, 44, 22, NAVY + (255,), INK + (255,), 4), (int(cx - 75), int(cy + 70)))
    tyt(ImageDraw.Draw(ob), 'TURN %d' % tura, cx, cy + 93, 25)


def wstega(ob, cx, cy, w, h, kol, napis, px, ikona=None):
    """Wstęga z wcięciami na końcach (nazwa umiejętności, banery)."""
    d = ImageDraw.Draw(ob)
    ciem = jasniej(kol, -70)
    for s in (-1, 1):
        x0 = cx + s * (w / 2 - h * 0.15)
        x1 = cx + s * (w / 2 + h * 0.55)
        pts = [(x0, cy - h * 0.30), (x1, cy - h * 0.30), (x1 - s * h * 0.28, cy + h * 0.10), (x1, cy + h * 0.50), (x0, cy + h * 0.50)]
        d.polygon(pts, fill=ciem + (255,))
        d.line(pts + [pts[0]], fill=INK + (255,), width=5)
    ob.alpha_composite(gradient(int(w), int(h), jasniej(kol, 60), kol, int(h * 0.3)), (int(cx - w / 2), int(cy - h / 2)))
    ob.alpha_composite(zaokr(int(w), int(h), int(h * 0.3), (0, 0, 0, 0), INK + (255,), 6), (int(cx - w / 2), int(cy - h / 2)))
    ob.alpha_composite(zaokr(int(w - h * 0.6), max(4, int(h * 0.09)), 3, (255, 255, 255, 130)), (int(cx - w / 2 + h * 0.3), int(cy - h / 2 + 8)))
    if ikona is not None:
        ib = int(h * 0.86)
        wklej(ob, ikona.resize((ib, ib), Image.LANCZOS), cx - w / 2 + h * 0.62, cy)
        tyt(d, napis, cx + h * 0.30, cy + 2, px, maks=w - h * 1.3)
    else:
        tyt(d, napis, cx, cy + 2, px, maks=w - 40)


def wybuch(sz, wy, kol, napis, px, ogon=None, ziarno=1):
    """Komiksowy dymek-wybuch (POW!, CRIT!…) w barwie zdarzenia, z ogonkiem do postaci."""
    k = 3
    W, H = int(sz * 1.5), int(wy * 1.5)
    im = Image.new('RGBA', (W * k, H * k), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    cx, cy = W * k / 2, H * k / 2
    rnd = random.Random(ziarno)
    pts = []
    n = 13
    for i in range(2 * n):
        a = math.radians(i * 180.0 / n - 90)
        f = 1.0 if i % 2 == 0 else 0.74 + rnd.uniform(-0.03, 0.04)
        f *= 1.0 + (rnd.uniform(-0.06, 0.05) if i % 2 == 0 else 0)
        pts.append((cx + math.cos(a) * sz * k / 2 * f, cy + math.sin(a) * wy * k / 2 * f))
    if ogon:
        ox, oy = ogon
        a = math.atan2(oy, ox)
        b0 = (cx + math.cos(a - 0.30) * sz * k * 0.30, cy + math.sin(a - 0.30) * wy * k * 0.30)
        b1 = (cx + math.cos(a + 0.30) * sz * k * 0.30, cy + math.sin(a + 0.30) * wy * k * 0.30)
        tip = (cx + ox * k, cy + oy * k)
        dd.polygon([b0, tip, b1], fill=INK + (255,))
        dd.polygon([b0, ((b0[0] + tip[0] * 2) / 3 * 0.97 + cx * 0.03, (b0[1] + tip[1] * 2) / 3), b1], fill=kol + (255,))
    dd.polygon(pts, fill=INK + (255,))
    wew = [(cx + (x - cx) * 0.86, cy + (y - cy) * 0.86) for x, y in pts]
    dd.polygon(wew, fill=kol + (255,))
    bl = [(cx + (x - cx) * 0.62 - sz * k * 0.05, cy + (y - cy) * 0.50 - wy * k * 0.10) for x, y in pts]
    dd.polygon(bl, fill=jasniej(kol, 55) + (255,))
    im = im.resize((W, H), Image.LANCZOS)
    tyt(ImageDraw.Draw(im), napis, W / 2, H / 2 + 2, px, maks=sz * 0.82)
    return im


DYMKI = [('POW!', (232, 60, 64)), ('CRIT!', (255, 150, 30)), ('MISS!', (70, 160, 250)), ('DODGE!', (70, 160, 250)),
         ('BLOCK!', (150, 162, 180)), ('REVIVE!', (63, 174, 79))]


def liczba(ob, cx, cy, napis, px, barwa, obrys=0.10):
    tyt(ImageDraw.Draw(ob), napis, cx, cy, px, barwa=barwa, obrys=obrys)


def glosnik(ob, cx, cy, r):
    kolo(ob, cx, cy, r, (64, 150, 232), gr=5)
    d = ImageDraw.Draw(ob)
    s = r * 0.42
    pts = [(cx - s * 1.1, cy - s * 0.45), (cx - s * 0.4, cy - s * 0.45), (cx + s * 0.35, cy - s * 1.05), (cx + s * 0.35, cy + s * 1.05),
           (cx - s * 0.4, cy + s * 0.45), (cx - s * 1.1, cy + s * 0.45)]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=INK + (255,))
    for i, rr in enumerate((0.75, 1.15)):
        d.arc((cx + s * 0.2 - s * rr, cy - s * rr, cx + s * 0.2 + s * rr, cy + s * rr), -45, 45, fill=(255, 214, 70, 255), width=max(4, int(r * 0.11)))


def przyciski_tempa(ob, x, cy, aktywny=1, w=146, krok=158):
    for i, t in enumerate((1, 2, 4)):
        guzik(ob, P_ZOLTA if t == aktywny else P_NIEB, x + i * krok, cy, w, 96, 'x%d' % t, 40)


# ============================================================ 36 ekran walki
def walka():
    e = tlo_walki()
    d = ImageDraw.Draw(e)
    karta_walczacego(e, False, 'HUMAN MAGE', 9, 781, 781, 1.0, os.path.join(AP, 'RacePortraits', 'PortraitHuman_v2.png'),
                     efekty=(('FOCUS', 2, None), ('STONE SKIN', 3, '-42%')))
    karta_walczacego(e, True, 'FOREST TROLL', 9, 612, 919, 0.79, os.path.join(AP, 'PortretyPotworow', 'lesny_troll.png'), 'RARE',
                     efekty=(('POISON', 3, 'x3'), ('BURN', 2, None)))
    vs(e, 960, 100, 3)
    wstega(e, 960, 268, 460, 78, (150, 92, 236), 'FIREBALL', 36, Image.open(os.path.join(AP, 'SkilleUI', 'SkillFireball.png')).convert('RGBA'))
    # zapowiedź pasywki (karteczka pod efektami gracza)
    e.alpha_composite(karta_candy(430, 92, 26), (44, 296))
    kolo(e, 92, 342, 30, (123, 77, 255), gr=4)
    wklej(e, ik('gwiazda', 40), 92, 342)
    tyt(d, 'PASSIVE: MANA FLOW', 136, 326, 25, kotw='lm', maks=320)
    tresc(d, 'Faster mana charge', 138, 362, 21, barwa=CIEMNY)
    # zdarzenia nad postaciami
    wklej(e, wybuch(250, 160, (255, 150, 30), 'CRIT!', 50, ogon=(-60, 95), ziarno=3), 1230, 330)
    liczba(e, 1190, 470, '-187', 82, (255, 208, 60))
    tyt(d, 'POISON x3', 1250, 560, 34, barwa=(150, 240, 110))
    # dół
    przyciski_tempa(e, 112, 990, 1)
    glosnik(e, 1470, 990, 50)
    guzik(e, P_ZOLTA, 1712, 990, 340, 104, 'SKIP  >>', 44)
    tresc(d, 'Mockup on a real battle frame (forest arena). Same parts as today, Candy Sky skin. Nothing changed in the game.',
          960, 1062, 20, kotw='mm', barwa=(255, 255, 255))
    zapisz(e, 'walka')


# ============================================================ 37 części UI walki
def kafel_nagrody(ob, cx, cy, bok, ikona_im, napis, pusty=False):
    ob.alpha_composite(gradient(bok, bok, (255, 255, 255) if not pusty else (226, 232, 240), (214, 234, 250) if not pusty else (196, 204, 216), 26),
                       (int(cx - bok / 2), int(cy - bok / 2)))
    ob.alpha_composite(zaokr(bok, bok, 26, (0, 0, 0, 0), INK + (255,), 5), (int(cx - bok / 2), int(cy - bok / 2)))
    if pusty:
        wklej(ob, sylwetka(ikona_im, (176, 186, 202)), cx, cy - 12)
        tyt(ImageDraw.Draw(ob), '0', cx, cy + bok * 0.33, int(bok * 0.24), barwa=(214, 220, 230))
        return
    wklej(ob, ikona_im, cx, cy - 12)
    tyt(ImageDraw.Draw(ob), napis, cx, cy + bok * 0.33, int(bok * 0.24))


def karta_wyniku_walki(ob, cx, y, wygrana=True):
    W, H = 840, 600
    x = cx - W / 2
    ob.alpha_composite(karta_candy(W, H, 46), (int(x), int(y)))
    d = ImageDraw.Draw(ob)
    wklej(ob, promienie(700, 16, 4, (255, 226, 120), 120, 330), cx, y + 10)
    wstega(ob, cx, y + 12, 520, 112, (255, 190, 40) if wygrana else (120, 136, 170), 'VICTORY!' if wygrana else 'DEFEAT', 66)
    tresc(d, 'FOREST TROLL (LV 9) DEFEATED IN 13 TURNS', cx, y + 116, 26, kotw='mm', barwa=CIEMNY, war='Bold')
    tyt(d, 'REWARDS', cx, y + 170, 38, barwa=(255, 214, 80))
    bok = 150
    nag = [(img('Fish.png', 92), '+43', False), (img('Gem.png', 84), '', True), (img('WalkaUI/WalkaIkonaEXP.png', 92), '+27', False),
           (img('Kuznia/KuzniaSklMechTrolla.png', 92), '+1', False)]
    for i, (im, t, p) in enumerate(nag):
        kafel_nagrody(ob, cx - 1.5 * 178 + i * 178, y + 300, bok, im, t, p)
    for i, t in enumerate(('FISH', 'DIAMONDS', 'EXP', 'TROLL MOSS')):
        tresc(d, t, cx - 1.5 * 178 + i * 178, y + 398, 19, kotw='mm', barwa=NIEB_TXT, war='Bold')
    guzik(ob, P_ZOLTA, cx - 160, y + 496, 280, 96, 'NEXT', 42)
    guzik(ob, P_CZERW, cx + 160, y + 496, 280, 96, 'CLOSE', 42)


def komponenty():
    e = tlo_walki(6, 120)
    d = ImageDraw.Draw(e)
    guzik(e, P_ZOLTA, 960, 58, 560, 84, 'BATTLE UI - PARTS', 38)
    # lewa: karta wyniku
    karta_wyniku_walki(e, 470, 190)
    tresc(d, 'Result: Fish, Diamonds, EXP always (0 = grey), monster part (D-235)',
          470, 818, 19, kotw='mm', barwa=(255, 255, 255))
    guzik(e, P_SZARA, 260, 900, 260, 90, 'WAIT 3', 38)
    tresc(d, 'NEXT locked (rest after a fight)', 260, 965, 19, kotw='mm', barwa=(255, 255, 255))
    wstega(e, 640, 900, 300, 88, (120, 136, 170), 'DEFEAT', 50)
    tresc(d, 'Defeat banner', 640, 965, 19, kotw='mm', barwa=(255, 255, 255))
    # prawa
    xr0, xr1 = 960, 1890
    cxr = (xr0 + xr1) / 2
    wklej(e, promienie(520, 14, 0, (255, 220, 110), 140, 250), 1180, 200)
    wstega(e, 1180, 200, 380, 120, (255, 150, 30), 'FIGHT!', 78)
    tresc(d, 'Start banner', 1180, 285, 19, kotw='mm', barwa=(255, 255, 255))
    wstega(e, 1650, 200, 330, 84, (150, 92, 236), 'FIREBALL', 34, Image.open(os.path.join(AP, 'SkilleUI', 'SkillFireball.png')).convert('RGBA'))
    tresc(d, 'Skill ribbon', 1650, 285, 19, kotw='mm', barwa=(255, 255, 255))
    for i, (n, k) in enumerate(DYMKI):
        cx = xr0 + 78 + i * 155
        wklej(e, wybuch(150, 108, k, n, 31 if len(n) < 6 else 27, ogon=(0, 70), ziarno=i + 7), cx, 400)
    tresc(d, 'Event bubbles over the fighters (same set as today: hit, crit, miss, dodge, block, revive)', cxr, 492, 19, kotw='mm', barwa=(255, 255, 255))
    for i, (t, px, b) in enumerate((('-25', 62, (255, 255, 255)), ('-187', 80, (255, 208, 60)), ('+40', 62, (120, 236, 110)),
                                    ('POISON x3', 36, (150, 240, 110)), ('STONE SKIN -42%', 32, (206, 214, 228)))):
        liczba(e, xr0 + [70, 220, 360, 520, 760][i], 570, t, px, b)
    tresc(d, 'Numbers: hit, crit (bigger, gold), heal, effect texts', cxr, 630, 19, kotw='mm', barwa=(255, 255, 255))
    for i, (n, t, z) in enumerate((('POISON', 3, 'x3'), ('BURN', 2, None), ('BLEED', 2, None), ('SLOW', 1, None), ('STUN', 1, None),
                                   ('BARRIER', 2, None), ('STONE SKIN', 3, '-42%'), ('FOCUS', 2, None), ('ARMOR BREAK', 2, None))):
        cx = xr0 + 56 + i * 102
        ef(e, cx, 718, 80, n, t, z)
        tresc(d, n, cx, 780, 13, kotw='mm', barwa=(255, 255, 255), war='Bold')
    tresc(d, 'Effect icons: turns left in the corner, stacks or shield % in the white pill', cxr, 812, 19, kotw='mm', barwa=(255, 255, 255))
    przyciski_tempa(e, xr0 + 62, 912, 2, 124, 136)
    glosnik(e, xr0 + 446, 912, 46)
    guzik(e, P_ZOLTA, xr0 + 640, 912, 250, 96, 'SKIP  >>', 36)
    for i, t in enumerate(('FIRST', 'ENCOUNTER', 'NO SKIP')):
        tyt(d, t, xr1 - 92, 878 + i * 34, 24, barwa=(255, 214, 80))
    tresc(d, 'Speed x1 / x2 / x4, sound, SKIP (or the first-encounter note instead)', cxr, 990, 19, kotw='mm', barwa=(255, 255, 255))
    zapisz(e, 'walka_komponenty')


# ============================================================ 38 szuflada questów
SZ_Q = [('FOREST PATROL', 'Win fights in the forest', 2, 5, '+200', 'Fish.png', False),
        ('EGG HUNTER', 'Hatch eggs', 3, 3, '+300', 'Fish.png', True),
        ('FISH MARKET', 'Earn fish', 210, 500, '+3', 'Gem.png', False)]


def szuflada_panel(ob, x, y, w, questy, puste=False):
    d = ImageDraw.Draw(ob)
    rh, gap = 132, 12
    h = 96 + (len(questy) * (rh + gap) if not puste else 150) + 14
    ob.alpha_composite(karta_candy(w, h, 36), (int(x), int(y)))
    wklej(ob, img('OknoQuestow/QuestIkonaDzienne.png', 64), x + 54, y + 50)
    tyt(d, 'QUESTS', x + 96, y + 50, 40, kotw='lm')
    if not puste:
        gotowe = sum(1 for q in questy if q[6])
        ob.alpha_composite(zaokr(176, 46, 23, (255, 214, 70, 255), INK + (255,), 4), (int(x + w - 196), int(y + 27)))
        tyt(d, '%d READY' % gotowe, x + w - 108, y + 51, 24, maks=150)
    yy = y + 96
    if puste:
        ob.alpha_composite(zaokr(w - 36, 140, 26, BIALY, BRZEG, 3), (int(x + 18), int(yy)))
        tyt(d, 'NO QUESTS YET', x + w / 2, yy + 46, 32)
        tresc(d, 'Pick up to 3 at the quest board', x + w / 2, yy + 96, 22, kotw='mm', barwa=CIEMNY, war='Bold')
        return h
    for n, opis, p, cel, nag, wal, got in questy:
        ob.alpha_composite(zaokr(w - 36, rh, 26, BIALY if not got else (236, 252, 226, 255), (120, 200, 96, 255) if got else BRZEG, 4 if got else 3),
                           (int(x + 18), int(yy)))
        tyt(d, n, x + 40, yy + 30, 28, kotw='lm', maks=w - 200)
        tresc(d, opis, x + 42, yy + 62, 19, barwa=CIEMNY)
        pasek(ob, x + 40, yy + rh - 44, w - 230, 30, min(1.0, p / float(cel)), (98, 208, 86) if not got else (255, 200, 46))
        tyt(d, '%d / %d' % (p, cel), x + 40 + (w - 230) / 2, yy + rh - 29, 20)
        rx = x + w - 110
        tyt(d, nag, rx - 4, yy + rh - 29, 30, kotw='rm', barwa=(255, 212, 80))
        wklej(ob, img(wal, 44), rx + 24, yy + rh - 29)
        if got:
            kolo(ob, x + w - 58, yy + 36, 26, (74, 184, 78), gr=4)
            wklej(ob, ik('ptaszek', 32), x + w - 58, yy + 36)
        yy += rh + gap
    return h


def zakladka(ob, x, cy, strzalka='>', znaczek=None):
    wklej(ob, pigulka(P_NIEB, 84, 96).rotate(0), x + 42, cy)
    tyt(ImageDraw.Draw(ob), strzalka, x + 42, cy + 2, 54, barwa=(255, 214, 70))
    if znaczek:
        kolo(ob, x + 76, cy - 42, 20, (232, 78, 70), gr=3)
        tyt(ImageDraw.Draw(ob), znaczek, x + 76, cy - 41, 22)


def szuflada():
    e = Image.open(os.path.join(repo, 'assets', 'makiety', 'candy-sky', '01_hud.jpg')).convert('RGBA').resize((1920, 1080), Image.LANCZOS)
    d = ImageDraw.Draw(e)
    # zakryj zamkniętą zakładkę z makiety 01 (prawa krawędź) rozmytym tłem
    kaw = e.crop((1820, 430, 1920, 560)).filter(ImageFilter.GaussianBlur(18))
    e.paste(kaw, (1820, 430))
    w = 520
    x = 1920 - w - 24
    h = szuflada_panel(e, x, 250, w, SZ_Q)
    zakladka(e, x - 70, 250 + h / 2, '>')
    # wstawki: zamknięta i pusta
    e.alpha_composite(zaokr(900, 312, 30, (10, 20, 46, 170)), (380, 676))
    tyt(d, 'CLOSED', 520, 708, 28, barwa=(255, 214, 80))
    zakladka(e, 478, 820, '<', '1')
    tresc(d, 'Tab on the right edge,', 520, 912, 19, kotw='mm', barwa=(255, 255, 255))
    tresc(d, 'red dot = quest ready', 520, 938, 19, kotw='mm', barwa=(255, 255, 255))
    tyt(d, 'EMPTY', 980, 708, 28, barwa=(255, 214, 80))
    szuflada_panel(e, 720, 728, 520, [], puste=True)
    e.alpha_composite(zaokr(1040, 44, 22, (10, 20, 46, 190)), (440, 206))
    tresc(d, 'Mockup on the Candy Sky HUD (01): tracked quests (up to 3). Nothing changed in the game.',
          960, 228, 20, kotw='mm', barwa=(255, 255, 255))
    zapisz(e, 'szuflada_questow')


WSZ3 = {'walka': walka, 'komponenty': komponenty, 'szuflada': szuflada}
for nazwa in (KTORE3 or list(WSZ3)):
    WSZ3[nazwa]()
