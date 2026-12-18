#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba Play kuźni Pustyni (Karol 17.12.2026, zadanie: kuźnia Pustyni — D-299): jedna sesja, znacznik próby
(SesjaPlay → tools/zapis_prob.py: prawdziwy zapis gracza nietknięty).

    python -B swiat/kuznia/testy/proba_play_pustynia.py [--studio <id>] [--bez-zrzutow]

  P01 start: serwer kuźni gotowy, zgodność logiki, podłączone walki (z PustyniaPasGra)
  P02 łup Pustyni: WynikWalki PustyniaPasGra (Scarab Roller, Hourglass Guardian) → Scarab Shell, Hourglass Sand
  P03 okno: "stan" ma 5 składników Pustyni (pozycje 1–5, ikony), "szanse" z Hourglass Sand → kraina pustynia, przedmiot
      zapasu (Common nie trafia w legendę ani Unique)
  P04 wykucie z okna (remote "wykuj", Pustynia, hełm): egzemplarz krainy pustynia, Rybki i składniki zabrane
  P05 legenda: ziarno wybrane symulacją L.wykonaj na stanie gracza → haczyk wykuj_ziarno → legenda Pustyni
  P06 założenie legendy: "zaloz" → na kocie siatki wzoru z ReplicatedStorage/ZbrojeKota
  P07 EQ: okno ekwipunku otwarte, ikona legendy (Shared.IkonyPrzedmiotow) w oknie; zrzuty
  P05b epik (Karol 18.12, zadanie: epiki Pustyni): ziarno z epikiem Pustyni (rzadkość epic, id pustynia_epik_*) →
      wykuj_ziarno; P06b: jego założenie → siatki wzoru na kocie, zrzut 03_epik_na_kocie
  P05c rzadki (Karol 18.12, zadanie: rzadkie Pustyni): ziarno z rzadkim Lv 35 Pustyni (rzadkość rare, id pustynia_rzadki_*) →
      wykuj_ziarno; P06c: jego założenie → siatki wzoru na kocie, zrzut 04_rzadki_na_kocie
  P08 konsola bez błędów kuźni, stanu, strojów
