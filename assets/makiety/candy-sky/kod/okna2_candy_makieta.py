# okna2_candy_makieta.py <arkusz_drzewka.png> <okno_eq.png> <tlo> <repo> <out> [ktore...]
# Makiety Candy Sky (Paweł 8.12): kuźnia (FORGE), ulepszanie ocen statystyk (UPGRADE, D-245 i D-247), koło ocen, enchanter, tablica questów,
# nakładka hazardzisty na planszy 3D, podpowiedzi interakcji, tabliczki wrogów, karta jajka.
# Układ każdego okna według dzisiejszej gry (zrzuty z Play 8.12). Liczby i nazwy to przykłady. Nic nie trafia do gry.
import sys, os, math
TU = os.path.dirname(os.path.abspath(__file__))
KTORE = sys.argv[6:]
sys.argv = sys.argv[:6]
_src = open(os.path.join(TU, 'indeks_candy_makieta.py'), encoding='utf-8').read()
exec(_src[:_src.index('# =====')])
_p = open(os.path.join(TU, 'pety_candy_makieta.py'), encoding='utf-8').read()
exec(_p[_p.index('IK = os.path.join'):_p.index('PETY = {')])      # ik(), wklej(), P_ZIEL, P_CZERW, guzik()
IK = os.path.join(TU, 'pety_candy', 'pety_ikony')
AP = os.path.join(repo, 'assets', 'processed')
PANEL, BRZEG, BIALY = (222, 240, 252, 255), (132, 178, 214, 255), (250, 253, 255, 255)
P_FIOL = przebarw(P_ZOLTA, dh=-94, ms=0.80, mv=0.90)
P_SZARA = przebarw(P_NIEB, ms=0.12, mv=0.86)
ZIEL, CZERW, ZOLTY = (74, 184, 78), (232, 78, 70), (255, 200, 46)
M = 18


def img(sciezka, bok):
    return ikona_pl(os.path.join(AP, sciezka), bok)


def karta(ob, x, y, w, h, fill=PANEL, r=24):
    ob.alpha_composite(zaokr(int(w), int(h), r, fill, BRZEG, 3), (int(x), int(y)))


def kolo(ob, cx, cy, r, fill, obrys=INK, gr=4):
    ob.alpha_composite(zaokr(2 * r, 2 * r, r, fill + (255,) if len(fill) == 3 else fill, obrys + (255,), gr), (int(cx - r), int(cy - r)))


def okno_z(tytul, zakladki=None, aktywna=None):
    ob = OKNO_PUSTE.copy()
    d = ImageDraw.Draw(ob)
    bx, by = wo(800, 92)
    tyt(d, tytul, bx, by, 62, maks=520)
    if zakladki:
        ph, x = 62, int(wo(70, 0)[0])
        for napis in zakladki:
            akt = napis == aktywna
            p = P_ZOLTA if akt else P_NIEB
            p = p.resize((int(ph * p.width / p.height * 0.92), ph), Image.LANCZOS)
            ob.alpha_composite(p, (x, int(pas_y - ph / 2)))
            tyt(d, napis, x + p.width / 2, pas_y, 28, barwa=(255, 255, 255) if akt else (214, 236, 252), maks=p.width - 30)
            x += p.width + 12
    return ob


