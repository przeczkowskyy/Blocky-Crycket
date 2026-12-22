#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba uwag Karola z gry (22.12.2026) w Play: JEWELRY bez elementów ENCHANT, sprzedaż zbroi kowala, „!” zakładki questów
i karczmarza, AUTO a zębatka, karta statystyki, otwieranie drzewka (czas klatek i ostrość ikon).

    python -B tools/studio/proba_uwag_karola.py <folder wyników poza repo> --studio <id> [--urzadzenie samsung_galaxy_a06]

Bez --urzadzenie: komputer (mysz). Świeży gracz bez prawdziwego zapisu, bez poradnika (jego sprawdza swiat/poradnik/testy).
Kod wyjścia 0 = wszystko OK. Wspólna część: dotyk_telefon.py.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dotyk_telefon import Telefon  # noqa: E402
from studio_mcp import StudioMCP  # noqa: E402


class Komputer(Telefon):
    """To samo bez symulatora telefonu (mysz)."""

    def __enter__(self):
        self.mcp = StudioMCP(timeout=180)
        self.s = self.mcp.__enter__()
        try:
            if "Current Studio Mode: Edit" not in self.call("get_studio_state")["text"]:
                raise SystemExit("Studio nie jest w trybie Edit — przerywam")
            self.gra = True
            self.call("start_stop_play", {"is_start": True})
            for _ in range(60):
                if "true" in self.lu('local p=game:GetService("Players").LocalPlayer return tostring(p~=nil and p.Character~=nil)'):
                    break
                time.sleep(1)
            time.sleep(6)
            for _ in range(12):
                self.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
                time.sleep(1.6)
                if "Custom" in self.lu("return workspace.CurrentCamera.CameraType.Name"):
                    break
        except BaseException:
            self.__exit__(*sys.exc_info())
            raise
        return self


PG = 'local pl=game:GetService("Players").LocalPlayer local pg=pl.PlayerGui local H=game:GetService("HttpService") '
WID = '''local function wid(o) while o and not o:IsA("LayerCollector") do if o:IsA("GuiObject") and not o.Visible then return false end o=o.Parent end return o~=nil and o.Enabled end
local function r(o) local a,s=o.AbsolutePosition,o.AbsoluteSize return {a.X,a.Y,s.X,s.Y} end '''

# serwer: broń z zaklęciem (kuźnia) i zbroje kowala z łupu (haczyk „lup” = ta sama droga co po walce)
RZECZY = '''local P=game:GetService("Players") local g=P:GetPlayers()[1] local H=game:GetService("HttpService") local w={}
local K=workspace:WaitForChild("Kuznia",30) local t0=os.clock() repeat task.wait() until K:GetAttribute("SerwerKuzniGotowy") or os.clock()-t0>20
local S=K.Sygnaly.SterowanieSerwera g:SetAttribute("Gold",5000)
S:Invoke("daj_skladniki",g,{kula_slime=4}) S:Invoke("daj_tokeny",g,"las",1)
local b=S:Invoke("wykuj_ziarno",g,7,"las","Weapon",{kula_slime=4}) w.bron=type(b)=="table" and b.przedmiot and b.przedmiot.uid
if w.bron then local z=S:Invoke("zaklnij_ziarno",g,5,w.bron) w.zaklecie=type(z)=="table" and z.ok w.zakPowod=type(z)=="table" and (z.powod or z.tekst) end
local KS=workspace.KowalProba.Sygnaly.SterowanieSerwera w.lup={}
for i=1,14 do local l=KS:Invoke("lup",g,"zwykly",(i*0.137)%1) if type(l)=="table" and l.lup then table.insert(w.lup,l.lup.id) end task.wait(.05) end
w.klasa=g:GetAttribute("Class") game:GetService("ReplicatedStorage").SklepRobuxZdarzenie:FireClient(g,"starter")
return H:JSONEncode(w)'''

EKWIPUNEK = PG + WID + '''local eq=pg.EquipmentPanel local o={}
for _,x in eq:GetDescendants() do if x:IsA("GuiButton") and wid(x) and (x.Name:match("^Slot_") or x.Name:match("^BagSlot") or x.Name:match("^Tab") or x.Name:match("^MultiSell")) then
local i=x:FindFirstChild("Icon") o[x.Name]={r=r(x),pelny=i~=nil and i:IsA("ImageLabel") and i.Image~="",x=x:FindFirstChild("SprzedazX")~=nil} end end
local s="" local m=eq.Panel:FindFirstChild("MultiSellSuma") for _,t in (m and m:GetDescendants() or {}) do if t:IsA("TextLabel") then s=t.Text end end
local inf={} for _,t in eq.Panel:GetChildren() do if t:IsA("TextLabel") and t.Visible then table.insert(inf,t.Text) end end
local k={} for _,x in eq.Panel.Stats:GetChildren() do if x.Name:match("^Card_") then k[x.Name]=r(x) end end
local t=pg.PodpowiedzPrzedmiotu.Tooltip
return H:JSONEncode({otwarte=eq.Enabled,sloty=o,suma=s,info=inf,staty=k,karta=t.Visible,rk=r(t),rybki=pl:GetAttribute("Gold")})'''