Wynik: testy/wynik_play_pustynia.json (bez nazwy konta), zrzuty: testy/klatki_pustynia/*.jpg.
"""
import argparse
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TESTY = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TESTY)))
sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2", "testy"))
sys.path.insert(0, TESTY)
from sesja_play import SesjaPlay  # noqa: E402
import proba_play as PP  # noqa: E402

KLATKI = os.path.join(TESTY, "klatki_pustynia")
SRV, KL = PP.SRV, PP.KL
KODY = {
    "lup": SRV + '''
local P = workspace:FindFirstChild("PustyniaPasGra")
if not P then return js({ brak = true }) end
local function ile() local d = SK:Invoke("stan", g).dane.skladniki return { s = d.skorupka_skarabeusza or 0, p = d.piasek_klepsydry or 0 } end
local przed = ile()
P.Sygnaly.WynikWalki:Fire(g, { id = "proba-pustyni", strefa = "proba", gatunek = "skarabeusz_kulacz", straznik = false, wynik = "wygrana", poziom = 45, koniec = 0 })
P.Sygnaly.WynikWalki:Fire(g, { id = "proba-pustyni2", strefa = "proba", gatunek = "straznik_klepsydry", straznik = true, wynik = "wygrana", poziom = 65, koniec = 0 })
task.wait(0.8)
return js({ przed = przed, po = ile(), walki = workspace.Kuznia:GetAttribute("PodlaczoneWalki") })''',
    "przygotuj": SRV + '''
SG.SterowanieSerwera:Invoke("przyznaj", g, { zloto = 30000, doswiadczenie = 1000000 })
local a = SK:Invoke("daj_skladniki", g, { piasek_klepsydry = 60, skorupka_skarabeusza = 20 })
local E = workspace.KowalProba.Kuznia.E
g.Character:PivotTo(CFrame.new(E.Position + Vector3.new(0, 3, 5)))
task.wait(0.5)
return js({ poziom = g:GetAttribute("Level"), rybki = g:GetAttribute("Gold"), skladniki = a.skladniki })''',
    "okno": KL + '''
local s = w("stan")
local RS = game:GetService("ReplicatedStorage")
local KD, IK = require(RS.Shared.KuzniaDane), require(RS.Shared.SkillTreeIcons)
local pus = {}
for _, k in s.skladniki or {} do
	if k.kraina == "pustynia" then
		local d = KD.SkladnikPoId[k.id]
		table.insert(pus, { id = k.id, pozycja = k.pozycja, ikona = d and IK[d.ikona] or nil, ile = k.ile, nazwa = k.nazwa })
	end
end
local a = w("szanse", nil, { piasek_klepsydry = 4 }, "Helmet")
return js({ pustynia = pus, podglad = a.podglad, kraina = a.kraina, ok = a.ok, klasa = s.klasa })''',
    "wykuj": KL + '''
local przed = w("stan")
local r = w("wykuj", "pustynia", "Helmet", { piasek_klepsydry = 4 })
local po = w("stan")
local function sk(s) for _, k in s.skladniki or {} do if k.id == "piasek_klepsydry" then return k.ile end end return 0 end
return js({ ok = r.ok, powod = r.powod, przedmiot = r.przedmiot and { id = r.przedmiot.id, kraina = r.przedmiot.kraina,
	rzadkosc = r.przedmiot.rzadkosc, poziom = r.przedmiot.poziom }, rybki = { przed.rybki, po.rybki }, piasek = { sk(przed), sk(po) } })''',
    "legenda": SRV + '''
local M = workspace.Kuznia.Moduly
local L, D = require(M.LogikaKuzni), require(M.DaneKuzni)
local st = SK:Invoke("stan", g)
local wsad = { piasek_klepsydry = 4 }
local klasa = st.klasa or g:GetAttribute("Class")
klasa = (D.klasyGracza and D.klasyGracza[klasa]) or klasa
local ok, pl = L.plan(D, st.dane, klasa, "pustynia", "Helmet", wsad, {}, g:GetAttribute("Level") or 1)
if not ok then return js({ plan = pl, klasa = klasa }) end
local ziarno
for s = 1, 5000 do
	local r = Random.new(s)
	local losy = {}
	for i = 1, 6 + 2 * #D.statystyki do losy[i] = r:NextNumber() end
	local _n, e = L.wykonaj(D, st.dane, pl, wsad, losy, 0)
	if e and e.rzadkosc == "legendary" and string.find(e.id, "^pustynia_legenda") then ziarno = s break end
end
if not ziarno then return js({ ziarno = false, klasa = klasa }) end
local w = SK:Invoke("wykuj_ziarno", g, ziarno, "pustynia", "Helmet", wsad)
return js({ ziarno = ziarno, klasa = klasa, ok = w.ok, powod = w.powod, przedmiot = w.przedmiot and { id = w.przedmiot.id, uid = w.przedmiot.uid,
	kraina = w.przedmiot.kraina, rzadkosc = w.przedmiot.rzadkosc } })''',
    "zaloz": KL + '''
local s = w("stan")
local uid
for _, e in s.egzemplarze or {} do if string.find(e.id or "", "^pustynia_legenda") then uid = e.uid end end
local r = w("zaloz", uid)
-- StrojeKotaSiatki.zaloz: folder StrojKota w modelu kota (świat albo postać), w nim Model <id> z siatkami MeshPart
local siatki, wzory = {}, {}
for _ = 1, 16 do
	task.wait(0.5)
	for _, d in workspace:GetDescendants() do
		if d:IsA("Model") and d.Parent and d.Parent.Name == "StrojKota" and string.find(d.Name, "^pustynia_legenda") then
			table.insert(wzory, d.Parent.Parent.Name .. "/" .. d.Name)
			for _, c in d:GetDescendants() do if c:IsA("BasePart") then table.insert(siatki, c.Name) end end
		end
	end
	if #wzory > 0 then break end
end
return js({ uid = uid, ok = r.ok, powod = r.powod, siatki = siatki, wzory = wzory })''',
    "eq": '''
local HS = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local Ik = require(RS.Shared.IkonyPrzedmiotow)
RS.HUDButtonPressed:Fire("Equipment")
task.wait(1.5)
-- OTHERS: składniki z serwera kuźni (KuzniaSerwer.stan) — przedmioty wykute haczykiem trafiają do EQ dopiero po ponownym
-- wejściu (okno kuźni dodaje je samo), więc legendę sprawdza P06 (na kocie), a EQ — ikony składników Pustyni
RS.EquipmentPanelAction:Fire("Tab", "TabOthers")
task.wait(2)
local KD, SI = require(RS.Shared.KuzniaDane), require(RS.Shared.SkillTreeIcons)
local gui = game:GetService("Players").LocalPlayer.PlayerGui
local szukane = {}
for k, v in Ik do if string.find(k, "^pustynia_legenda") or k == "tarcza_zegar_sloneczny" then szukane[string.match(v, "%d+") or v] = k end end
for _, s in KD.Skladniki do if s.kraina == "pustynia" and SI[s.ikona] then szukane[string.match(SI[s.ikona], "%d+")] = s.id end end
local ikony, probka = {}, {}
for _, d in gui:GetDescendants() do
	if (d:IsA("ImageLabel") or d:IsA("ImageButton")) and d.Image ~= "" then
		local n = string.match(d.Image, "%d+")
		if n and szukane[n] then table.insert(ikony, szukane[n] .. ":" .. d:GetFullName():sub(-70)) end
		if string.find(d:GetFullName(), "Slot_Helmet") then table.insert(probka, d.Name .. "=" .. d.Image) end
	end
end
return HS:JSONEncode({ otwarte = gui:FindFirstChild("EquipmentPanel") and gui.EquipmentPanel.Enabled, ikony = ikony, slotHelm = probka,
	ikonaLegendy = Ik.pustynia_legenda_klepsydra_helm })''',
    "kamera": '''
local ch = game:GetService("Players").LocalPlayer.Character
local h = ch.Head.Position
local cf = ch.HumanoidRootPart.CFrame
local k = h + cf.LookVector * 5.5 + cf.RightVector * 1.5 + Vector3.new(0, 0.6, 0)
return string.format("%f,%f,%f,%f,%f,%f", k.X, k.Y, k.Z, h.X, h.Y - 0.6, h.Z)''',
}

# Karol 18.12 (zadanie: epiki Pustyni): epik Lv 38 z tej samej drabiny co legenda (rzut rzadkości epic w puli Pustyni)
KODY["epik"] = KODY["legenda"].replace('e.rzadkosc == "legendary" and string.find(e.id, "^pustynia_legenda")',
                                       'e.rzadkosc == "epic" and string.find(e.id, "^pustynia_epik")')
KODY["zaloz_epik"] = KODY["zaloz"].replace("^pustynia_legenda", "^pustynia_epik")
# Karol 18.12 (zadanie: rzadkie Pustyni): rzadki Lv 35 — rzut rzadkości rare w puli Pustyni (własne rzadkie, nie z Dżungli)
KODY["rzadki"] = KODY["legenda"].replace('e.rzadkosc == "legendary" and string.find(e.id, "^pustynia_legenda")',
                                         'e.rzadkosc == "rare" and string.find(e.id, "^pustynia_rzadki")')
KODY["zaloz_rzadki"] = KODY["zaloz"].replace("^pustynia_legenda", "^pustynia_rzadki")


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--bez-zrzutow", action="store_true")
    a = ap.parse_args()
    wyniki, oceny = {}, []
    os.makedirs(KLATKI, exist_ok=True)

    def ocen(nazwa, warunek, opis=""):
        oceny.append((nazwa, bool(warunek), opis))
        print("  %s %s %s" % ("TAK" if warunek else "NIE", nazwa, str(opis)[:400]))

    with SesjaPlay(a.studio) as S:
        def luau(nazwa, dm):
            t = S.luau(KODY.get(nazwa) or PP.KODY[nazwa], dm, timeout=240).strip()
            try:
                v = json.loads(t[t.index("{"):]) if "{" in t else t
            except ValueError:
                v = {"blad": t[:1500]}
            wyniki[nazwa] = v
            return v
        try:
            c = luau("czekaj", "Server")
            ocen("P01 start", c.get("ok") and str(c.get("zgodnosc", "")).startswith("ok"), json.dumps(
                {k: c.get(k) for k in ("zgodnosc", "walki", "klasa", "poziom")}, ensure_ascii=False))
            lp = luau("lup", "Server")
            pr, po = lp.get("przed") or {}, lp.get("po") or {}
            ocen("P02 łup Pustyni", (po.get("s", 0) > pr.get("s", 0)) and (po.get("p", 0) > pr.get("p", 0)),
                 json.dumps(lp, ensure_ascii=False))
            luau("przygotuj", "Server")
            ok_ = luau("okno", "Client")
            pg = ok_.get("podglad") or {}
            # "stan" pokazuje tylko składniki, które gracz ma (tu: Scarab Shell i Hourglass Sand); podgląd przy Common
            # z Hourglass Sand celuje w zapas szczebli (przedmiot Dżungli), nie w legendę ani Unique
            ps = {x.get("id"): x for x in ok_.get("pustynia") or []}
            ocen("P03 okno", len(ps) >= 2 and all(x.get("ikona") for x in ps.values())
                 and (ps.get("piasek_klepsydry") or {}).get("pozycja") == 5
                 and (ps.get("skorupka_skarabeusza") or {}).get("pozycja") == 1 and pg.get("id")
                 and not str(pg.get("id", "")).startswith(("pustynia_legenda", "unique")),
                 json.dumps({"pustynia": ok_.get("pustynia"), "podglad": pg}, ensure_ascii=False))
            wk = luau("wykuj", "Client")
            ocen("P04 wykucie z okna", wk.get("ok") and (wk.get("przedmiot") or {}).get("kraina") == "pustynia"
                 and (wk.get("piasek") or [0, 0])[1] == (wk.get("piasek") or [0, 0])[0] - 4, json.dumps(wk, ensure_ascii=False))
            lg = luau("legenda", "Server")
            ocen("P05 legenda Pustyni", lg.get("ok") and str((lg.get("przedmiot") or {}).get("id", "")).startswith("pustynia_legenda")
                 and (lg.get("przedmiot") or {}).get("rzadkosc") == "legendary", json.dumps(lg, ensure_ascii=False))
            zl = luau("zaloz", "Client")
            ocen("P06 legenda na kocie", zl.get("ok") and (zl.get("siatki") or zl.get("wzory")), json.dumps(zl, ensure_ascii=False))
            if not a.bez_zrzutow:
                k = [float(x) for x in S.luau(KODY["kamera"], "Client").strip().split(",")]
                try:
                    S.zrzut(k[:3], k[3:]).save(os.path.join(KLATKI, "01_legenda_na_kocie.jpg"), quality=88)
                except Exception as e:  # noqa: BLE001
                    print("  zrzut 1:", e)
            ep = luau("epik", "Server")
            ocen("P05b epik Pustyni", ep.get("ok") and str((ep.get("przedmiot") or {}).get("id", "")).startswith("pustynia_epik")
                 and (ep.get("przedmiot") or {}).get("rzadkosc") == "epic", json.dumps(ep, ensure_ascii=False))
            ze = luau("zaloz_epik", "Client")
            ocen("P06b epik na kocie", ze.get("ok") and (ze.get("siatki") or ze.get("wzory")), json.dumps(ze, ensure_ascii=False))
            if not a.bez_zrzutow:
                k = [float(x) for x in S.luau(KODY["kamera"], "Client").strip().split(",")]
                try:
                    S.zrzut(k[:3], k[3:]).save(os.path.join(KLATKI, "03_epik_na_kocie.jpg"), quality=88)
                except Exception as e:  # noqa: BLE001
                    print("  zrzut 3:", e)
            rz = luau("rzadki", "Server")
            ocen("P05c rzadki Pustyni", rz.get("ok") and str((rz.get("przedmiot") or {}).get("id", "")).startswith("pustynia_rzadki")
                 and (rz.get("przedmiot") or {}).get("rzadkosc") == "rare", json.dumps(rz, ensure_ascii=False))
            zr = luau("zaloz_rzadki", "Client")
            ocen("P06c rzadki na kocie", zr.get("ok") and (zr.get("siatki") or zr.get("wzory")), json.dumps(zr, ensure_ascii=False))
            if not a.bez_zrzutow:
                k = [float(x) for x in S.luau(KODY["kamera"], "Client").strip().split(",")]
                try:
                    S.zrzut(k[:3], k[3:]).save(os.path.join(KLATKI, "04_rzadki_na_kocie.jpg"), quality=88)
                except Exception as e:  # noqa: BLE001
                    print("  zrzut 4:", e)
            eq = luau("eq", "Client")
            ocen("P07 EQ i ikony", eq.get("otwarte") and any(str(x).startswith(("piasek_klepsydry", "skorupka_skarabeusza"))
                                                             for x in eq.get("ikony") or []) and eq.get("ikonaLegendy"),
                 json.dumps(eq, ensure_ascii=False))
            if not a.bez_zrzutow:
                time.sleep(1)
                try:
                    S.zrzut().save(os.path.join(KLATKI, "02_eq_skladniki_pustyni.jpg"), quality=88)
                except Exception as e:  # noqa: BLE001
                    print("  zrzut 2:", e)
        finally:
            kon = S.konsola()
        zle = [l for l in kon.splitlines() if re.search(r"(Kuznia|StanGracza|Stroje|Ekwipunek|Equipment|Pustyni)", l)
               and re.search(r"(?i)(error|stack|attempt to|błąd|odrzuc)", l)]
        ocen("P08 konsola", not zle, "\n    ".join(zle[:12]))
        wyniki["konsola_bledy"] = [l for l in kon.splitlines() if re.search(r"(?i)(error|attempt to)", l)][-30:]
    wyniki["oceny"] = oceny
    tekst = json.dumps(wyniki, ensure_ascii=False, indent=1)
    nazwa = (wyniki.get("czekaj") or {}).get("gracz") if isinstance(wyniki.get("czekaj"), dict) else None
    if nazwa:  # bez nazw kont w repozytorium
        tekst = tekst.replace(nazwa, "gracz")
    tekst = re.sub(r"Players\.[A-Za-z0-9_]+", "Players.<gracz>", tekst)
    with open(os.path.join(TESTY, "wynik_play_pustynia.json"), "w", encoding="utf-8") as f:
        f.write(tekst)
    ok = all(o[1] for o in oceny)
    print("WYNIK: %s (%d/%d)" % ("OK" if ok else "BŁĘDY", sum(o[1] for o in oceny), len(oceny)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
