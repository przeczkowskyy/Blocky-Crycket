# Kilka symulacji naraz i mediana minut dojścia do baz: python tempo_mediana.py <luau.exe> [minuty] [skala np. hp=170,hpX=1.8] [ile ziaren]
import re, statistics as st, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
L, MIN = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '120'
SK = sys.argv[3] if len(sys.argv) > 3 else ''
N = int(sys.argv[4]) if len(sys.argv) > 4 else 8
def g(z):
    return subprocess.run([L, '--codegen', 'tempo.luau', '-a', str(z), MIN, 'cicho', SK or 'x=0'], capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__)), timeout=110).stdout
with ThreadPoolExecutor(4) as ex: w = list(ex.map(g, range(1, N + 1)))
b = {}
for o in w:
    for m in re.finditer(r'(\d+):(-|([\d.]+)\((\d+)s,(\d+)\))', o.split('\n')[0]):
        b.setdefault(int(m[1]), []).append((float(m[3]), int(m[4]), int(m[5])) if m[3] else None)
print('baza :' + ''.join('%7d' % k for k in b))
f = lambda i: ''.join('%7s' % (('%.0f' % st.median([x[i] for x in v if x])) if sum(x is not None for x in v) > len(v) / 2 else '-') for v in b.values())
print('minut:' + f(0)); print('czas :' + f(1)); print('poraz:' + f(2)); print('doszlo:' + ''.join('%6d' % sum(x is not None for x in v) for v in b.values()))
sk = [int(re.search(r'skrzynki (\d+)', o)[1]) for o in w]; ba = [int(re.search(r'baza (\d+)', o)[1]) for o in w]
print('skrzynek (mediana)', st.median(sk), ' baza na koniec', sorted(ba))
print(w[0].split('\n')[1][:420]); print('\n'.join(w[0].split('\n')[2:4]))
