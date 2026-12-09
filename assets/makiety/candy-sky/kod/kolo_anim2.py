# kolo_anim2.py <arkusz_drzewka.png> <okno_eq.png> <tlo> <repo> <out>
# Koło ocen w Candy Sky, wersja 2 (Paweł 9.12: ładniejsza grafika i animacja — strzałka uderza w pasek, zmienia kierunek,
# pasek się przewraca i zmienia kolor, litera też się przewraca). Zasady: D-247. Klatki PNG w <out>/kolo2_klatki.
import sys, os, math, random
TU = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:6]
_s = open(os.path.join(TU, 'okna2_candy_makieta.py'), encoding='utf-8').read()
exec(_s[:_s.index('WSZYSTKIE = {')])

FPS = 30
KLATKI_DIR = os.path.join(out, 'kolo2_klatki')
os.makedirs(KLATKI_DIR, exist_ok=True)
for _f in os.listdir(KLATKI_DIR):
    os.remove(os.path.join(KLATKI_DIR, _f))

TOR = OCENY[:OCENY.index(CEL) + 1]                 # F D C B A
WART = {'F': 5, 'D': 6, 'C': 7, 'B': 9, 'A': 10}
KW, KH, CXK, CYW = 880, 940, 440, 474
RO, RT, RC, SS = 226, 198, 140, 2
WW = (RO + 70) * 2                                 # bok warstwy koła
GRANAT_TOR, WNETRZE = (34, 52, 104), (18, 30, 70)
random.seed(11)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ease_out(t):
    return 1 - (1 - t) ** 3


def ease_back(t):                                  # wyskok ponad 1 i powrót
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


# ------------------------------------------------------------ stałe tło kadru: rozmyte okno + karta
ekr = ulepszanie()
ekr = Image.alpha_composite(ekr.filter(ImageFilter.GaussianBlur(3)), Image.new('RGBA', (1920, 1080), (10, 22, 48, 150)))
TLO = ekr.crop((520, 70, 1400, 1010))


