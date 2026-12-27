# -*- coding: utf-8 -*-
"""plynnosc.py <urządzenie> <jakość> : płynność kilku odsłon na symulowanym telefonie (średnia, 5% najgorszych, najdłuższa klatka)"""
import sys
from wspolne import StudioMCP, SID, WYNIK, maska  # noqa: F401
SC = [('zwykły', 1, '{{"sock",1}}', 6), ('rzadki tęczowy', 2, '{{"chef",3}}', 9), ('legenda', 4, '{{"rocket",1}}', 11), ('sekret złoty', 7, '{{"tuna",2}}', 15), ('pięć pudeł', 5, '{{"knight",1},{"long",1},{"wizard",1},{"astro",2},{"volcano",1}}', 16)]
if len(sys.argv) > 3: SC = [SC[int(x)] for x in sys.argv[3].split(',')]
with StudioMCP(timeout=200) as s:
    def lu(k, dm='Client'): return s.call('execute_luau', dict(studio_id=SID, code=k, datamodel_type=dm))['text']
    print(lu('''local d=game:GetService("StudioDeviceSimulatorService"); local ok,b=pcall(function() d:SetDeviceAsync("%s"); task.wait(.4); d:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft); task.wait(.4) end)
pcall(function() d:SetSimulatorControlAsync("Performance","graphics-play-quality","%s") end); task.wait(1.2) return tostring(ok).." "..tostring(b).." "..tostring(workspace.CurrentCamera.ViewportSize)''' % (sys.argv[1], sys.argv[2])))
    for n, nr, l, cz in SC:
        print(n, lu('''local P=game.Players.LocalPlayer.PlayerGui.ArmiaProba
local R=game:GetService("RunService")
P:Invoke("losuj",%d,%s)
local l,t0={},os.clock()
while os.clock()-t0<%g do table.insert(l,(R.RenderStepped:Wait())) end
local s=0 for _,x in l do s+=x end
local k=table.clone(l) table.sort(k,function(a,b) return a>b end)
local zle=0 for _,x in l do if x>1/28 then zle+=1 end end
local n5=math.max(1,#k//20) local s5=0 for i=1,n5 do s5+=k[i] end
local kiedy="" do local t=0 for i,x in l do t+=x if x>0.06 then kiedy..=string.format(" %%.1fs:%%dms",t,x*1000) end end end
return string.format("średnio %%.0f kl/s, 5%%%% najgorszych %%.0f, najdłuższa %%d ms, poniżej 28: %%d z %%d%%s",#l/s,n5/s5,k[1]*1000,zle,#l,kiedy)''' % (nr, l, cz)))
        lu('local P=game.Players.LocalPlayer.PlayerGui.ArmiaProba for i=1,6 do P:Invoke("dotknij") task.wait(.35) end return 1')
