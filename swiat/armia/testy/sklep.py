# Próba zakupów za Robuxy bez Roblox: python testy/sklep.py <luau.exe>
import os, subprocess, sys
TU = os.path.dirname(os.path.abspath(__file__))
zr = open(os.path.join(TU, '..', 'gra', 'serwer', 'Sklep.luau'), encoding='utf-8').read()
te = open(os.path.join(TU, 'sklep.luau'), encoding='utf-8').read()
plik = os.path.join(TU, '_sklep_tymczasowy.luau')
open(plik, 'w', encoding='utf-8').write(te.replace('--@SKLEP@', zr.replace('--!nonstrict', '', 1)))
try:
    w = subprocess.run([sys.argv[1], '_sklep_tymczasowy.luau'], cwd=TU, capture_output=True, text=True, encoding='utf-8')
    print(w.stdout, w.stderr)
    sys.exit(w.returncode)
finally:
    os.remove(plik)