def pasek(ob, x, y, w, h, ulamek, kolor=(98, 208, 86)):
    ob.alpha_composite(zaokr(w, h, h // 2, (26, 44, 88, 255), INK + (255,), 4), (int(x), int(y)))
    if ulamek > 0:
        fw = max(h - 8, int((w - 8) * ulamek))
        ob.alpha_composite(zaokr(fw, h - 8, (h - 8) // 2, kolor + (255,)), (int(x) + 4, int(y) + 4))


def przedmiot(ob, cx, cy, bok, rz, plik, znak=None, wybrany=False, zaklecie=None):
    if wybrany:
        ob.alpha_composite(zaokr(bok + 16, bok + 16, 22, ZOLTY + (255,), INK + (255,), 3), (int(cx - bok / 2 - 8), int(cy - bok / 2 - 8)))
    kafel(ob, cx, cy, bok, rz, img('IkonyPrzedmiotow/' + plik + '.png', int(bok * 0.72)), True)
    d = ImageDraw.Draw(ob)
    if znak:
        tyt(d, znak, cx + bok * 0.24, cy + bok * 0.28, bok * 0.24)
    if zaklecie:
        kolo(ob, cx + bok * 0.30, cy + bok * 0.28, int(bok * 0.17), zaklecie, gr=3)
        wklej(ob, ik('gwiazda', int(bok * 0.24)), cx + bok * 0.30, cy + bok * 0.28)


def nieznany(ob, cx, cy, bok, rz):
    ob.alpha_composite(ramka9(RAMKA[rz], bok, rz), (int(cx - bok / 2), int(cy - bok / 2)))
    w = int(bok * 0.70)
    ob.alpha_composite(zaokr(w, w, 14, (232, 242, 250, 255)), (int(cx - w / 2), int(cy - w / 2)))
    tyt(ImageDraw.Draw(ob), '?', cx, cy, bok * 0.5, barwa=KOLOR_RZ[rz], obrys=0.075)


def ryba(ob, cx, cy, bok):
    wklej(ob, img('Fish.png', bok), cx, cy)


def cena_ryby(ob, cx, cy, kwota, px, barwa=(255, 255, 255)):
    d = ImageDraw.Draw(ob)
    tw = d.textlength(kwota, font=font('LuckiestGuy.ttf', px))
    b = int(px * 1.25)
    x0 = cx - (tw + b + 6) / 2
    tyt(d, kwota, x0 + tw / 2, cy, px, barwa=barwa)
    ryba(ob, x0 + tw + 6 + b / 2, cy, b)


def tlo_ekranu(przyciemnij=70, rozmyj=4):
    t = Image.open(tlo_p).convert('RGB')
    tw, th = t.size
    t = t.crop((int(tw * 0.1), 0, int(tw * 0.9), th)).resize((1920, 1080), Image.LANCZOS).filter(ImageFilter.GaussianBlur(rozmyj))
    return Image.alpha_composite(t.convert('RGBA'), Image.new('RGBA', (1920, 1080), (8, 14, 30, przyciemnij)))


def zapisz(e, nazwa):
    e.convert('RGB').save(os.path.join(out, nazwa + '.jpg'), quality=92)
    print('zapisano', nazwa)


def koniczyna(ob, cx, cy, r):
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        kolo(ob, cx + dx * r * 0.52, cy + dy * r * 0.52, int(r * 0.62), (84, 200, 84), gr=3)
    kolo(ob, cx, cy, int(r * 0.3), (60, 170, 66), obrys=(60, 170, 66), gr=0)


X0, Y0, X1, Y1 = WN
WI, HI = X1 - X0, Y1 - Y0
BRON = [('common', 'kot_mag_kostur'), ('rare', 'kot_mag_las_kostur'), ('rare', 'zwiadowca_las_luk'), ('epic', 'kot_mag_bagno_kostur'),
        ('epic', 'rycerz_las_miecz')]
SKL = [('KuzniaSklKulaSlime', 'common', 1, 6), ('KuzniaSklGrzyb', 'common', 1, 3), ('KuzniaSklKiel', 'common', 1, 0),
       ('KuzniaSklMechTrolla', 'rare', 4, 2), ('KuzniaSklSerceGaju', 'legendary', 12, 0), ('KuzniaSklSluz', 'common', 1, 4),
       ('KuzniaSklPecherz', 'common', 1, 0), ('KuzniaSklKora', 'common', 1, 5), ('KuzniaSklKomin', 'rare', 4, 1),
       ('KuzniaSklPerla', 'legendary', 12, 0), ('KuzniaSklLisc', 'common', 1, 8), ('KuzniaSklLuska', 'common', 1, 2)]


# ============================================================ 21 kuźnia: FORGE
def kuznia():
    ob = okno_z('FORGE', ('FORGE', 'UPGRADE'), 'FORGE')
    d = ImageDraw.Draw(ob)
    wl, ws, wp = 470, 560, 490
    xl = X0 + (WI - wl - ws - wp - 2 * M) // 2
    xs, xp, y, h = xl + wl + M, xl + wl + ws + 2 * M, Y0 + M, HI - 2 * M
    for x, w in ((xl, wl), (xs, ws), (xp, wp)):
        karta(ob, x, y, w, h)
    # lewa: katalog WEAPONS / ARMOR
    for i, (n, wz) in enumerate((('WEAPONS', P_ZOLTA), ('ARMOR', P_NIEB))):
        guzik(ob, wz, xl + 125 + i * 220, y + 48, 200, 54, n, 24)
    rz_n = ['epic'] * 3 + ['epic', 'epic', 'legendary', 'legendary', 'legendary', 'legendary', 'legendary']
    for i in range(15):
        cx, cy = xl + 76 + (i % 4) * 106, y + 150 + (i // 4) * 106
        if i < len(BRON):
            przedmiot(ob, cx, cy, 96, BRON[i][0], BRON[i][1])
        else:
            nieznany(ob, cx, cy, 96, rz_n[i - len(BRON)])
    tresc(d, 'Found 5 / 15', xl + wl / 2, y + h - 34, 22, kotw='mm', barwa=NIEB_TXT)
    # środek: co kujemy, gniazda, szczęście, szanse, FORGE
    cx = xs + ws / 2
    syl = img('Kuznia/KuzniaSylMiecz.png', 190)
    wklej(ob, sylwetka(syl, (150, 186, 216)), cx, y + 120)
    tyt(d, '?', cx, y + 118, 92)
    tyt(d, 'FORGING: RANDOM WEAPON', cx, y + 240, 28, maks=ws - 40)
    gn = [('KuzniaSklKulaSlime', 3), ('KuzniaSklMechTrolla', 2), None, None]
    for i, g in enumerate(gn):
        gx = cx - 165 + i * 110
        ob.alpha_composite(ramka9(PUSTY, 96, 'pusty'), (int(gx - 48), y + 276))
        if g:
            wklej(ob, img('Kuznia/' + g[0] + '.png', 66), gx, y + 324)
            tyt(d, 'x%d' % g[1], gx + 24, y + 352, 22)
        else:
            tyt(d, '+', gx, y + 322, 40, barwa=(168, 206, 234), obrys=0.0)
    pasek(ob, cx - 190, y + 404, 400, 52, 11 / 192.0)
    koniczyna(ob, cx - 196, y + 430, 26)
    tyt(d, 'LUCK 11 / 192', cx + 20, y + 430, 26)
    for i, (rz, t) in enumerate((('common', '79%'), ('rare', '16%'), ('epic', '4.6%'), ('legendary', '0.4%'))):
        px = cx - 186 + i * 124
        ob.alpha_composite(zaokr(112, 38, 19, KOLOR_RZ[rz] + (255,), INK + (255,), 3), (int(px - 56), y + 478))
        tyt(d, t, px, y + 496, 21)
    tresc(d, '5 / 16  (min 4)', cx, y + 546, 22, kotw='mm', barwa=NIEB_TXT)
    guzik(ob, P_ZIEL, cx - 40, y + 630, 330, 92, 'FORGE', 44)
    kolo(ob, cx + 190, y + 630, 38, (64, 150, 232))
    tyt(d, '?', cx + 190, y + 632, 44)
    # prawa: składniki (LOOT)
    tyt(d, 'LOOT', xp + wp / 2, y + 48, 38)
    for i, (plik, rz, szcz, ile) in enumerate(SKL):
        cxs, cys = xp + 115 + (i % 3) * 130, y + 150 + (i // 3) * 138
        kafel(ob, cxs, cys, 118, rz, img('Kuznia/' + plik + '.png', 78), True)
        tyt(d, '+%d' % szcz, cxs - 30, cys - 36, 23, barwa=(120, 232, 110))
        tyt(d, 'x%d' % ile, cxs + 30, cys + 36, 23, barwa=(255, 255, 255) if ile else (190, 204, 220))
    ekran(ob, 'kuznia')


PRZEDM = [('rare', 'kot_mag_las_kostur', 'x2'), ('common', 'kot_mag_szata', 'x4'), ('epic', 'rycerz_las_miecz', None), ('common', 'kot_mag_las_szata', None),
          ('common', 'zwiadowca_luk', None), ('epic', 'kot_mag_bagno_szata', None), ('rare', 'zwiadowca_las_luk', None), ('common', 'kot_mag_kostur', None),
          ('epic', 'kot_mag_bagno_kostur', None), ('common', 'rycerz_miecz', None), ('common', 'zwiadowca_bagno_luk', None), ('common', 'kot_mag_dzungla_kostur', None),
          ('rare', 'rycerz_bagno_miecz', 'x2'), ('epic', 'rycerz_dzungla_miecz', None), ('common', 'zwiadowca_dzungla_luk', None), ('common', 'kot_mag_dzungla_szata', None)]
OCENY = ['F', 'D', 'C', 'B', 'A', 'S', 'SS', 'SSS']
KOL_OC = {'F': (150, 158, 172), 'D': (196, 138, 92), 'C': (98, 208, 110), 'B': (79, 170, 255), 'A': (190, 120, 255),
          'S': (255, 198, 60), 'SS': (255, 112, 58), 'SSS': (255, 240, 150)}
SZANSA_STOPNIA = {'F': 0.92, 'D': 0.82, 'C': 0.70, 'B': 0.55, 'A': 0.40, 'S': 0.28, 'SS': 0.18}   # pytanie 185 (propozycja)
LACZNIE = {'D': '92%', 'C': '75%', 'B': '53%', 'A': '29%', 'S': '12%', 'SS': '3.3%', 'SSS': '0.6%'}
TECZA = [(255, 110, 110), (255, 200, 90), (150, 235, 110), (100, 215, 255), (150, 140, 255), (240, 130, 255)]


def zeton(ob, cx, cy, r, ocena, przygas=False):
    """Okrągły żeton oceny: barwa oceny, tuszowy obrys, połysk, litera. SSS tęczowy."""
    k = 3
    R = r * k
    im = Image.new('RGBA', (2 * R, 2 * R), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    if ocena == 'SSS':
        gr = Image.new('RGB', (2 * R, 2 * R))
        dg = ImageDraw.Draw(gr)
        for x in range(2 * R):
            t = x / float(2 * R - 1) * (len(TECZA) - 1)
            i = min(int(t), len(TECZA) - 2)
            f = t - i
            dg.line((x, 0, x, 2 * R), fill=tuple(int(TECZA[i][c] * (1 - f) + TECZA[i + 1][c] * f) for c in range(3)))
        m = Image.new('L', (2 * R, 2 * R), 0)
        ImageDraw.Draw(m).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
        im.paste(gr, (0, 0), m)
        dd.ellipse((0, 0, 2 * R - 1, 2 * R - 1), outline=INK + (255,), width=max(3, r // 9) * k)
    else:
        dd.ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=KOL_OC[ocena] + (255,), outline=INK + (255,), width=max(3, r // 9) * k)
    dd.ellipse((R * 0.42, R * 0.24, R * 0.86, R * 0.50), fill=(255, 255, 255, 110))
    im = im.resize((2 * r, 2 * r), Image.LANCZOS)
    tyt(ImageDraw.Draw(im), ocena, r, r + 1, r * {1: 1.15, 2: 0.86, 3: 0.64}[len(ocena)])
    if przygas:
        al = im.split()[3].point(lambda v: int(v * 0.38))
        im.putalpha(al)
    wklej(ob, im, cx, cy)


def etykieta(ob, cx, cy, napis, fill, px=19):
    d = ImageDraw.Draw(ob)
    w = int(d.textlength(napis, font=font('LuckiestGuy.ttf', px))) + 26
    ob.alpha_composite(zaokr(w, px + 14, (px + 14) // 2, fill + (255,), INK + (255,), 3), (int(cx - w / 2), int(cy - (px + 14) / 2)))
    tyt(d, napis, cx, cy + 1, px)


def lista_przedmiotow(ob, x, y, w, h, naglowek, lista, wybrany=0, zaklecia=None):
    d = ImageDraw.Draw(ob)
    karta(ob, x, y, w, h)
    tyt(d, naglowek, x + w / 2, y + 48, 38, maks=w - 40)
    for i, (rz, plik, znak) in enumerate(lista):
        cx, cy = x + w / 2 - 174 + (i % 4) * 116, y + 150 + (i // 4) * 116
        przedmiot(ob, cx, cy, 104, rz, plik, znak, wybrany=(i == wybrany), zaklecie=(zaklecia or {}).get(i))


# ============================================================ 22 kuźnia: UPGRADE (oceny statystyk, D-245 i D-247)
STATY = [('C', 'Damage', 'DMG', 7), ('D', 'Intelligence', 'INT', 6), ('F', 'Strength', 'STR', 3)]
WYBR, CEL = 1, 'A'                                # ulepszamy INT (ocena D, 6) do oceny A (10)


def ulepszanie():
    ob = okno_z('UPGRADE', ('FORGE', 'UPGRADE'), 'UPGRADE')
    d = ImageDraw.Draw(ob)
    wl = 520
    wp = WI - wl - 3 * M
    xl, y, h = X0 + M, Y0 + M, HI - 2 * M
    xp = xl + wl + M
    lista_przedmiotow(ob, xl, y, wl, h, 'YOUR ITEMS', [(rz, pl, None) for rz, pl, _ in PRZEDM])
    karta(ob, xp, y, wp, h)
    # przedmiot na podeście
    px, py = xp + 180, y + 124
    for rr, hh, kol in ((150, 46, (150, 196, 232)), (134, 39, (196, 226, 248)), (118, 32, (236, 246, 254))):
        e = Image.new('RGBA', (rr * 2 * 3, hh * 2 * 3), (0, 0, 0, 0))
        ImageDraw.Draw(e).ellipse((0, 0, rr * 6 - 1, hh * 6 - 1), fill=kol + (255,), outline=INK + (255,), width=12)
        wklej(ob, e.resize((rr * 2, hh * 2), Image.LANCZOS), px, py + 108 - (150 - rr) * 0.9)
    przedmiot(ob, px, py, 150, 'rare', 'kot_mag_las_kostur')
    # nazwa i wybór statystyki
    sx, sw = xp + 370, wp - 400
    tyt(d, 'STICK WAND', sx, y + 44, 40, kotw='lm', barwa=(120, 190, 255), maks=sw - 230)
    tresc(d, '1. Pick a stat', sx + sw, y + 46, 22, kotw='rm', barwa=NIEB_TXT)
    for i, (oc, plik, skrot, wart) in enumerate(STATY):
        ry = y + 84 + i * 64
        wyb = i == WYBR
        if wyb:
            ob.alpha_composite(zaokr(sw + 12, 68, 26, ZOLTY + (255,), INK + (255,), 3), (int(sx - 6), int(ry - 6)))
        ob.alpha_composite(zaokr(sw, 56, 20, BIALY, BRZEG, 3), (int(sx), int(ry)))
        zeton(ob, sx + 38, ry + 28, 23, oc)
        wklej(ob, img('StatIkony/' + plik + '.png', 40), sx + 96, ry + 28)
        tyt(d, skrot, sx + 128, ry + 29, 30, kotw='lm')
        if wyb:
            tyt(d, '%d  >  10' % wart, sx + sw - 24, ry + 29, 30, kotw='rm', barwa=(130, 232, 120))
        else:
            tyt(d, str(wart), sx + sw - 24, ry + 29, 30, kotw='rm')
    # tor ocen: cel
    tresc(d, '2. Pick your goal', xp + 40, y + 288, 22, barwa=NIEB_TXT)
    tresc(d, 'total chance from F', xp + wp - 40, y + 288, 20, kotw='rm', barwa=NIEB_TXT)
    ty = y + 402
    xs_ = [xp + 76 + i * (wp - 152) / 7.0 for i in range(8)]
    ic = OCENY.index(CEL)
    ob.alpha_composite(zaokr(int(xs_[7] - xs_[0]), 16, 8, (196, 222, 244, 255)), (int(xs_[0]), int(ty - 8)))
    ob.alpha_composite(zaokr(int(xs_[ic] - xs_[0]), 16, 8, ZOLTY + (255,), INK + (255,), 3), (int(xs_[0]), int(ty - 8)))
    for i, oc in enumerate(OCENY):
        if i == ic:
            kolo(ob, xs_[i], ty, 52, ZOLTY)
        zeton(ob, xs_[i], ty, 40, oc, przygas=i > ic)
        if oc == 'F':
            tresc(d, 'start', xs_[i], ty + 64, 20, kotw='mm', barwa=NIEB_TXT)
        else:
            tyt(d, LACZNIE[oc], xs_[i], ty + 66, 24, barwa=(255, 255, 255) if i <= ic else (196, 214, 232))
    etykieta(ob, xs_[OCENY.index(STATY[WYBR][0])], ty - 58, 'NOW', (64, 150, 232))
    etykieta(ob, xs_[ic], ty - 70, 'GOAL', (240, 170, 30))
    # podsumowanie i przycisk
    ob.alpha_composite(zaokr(470, 96, 30, BIALY, BRZEG, 3), (int(xp + 40), int(y + 512)))
    wklej(ob, img('StatIkony/Intelligence.png', 50), xp + 84, y + 544)
    tyt(d, 'INT', xp + 118, y + 545, 32, kotw='lm')
    zeton(ob, xp + 228, y + 544, 24, 'D')
    tyt(d, '6', xp + 272, y + 545, 32)
    tyt(d, '>', xp + 312, y + 545, 30, barwa=(130, 232, 120))
    zeton(ob, xp + 358, y + 544, 24, 'A')
    tyt(d, '10', xp + 410, y + 545, 32, barwa=(130, 232, 120))
    tresc(d, '4 rolls in a row  -  29% to reach A', xp + 275, y + 588, 20, kotw='mm', barwa=CIEMNY)
    bx = xp + wp - 262
    guzik(ob, P_ZIEL, bx, y + 560, 440, 100, '', 10)
    tyt(d, 'UPGRADE', bx - 76, y + 558, 44)
    cena_ryby(ob, bx + 128, y + 558, '15', 36)
    # stopka: zasady
    ob.alpha_composite(zaokr(wp - 80, 54, 27, (226, 250, 224, 255), ZIEL + (255,), 3), (int(xp + 40), int(y + h - 72)))
    tresc(d, 'Every roll starts at F and costs 15 fish   -   a miss ends the roll   -   your item is never lost', xp + wp / 2, y + h - 45, 21, kotw='mm', barwa=(30, 96, 44))
    return ekran(ob, 'ulepszanie')


# ============================================================ 23 koło ocen (D-247)
def kolo_ulepszania():
    e = ulepszanie()
    e = Image.alpha_composite(e.filter(ImageFilter.GaussianBlur(3)), Image.new('RGBA', (1920, 1080), (10, 22, 48, 150)))
    d = ImageDraw.Draw(e)
    cx, cy, R = 960, 540, 208
    karta(e, cx - 420, 90, 840, 900, fill=(168, 211, 242, 255), r=44)
    e.alpha_composite(zaokr(840, 900, 44, (0, 0, 0, 0), INK + (255,), 6), (cx - 420, 90))
    guzik(e, P_ZOLTA, cx, 148, 440, 76, 'UPGRADING INT', 36)
    # tor ocen tej próby: F -> A, teraz D
    tor = OCENY[:OCENY.index(CEL) + 1]
    teraz = 1
    xs_ = [cx - 232 + i * 116 for i in range(len(tor))]
    e.alpha_composite(zaokr(int(xs_[-1] - xs_[0]), 14, 7, (214, 232, 248, 255), BRZEG, 3), (int(xs_[0]), 240 - 7))
    e.alpha_composite(zaokr(int(xs_[teraz] - xs_[0]), 14, 7, ZOLTY + (255,), INK + (255,), 3), (int(xs_[0]), 240 - 7))
    for i, oc in enumerate(tor):
        if i == teraz:
            kolo(e, xs_[i], 240, 40, ZOLTY)
        zeton(e, xs_[i], 240, 30, oc, przygas=i > teraz)
    etykieta(e, xs_[-1] + 78, 240, 'GOAL', (240, 170, 30))
    # koło: pasek trafienia = szansa stopnia D -> C
    k = 3
    w = Image.new('RGBA', (2 * (R + 40) * k, 2 * (R + 40) * k), (0, 0, 0, 0))
    dw = ImageDraw.Draw(w)
    c = (R + 40) * k
    dw.ellipse((c - (R + 16) * k, c - (R + 16) * k, c + (R + 16) * k, c + (R + 16) * k), fill=INK + (255,))
    dw.ellipse((c - (R + 8) * k, c - (R + 8) * k, c + (R + 8) * k, c + (R + 8) * k), fill=(250, 253, 255, 255))
    bb = (c - (R - 10) * k, c - (R - 10) * k, c + (R - 10) * k, c + (R - 10) * k)
    dw.arc(bb, 0, 360, fill=(196, 214, 232, 255), width=40 * k)
    szansa = SZANSA_STOPNIA[tor[teraz]]
    dw.arc(bb, -90, -90 + 360 * szansa, fill=KOL_OC[tor[teraz + 1]] + (255,), width=40 * k)
    for a_ in (-90, -90 + 360 * szansa):
        ar = math.radians(a_)
        dw.line((c + (R - 52) * k * math.cos(ar), c + (R - 52) * k * math.sin(ar), c + (R - 8) * k * math.cos(ar), c + (R - 8) * k * math.sin(ar)), fill=INK + (255,), width=4 * k)
    dw.ellipse((c - (R - 62) * k, c - (R - 62) * k, c + (R - 62) * k, c + (R - 62) * k), fill=(222, 240, 252, 255), outline=(132, 178, 214, 255), width=3 * k)
    aw = math.radians(-90 + 360 * 0.37)
    tx_, ty_ = c + (R + 6) * k * math.cos(aw), c + (R + 6) * k * math.sin(aw)
    nx, ny = math.cos(aw), math.sin(aw)
    px_, py_ = -ny, nx
    pts = [(tx_ - nx * 30 * k, ty_ - ny * 30 * k), (tx_ + nx * 34 * k + px_ * 26 * k, ty_ + ny * 34 * k + py_ * 26 * k), (tx_ + nx * 34 * k - px_ * 26 * k, ty_ + ny * 34 * k - py_ * 26 * k)]
    dw.polygon(pts, fill=ZOLTY + (255,))
    dw.line(pts + [pts[0]], fill=INK + (255,), width=4 * k, joint='curve')
    wklej(e, w.resize((2 * (R + 40), 2 * (R + 40)), Image.LANCZOS), cx, cy)
    tresc(d, 'GRADE', cx, cy - 104, 24, kotw='mm', barwa=NIEB_TXT)
    zeton(e, cx, cy - 26, 62, tor[teraz])
    tyt(d, '%d%%' % round(szansa * 100), cx, cy + 68, 44)
    tresc(d, 'CHANCE', cx, cy + 104, 20, kotw='mm', barwa=NIEB_TXT)
    # dół: rolka, statystyka, koszt
    e.alpha_composite(zaokr(700, 70, 35, BIALY, BRZEG, 3), (cx - 350, 800))
    tyt(d, 'ROLL 2 / 4', cx - 240, 836, 30)
    wklej(e, img('StatIkony/Intelligence.png', 46), cx - 96, 835)
    tyt(d, 'INT', cx - 66, 836, 30, kotw='lm')
    zeton(e, cx + 24, 835, 21, 'D')
    tyt(d, '6  >  7', cx + 96, 836, 30, barwa=(130, 232, 120))
    cena_ryby(e, cx + 262, 836, '15', 32)
    for i, (t, kol) in enumerate((('HIT = GRADE UP', ZIEL), ('MISS = ROLL ENDS, ITEM SAFE', (64, 150, 232)))):
        bx = cx - 205 + i * 410
        e.alpha_composite(zaokr(390, 54, 27, kol + (255,), INK + (255,), 4), (bx - 195, 898))
        tyt(d, t, bx, 925, 23, maks=360)
    zapisz(e, 'kolo_ulepszania')


# ============================================================ 24 enchanter
def enchanter():
    ob = okno_z('ENCHANTER')
    d = ImageDraw.Draw(ob)
    wl = 520
    wp = WI - wl - 3 * M
    xl, y, h = X0 + M, Y0 + M, HI - 2 * M
    xp = xl + wl + M
    bronie = [p for p in PRZEDM if 'szata' not in p[1]][:13]
    bronie = [(rz, pl, None) for rz, pl, _ in bronie]
    lista_przedmiotow(ob, xl, y, wl, h, 'YOUR WEAPONS', bronie, zaklecia={0: (255, 140, 40), 2: (255, 140, 40), 5: (96, 200, 90)})
    karta(ob, xp, y, wp, h, fill=(236, 230, 255, 255))
    ob.alpha_composite(zaokr(250, 40, 20, (226, 250, 224, 255), ZIEL + (255,), 3), (int(xp + 30), int(y + 26)))
    tyt(d, 'WEAPONS ONLY', xp + 155, y + 46, 20, barwa=(120, 220, 110))
    # krąg runiczny na okrągłym stole
    cx, cy = xp + wp / 2, y + 250
    k = 3
    st = Image.new('RGBA', (760 * k, 400 * k), (0, 0, 0, 0))
    ds = ImageDraw.Draw(st)
    ds.ellipse((20 * k, 70 * k, 740 * k, 390 * k), fill=(150, 120, 214, 255), outline=INK + (255,), width=5 * k)
    ds.ellipse((20 * k, 30 * k, 740 * k, 350 * k), fill=(196, 176, 246, 255), outline=INK + (255,), width=5 * k)
    tur = (64, 222, 214, 255)
    for rx, ry, gw in ((250, 118, 7), (210, 98, 4), (120, 56, 4)):
        ds.ellipse(((380 - rx) * k, (190 - ry) * k, (380 + rx) * k, (190 + ry) * k), outline=tur, width=gw * k)
    pk = [(380 + 210 * math.cos(math.radians(a)), 190 + 98 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    for tr in ((0, 2, 4), (1, 3, 5)):
        ds.line([(pk[i][0] * k, pk[i][1] * k) for i in tr] + [(pk[tr[0]][0] * k, pk[tr[0]][1] * k)], fill=tur, width=4 * k)
    for i in range(18):
        a = math.radians(i * 20)
        ds.line(((380 + 222 * math.cos(a)) * k, (190 + 104 * math.sin(a)) * k, (380 + 240 * math.cos(a)) * k, (190 + 112 * math.sin(a)) * k), fill=tur, width=4 * k)
    wklej(ob, st.resize((760, 400), Image.LANCZOS), cx, cy)
    wklej(ob, img('IkonyPrzedmiotow/kot_mag_las_kostur.png', 250).rotate(-18, resample=Image.BICUBIC, expand=True), cx, cy - 30)
    tyt(d, 'STICK WAND', cx, y + 480, 44, barwa=(120, 190, 255))
    tresc(d, 'Flame I: burn on 25% of hits   -   a new spell replaces it', cx, y + 530, 24, kotw='mm', barwa=CIEMNY)
    guzik(ob, P_FIOL, cx - 90, y + 632, 400, 104, 'ENCHANT', 48)
    kolo(ob, cx + 190, y + 632, 42, (64, 150, 232))
    tyt(d, '?', cx + 190, y + 634, 48)
    kolo(ob, cx + 290, y + 632, 42, (158, 92, 226))
    k = 3                                                                            # ksiega zaklec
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
    wklej(ob, ks.resize((60, 48), Image.LANCZOS), cx + 290, y + 632)
    ekran(ob, 'enchanter')


# ============================================================ 25 tablica questów
QUESTY = [('FOREST PATROL', 'Win fights', 2, 5, '+200', 'ryba', 'UNTRACK'), ('EGG HUNTER', 'Hatch eggs', 3, 3, '+300', 'ryba', 'CLAIM'),
          ('LUCKY ROLL', 'Roll the dice', 0, 5, '+150', 'ryba', 'TRACK'), ('FISH MARKET', 'Earn fish', 210, 500, '+3', 'gem', 'TRACK'),
          ('STUDENT', 'Buy skill tree upgrades', 1, 1, '+2', 'gem', 'DONE')]


def questy():
    ob = okno_z('QUEST BOARD')
    d = ImageDraw.Draw(ob)
    wl = 330
    xl, y, h = X0 + M, Y0 + M, HI - 2 * M
    xp, wp = xl + wl + M, WI - wl - 3 * M
    karta(ob, xl, y, wl, h)
    for i, (n, plik, akt) in enumerate((('DAILY', 'QuestIkonaDzienne', True), ('GOALS', 'QuestIkonaOsiagniecia', False))):
        ty = y + 26 + i * 220
        ob.alpha_composite(zaokr(wl - 52, 200, 30, (255, 214, 86, 255) if akt else (150, 200, 240, 255), INK + (255,), 5), (int(xl + 26), int(ty)))
        ob.alpha_composite(zaokr(wl - 84, 8, 4, (255, 240, 170, 255) if akt else (200, 228, 250, 255)), (int(xl + 42), int(ty + 12)))
        wklej(ob, img('OknoQuestow/' + plik + '.png', 104), xl + wl / 2, ty + 82)
        tyt(d, n, xl + wl / 2, ty + 164, 34, barwa=(255, 255, 255) if akt else (226, 242, 254))
    ob.alpha_composite(zaokr(wl - 52, 60, 30, BIALY, BRZEG, 3), (int(xl + 26), int(y + 480)))
    tyt(d, 'TRACKED 1 / 3', xl + wl / 2, y + 510, 27)
    tresc(d, 'New quests in 1:11:23', xl + wl / 2, y + 580, 22, kotw='mm', barwa=NIEB_TXT)
    rh = (h - 4 * 12) // 5
    for i, (n, opis, p, cel, nag, wal, stan) in enumerate(QUESTY):
        ry = y + i * (rh + 12)
        karta(ob, xp, ry, wp, rh, fill=BIALY if stan != 'DONE' else (236, 242, 248, 255))
        kolo(ob, xp + 76, ry + rh / 2, 50, (255, 214, 86) if stan != 'DONE' else (196, 208, 222))
        wklej(ob, img('OknoQuestow/QuestIkonaDzienne.png', 70), xp + 76, ry + rh / 2)
        tyt(d, n, xp + 150, ry + 34, 34, kotw='lm', maks=520)
        tresc(d, opis, xp + 152, ry + 72, 22, barwa=CIEMNY)
        pasek(ob, xp + 152, ry + rh - 40, 330, 26, min(1.0, p / float(cel)), (98, 208, 86) if p < cel else (255, 200, 46))
        tyt(d, '%d / %d' % (p, cel), xp + 550, ry + rh - 27, 24, maks=120)
        tyt(d, nag, xp + wp - 420, ry + rh / 2, 40, barwa=(255, 212, 80), kotw='rm')
        wklej(ob, img('Fish.png' if wal == 'ryba' else 'Gem.png', 58), xp + wp - 378, ry + rh / 2)
        wz = {'TRACK': P_ZIEL, 'UNTRACK': P_NIEB, 'CLAIM': P_ZOLTA, 'DONE': P_SZARA}[stan]
        guzik(ob, wz, xp + wp - 170, ry + rh / 2, 280, 78, stan, 34, ikona=ik('ptaszek', 34) if stan == 'DONE' else None)
    ekran(ob, 'questy')


def kostka(bok):
    k = 3
    im = Image.new('RGBA', (bok * k, bok * k), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, bok * k - 1, bok * k - 1), radius=int(bok * 0.22 * k), fill=(255, 255, 255, 255), outline=INK + (255,), width=4 * k)
    for px, py in ((0.28, 0.28), (0.72, 0.28), (0.5, 0.5), (0.28, 0.72), (0.72, 0.72)):
        r = bok * 0.085 * k
        dd.ellipse((px * bok * k - r, py * bok * k - r, px * bok * k + r, py * bok * k + r), fill=INK + (255,))
    return im.resize((bok, bok), Image.LANCZOS).rotate(-8, resample=Image.BICUBIC, expand=True)


# ============================================================ 26 hazardzista: nakładka na planszę 3D
def hazardzista():
    zr = Image.open(os.path.join(repo, 'panel', 'dane', 'raporty', 'r-20261127-211144-b92f', 'zrzut_1.jpg')).convert('RGB')
    e = zr.crop((820, 444, 1586, 875)).resize((1920, 1080), Image.LANCZOS).convert('RGBA')

    def lata(cel, zrodlo):                                   # stare tabliczki zakryte faktura z sasiedztwa
        w_, h_ = cel[2] - cel[0], cel[3] - cel[1]
        kaw = e.crop(zrodlo).resize((w_, h_), Image.LANCZOS)
        m = Image.new('L', (w_, h_), 0)
        ImageDraw.Draw(m).rounded_rectangle((14, 14, w_ - 15, h_ - 15), radius=24, fill=255)
        e.paste(kaw, (cel[0], cel[1]), m.filter(ImageFilter.GaussianBlur(9)))
    lata((0, 8, 624, 236), (0, 600, 624, 828))
    lata((1610, 104, 1920, 270), (1610, 290, 1920, 456))
    lata((1462, 566, 1920, 946), (1480, 290, 1920, 560))
    d = ImageDraw.Draw(e)
    guzik(e, P_ZOLTA, 250, 96, 420, 84, 'GAME MASTER', 40)
    guzik(e, P_NIEB, 180, 176, 220, 56, 'BOARD 1', 26)
    guzik(e, P_CZERW, 1750, 96, 280, 84, 'LEAVE', 38, ikona=ik('strzalka', 40).transpose(Image.FLIP_LEFT_RIGHT))
    # cena rzutu i ROLL
    e.alpha_composite(zaokr(420, 76, 38, BIALY, INK + (255,), 5), (1460, 720))
    ryba(e, 1508, 758, 60)
    tyt(d, 'FREE ROLL', 1700, 758, 36, barwa=(130, 232, 120))
    guzik(e, P_ZIEL, 1670, 900, 440, 150, '', 10)
    wklej(e, kostka(104), 1540, 896)
    tyt(d, 'ROLL', 1730, 896, 76)
    tyt(d, 'NEXT FREE ROLL IN 3:59:12', 1670, 1008, 22)
    zapisz(e, 'hazardzista')


def tabliczka(e, cx, cy, klawisz, akcja, nazwa, rodzaj='klawisz', postep=0.0):
    d = ImageDraw.Draw(e)
    f = font('LuckiestGuy.ttf', 40)
    tw = int(d.textlength(akcja, font=f))
    w, h = tw + 150, 86
    cien = zaokr(w, h, h // 2, (8, 14, 30, 90)).filter(ImageFilter.GaussianBlur(4))
    e.alpha_composite(cien, (int(cx - w / 2), int(cy - h / 2 + 8)))
    e.alpha_composite(zaokr(w, h, h // 2, BIALY, INK + (255,), 5), (int(cx - w / 2), int(cy - h / 2)))
    kx = cx - w / 2 + 50
    if rodzaj == 'dotyk':
        kolo(e, kx, cy, 32, (255, 214, 86))
        wklej(e, ik('lapa', 38), kx, cy)
    elif rodzaj == 'pad':
        kolo(e, kx, cy, 32, (64, 150, 232))
        tyt(d, klawisz, kx, cy + 1, 36)
    else:
        e.alpha_composite(zaokr(62, 62, 16, (255, 214, 86, 255), INK + (255,), 4), (int(kx - 31), int(cy - 31)))
        e.alpha_composite(zaokr(44, 7, 3, (255, 240, 170, 255)), (int(kx - 22), int(cy - 24)))
        tyt(d, klawisz, kx, cy + 2, 38)
    if postep > 0:                                                                   # przytrzymanie: pierścień postępu
        k = 3
        p = Image.new('RGBA', (92 * k, 92 * k), (0, 0, 0, 0))
        dp = ImageDraw.Draw(p)
        dp.arc((4 * k, 4 * k, 88 * k, 88 * k), 0, 360, fill=(196, 222, 244, 255), width=9 * k)
        dp.arc((4 * k, 4 * k, 88 * k, 88 * k), -90, -90 + 360 * postep, fill=(98, 208, 86, 255), width=9 * k)
        wklej(e, p.resize((92, 92), Image.LANCZOS), kx, cy)
    tyt(d, akcja, kx + 48 + tw / 2, cy + 1, 40)
    nw = int(d.textlength(nazwa, font=font('LuckiestGuy.ttf', 24))) + 44
    wklej(e, pigulka(P_NIEB, nw, 42), cx, cy - h / 2 - 16)
    tyt(d, nazwa, cx, cy - h / 2 - 17, 24)


# ============================================================ 27 podpowiedzi interakcji
def podpowiedzi():
    e = tlo_ekranu(40, 3)
    d = ImageDraw.Draw(e)
    guzik(e, P_ZOLTA, 960, 90, 560, 80, 'INTERACTION PROMPTS', 36)
    probki = [(480, 330, 'E', 'PLAY', 'GAME MASTER', 'klawisz', 0, 'KEYBOARD'), (1440, 330, 'E', 'QUESTS', 'QUEST BOARD', 'klawisz', 0, 'KEYBOARD'),
              (480, 600, 'E', 'HATCH', 'FOREST EGG', 'klawisz', 0.62, 'HOLD (progress ring)'), (1440, 600, 'E', 'FORGE', 'BLACKSMITH', 'klawisz', 0, 'KEYBOARD'),
              (480, 870, '', 'ENCHANT', 'ENCHANTER', 'dotyk', 0, 'TOUCH (tap the plate)'), (1440, 870, 'X', 'SHOP', 'MERCHANT CART', 'pad', 0, 'GAMEPAD')]
    for cx, cy, kl, ak, nz, rodz, post, podpis in probki:
        tabliczka(e, cx, cy, kl, ak, nz, rodz, post)
        tresc(d, podpis, cx, cy + 84, 22, kotw='mm', barwa=(255, 255, 255))
    zapisz(e, 'podpowiedzi')


def korona(bok):
    k = 4
    im = Image.new('RGBA', (bok * k, bok * k), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    b = bok * k
    pts = [(0.08 * b, 0.82 * b), (0.08 * b, 0.28 * b), (0.30 * b, 0.52 * b), (0.5 * b, 0.14 * b), (0.70 * b, 0.52 * b), (0.92 * b, 0.28 * b), (0.92 * b, 0.82 * b)]
    dd.polygon(pts, fill=(255, 206, 60, 255))
    dd.line(pts + [pts[0]], fill=INK + (255,), width=int(0.08 * b), joint='curve')
    return im.resize((bok, bok), Image.LANCZOS)


def w_ramce(im, bok, r=34):
    im = im.resize((bok, bok), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', (bok * 2, bok * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, bok * 2 - 1, bok * 2 - 1), radius=r * 2, fill=255)
    wy = Image.new('RGBA', (bok, bok), (0, 0, 0, 0))
    wy.paste(im, (0, 0), m.resize((bok, bok), Image.LANCZOS))
    wy.alpha_composite(zaokr(bok, bok, r, (0, 0, 0, 0), INK + (255,), 6))
    return wy


def tabliczka_wroga(e, cx, cy, nazwa, lv, ranga=None, grozny=False):
    d = ImageDraw.Draw(e)
    wz = {None: P_NIEB, 'RARE': P_ZOLTA, 'BOSS': P_FIOL}[ranga]
    nw = max(260, int(d.textlength(nazwa, font=font('LuckiestGuy.ttf', 32))) + 70)
    wklej(e, pigulka(wz, nw, 60), cx, cy)
    tyt(d, nazwa, cx, cy - 1, 32)
    el = []
    if ranga:
        el.append(('ranga', 150))
    el.append(('lv', 116))
    el.append(('miecze', 54))
    x = cx - (sum(w for _, w in el) + 10 * (len(el) - 1)) / 2
    yy = cy + 56
    for co, w in el:
        if co == 'ranga':
            kol = (255, 200, 46) if ranga == 'RARE' else (158, 92, 226)
            e.alpha_composite(zaokr(w, 42, 21, kol + (255,), INK + (255,), 4), (int(x), int(yy - 21)))
            wklej(e, ik('gwiazda', 28) if ranga == 'RARE' else korona(30), x + 26, yy)
            tyt(d, ranga, x + 92, yy, 24)
        elif co == 'lv':
            e.alpha_composite(zaokr(w, 42, 21, (CZERW if grozny else (250, 253, 255)) + (255,), INK + (255,), 4), (int(x), int(yy - 21)))
            tyt(d, 'LV %d' % lv, x + w / 2, yy, 25, barwa=(255, 255, 255))
        else:
            wklej(e, img('EnemyFightSwords.png', 54), x + w / 2, yy)
        x += w + 10


# ============================================================ 28 tabliczki nad wrogami
def wrogowie():
    e = tlo_ekranu(40, 3)
    d = ImageDraw.Draw(e)
    guzik(e, P_ZOLTA, 960, 90, 520, 80, 'ENEMY NAMEPLATES', 36)
    probki = [(300, 'FOREST SLIME', 3, None, False, 'lesny_slime', 'Normal'), (740, 'THORN WOLF', 7, 'RARE', False, 'cierniowy_wilk', 'Rare'),
              (1180, 'FOREST TROLL', 12, 'BOSS', False, 'lesny_troll', 'Boss (guardian)'), (1620, 'MUSHROOMER', 21, None, True, 'muchomornik', 'Level 3+ above yours: red')]
    for cx, nz, lv, rg, gr, portret, podpis in probki:
        tabliczka_wroga(e, cx, 330, nz, lv, rg, gr)
        try:
            wklej(e, w_ramce(Image.open(os.path.join(AP, 'PortretyPotworow', portret + '.png')), 300), cx, 640)
        except Exception as bl:
            print('brak portretu', portret, bl)
        tresc(d, podpis, cx, 870, 24, kotw='mm', barwa=(255, 255, 255))
    tresc(d, 'Name pill + rank + level + crossed swords: same parts as today, new Candy Sky skin', 960, 980, 24, kotw='mm', barwa=(255, 255, 255))
    zapisz(e, 'wrogowie')


PETY_J = [('zoledziak', 'ACORNY', 'common', 'Gatherer: +2% fish from loot', '50%'), ('mchowy_slimak', 'MOSSY SNAIL', 'uncommon', 'Shell: +3% ARM', '25%'),
          ('lisciolis', 'LEAF FOX', 'rare', 'Fox Cunning: +15% DEX and LUCK', '15%'), ('swietlikowka', 'GLOW OWL', 'epic', 'Firefly Glow: +20% INT, +5% XP', '8%'),
          ('jelonek_gaju', 'GROVE FAWN', 'legendary', 'Crystal Antlers: +20% STR, +5% loot', '2%')]


# ============================================================ 29 karta petów nad jajkiem
def jajko():
    e = tlo_ekranu(40, 3)
    d = ImageDraw.Draw(e)
    w, h = 640, 880
    x, y = 960 - w // 2, 130
    e.alpha_composite(zaokr(w, h, 40, (8, 14, 30, 90)).filter(ImageFilter.GaussianBlur(6)), (x, y + 10))
    e.alpha_composite(zaokr(w, h, 40, (168, 211, 242, 255), INK + (255,), 6), (x, y))
    e.alpha_composite(zaokr(w - 36, h - 196, 28, BIALY, BRZEG, 3), (x + 18, y + 66))
    guzik(e, P_ZOLTA, 960, y + 8, 400, 84, 'FOREST EGG', 40)
    rh = (h - 196 - 24) / 5.0
    for i, (plik, nazwa, rz, um, sz) in enumerate(PETY_J):
        ry = y + 78 + i * rh
        if i:
            d.line((x + 40, ry, x + w - 40, ry), fill=(206, 228, 246, 255), width=3)
        kafel(e, x + 96, ry + rh / 2, 112, rz, img('PetyIkony2D/' + plik + '.png', 84), True)
        tyt(d, nazwa, x + 170, ry + rh / 2 - 22, 32, kotw='lm', barwa=KOLOR_RZ[rz] if rz != 'common' else (255, 255, 255), maks=300)
        tresc(d, um, x + 172, ry + rh / 2 + 22, 20, barwa=CIEMNY)
        tyt(d, sz, x + w - 52, ry + rh / 2, 40, kotw='rm')
    by = y + h - 68
    e.alpha_composite(zaokr(70, 70, 18, (255, 214, 86, 255), INK + (255,), 4), (x + 44, int(by - 35)))
    tyt(d, 'E', x + 79, by + 2, 42)
    guzik(e, P_ZIEL, x + w - 240, by, 400, 88, '', 10)
    tyt(d, 'HATCH', x + w - 310, by - 1, 40)
    cena_ryby(e, x + w - 140, by - 1, '300', 38)
    zapisz(e, 'jajko')


WSZYSTKIE = {'kuznia': kuznia, 'ulepszanie': ulepszanie, 'kolo': kolo_ulepszania, 'enchanter': enchanter, 'questy': questy,
             'hazardzista': hazardzista, 'podpowiedzi': podpowiedzi, 'wrogowie': wrogowie, 'jajko': jajko}
for n in (KTORE or list(WSZYSTKIE)):
    WSZYSTKIE[n]()
