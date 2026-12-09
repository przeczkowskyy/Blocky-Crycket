# pety_candy_makieta.py <arkusz_drzewka.png> <okno_eq.png> <tlo> <repo> <out>
# Makieta okna petów w stylu Candy Sky (Paweł 8.12): założone pety, plecak z pojemnością, karta wybranego peta, przyciski.
# Części: okno, baner, X i pigułki z arkusza drzewka; ramki z arkusza ekwipunku; ikony petów assets/processed/PetyIkony2D;
# kłódka, plecak, znaczki z arkusza `out/pety_ikony/`. Liczby i stany przykładowe. Nic nie trafia do gry.
import sys, os
TU = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(TU, 'indeks_candy_makieta.py'), encoding='utf-8').read()
exec(_src[:_src.index('# =====')])            # pomocnicze: okno, zaokr, pigulka, przebarw, ikona_pl, ramka9, kafel, ekran, tyt, tresc

IK = os.path.join(out, 'pety_ikony')
P2D = os.path.join(repo, 'assets', 'processed', 'PetyIkony2D')


def ik(nazwa, bok):
    return ikona_pl(os.path.join(IK, nazwa + '.png'), bok)


def wklej(ob, im, cx, cy):
    ob.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


P_ZIEL = przebarw(P_ZOLTA, dh=44, ms=0.80, mv=0.84)
P_CZERW = przebarw(P_ZOLTA, dh=-33, ms=1.0, mv=0.98)


def guzik(ob, wzor, cx, cy, w, h, napis, px, ikona=None):
    p = pigulka(wzor, w, h)
    wklej(ob, p, cx, cy)
    d = ImageDraw.Draw(ob)
    if ikona is not None:
        tw = d.textlength(napis, font=font('LuckiestGuy.ttf', px))
        x0 = cx - (tw + ikona.width + 8) / 2
        wklej(ob, ikona, x0 + ikona.width / 2, cy - 2)
        tyt(d, napis, x0 + ikona.width + 8 + tw / 2, cy - 2, px)
    else:
        tyt(d, napis, cx, cy - 2, px, maks=w - 36)


PETY = {  # id: (nazwa, rzadkość, premia, Rybki/s w zagrodzie)
    'zoledziak': ('Acorny', 'common', '+2% fish from fights', '+0.02/s'),
    'mchowy_slimak': ('Mossy Snail', 'uncommon', '+3% Armor', '+0.03/s'),
    'lisciolis': ('Leaf Fox', 'rare', '+15% Dexterity and Luck', '+0.06/s'),
    'swietlikowka': ('Glow Owl', 'epic', 'Light: faster mana', '+0.10/s'),
    'palkus': ('Cattail', 'common', '+3% Strength', '+0.04/s'),
    'nenufarek': ('Lily Turtle', 'uncommon', '+3% Constitution', '+0.06/s'),
    'ognik': ('Wisp', 'epic', 'Fire: sets enemy ablaze', '+0.18/s'),
    'ananasik': ('Pineapplet', 'common', '+3% Dexterity', '+0.07/s'),
}
PLECAK = [('ognik', 1), ('swietlikowka', 1), ('lisciolis', 2), ('nenufarek', 3), ('mchowy_slimak', 4), ('ananasik', 1), ('palkus', 5), ('zoledziak', 6)]
ZALOZONE = ['ognik', 'swietlikowka']
WYBRANY = 'lisciolis'
MAKS = 30
razem = sum(n for _, n in PLECAK)

ob = OKNO_PUSTE.copy()
d = ImageDraw.Draw(ob)
bx, by = wo(800, 92)
tyt(d, 'PETS', bx, by, 62, maks=520)

