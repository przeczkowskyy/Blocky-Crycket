#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: zbroje Wojownika na kocie w świecie i poprawione kocie nakrycia głowy (D-207 etap 3–4), 2.12.2026.

    python -B swiat/stroje_proba/testy/proba_wojownika_play.py [--studio <id>] [--wyj <folder>] [--rasy Human,Elf]

Play przez SesjaPlay (tools/studio_mcp.py → znacznik próby ZapisProbaDo: prawdziwy zapis gracza nietknięty; Play
zawsze zatrzymany w finally). Cudzy Play: czekamy co 2 min, najwyżej 12 min, i nie zatrzymujemy.
  P0  gotowość: klient kotów, moduł StrojeProba/Moduly/StrojeKotaWojownika u klienta, kowal, widok (kl./s)
  W1…  gracz-Wojownik (rasy z --rasy): kowal „daj” pięciu części zestawu (haczyk SterowanieSerwera), potem założenie
       przez Sygnaly/Sklep „zaloz” (jak gracz u kowala) → atrybut StrojProba_wojownik → klient kotów ubiera kota:
       w modelu kota folder StrojKota z pięcioma przedmiotami zestawu; każda bryła przyspawana do kości kota, położenie
       względem kości = dane modułu (odchyłka), osłony uszu z uszu rasy, uszy i włosy pod hełmem schowane, ciało
       kości „zakrywa” schowane
  N1…  nakrycia głowy (atrybut StrojKotaProba jak przymiarka w Studio): Zwiadowca — kaptur Tropiciela i opaska
       z łopianu z poprawek (liczba brył = poprawka, nie StrojeKota), Mag — turban z dodatkowo schowanymi włosami
  K1  konsola bez błędów naszych skryptów
Wynik: <wyj>/wynik.json. Kod 0 = wszystko OK, 1 = błąd, 2 = brak warunków.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2", "testy"))
sys.path.insert(0, REPO)
from sesja_play import SesjaPlay, log, StudioMCP, wybierz_studio  # noqa: E402

ZESTAWY = ("podworkowy", "targowy", "kuchenny", "mleczarz", "giermek")
RZECZY = ("helm", "zbroja", "pas", "rekawice", "buty")
GRACZ = 'local g = game:GetService("Players"):GetPlayers()[1] local H = game:GetService("HttpService") '

