# -*- coding: utf-8 -*-
"""film.py <nazwa> <sekundy> "<kod klienta z P>" [fps arkusza] [kolumny] : nagranie wideo ze Studio + arkusz klatek"""
import sys, re, os, json, time, subprocess, glob, shutil
from wspolne import StudioMCP, SID, WYNIK, maska  # noqa: F401
TU = WYNIK
naz, sek, kod = sys.argv[1], float(sys.argv[2]), sys.argv[3]
fps = float(sys.argv[4]) if len(sys.argv) > 4 else 4
kol = int(sys.argv[5]) if len(sys.argv) > 5 else 6
opozn = float(sys.argv[6]) if len(sys.argv) > 6 else 0  # najpierw kod, potem tyle sekund czekania i dopiero nagranie
with StudioMCP() as s:
    if opozn > 0 and kod != '-':
        t1 = time.time()
        r = s.call('execute_luau', dict(studio_id=SID, code='local P=game.Players.LocalPlayer.PlayerGui.ArmiaProba\n' + kod, datamodel_type='Client'))
        if r['is_error'] or 'rror' in r['text']: print(maska(r['text'])[:600])
        kod = '-'
        time.sleep(max(0, opozn - (time.time() - t1)))
    r = s.call('video_capture', dict(studio_id=SID, datamodel_type='Client', is_start=True)); print('start', maska(r['text'])[:200])
    t0 = time.time()
    if kod != '-':
        r = s.call('execute_luau', dict(studio_id=SID, code='local P=game.Players.LocalPlayer.PlayerGui.ArmiaProba\n' + kod, datamodel_type='Client'))
        if r['is_error'] or 'rror' in r['text']: print(maska(r['text'])[:600])
    time.sleep(max(0, sek - (time.time() - t0)))
    r = s.call('video_capture', dict(studio_id=SID, datamodel_type='Client', is_start=False)); print('stop', maska(r['text'])[:900])
    t = r['text']
m = re.search(r'\{.*\}', t, re.S)
sc = None
if m:
    try:
        d = json.loads(m.group(0))
        def szukaj(o):
            if isinstance(o, dict):
                for v in o.values():
                    x = szukaj(v)
                    if x: return x
            elif isinstance(o, list):
                for v in o:
                    x = szukaj(v)
                    if x: return x
            elif isinstance(o, str) and re.search(r'\.(mp4|webm|mov|mkv|avi)$', o): return o
        sc = szukaj(d)
    except Exception as e: print('json', e)
if not sc:
    m = re.search(r'([A-Z]:[\\/][^"\n]*\.(?:mp4|webm|mov|mkv|avi))', t)
    sc = m.group(1) if m else None
if not sc: sys.exit('brak pliku wideo')
kat = os.path.join(TU, 'filmy'); os.makedirs(kat, exist_ok=True)
cel = os.path.join(kat, naz + os.path.splitext(sc)[1]); shutil.copy2(sc, cel); print(cel, os.path.getsize(cel))
print(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,nb_frames,duration', '-of', 'csv=p=0', cel], capture_output=True, text=True).stdout.strip())
ark = os.path.join(TU, 'zrzuty', naz + '.jpg')
w = 2400 // kol
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cel, '-vf', "fps=%g,scale=%d:-2,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='%%{pts\\:flt}':x=6:y=h-24:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6,tile=%dx%d" % (fps, w, kol, max(1, int(-(-sek * fps // kol)))), '-frames:v', '1', '-q:v', '4', ark])
print(ark)
