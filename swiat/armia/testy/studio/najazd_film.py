# -*- coding: utf-8 -*-
"""najazd_film.py <nazwa> <boty> <po ilu s od startu wydarzenia zacząć> <ile s> [rzuty na sekundę, 0 = trzymaj, -1 = nic] [klatki/s arkusza] [kolumny]
najazd Króla z prawdziwym naciskaniem spacji, film i arkusz klatek"""
import sys, re, os, json, time, subprocess, shutil
from wspolne import StudioMCP, SID, WYNIK, maska  # noqa: F401
TU = WYNIK
naz, boty, od, sek = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
rz = float(sys.argv[5]) if len(sys.argv) > 5 else 5
fps = float(sys.argv[6]) if len(sys.argv) > 6 else 2
kol = int(sys.argv[7]) if len(sys.argv) > 7 else 5
with StudioMCP() as s:
    def lua(k, serwer=False):
        P = 'local P=game:GetService("ServerScriptService").Armia.ArmiaProba\n' if serwer else 'local P=game.Players.LocalPlayer.PlayerGui.ArmiaProba\n'
        r = s.call('execute_luau', dict(studio_id=SID, code=P + k, datamodel_type='Server' if serwer else 'Client'))
        return maska(r['text'])
    print(lua('P:Invoke({ wydarzenie = 2, boty = %d }) return "ok"' % boty, True)[:200])
    t0 = time.time() + 4
    time.sleep(max(0, t0 + od - time.time()))
    print('start', maska(s.call('video_capture', dict(studio_id=SID, datamodel_type='Client', is_start=True))['text'])[:120])
    k0 = time.time()
    if rz == 0: s.call('user_keyboard_input', dict(studio_id=SID, datamodel_type='Client', actions=[dict(action='keyDown', key_code='Space')]))
    while time.time() - k0 < sek:
        if rz > 0:
            s.call('user_keyboard_input', dict(studio_id=SID, datamodel_type='Client', actions=[dict(action='keyPress', key_code='Space')]))
            time.sleep(max(0, 1 / rz - 0.03))
        else: time.sleep(0.2)
    if rz == 0: s.call('user_keyboard_input', dict(studio_id=SID, datamodel_type='Client', actions=[dict(action='keyUp', key_code='Space')]))
    t = s.call('video_capture', dict(studio_id=SID, datamodel_type='Client', is_start=False))['text']
    print('stan', lua('return game:GetService("HttpService"):JSONEncode(P:Invoke("stan"))')[:260], 'Krol', lua('return workspace:GetAttribute("Krol")'))
m = re.search(r'([A-Z]:[\\/]+[^"\n]*\.(?:mp4|webm|mov|mkv|avi))', t)
if not m: sys.exit('brak filmu: ' + maska(t)[:300])
sc = m.group(1).replace('\\\\', '\\')
kat = os.path.join(TU, 'filmy'); os.makedirs(kat, exist_ok=True)
cel = os.path.join(kat, naz + os.path.splitext(sc)[1]); shutil.copy2(sc, cel); print(os.path.getsize(cel))
ark = os.path.join(TU, 'zrzuty', naz + '.jpg')
w = 2400 // kol
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cel, '-vf', "fps=%g,scale=%d:-2,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='%%{pts\\:flt}':x=6:y=h-24:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6,tile=%dx%d" % (fps, w, kol, max(1, int(-(-sek * fps // kol)))), '-frames:v', '1', '-q:v', '4', ark])
print(ark)