ENCHANTER = PG + WID + '''local g=pg.OknoEnchantera local w={napisy={},guziki={}}
for _,x in g:GetDescendants() do
if x:IsA("TextLabel") and wid(x) and x.Text~="" and x.TextTransparency<1 then table.insert(w.napisy,x.Text) end
if x:IsA("TextLabel") and (x.Text=="ENCHANT" or x.Text=="JEWELRY" or x.Text=="UPGRADE") then local b=x:FindFirstAncestorWhichIsA("GuiButton") if b and b.Name~="Enchant" and wid(b) then w.guziki[x.Text]=r(b) end end end
local l=g:FindFirstChild("Przedmioty",true) if l then for _,b in l:GetDescendants() do if b:IsA("GuiButton") and wid(b) then w.bron=r(b) break end end end
w.otwarte=g.Enabled return H:JSONEncode(w)'''

HUD = PG + WID + '''local hud=pg.HUD local tab=hud.QuestDrawer.Tab local z=tab:FindFirstChild("WykrzyknikZnak") local w={}
w.tab=r(tab) w.panel=r(hud.QuestDrawer.Panel) if z then w.znak=r(z) w.widac=wid(z) end
w.ekran={hud.AbsoluteSize.X,hud.AbsoluteSize.Y}
local b=pg:FindFirstChild("WykrzyknikQuestow") w.karczmarz=b~=nil and b.Enabled w.naWierzchu=b~=nil and b.AlwaysOnTop
return H:JSONEncode(w)'''

# czas klatek przy otwieraniu drzewka i grafiki, na które okno czekało
DRZEWKO = PG + '''local g=pg.SkillTree local maks,suma,n,ile=0,0,0,0 local wid,czas={},{} local t0=os.clock() local pokaz=nil
local c=game:GetService("RunService").RenderStepped:Connect(function(dt) maks=math.max(maks,dt) suma+=dt n+=1
for _,l in g:GetChildren() do if l.Name=="Podgrzewanie" then local id=l.Image if not wid[id] then wid[id]=true ile+=1 end if l.IsLoaded and not czas[id] then czas[id]=math.floor((os.clock()-t0)*1000) end end end
if not pokaz and g.Enabled then for _,h in g:GetChildren() do if h.Name=="Holder" and h.Visible then pokaz=os.clock()-t0 end end end end)
game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("Skills") task.wait(CZEKAJ) c:Disconnect() local wolne={} for id,ms in czas do if ms>60 then table.insert(wolne,id:match("%d+")..":"..ms) end end
return H:JSONEncode({maks=math.floor(maks*1000),srednia=math.floor(suma/n*1000*10)/10,pokaz=pokaz and math.floor(pokaz*1000),czekanie=g:GetAttribute("CzekanieMs"),braki=g:GetAttribute("BrakiGrafik"),otwarte=g.Enabled,rozgrzewane=ile,wolne=wolne,
preload=(function() local s=pl.PlayerScripts:FindFirstChild("PreloadUI",true) return s and {p=s:GetAttribute("Podgrzane"),k=s:GetAttribute("Kolejka"),pr=s:GetAttribute("Pracuje")} end)()})'''

AUTO = PG + WID + '''local a=pg:WaitForChild("AutoWalka",20) local z=pg.HUD:FindFirstChild("OptionsButton") a.Enabled=true task.wait(.3)
return H:JSONEncode({auto=r(a.Przycisk),napis=r(a.Przycisk.Napis),zebatka=r(z),widac=wid(z)})'''


def rozlaczne(a, b):
    return a[0] + a[2] <= b[0] or b[0] + b[2] <= a[0] or a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1]


