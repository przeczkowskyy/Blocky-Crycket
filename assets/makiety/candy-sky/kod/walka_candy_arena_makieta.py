# walka_candy_arena_makieta.py <arkusz> <okno_eq> <tlo> <repo> <out>
# Makieta 44 (Paweł 10.12): ekran walki na arenie leśnej Karola w stylu Candy Sky (podgląd swiat/areny_jasne, zrzut ze
# Studio z kamery planu ogólnego: wejscie/kadr_arena_candy.jpg) i panele statystyk, które pokazują się na początku
# walki, a potem chowają za boki ekranu — wysuwa się je strzałką jak szufladę questów.
#   44a_walka_start.jpg — początek walki: panele widoczne; 44b_walka_schowane.jpg — panele schowane, zakładki ze strzałką;
#   44c_walka_panele.gif — animacja: widoczne → chowaja sie → gracz wysuwa swój panel.
import sys, os
TU = os.path.dirname(os.path.abspath(__file__))
_w = open(os.path.join(TU, 'walka_staty_makieta.py'), encoding='utf-8').read()
exec(_w[:_w.index('def walka_staty():')])

KADR = os.path.join(TU, 'wejscie', 'kadr_arena_candy.jpg')
PW, PH, PY = 452, 322, 598          # panel statystyk (jak makieta 42)
TAB_W, TAB_H = 84, 89          # proporcje grafiki zakładki questów (283 × 300)

JA = [('Strength', 'STR', 14), ('Constitution', 'CON', 22), ('Intelligence', 'INT', 58),
      ('Dexterity', 'DEX', 18), ('Luck', 'LUCK', 16), ('Armor', 'ARM', 20)]
WROG = [('Strength', 'STR', 46), ('Constitution', 'CON', 40), ('Intelligence', 'INT', 6),
        ('Dexterity', 'DEX', 10), ('Luck', 'LUCK', 9), ('Armor', 'ARM', 34)]


def baza(start=True):
    e = Image.open(KADR).convert('RGBA')
    d = ImageDraw.Draw(e)
    karta_walczacego(e, False, 'HUMAN MAGE', 9, 781 if start else 655, 781, 1.0 if start else 0.9,
                     os.path.join(AP, 'RacePortraits', 'PortraitHuman_v2.png'))
    karta_walczacego(e, True, 'FOREST TROLL', 9, 919 if start else 612, 919, 1.0 if start else 0.79,
                     os.path.join(AP, 'PortretyPotworow', 'lesny_troll.png'), 'RARE')
    vs(e, 960, 100, 1 if start else 3)
    if start:
        wstega(e, 960, 268, 420, 78, (255, 150, 40), 'FIGHT!', 40)
    else:
        wstega(e, 960, 268, 460, 78, (150, 92, 236), 'FIREBALL', 36,
               Image.open(os.path.join(AP, 'SkilleUI', 'SkillFireball.png')).convert('RGBA'))
        liczba(e, 1240, 420, '-187', 82, (255, 208, 60))
    przyciski_tempa(e, 112, 990, 1)
    glosnik(e, 1470, 990, 50)
    guzik(e, P_ZOLTA, 1712, 990, 340, 104, 'SKIP  >>', 44)
    return e


def zakladka_stat(ob, x, cy, prawa, strzalka, ikona=None):
    """Zakładka panelu = grafika zakładki szuflady questów z gry (CandyHudQuestTab / CandyHudQuestTabOpen, Paweł 10.12:
    „skopiuj tą strzałkę […] od questów, bo ona ładnie wygląda”). Zaokrąglony bok przy karcie, płaski na
    zewnątrz (Paweł 10.12). strzalka '<' / '>' = kierunek na grafice po ustawieniu."""
    hud = os.path.join(repo, 'assets', 'processed', 'CandyHud')
    wysun = Image.open(os.path.join(hud, 'CandyHudQuestTab.png')).convert('RGBA')        # strzałka „<”
    schowaj = Image.open(os.path.join(hud, 'CandyHudQuestTabOpen.png')).convert('RGBA')  # strzałka „>”
    # Paweł 10.12: zaokrąglony bok przy karcie, płaski na zewnątrz; kierunek żółtej strzałki bez zmian.
    # Odbicie zmienia też strzałkę, więc przy odbiciu bierzemy grafikę z przeciwną strzałką.
    if prawa:
        im = (schowaj if strzalka == '<' else wysun).transpose(Image.FLIP_LEFT_RIGHT)
    else:
        im = wysun if strzalka == '<' else schowaj
    im = im.resize((TAB_W, TAB_H), Image.LANCZOS)
    ob.alpha_composite(im, (int(x), int(cy - TAB_H / 2)))


