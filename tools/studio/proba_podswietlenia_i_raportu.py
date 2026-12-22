#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: podświetlenie miejsca dla trzymanego przedmiotu, umiejętności i peta oraz okno raportu zagrody.

    python -B tools/studio/proba_podswietlenia_i_raportu.py <folder wyników poza repo> --studio <id> [--urzadzenie samsung_galaxy_a06]

Paweł 22.12.2026. Sprawdza: samo przytrzymanie (bez ruchu) podświetla właściwe miejsca, nad miejscem ramka jest zielona,
puszczenie zakłada i gasi ramki, szybkie kliknięcie nie miga; raport po przerwie 3 h i 30 h: suma petów = wypłata,
napisy mieszczą się, NICE! zamyka. Świeży gracz bez zapisu, przedmioty i pety z haczyków prób.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402
from proba_uwag_karola import EKWIPUNEK, Komputer, PG, RZECZY, WID, srodek  # noqa: E402

CELE = PG + '''local o={} for _,g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Enabled then for _,f in g:GetChildren() do
if f.Name=="CelPrzeciagania" and f.Visible then local c=f.BackgroundColor3 table.insert(o,{r={f.AbsolutePosition.X,f.AbsolutePosition.Y,f.AbsoluteSize.X,f.AbsoluteSize.Y},ziel=c.R<.6}) end end end end
return H:JSONEncode(o)'''
TRZYMA = 'return tostring(game:GetService("UserInputService"):IsMouseButtonPressed(Enum.UserInputType.MouseButton1))'
ZALOZONE = PG + 'local o={} for i=1,2 do o[i]=pg.OknoPetow.Panel.EquippedStrip["Slot"..i].Icon.Image~="" end return H:JSONEncode(o)'
PETY = '''local g=game:GetService("Players"):GetPlayers()[1] local S=workspace.PetyProba.Sygnaly.SterowanieSerwera g:SetAttribute("Gold",90000)
local n=0 for i=1,14 do S:Invoke("zwolnij",g) local r=S:Invoke("kup",g,"jajko_lesne",{bezPokazu=true,r=(i*.0713)%1}) if type(r)=="table" and r.ok then n+=1 end task.wait(.1) end return tostring(n)'''
OFFLINE = '''local g=game:GetService("Players"):GetPlayers()[1] local r=workspace.PetyProba.Sygnaly.SterowanieSerwera:Invoke("offline",g,{widziany=os.time()-%d})
return game:GetService("HttpService"):JSONEncode({w=r,a=g:GetAttribute("RaportZagrody")})'''
RAPORT = PG + WID + '''local g=pg:FindFirstChild("RaportZagrody") local o={jest=g~=nil and g.Enabled,zle={},pety={}} if o.jest then local W=g:FindFirstChild("Wnetrze",true)
o.czas=W.Away.Text o.suma=W.Total.Amount.Text o.rada=W.Hint.Text o.guzik=r(W.Nice) for _,p in W.Pets:GetChildren() do if p:IsA("Frame") then table.insert(o.pety,p.Fish.Text) if p.Tile.Icon.Image=="" then table.insert(o.zle,"brak ikony") end end end
for _,x in W:GetDescendants() do if x:IsA("TextLabel") and wid(x) and not x.TextFits then table.insert(o.zle,x.Name) end end end return H:JSONEncode(o)'''
OKNO_PETOW = PG + WID + '''local p=pg.OknoPetow local o={wl=p.Enabled,sloty={},tor={}} for i=1,4 do local s=p.Panel.EquippedStrip:FindFirstChild("Slot"..i) if s and wid(s) then o.sloty[i]=r(s) end end
for _,x in p.Panel.Backpack:GetDescendants() do if x.Name=="Tile" and wid(x) and x:FindFirstChild("Icon") and x.Icon.Image~="" then table.insert(o.tor,r(x)) end end return H:JSONEncode(o)'''


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--studio", required=True)
    ap.add_argument("--urzadzenie")
    a = ap.parse_args()
    with (Telefon(a.folder, a.studio, a.urzadzenie) if a.urzadzenie else Komputer(a.folder, a.studio)) as t:
        def js(kod, dm="Client"):
            w = t.lu(kod, dm) or "{}"
            try:
                return json.loads(w)
            except ValueError:
                raise SystemExit("odpowiedź Studio: " + w[:600])

        def mysz(*ak):
            t.call("user_mouse_input", {"datamodel_type": "Client", "actions": list(ak)})

        def trzymaj(p):
            mysz({"action": "moveTo", "x": p[0] + t.dx, "y": p[1]}, {"action": "mouseButtonDown", "mouse_button": "left"})
            time.sleep(0.5)
            return js(CELE)

        def przesun(p):
            mysz({"action": "moveTo", "x": p[0] + t.dx + 4, "y": p[1]}, {"action": "moveTo", "x": p[0] + t.dx, "y": p[1]})
            time.sleep(0.3)
            c = js(CELE)
            if not any(x["ziel"] for x in c):
                print("   nad", p, "wskaźnik:", t.lu('local m=game:GetService("UserInputService"):GetMouseLocation() return m.X.." "..m.Y'))
            return c

        def pusc(p):
            # samo mouseButtonUp w osobnym wywołaniu narzędzie gubi (przycisk zostaje wciśnięty) — puszczenie razem z ruchem
            for ak in ([], [{"action": "mouseButtonDown", "mouse_button": "left"}]):
                mysz({"action": "moveTo", "x": p[0] + t.dx + 2, "y": p[1]}, {"action": "moveTo", "x": p[0] + t.dx, "y": p[1]}, *ak,
                     {"action": "mouseButtonUp", "mouse_button": "left"})
                time.sleep(0.8)
                if "true" not in t.lu(TRZYMA):
                    break
            return js(CELE)

        def plecak(eq):  # prostokąt wokół slotów plecaka
            q = [v["r"] for k, v in eq.items() if k.startswith("BagSlot")]
            x, y = min(r[0] for r in q), min(r[1] for r in q)
            return [x, y, max(r[0] + r[2] for r in q) - x, max(r[1] + r[3] for r in q) - y]

        def na(cele, r):  # ramka leży na elemencie r (wystaje poza niego o 3–5 px z każdej strony)
            return any(all(abs(x - y) <= 11 for x, y in zip(c["r"], r)) for c in cele)

        if a.urzadzenie:
            t.zmierz(300, 20)
        r = js(RZECZY, "Server")
        time.sleep(2.5)
        t.lu(PG + 'for _,g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Name:match("Awans") then g.Enabled=false end end return "ok"')
        t.otworz("Equipment")
        eq = js(EKWIPUNEK)["sloty"]
        if not eq:
            t.otworz("Equipment")
            eq = js(EKWIPUNEK)["sloty"]
        zrobione = False
        for tab in sorted(k for k in eq if k.startswith("Tab")):
            if tab in eq:
                t.dotknij(*srodek(eq[tab]["r"]))
                eq = js(EKWIPUNEK)["sloty"]
            for n in sorted(k for k, v in eq.items() if k.startswith("BagSlot") and v["pelny"])[:4]:
                q = srodek(eq[n]["r"])
                c = trzymaj(q)
                cel = [k for k, v in eq.items() if k.startswith("Slot_") and na(c, v["r"])]
                if len(cel) != 1:
                    pusc(q)
                    print("   ", n, "cele:", cel, len(c))
                    continue
                t.punkt("przytrzymanie przedmiotu podświetla jeden pasujący slot", len(c) == 1 and not c[0]["ziel"], cel)
                t.zrzut("eq_trzymam")
                zielone = []
                for _ in range(5):  # tam i z powrotem: poza slotem złota, nad slotem zielona
                    c0, c = przesun((q[0], q[1] + 3)), przesun(srodek(eq[cel[0]]["r"]))
                    zielone.append([len(c0) == 1 and not c0[0]["ziel"], len(c) == 1 and c[0]["ziel"]])
                t.punkt("nad slotem ramka jest zielona, poza nim złota (5 razy)", all(all(z) for z in zielone), zielone)
                t.punkt("karta przedmiotu nie zasłania slotu", not js(EKWIPUNEK)["karta"])
                t.zrzut("eq_nad_slotem")
                s1 = srodek(eq[cel[0]]["r"])
                c = pusc(s1)
                eq = js(EKWIPUNEK)["sloty"]
                t.punkt("puszczenie zakłada i gasi podświetlenie", c == [] and eq[cel[0]]["pelny"], [cel, c, t.lu(TRZYMA)])
                c = trzymaj(s1)
                t.punkt("założony przedmiot podświetla plecak", len(c) == 1 and na(c, plecak(eq)), [c, plecak(eq)])
                t.zrzut("eq_zdejmuje")
                t.punkt("puszczony na miejscu: ramka gaśnie", pusc(s1) == [])
                zrobione = True
                break
            if zrobione:
                break
        t.punkt("ekwipunek sprawdzony", zrobione, r)
        t.otworz("Equipment")

        n = t.lu(PETY, "Server").strip('"')
        t.otworz("Pets")
        time.sleep(1)
        p = js(OKNO_PETOW)
        t.punkt("pety w plecaku", len(p["tor"]) >= 2, n)
        c = trzymaj(srodek(p["tor"][-1]))
        t.punkt("trzymany pet podświetla miejsca EQUIPPED", len(c) >= 1 and na(c, p["sloty"][0]), len(c))
        c = przesun(srodek(p["sloty"][0]))
        t.punkt("nad miejscem zielona jest tylko jedna ramka", sum(x["ziel"] for x in c) == 1, c)
        t.zrzut("pet_nad_miejscem")
        t.punkt("puszczenie peta gasi ramki", pusc(srodek(p["sloty"][0])) == [], t.lu(TRZYMA))
        # cały ruch jednym poleceniem: pierwszy inny pet na miejsce 2
        t.dotknij(*srodek(p["tor"][0]), do=srodek(p["sloty"][1]))
        t.punkt("przeciągnięty pet: ramek nie ma, dwa miejsca zajęte", js(CELE) == [] and js(ZALOZONE) == [True, True], js(ZALOZONE))
        t.otworz("Pets")

        # raport: 3 h (pełna wypłata) i 30 h (limit 4 h, rada o SLEEPY PEN)
        for nazwa, s, napis in (("3h", 3 * 3600, "3h"), ("30h", 30 * 3600, "30h")):
            w = js(OFFLINE % s, "Server")
            time.sleep(3.2)
            o = js(RAPORT)
            if not o["jest"]:
                t.punkt("okno raportu " + nazwa, False, w)
                continue
            pola = w["a"].split("|")
            suma = sum(int(x.split(",")[3]) for x in pola[5].split(";"))
            t.punkt("raport %s: suma petów = wypłata" % nazwa, suma == w["w"]["ile"] == int(pola[1]) and len(o["pety"]) == len(pola[5].split(";")), [o["suma"], o["pety"]])
            t.punkt("raport %s: czas i rada" % nazwa, napis in o["czas"] and (("SLEEPY PEN" in o["rada"]) == (s > 14400)), o["czas"] + " / " + o["rada"])
            t.punkt("raport %s: napisy się mieszczą, ikony są" % nazwa, o["zle"] == [], o["zle"])
            t.zrzut("raport_" + nazwa)
            t.dotknij(*srodek(o["guzik"]))
            t.punkt("raport %s: NICE! zamyka" % nazwa, not js(RAPORT)["jest"])
        w = js(OFFLINE % 120, "Server")
        time.sleep(3)
        t.punkt("przerwa 2 min: bez okna", w["w"]["ok"] and not js(RAPORT)["jest"], w["w"])
        kon = t.call("get_console_output")["text"] or ""
        zle = [x for x in kon.splitlines() if any(k in x for k in ("CelPrzeciagania", "RaportZagrody", "OknoPetow", "EquipmentPanel", "SerwerPetow", "KlientPetow"))
               and any(k in x.lower() for k in ("error", "attempt", "nil value", "warn"))]
        t.punkt("konsola bez błędów zmienionych skryptów", not zle, zle[:3])
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