# sonda klienta: kot gracza w świecie i jego strój (porównanie z danymi modułu, który kot czyta)
SONDA = r'''
local H = game:GetService("HttpService")
local P = game:GetService("Players").LocalPlayer
local ids = H:JSONDecode(__IDS__)
local t0 = os.clock()
local kot, f
repeat
	local l = workspace:FindFirstChild("KotyRasSwiatLokalne")
	kot = l and l:FindFirstChild(P.Name)
	f = kot and kot:FindFirstChild("StrojKota")
	local ok = f ~= nil
	if ok then for _, id in ids do if not f:FindFirstChild(id) then ok = false end end end
	if ok then break end
	task.wait(0.25)
until os.clock() - t0 > 12
local w = { kot = kot ~= nil, rasa = P:GetAttribute("Race"), klasa = P:GetAttribute("Class"), przedmioty = {} }
if not (kot and f) then return H:JSONEncode(w) end
local mod = workspace.StrojeProba.Moduly.StrojeKotaWojownika
local W = require(mod)
local SK = require(game:GetService("ReplicatedStorage").Shared.StrojeKota)
local function kosc(n) local k = kot:FindFirstChild(n, true) return k and k:IsA("BasePart") and k or nil end
local function przypiete(k)
	local t = {}
	for _, d in kot:GetDescendants() do
		if d:IsA("WeldConstraint") and d.Part0 == k and d.Part1 and not d.Part1:IsDescendantOf(f) then table.insert(t, d.Part1) end
	end
	return t
end
local maxOdch, zle = 0, {}
for _, id in ids do
	local m = f:FindFirstChild(id)
	local def = W.przedmioty[id] or W.poprawki[id] or SK.przedmioty[id]
	local zrodlo = if W.przedmioty[id] then "wojownik" elseif W.poprawki[id] then "poprawka" else "StrojeKota"
	local e = { jest = m ~= nil, zrodlo = zrodlo, bryl = 0, oslon = 0, spec = 0, naKosci = 0 }
	if m and def then
		local oczek = 0
		for _, s in def.czesci do oczek += if string.sub(s.kosc, 1, 2) == "P:" then 2 else 1 end
		e.spec = oczek
		for _, p in m:GetChildren() do
			if p:IsA("BasePart") then
				local wc = p:FindFirstChildOfClass("WeldConstraint")
				local k0 = wc and wc.Part0
				if k0 and k0:IsDescendantOf(kot) and not k0:IsDescendantOf(f) then e.naKosci += 1 end
				if string.sub(p.Name, 1, 7) == "oslona_" then
					e.oslon += 1
				else
					e.bryl += 1
					local nr = tonumber(string.match(p.Name, "_(%d+)L?$"))
					local s = nr and def.czesci[nr]
					local lewa = string.sub(p.Name, -1) == "L"
					if s and k0 then
						local zn = if lewa then -1 else 1
						local oczPoz = Vector3.new(s.poz[1] * zn, s.poz[2], s.poz[3])
						local rel = k0.CFrame:PointToObjectSpace(p.Position)
						local o = (rel - oczPoz).Magnitude
						maxOdch = math.max(maxOdch, o)
						if o > 0.02 then table.insert(zle, p.Name) end
					end
				end
			end
		end
		-- chowane: uszy pod osłonami, włosy pod nakryciem, ciało kości „zakrywa”
		if def.uszy then
			local widac = 0
			for _, n in { "LeftEar", "RightEar" } do
				local k = kosc(n)
				if k then for _, p in przypiete(k) do if p.Transparency < 0.9 then widac += 1 end end end
			end
			e.uszyWidac = widac
		end
		if def.zakrywa then
			local widac = 0
			for _, n in def.zakrywa do
				local k = kosc(n)
				if k then for _, p in przypiete(k) do if p.Transparency < 0.9 then widac += 1 end end end
			end
			e.zakryteWidac = widac
		end
		local wz = table.clone(def.ukrywa or {})
		if W.ukrywaDodatkowo[id] then for _, x in W.ukrywaDodatkowo[id] do table.insert(wz, x) end end
		if #wz > 0 then
			local widac = 0
			local k = kosc("Head")
			if k then
				for _, p in przypiete(k) do
					for _, x in wz do if string.find(p.Name, x) and p.Transparency < 0.9 then widac += 1 end end
				end
			end
			e.wlosyWidac = widac
		end
	end
	w.przedmioty[id] = e
end
w.maxOdch, w.zle = maxOdch, zle
return H:JSONEncode(w)
'''


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--wyj", default=os.path.join(TU, "..", "klatki", "proba_wojownika"))
    ap.add_argument("--rasy", default="Human,Elf")
    a = ap.parse_args()
    os.makedirs(a.wyj, exist_ok=True)
    wynik = {"czas": time.strftime("%Y-%m-%d %H:%M:%S"), "punkty": {}}
    sciezka = os.path.join(a.wyj, "wynik.json")

    def zapisz():
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)

    def punkt(kod, ok, opis, dane=None):
        wynik["punkty"][kod] = {"ok": ok, "opis": opis, "dane": dane}
        zapisz()
        log("%-4s %s  %s" % (kod, {True: "OK", False: "BŁĄD", None: "?"}[ok], opis))

    with StudioMCP(timeout=60) as s:
        sid = wybierz_studio(s, a.studio)
        for i in range(7):
            if "Current Studio Mode: Edit" in s.call("get_studio_state", {"studio_id": sid})["text"]:
                break
            log("Studio nie w Edit (ktoś gra?) — czekam 2 min (%d/6)" % (i + 1))
            if i == 6:
                wynik["przerwane"] = "Studio nie wróciło do Edit w 12 min"
                zapisz()
                return 2
            time.sleep(120)

    def ocen(w, ids, klasa_ok=True):
        bledy = []
        if not w.get("kot"):
            return ["brak kota gracza"]
        for i in ids:
            e = w["przedmioty"].get(i) or {}
            if not e.get("jest"):
                bledy.append("%s: brak na kocie" % i)
                continue
            if e["bryl"] != e["spec"]:
                bledy.append("%s: brył %d, w danych %d" % (i, e["bryl"], e["spec"]))
            if e["naKosci"] != e["bryl"] + e["oslon"]:
                bledy.append("%s: nie wszystko na kościach (%d z %d)" % (i, e["naKosci"], e["bryl"] + e["oslon"]))
            for pole in ("uszyWidac", "zakryteWidac", "wlosyWidac"):
                if e.get(pole):
                    bledy.append("%s: %s = %d" % (i, pole, e[pole]))
        if w.get("maxOdch", 1) > 0.02:
            bledy.append("odchyłka od danych %.3f (%s)" % (w["maxOdch"], w.get("zle", [])[:4]))
        return bledy

    with SesjaPlay(a.studio, timeout=240) as sp:
        js = lambda kod, dm="Client", t=120: json.loads(sp.luau(kod, dm, timeout=t))  # noqa: E731
        fps = sp.luau('local n = 0 local c = game:GetService("RunService").RenderStepped:Connect(function() n += 1 end) '
                      'task.wait(2) c:Disconnect() return tostring(n / 2)')
        p0 = js('local H = game:GetService("HttpService") local sp = workspace:FindFirstChild("StrojeProba") '
                'local m = sp and sp:FindFirstChild("Moduly") and sp.Moduly:FindFirstChild("StrojeKotaWojownika") '
                'local ok, W = pcall(function() return require(m) end) local n = 0 '
                'if ok and W.przedmioty then for _ in W.przedmioty do n += 1 end end '
                'return H:JSONEncode({ modul = m ~= nil, przedmiotow = n, koty = game:GetService("ReplicatedStorage"):FindFirstChild("KotyRasSwiat") ~= nil, '
                'kowal = workspace:FindFirstChild("KowalProba") ~= nil })')
        p0["fps"] = fps
        punkt("P0", bool(p0.get("modul") and p0.get("przedmiotow") == 25 and p0.get("koty") and p0.get("kowal")),
              "gotowość: %s" % p0, p0)
        if float(fps) < 1.0:
            punkt("P0b", None, "widok nie rysuje klatek (%s kl./s) — kot w świecie powstaje w pętli rysowania" % fps)
        nr = 0
        for rasa in a.rasy.split(","):
            sp.luau(GRACZ + 'g:SetAttribute("StrojKotaProba", nil) g:SetAttribute("Class", "Warrior") '
                    'g:SetAttribute("Race", "%s") return "ok"' % rasa, "Server")
            time.sleep(1.0)
            for z in ZESTAWY:
                nr += 1
                kod = "W%d" % nr
                ids = ["kot_rycerz_%s_%s" % (z, r) for r in RZECZY]
                odp = []
                for i in ids:
                    d = sp.luau(GRACZ + 'local k = workspace.KowalProba.Sygnaly return H:JSONEncode({ '
                                'd = k.SterowanieSerwera:Invoke("daj", g, "%s") })' % i, "Server")
                    time.sleep(0.25)
                    zz = js(GRACZ + 'local r = workspace.KowalProba.Sygnaly.Sklep:Invoke("zaloz", g, "%s") '
                            'return H:JSONEncode({ ok = r.ok, powod = r.powod, zalozony = r.zalozony })' % i, "Server")
                    odp.append(zz)
                    time.sleep(0.3)
                atr = sp.luau(GRACZ + 'return tostring(g:GetAttribute("StrojProba_wojownik"))', "Server")
                w = js(SONDA.replace("__IDS__", json.dumps(json.dumps(ids))))
                bledy = ocen(w, ids) + ["założenie %s: %s" % (i, o) for i, o in zip(ids, odp) if not o.get("zalozony")]
                opis = "Wojownik/%s, zestaw %s: %s" % (rasa, z, "; ".join(bledy) if bledy else
                                                        "5 przedmiotów na kocie, %d brył + %d osłon uszu, na kościach, "
                                                        "odchyłka %.4f" % (sum(e["bryl"] for e in w["przedmioty"].values()),
                                                                          sum(e["oslon"] for e in w["przedmioty"].values()),
                                                                          w.get("maxOdch", -1)))
                punkt(kod, not bledy, opis, {"atrybut": atr, "kowal": odp, "kot": w})
        # nakrycia głowy (przymiarka atrybutem StrojKotaProba, czytanym przez klienta kotów)
        nr = 0
        for klasa, rasa, pid in (("Scout", "Elf", "tropiciel_kaptur"), ("Scout", "Goblin", "zwiad_opaska_z_lopianu"),
                                 ("Scout", "Human", "zwiad_kaptur_z_worka"), ("Mage", "Elf", "mag_turban_z_recznika")):
            nr += 1
            sp.luau(GRACZ + 'g:SetAttribute("Class", "%s") g:SetAttribute("Race", "%s") g:SetAttribute("StrojKotaProba", "%s") '
                    'return "ok"' % (klasa, rasa, pid), "Server")
            time.sleep(1.0)
            w = js(SONDA.replace("__IDS__", json.dumps(json.dumps([pid]))))
            bledy = ocen(w, [pid])
            e = w.get("przedmioty", {}).get(pid, {})
            oczek = "StrojeKota" if pid == "mag_turban_z_recznika" else "poprawka"
            if e.get("zrodlo") != oczek:
                bledy.append("źródło %s zamiast %s" % (e.get("zrodlo"), oczek))
            punkt("N%d" % nr, not bledy, "%s/%s, %s (%s): %s" % (klasa, rasa, pid, e.get("zrodlo"), "; ".join(bledy) if bledy
                                                                  else "%d brył, %d osłon uszu, uszy/włosy schowane"
                                                                  % (e.get("bryl", 0), e.get("oslon", 0))), w)
        sp.luau(GRACZ + 'g:SetAttribute("StrojKotaProba", nil) return "ok"', "Server")
        kon = sp.konsola() if hasattr(sp, "konsola") else ""
        tekst = kon if isinstance(kon, str) else json.dumps(kon, ensure_ascii=False)
        nasze = ("KotRasySwiat", "StrojeKotaWojownika", "StrojeProba", "KowalProba", "StrojKota")
        bl = [l for l in tekst.splitlines() if any(n in l for n in nasze) and ("error" in l.lower() or "błąd" in l.lower()
                                                                              or "Stack" in l)]
        punkt("K1", not bl, "konsola: %s" % ("bez błędów naszych skryptów" if not bl else bl[:5]), bl[:20])
    ok = all(p["ok"] for p in wynik["punkty"].values() if p["ok"] is not None)
    wynik["wynik"] = "OK" if ok else "BŁĄD"
    zapisz()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