def warstwa_panelu(prawa):
    """Panel z zakładką na wewnętrznym brzegu, na przezroczystej warstwie 1920×1080 w pozycji „wysunięty”."""
    w = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    if prawa:
        x = 1920 - 34 - PW
        panel_statow(w, x, PY, True, 'TROLL STATS', WROG, 'DMG 38-52   CRIT 6%   DODGE 4%',
                     porownaj=[v for _, _, v in JA], losowe=True)
    else:
        x = 34
        panel_statow(w, x, PY, False, 'YOUR STATS', JA, 'DMG 44-61   CRIT 11%   DODGE 7%')
    return w


def zakladka_warstwa(prawa, schowany):
    w = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    cy = PY + 70
    if prawa:
        zakladka_stat(w, 1920 - TAB_W if schowany else 1920 - 34 - PW - TAB_W + 18, cy, True,
                      '<' if schowany else '>', 'Damage')
    else:
        zakladka_stat(w, 0 if schowany else 34 + PW - 18, cy, False, '>' if schowany else '<', 'Strength')
    return w


def klatka(e, p_lewy, p_prawy):
    """p = 0 panel wysunięty, 1 schowany za krawędzią (zostaje zakładka)."""
    k = e.copy()
    L, P = warstwa_panelu(False), warstwa_panelu(True)
    dx_l = -int((34 + PW + 10) * p_lewy)
    dx_p = int((34 + PW + 10) * p_prawy)
    k.alpha_composite(L, (dx_l, 0)) if dx_l > -1920 else None
    k.alpha_composite(P, (dx_p, 0)) if dx_p < 1920 else None
    # zakładka jedzie razem z panelem, ale zatrzymuje się przy krawędzi ekranu
    zl = zakladka_warstwa(False, p_lewy >= 0.999)
    zp = zakladka_warstwa(True, p_prawy >= 0.999)
    if 0.001 < p_lewy < 0.999:
        zl = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
        zakladka_stat(zl, max(0, 34 + PW - 18 + dx_l), PY + 70, False, '<', 'Strength')
    if 0.001 < p_prawy < 0.999:
        zp = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
        zakladka_stat(zp, min(1920 - TAB_W, 1920 - 34 - PW - TAB_W + 18 + dx_p), PY + 70, True, '>', 'Damage')
    k.alpha_composite(zl)
    k.alpha_composite(zp)
    return k


def podpis(e, tekst):
    d = ImageDraw.Draw(e)
    e.alpha_composite(zaokr(1180, 40, 20, (10, 20, 46, 170)), (370, 1042))
    tresc(d, tekst, 960, 1062, 20, kotw='mm', barwa=(255, 255, 255))


def main():
    start = baza(True)
    a = klatka(start, 0, 0)
    podpis(a, '1. Start walki: oba panele statystyk wjezdzaja na ok. 3 s (arena = las Karola przemalowany na Candy Sky).')
    zapisz(a, '44a_walka_start')
    srodek = baza(False)
    b = klatka(srodek, 1, 1)
    podpis(b, '2. Potem chowaja sie za krawedzie ekranu. Strzałka (jak przy questach) wysuwa panel z powrotem.')
    zapisz(b, '44b_walka_schowane')
    # animacja: wysunięte → chowaja sie → gracz wysuwa swój panel → chowa
    klatki, czasy = [], []
    def dodaj(img, ms):
        klatki.append(img.convert('RGB').resize((960, 540), Image.LANCZOS))
        czasy.append(ms)
    dodaj(klatka(start, 0, 0), 1400)
    for i in range(1, 9):
        t = i / 8.0
        t = t * t * (3 - 2 * t)
        dodaj(klatka(start, t, t), 45)
    dodaj(klatka(srodek, 1, 1), 1300)
    for i in range(1, 7):
        t = 1 - i / 6.0
        t = t * t * (3 - 2 * t)
        dodaj(klatka(srodek, t, 1), 45)
    dodaj(klatka(srodek, 0, 1), 1500)
    for i in range(1, 7):
        t = i / 6.0
        t = t * t * (3 - 2 * t)
        dodaj(klatka(srodek, t, 1), 45)
    dodaj(klatka(srodek, 1, 1), 900)
    sciezka = os.path.join(out, '44c_walka_panele.gif')
    klatki[0].save(sciezka, save_all=True, append_images=klatki[1:], duration=czasy, loop=0, optimize=True)
    print('zapisano 44c_walka_panele.gif', len(klatki), 'klatek')


main()
