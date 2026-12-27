# -*- coding: utf-8 -*-
"""film_okna.py <nazwa> <sekundy> "<kod klienta z P>" [opóźnienie] ["s@3.5:<kod serwera z P>" | "k@5:<kod klienta z P>" ...]
nagranie prawdziwego okna gry, razem z napisami AlwaysOnTop (paski życia, liczby), których video_capture nie rysuje.
Widok komputera (komputer.luau), okno Studio na wierzchu; nazwę konta podmieniamy na CAT BOSS przed startem."""
import sys, os, time, subprocess, ctypes, threading
from ctypes import wintypes
from wspolne import StudioMCP, SID, WYNIK, maska
TU = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(TU, '..', '..', '..', '..', 'tools'))
import studio_okno
naz, sek, kod = sys.argv[1], float(sys.argv[2]), sys.argv[3]
opozn = float(sys.argv[4]) if len(sys.argv) > 4 else 0
zdarzenia = []
for a in sys.argv[5:]:
    gl, _, tresc = a.partition(':'); co, _, kiedy = gl.partition('@'); zdarzenia.append((float(kiedy), co, tresc))
u = ctypes.windll.user32; u.SetProcessDPIAware()
h = [x for x in studio_okno.okna_studio() if 'Studio' in x[1]][0][0]
studio_okno.na_wierzch(h); r = wintypes.RECT(); u.GetWindowRect(ctypes.c_void_p(h), ctypes.byref(r))
BEZ_NAZWY = """local p=game.Players.LocalPlayer local a,b=string.lower(p.Name),string.lower(p.DisplayName)
for _,k in {p.PlayerGui,workspace} do for _,x in k:GetDescendants() do if x:IsA('TextLabel') then local s=string.lower(x.Text) if string.find(s,a,1,true) or string.find(s,b,1,true) then x.Text='CAT BOSS' end end end end return 1"""
P = {'k': ('local P=game.Players.LocalPlayer.PlayerGui.ArmiaProba\n', 'Client'), 's': ('local P=game.ServerScriptService.Armia.ArmiaProba\n', 'Server')}
kat = os.path.join(WYNIK, 'filmy'); os.makedirs(kat, exist_ok=True); cel = os.path.join(kat, naz + '.mp4')
with StudioMCP() as s:
    def lu(co, tresc):
        w = s.call('execute_luau', dict(studio_id=SID, code=P[co][0] + tresc, datamodel_type=P[co][1]))
        if w['is_error'] or 'rror' in w['text']: print(maska(w['text'])[:300])
    v = s.call('execute_luau', dict(studio_id=SID, code='local v=workspace.CurrentCamera.ViewportSize return v.X..","..v.Y', datamodel_type='Client'))['text'].strip().strip('"')
    w, k = [int(float(q)) // 2 * 2 for q in v.split(',')]
    s.call('execute_luau', dict(studio_id=SID, code=BEZ_NAZWY, datamodel_type='Client'))
    if kod != '-': lu('k', kod)
    time.sleep(opozn)
    # gdigrab, nie ddagrab: na monitorze HDR ddagrab prześwietla kolory
    t0 = time.time()
    f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-thread_queue_size', '256', '-f', 'gdigrab', '-framerate', '30', '-draw_mouse', '0', '-offset_x', str(r.left + 2), '-offset_y', str(r.top + 196), '-video_size', '%dx%d' % (w, k),
        '-t', str(sek), '-i', 'desktop', '-vf', 'scale=1280:-2:flags=bicubic,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', cel])
    for kiedy, co, tresc in sorted(zdarzenia):
        time.sleep(max(0, kiedy - (time.time() - t0))); lu(co, tresc)
    f.wait()
ark = os.path.join(WYNIK, 'zrzuty', naz + '.jpg')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cel, '-vf', "fps=1,scale=600:-2,tile=4x%d" % max(1, -(-int(sek) // 4)), '-frames:v', '1', ark])
print(cel, os.path.getsize(cel) // 1024, 'KB')
print(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,nb_frames,duration', '-of', 'csv=p=0', cel], capture_output=True, text=True).stdout.strip())
