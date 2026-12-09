# okna3_candy_makieta.py <arkusz_drzewka.png> <okno_eq.png> <tlo> <repo> <out> [levelup|dymki|jajko ...] [film]
# Makiety Candy Sky (Paweł 9.12): nowa animacja LEVEL UP z naszym UI, arkusz wszystkich dymków, robocza animacja
# wyklucia jajka. Awans daje tylko +10 Diamentów (Paweł 9.12: punktów statystyk za poziom nie ma — „mógłbym […] przejść
# całą gierkę level upując postać”; liczba z swiat/stan_gracza/zrodla/DaneStanu.luau), XP poziomu 10 = 466, poziomu 11 = 543 (te same dane, przypadki xp);
# Jaguar Cub: Legendary, 2% w Jungle Egg, „Call of the Jungle” (+20% Luck, +5% Rybek i XP z walk), 0,45 Rybki/s
# (swiat/pety_proba/zrodla/DanePetow.luau). Nic nie trafia do gry.
import sys, os, math, random, subprocess, shutil
TU = os.path.dirname(os.path.abspath(__file__))
KTORE3 = sys.argv[6:]
sys.argv = sys.argv[:6]
_e = open(os.path.join(TU, 'ench_candy_makieta.py'), encoding='utf-8').read()
exec(_e[:_e.index('WSZ2 = {')])
WYJ = out
os.makedirs(WYJ, exist_ok=True)
FILM = 'film' in KTORE3
RAP = os.path.join(repo, 'panel', 'dane', 'raporty')
KONF = [(255, 90, 90), (255, 214, 90), (90, 209, 122), (79, 179, 255), (194, 123, 255), (255, 159, 67), (255, 255, 255)]
FPS = 30


# ------------------------------------------------------------ narzędzia animacji
def zakres(t, a, b):
    return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)


def wyj(t):            # ease out cubic
    return 1 - (1 - t) ** 3


def sprezyna(t):       # ease out back
    c1 = 1.9
    return 1 + (c1 + 1) * (t - 1) ** 3 + c1 * (t - 1) ** 2


def wstaw(e, im, cx, cy, s=1.0, alfa=1.0, kat=0.0, sx=None, sy=None):
    """Wkleja obraz wyśrodkowany, ze skalą, obrotem i przezroczystością."""
    if im is None or s <= 0.01 or alfa <= 0.01:
        return
    w_ = max(1, int(im.width * (sx if sx is not None else s)))
    h_ = max(1, int(im.height * (sy if sy is not None else s)))
    r = im.resize((w_, h_), Image.BILINEAR) if (w_, h_) != im.size else im
    if abs(kat) > 0.2:
        r = r.rotate(kat, resample=Image.BICUBIC, expand=True)
    if alfa < 0.999:
        r = r.copy()
        r.putalpha(r.split()[3].point(lambda v: int(v * alfa)))
    e.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))


def warstwa(w, h):
    return Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))


def napis_im(tekst, px, barwa=(255, 255, 255), obrys=0.085):
    f = font('LuckiestGuy.ttf', px)
    d0 = ImageDraw.Draw(warstwa(4, 4))
    tw = int(d0.textlength(tekst, font=f)) + int(px * 0.6)
    im = warstwa(tw, int(px * 1.5))
    tyt(ImageDraw.Draw(im), tekst, im.width / 2, im.height / 2, px, barwa=barwa, obrys=obrys)
    return im


def pigulka_im(wzor, w, h, tekst, px, ikona=None):
    im = warstwa(w + 8, h + 8)
    guzik(im, wzor, im.width / 2, im.height / 2, w, h, tekst, px, ikona)
    return im


def gwiazda_wielo(r_zew, r_wew, n, fill, obrys=INK, gr=6, obrot=-90):
    k = 3
    b = int(2 * r_zew * k + gr * k * 2 + 4)
    im = warstwa(b, b)
    c = b / 2
    pts = []
    for i in range(2 * n):
        a = math.radians(obrot + i * 180.0 / n)
        rr = (r_zew if i % 2 == 0 else r_wew) * k
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    dd = ImageDraw.Draw(im)
    dd.polygon(pts, fill=fill + (255,))
    dd.line(pts + [pts[0]], fill=obrys + (255,), width=gr * k, joint='curve')
    return im.resize((b // k, b // k), Image.LANCZOS)


class Konfetti:
    def __init__(self, n, x, y, moc, seed, z_gory=False):
        rnd = random.Random(seed)
        self.p = []
        for _ in range(n):
            if z_gory:
                px_, py_ = rnd.uniform(0, 1920), rnd.uniform(-300, -20)
                vx, vy = rnd.uniform(-60, 60), rnd.uniform(120, 260)
            else:
                a = rnd.uniform(0, 2 * math.pi)
                v = rnd.uniform(0.35, 1.0) * moc
                px_, py_ = x, y
                vx, vy = math.cos(a) * v, math.sin(a) * v - moc * 0.45
            self.p.append([px_, py_, vx, vy, rnd.choice(KONF), rnd.uniform(0, 360), rnd.uniform(-540, 540),
                           rnd.uniform(9, 17), rnd.uniform(5, 9), rnd.uniform(0, 6.28)])

    def rysuj(self, e, t):
        if t <= 0:
            return
        d = ImageDraw.Draw(e)
        for px_, py_, vx, vy, kol, k0, kw, dl, sz, faza in self.p:
            x = px_ + vx * t + math.sin(t * 5 + faza) * 14
            y = py_ + vy * t + 520 * t * t * 0.5
            if y > 1100:
                continue
            a = math.radians(k0 + kw * t)
            sk = abs(math.cos(t * 7 + faza))
            dx, dy = math.cos(a) * dl / 2, math.sin(a) * dl / 2
            nx, ny = -math.sin(a) * sz / 2 * (0.3 + 0.7 * sk), math.cos(a) * sz / 2 * (0.3 + 0.7 * sk)
            d.polygon([(x - dx - nx, y - dy - ny), (x + dx - nx, y + dy - ny), (x + dx + nx, y + dy + ny), (x - dx + nx, y - dy + ny)], fill=kol + (255,))


def ffmpeg_film(kat, nazwa):
    mp4 = os.path.join(WYJ, nazwa + '.mp4')
    gif = os.path.join(WYJ, nazwa + '.gif')
    wz = os.path.join(kat, 'k%04d.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', wz, '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21', '-movflags', '+faststart', mp4], check=True)
    pal = os.path.join(kat, '_pal.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', wz, '-vf', 'fps=20,scale=480:-1:flags=lanczos,palettegen=stats_mode=diff', pal], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', wz, '-i', pal, '-lavfi',
                    'fps=20,scale=480:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4', gif], check=True)
    print('film', nazwa, round(os.path.getsize(mp4) / 1e6, 2), 'MB mp4,', round(os.path.getsize(gif) / 1e6, 2), 'MB gif')


