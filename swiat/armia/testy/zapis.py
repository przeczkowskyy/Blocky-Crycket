# Próba zapisu graczy bez Roblox: python testy/zapis.py <luau.exe>
import os, subprocess, sys
TU = os.path.dirname(os.path.abspath(__file__))
zr = open(os.path.join(TU, '..', 'gra', 'serwer', 'Zapis.luau'), encoding='utf-8').read()
te = open(os.path.join(TU, 'zapis.luau'), encoding='utf-8').read()
plik = os.path.join(TU, '_zapis_tymczasowy.luau')
open(plik, 'w', encoding='utf-8').write(te.replace('--@ZAPIS@', zr))
try:
    w = subprocess.run([sys.argv[1], '_zapis_tymczasowy.luau'], cwd=TU, capture_output=True, text=True, encoding='utf-8')
    print(w.stdout, w.stderr)
    sys.exit(w.returncode)
finally:
    os.remove(plik)
