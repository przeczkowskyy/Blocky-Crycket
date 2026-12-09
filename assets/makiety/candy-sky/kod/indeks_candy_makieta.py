# indeks_candy_makieta.py <arkusz_drzewka.png> <okno_eq.png> <tlo_gry.jpg> <repo> <out>
# Makieta okna Index w stylu Candy Sky, zakładki ITEMS (zestawy Wojownika, Bagno) i PETS (15 petów, trzy jajka).
# Bez nowej generacji: okno, baner, X i pigułki z arkusza drzewka; ramki rzadkości i puste sloty z arkusza ekwipunku;
# ikony zbroi i broni z assets/processed; pety wycięte z plansz podglądu Karola (indeks_pety_wytnij.py). Nic nie trafia do gry.
import sys, os, io, math
TU = os.path.dirname(os.path.abspath(__file__))
ark_p, eq_p, tlo_p, repo, out = sys.argv[1:6]
sys.argv = [sys.argv[0], ark_p, tlo_p, repo, out]
exec(open(os.path.join(TU, '_dz_glowa.py'), encoding='utf-8').read())     # części arkusza, okno z banerem, font(), tyt(), tresc(), wo(), WN
from PIL import ImageChops

GRANAT, NIEB_TXT = (30, 52, 86), (78, 122, 172)
OKNO_PUSTE = okno.copy()
OKNO_PUSTE.paste(Image.new('RGBA', okno.size, (250, 253, 255, 255)), (0, 0), maska_wn)     # białe wnętrze jak plecak w ekwipunku
X0, Y0, X1, Y1 = WN
pas_y = wo(0, 128)[1]

# ---------- części z arkusza ekwipunku ----------
eq = Image.open(eq_p).convert('RGB')
SE = eq.width / 1600.0


def z_eq(x0, y0, x1, y1):
    r = eq.crop((int(x0 * SE), int(y0 * SE), int(x1 * SE), int(y1 * SE))).convert('RGBA')
    b = np.asarray(r.convert('RGB')).astype(np.int16)
    e, _n = ndimage.label(b.min(axis=2) > 236)
    rog = set(int(e[y, x]) for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1)) if e[y, x])
    t = ndimage.binary_dilation(np.isin(e, list(rog)), iterations=1)
    r.putalpha(Image.fromarray((~t).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(0.7)))
    return r.crop(r.getbbox())


RAMKA = {n: z_eq(cx - 55, 304, cx + 55, 416) for n, cx in
         (('common', 787), ('uncommon', 901), ('rare', 1016), ('epic', 1131), ('legendary', 1246), ('unique', 1361))}
PUSTY = z_eq(787 - 55, 421, 787 + 55, 533)
KOLOR_RZ = {'common': (128, 138, 152), 'uncommon': (58, 168, 72), 'rare': (44, 132, 226), 'epic': (158, 92, 226),
            'legendary': (232, 150, 22), 'unique': (226, 72, 150)}


def zaokr(w, h, r, fill, outline=None, gr=0):
    """Zaokrąglony prostokąt z wygładzonym brzegiem (rysowany 3× większy)."""
    k_ = 3
    im = Image.new('RGBA', (w * k_, h * k_), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * k_ - 1, h * k_ - 1), radius=r * k_, fill=fill, outline=outline, width=gr * k_)
    return im.resize((w, h), Image.LANCZOS)