def srodek(r):
    return r[0] + r[2] / 2, r[1] + r[3] / 2


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--studio", required=True)
    ap.add_argument("--urzadzenie")
    ap.add_argument("--klasa", choices=["Warrior", "Scout", "Mage"], help="klasa gracza w próbie (Bark Jacket z uwagi 11 = Scout)")
    ap.add_argument("--tylko", default="drzewko,jewelry,sprzedaz,staty,auto,questy")
    a = ap.parse_args()
    with (Telefon(a.folder, a.studio, a.urzadzenie) if a.urzadzenie else Komputer(a.folder, a.studio)) as t:
        def js(kod, dm="Client"):
            return json.loads(t.lu(kod, dm) or "{}")

        if a.klasa:
            t.lu('game:GetService("Players"):GetPlayers()[1]:SetAttribute("Class","%s") return "ok"' % a.klasa, "Server")
            time.sleep(2)
        t.lu(PG + 'for _,g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Name:match("Awans") then g.Enabled=false end end return "ok"')
        # drzewko jak najwcześniej po wejściu (uwaga 4), potem drugi raz
        if "drzewko" in a.tylko:
            for i in (1, 2):
                d = js(DRZEWKO.replace("CZEKAJ", "0.7"))
                for k in range(4):  # kolejne klatki tuż po otwarciu: czy ikony są od razu ostre
                    t.zrzut("drzewko_%d_klatka%d" % (i, k))
                time.sleep(3)
                t.zrzut("drzewko_%d_po_3s" % i)
                t.punkt("drzewko %d: otwarte, najdłuższa klatka ≤ 100 ms" % i, d.get("otwarte") and d.get("maks", 999) <= 100, d)
                t.otworz("Skills")

        if a.urzadzenie:
            t.zmierz(300, 20)  # przy zamkniętych oknach: dotyk obok okna zamyka je
        rz = js(RZECZY, "Server")
        t.punkt("broń z zaklęciem i zbroje z łupu", rz.get("zaklecie") and len(rz.get("lup") or []) > 5, rz)
        time.sleep(3)

        # uwaga 1: strona JEWELRY po ponownym otwarciu okna
        if "jewelry" in a.tylko:
            t.otworz("Enchanter")
            e = js(ENCHANTER)
            if e.get("bron"):
                t.dotknij(*srodek(e["bron"]))
            e = js(ENCHANTER)
            t.zrzut("enchant_z_zakleciem")
            t.punkt("ENCHANT pokazuje zaklęcie broni", any("TIER" in n or n in ("CURRENT SPELL", "RARE", "COMMON", "Common") for n in e["napisy"]), e["napisy"])
            t.dotknij(*srodek(e["guziki"]["JEWELRY"]), czekaj=2)
            t.otworz("Enchanter")
            t.otworz("Enchanter")
            e = js(ENCHANTER)
            t.zrzut("jewelry")
            obce = [n for n in e["napisy"] if "TIER" in n or "new spell" in n or "PUT A WEAPON" in n or "SPELL" in n]
            t.punkt("JEWELRY bez elementów ENCHANT", e["otwarte"] and "CHANCES" in e["napisy"] and not obce, obce)
            t.dotknij(*srodek(e["guziki"]["ENCHANT"]), czekaj=1.5)
            e = js(ENCHANTER)
            t.punkt("powrót na ENCHANT: bez „PUT A WEAPON HERE” na broni", "PUT A WEAPON HERE" not in e["napisy"])
            t.zrzut("enchant_powrot")
            t.otworz("Enchanter")

        # uwaga 11: zbroja kowala do sprzedania
        if "sprzedaz" in a.tylko:
            t.otworz("Equipment")
            s = js(EKWIPUNEK)
            if not s["otwarte"]:
                t.otworz("Equipment")
                s = js(EKWIPUNEK)
            for n in ("Slot_Helmet", "Slot_Chest", "Slot_Gloves", "Slot_Boots"):  # zbroja z łupu sama się założyła: do plecaka
                if n in s["sloty"] and s["sloty"][n]["pelny"]:
                    t.dwa_razy(*srodek(s["sloty"][n]["r"]))
            zak = [n for n in s["sloty"] if n.startswith("Tab")]
            print("     zakładki:", zak)
            t.dotknij(*srodek(s["sloty"][next((n for n in zak if "Armor" in n or "Armour" in n), zak[1])]["r"]))
            t.zrzut("eq_plecak")
            t.dotknij(*srodek(s["sloty"]["MultiSell"]["r"]))
            s = js(EKWIPUNEK)
            torba = sorted(n for n, x in s["sloty"].items() if n.startswith("BagSlot") and x["pelny"])
            for n in torba:
                t.dotknij(*srodek(s["sloty"][n]["r"]), czekaj=0.25)
            s2 = js(EKWIPUNEK)
            zazn = [n for n in torba if s2["sloty"][n]["x"]]
            t.zrzut("eq_multisell")
            t.punkt("każdy przedmiot z plecaka da się zaznaczyć", torba and len(zazn) == len(torba), "%d z %d, suma %s, %s" % (len(zazn), len(torba), s2["suma"], s2["info"]))
            if zazn:
                for _ in range(2):  # drugi raz = CONFIRM
                    t.dotknij(*srodek(s2["sloty"]["MultiSell"]["r"]), czekaj=2.5)
                time.sleep(2.5)
                s3 = js(EKWIPUNEK)
                zostalo = [n for n, x in s3["sloty"].items() if n.startswith("BagSlot") and x["pelny"]]
                t.punkt("sprzedaż: plecak pusty, Rybki rosną", not zostalo and s3["rybki"] > s2["rybki"], "%s → %s, zostało %s" % (s2["rybki"], s3["rybki"], zostalo))
                t.punkt("sprzedaż: wypłata równa sumie na przycisku", s2["suma"] == "+%d" % (s3["rybki"] - s2["rybki"]), "%s, przyszło %d" % (s2["suma"], s3["rybki"] - s2["rybki"]))
                t.zrzut("eq_po_sprzedazy")

        # uwaga 12: karta statystyki
        if "staty" in a.tylko:
            if "sprzedaz" not in a.tylko:
                t.otworz("Equipment")
            t.lu(PG + 'pl:SetAttribute("Level",20) return "ok"', "Client")
            for n in ("Card_Dexterity", "Card_Intelligence"):
                p = srodek(js(EKWIPUNEK)["staty"][n])
                if a.urzadzenie:
                    t.dotknij(*p)
                else:
                    t.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": p[0], "y": p[1]}]})
                    time.sleep(1)
                s = js(EKWIPUNEK)
                zn = t.lu(PG + 'local z=0 for _,x in pg.PodpowiedzPrzedmiotu.Tooltip:GetDescendants() do if x:IsA("TextLabel") and x.Visible and x.Text:find("<",1,true) and not x.RichText then z+=1 end end return tostring(z)')
                t.punkt("karta %s widoczna, bez surowych znaczników" % n, s["karta"] and zn == "0", zn)
                t.zrzut("karta_" + n)
                if a.urzadzenie:
                    t.dotknij(*srodek(s["rk"]))
            t.otworz("Equipment")

        # uwaga 6: AUTO (w krainie) obok zębatki opcji, nie na niej
        if "auto" in a.tylko:
            w = js(AUTO)
            t.zrzut("auto_zebatka")
            t.punkt("AUTO nie nachodzi na zębatkę opcji", w["widac"] and rozlaczne(w["auto"], w["zebatka"]) and rozlaczne(w["napis"], w["zebatka"]), w)

        # uwagi 13 i 14: znak na zakładce (szuflada otwarta i zamknięta) i nad karczmarzem
        if "questy" in a.tylko:
            print("     reguła questów: Wykrzyknik_Questy =", t.lu(PG + 'return tostring(pl:GetAttribute("Wykrzyknik_Questy"))'))
            t.lu(PG + 'pl:SetAttribute("Wykrzyknik_Questy",true) return "ok"')
            for otw in ("zamknij", "otworz"):
                t.lu('game:GetService("ReplicatedStorage").QuestyPanel:Invoke("%s") return "ok"' % otw)
                time.sleep(2.4)
                h = js(HUD)
                zn, pn = h.get("znak"), h["panel"]
                ok = bool(zn and h["widac"]) and zn[0] + zn[2] <= pn[0] + 1 and zn[0] + zn[2] <= h["ekran"][0] + 1
                t.punkt("„!” zakładki questów cały widoczny (%s)" % otw, ok, {"znak": zn, "panel": pn})
                t.zrzut("questy_" + otw)
            t.punkt("„!” nad karczmarzem włączony i nie do zasłonięcia lampą", h["karczmarz"] and h["naWierzchu"], h.get("naWierzchu"))
            t.lu('local c=game:GetService("Players"):GetPlayers()[1].Character c:PivotTo(CFrame.lookAt(Vector3.new(965,4,-690),Vector3.new(957,4,-738))) return "ok"', "Server")
            t.lu('task.wait(1) local k=workspace.CurrentCamera k.CameraType=Enum.CameraType.Scriptable k.CFrame=CFrame.lookAt(Vector3.new(970,11,-668),Vector3.new(957,6,-738)) return "ok"')
            time.sleep(1.5)
            t.zrzut("karczmarz_znak")
        kons = [x for x in (t.call("get_console_output")["text"] or "").splitlines() if any(n in x for n in ("OknoEnchantera", "SprzedazEQ", "EkwipunekStan", "Wykrzykniki", "EquipmentPanel")) and "rror" in x]
        t.punkt("konsola bez błędów tych okien", not kons, kons[:3])
        return t.kod()


if __name__ == "__main__":
    sys.exit(main())
