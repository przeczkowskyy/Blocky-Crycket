# -*- coding: utf-8 -*-
"""play.py start [czekaj] | stop | stan '<json>' | stan -

start  : wycisza okno Studio, włącza Play; z „czekaj” wraca dopiero, gdy gra odpowiada (po wstępie)
stan   : surowe pola profilu na następną próbę, np. '{"wstep":true,"krok":5,"etap":12,"rekord":11,"swiat":2,"koty":{"disco:1:2":1},"talia":["disco:1:2"]}'
         („dzien” to tabela {"nr":1,"data":<dni od 1970>}); „-” kasuje. Przed zapisaniem miejsca zawsze skasować."""
import os, subprocess, time
import sys
from wspolne import StudioMCP, SID, TU, maska
A = sys.argv[1:] or ['?']


def luau(s, kod, gdzie='Edit'): return maska(s.call('execute_luau', dict(studio_id=SID, code=kod, datamodel_type=gdzie))['text'])


with StudioMCP() as s:
    if A[0] == 'start':
        subprocess.run([sys.executable, '-B', os.path.join(TU, '..', '..', '..', '..', 'tools', 'studio', 'dzwiek_studio.py'), 'studio_cicho'], capture_output=True)
        print(s.call('start_stop_play', dict(studio_id=SID, is_start=True))['text'][:120])
        if 'czekaj' in A:
            for _ in range(30):
                time.sleep(2)
                if 'true' in luau(s, "local P=game.Players.LocalPlayer.PlayerGui:FindFirstChild('ArmiaProba') return tostring(P~=nil and P:Invoke('stan')~=nil)", 'Client'): print('gotowe'); break
    elif A[0] == 'stop': print(s.call('start_stop_play', dict(studio_id=SID, is_start=False))['text'][:120])
    elif A[0] == 'stan':
        w = 'nil' if A[1] == '-' else '[==[%s]==]' % A[1]
        print(luau(s, 'workspace:SetAttribute("ProbaStan", %s) return tostring(workspace:GetAttribute("ProbaStan"))' % w)[:200])
    else: print(__doc__)