def promienie(bok, n, obrot, barwa, alfa, r_max):
    im = Image.new('RGBA', (bok, bok), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = bok / 2.0
    for i in range(n):
        a0 = obrot + i * 360.0 / n
        d.pieslice((c - r_max, c - r_max, c + r_max, c + r_max), a0, a0 + 180.0 / n, fill=barwa + (alfa,))
    yy, xx = np.mgrid[0:bok, 0:bok]
    f = np.clip(1 - (np.hypot(xx - c, yy - c) / r_max) ** 2.2, 0, 1)
    a = np.array(im)
    a[..., 3] = (a[..., 3] * f).astype('uint8')
    return Image.fromarray(a, 'RGBA')


def karta_tlo():
    w, h = 840, 900
    g = np.zeros((h, w, 4), 'uint8')
    t = np.linspace(0, 1, h)[:, None]
    for i, (a, b) in enumerate(zip((196, 230, 253), (136, 194, 240))):
        g[..., i] = (a + (b - a) * t).astype('uint8')
    g[..., 3] = 255
    im = Image.fromarray(g, 'RGBA')
    m = Image.new('L', (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=88, fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    k = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    k.paste(im, (0, 0), m)
    pr = promienie(840, 14, 8, (255, 255, 255), 46, 420)
    wa = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    wa.alpha_composite(pr, (0, CYW - 20 - 420))
    wa.putalpha(Image.composite(wa.split()[3], Image.new('L', (w, h), 0), m))
    k.alpha_composite(wa)
    k.alpha_composite(zaokr(w - 24, h - 24, 34, (0, 0, 0, 0), (255, 255, 255, 120), 3), (12, 12))
    k.alpha_composite(zaokr(w, h, 44, (0, 0, 0, 0), INK + (255,), 6))
    return k, m


KARTA_IM, KARTA_MASKA = karta_tlo()
BAZA = TLO.copy()
BAZA.alpha_composite(zaokr(840, 900, 44, (8, 14, 30, 110)).filter(ImageFilter.GaussianBlur(8)), (20, 30))
BAZA.alpha_composite(KARTA_IM, (20, 20))
guzik(BAZA, P_ZOLTA, CXK, 82, 480, 80, '', 10)
wklej(BAZA, img('StatIkony/Intelligence.png', 54), CXK - 172, 80)
tyt(ImageDraw.Draw(BAZA), 'UPGRADING INT', CXK + 26, 81, 38)
for _i, (_t, _kol) in enumerate((('HIT = GRADE UP', ZIEL), ('MISS = ROLL ENDS, ITEM SAFE', (64, 150, 232)))):
    _bx = CXK - 202 + _i * 404
    BAZA.alpha_composite(zaokr(384, 52, 26, _kol + (255,), INK + (255,), 4), (_bx - 192, 848))
    BAZA.alpha_composite(zaokr(340, 6, 3, (255, 255, 255, 90)), (_bx - 170, 856))
    tyt(ImageDraw.Draw(BAZA), _t, _bx, 875, 22, maks=350)


# ------------------------------------------------------------ części koła
def zeton_im(r, oc):
    im = Image.new('RGBA', (2 * r + 12, 2 * r + 12), (0, 0, 0, 0))
    zeton(im, r + 6, r + 6, r, oc)
    return im


def pierscien(kol, szansa, blysk=0.0, pelny=False):
    """Tarcza toru z paskiem trafienia (od godziny 12 zgodnie z zegarem). Zwraca obraz 2*RT."""
    k = SS
    S = 2 * RT * k
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, S - 1, S - 1), fill=GRANAT_TOR + (255,), outline=INK + (255,), width=4 * k)
    kb = mix(kol, (255, 255, 255), blysk)
    gr = 46 * k

    def bb(wciecie):
        return (wciecie * k, wciecie * k, S - 1 - wciecie * k, S - 1 - wciecie * k)
    a0, a1 = (-90, 270) if pelny else (-90, -90 + 360 * szansa)
    if not pelny:
        for i in range(24):                                      # kropki na pustej części toru
            ang = -90 + i * 15
            if (ang + 90) % 360 > 360 * szansa + 6 and (ang + 90) % 360 < 354:
                ar = math.radians(ang)
                rr = (RT - 27) * k
                d.ellipse((S / 2 + rr * math.cos(ar) - 4 * k, S / 2 + rr * math.sin(ar) - 4 * k, S / 2 + rr * math.cos(ar) + 4 * k, S / 2 + rr * math.sin(ar) + 4 * k), fill=(70, 94, 158, 255))
    d.arc(bb(4), a0, a1, fill=kb + (255,), width=gr)
    d.arc(bb(9), a0 + (0 if pelny else 2), a1 - (0 if pelny else 2), fill=mix(kb, (255, 255, 255), 0.42) + (255,), width=7 * k)
    d.arc(bb(4 + 46 - 10), a0, a1, fill=mix(kb, (0, 0, 0), 0.20) + (255,), width=10 * k)
    if not pelny:
        for a_ in (a0, a1):
            ar = math.radians(a_)
            d.line((S / 2 + (RT - 52) * k * math.cos(ar), S / 2 + (RT - 52) * k * math.sin(ar), S / 2 + (RT - 3) * k * math.cos(ar), S / 2 + (RT - 3) * k * math.sin(ar)), fill=INK + (255,), width=5 * k)
    d.ellipse(bb(50), outline=INK + (255,), width=4 * k)
    return im


def obudowa(nr, szybko=False):
    """Złota obręcz z lampkami i ciemne wnętrze; pierścień toru wklejany osobno (bo się przewraca)."""
    k = SS
    S = WW * k
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2.0

    def okr(r, **kw):
        d.ellipse((c - r * k, c - r * k, c + r * k, c + r * k), **kw)

    def luk(r, a0, a1, fill, gr):
        d.arc((c - r * k, c - r * k, c + r * k, c + r * k), a0, a1, fill=fill, width=gr * k)
    okr(RO + 7, fill=INK + (255,))
    okr(RO, fill=(255, 190, 40, 255))
    luk(RO - 3, 195, 325, (255, 234, 150, 255), 7)
    luk(RO - 3, 15, 145, (224, 146, 18, 255), 7)
    okr(RT + 10, fill=INK + (255,))
    okr(RT + 5, fill=WNETRZE + (255,))
    rb = (RO + RT + 10) / 2.0
    for i in range(16):
        ar = math.radians(i * 22.5 + 11.25)
        swieci = (i + nr // (2 if szybko else 5)) % 2 == 0
        x, y = c + rb * k * math.cos(ar), c + rb * k * math.sin(ar)
        if swieci:
            d.ellipse((x - 11 * k, y - 11 * k, x + 11 * k, y + 11 * k), fill=(255, 255, 220, 90))
        d.ellipse((x - 6.5 * k, y - 6.5 * k, x + 6.5 * k, y + 6.5 * k), fill=(255, 255, 236, 255) if swieci else (214, 132, 22, 255), outline=INK + (255,), width=2 * k)
    return im


def srodek_plyta(d, c, k):
    def okr(r, **kw):
        d.ellipse((c - r * k, c - r * k, c + r * k, c + r * k), **kw)
    okr(RC + 9, fill=INK + (255,))
    okr(RC + 4, fill=(255, 255, 255, 255))
    okr(RC - 5, fill=(214, 236, 252, 255))
    okr(RC - 16, outline=(168, 206, 238, 255), width=3 * k)


def strzalka(kat, wbicie=0.0, alfa=1.0):
    k = SS
    S = WW * k
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2.0
    a = math.radians(-90 + kat)
    nx, ny = math.cos(a), math.sin(a)
    tx, ty = -ny, nx
    r_tip, r_base, hw = (RT - 20 - wbicie) * k, (RO + 26 - wbicie) * k, 21 * k
    tip = (c + nx * r_tip, c + ny * r_tip)
    b1 = (c + nx * r_base + tx * hw, c + ny * r_base + ty * hw)
    b2 = (c + nx * r_base - tx * hw, c + ny * r_base - ty * hw)
    hc = (c + nx * (r_base + 7 * k), c + ny * (r_base + 7 * k))
    hr = 24 * k
    d.ellipse((hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr), fill=(255, 206, 50, 255), outline=INK + (255,), width=5 * k)
    d.polygon([tip, b1, b2], fill=(255, 206, 50, 255))
    d.line([b1, tip, b2], fill=INK + (255,), width=5 * k, joint='curve')
    d.ellipse((hc[0] - 10 * k - tx * 6 * k, hc[1] - 10 * k - ty * 6 * k, hc[0] + 2 * k - tx * 6 * k, hc[1] + 2 * k - ty * 6 * k), fill=(255, 246, 190, 255))
    d.ellipse((hc[0] - 7 * k, hc[1] - 7 * k, hc[0] + 7 * k, hc[1] + 7 * k), fill=(232, 78, 70, 255), outline=INK + (255,), width=3 * k)
    im = im.resize((WW, WW), Image.LANCZOS)
    if alfa < 1:
        im.putalpha(im.split()[3].point(lambda v: int(v * alfa)))
    return im


_poswiaty = {}


def poswiata(kol, moc=1.0):
    kl = (kol, round(moc, 1))
    if kl not in _poswiaty:
        S = WW + 160
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse((S / 2 - RO - 22, S / 2 - RO - 22, S / 2 + RO + 22, S / 2 + RO + 22), fill=kol + (int(min(255, 150 * moc)),))
        _poswiaty[kl] = im.filter(ImageFilter.GaussianBlur(30))
    return _poswiaty[kl]


def gwiazdka(e, x, y, r, barwa, alfa):
    if r < 1.5 or alfa <= 0.02:
        return
    k = 3
    im = Image.new('RGBA', (int(2 * r * k) + 2, int(2 * r * k) + 2), (0, 0, 0, 0))
    c = r * k
    pts = []
    for i in range(8):
        a = math.radians(i * 45)
        rr = c if i % 2 == 0 else c * 0.3
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    ImageDraw.Draw(im).polygon(pts, fill=barwa + (int(255 * min(1, alfa)),))
    im = im.resize((max(2, int(2 * r)), max(2, int(2 * r))), Image.LANCZOS)
    e.alpha_composite(im, (int(x - r), int(y - r)))


ISKRY = [[(random.uniform(-70, 70), random.uniform(0.5, 1.3), random.uniform(4, 9), random.random() < 0.4) for _ in range(16)] for _ in range(len(TOR))]
KONFETTI = [(random.uniform(-380, 380), random.uniform(-0.9, 0.2), random.uniform(0.5, 1.1), random.uniform(0, 360), random.choice(TECZA), random.uniform(8, 15)) for _ in range(70)]
GWIAZDY = [(random.uniform(-330, 330), random.uniform(-290, 250), random.uniform(0.6, 1.3), random.random()) for _ in range(22)]


# ------------------------------------------------------------ klatka
def rysuj(s):
    e = BAZA.copy()
    d = ImageDraw.Draw(e)
    nr = s['nr']
    fin = s.get('final')
    twarz = s['twarz']                                   # indeks stopnia paska albo 'cel'
    kol_p = KOL_OC[TOR[-1]] if twarz == 'cel' else KOL_OC[TOR[twarz]]      # pasek w barwie oceny na środku (Paweł 9.12)
    szansa = 1.0 if twarz == 'cel' else SZANSA_STOPNIA[TOR[twarz]]
    dx, dy = s.get('wstrzas', (0, 0))
    ox, oy = CXK - WW // 2 + dx, CYW - WW // 2 + dy
    # promienie i poświata
    if fin is not None:
        pr = promienie(840, 12, nr * 1.6, (255, 244, 170), int(150 * min(1, fin * 4)), 430)
        wa = Image.new('RGBA', (840, 900), (0, 0, 0, 0))
        wa.alpha_composite(pr, (0, CYW - 20 - 420))
        wa.putalpha(Image.composite(wa.split()[3], Image.new('L', (840, 900), 0), KARTA_MASKA))
        e.alpha_composite(wa, (20, 20))
    pw = poswiata(kol_p, 1.0 + s.get('blysk', 0) * 0.8 + (0.6 if fin is not None else 0))
    e.alpha_composite(pw, (CXK - pw.width // 2 + dx, CYW - pw.height // 2 + dy))
    # obudowa + pierścień (przewracany) + płyta środka
    k = SS
    w = obudowa(nr, szybko=fin is not None)
    sy = s.get('skalaY', 1.0)
    pi_ = pierscien(kol_p, szansa, s.get('blysk', 0), pelny=twarz == 'cel')
    hh = max(2, int(pi_.height * abs(sy)))
    pi_ = pi_.resize((pi_.width, hh), Image.BILINEAR)
    if abs(sy) < 0.5:                                    # w połowie obrotu krawędź łapie światło
        jas = Image.new('RGBA', pi_.size, (255, 255, 255, int(170 * (1 - abs(sy) * 2))))
        jas.putalpha(Image.composite(jas.split()[3], Image.new('L', pi_.size, 0), pi_.split()[3]))
        pi_.alpha_composite(jas)
    w.alpha_composite(pi_, (w.width // 2 - pi_.width // 2, w.height // 2 - hh // 2))
    srodek_plyta(ImageDraw.Draw(w), w.width / 2.0, k)
    e.alpha_composite(w.resize((WW, WW), Image.LANCZOS), (ox, oy))
    # strzałka i jej smuga
    if s.get('strzalka', True):
        for kat_s, alfa_s in s.get('slad', []):
            e.alpha_composite(strzalka(kat_s, 0, alfa_s), (ox, oy))
        e.alpha_composite(strzalka(s['kat'], s.get('wbicie', 0)), (ox, oy))
    # uderzenie: fala i iskry
    if s.get('fala') is not None:
        t, kat_u, ri = s['fala']
        a = math.radians(-90 + kat_u)
        px, py = CXK + dx + (RT - 27) * math.cos(a), CYW + dy + (RT - 27) * math.sin(a)
        if t < 1:
            r = 14 + 96 * ease_out(t)
            fl = Image.new('RGBA', (int(2 * r) + 20, int(2 * r) + 20), (0, 0, 0, 0))
            ImageDraw.Draw(fl).ellipse((10, 10, 10 + 2 * r, 10 + 2 * r), outline=(255, 255, 255, int(235 * (1 - t))), width=max(2, int(10 * (1 - t))))
            e.alpha_composite(fl, (int(px - r - 10), int(py - r - 10)))
        for odch, v, roz, bialy in ISKRY[ri]:
            tt = t * 0.75
            if tt < 1:
                ai = a + math.pi + math.radians(odch)        # iskry lecą na zewnątrz i na boki
                x = px - math.cos(ai) * v * 150 * tt
                y = py - math.sin(ai) * v * 150 * tt + 90 * tt * tt
                gwiazdka(e, x, y, roz * (1.6 - tt), (255, 255, 255) if bialy else mix(kol_p, (255, 255, 255), 0.25), 1 - tt)
    # środek: wstążka GRADE, żeton (przewracany), szansa
    oc = TOR[s['i']]
    sx, pop = s.get('skalaX', 1.0), s.get('pop', 1.0)
    cxw, cyw = CXK + dx, CYW + dy
    if fin is None:
        e.alpha_composite(zaokr(120, 34, 17, (64, 150, 232, 255), INK + (255,), 3), (cxw - 60, cyw - 122))
        tyt(d, 'GRADE', cxw, cyw - 104, 20)
        zi = zeton_im(int(62 * pop), oc)
        zi = zi.resize((max(2, int(zi.width * abs(sx))), zi.height), Image.BILINEAR)
        wklej(e, zi, cxw, cyw - 22)
        pp = s.get('proc_pop', 1.0)
        tyt(d, '%d%%' % round(SZANSA_STOPNIA[TOR[s['proc_i']]] * 100), cxw, cyw + 66, 42 * pp, barwa=mix(KOL_OC[TOR[s['proc_i']]], (255, 255, 255), 0.45))
        tresc(d, 'CHANCE', cxw, cyw + 100, 18, kotw='mm', barwa=NIEB_TXT)
    else:
        pg = poswiata(KOL_OC[oc], 1.4).resize((300, 300), Image.BILINEAR)
        e.alpha_composite(pg, (cxw - 150, cyw - 40 - 150))
        zi = zeton_im(int(74 * pop), oc)
        zi = zi.resize((max(2, int(zi.width * abs(sx))), zi.height), Image.BILINEAR)
        wklej(e, zi, cxw, cyw - 38)
        bt = min(1.0, fin * 5)
        tyt(d, 'GRADE ' + oc + '!', cxw, cyw + 74, 48 * max(0.2, ease_back(bt)), barwa=(255, 222, 90))
        for gx, gy, gs, faza in GWIAZDY:
            t = (fin * 2.2 + faza) % 1.0
            gwiazdka(e, CXK + gx, CYW + gy, 5 + 15 * gs * math.sin(math.pi * t), (255, 244, 170) if faza > 0.4 else (255, 255, 255), math.sin(math.pi * t) * min(1, fin * 6))
    # napis HIT! unoszący się nad uderzeniem
    if s.get('hit') is not None:
        t, kat_u = s['hit']
        a = math.radians(-90 + kat_u)
        hx, hy = CXK + (RO + 66) * math.cos(a), CYW + (RO + 66) * math.sin(a) - 40 * ease_out(t)
        hx = max(120, min(KW - 120, hx))
        hy = max(210, min(730, hy))
        if t < 0.92:
            tyt(d, 'HIT!', hx, hy, 44 * (0.5 + 0.5 * min(1, ease_back(min(1, t * 3)))), barwa=(255, 236, 120))
    # tor ocen u góry
    xs_ = [CXK - 232 + i * 116 for i in range(len(TOR))]
    ty_ = 176
    e.alpha_composite(zaokr(int(xs_[-1] - xs_[0]), 14, 7, GRANAT_TOR + (255,), INK + (255,), 3), (int(xs_[0]), ty_ - 7))
    post = s['tor']
    if post > 0.02:
        e.alpha_composite(zaokr(max(14, int((xs_[-1] - xs_[0]) * post / (len(TOR) - 1))), 14, 7, ZOLTY + (255,), INK + (255,), 3), (int(xs_[0]), ty_ - 7))
    for i, o in enumerate(TOR):
        akt = i == s['i']
        rr = 30
        if akt:
            rr = int(30 * max(1.0, s.get('pop', 1.0)))
            kolo(e, xs_[i], ty_, rr + 10, ZOLTY)
        zeton(e, xs_[i], ty_, rr, o, przygas=i > post + 0.01)
    etykieta(e, xs_[-1] + 76, ty_, 'GOAL', (240, 170, 30))
    # dół: rolka, statystyka, cena
    e.alpha_composite(zaokr(700, 66, 33, BIALY, INK + (255,), 4), (CXK - 350, 756))
    wklej(e, img('StatIkony/Intelligence.png', 46), CXK - 96, 788)
    tyt(d, 'INT', CXK - 66, 790, 30, kotw='lm')
    zeton(e, CXK + 24, 789, 21, oc)
    if fin is None:
        tyt(d, 'ROLL %d / %d' % (s['rolka'], len(TOR) - 1), CXK - 240, 790, 30)
        tyt(d, '%d  >  %d' % (WART[oc], WART[TOR[min(s['i'] + 1, len(TOR) - 1)]]), CXK + 100, 790, 30, barwa=(130, 232, 120))
        cena_ryby(e, CXK + 262, 790, '15', 32)
    else:
        tyt(d, 'DONE!', CXK - 240, 790, 30, barwa=(130, 232, 120))
        licz = int(round(WART[TOR[1]] + (WART[oc] - WART[TOR[1]]) * min(1.0, fin * 3)))
        tyt(d, '6  >  %d' % licz, CXK + 110, 790, 32 * (1.0 + 0.25 * math.sin(math.pi * min(1.0, fin * 3))), barwa=(130, 232, 120))
        # konfetti
        for kx, faza, v, obr, barwa, roz in KONFETTI:
            yk = 40 + (fin * 1.5 * v + faza) * 900
            if 40 < yk < 880:
                xk = CXK + kx + 26 * math.sin(yk / 70.0 + obr)
                a = math.radians(obr + yk * 1.3)
                wx, wy = roz * math.cos(a), roz * math.sin(a)
                hx_, hy_ = -roz * 0.45 * math.sin(a), roz * 0.45 * math.cos(a)
                d.polygon([(xk - wx - hx_, yk - wy - hy_), (xk + wx - hx_, yk + wy - hy_), (xk + wx + hx_, yk + wy + hy_), (xk - wx + hx_, yk - wy + hy_)], fill=barwa + (255,), outline=INK + (255,))
    return e


# ------------------------------------------------------------ oś czasu
klatki = []
stan = {'i': 0, 'twarz': 0, 'kat': 0.0, 'tor': 0.0, 'proc_i': 0, 'rolka': 1}


def K(**kw):
    s = dict(stan)
    s.update(kw)
    s['nr'] = len(klatki)
    klatki.append(s)


for _ in range(12):
    K()
# cel lądowania w pasku (ułamek jego szerokości) — ostatnie trafienie tuż przy krawędzi
LAD = [0.62, 0.40, 0.55, 0.90]
historia = []
for i in range(len(TOR) - 1):
    p = SZANSA_STOPNIA[TOR[i]]
    kier = 1 if i % 2 == 0 else -1
    stan['rolka'] = i + 1
    a0 = stan['kat']
    for j in range(1, 6):                                # zamach w przeciwną stronę
        K(kat=a0 - kier * 12 * math.sin(math.pi / 2 * j / 5.0))
    a0 = a0 - kier * 12
    cel = 360 * p * LAD[i]
    droga = (cel - a0) % 360 if kier > 0 else -((a0 - cel) % 360)
    droga += kier * 720
    N = 40
    poprz = [a0]
    for j in range(1, N + 1):
        t = j / float(N)
        kt = a0 + droga * (1 - (1 - t) ** 3.2)
        pr = abs(kt - poprz[-1])
        dk = kt - poprz[-1]
        slad = [(kt - dk * f, al) for f, al in ((1.5, 0.10), (1.15, 0.16), (0.8, 0.24), (0.5, 0.34), (0.25, 0.46))] if pr > 7 else []
        K(kat=kt, slad=slad)
        poprz.append(kt)
    stan['kat'] = (a0 + droga) % 360
    ku = stan['kat']
    # uderzenie: strzałka wbija się w pasek, błysk, fala, iskry, wstrząs
    U = 9
    for j in range(U):
        t = j / float(U - 1)
        K(wbicie=20 * math.sin(math.pi * min(1, t * 1.6)) if t < 0.62 else 0, blysk=max(0, 1 - t * 1.4), fala=(t * 0.5, ku, i),
          wstrzas=(int(5 * math.cos(j * 2.4) * (1 - t)), int(5 * math.sin(j * 3.1) * (1 - t))), hit=(t * 0.4, ku))
    # obrót: pasek przewraca się i pokazuje nową barwę, litera też się przewraca, tor u góry dochodzi do następnej oceny
    ostatni = i + 1 == len(TOR) - 1
    O = 16
    for j in range(1, O + 1):
        t = j / float(O)
        c = math.cos(math.pi * t)
        po = t >= 0.5
        K(skalaY=c, skalaX=math.cos(math.pi * min(1, t * 1.15)), twarz=(('cel' if ostatni else i + 1) if po else i), i=(i + 1 if t * 1.15 >= 0.5 else i),
          proc_i=(min(i + 1, len(TOR) - 2) if po else i), tor=i + ease_out(t), fala=(0.5 + t * 0.5, ku, i), hit=(0.4 + t * 0.6, ku),
          rolka=(i + 2 if (po and not ostatni) else i + 1), strzalka=not (ostatni and po), final=(0.001 if (ostatni and po) else None))
    stan.update(i=i + 1, twarz=('cel' if ostatni else i + 1), proc_i=min(i + 1, len(TOR) - 2), tor=float(i + 1))
    if not ostatni:
        for j in range(1, 8):                            # litera i procent „siadają” z wyskokiem
            t = j / 7.0
            K(pop=1 + 0.30 * math.sin(math.pi * t), proc_pop=1 + 0.35 * math.sin(math.pi * t), rolka=i + 2)
        for _ in range(5):
            K(rolka=i + 2)
NFIN = int(FPS * 3.0)
for j in range(1, NFIN + 1):
    t = j / float(NFIN)
    K(final=t, strzalka=False, pop=1 + 0.35 * math.sin(math.pi * min(1.0, t * 5)) if t < 0.2 else 1.0)

print('klatek', len(klatki))
STAT_NR = None
for n, s in enumerate(klatki):
    im = rysuj(s)
    im.resize((660, 705), Image.LANCZOS).convert('RGB').save(os.path.join(KLATKI_DIR, 'k%04d.png' % n))
    if STAT_NR is None and s['rolka'] == 2 and s['i'] == 1 and s.get('slad') and 100 < s['kat'] % 360 < 200:
        STAT_NR = n
        pelny = ekr.copy()
        pelny.alpha_composite(im, (520, 70))
        pelny.convert('RGB').save(os.path.join(out, 'kolo_ulepszania.jpg'), quality=92)
print('makieta statyczna z klatki', STAT_NR)
