# -*- coding: utf-8 -*-
"""glosnosc.py <film> ... : głośność nagrania (LUFS), szczyt, ile próbek jest obciętych i w których sekundach"""
import sys, subprocess, re, os
import numpy as np
from wspolne import WYNIK
TU = WYNIK
for n in sys.argv[1:]:
    p = n if os.path.exists(n) else os.path.join(TU, 'filmy', n + '.mp4')
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-map', '0:a:0', '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True).stdout
    x = np.frombuffer(b, dtype=np.float32).reshape(-1, 2)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]; tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]
    a = np.abs(x).max(axis=1); obc = a >= 0.985
    s = 48000; w = []
    for i in range(0, len(a) // s + 1):
        q = a[i * s:(i + 1) * s]
        if len(q) == 0: continue
        r = 20 * np.log10(np.sqrt((x[i * s:(i + 1) * s] ** 2).mean()) + 1e-9)
        w.append('%d:%.0f%s' % (i, r, '!' * min(5, int((q >= 0.985).mean() * 100 // 0.3)) if (q >= 0.985).any() else ''))
    print('%-9s %6s LUFS  szczyt %5s dB  obcięte %.2f%%' % (os.path.basename(p)[:-4], I, tp, obc.mean() * 100)); print('   ', ' '.join(w))
