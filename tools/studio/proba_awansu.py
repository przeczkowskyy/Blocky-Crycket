#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: awans na poziom przy kocie (Paweł 23.12.2026) — krąg, skok z obrotem, LEVEL UP! ze strzałką, pod nim „+N” Diamentów.

    python -B tools/studio/proba_awansu.py <folder wyników poza repo> --studio <id> [--urzadzenie samsung_galaxy_a06] [--film]

Świeży gracz bez zapisu; poziom podnosi serwer (atrybut Level, ta sama droga co po walce: stan gracza dopisuje Diamenty).
Sprawdza: napis pokazuje tyle Diamentów, ile naprawdę doszło (1 i 3 poziomy), kot skacze i obraca się przodem do kamery,
po pokazie nic nie zostaje, ruch przerywa pozę, schowany HUD (walka) gasi efekt, konsola bez błędów awansu.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402
from proba_uwag_karola import Komputer, PG  # noqa: E402

GOTOWY = PG + '''local t0=os.clock() repeat task.wait(.2) until (pl:GetAttribute("LoadingDone") and pg:FindFirstChild("HUD") and pg.HUD.Enabled) or os.clock()-t0>40
task.wait(5) return tostring(pl:GetAttribute("Level")).." "..tostring(workspace.KotyRasSwiatLokalne:FindFirstChild(pl.Name)~=nil)'''
# klient mierzy pokaz klatka po klatce, serwer w tym czasie podnosi poziom
POMIAR = PG + '''_G.AW=nil task.spawn(function() local w={klatek=0,skok=0,maksObrot=0,przodem=-1,napisy={},czesci=0,zostalo=true}
local kot=workspace.KotyRasSwiatLokalne[pl.Name] local hrp=kot.HumanoidRootPart local lt=kot.LowerTorso
local R=game:GetService("RunService") local t0=os.clock() local start=nil
while os.clock()-t0<9 do R.RenderStepped:Wait() local e=workspace:FindFirstChild("AwansEfekt")
 if e and not start then start=os.clock() end
 if start then w.klatek+=1 local t=os.clock()-start local P=Vector3.new(1,0,1)
  local tu=pl.Character.HumanoidRootPart.Position*P w.od=w.od or tu w.droga=math.floor((tu-w.od).Magnitude*10)/10
  if e and e:FindFirstChild("Kotwica") then w.odstaje=math.max(w.odstaje or 0,math.floor((e.Kotwica.Position*P-tu).Magnitude*100)/100) end
  local o=hrp.CFrame:ToObjectSpace(lt.CFrame) w.skok=math.max(w.skok,o.Position.Y-.125)
  local d=lt.CFrame.LookVector*Vector3.new(1,0,1) local k=(workspace.CurrentCamera.CFrame.Position-lt.Position)*Vector3.new(1,0,1)
  if t>1.6 and t<2.6 then w.przodem=math.max(w.przodem,d.Unit:Dot(k.Unit)) end
  local S=game:GetService("SoundService") local r,st=S:FindFirstChild("AwansRetro"),S:FindFirstChild("StanGraczaAwans")
  if r and r.IsPlaying and r.TimeLength>0 then w.retro={math.floor(r.TimeLength*100)/100,r.SoundGroup and r.SoundGroup.Name or "brak grupy",math.floor((w.retro and w.retro[3] or t)*100)/100} end
  if st and st.IsPlaying then w.stary=math.max(w.stary or 0,st.Volume) end
  if e then w.czesci=math.max(w.czesci,#e:GetDescendants()) local b=pg.Awans:FindFirstChild("NapisAwansu")
   if b and t>2.1 and #w.napisy==0 then local ek=workspace.CurrentCamera.ViewportSize w.widac=b.Visible
    for _,x in b:GetDescendants() do if x:IsA("TextLabel") or x:IsA("ImageLabel") then local a,s=x.AbsolutePosition,x.AbsoluteSize
     if x:IsA("TextLabel") then table.insert(w.napisy,x.Text) w.widac=w.widac and x.TextFits and x.TextTransparency==0 end
     w.widac=w.widac and s.Y>14 and a.X>=0 and a.X+s.X<=ek.X and a.Y>=-60 and a.Y+s.Y<=ek.Y w[x.Name=="TextLabel" and "up" or x.Name]={math.floor(a.X),math.floor(a.Y),math.floor(s.X),math.floor(s.Y)} end end end
  elseif t>.2 then w.czas=t break end end end
 task.wait(1) w.zostalo=workspace:FindFirstChild("AwansEfekt")~=nil or #pg.Awans:GetChildren()>0 local g=pl.Character.HumanoidRootPart.CFrame.LookVector w.wrocil=hrp.CFrame.LookVector:Dot(g)
 w.od=nil w.fps=w.klatek/math.max(.1,w.czas or 9) _G.AW=w end) return "ok"'''
POZIOM = '''local g=game:GetService("Players"):GetPlayers()[1] local a=g:GetAttribute("Gems") or 0 g:SetAttribute("Level",g:GetAttribute("Level")+%d)
task.wait(1.5) return tostring((g:GetAttribute("Gems") or 0)-a)'''
WYNIK = PG + 'local t0=os.clock() while not _G.AW and os.clock()-t0<12 do task.wait(.1) end return H:JSONEncode(_G.AW or {})'


