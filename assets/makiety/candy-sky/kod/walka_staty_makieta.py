# walka_staty_makieta.py <arkusz> <okno_eq> <tlo> <repo> <out>
# Makieta 42 (Paweł 10.12, do rozmowy z Karolem): ekran walki z panelami statystyk — gracz w lewym dolnym rogu,
# przeciwnik w prawym (pod nim), żeby gracz widział, skąd biorą się obrażenia i życie. Statystyki wroga losowane
# w widełkach poziomu (kostka przy nagłówku). Liczby poglądowe. Na kadrze makiety 36 (walka_candy_makieta.py).
import sys, os
TU = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:6] + ['__brak__']
_w = open(os.path.join(TU, 'walka_candy_makieta.py'), encoding='utf-8').read()
exec(_w[:_w.index('WSZ3 = {')])

SIK = os.path.join(repo, 'assets', 'processed', 'StatIkony')
ZIELONY, CZERWONY = (88, 226, 96), (255, 92, 92)


def sik(nazwa, bok):
    return Image.open(os.path.join(SIK, nazwa + '.png')).convert('RGBA').resize((bok, bok), Image.LANCZOS)


def kostka(ob, cx, cy, bok):
    """Kostka do gry: znak „wylosowane” przy statystykach wroga."""
    ob.alpha_composite(zaokr(bok, bok, int(bok * 0.24), (255, 255, 255, 255), INK + (255,), 4),
                       (int(cx - bok / 2), int(cy - bok / 2)))
    d = ImageDraw.Draw(ob)
    r = bok * 0.09
    for fx, fy in ((0.28, 0.28), (0.5, 0.5), (0.72, 0.72), (0.72, 0.28), (0.28, 0.72)):
        x, y = cx - bok / 2 + fx * bok, cy - bok / 2 + fy * bok
        d.ellipse((x - r, y - r, x + r, y + r), fill=(226, 60, 74))


def panel_statow(ob, x, y, prawa, tytul, staty, pochodne, porownaj=None, losowe=False):
    """Panel: nagłówek, 6 statystyk w dwóch kolumnach (ikona, skrót, liczba), pasek „co z tego wynika”."""
    W, H = 452, 322
    ob.alpha_composite(karta_candy(W, H, 34), (x, y))
    d = ImageDraw.Draw(ob)
    tyt(d, tytul, x + W / 2 - (18 if losowe else 0), y + 34, 27, maks=W - 90)
    if losowe:
        tw = min(d.textlength(tytul, font=font('LuckiestGuy.ttf', 27)), W - 90)
        kostka(ob, x + W / 2 - 18 + tw / 2 + 28, y + 33, 34)
    # statystyki 2 × 3
    for i, (ik, skrot, v) in enumerate(staty):
        kol, rz = i % 2, i // 2
        kx, ky = x + 22 + kol * 208, y + 62 + rz * 58
        ob.alpha_composite(zaokr(196, 50, 25, (255, 255, 255, 200), INK + (255,), 3), (int(kx), int(ky)))
        wklej(ob, sik(ik, 42), kx + 28, ky + 25)
        tresc(d, skrot, kx + 56, ky + 26, 22, kotw='lm', barwa=CIEMNY, war='Bold')
        barwa = (255, 255, 255)
        if porownaj is not None:   # wróg: czerwone = silniejszy od Ciebie w tej statystyce, zielone = słabszy
            barwa = CZERWONY if v > porownaj[i] else ZIELONY
        tyt(d, str(v), kx + 184, ky + 26, 28, kotw='rm', barwa=barwa)
    # co z tego wynika (to, co liczy walka)
    py = y + 284
    ob.alpha_composite(zaokr(W - 44, 42, 21, NAVY + (255,), INK + (255,), 3), (x + 22, py - 21))
    tresc(d, pochodne, x + W / 2, py, 21, kotw='mm', barwa=(255, 255, 255), war='Bold')


def walka_staty():
    e = tlo_walki()
    d = ImageDraw.Draw(e)
    karta_walczacego(e, False, 'HUMAN MAGE', 9, 781, 781, 1.0, os.path.join(AP, 'RacePortraits', 'PortraitHuman_v2.png'),
                     efekty=(('FOCUS', 2, None), ('STONE SKIN', 3, '-42%')))
    karta_walczacego(e, True, 'FOREST TROLL', 9, 612, 919, 0.79, os.path.join(AP, 'PortretyPotworow', 'lesny_troll.png'), 'RARE',
                     efekty=(('POISON', 3, 'x3'), ('BURN', 2, None)))
    vs(e, 960, 100, 3)
    wstega(e, 960, 268, 460, 78, (150, 92, 236), 'FIREBALL', 36, Image.open(os.path.join(AP, 'SkilleUI', 'SkillFireball.png')).convert('RGBA'))
    wklej(e, wybuch(250, 160, (255, 150, 30), 'CRIT!', 50, ogon=(-60, 95), ziarno=3), 1230, 330)
    liczba(e, 1190, 470, '-187', 82, (255, 208, 60))
    tyt(d, 'POISON x3', 1250, 560, 34, barwa=(150, 240, 110))

    ja = [('Strength', 'STR', 14), ('Constitution', 'CON', 22), ('Intelligence', 'INT', 58),
          ('Dexterity', 'DEX', 18), ('Luck', 'LUCK', 16), ('Armor', 'ARM', 20)]
    wrog = [('Strength', 'STR', 46), ('Constitution', 'CON', 40), ('Intelligence', 'INT', 6),
            ('Dexterity', 'DEX', 10), ('Luck', 'LUCK', 9), ('Armor', 'ARM', 34)]
    panel_statow(e, 34, 598, False, 'YOUR STATS', ja, 'DMG 44-61   CRIT 11%   DODGE 7%')
    panel_statow(e, 1920 - 34 - 452, 598, True, 'TROLL STATS', wrog, 'DMG 38-52   CRIT 6%   DODGE 4%',
                 porownaj=[v for _, _, v in ja], losowe=True)

    przyciski_tempa(e, 112, 990, 1)
    glosnik(e, 1470, 990, 50)
    guzik(e, P_ZOLTA, 1712, 990, 340, 104, 'SKIP  >>', 44)
    tresc(d, 'Mockup for discussion: stats panels in battle. Enemy stats rolled for its level (dice). Numbers are examples.',
          960, 1062, 20, kotw='mm', barwa=(255, 255, 255))
    zapisz(e, '42_walka_statystyki')


walka_staty()