def podpis(e, tekst):
    d = ImageDraw.Draw(e)
    f = font('Fredoka.ttf', 22, 'SemiBold')
    tw = d.textlength(tekst, font=f)
    e.alpha_composite(zaokr(int(tw + 40), 40, 20, (10, 18, 40, 170)), (int(960 - tw / 2 - 20), 1026))
    d.text((960, 1046), tekst, font=f, fill=(235, 242, 255), anchor='mm')


def zapisz3(e, nazwa):
    e.convert('RGB').save(os.path.join(WYJ, nazwa + '.jpg'), quality=92)
    print('zapisano', nazwa)


# ============================================================ 1. LEVEL UP
GEM = img('Gem.png', 120)
GEM_M = img('Gem.png', 44)
LV_Z, LV_DO, XP_STARY, XP_NOWY = 10, 11, 466, 543


def strzalka_staty(bok):
    k = 3
    b = bok * k
    im = warstwa(b, b)
    dd = ImageDraw.Draw(im)
    dd.ellipse((4 * k, 4 * k, b - 4 * k, b - 4 * k), fill=(84, 200, 96, 255), outline=INK + (255,), width=4 * k)
    pts = [(b * 0.5, b * 0.18), (b * 0.8, b * 0.5), (b * 0.62, b * 0.5), (b * 0.62, b * 0.8), (b * 0.38, b * 0.8), (b * 0.38, b * 0.5), (b * 0.2, b * 0.5)]
    dd.polygon(pts, fill=(255, 255, 255, 255))
    dd.line(pts + [pts[0]], fill=INK + (255,), width=3 * k, joint='curve')
    return im.resize((bok, bok), Image.LANCZOS)


def znaczek_poziomu(liczba):
    """Gwiazda poziomu: żółta gwiazda z obrysem, w środku niebieski krąg z liczbą."""
    g = gwiazda_wielo(150, 112, 10, (255, 206, 52), gr=7)
    c = g.width / 2
    kolo(g, c, c, 98, (79, 170, 255), gr=6)
    g.alpha_composite(zaokr(150, 26, 13, (255, 255, 255, 90)), (int(c - 75), int(c - 82)))
    d = ImageDraw.Draw(g)
    tyt(d, 'LV', c, c - 52, 30, barwa=(255, 236, 140))
    tyt(d, str(liczba), c, c + 12, 108 if liczba < 100 else 80)
    return g


ZNACZEK = {LV_Z: znaczek_poziomu(LV_Z), LV_DO: znaczek_poziomu(LV_DO)}
TYTUL_LU = napis_im('LEVEL UP!', 132, barwa=(255, 214, 64), obrys=0.07)
WSTEGA = pigulka_im(P_FIOL, 420, 84, 'LEVEL %d  >  %d' % (LV_Z, LV_DO), 40)


