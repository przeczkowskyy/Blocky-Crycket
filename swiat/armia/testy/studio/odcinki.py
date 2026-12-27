# -*- coding: utf-8 -*-
"""odcinki.py <nazwa> <ile odcinków po 29 s> [play] [fps arkusza] : ciągłe nagranie w kawałkach (limit Studio: 30 s), po każdym arkusz klatek.
play = najpierw startuje próbę Play"""
import sys, re, os, json, time, subprocess, shutil
from wspolne import StudioMCP, SID, WYNIK, maska  # noqa: F401
TU = WYNIK
naz, ile = sys.argv[1], int(sys.argv[2])
play = 'play' in sys.argv
fps = next((float(x) for x in sys.argv[3:] if re.fullmatch(r'[\d.]+', x)), 1)
kat = os.path.join(TU, 'filmy'); os.makedirs(kat, exist_ok=True)
with StudioMCP(timeout=120) as s:
    if play: print(s.call('start_stop_play', dict(studio_id=SID, is_start=True))['text'][:80])
    for i in range(ile):
        for _ in range(12):
            r = s.call('video_capture', dict(studio_id=SID, datamodel_type='Client', is_start=True))
            if not r['is_error'] and 'uccess' in r['text']: break
            time.sleep(0.7)
        t0 = time.time(); time.sleep(28.6)
        r = s.call('video_capture', dict(studio_id=SID, datamodel_type='Client', is_start=False)); t = r['text']
        m = re.search(r'"video":"([^"]+\.mp4)"', t)
        if not m: print(i, t[:200]); continue
        sc = m.group(1).replace('\\\\', '\\')
        cel = os.path.join(kat, '%s_%d.mp4' % (naz, i)); shutil.copy2(sc, cel)
        kol = 6; w = 400; n = int(29 * fps)
        ark = os.path.join(TU, 'zrzuty', '%s_%d.jpg' % (naz, i))
        subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', cel, '-vf', "fps=%g,scale=%d:-2,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='%%{pts\\:flt}':x=6:y=h-24:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6,tile=%dx%d" % (fps, w, kol, max(1, -(-n // kol))), '-frames:v', '1', '-q:v', '4', ark])
        print(i, cel, os.path.getsize(cel) // 1024, 'KB', flush=True)
time.sleep(3)
