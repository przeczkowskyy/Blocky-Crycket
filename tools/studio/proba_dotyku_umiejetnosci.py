#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Przeciąganie umiejętności na sloty walki (zakładka SKILLS drzewka) myszką albo palcem — Play, świeży gracz bez zapisu.

    python -B tools/studio/proba_dotyku_umiejetnosci.py <folder wyników poza repo> --studio <id>
        [--urzadzenie samsung_galaxy_a06 | --urzadzenie komputer]

Karol 1.01.2027 („lepsze ekwipowanie skilli, też żeby można było przeciągnąć”). Sprawdza: umiejętność z siatki ląduje
w wolnym slocie, na zajętym slocie podmienia, slot na slot zamienia miejscami, wyniesiona poza sloty schodzi, sloty
świecą w trakcie przeciągania, dwuklik zakłada i zdejmuje; w trakcie przeciągania zostaje zrzut ekranu. Kod wyjścia 0 = wszystko OK. Wspólna część: dotyk_telefon.py.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402

GRACZ = r'''local g=game:GetService("Players"):GetPlayers()[1] local H=game:GetService("HttpService")
local D=require(game:GetService("ReplicatedStorage").Shared.SkillTreeData)
g:SetAttribute("Class","Warrior") task.wait(.5)
local lv,um={Player_Slot1=1,Player_Slot2=1,Player_Slot3=1},{}
local ids={} for id,n in D.Nodes do if n.branch=="Skills" and n.stat~="SkillSlots" and n.engine and D.forClass(n,"Warrior") then table.insert(ids,id) end end
table.sort(ids) for i=1,math.min(5,#ids) do lv[ids[i]]=1 table.insert(um,ids[i]) end
lv[D.FIRST_CLASS_SKILL.Warrior]=1
g:SetAttribute("SkillTree",H:JSONEncode(lv)) task.wait(1)
return H:JSONEncode({um=um,wybor=g:GetAttribute("SkillLoadout")})'''
STAN = r'''local pl=game:GetService("Players").LocalPlayer local g=pl.PlayerGui.SkillTree local H=game:GetService("HttpService")
local function r(o) local a,s=o.AbsolutePosition,o.AbsoluteSize return {a.X,a.Y,s.X,s.Y} end
local z=g:FindFirstChild("SkillsTab",true) if not z then return H:JSONEncode({brak=true}) end
local sl,ka={},{} for _,x in z:GetDescendants() do if x.Name=="Hit" and x:IsA("GuiObject") then
local n=x.Parent.Name if n:match("^Slot%d") then sl[n]=r(x) else ka[n]=r(x) end end end
local p=z:FindFirstChild("Strip",true)
local sw={} for _,x in z:GetDescendants() do if x.Name=="DropGlow" then sw[x.Parent.Name]=if x.ImageColor3.R>0.8 then "zloty" else "zielony" end end
return H:JSONEncode({okno=g.Enabled,widac=z.Visible,sloty=sl,kafle=ka,pas=if p and p.Visible then r(p) else nil,
swieci=sw,wybor=H:JSONDecode(pl:GetAttribute("SkillLoadout") or "[]"),duch=z:FindFirstChild("DragGhost",true)~=nil,ekran={g.AbsoluteSize.X,g.AbsoluteSize.Y}})'''