# id dźwięku wpisane w AwansClient; 0 = jeszcze niewgrany, wtedy punktu o dźwięku nie ma
DZWIEK = int(re.search(r"DZWIEK_ID, DZWIEK_GLOSNOSC = (\d+)", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "client", "AwansClient.client.luau"), encoding="utf-8").read()).group(1))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--studio", required=True)
    ap.add_argument("--urzadzenie")
    ap.add_argument("--film", action="store_true")
    a = ap.parse_args()
    with (Telefon(a.folder, a.studio, a.urzadzenie) if a.urzadzenie else Komputer(a.folder, a.studio)) as t:
        s = t.lu(GOTOWY)
        t.punkt("gracz w grze, kot stoi", s.endswith("true"), s)

        def awans(ile, nazwa, przed=None, kamera=None):
            if kamera:
                t.lu(kamera)
            if a.film:
                t.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            t.lu(POMIAR)
            doszlo = t.lu(POZIOM % ile, "Server")
            if przed:
                t.lu(przed)
            elif not a.film:
                t.zrzut(nazwa)
            w = json.loads(t.lu(WYNIK) or "{}")
            if a.film:
                z = json.loads(t.call("video_capture", {"is_start": False, "datamodel_type": "Client"})["text"])
                film = next((v for v in list(z.values()) + list((z.get("artifacts") or z.get("paths") or {}).values()) if isinstance(v, str) and v.endswith((".mp4", ".webm"))), None)
                if film:
                    cel = os.path.join(a.folder, nazwa)
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", film, "-an", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", cel + ".mp4"])
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", cel + ".mp4", "-vf", "fps=6,scale=480:-2,tile=5x7", "-frames:v", "1", cel + ".jpg"])
                else:
                    print("   brak filmu:", str(z)[:300])
            return doszlo, w

        for ile, nazwa in ((1, "awans_1"), (3, "awans_3")):
            d, w = awans(ile, nazwa)
            t.punkt("%d poziom(y): napis zgodny z Diamentami, które doszły" % ile, d != "0" and "+" + d in w.get("napisy", []) and "LEVEL UP!" in w["napisy"], [d, w.get("napisy")])
            t.punkt("kot skacze i staje przodem do kamery, potem wraca", w.get("skok", 0) > 1.5 and w.get("przodem", 0) > 0.95 and w.get("wrocil", 0) > 0.99,
                    {k: round(w.get(k, 0), 2) for k in ("skok", "przodem", "wrocil", "czas", "fps")})
            up, ile_r = w.get("up", [0] * 4), w.get("Ile", [0] * 4)
            t.punkt("LEVEL UP! i pod nim Diamenty w całości na ekranie, po pokazie nic nie zostaje", w.get("widac") and ile_r[1] > up[1] and not w.get("zostalo"),
                    {k: w.get(k) for k in ("up", "Ile", "Diament", "czesci")})
            if DZWIEK:
                r = w.get("retro") or [0, "", 9]
                t.punkt("gra dźwięk retro (cały plik, od początku pokazu), stary milczy", r[0] > 2.5 and r[2] < 0.5 and not w.get("stary"), {"retro": w.get("retro"), "stary": w.get("stary")})
        d, w = awans(1, "awans_ruch", przed='local p=game:GetService("Players").LocalPlayer local h=p.Character.Humanoid local R=game:GetService("RunService") '
                     # po skryptach sterowania, inaczej zerują ruch w tej samej klatce i kot stoi (tak było do 23.12)
                     'R:BindToRenderStep("ProbaAwansuRuch",Enum.RenderPriority.Last.Value,function() h:Move(workspace.CurrentCamera.CFrame.RightVector*Vector3.new(1,0,1)) end) '
                     'task.wait(2.2) R:UnbindFromRenderStep("ProbaAwansuRuch") h:Move(Vector3.zero) return "ok"')
        t.punkt("awans w ruchu: krąg idzie z kotem, kot wraca do biegu", w.get("droga", 0) > 10 and w.get("odstaje", 9) < 1.5 and w.get("wrocil", 0) > 0.99 and not w.get("zostalo"),
                {k: w.get(k) for k in ("droga", "odstaje", "wrocil", "czas")})
        d, w = awans(1, "awans_walka", przed=PG + 'pg.HUD.Enabled=false task.wait(.5) local j=workspace:FindFirstChild("AwansEfekt")~=nil pg.HUD.Enabled=true return tostring(j)')
        t.punkt("schowany HUD (walka) gasi efekt", w.get("czas", 9) < 3 and not w.get("zostalo"), w.get("czas"))
        k = t.call("get_console_output", {})["text"] or ""
        zle = [x for x in k.splitlines() if ("Awans" in x or "KotRasySwiat" in x or "KlipyKota" in x) and ("rror" in x or "attempt" in x or "warn" in x.lower())]
        t.punkt("konsola bez błędów awansu", not zle, zle[:4] or "")
        kod = t.kod()
    sys.exit(kod)


if __name__ == "__main__":
    main()
