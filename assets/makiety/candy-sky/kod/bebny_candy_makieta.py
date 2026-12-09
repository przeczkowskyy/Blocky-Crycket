# bebny_candy_makieta.py <arkusz_drzewka.png> <okno_eq.png> <tlo> <repo> <out>
# Małe bębny losowania w Candy Sky (Paweł 9.12: bęben zaklęć „będzie musiał być mniejszy, żeby animacja się mieściła”,
# taki sam bęben dla rzadkości broni w kuźni). Tło: prawdziwe kadry scenek z gry (filmy z raportów 5.12), nowy bęben
# w miejscu i rozmiarze dzisiejszego (dół ekranu, pośrodku, ok. 17% szerokości). Nic nie trafia do gry.
import sys, os, math, random
TU = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:6]
_e = open(os.path.join(TU, 'ench_candy_makieta.py'), encoding='utf-8').read()
exec(_e[:_e.index('WSZ2 = {')])
SCENY = os.path.join(out, 'sceny')


def klejnot(bok, barwa=(255, 255, 255)):
    k = 4
    im = Image.new('RGBA', (bok * k, bok * k), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    b = bok * k
    pts = [(0.5 * b, 0.06 * b), (0.92 * b, 0.40 * b), (0.5 * b, 0.94 * b), (0.08 * b, 0.40 * b)]
    dd.polygon(pts, fill=barwa + (255,))
    dd.polygon([(0.5 * b, 0.06 * b), (0.70 * b, 0.40 * b), (0.5 * b, 0.94 * b), (0.30 * b, 0.40 * b)], fill=tuple(int(c * 0.86) for c in barwa) + (255,))
    dd.line([(0.08 * b, 0.40 * b), (0.92 * b, 0.40 * b)], fill=INK + (255,), width=int(0.05 * b))
    dd.line(pts + [pts[0]], fill=INK + (255,), width=int(0.07 * b), joint='curve')
    return im.resize((bok, bok), Image.LANCZOS)


def kafel_bebna(w, h, rz, napis, ikona_im):
    """Kafel jednego pola bębna: płytka w barwie rzadkości, ikona po lewej, napis."""
    kol = KOLOR_RZ[rz]
    p = gradient(w, h, tuple(min(255, c + 64) for c in kol), tuple(int(c * 0.80) for c in kol), int(h * 0.30))
    p.alpha_composite(zaokr(w - int(h * 0.5), max(3, int(h * 0.07)), 3, (255, 255, 255, 100)), (int(h * 0.25), int(h * 0.10)))
    p.alpha_composite(zaokr(w, h, int(h * 0.30), (0, 0, 0, 0), INK + (255,), max(3, int(h * 0.06))))
    bi = int(h * 0.78)
    ik_ = ikona_im(bi)
    wklej(p, poswiata_im(ik_, (255, 255, 255), max(3, h // 14), 0.8), int(h * 0.62), h // 2)
    wklej(p, ik_, int(h * 0.62), h // 2)
    tyt(ImageDraw.Draw(p), napis, (w + h * 1.0) / 2, h / 2 + 1, h * 0.42, maks=w - h * 1.35)
    return p


def beben_maly(s, pola, przesun=0.0, wygrana=False):
    """Bęben o szerokości 400*s: rama Candy, okno z jednym polem (sąsiedzi wyglądają zza krawędzi), wskaźniki z boków.
    pola = [(rz, napis, ikona_fn)] — góra, środek, dół; przesun = ułamek pola w dół (obrót w toku)."""
    W, H = int(400 * s), int(156 * s)
    b = Image.new('RGBA', (W, H + int(20 * s)), (0, 0, 0, 0))
    b.alpha_composite(zaokr(W, H, int(34 * s), (8, 14, 30, 120)).filter(ImageFilter.GaussianBlur(6 * s)), (0, int(10 * s)))
    rama = gradient(W, H, (196, 230, 253), (136, 194, 240), int(34 * s))
    rama.alpha_composite(zaokr(W - int(16 * s), H - int(16 * s), int(27 * s), (0, 0, 0, 0), (255, 255, 255, 130), max(2, int(3 * s))), (int(8 * s), int(8 * s)))
    rama.alpha_composite(zaokr(W, H, int(34 * s), (0, 0, 0, 0), INK + (255,), max(3, int(5 * s))))
    b.alpha_composite(rama, (0, 0))
    ow, oh = W - int(44 * s), H - int(40 * s)
    okn = Image.new('RGBA', (ow, oh), (0, 0, 0, 0))
    okn.alpha_composite(zaokr(ow, oh, int(22 * s), (26, 40, 92, 255)))
    kw_, kh = ow - int(16 * s), int(88 * s)
    krok = kh + int(8 * s)
    for i, (rz, napis, ikf) in enumerate(pola):
        ky = (oh - kh) // 2 + int((i - 1 + przesun) * krok)
        kf = kafel_bebna(kw_, kh, rz, napis, ikf)
        if i != 1 or przesun:
            kf.putalpha(kf.split()[3].point(lambda v: int(v * (0.80 if i != 1 else 1.0))))
        if -kh < ky < oh:
            okn.alpha_composite(kf, ((ow - kw_) // 2, ky))
    m = Image.new('L', (ow, oh), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, ow - 1, oh - 1), radius=int(22 * s), fill=255)
    okn.putalpha(Image.composite(okn.split()[3], Image.new('L', (ow, oh), 0), m))
    ox, oy = (W - ow) // 2, (H - oh) // 2
    b.alpha_composite(okn, (ox, oy))
    b.alpha_composite(zaokr(ow, oh, int(22 * s), (0, 0, 0, 0), INK + (255,), max(3, int(4 * s))), (ox, oy))
    if wygrana:                                               # żółta ramka wygranego pola
        b.alpha_composite(zaokr(kw_ + int(12 * s), kh + int(12 * s), int(30 * s), (0, 0, 0, 0), ZOLTY + (255,), max(3, int(6 * s))),
                          ((W - kw_) // 2 - int(6 * s), (H - kh) // 2 - int(6 * s)))
    for lewa in (True, False):                                # wskaźniki z boków
        k = 3
        tw, th = int(30 * s), int(40 * s)
        t = Image.new('RGBA', (tw * k, th * k), (0, 0, 0, 0))
        pts = [(3 * k, 3 * k), (tw * k - 3 * k, th * k / 2), (3 * k, th * k - 3 * k)]
        ImageDraw.Draw(t).polygon(pts, fill=ZOLTY + (255,))
        ImageDraw.Draw(t).line(pts + [pts[0]], fill=INK + (255,), width=max(2, int(4 * s)) * k, joint='curve')
        t = t.resize((tw, th), Image.LANCZOS)
        if not lewa:
            t = t.transpose(Image.FLIP_LEFT_RIGHT)
        b.alpha_composite(t, (int(2 * s) if lewa else W - tw - int(2 * s), H // 2 - th // 2))
    return b


def pole_zak(nazwa):
    z = [x for x in ZAK if x[0] == nazwa][0]
    return (z[2], z[0], lambda bok, plik=z[1]: spell_ik(plik, bok))


def ikona_rz(rz, bok):
    """Ikona rzadkości z arkusza Higgsfield (assets/processed/LosRzadkosc<Rz>.png), lekko większa niż pole ikony."""
    im = Image.open(os.path.join(repo, 'assets', 'processed', 'LosRzadkosc' + rz.capitalize() + '.png')).convert('RGBA')
    b = int(bok * 1.12)
    return im.resize((b, b), Image.LANCZOS)


def pole_rz(rz):
    return (rz, rz.upper(), lambda bok, rz=rz: ikona_rz(rz, bok))


def scena(plik):
    """Kadr z filmu z gry (1492x720) na pełnej szerokości ekranu; reszta wysokości to czarne pasy kinowe."""
    f = Image.open(os.path.join(SCENY, plik)).convert('RGBA')
    hh = int(1920 * f.height / float(f.width))
    e = Image.new('RGBA', (1920, 1080), (0, 0, 0, 255))
    y0 = (1080 - hh) // 2
    e.paste(f.resize((1920, hh), Image.LANCZOS), (0, y0))
    return e, y0, hh


def na_scenie(plik, pola, nazwa, podpis, przesun=0.0, wygrana=False):
    e, y0, hh = scena(plik)
    b = beben_maly(1.0, pola, przesun, wygrana)
    # dzisiejszy bęben: środek ekranu, dół na 86% wysokości kadru — nowy stoi w tym samym miejscu i go zakrywa
    by = y0 + int(hh * 0.862) - 156 + 8
    e.alpha_composite(b, (960 - b.width // 2, by))
    tresc(ImageDraw.Draw(e), podpis, 960, y0 + hh + (1080 - y0 - hh) / 2, 22, kotw='mm', barwa=(214, 226, 240))
    zapisz(e, nazwa)


def napis_trafienia(e, cx, cy, napis, rz, px):
    pr = promienie(int(px * 6), 14, 8, JASNY_RZ[rz], 150, int(px * 3))
    e.alpha_composite(pr, (int(cx - pr.width / 2), int(cy - pr.height / 2)))
    tyt(ImageDraw.Draw(e), napis, cx, cy, px, barwa=JASNY_RZ[rz])


# ============================================================ 32 bęben zaklęć na scenie maga
def beben_maga():
    na_scenie('mag_3.5.png', [pole_zak('FLAME'), pole_zak('FROST'), pole_zak('THUNDER')], 'enchanter_beben',
              'Enchanter: spell reel in the same spot and size as today (bottom centre, about 17% of screen width) - the mage scene stays visible')


# ============================================================ 34 bęben rzadkości na scenie kowala
def beben_kowala():
    na_scenie('kowal_8.6.png', [pole_rz('rare'), pole_rz('legendary'), pole_rz('common')], 'kuznia_beben',
              'Forge: rarity reel in the same spot and size - the blacksmith and the mystery cloud stay visible')


# ============================================================ 35 zbliżenie obu bębnów
def zblizenie():
    e = tlo_ekranu(150, 6)
    d = ImageDraw.Draw(e)
    guzik(e, P_ZOLTA, 960, 84, 520, 80, 'ROLL REELS  -  CLOSE-UP', 34)
    kolumny = [(500, 'ENCHANTER: WHICH SPELL', [pole_zak('FLAME'), pole_zak('THUNDER'), pole_zak('VENOM')], 'EPIC SPELL!', 'epic',
                [pole_zak('VENOM'), pole_zak('FROST'), pole_zak('BRUTALITY'), pole_zak('RADIANCE')]),
               (1420, 'FORGE: WHICH RARITY', [pole_rz('epic'), pole_rz('legendary'), pole_rz('rare')], 'LEGENDARY!', 'legendary',
                [pole_rz('common'), pole_rz('rare'), pole_rz('epic'), pole_rz('legendary')])]
    for cx, tytul_, pola, traf, rz, wzory in kolumny:
        tyt(d, tytul_, cx, 190, 34)
        napis_trafienia(e, cx, 300, traf, rz, 70)
        b = beben_maly(2.0, pola, 0.0, True)
        e.alpha_composite(b, (cx - b.width // 2, 400))
        tresc(d, 'stopped on the result (x2)', cx, 400 + 312 + 34, 20, kotw='mm', barwa=(214, 226, 240))
        b2 = beben_maly(1.0, [pola[0], pola[2], pola[1]], 0.45, False)
        e.alpha_composite(b2, (cx - 420, 800))
        tresc(d, 'rolling, real size', cx - 220, 990, 20, kotw='mm', barwa=(214, 226, 240))
        for i, (rz_, napis, ikf) in enumerate(wzory):
            kf = kafel_bebna(190, 52, rz_, napis, ikf)
            e.alpha_composite(kf, (cx + 30 + (i % 2) * 200, 812 + (i // 2) * 64))
        tresc(d, 'tiles', cx + 225, 990, 20, kotw='mm', barwa=(214, 226, 240))
    zapisz(e, 'bebny_zblizenie')


beben_maga()
beben_kowala()
zblizenie()
