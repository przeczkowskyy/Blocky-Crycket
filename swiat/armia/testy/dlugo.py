# Długa gra z życiami i snem, kilka ziaren naraz: python dlugo.py <luau.exe> [minuty] [ustawienia] [ile ziaren]
import re, statistics as st, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
L, MIN = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '600'
SK = sys.argv[3] if len(sys.argv) > 3 else ''
N = int(sys.argv[4]) if len(sys.argv) > 4 else 4
def g(z):
    return subprocess.run([L, '--codegen', 'tempo.luau', '-a', str(z), MIN, 'cicho', 'zycia=1,sen=1' + (',' + SK if SK else '')], capture_output=True, text=True, encoding='utf-8', cwd=os.path.dirname(os.path.abspath(__file__)), timeout=110)
with ThreadPoolExecutor(4) as ex: w = list(ex.map(g, range(1, N + 1)))
for x in w:
    if x.returncode: print(x.stderr[-400:])
o = [x.stdout for x in w]
b = {}
for x in o:
    for m in re.finditer(r'(\d+):(-|([\d.]+)\((\d+)s,(\d+)\))', x.split('\n')[0]): b.setdefault(int(m[1]), []).append(float(m[3]) if m[3] else None)
print('baza   ' + ''.join('%7d' % k for k in b if k >= 20))
print('godziny' + ''.join('%7s' % (('%.1f' % (st.median([x for x in v if x]) / 60)) if sum(x is not None for x in v) * 2 > len(v) else '-') for k, v in b.items() if k >= 20))
print('koniec ', [re.search(r'baza (\d+)', x)[1] for x in o], 'skrzynki', [int(re.search(r'skrzynki (\d+)', x)[1]) for x in o], 'porażki', [int(re.search(r'porazki (\d+)', x)[1]) for x in o])
for x in o: print(re.search(r'zycia \(minuta\): .*', x)[0][:120])
sn = {}
for x in o:
    for m in re.finditer(r'sny od bazy (\d+): (\d+), start (\d+), pieter na sen ([\d.]+), krotszych niz 3: (\d+), minut ([\d.]+), legend ([\d.]+), rybki/min x([\d.]+)', x): sn.setdefault(int(m[1]), []).append([float(m[i]) for i in range(2, 9)])
for k in sorted(sn):
    v = sn[k]; n = sum(q[0] for q in v); f = lambda i: sum(q[0] * q[i] for q in v) / n
    print('sen od bazy %2d: %3d snów, start %3.0f, pięter %5.1f, krótkich %2.0f%%, minut %4.1f, legend %3.1f, rybki/min x%.2f ostatniej bazy' % (k, n, f(1), f(2), sum(q[3] for q in v) / n * 100, f(4), f(5), f(6)))