def pasek_xp(e, cx, cy, w, h, ul, napis, blysk=0.0):
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    e.alpha_composite(zaokr(w, h, h // 2, (26, 42, 82, 255), INK + (255,), 5), (x0, y0))
    fw = int((w - 16) * max(0.0, min(1.0, ul)))
    if fw > h - 16:
        e.alpha_composite(gradient(fw, h - 16, (150, 240, 120), (60, 180, 70), (h - 16) // 2), (x0 + 8, y0 + 8))
        e.alpha_composite(zaokr(max(4, fw - 24), 6, 3, (255, 255, 255, 110)), (x0 + 20, y0 + 12))
    if blysk > 0:
        e.alpha_composite(zaokr(w, h, h // 2, (255, 255, 255, int(200 * blysk))), (x0, y0))
    d = ImageDraw.Draw(e)
    tyt(d, napis, cx, cy, int(h * 0.52))
    zn = pigulka_im(P_ZIEL, 92, 56, 'XP', 30)
    wstaw(e, zn, x0 - 30, cy)


def hud_gemy(e, liczba, puls=0.0):
    # w miejscu licznika Gems z HUD na tle (lewy górny róg kadru)
    x0, y0 = 4, 220
    e.alpha_composite(zaokr(280, 72, 36, (26, 42, 82, 255), INK + (255,), 4), (x0 + 22, y0))
    wstaw(e, img('Gem.png', 70), x0 + 46, y0 + 36, s=1.0 + 0.35 * puls)
    tyt(ImageDraw.Draw(e), str(liczba), x0 + 180, y0 + 37, 38 + int(8 * puls))


def karta_nagrody(ikona, duzy, maly, opis):
    k = karta_candy(300, 250, 36)
    wstaw(k, ikona, 150, 78)
    d = ImageDraw.Draw(k)
    tyt(d, duzy, 150, 158, 52)
    tyt(d, maly, 150, 200, 26, barwa=(255, 236, 140))
    if opis:
        d.text((150, 230), opis, font=font('Fredoka.ttf', 18, 'SemiBold'), fill=CIEMNY, anchor='mm')
    return k


KARTY = [karta_nagrody(GEM, '+10', 'DIAMONDS', None)]
TLO_LU = tlo_ekranu(20, 0)
PROM_LU = promienie(1200, 18, 0, (255, 236, 150), 150, 560)
KONF_LU = Konfetti(130, 960, 400, 900, 7)
DESZCZ_LU = Konfetti(90, 0, 0, 0, 11, z_gory=True)
CZAS_LU = 5.6


def klatka_lu(t):
    e = TLO_LU.copy()
    ciem = wyj(zakres(t, 0.7, 1.1)) * (1 - zakres(t, 5.0, 5.6))
    e.alpha_composite(Image.new('RGBA', e.size, (8, 14, 40, int(120 * ciem))))
    cx, cy = 960, 400
    # promienie
    a_pr = wyj(zakres(t, 0.85, 1.25)) * (1 - zakres(t, 5.0, 5.5))
    if a_pr > 0:
        pr = PROM_LU.rotate(t * 14, resample=Image.BILINEAR)
        wstaw(e, pr, cx, cy, s=0.6 + 0.4 * wyj(zakres(t, 0.85, 1.4)), alfa=a_pr)
        wstaw(e, poswiata_im(ZNACZEK[LV_Z], (255, 230, 120), 30, 1.4), cx, cy, alfa=a_pr * 0.9)
    # znaczek poziomu z przewrotem 10 -> 11
    s_zn = sprezyna(zakres(t, 0.85, 1.35)) * (1 - zakres(t, 5.0, 5.4))
    if s_zn > 0:
        f = zakres(t, 1.55, 1.95)
        if 0 < f < 1:
            sy = abs(math.cos(f * math.pi))
            zn = ZNACZEK[LV_Z] if f < 0.5 else ZNACZEK[LV_DO]
            wstaw(e, zn, cx, cy, sx=s_zn, sy=s_zn * max(0.04, sy))
        else:
            pop = 1 + 0.18 * math.sin(math.pi * zakres(t, 1.95, 2.25))
            wstaw(e, ZNACZEK[LV_DO] if f >= 1 else ZNACZEK[LV_Z], cx, cy, s=s_zn * pop)
    # tytuł i wstęga
    s_t = sprezyna(zakres(t, 1.0, 1.45)) * (1 - zakres(t, 5.0, 5.35))
    wstaw(e, TYTUL_LU, cx, cy - 215, s=s_t, kat=-3 * math.sin(t * 2.2) if t > 1.45 else 0)
    s_w = sprezyna(zakres(t, 1.95, 2.3)) * (1 - zakres(t, 5.0, 5.35))
    wstaw(e, WSTEGA, cx, cy + 178, s=s_w)
    # gwiazdki
    if 1.2 < t < 5.2:
        rnd = random.Random(3)
        for i in range(14):
            a = rnd.uniform(0, 6.28)
            rr = rnd.uniform(200, 330)
            ph = (t * rnd.uniform(1.2, 2.2) + rnd.random()) % 1.0
            gwiazdka(e, cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.8, 10 + 10 * math.sin(ph * math.pi), (255, 250, 210), math.sin(ph * math.pi))
    # konfetti
    KONF_LU.rysuj(e, t - 1.95)
    DESZCZ_LU.rysuj(e, t - 2.0)
    # pasek XP: napełnia się, błysk, reset
    pa = 1 - zakres(t, 5.0, 5.4)
    if t < 1.55:
        ul = 0.78 + 0.22 * wyj(zakres(t, 0.15, 0.85))
        naps = '%d / %d' % (int(XP_STARY * ul), XP_STARY)
        bl = max(0.0, 1 - abs(t - 0.95) / 0.25) if t > 0.7 else 0
    else:
        ul = 0.0 + 0.04 * wyj(zakres(t, 3.6, 4.4))
        naps = '%d / %d' % (int(XP_NOWY * ul), XP_NOWY)
        bl = max(0.0, 1 - (t - 1.55) / 0.3)
    if pa > 0:
        pas = warstwa(1920, 140)
        pasek_xp(pas, 1000, 70, 760, 64, ul, naps, bl)
        wstaw(e, pas, 960, 690 + 40 * (1 - pa), alfa=pa)
    # karty nagród
    for i, k in enumerate(KARTY):
        tk = zakres(t, 2.35 + i * 0.25, 2.75 + i * 0.25)
        s_k = sprezyna(tk) * (1 - zakres(t, 5.0, 5.3))
        wstaw(e, k, 960 + (i - (len(KARTY) - 1) / 2.0) * 340, 872, s=s_k)
    # klejnoty lecą do licznika w HUD
    lic = 12
    puls = 0.0
    for j in range(6):
        tj = zakres(t, 3.3 + j * 0.07, 3.95 + j * 0.07)
        if 0 < tj < 1:
            x0_, y0_ = 960, 820
            x1_, y1_ = 50, 256
            u = wyj(tj)
            x = x0_ + (x1_ - x0_) * u + math.sin(u * math.pi) * (j - 2.5) * 40
            y = y0_ + (y1_ - y0_) * u - math.sin(u * math.pi) * 220
            wstaw(e, GEM_M, x, y, s=1.0 - 0.3 * u)
        if tj >= 1:
            lic += 10 / 6.0
            puls = max(puls, 1 - zakres(t, 3.95 + j * 0.07, 4.25 + j * 0.07))
    hud_gemy(e, int(round(lic)), puls)
    return e


def levelup():
    zapisz3_podpis = klatka_lu(4.6)
    podpis(zapisz3_podpis, 'LEVEL UP (proposal): XP bar fills > star badge flips 10 > 11 > rewards from game data: +10 Diamonds > diamonds fly to the HUD counter')
    zapisz3(zapisz3_podpis, 'levelup')
    if FILM:
        kat = os.path.join(WYJ, 'lu_klatki')
        shutil.rmtree(kat, ignore_errors=True)
        os.makedirs(kat)
        n = int(CZAS_LU * FPS)
        for i in range(n):
            klatka_lu(i / FPS).convert('RGB').save(os.path.join(kat, 'k%04d.png' % i))
        ffmpeg_film(kat, 'levelup_animacja')


# ============================================================ 2. DYMKI
def dymek_mowy(tekst, px=30, w_maks=340, fill=(255, 252, 244), obrys=INK, ogon='dol', tekst_barwa=CIEMNY):
    """Zaokrąglony dymek z ogonkiem, napis Fredoka Bold w 1-2 liniach."""
    f = font('Fredoka.ttf', px, 'Bold')
    d0 = ImageDraw.Draw(warstwa(4, 4))
    slowa, linie, akt = tekst.split(), [], ''
    for s_ in slowa:
        p = (akt + ' ' + s_).strip()
        if d0.textlength(p, font=f) > w_maks and akt:
            linie.append(akt)
            akt = s_
        else:
            akt = p
    linie.append(akt)
    tw = max(d0.textlength(l, font=f) for l in linie)
    w, h = int(tw + 56), int(len(linie) * px * 1.2 + 38)
    im = warstwa(w + 20, h + 46)
    im.alpha_composite(zaokr(w, h, min(30, h // 2), fill + (255,), obrys + (255,), 5), (10, 6))
    k = 3
    og = warstwa(60 * k, 44 * k)
    dd = ImageDraw.Draw(og)
    pts = [(6 * k, 0), (40 * k, 0), (14 * k, 40 * k)]
    dd.polygon(pts, fill=fill + (255,))
    dd.line([pts[0], pts[2], pts[1]], fill=obrys + (255,), width=5 * k, joint='curve')
    og = og.resize((60, 44), Image.LANCZOS)
    im.alpha_composite(og, (int(w * 0.28), h + 6 - 5))
    im.alpha_composite(zaokr(w - 44, 6, 3, (255, 255, 255, 160)), (32, 14))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(linie):
        d.text((10 + w / 2, 6 + h / 2 + (i - (len(linie) - 1) / 2) * px * 1.2), l, font=f, fill=tekst_barwa, anchor='mm')
    return im


def tabliczka_npc(imie, rola, powitanie, barwa_p):
    p = pigulka_im(barwa_p, 230, 62, imie.upper(), 32)
    r_ = zaokr(190, 34, 17, (26, 42, 82, 235), INK + (255,), 3)
    d = ImageDraw.Draw(r_)
    d.text((95, 17), rola.upper(), font=font('Fredoka.ttf', 18, 'Bold'), fill=(255, 226, 140), anchor='mm')
    dm = dymek_mowy(powitanie, 26, 300) if powitanie else None
    h = (dm.height if dm else 0) + p.height + r_.height + 6
    w = max(p.width, dm.width if dm else 0, 240)
    im = warstwa(w, h)
    y = 0
    if dm:
        im.alpha_composite(dm, ((w - dm.width) // 2, 0))
        y = dm.height - 6
    im.alpha_composite(p, ((w - p.width) // 2, y))
    im.alpha_composite(r_, ((w - r_.width) // 2, y + p.height - 8))
    return im


def wybuch(tekst, px, fill, barwa_t, n=13, r=150, kat=-4):
    """Komiksowy wybuch (gwiazda o nierównych ramionach) w kolorze Candy, napis LuckiestGuy z obrysem."""
    k = 3
    rnd = random.Random(len(tekst) * 7 + n)
    b = int(r * 2.4) * k
    im = warstwa(b, b)
    c = b / 2
    pts = []
    for i in range(2 * n):
        a = math.radians(i * 180.0 / n + rnd.uniform(-5, 5))
        rr = (r * rnd.uniform(1.0, 1.16) if i % 2 == 0 else r * 0.72) * k
        pts.append((c + rr * math.cos(a) * 1.25, c + rr * math.sin(a) * 0.86))
    dd = ImageDraw.Draw(im)
    dd.polygon(pts, fill=INK + (255,))
    w2 = [(c + (x - c) * 0.93, c + (y - c) * 0.9) for x, y in pts]
    dd.polygon(w2, fill=fill + (255,))
    w3 = [(c + (x - c) * 0.72, c + (y - c) * 0.66 - 6 * k) for x, y in pts]
    dd.polygon(w3, fill=tuple(min(255, v + 50) for v in fill) + (255,))
    im = im.resize((b // k, b // k), Image.LANCZOS)
    t = napis_im(tekst, px, barwa=barwa_t, obrys=0.1)
    wstaw(im, t, im.width / 2, im.height / 2 - 4, kat=kat)
    return im.crop(im.getbbox())


def szept(tekst):
    """Dymek handlarza „Pssst...”: fioletowy, zaokrąglony, z bąbelkami zamiast ogonka, oczy zza krawędzi."""
    f = font('Fredoka.ttf', 36, 'Bold')
    tw = ImageDraw.Draw(warstwa(4, 4)).textlength(tekst, font=f)
    w, h = int(tw + 70), 84
    im = warstwa(w + 30, h + 80)
    im.alpha_composite(gradient(w, h, (226, 200, 255), (178, 140, 238), 42), (10, 8))
    im.alpha_composite(zaokr(w, h, 42, (0, 0, 0, 0), INK + (255,), 5), (10, 8))
    im.alpha_composite(zaokr(w - 50, 7, 3, (255, 255, 255, 150)), (35, 16))
    for i, (dx, rr) in enumerate(((0.22, 13), (0.15, 9), (0.1, 6))):
        kolo(im, 10 + w * dx, h + 22 + i * 18, rr, (200, 170, 250), gr=3)
    d = ImageDraw.Draw(im)
    d.text((10 + w / 2, 8 + h / 2), tekst, font=f, fill=(70, 34, 120), anchor='mm')
    return im


def dymek_postaci(tekst, glowna, akcent, korona=False):
    """Dymek scenki (król / kot): biały środek, gruba ramka w barwie postaci, napis LuckiestGuy."""
    t = napis_im(tekst, 44, barwa=akcent, obrys=0.1)
    w, h = t.width + 40, 104
    im = warstwa(w + 20, h + 60)
    im.alpha_composite(zaokr(w, h, 36, glowna + (255,), INK + (255,), 5), (10, 30))
    im.alpha_composite(zaokr(w - 22, h - 22, 28, (255, 252, 244, 255), INK + (255,), 3), (21, 41))
    k = 3
    og = warstwa(60 * k, 40 * k)
    dd = ImageDraw.Draw(og)
    pts = [(8 * k, 0), (44 * k, 0), (20 * k, 38 * k)]
    dd.polygon(pts, fill=glowna + (255,))
    dd.line([pts[0], pts[2], pts[1]], fill=INK + (255,), width=5 * k, joint='curve')
    im.alpha_composite(og.resize((60, 40), Image.LANCZOS), (int(w * 0.62), 30 + h - 5))
    wstaw(im, t, 10 + w / 2, 30 + h / 2)
    if korona:
        kr = warstwa(84 * 3, 54 * 3)
        dk = ImageDraw.Draw(kr)
        pk = [(4 * 3, 50 * 3), (4 * 3, 14 * 3), (22 * 3, 30 * 3), (42 * 3, 4 * 3), (62 * 3, 30 * 3), (80 * 3, 14 * 3), (80 * 3, 50 * 3)]
        dk.polygon(pk, fill=(255, 206, 52, 255))
        dk.line(pk + [pk[0]], fill=INK + (255,), width=4 * 3, joint='curve')
        wstaw(im, kr.resize((84, 54), Image.LANCZOS), 50, 34, kat=12)
    return im


def miau(tekst):
    t = napis_im(tekst, 34, barwa=(255, 130, 180), obrys=0.1)
    w, h = t.width + 30, 70
    im = warstwa(w + 30, h + 40)
    im.alpha_composite(zaokr(w, h, 35, (255, 236, 244, 255), INK + (255,), 4), (10, 6))
    kolo(im, 22, h + 18, 9, (255, 236, 244), gr=3)
    kolo(im, 10, h + 32, 6, (255, 236, 244), gr=3)
    wstaw(im, t, 10 + w / 2, 6 + h / 2)
    return im


def dymek_info(tekst):
    """Dymek bazaru po E (stanowisko jeszcze zamknięte): niebieskoszary, z kłódką."""
    im = dymek_mowy(tekst, 24, 300, fill=(214, 228, 244), tekst_barwa=(40, 60, 96))
    kl = warstwa(46 * 3, 54 * 3)
    dk = ImageDraw.Draw(kl)
    dk.rounded_rectangle((10 * 3, 4 * 3, 36 * 3, 34 * 3), radius=13 * 3, outline=INK + (255,), width=6 * 3)
    dk.rounded_rectangle((3 * 3, 22 * 3, 43 * 3, 52 * 3), radius=7 * 3, fill=(255, 206, 52, 255), outline=INK + (255,), width=4 * 3)
    o = warstwa(im.width + 30, im.height + 20)
    o.alpha_composite(im, (30, 20))
    wstaw(o, kl.resize((46, 54), Image.LANCZOS), 34, 34, kat=-10)
    return o


def dymki():
    e = tlo_ekranu(120, 6)
    d = ImageDraw.Draw(e)
    wstaw(e, pigulka_im(P_ZOLTA, 620, 82, 'SPEECH BUBBLES - CANDY SKY', 40), 960, 62)
    tresc(d, 'Every bubble in the game today, redrawn in one style. Texts as in game data.', 960, 118, 24, kotw='mm', barwa=(230, 240, 255))

    def kol(x, y, im, nag, zrodlo, maks_h=230):
        s = min(1.0, maks_h / im.height, 350 / im.width)
        wstaw(e, im, x, y, s=s)
        dd = ImageDraw.Draw(e)
        yy = y + im.height * s / 2 + 22
        tyt(dd, nag, x, yy, 22, barwa=(255, 236, 140))
        dd.text((x, yy + 26), zrodlo, font=font('Fredoka.ttf', 16, 'SemiBold'), fill=(200, 215, 240), anchor='mm')

    # rząd 1: tabliczki NPC z powitaniem (swiat/npc_gra/zrodla/DaneNpc.luau)
    y1 = 290
    npc = [('Bolko', 'Innkeeper', 'Welcome to the tavern!', P_ZOLTA), ('Pionek', 'Game Master', 'Fancy a game of dice?', P_CZERW),
           ('Zefir', 'Mage', 'What do you seek, traveler?', P_FIOL), ('Radomir', 'Armorer', 'Good steel awaits!', P_NIEB),
           ('Jagoda', 'Pet Keeper', 'Hi! The pets are waiting.', P_ZIEL)]
    for i, (im_, ro, pw, wz) in enumerate(npc):
        kol(215 + i * 372, y1, tabliczka_npc(im_, ro, pw, wz), 'NPC: ' + ro.upper(), 'npc_gra/DaneNpc.luau (Karol)', 240)
    # rząd 2: wybuchy
    y2 = 600
    wyb = [(wybuch('OPEN!', 64, (255, 220, 70), (255, 255, 255)), 'GATE OPENS', 'brama_klodka/DaneBramy.luau (Karol)'),
           (wybuch('BOOM!', 64, (255, 150, 60), (255, 255, 255)), 'EGG CRACKS', 'src/client/JajkoKoroweClient.luau'),
           (wybuch('NEW PET!', 52, (255, 120, 190), (255, 255, 255), n=15, r=160), 'PET HATCHED', 'src/client/JajkoKoroweClient.luau'),
           (wybuch('ROAR!', 64, (255, 196, 50), (255, 120, 40), n=11), 'PET SHOW-OFF', 'pety_proba/DanePetow.luau (Karol)'),
           (miau('mew'), 'PET AFTER ROAR', 'pety_proba/DanePetow.luau (Karol)')]
    for i, (im_, nag, zr) in enumerate(wyb):
        kol(215 + i * 372, y2, im_, nag, zr, 200)
    # rząd 3: handlarz, scenka bramy, bazar
    y3 = 880
    r3 = [(szept('Pssst...'), 'MERCHANT WAGON', 'src/client/WozHandlarzaClient.luau'),
          (dymek_postaci('TAKE THIS KEY!', (255, 206, 52), (255, 160, 40), korona=True), 'KING GIVES THE KEY', 'brama_klodka/DaneBramy.luau (Karol)'),
          (dymek_postaci('GOT IT!', (110, 190, 255), (60, 150, 255)), 'CAT ANSWERS', 'brama_klodka/DaneBramy.luau (Karol)'),
          (dymek_postaci('GOOD LUCK!', (255, 206, 52), (90, 190, 90), korona=True), 'KING SAYS BYE', 'brama_klodka/DaneBramy.luau (Karol)'),
          (dymek_info('Mage: the shop is still closed.'), 'BAZAAR STALL AFTER E', 'miasteczko_bazar_gra (Karol)')]
    for i, (im_, nag, zr) in enumerate(r3):
        kol(215 + i * 372, y3, im_, nag, zr, 150)
    zapisz3(e, 'dymki')


# ============================================================ 3. JAJKO
JAJO = ikona_pl(os.path.join(repo, 'assets', 'processed', 'JajkaIkony2D', 'jajko_dzungli.png'), 440)
PET = ikona_pl(os.path.join(repo, 'assets', 'processed', 'PetyIkony2D', 'jaguarek.png'), 400)
RZ_K = KOLOR_RZ['legendary']


def tlo_jajka():
    p = os.path.join(RAP, 'r-20261126-165553-1a9c', 'zrzut_5.jpg')
    t = Image.open(p).convert('RGB')
    t = t.resize((1920, int(t.height * 1920 / t.width)), Image.LANCZOS)
    if t.height < 1080:
        t = t.resize((int(t.width * 1080 / t.height), 1080), Image.LANCZOS)
    x0 = (t.width - 1920) // 2
    y0 = (t.height - 1080) // 2
    t = t.crop((x0, y0, x0 + 1920, y0 + 1080)).filter(ImageFilter.GaussianBlur(16))
    return Image.alpha_composite(t.convert('RGBA'), Image.new('RGBA', (1920, 1080), (12, 20, 46, 165)))


# pęknięcia: łamane w obrębie jajka (współrzędne względne)
PEKNIECIA = [
    [(0.50, 0.30), (0.46, 0.38), (0.53, 0.44), (0.47, 0.52)],
    [(0.53, 0.44), (0.62, 0.47), (0.68, 0.43), (0.76, 0.48)],
    [(0.47, 0.52), (0.38, 0.49), (0.31, 0.55), (0.24, 0.51)],
    [(0.62, 0.47), (0.64, 0.58), (0.72, 0.62)],
    [(0.38, 0.49), (0.36, 0.40), (0.30, 0.36)],
]
ZYGZAK = [(0.0, 0.50), (0.12, 0.45), (0.24, 0.53), (0.36, 0.45), (0.48, 0.54), (0.60, 0.45), (0.72, 0.53), (0.84, 0.45), (1.0, 0.51)]


def jajo_z_peknieciami(ile):
    im = JAJO.copy()
    w, h = im.size
    dd = ImageDraw.Draw(im)
    for i, ln in enumerate(PEKNIECIA[:ile]):
        pts = [(x * w, y * h) for x, y in ln]
        dd.line(pts, fill=INK + (255,), width=13, joint='curve')
        dd.line(pts, fill=(255, 214, 90, 255), width=6, joint='curve')
        dd.line(pts, fill=(255, 255, 235, 255), width=2, joint='curve')
    a = np.array(im)
    a[..., 3] = np.minimum(a[..., 3], np.array(JAJO)[..., 3])
    return Image.fromarray(a, 'RGBA')


def polowki():
    im = jajo_z_peknieciami(5)
    w, h = im.size
    m = Image.new('L', (w, h), 0)
    pts = [(x * w, y * h) for x, y in ZYGZAK]
    ImageDraw.Draw(m).polygon([(0, 0), (w, 0)] + pts[::-1], fill=255)
    gora = im.copy()
    gora.putalpha(ImageChops.multiply(im.split()[3], m))
    dol = im.copy()
    dol.putalpha(ImageChops.multiply(im.split()[3], ImageChops.invert(m)))
    return gora, dol


JAJA_P = [jajo_z_peknieciami(k) for k in range(6)]
GORA, DOL = polowki()
TLO_J = tlo_jajka()
PROM_J = promienie(1400, 20, 0, (255, 214, 110), 190, 660)
PROM_J2 = promienie(1400, 10, 9, (255, 255, 255), 90, 600)
TYT_J = pigulka_im(P_ZIEL, 420, 80, 'JUNGLE EGG', 42)
NAPIS_RZ = napis_im('LEGENDARY!', 104, barwa=(255, 196, 50), obrys=0.08)
KONF_J = Konfetti(150, 960, 430, 1000, 21)
OKRUCHY = [(random.Random(i).uniform(0, 6.28), random.Random(i + 50).uniform(300, 700), random.Random(i + 90).uniform(8, 18)) for i in range(18)]
CZAS_J = 7.0


def karta_peta():
    k = karta_candy(760, 300, 40)
    d = ImageDraw.Draw(k)
    tyt(d, 'JAGUAR CUB', 380, 58, 58)
    pigulka_rz(k, 250, 122, 230, 50, 'legendary', 'LEGENDARY', 28)
    k.alpha_composite(zaokr(200, 50, 25, (26, 42, 82, 255), INK + (255,), 3), (410, 97))
    tyt(d, '2% CHANCE', 510, 123, 26, barwa=(255, 236, 140))
    k.alpha_composite(zaokr(680, 112, 24, (255, 255, 255, 200), (120, 170, 220, 255), 3), (40, 160))
    tyt(d, 'CALL OF THE JUNGLE', 380, 190, 30, barwa=(255, 196, 50))
    d.text((380, 228), '+20% Luck, +5% Fish and XP from fights', font=font('Fredoka.ttf', 25, 'SemiBold'), fill=CIEMNY, anchor='mm')
    d.text((380, 256), 'In the pet pen: +0.45 fish / s', font=font('Fredoka.ttf', 21, 'SemiBold'), fill=NIEB_TXT, anchor='mm')
    return k


KARTA_P = karta_peta()
NOWY = wybuch('NEW!', 44, (255, 90, 90), (255, 255, 255), n=11, r=80, kat=-8)
OK_G = pigulka_im(P_ZIEL, 220, 76, 'OK', 40)
AUTO_G = pigulka_im(P_NIEB, 300, 76, 'HATCH AGAIN', 34)


def klatka_j(t):
    e = TLO_J.copy()
    cx, cy = 960, 470
    # tytuł jajka
    a_t = wyj(zakres(t, 0.0, 0.4)) * (1 - zakres(t, 2.7, 3.0))
    wstaw(e, TYT_J, cx, 92, s=sprezyna(zakres(t, 0.0, 0.4)), alfa=a_t)
    # przed wykluciem: spadek, trzęsienie, pęknięcia
    if t < 2.75:
        spad = sprezyna(zakres(t, 0.0, 0.55))
        y = cy - 500 * (1 - wyj(zakres(t, 0.0, 0.45)))
        sila = zakres(t, 0.7, 2.6) ** 1.6
        kat = math.sin(t * 38) * 16 * sila if t > 0.7 else 0
        przes = math.sin(t * 47) * 12 * sila
        ile = min(5, int(zakres(t, 1.0, 2.5) * 6))
        jj = JAJA_P[ile]
        if t > 2.45:
            jj = Image.blend(jj, sylwetka(jj, (255, 255, 255)), zakres(t, 2.45, 2.75))
        wstaw(e, poswiata_im(JAJO, RZ_K, 26, 0.4 + 1.4 * sila), cx + przes, y, alfa=min(1, spad))
        sk = 1 + 0.06 * math.sin(t * 20) * sila
        wstaw(e, jj, cx + przes, y, sx=sk, sy=1 / sk, kat=kat)
        if t > 1.0:
            for i, (a, v, r) in enumerate(OKRUCHY[:8]):
                ph = ((t * 1.6) + i * 0.13) % 1.0
                if sila > 0.3:
                    gwiazdka(e, cx + math.cos(a) * (150 + 120 * ph), y + math.sin(a) * (180 + 100 * ph), 8 * (1 - ph) + 3, (255, 236, 160), 1 - ph)
    # błysk i połówki
    fl = max(0.0, 1 - abs(t - 2.8) / 0.25)
    if 2.75 <= t < 3.9:
        u = zakres(t, 2.75, 3.9)
        wstaw(e, GORA, cx - 260 * wyj(u), cy - 330 * wyj(u) + 400 * u * u, kat=40 * u, alfa=1 - u)
        wstaw(e, DOL, cx + 180 * wyj(u), cy + 120 * wyj(u) + 300 * u * u, kat=-25 * u, alfa=1 - u)
        for i, (a, v, r) in enumerate(OKRUCHY):
            x = cx + math.cos(a) * v * u
            yy = cy + math.sin(a) * v * u + 600 * u * u
            kolo(e, x, yy, max(2, int(r * (1 - u))), (120, 200, 90), gr=2)
    # promienie w barwie rzadkości i pet
    if t >= 2.75:
        a_p = wyj(zakres(t, 2.75, 3.1))
        uy = -90 * wyj(zakres(t, 4.2, 4.8))
        pr = PROM_J.rotate(t * 16, resample=Image.BILINEAR)
        wstaw(e, pr, cx, cy + uy, s=0.5 + 0.5 * wyj(zakres(t, 2.75, 3.3)), alfa=a_p)
        wstaw(e, PROM_J2.rotate(-t * 10, resample=Image.BILINEAR), cx, cy + uy, alfa=a_p * 0.8)
        s_p = sprezyna(zakres(t, 2.85, 3.35)) * (1 - 0.18 * wyj(zakres(t, 4.2, 4.8)))
        wstaw(e, poswiata_im(PET, (255, 226, 120), 30, 1.6), cx, cy + uy, s=s_p, alfa=a_p)
        bob = math.sin(t * 3.2) * 8 if t > 3.4 else 0
        wstaw(e, PET, cx, cy + uy + bob, s=s_p)
        rnd = random.Random(5)
        for i in range(16):
            a = rnd.uniform(0, 6.28)
            rr = rnd.uniform(220, 360)
            ph = (t * rnd.uniform(1.0, 2.0) + rnd.random()) % 1.0
            gwiazdka(e, cx + math.cos(a) * rr, cy + uy + math.sin(a) * rr * 0.75, 6 + 12 * math.sin(ph * math.pi), (255, 246, 200), math.sin(ph * math.pi) * a_p)
        # napis rzadkości
        s_n = sprezyna(zakres(t, 3.25, 3.65))
        yn = 150 if t < 4.2 else 150 - 40 * wyj(zakres(t, 4.2, 4.8))
        wstaw(e, NAPIS_RZ, cx, yn, s=s_n, kat=-3 + 2 * math.sin(t * 2.5))
        KONF_J.rysuj(e, t - 2.85)
    # karta peta
    tk = zakres(t, 4.3, 4.8)
    if tk > 0:
        yk = 1080 + 200 - (1080 + 200 - 860) * wyj(tk)
        wstaw(e, KARTA_P, cx, yk)
        wstaw(e, NOWY, cx + 360, yk - 140, s=sprezyna(zakres(t, 4.8, 5.15)), kat=12)
    tg = zakres(t, 5.1, 5.45)
    if tg > 0:
        s_g = sprezyna(tg)
        wstaw(e, OK_G, cx + 520, 1030, s=s_g)
        wstaw(e, AUTO_G, cx - 540, 1030, s=s_g)
    if fl > 0:
        e.alpha_composite(Image.new('RGBA', e.size, (255, 255, 255, int(235 * fl))))
    return e


def jajko():
    k = klatka_j(6.2)
    podpis_t = 'EGG HATCH (draft): egg drops > shakes and cracks > flash > shell flies off > rays in rarity colour > pet pops out > pet card with NEW!'
    k2 = k.copy()
    d = ImageDraw.Draw(k2)
    f = font('Fredoka.ttf', 20, 'SemiBold')
    tw = d.textlength(podpis_t, font=f)
    k2.alpha_composite(zaokr(int(tw + 40), 36, 18, (10, 18, 40, 170)), (int(960 - tw / 2 - 20), 6))
    d.text((960, 24), podpis_t, font=f, fill=(235, 242, 255), anchor='mm')
    zapisz3(k2, 'jajko')
    if FILM:
        kat = os.path.join(WYJ, 'jj_klatki')
        shutil.rmtree(kat, ignore_errors=True)
        os.makedirs(kat)
        n = int(CZAS_J * FPS)
        for i in range(n):
            klatka_j(i / FPS).convert('RGB').save(os.path.join(kat, 'k%04d.png' % i))
        ffmpeg_film(kat, 'jajko_animacja')


from PIL import ImageChops
REJ = {'levelup': levelup, 'dymki': dymki, 'jajko': jajko}
if 'test' in KTORE3:
    ts = [(klatka_lu, 0.6), (klatka_lu, 1.75), (klatka_lu, 3.7), (klatka_j, 1.9), (klatka_j, 2.95), (klatka_j, 3.4)]
    ark = Image.new('RGB', (1920, 720))
    for i, (fn, tt) in enumerate(ts):
        ark.paste(fn(tt).convert('RGB').resize((640, 360)), ((i % 3) * 640, (i // 3) * 360))
    ark.save(os.path.join(WYJ, '_test.jpg'), quality=85)
    KTORE3 = ['-']
for nazwa in ([x for x in KTORE3 if x in REJ] or ([] if KTORE3 == ['-'] else list(REJ))):
    REJ[nazwa]()