# --- nagłówek po lewej: pojemność plecaka petów + przycisk „+” (więcej miejsc)
ph = 62
x = int(wo(70, 0)[0])
pw = 268
ob.alpha_composite(zaokr(pw, ph - 6, (ph - 6) // 2, (26, 44, 88, 255), INK + (255,), 4), (x + 18, int(pas_y - (ph - 6) / 2)))
wklej(ob, ik('plecak', 78), x + 30, pas_y - 2)
tyt(ImageDraw.Draw(ob), f'{razem} / {MAKS}', x + 18 + pw / 2 + 14, pas_y - 1, 32, maks=pw - 110)
wklej(ob, ik('plus', 58), x + 18 + pw + 14, pas_y)
# --- nagłówek po prawej: ile petów założonych
ew = 236
ex = int(wo(1392, 0)[0] - ew)
ob.alpha_composite(zaokr(ew, ph - 6, (ph - 6) // 2, (26, 44, 88, 255), INK + (255,), 4), (ex, int(pas_y - (ph - 6) / 2)))
wklej(ob, ik('lapa', 66), ex + 14, pas_y - 1)
tyt(ImageDraw.Draw(ob), f'EQUIPPED {len(ZALOZONE)}/2', ex + ew / 2 + 22, pas_y - 1, 25, maks=ew - 84)

# --- układ wnętrza: lewa część (założone + plecak + przyciski), prawa karta wybranego peta
M_ = 18
KW = 452                                     # szerokość karty
LX0, LX1 = X0 + M_, X1 - M_ - KW - 16
GY0 = Y0 + 14
ZH = 174                                     # pas założonych
BH = 74                                      # pas przycisków na dole
PANEL, BRZEG = (222, 240, 252, 255), (132, 178, 214, 255)

# pas „EQUIPPED”
ob.alpha_composite(zaokr(LX1 - LX0, ZH, 24, PANEL, BRZEG, 3), (LX0, GY0))
d = ImageDraw.Draw(ob)
tyt(d, 'EQUIPPED', LX0 + 24, GY0 + 30, 28, kotw='lm')
bok = 106
for i in range(4):
    cx_ = LX0 + 24 + bok / 2 + i * (bok + 16)
    cy_ = GY0 + 52 + bok / 2
    if i < len(ZALOZONE):
        pid = ZALOZONE[i]
        kafel(ob, cx_, cy_, bok, PETY[pid][1], ikona_pl(os.path.join(P2D, pid + '.png'), int(bok * 0.80)), True)
    else:
        ob.alpha_composite(ramka9(PUSTY, bok, 'pusty'), (int(cx_ - bok / 2), int(cy_ - bok / 2)))
        wklej(ob, ik('klodka', 54), cx_, cy_ - 9)
        tresc(ImageDraw.Draw(ob), 'LOCKED', cx_, cy_ + 35, 16, kotw='mm', barwa=(120, 156, 196), war='Bold')
# premie drużyny obok slotów
d = ImageDraw.Draw(ob)
tx = LX0 + 24 + 4 * (bok + 16) + 14
tyt(d, 'TEAM BONUS', tx, GY0 + 30, 24, kotw='lm', barwa=(255, 236, 150))
for i, pid in enumerate(ZALOZONE):
    n_, rz, premia, _ = PETY[pid]
    yy = GY0 + 74 + i * 50
    ob.alpha_composite(zaokr(LX1 - tx - 20, 44, 14, (250, 253, 255, 255), KOLOR_RZ[rz] + (255,), 3), (tx, yy - 22))
    d = ImageDraw.Draw(ob)
    tresc(d, premia, tx + 14, yy, 20, kotw='lm', barwa=GRANAT, war='Bold')

# plecak petów: siatka 6 × 3, jeden kafelek na gatunek z licznikiem kopii
SY0 = GY0 + ZH + 12
SY1 = Y1 - 14 - BH - 10
ob.alpha_composite(zaokr(LX1 - LX0, SY1 - SY0, 24, PANEL, BRZEG, 3), (LX0, SY0))
KOL, WIER = 6, 3
cw = (LX1 - LX0 - 24) / KOL
chh = (SY1 - SY0 - 16) / WIER
bok = 96
for k in range(KOL * WIER):
    cx_ = LX0 + 12 + (k % KOL) * cw + cw / 2
    ky = SY0 + 10 + (k // KOL) * chh
    cy_ = ky + 6 + bok / 2
    if k >= len(PLECAK):
        ob.alpha_composite(ramka9(PUSTY, bok, 'pusty'), (int(cx_ - bok / 2), int(cy_ - bok / 2)))
        continue
    pid, ile = PLECAK[k]
    n_, rz, premia, dochod = PETY[pid]
    if pid == WYBRANY:                       # wybrany kafelek: żółta poświata pod ramką
        ob.alpha_composite(zaokr(bok + 16, bok + 16, 22, (255, 214, 64, 255), INK + (255,), 3), (int(cx_ - bok / 2 - 8), int(cy_ - bok / 2 - 8)))
    kafel(ob, cx_, cy_, bok, rz, ikona_pl(os.path.join(P2D, pid + '.png'), int(bok * 0.80)), True)
    d = ImageDraw.Draw(ob)
    if ile > 1:                              # licznik kopii w prawym górnym rogu
        ob.alpha_composite(zaokr(46, 30, 15, (26, 44, 88, 255), INK + (255,), 3), (int(cx_ + bok / 2 - 34), int(cy_ - bok / 2 - 10)))
        tyt(ImageDraw.Draw(ob), f'x{ile}', cx_ + bok / 2 - 11, cy_ - bok / 2 + 5, 19)
    if pid in ZALOZONE:                      # zielony znaczek: pet założony
        wklej(ob, ik('ptaszek', 40), cx_ - bok / 2 + 8, cy_ - bok / 2 + 8)
    d = ImageDraw.Draw(ob)
    tyt(d, n_.upper(), cx_, cy_ + bok / 2 + 15, 20, maks=cw - 10)
    f_ = font('Fredoka.ttf', 17, 'SemiBold')
    tw = d.textlength(dochod, font=f_)
    ry = Image.open(os.path.join(repo, 'assets', 'processed', 'Fish.png')).convert('RGBA')
    ry = ry.crop(ry.getbbox()); ry.thumbnail((26, 26), Image.LANCZOS)
    x0_ = cx_ - (tw + ry.width + 5) / 2
    wklej(ob, ry, x0_ + ry.width / 2, cy_ + bok / 2 + 35)
    tresc(ImageDraw.Draw(ob), dochod, x0_ + ry.width + 5, cy_ + bok / 2 + 35, 17, kotw='lm', barwa=(46, 138, 62), war='SemiBold')

# przyciski na dole
by_ = Y1 - 14 - BH / 2
sz = (LX1 - LX0 - 2 * 14) / 3
guzik(ob, P_ZOLTA, LX0 + sz / 2, by_, int(sz), 66, 'EQUIP BEST', 30, ikona=ik('gwiazda', 44))
guzik(ob, P_NIEB, LX0 + sz + 14 + sz / 2, by_, int(sz), 66, 'UNEQUIP ALL', 30)
guzik(ob, P_CZERW, LX0 + 2 * (sz + 14) + sz / 2, by_, int(sz), 66, 'SELL PETS', 30, ikona=ik('metka', 46))

# karta wybranego peta po prawej
n_, rz, premia, dochod = PETY[WYBRANY]
ile = dict(PLECAK)[WYBRANY]
KX0, KY0, KY1 = X1 - M_ - KW, GY0, Y1 - 14
kol = KOLOR_RZ[rz]
ob.alpha_composite(zaokr(KW, KY1 - KY0, 26, (250, 253, 255, 255), kol + (255,), 5), (KX0, KY0))
ob.alpha_composite(zaokr(KW - 20, 62, 18, kol + (255,)), (KX0 + 10, KY0 + 10))
d = ImageDraw.Draw(ob)
kcx = KX0 + KW / 2
tyt(d, n_.upper(), kcx, KY0 + 40, 36, maks=KW - 60)
du = 236
kafel(ob, kcx, KY0 + 92 + du / 2, du, rz, ikona_pl(os.path.join(P2D, WYBRANY + '.png'), int(du * 0.80)), True)
d = ImageDraw.Draw(ob)
y = KY0 + 92 + du + 30
tresc(d, rz.upper(), kcx, y, 26, kotw='mm', barwa=kol, war='Bold')
ob.alpha_composite(zaokr(46, 30, 15, (26, 44, 88, 255), INK + (255,), 3), (int(kcx + du / 2 - 34), int(KY0 + 92 - 10)))
tyt(ImageDraw.Draw(ob), f'x{ile}', kcx + du / 2 - 11, KY0 + 92 + 5, 19)
d = ImageDraw.Draw(ob)
wiersze = [('BONUS', premia), ('IN PET PEN', dochod.replace('/s', ' fish / s')), ('OWNED', f'{ile} copies, none equipped')]
for i, (et, tx_) in enumerate(wiersze):
    yy = y + 30 + i * 72
    ob.alpha_composite(zaokr(KW - 40, 64, 16, PANEL, BRZEG, 3), (KX0 + 20, int(yy)))
    d = ImageDraw.Draw(ob)
    tresc(d, et, KX0 + 36, yy + 19, 16, kotw='lm', barwa=NIEB_TXT, war='Bold')
    px_ = 22
    while d.textlength(tx_, font=font('Fredoka.ttf', px_, 'SemiBold')) > KW - 76 and px_ > 14:
        px_ -= 1
    tresc(d, tx_, KX0 + 36, yy + 43, px_, kotw='lm', barwa=GRANAT, war='SemiBold')
gy = KY1 - 20 - 33
guzik(ob, P_CZERW, KX0 + 20 + (KW - 52) * 0.36 / 2, gy, int((KW - 52) * 0.36), 66, 'SELL', 28)
guzik(ob, P_ZIEL, KX0 + 20 + (KW - 52) * 0.36 + 12 + (KW - 52) * 0.64 / 2, gy, int((KW - 52) * 0.64), 66, 'EQUIP', 34)
tresc(ImageDraw.Draw(ob), 'Sell one copy: 120', kcx, gy - 52, 18, kotw='mm', barwa=NIEB_TXT, war='SemiBold')
e = ekran(ob, 'okno_petow')
print('ok', WN, 'plecak', razem, '/', MAKS)