def srodek(r):
    return r[0] + r[2] / 2, r[1] + r[3] / 2


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--studio", required=True)
    ap.add_argument("--urzadzenie", default="samsung_galaxy_a06")
    a = ap.parse_args()
    komputer = a.urzadzenie == "komputer"
    with Telefon(a.folder, a.studio, None if komputer else a.urzadzenie) as t:
        def stan():
            return json.loads(t.lu(STAN))

        def przeciagnij(z, do, zrzut=None):
            """Jak palec: w górę z pasa na telefonie (ruch w bok przewija pas), potem nad cel."""
            kroki = [(z[0], z[1] - 30), (z[0] + (do[0] - z[0]) * .4, z[1] + (do[1] - z[1]) * .6), (do[0], do[1]), (do[0] + 2, do[1])]
            ak = [{"action": "moveTo", "x": z[0] + t.dx, "y": z[1]}, {"action": "mouseButtonDown", "mouse_button": "left"},
                  {"action": "wait", "wait_time_ms": 120}]
            for x, y in kroki:
                ak += [{"action": "moveTo", "x": x + t.dx, "y": y}, {"action": "wait", "wait_time_ms": 90}]
            if zrzut:
                t.call("user_mouse_input", {"datamodel_type": "Client", "actions": ak})
                st = stan()
                t.punkt("w trakcie widać przeciąganą ikonę", st["duch"])
                t.punkt("sloty świecą, wskazany na złoto", st["swieci"] == {"Slot1": "zielony", "Slot2": "zloty", "Slot3": "zielony"}, st["swieci"])
                t.zrzut(zrzut)
                # samo puszczenie przycisku w osobnym wywołaniu narzędzia ginie — najpierw trzeba ruszyć wskaźnikiem
                ak = [{"action": "moveTo", "x": do[0] + t.dx, "y": do[1]}, {"action": "wait", "wait_time_ms": 90}]
            ak.append({"action": "mouseButtonUp", "mouse_button": "left"})
            t.call("user_mouse_input", {"datamodel_type": "Client", "actions": ak})
            time.sleep(1.2)
            return stan()

        g = json.loads(t.lu(GRACZ, "Server"))
        t.punkt("umiejętności i trzy sloty", len(g["um"]) >= 4, g)
        t.otworz("SkillsTab")
        time.sleep(1.5)
        st = stan()
        t.punkt("zakładka SKILLS otwarta", st.get("okno") and st.get("widac"), {k: st.get(k) for k in ("wybor", "pas", "ekran")})
        t.zmierz(3, 3)
        t.zrzut("start")
        st = stan()
        wolne = [u for u in g["um"] if u not in st["wybor"] and u in st["kafle"]]
        if st.get("pas"):  # na telefonie tylko kafelki w widocznej części pasa
            p = st["pas"]
            wolne = [u for u in wolne if p[0] < srodek(st["kafle"][u])[0] < p[0] + p[2]]
        t.punkt("są niezałożone umiejętności na ekranie", len(wolne) >= 2, wolne)
        u1, u2 = wolne[0], wolne[1]
        pierwsza = st["wybor"][0]
        st = przeciagnij(srodek(st["kafle"][u1]), srodek(st["sloty"]["Slot2"]), "przeciaganie")
        t.punkt("z siatki na wolny slot", st["wybor"][1] == u1, st["wybor"])
        t.zrzut("po_zalozeniu")
        st = przeciagnij(srodek(st["sloty"]["Slot2"]), srodek(st["sloty"]["Slot1"]))
        t.punkt("slot na slot zamienia miejscami", st["wybor"][:2] == [u1, pierwsza], st["wybor"])
        if u2 in st["kafle"]:
            st = przeciagnij(srodek(st["kafle"][u2]), srodek(st["sloty"]["Slot1"]))
            t.punkt("na zajęty slot podmienia", st["wybor"][0] == u2, st["wybor"])
        t.punkt("slot 2 dalej zajęty przed zdjęciem", st["wybor"][1] != "", st["wybor"])
        m = srodek(st["sloty"]["Slot2"])
        st = przeciagnij(m, (m[0], min(st["ekran"][1] - 12, m[1] + st["ekran"][1] * .45)))
        t.punkt("poza sloty zdejmuje", st["wybor"][1] == "", st["wybor"])
        t.punkt("po puszczeniu nie ma ducha ani poświaty", not st["duch"] and not st["swieci"], st["swieci"])
        # dwuklik: jak w ekwipunku — zakłada w pierwszym wolnym slocie, a na założonej zdejmuje
        u3 = next(u for u in wolne if u not in st["wybor"])
        t.dwa_razy(*srodek(st["kafle"][u3]))
        st = stan()
        t.punkt("dwuklik zakłada w wolnym slocie", st["wybor"][1] == u3, st["wybor"])
        t.zrzut("po_dwukliku")
        t.dwa_razy(*srodek(st["sloty"]["Slot2"]))
        st = stan()
        t.punkt("dwuklik na slocie zdejmuje", u3 not in st["wybor"], st["wybor"])
        return t.kod()


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8")
    sys.exit(main())