def pigulka(im, w, h):
    """Pigułka z arkusza rozciągnięta do szerokości w: końce bez zniekształcenia, środek rozciągnięty."""
    p = im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)
    kap = min(p.width // 2 - 2, int(h * 0.62))
    o = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    o.paste(p.crop((0, 0, kap, h)), (0, 0))
    o.paste(p.crop((kap, 0, p.width - kap, h)).resize((max(1, w - 2 * kap), h), Image.LANCZOS), (kap, 0))
    o.paste(p.crop((p.width - kap, 0, p.width, h)), (w - kap, 0))
    return o


def przebarw(im, dh=0.0, ms=1.0, mv=1.0):
    h = np.asarray(im.convert('RGB').convert('HSV')).astype(np.float32)
    m = h[..., 2] > 70
    h[..., 0][m] = (h[..., 0][m] + dh) % 256
    h[..., 1][m] = np.clip(h[..., 1][m] * ms, 0, 255)
    h[..., 2][m] = np.clip(h[..., 2][m] * mv, 0, 255)
    w = Image.fromarray(h.astype(np.uint8), 'HSV').convert('RGBA')
    w.putalpha(im.getchannel('A'))
    return w


def ikona_pl(sciezka, bok):
    im = Image.open(sciezka).convert('RGBA')
    im = im.crop(im.getbbox())
    im.thumbnail((bok, bok), Image.LANCZOS)
    return im


def sylwetka(im, barwa, alfa=255):
    s = Image.new('RGBA', im.size, barwa + (0,))
    s.putalpha(im.getchannel('A').point(lambda v: v * alfa // 255))
    return s


WZORZEC = 68          # ramka rysowana tak, jak wyglądałaby na kafelku 68 px (obwódka ok. 5 px) — potem rozciągana do rozmiaru kafelka
_ram = {}


def ramka9(im, bok, klucz):
    """Ramka z arkusza w stałej grubości: rogi i obwódka w skali wzorca, środek i boki rozciągnięte (9 pól)."""
    if (klucz, bok) in _ram:
        return _ram[(klucz, bok)]
    m = im.resize((WZORZEC, WZORZEC), Image.LANCZOS)
    r_ = int(WZORZEC * 0.34)
    o = Image.new('RGBA', (bok, bok), (0, 0, 0, 0))
    ciecia_zr = [(0, r_), (r_, WZORZEC - r_), (WZORZEC - r_, WZORZEC)]
    ciecia_do = [(0, r_), (r_, bok - r_), (bok - r_, bok)]
    for (sy0, sy1), (dy0, dy1) in zip(ciecia_zr, ciecia_do):
        for (sx0, sx1), (dx0, dx1) in zip(ciecia_zr, ciecia_do):
            o.paste(m.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS), (dx0, dy0))
    _ram[(klucz, bok)] = o
    return o


def kafel(ob, cx, cy, bok, rzadkosc, ikona_im, znaleziony, barwa_syl=(150, 186, 216)):
    """Kafelek kolekcji: znaleziony = ramka w kolorze rzadkości z ikoną; nieznaleziony = pusty slot, sylwetka i pytajnik."""
    rm = ramka9(RAMKA[rzadkosc], bok, rzadkosc) if znaleziony else ramka9(PUSTY, bok, 'pusty')
    ob.alpha_composite(rm, (int(cx - bok / 2), int(cy - bok / 2)))
    ik = ikona_im if znaleziony else sylwetka(ikona_im, barwa_syl)
    ob.alpha_composite(ik, (int(cx - ik.width / 2), int(cy - ik.height / 2)))
    if not znaleziony:
        tyt(ImageDraw.Draw(ob), '?', cx, cy, bok * 0.52, barwa=(255, 255, 255), obrys=0.075)


def gora(ob, aktywna, licznik_txt, ulamek):
    """Baner, zakładki PETS / ITEMS (jak PLAYER / PETS w drzewku) i pasek postępu kolekcji po prawej."""
    d = ImageDraw.Draw(ob)
    bx, by = wo(800, 92)
    tyt(d, 'INDEX', bx, by, 62, maks=520)
    ph = 62
    x = int(wo(70, 0)[0])
    for napis in ('PETS', 'ITEMS'):
        akt = napis == aktywna
        p = (P_ZOLTA if akt else P_NIEB)
        p = p.resize((int(ph * p.width / p.height * 0.80), ph), Image.LANCZOS)
        ob.alpha_composite(p, (x, int(pas_y - ph / 2)))
        tyt(d, napis, x + p.width / 2, pas_y, 30, barwa=(255, 255, 255) if akt else (214, 236, 252))
        x += p.width + 12
    # pasek postępu: obrys, granatowy tor, zielone wypełnienie z połyskiem
    bw, bh = 310, 46
    px0 = int(wo(1392, 0)[0] - bw)
    py0 = int(pas_y - bh / 2)
    ob.alpha_composite(zaokr(bw, bh, bh // 2, (26, 44, 88, 255), INK + (255,), 4), (px0, py0))
    fw = max(bh - 8, int((bw - 8) * ulamek))
    ob.alpha_composite(zaokr(fw, bh - 8, (bh - 8) // 2, (98, 208, 86, 255)), (px0 + 4, py0 + 4))
    ob.alpha_composite(zaokr(max(8, fw - 22), 8, 4, (196, 246, 160, 255)), (px0 + 15, py0 + 9))
    tyt(ImageDraw.Draw(ob), licznik_txt, px0 + bw / 2, pas_y, 24, maks=bw - 34)


def ekran(okno_im, nazwa):
    okno_im.save(os.path.join(out, nazwa + '_okno.png'))
    t = Image.open(tlo_p).convert('RGB')
    tw, th = t.size
    t = t.crop((int(tw * 0.1), 0, int(tw * 0.9), th)).resize((1920, 1080), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5))
    e = Image.alpha_composite(t.convert('RGBA'), Image.new('RGBA', (1920, 1080), (8, 14, 30, 120)))
    e.alpha_composite(okno_im, ((1920 - OK_W) // 2 + 6, (1080 - OK_H) // 2))
    e.convert('RGB').save(os.path.join(out, nazwa + '.jpg'), quality=92)
    return e


AP_ = os.path.join(repo, 'assets', 'processed')

# =====================================================================================================
# ZAKŁADKA ITEMS — Wojownik, Bagno: pięć zestawów (dane: src/shared/ZbrojeGladkieIndeks.luau), po 7 części (broń, tarcza, 5 zbroi)
# =====================================================================================================
ob = OKNO_PUSTE.copy()
gora(ob, 'ITEMS', 'FOUND  27 / 105', 27 / 105)
d = ImageDraw.Draw(ob)
# zakładki krain
kraje = [('FOREST', -52, '10/35'), ('SWAMP', -18, '14/35'), ('JUNGLE', 0, '3/28'), ('UNIQUE', 52, '0/7')]
tx = X0 + 22
for nazwa, dh, ile in kraje:
    akt = nazwa == 'SWAMP'
    baza = przebarw(P_ZOLTA, dh=-6, ms=1.05) if nazwa == 'JUNGLE' else przebarw(P_NIEB, dh=dh, ms=1.1)
    w_, h_ = (236, 58) if akt else (212, 50)
    p = pigulka(baza, w_, h_)
    if not akt:
        p = Image.blend(p, Image.merge('RGBA', (*Image.new('RGB', p.size, (255, 255, 255)).split(), p.getchannel('A'))), 0.22)
    ty = Y0 + 46
    ob.alpha_composite(p, (tx, int(ty - h_ / 2)))
    tyt(d, nazwa, tx + w_ * 0.40, ty, 27 if akt else 23, barwa=(255, 255, 255) if akt else (240, 248, 255))
    tyt(d, ile, tx + w_ * 0.80, ty, 19 if akt else 17, barwa=(255, 236, 150) if akt else (255, 255, 255))
    tx += w_ + 12
tresc(d, 'Tap a found piece to try it on your cat', X1 - 26, Y0 + 46, 22, kotw='rm', barwa=NIEB_TXT)

ZESTAWY = [
    ('Raftsman', 'common', 11, 'bagno_flisak', 'ZestawyIkony/Bron_Bagno1_Wojownik', 'BronieEfektyIkony/tarcza_kolo_ratunkowe', [1, 1, 1, 1, 1, 1, 1]),
    ('Toadstool Knight', 'common', 11, 'bagno_muchomor', 'ZestawyIkony/Bron_Bagno2_Wojownik', 'BronieEfektyIkony/tarcza_kapelusz_muchomora', [1, 0, 1, 1, 0, 1, 0]),
    ('Mosquito Hunter', 'common', 11, 'bagno_komarnik', 'ZestawyIkony/Bron_Bagno3_Wojownik', 'BronieEfektyIkony/tarcza_packa_na_muchy', [0, 1, 0, 0, 1, 0, 0]),
    ('Logjaw Armor', 'epic', 16, 'bagno_klodoklap', 'ZestawyIkony/Bron_BagnoEpicki_Wojownik', 'BronieEfektyIkony/tarcza_pancerz_klodoklapa', [0, 0, 1, 0, 0, 0, 0]),
    ('Drowned King', 'legendary', 20, 'legenda_krol_topieli', 'BronieEfektyIkony/legenda_krol_topieli', 'BronieEfektyIkony/tarcza_muszla_przyplywu', [0, 0, 0, 0, 0, 0, 0]),
]
SLOTY = [('Weapon', None), ('Shield', None), ('Helmet', 'helm'), ('Chest', 'klata'), ('Gloves', 'rekawice'), ('Belt', 'pas'), ('Boots', 'buty')]
MARG, ODS_K = 22, 18
KW = (X1 - X0 - 2 * MARG - ODS_K) // 2
KH = 208
gy = Y0 + 88
for i, (nazwa, rz, poziom, zid, bron, tarcza, ma) in enumerate(ZESTAWY):
    kx, ky = X0 + MARG + (i % 2) * (KW + ODS_K), gy + (i // 2) * (KH + 14)
    komplet = all(ma)
    ob.alpha_composite(zaokr(KW, KH, 24, (222, 240, 252, 255), (255, 196, 60, 255) if komplet else (132, 178, 214, 255), 5 if komplet else 3), (kx, ky))
    d = ImageDraw.Draw(ob)
    tyt(d, nazwa.upper(), kx + 22, ky + 31, 30, kotw='lm', maks=KW * 0.46)
    # po prawej: rzadkość, poziomy, licznik części
    tyt(d, f'{sum(ma)}/{len(ma)}', kx + KW - 22, ky + 31, 28, kotw='rm', barwa=(255, 221, 90) if komplet else (255, 255, 255))
    etyk = rz.upper()
    ew = int(d.textlength(etyk, font=font('Fredoka.ttf', 19, 'Bold'))) + 26
    ex = kx + KW - 100 - ew
    ob.alpha_composite(zaokr(ew, 30, 15, KOLOR_RZ[rz] + (255,), INK + (255,), 2), (ex, ky + 16))
    d = ImageDraw.Draw(ob)
    tresc(d, etyk, ex + ew / 2, ky + 31, 19, kotw='mm', barwa=(255, 255, 255), war='Bold')
    tresc(d, f'Lv {poziom}+', ex - 14, ky + 31, 21, kotw='rm', barwa=NIEB_TXT)
    # siedem kafelków
    n = len(SLOTY)
    bok = min(104, (KW - 2 * 18 - (n - 1) * 8) // n)
    x_start = kx + (KW - (n * bok + (n - 1) * 8)) / 2
    for j, (slot, cz) in enumerate(SLOTY):
        sc = bron if slot == 'Weapon' else tarcza if slot == 'Shield' else f'ZbrojeIkony/{zid}_{cz}'
        ik = ikona_pl(os.path.join(AP_, sc + '.png'), int(bok * 0.64))
        cx_, cy_ = x_start + j * (bok + 8) + bok / 2, ky + 60 + bok / 2
        kafel(ob, cx_, cy_, bok, rz, ik, bool(ma[j]))
        tresc(ImageDraw.Draw(ob), slot if ma[j] else '???', cx_, cy_ + bok / 2 + 15, 18, kotw='mm', barwa=GRANAT if ma[j] else (120, 156, 196))
    print('ITEMS kafelek', bok, 'px na 1920; karta', KW, 'x', KH)
e1 = ekran(ob, 'indeks_items')

# =====================================================================================================
# ZAKŁADKA PETS — 15 petów w trzech jajkach (dane: swiat/pety_proba/ustawienia.json), wszystko na jednym ekranie
# =====================================================================================================
ob = OKNO_PUSTE.copy()
gora(ob, 'PETS', 'FOUND  8 / 15', 8 / 15)
RZ5 = ['common', 'uncommon', 'rare', 'epic', 'legendary']
JAJKO_ID = ['jajko_lesne', 'jajko_bagienne', 'jajko_dzungli']
JAJKA = [
    ('FOREST EGG', (64, 168, 84), [('zoledziak', 'Acorny', '+2% fish from fights'), ('mchowy_slimak', 'Mossy Snail', '+3% Armor'), ('lisciolis', 'Leaf Fox', '+15% Dexterity and Luck'),
                                   ('swietlikowka', 'Glow Owl', 'Light: faster mana'), ('jelonek_gaju', 'Grove Fawn', 'Crystal: hits land harder')], [1, 1, 1, 1, 0]),
    ('SWAMP EGG', (38, 150, 160), [('palkus', 'Cattail', '+3% Strength'), ('nenufarek', 'Lily Turtle', '+3% Constitution'), ('wazeczka', 'Dragonfly', 'Venom: poisons on hit'),
                                   ('ognik', 'Wisp', 'Fire: sets enemy ablaze'), ('perlowa_wydra', 'Pearl Otter', 'Water: better defense')], [1, 1, 0, 1, 0]),
    ('JUNGLE EGG', (226, 148, 30), [('ananasik', 'Pineapplet', '+3% Dexterity'), ('leniwczyk', 'Lazy Sloth', '+2% XP from fights'), ('tukanik', 'Toucanet', '+15% Strength, +5% Luck'),
                                    ('posazek', 'Ruin Idol', 'Runes: skills more often'), ('jaguarek', 'Jaguar Cub', 'Wild: stronger hits')], [1, 0, 0, 0, 0]),
]
PW = X1 - X0 - 2 * MARG
PH = (Y1 - Y0 - 2 * 16 - 2 * 14) // 3
for i, (tytul, barwa, pety, ma) in enumerate(JAJKA):
    kx, ky = X0 + MARG, Y0 + 16 + i * (PH + 14)
    ob.alpha_composite(zaokr(PW, PH, 24, (222, 240, 252, 255), (132, 178, 214, 255), 3), (kx, ky))
    # pionowa etykieta jajka po lewej: kolor krainy, nazwa i licznik
    EW = 200
    # Paweł 8.12: zamiast kolorowego kafla sama ikona jajka, pod nią licznik znalezionych
    jj = Image.open(os.path.join(out, 'jajka2d', JAJKO_ID[i] + '.png')).convert('RGBA')
    jj.thumbnail((EW - 24, PH - 76), Image.LANCZOS)
    ob.alpha_composite(jj, (int(kx + 10 + EW / 2 - jj.width / 2), int(ky + 10 + (PH - 76 - jj.height) / 2)))
    d = ImageDraw.Draw(ob)
    tyt(d, f'{sum(ma)}/5', kx + 10 + EW / 2, ky + PH - 31, 36)
    cw = (PW - EW - 30) / 5
    bok = 124
    for j, ((pid, nazwa, premia), jest) in enumerate(zip(pety, ma)):
        cx_ = kx + EW + 24 + j * cw + cw / 2
        cy_ = ky + 12 + bok / 2
        p2d = os.path.join(out, 'pety2d', pid + '.png')
        ik = ikona_pl(p2d if os.path.exists(p2d) else os.path.join(out, 'pety', pid + '.png'), int(bok * 0.80))
        kafel(ob, cx_, cy_, bok, RZ5[j], ik, bool(jest), barwa_syl=(62, 88, 124))
        d = ImageDraw.Draw(ob)
        tyt(d, nazwa.upper() if jest else '???', cx_, ky + 12 + bok + 19, 24, maks=cw - 16)
        if not jest:        # Paweł 8.12: nieznaleziony pet jak dotychczas — sylwetka, pytajnik i samo „???”
            continue
        tresc(d, RZ5[j].upper(), cx_, ky + 12 + bok + 45, 19, kotw='mm', barwa=KOLOR_RZ[RZ5[j]], war='Bold')
        opis = premia
        px_o = 17
        while d.textlength(opis, font=font('Fredoka.ttf', px_o, 'SemiBold')) > cw - 12 and px_o > 12:
            px_o -= 1
        tresc(d, opis, cx_, ky + 12 + bok + 68, px_o, kotw='mm', barwa=GRANAT if jest else (120, 156, 196))
    print('PETS kafelek', bok, 'px na 1920; pas', PW, 'x', PH)
e2 = ekran(ob, 'indeks_pets')

# zbliżenia do oceny czytelności
ox_, oy_ = (1920 - OK_W) // 2 + 6, (1080 - OK_H) // 2
e1.crop((ox_ + X0, oy_ + Y0 + 60, ox_ + X0 + 1000, oy_ + Y0 + 60 + 560)).convert('RGB').save(os.path.join(out, 'indeks_items_zblizenie.jpg'), quality=92)
e2.crop((ox_ + X0, oy_ + Y0, ox_ + X0 + 1000, oy_ + Y0 + 560)).convert('RGB').save(os.path.join(out, 'indeks_pets_zblizenie.jpg'), quality=92)
print('ok', WN)
