# zbuduj.py — jedną komendą odtwarza makiety Candy Sky 21–41 (obrazy i filmy) z kodu w tym katalogu.
#
#   python assets/makiety/candy-sky/kod/zbuduj.py                # wynik w kod/wynik/ (poza gitem)
#   python assets/makiety/candy-sky/kod/zbuduj.py --do-repo      # dodatkowo podmienia pliki 21_…–41b_… w assets/makiety/candy-sky/
#   python assets/makiety/candy-sky/kod/zbuduj.py --bez-filmow   # szybciej: bez animacji koła, LEVEL UP i jajka
#
# To są MAKIETY (obrazy PIL), nie GUI Roblox — niczego nie wgrywa do gry ani do Studio. Wymaga: Python 3 z Pillow i numpy,
# ffmpeg na PATH (filmy i kadry scen z raportów panelu). Grafiki bierze z assets/processed, kadry z gry z panel/dane/raporty.
import argparse
import os
import shutil
import subprocess
import sys

KOD = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(KOD, '..', '..', '..', '..'))
MAKIETY = os.path.dirname(KOD)
WEJ = [os.path.join(KOD, 'wejscie', 'arkusz_czesci.png'), os.path.join(KOD, 'wejscie', 'okno_eq.png'),
       os.path.join(KOD, 'wejscie', 'tlo_miasteczko.jpg')]
RAP = os.path.join(REPO, 'panel', 'dane', 'raporty')
SCENY = [('mag_3.5.png', 'r-20261205-195356-687f', 3.5), ('kowal_8.6.png', 'r-20261205-204741-b5b5', 8.6)]

# plik w katalogu wyniku -> plik w repo (numer makiety)
MAPA = [
    ('a', 'kuznia.jpg', '21_kuznia.jpg'), ('a', 'ulepszanie.jpg', '22_ulepszanie.jpg'),
    ('a', 'kolo_ulepszania.jpg', '23_kolo_ulepszania.jpg'), ('a', 'kolo_ocen2.mp4', '23b_kolo_ocen_animacja.mp4'),
    ('a', 'kolo_ocen2.gif', '23b_kolo_ocen_animacja.gif'), ('a', 'enchanter.jpg', '24_enchanter.jpg'),
    ('a', 'questy.jpg', '25_questy.jpg'), ('a', 'hazardzista.jpg', '26_hazardzista.jpg'),
    ('a', 'podpowiedzi.jpg', '27_podpowiedzi.jpg'), ('a', 'wrogowie.jpg', '28_plakietki_wrogow.jpg'),
    ('a', 'jajko.jpg', '29_jajko_karta.jpg'), ('a', 'enchanter_szanse.jpg', '30_enchanter_szanse.jpg'),
    ('a', 'enchanter_ksiega.jpg', '31_enchanter_ksiega.jpg'), ('a', 'enchanter_beben.jpg', '32_enchanter_beben.jpg'),
    ('a', 'karty_wyniku.jpg', '33_karty_wyniku.jpg'), ('a', 'kuznia_beben.jpg', '34_kuznia_beben.jpg'),
    ('a', 'bebny_zblizenie.jpg', '35_bebny_zblizenie.jpg'), ('a', 'walka.jpg', '36_walka.jpg'),
    ('a', 'walka_komponenty.jpg', '37_walka_komponenty.jpg'), ('a', 'szuflada_questow.jpg', '38_szuflada_questow.jpg'),
    ('b', 'levelup.jpg', '39_levelup.jpg'), ('b', 'levelup_animacja.mp4', '39b_levelup_animacja.mp4'),
    ('b', 'levelup_animacja.gif', '39b_levelup_animacja.gif'), ('b', 'dymki.jpg', '40_dymki.jpg'),
    ('b', 'jajko.jpg', '41_jajko.jpg'), ('b', 'jajko_animacja.mp4', '41b_jajko_animacja.mp4'),
    ('b', 'jajko_animacja.gif', '41b_jajko_animacja.gif'),
]


def uruchom(skrypt, wyjscie, *nazwy):
    print('==', skrypt, ' '.join(nazwy))
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    subprocess.run([sys.executable, os.path.join(KOD, skrypt)] + WEJ + [REPO, wyjscie] + list(nazwy), check=True, env=env)


def ffmpeg(*arg):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + list(arg), check=True)


def film_kola(a):
    kl = os.path.join(a, 'kolo2_klatki', 'k%04d.png')
    ffmpeg('-framerate', '30', '-i', kl, '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
           '-crf', '19', '-movflags', '+faststart', os.path.join(a, 'kolo_ocen2.mp4'))
    pal = os.path.join(a, '_paleta.png')
    ffmpeg('-framerate', '30', '-i', kl, '-vf', 'fps=20,scale=480:-1:flags=lanczos,palettegen', pal)
    ffmpeg('-framerate', '30', '-i', kl, '-i', pal, '-lavfi', 'fps=20,scale=480:-1:flags=lanczos[x];[x][1:v]paletteuse',
           os.path.join(a, 'kolo_ocen2.gif'))


def main():
    ap = argparse.ArgumentParser(description='Odtwarza makiety Candy Sky 21–41.')
    ap.add_argument('--wynik', default=os.path.join(KOD, 'wynik'))
    ap.add_argument('--do-repo', action='store_true', help='podmień pliki makiet w assets/makiety/candy-sky/')
    ap.add_argument('--bez-filmow', action='store_true')
    o = ap.parse_args()
    a, b = os.path.join(o.wynik, 'a'), os.path.join(o.wynik, 'b')
    for k in (a, b, os.path.join(a, 'sceny')):
        os.makedirs(k, exist_ok=True)
    for plik, raport, t in SCENY:   # kadry scen maga i kowala z filmów z gry (tło bębnów)
        ffmpeg('-ss', str(t), '-i', os.path.join(RAP, raport, 'film_1.mp4'), '-frames:v', '1', os.path.join(a, 'sceny', plik))
    uruchom('okna2_candy_makieta.py', a)                                  # 21–29 (koło i enchanter v1 nadpisują niżej)
    uruchom('ench_candy_makieta.py', a, 'enchanter', 'szanse', 'ksiega', 'karty')  # 24 v2, 30, 31, 33
    if not o.bez_filmow:
        uruchom('kolo_anim2.py', a)                                       # 23 v2 + klatki filmu
        film_kola(a)
    uruchom('bebny_candy_makieta.py', a)                                  # 32, 34, 35
    uruchom('walka_candy_makieta.py', a)                                  # 36, 37, 38
    uruchom('okna3_candy_makieta.py', b, 'levelup', 'dymki', 'jajko', *([] if o.bez_filmow else ['film']))  # 39, 40, 41
    if o.do_repo:
        for kat, z, do in MAPA:
            zr = os.path.join(o.wynik, kat, z)
            if os.path.exists(zr):
                shutil.copyfile(zr, os.path.join(MAKIETY, do))
                print('repo:', do)
    print('gotowe:', o.wynik)


if __name__ == '__main__':
    main()
