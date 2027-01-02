#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Celowana próba kuźni w Roblox Studio (D-214, etap 1) — sama włącza i wyłącza Play przez tools/studio_mcp.py
(znacznik próby: StanGracza nie czyta i nie pisze zapisu postępu — prawdziwy DataStore nietknięty).

    python -B swiat/kuznia/testy/proba_play.py [--studio <id>]

Warunki (tryb Edit): zbudowane Workspace/Kuznia, StanGracza, KowalProba, LasPasGra. Kroki:
  K01 start: gracz wczytany, SerwerKuzniGotowy, ReplicatedStorage/Kuznia, ZgodnoscLogiki „ok”, podłączone walki
  K02 łup: sygnał WynikWalki lasu-pasa (wygrana, Leśny Slime) → Kula slime'a w profilu (DanePakietu „kuznia”);
      przegrana → nic
  K03 haczyki: składniki, token Lasu; Rybki zbite poniżej kosztu (WydajZloto próby)
  K04 klient "stan": katalog, składniki z pozycją w krainie (1–5), STAŁE szanse rzadkości (5 rzadkości z Unique,
      suma 100; D-283, Karol 15.12), gwarancja „rare”, tokeny
  K05 złe wejścia od klienta: 3 składniki, 17, brak tokenu (składnik Dżungli), kraina inna niż kraina najlepszego
      składnika (D-283), za mało Rybek, „rzadkosc” we wsadzie, daleko od kowala — wszystkie odrzucone, składniki
      nietknięte; "szanse" ze slotem zwraca podgląd przedmiotu (D-283)
  K06 klient "wykuj" (Las, broń; piąty argument „legendary” ignorowany): składniki, token i Rybki zabrane,
      egzemplarz z rzadkością ≥ Rare (ochrona pierwszego) i statystykami, odkrycie w katalogu, egzemplarz w "stan";
      D-283: pozycja najlepszego składnika i szansa na lepszy przedmiot w odpowiedzi, poziom przedmiotu ≤ poziom gracza
  K07d (po awansie) składnik wybiera przedmiot (D-283): Kula slime'a (pozycja 1) → pierwszy szczebel puli broni Lasu,
      Serce gaju (Strażnik, pozycja 5) → ostatni; 12 sztuk → 32 % na następny
  K07 zakładanie: bez wymogu poziomu (D-255); K07c walka z bronią z kuźni (D-269: mnożnik i rozrzut); po awansie "zaloz" → wpis Modyfikatory źródła „kuznia” = egzemplarz minus
      przedmiot kowala w slocie, złożenie modyfikatorów walki zmienione o ten wpis; "zdejmij" → wpis znika
  K08 haczyk „wykuj z ziarnem” (Bagno, hełm) → egzemplarz
  K08b litość (D-309, Karol 20.12): licznik bezLegendy w profilu rośnie o 1 przy wykuciu poniżej Legendary
      (zeruje go Legendary albo Unique); od 23.12 (Paweł) okno dostaje go jako pasek postępu, a Legendary = szansa z danych
  K10 cena rolki według rzadkości (Karol 1.01.2027): pięć broni Lasu, po jednej każdej rzadkości → „ulepszenie” podaje
      cenę krainy × mnoznikRolki, „ulepsz” epickiej zabiera rolki × cena, a z PoradnikTrwa = true cena podstawowa krainy
  K09 konsola bez błędów skryptów kuźni, stanu i kowala
Wynik: testy/wynik_play.json.
"""
import argparse
import json
import os
import re
import sys
import time

# Karol 17.12 (zadanie 122, D-235): kuźnia bez wymogu tokenu krainy — przy tokenNaWykucie = 0 próba nie sprawdza
# odmowy „brak_tokenu” (K05), a wykucie nie zabiera tokenu (K06)
with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ustawienia.json"), encoding="utf-8") as _f:
    _U = json.load(_f)
    TOKEN_NA_WYKUCIE, LEGENDARY_BAZA = _U["granice"]["tokenNaWykucie"], _U["szanse"]["stale"]["legendary"]

sys.dont_write_bytecode = True
TESTY = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TESTY)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

H = ('local HS = game:GetService("HttpService") local Players = game:GetService("Players") '
     'local RS = game:GetService("ReplicatedStorage") local g = Players:GetPlayers()[1] ')
SRV = H + ('local SK = workspace.Kuznia.Sygnaly.SterowanieSerwera local SG = workspace.StanGracza.Sygnaly '
           'local function js(v) return HS:JSONEncode(v) end ')
KL = ('local HS = game:GetService("HttpService") local rf = game:GetService("ReplicatedStorage"):WaitForChild("Kuznia", 10) '
      'local function js(v) return HS:JSONEncode(v) end local function w(...) task.wait(0.3) local ok, r = pcall(function(...) '
      'return rf:InvokeServer(...) end, ...) if not ok then return { ok = false, powod = "pcall", tekst = tostring(r) } end '
      'return r end ')

KODY = {
    "czekaj": H + '''
local t0 = os.clock()
while os.clock() - t0 < 60 do
	g = Players:GetPlayers()[1]
	local K = workspace:FindFirstChild("Kuznia")
	local SGk = workspace:FindFirstChild("StanGracza")
	if g and g:GetAttribute("StanGraczaWczytany") ~= false and K and K:GetAttribute("SerwerKuzniGotowy") == true
		and SGk and SGk:GetAttribute("SerwerStanuGotowy") == true and RS:FindFirstChild("Kuznia")
		and g.Character and g.Character:FindFirstChild("HumanoidRootPart") then
		local st = K.Sygnaly.SterowanieSerwera:Invoke("stan", g)
		if type(st) == "table" and st.ok then
			return HS:JSONEncode({ ok = true, zgodnosc = K:GetAttribute("ZgodnoscLogiki"), walki = K:GetAttribute("PodlaczoneWalki"),
				rf = RS.Kuznia.ClassName, scenka = RS.Kuznia:FindFirstChild("Scenka") ~= nil, klasa = g:GetAttribute("Class"),
				zapis = SGk:GetAttribute("ZapisStan"), poziom = g:GetAttribute("Level"), rybki = g:GetAttribute("Gold"),
				gracz = g.Name })
		end
	end
	task.wait(0.5)
end
return HS:JSONEncode({ ok = false })''',
    "lup": SRV + '''
local przed = (SK:Invoke("stan", g).dane.skladniki.kula_slime) or 0
local ev = workspace.LasPasGra.Sygnaly.WynikWalki
ev:Fire(g, { id = "proba-kuzni", strefa = "proba", gatunek = "lesny_slime", straznik = false, wynik = "wygrana", poziom = 1, koniec = 0 })
task.wait(0.5)
local po = (SK:Invoke("stan", g).dane.skladniki.kula_slime) or 0
ev:Fire(g, { id = "proba-kuzni", strefa = "proba", gatunek = "lesny_slime", straznik = false, wynik = "przegrana", poziom = 1, koniec = 0 })
task.wait(0.5)
local poPrzegranej = (SK:Invoke("stan", g).dane.skladniki.kula_slime) or 0
local profil = SG.DanePakietu:Invoke("czytaj", g, "kuznia")
return js({ przed = przed, po = po, poPrzegranej = poPrzegranej, profil = profil and profil.skladniki and profil.skladniki.kula_slime,
	ostatni = workspace.Kuznia:GetAttribute("OstatniLup") })''',
    "haczyki": SRV + '''
local zl = g:GetAttribute("Gold") or 0
local zbite = nil
if zl > 50 then
	zbite = SG.WydajZloto:Invoke(g, { ile = zl - 50, zrodlo = "Kuznia", cel = "proba_kuzni" })
end
local a = SK:Invoke("daj_skladniki", g, { kula_slime = 10, mech_trolla = 4, serce_gaju = 4, kiel_wilka = 4, grzybek_muchomornika = 4,
	komin_ropuchy = 4, pecherz_rechotka = 4, lisc_zwijogona = 4 })
local b = SK:Invoke("daj_tokeny", g, "las", 2)
local c = SK:Invoke("daj_tokeny", g, "bagno", 1)
local E = workspace.KowalProba.Kuznia.E
g.Character:PivotTo(CFrame.new(E.Position + Vector3.new(0, 3, 5)))
return js({ skladniki = a.skladniki, tokeny = c.tokeny, rybki = g:GetAttribute("Gold"), zbite = zbite,
	dzungla = g:GetAttribute("TokenyKrainy_dzungla") })''',
    "stan": KL + '''
local s = w("stan")
return js({ ok = s.ok, katalog = #(s.katalog or {}), odkryte = (function() local n = 0 for _, k in s.katalog or {} do if k.odkryty then n += 1 end end return n end)(),
	przyklad = s.katalog and s.katalog[1], skladniki = s.skladniki, szanse = s.szanse, unique = s.unique, gwarancja = s.gwarancja,
	tokeny = s.tokeny, rybki = s.rybki, koszty = s.koszty, granice = s.granice, egzemplarze = #(s.egzemplarze or {}),
	klasa = s.klasa, klasaKatalogu = s.klasaKatalogu, pozycji = s.pozycji, wyzej = s.wyzej, poziomGracza = s.poziom,
	licznikWOknie = s.bezLegendy ~= nil or s.dane ~= nil or s.litosc ~= nil }) -- Karol 20.12 (zadanie: D-309 litość Legendary)''',
    "zle": KL + '''
local r = {}
r.trzy = w("wykuj", "las", "Weapon", { kula_slime = 3 })
r.siedemnascie = w("wykuj", "las", "Weapon", { kula_slime = 4, mech_trolla = 4, serce_gaju = 4, kiel_wilka = 4, grzybek_muchomornika = 1 })
''' + ('r.brakTokenu = w("wykuj", nil, "Weapon", { lisc_zwijogona = 4 })\n' if TOKEN_NA_WYKUCIE > 0 else '') + '''
r.zlaKraina = w("wykuj", "dzungla", "Weapon", { kula_slime = 4 }) -- D-283: kraina = kraina najlepszego składnika
r.rybki = w("wykuj", "las", "Weapon", { kula_slime = 4, mech_trolla = 4 })
r.rzadkosc = w("wykuj", "las", "Weapon", { kula_slime = 4, rzadkosc = "legendary" })
r.zlaAkcja = w("daj", "kula_slime")
r.szanse = w("szanse", "las", { kula_slime = 4, mech_trolla = 4 })
r.szanseDz = w("szanse", "dzungla", { serce_gaju = 4 })
r.podglad = w("szanse", nil, { kula_slime = 4, mech_trolla = 4 }, "Weapon")
local s = w("stan")
r.poSkladniki = s.skladniki
r.poTokeny = s.tokeny
return js(r)''',
    "daleko": SRV + '''
local E = workspace.KowalProba.Kuznia.E
g.Character:PivotTo(CFrame.new(E.Position + Vector3.new(0, 3, 60)))
return "ok"''',
    "zleDaleko": KL + '''
return js(w("wykuj", "las", "Weapon", { kula_slime = 4, mech_trolla = 4 }))''',
    "blisko": SRV + '''
local zl = SG.SterowanieSerwera:Invoke("przyznaj", g, { zloto = 2000, doswiadczenie = 0 })
local E = workspace.KowalProba.Kuznia.E
g.Character:PivotTo(CFrame.new(E.Position + Vector3.new(0, 3, 5)))
task.wait(0.3)
return js({ rybki = g:GetAttribute("Gold"), odl = (g.Character.HumanoidRootPart.Position - E.Position).Magnitude })''',
    "wykuj": KL + '''
local przed = w("stan")
local r = w("wykuj", "las", "Weapon", { kula_slime = 4, mech_trolla = 4 }, "legendary")
local po = w("stan")
local jest = false
for _, e in po.egzemplarze or {} do if r.przedmiot and e.uid == r.przedmiot.uid then jest = true end end
local odkryty = false
for _, k in po.katalog or {} do if r.przedmiot and k.id == r.przedmiot.id then odkryty = k.odkryty end end
return js({ wynik = r, przed = { skladniki = przed.skladniki, tokeny = przed.tokeny, rybki = przed.rybki, gwarancja = przed.gwarancja },
	po = { skladniki = po.skladniki, tokeny = po.tokeny, rybki = po.rybki, gwarancja = po.gwarancja, egzemplarze = #po.egzemplarze },
	jestWStanie = jest, odkryty = odkryty })''',
    "zalozNisko": KL + '''
local s = w("stan")
local uid = s.egzemplarze[1] and s.egzemplarze[1].uid
local r = w("zaloz", uid)
if r.ok then w("zdejmij", uid) end -- przedmiot bez wymagań poziomu: zdejmujemy, żeby K07 liczył od zera
return js({ uid = uid, poziom = s.egzemplarze[1] and s.egzemplarze[1].poziom, wynik = r })''',
    "awans": SRV + '''
local przed = SG.Modyfikatory:Invoke("czytaj", g)
local kw = SK:Invoke("mod", g)
local r = SG.SterowanieSerwera:Invoke("przyznaj", g, { zloto = 0, doswiadczenie = 1000000 })
task.wait(0.5)
return js({ poziom = g:GetAttribute("Level"), modPrzed = przed, kowalPrzed = kw and kw.kowal })''',
    # D-283: po awansie (bez limitu poziomu) najlepszy składnik wybiera szczebel puli broni Lasu
    "podglad": KL + '''
local a = w("szanse", nil, { kula_slime = 4 }, "Weapon")
local b = w("szanse", nil, { serce_gaju = 4 }, "Weapon")
local c = w("szanse", nil, { kula_slime = 12 }, "Weapon")
return js({ slime = a.podglad, serce = b.podglad, slime12 = c.podglad, okA = a.ok, okB = b.ok, pozA = a.pozycja, pozB = b.pozycja })''',
    "zaloz": KL + '''
local s = w("stan")
local uid = s.egzemplarze[1].uid
local r = w("zaloz", uid)
local s2 = w("stan")
return js({ uid = uid, wynik = r, zalozone = s2.zalozone, zalozony = s2.egzemplarze[1].zalozony,
	bronEgz = r.przedmiot and r.przedmiot.statystyki and r.przedmiot.statystyki.bron })''',
    # 2,5 s: kuźnia czyta przedmioty kowala co 2 s — po zmianie stroju kowal i kuźnia przeliczają wpisy;
    # D-272 (Karol 14.12): złożenie mnoży broń i pancerz sprzętu (kowal, kuźnia) przez mnożnik sprzętu z DaneStanu
    "modyfikatory": SRV + '''
task.wait(2.5)
local m = SK:Invoke("mod", g)
local z = SG.Modyfikatory:Invoke("czytaj", g)
local okD, DS = pcall(require, workspace.StanGracza.Moduly.DaneStanu)
local sp = okD and type(DS) == "table" and DS.modyfikatory and DS.modyfikatory.sprzet
return js({ kuznia = m, zlozenie = z, ostatnie = workspace.Kuznia:GetAttribute("OstatnieModyfikatory"),
	mnozSprzetu = (sp and sp.mnoznik) or 1 })''',
    # D-269: walka z założoną bronią z kuźni — opis bohatera ze stanu gracza (mnożnik oceny obrażeń, rozrzut broni)
    # przechodzi przez prawdziwy silnik walki krainy (kopia w LasPasGra) bez błędu „nieznane pole”
    "walka": SRV + '''
local opis = SG.Bohater:Invoke(g)
local Silnik = require(workspace.LasPasGra.Moduly.Walka.Silnik)
local ok, wyn = pcall(Silnik.symuluj, opis, { potwor = "lesny_slime", poziom = 1 }, 7)
return js({ bron = opis and opis.bron, ok = ok, blad = if ok then nil else tostring(wyn) })''',
    "zdejmij": KL + '''
local s = w("stan")
return js(w("zdejmij", s.egzemplarze[1].uid))''',
    "poZdjeciu": SRV + '''
task.wait(2.5)
local z = SG.Modyfikatory:Invoke("czytaj", g)
local lPrzed = SK:Invoke("stan", g).dane.bezLegendy -- Karol 20.12 (zadanie: D-309 litość Legendary)
local r = SK:Invoke("wykuj_ziarno", g, 42, "bagno", "Helmet", { komin_ropuchy = 4, pecherz_rechotka = 4 })
local lPo = SK:Invoke("stan", g).dane.bezLegendy
local zg = SK:Invoke("zgodnosc")
return js({ zlozenie = z, ziarno = r, litosc = { przed = lPrzed, po = lPo }, zgodnosc = { ok = zg.ok, n = zg.n }, liczniki = { wykuc = workspace.Kuznia:GetAttribute("LicznikWykuc"),
	odmow = workspace.Kuznia:GetAttribute("LicznikOdmow"), skladnikow = workspace.Kuznia:GetAttribute("LicznikSkladnikow") } })''',
    # Karol 1.01.2027 („im większe rarity w upgraderze tym droższe powinno być”): po jednej broni każdej rzadkości
    "ceny_przygotuj": SRV + '''
local D = require(workspace.Kuznia.Moduly.DaneKuzni)
local ids = {}
for id, P in D.przedmioty do if P.slot == "Weapon" and P.kraina == "las" then table.insert(ids, id) end end
table.sort(ids)
local wyn = {}
for i, rz in D.rzadkosci.kolejnosc do
	local r = SK:Invoke("daj_przedmiot", g, ids[i], rz, "las", 10 + i)
	wyn[rz] = if r and r.ok then r.przedmiot.uid else "brak: " .. tostring(r and r.powod)
end
SG.SterowanieSerwera:Invoke("przyznaj", g, { zloto = 20000, doswiadczenie = 0 })
local byl = g:GetAttribute("PoradnikTrwa")
g:SetAttribute("ProbaPoradnikByl", tostring(byl))
g:SetAttribute("PoradnikTrwa", false)
task.wait(0.3)
return js({ uidy = wyn, poradnikByl = tostring(byl), rybki = g:GetAttribute("Gold") })''',
    "ceny_widok": KL + '''
local uidy = HS:JSONDecode([[__UIDY__]])
local r = {}
for rz, uid in uidy do
	local p = w("ulepszenie", uid)
	r[rz] = { ok = p.ok, koszt = p.kosztRolki, powod = p.powod, rzadkosc = p.przedmiot and p.przedmiot.rzadkosc }
	for _, s in p.statystyki or {} do
		for _, c in s.cele or {} do
			if c.kosztMaks ~= c.rolek * p.kosztRolki then r[rz].zlyCel = s.id .. "→" .. c.ocena end
		end
	end
end
return js(r)''',
    "ceny_ulepsz": KL + '''
local g = game:GetService("Players").LocalPlayer
local uid = "__UID__"
local p = w("ulepszenie", uid)
local stat, cel
for _, s in p.statystyki or {} do if s.cele and #s.cele > 0 then stat = s.id cel = s.cele[#s.cele].ocena break end end
if not stat then return js({ ok = false, powod = "brak_celu" }) end
local przed = g:GetAttribute("Gold")
local u = w("ulepsz", uid, stat, cel)
task.wait(0.4)
return js({ ok = u.ok, powod = u.powod, stat = stat, cel = cel, koszt = u.koszt, kosztRolki = u.kosztRolki, rolek = u.przebieg and #u.przebieg,
	sukces = u.sukces, przed = przed, po = g:GetAttribute("Gold") })''',
    "ceny_poradnik": SRV + '''
g:SetAttribute("PoradnikTrwa", true)
task.wait(0.2)
return js({ trwa = g:GetAttribute("PoradnikTrwa") })''',
    "ceny_sprzatnij": SRV + '''
local byl = g:GetAttribute("ProbaPoradnikByl")
g:SetAttribute("PoradnikTrwa", if byl == "true" then true elseif byl == "false" then false else nil)
g:SetAttribute("ProbaPoradnikByl", nil)
return js({ trwa = g:GetAttribute("PoradnikTrwa") })''',
}


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP  # noqa: E402
    wyniki, oceny = {}, []

    def ocen(nazwa, warunek, opis=""):
        oceny.append((nazwa, bool(warunek), opis))
        print("  %s %s %s" % ("TAK" if warunek else "NIE", nazwa, opis))

    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, a.studio)
        stan = s.call("get_studio_state", {"studio_id": sid})["text"]
        if "Current Studio Mode: Edit" not in stan:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (ktoś gra?).\n" + stan)

        def luau(nazwa, model):
            r = s.call("execute_luau", {"code": KODY[nazwa], "datamodel_type": model, "studio_id": sid}, timeout=180)
            tekst = r["text"].strip()
            try:
                v = json.loads(tekst[tekst.index("{"):]) if "{" in tekst else tekst
            except ValueError:
                v = {"blad": tekst[:2000]}
            wyniki[nazwa] = v
            return v

        print("Play: start")
        s.call("start_stop_play", {"is_start": True, "studio_id": sid}, timeout=180)
        try:
            for _ in range(30):
                st = s.call("get_studio_state", {"studio_id": sid})["text"]
                if "Server" in st and "Client" in st:
                    break
                time.sleep(1)
            c = luau("czekaj", "Server")
            ocen("K01 start", c.get("ok") and str(c.get("zgodnosc", "")).startswith("ok") and (c.get("walki") or 0) >= 3
                 and c.get("rf") == "RemoteFunction" and c.get("scenka"), json.dumps(c, ensure_ascii=False))
            if not c.get("ok"):
                raise RuntimeError("serwer kuźni nie wstał")
            lp = luau("lup", "Server")
            # łup w losowej liczbie z przedziału ustawień (Paweł 5.12.2026, ustawienia „lup.zwykly” min–max)
            with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ustawienia.json"),
                      encoding="utf-8") as f:
                LZ = json.load(f)["lup"]["zwykly"]
            ocen("K02 łup", LZ["min"] <= lp.get("po", 0) - lp.get("przed", 0) <= LZ["max"] and lp.get("poPrzegranej") == lp.get("po")
                 and lp.get("profil") == lp.get("po"), json.dumps(lp, ensure_ascii=False))
            hk = luau("haczyki", "Server")
            ocen("K03 haczyki", (hk.get("rybki") or 0) < 100 and (hk.get("tokeny") or {}).get("las", 0) >= 2,
                 json.dumps({k: hk.get(k) for k in ("rybki", "tokeny", "dzungla")}, ensure_ascii=False))
            sn = luau("stan", "Client")
            sz = sn.get("szanse") or {}
            ocen("K04 stan", sn.get("ok") and sn.get("katalog", 0) > 10 and len(sz) == 5 and abs(sum(sz.values()) - 100) < 0.1
                 and (sn.get("unique") or 0) > 0 and sn.get("gwarancja") == "rare" and len(sn.get("skladniki") or []) >= 7
                 and all(1 <= (x.get("pozycja") or 0) <= (sn.get("pozycji") or 5) for x in sn.get("skladniki") or []),
                 json.dumps({k: sn.get(k) for k in ("katalog", "szanse", "unique", "gwarancja", "tokeny", "rybki", "klasaKatalogu",
                                                     "wyzej", "poziomGracza")}, ensure_ascii=False))
            zl = luau("zle", "Client")
            oczek = {"trzy": "za_malo", "siedemnascie": "za_duzo", "brakTokenu": "brak_tokenu", "zlaKraina": "zla_kraina",
                     "rybki": "za_malo_rybek", "rzadkosc": "nieznany_skladnik", "zlaAkcja": "zla_akcja"}
            if TOKEN_NA_WYKUCIE == 0:
                oczek.pop("brakTokenu")
            powody = {k: (zl.get(k) or {}).get("powod") for k in oczek}
            pg = (zl.get("podglad") or {}).get("podglad") or {}
            ocen("K05 złe wejścia", all(powody[k] == v and (zl.get(k) or {}).get("ok") is False for k, v in oczek.items())
                 and (zl.get("szanse") or {}).get("ok") and (zl.get("szanseDz") or {}).get("powod") == "zla_kraina"
                 and (zl.get("podglad") or {}).get("ok") and (zl.get("podglad") or {}).get("kraina") == "las" and pg.get("nazwa")
                 and sn.get("skladniki") == zl.get("poSkladniki"),
                 json.dumps({"powody": powody, "szanse": zl.get("szanse"), "szanseDz": zl.get("szanseDz"), "podglad": zl.get("podglad")},
                            ensure_ascii=False))
            luau("daleko", "Server")
            zd = luau("zleDaleko", "Client")
            ocen("K05b daleko od kowala", zd.get("powod") == "za_daleko", json.dumps(zd, ensure_ascii=False))
            bl = luau("blisko", "Server")
            wk = luau("wykuj", "Client")
            wy = wk.get("wynik") or {}
            prz = wy.get("przedmiot") or {}
            pr, po = wk.get("przed") or {}, wk.get("po") or {}

            def ile(lista, i):
                return next((x["ile"] for x in lista or [] if x["id"] == i), 0)
            ocen("K06 wykuj", wy.get("ok") and prz.get("rzadkosc") in ("rare", "epic", "legendary") and prz.get("statystyki")
                 and ile(pr.get("skladniki"), "kula_slime") - ile(po.get("skladniki"), "kula_slime") == 4
                 and ile(pr.get("skladniki"), "mech_trolla") - ile(po.get("skladniki"), "mech_trolla") == 4
                 and pr.get("tokeny", {}).get("las", 0) - po.get("tokeny", {}).get("las", 0) == TOKEN_NA_WYKUCIE
                 and pr.get("rybki", 0) - po.get("rybki", 0) == 100 and wk.get("jestWStanie") and wk.get("odkryty")
                 and po.get("gwarancja") is None
                 and prz.get("oceny") and (prz.get("slot") != "Weapon" or prz.get("rozrzut") is not None)  # D-269
                 and wy.get("pozycja") in (1, 2, 3, 4, 5) and wy.get("szansaWyzej") == 16  # D-283: 8 sztuk → (8 − 4) × 4 %
                 and (prz.get("poziom") or 0) <= max(1, c.get("poziom") or 1),
                 json.dumps({"przedmiot": prz, "nowy": wy.get("nowy"), "rybki": [pr.get("rybki"), po.get("rybki")],
                                                              "blisko": bl}, ensure_ascii=False))
            zn = luau("zalozNisko", "Client")
            wynik_n = zn.get("wynik") or {}
            # D-255 (Paweł 8.12): bez wymogu poziomu — przedmiot swojej klasy zakłada się przy każdym poziomie
            # (limit stosu = 16 = limit wsadu od 5.12, więc dawny przypadek „stos 5” sprawdzają tylko testy logiki)
            ocen("K07a bez wymogu poziomu", wynik_n.get("ok") is True,
                 json.dumps(zn, ensure_ascii=False))
            aw = luau("awans", "Server")
            pd = luau("podglad", "Client")
            pa, pb, pc = pd.get("slime") or {}, pd.get("serce") or {}, pd.get("slime12") or {}
            ocen("K07d składnik wybiera przedmiot", pd.get("okA") and pd.get("okB") and pd.get("pozA") == 1 and pd.get("pozB") == 5
                 and pa.get("szczebel") == 1 and pb.get("szczebel") == pb.get("szczebli") and (pb.get("szczebli") or 0) > 1
                 and pa.get("id") != pb.get("id") and pc.get("szansaWyzej") == 32 and pc.get("nastepny"),
                 json.dumps({k: {x: (pd.get(k) or {}).get(x) for x in ("nazwa", "poziom", "szczebel", "szczebli", "szansaWyzej",
                                                                        "nazwaNastepnego")}
                             for k in ("slime", "serce", "slime12")}, ensure_ascii=False))
            za = luau("zaloz", "Client")
            md = luau("modyfikatory", "Server")
            mk = (md.get("kuznia") or {}).get("mod") or {}
            zp = aw.get("modPrzed") or {}
            zz = md.get("zlozenie") or {}
            # broń po założeniu = broń przed + mnożnik sprzętu (D-272) × (broń egzemplarza − broń kowala w slocie przed
            # założeniem); dawniej (bez mnożnika) wystarczało: po − przed = wpis kuźni
            kp = aw.get("kowalPrzed") if isinstance(aw.get("kowalPrzed"), dict) else {}
            kw_przed = ((kp.get("Weapon") or {}).get("bron") or 0)
            msp = md.get("mnozSprzetu") or 1
            ocen("K07 załóż → Modyfikatory", (za.get("wynik") or {}).get("ok") and za.get("zalozony") and "kuznia" in json.dumps(zz.get("zrodla"))
                 and abs((zz.get("bron") or 0) - ((zp.get("bron") or 0) + msp * ((za.get("bronEgz") or 0) - kw_przed))) < 0.02
                 and mk != {},
                 json.dumps({"poziom": aw.get("poziom"), "modKuzni": mk, "kowal": (md.get("kuznia") or {}).get("kowal"),
                             "kowalPrzed": aw.get("kowalPrzed"), "bronEgz": za.get("bronEgz"), "mnozSprzetu": msp,
                             "bronPrzed": zp.get("bron"), "bronPo": zz.get("bron"), "zrodla": zz.get("zrodla")}, ensure_ascii=False))
            wl = luau("walka", "Server")
            mkz = (md.get("kuznia") or {}).get("mod") or {}
            br = wl.get("bron") or {}
            ocen("K07c walka z bronią z kuźni", wl.get("ok") is True and br.get("rozrzut") == mkz.get("rozrzut_broni")
                 and (mkz.get("rozrzut_broni") is not None), json.dumps(wl, ensure_ascii=False))
            zj = luau("zdejmij", "Client")
            pz = luau("poZdjeciu", "Server")
            zz2 = pz.get("zlozenie") or {}
            ocen("K07b zdejmij", zj.get("ok") and abs((zz2.get("bron") or 0) - (zp.get("bron") or 0)) < 1e-9,
                 json.dumps({"bron": zz2.get("bron"), "zrodla": zz2.get("zrodla")}, ensure_ascii=False))
            zr = pz.get("ziarno") or {}
            ocen("K08 wykuj z ziarnem", zr.get("ok") and (zr.get("przedmiot") or {}).get("kraina") == "bagno",
                 json.dumps({"przedmiot": zr.get("przedmiot"), "liczniki": pz.get("liczniki")}, ensure_ascii=False))
            # Karol 20.12 (zadanie: D-309 litość Legendary): licznik ukrytej litości w profilu, okno bez licznika
            li = pz.get("litosc") or {}
            rz8 = (zr.get("przedmiot") or {}).get("rzadkosc")
            oczek_li = 0 if rz8 in ("legendary", "unique") else (li.get("przed") or 0) + 1
            ocen("K08b litość (D-309) z paskiem w oknie", isinstance(li.get("przed"), int) and li.get("po") == oczek_li
                 and abs((sz.get("legendary") or 0) - LEGENDARY_BAZA) < 1e-6 and sn.get("licznikWOknie") is True,
                 json.dumps({"licznik": li, "rzadkosc": rz8, "legendaryWOknie": sz.get("legendary"),
                             "licznikWOknie": sn.get("licznikWOknie")}, ensure_ascii=False))
            # K10 (Karol 1.01.2027): cena rolki = kraina × rzadkość; w poradniku sama kraina
            cp = luau("ceny_przygotuj", "Server")
            uidy = cp.get("uidy") or {}
            KODY["ceny_widok"] = KODY["ceny_widok"].replace("__UIDY__", json.dumps(uidy))
            KODY["ceny_ulepsz"] = KODY["ceny_ulepsz"].replace("__UID__", str(uidy.get("epic")))
            cw = luau("ceny_widok", "Client")
            cu = luau("ceny_ulepsz", "Client")
            luau("ceny_poradnik", "Server")
            KODY["ceny_widok_poradnik"] = KODY["ceny_widok"]
            cpw = luau("ceny_widok_poradnik", "Client")
            luau("ceny_sprzatnij", "Server")
            baza, mnoz = _U["oceny"]["kosztRolki"]["las"], _U["oceny"]["mnoznikRolki"]
            ocen("K10 cena rolki według rzadkości", len(uidy) == 5
                 and all((cw.get(r) or {}).get("koszt") == baza * mnoz[r] and not (cw.get(r) or {}).get("zlyCel") for r in mnoz)
                 and cu.get("ok") and cu.get("kosztRolki") == baza * mnoz["epic"]
                 and cu.get("koszt") == (cu.get("rolek") or 0) * baza * mnoz["epic"]
                 and (cu.get("przed") or 0) - (cu.get("po") or 0) == cu.get("koszt"),
                 json.dumps({"ceny": {r: (cw.get(r) or {}).get("koszt") for r in mnoz}, "ulepsz": cu}, ensure_ascii=False))
            ocen("K10b w poradniku cena podstawowa", all((cpw.get(r) or {}).get("koszt") == baza for r in mnoz),
                 json.dumps({r: (cpw.get(r) or {}).get("koszt") for r in mnoz}, ensure_ascii=False))
        finally:
            kon = s.call("get_console_output", {"studio_id": sid}, timeout=60)["text"]
            print("Play: stop")
            s.call("start_stop_play", {"is_start": False, "studio_id": sid}, timeout=180)
        zle = [l for l in kon.splitlines() if re.search(r"(Kuznia|StanGracza|KowalProba)", l)
               and re.search(r"(?i)(error|stack|attempt to|błąd|odrzuc)", l)]
        ocen("K09 konsola", not zle, "\n    ".join(zle[:12]))
        wyniki["konsola_kuznia"] = [l for l in kon.splitlines() if "Kuznia" in l][-40:]
        st = s.call("get_studio_state", {"studio_id": sid})["text"]
        wyniki["po_stop"] = st
    wyniki["oceny"] = oceny
    tekst = json.dumps(wyniki, ensure_ascii=False, indent=1)
    nazwa = (wyniki.get("czekaj") or {}).get("gracz") if isinstance(wyniki.get("czekaj"), dict) else None
    if nazwa:  # bez nazw kont w repozytorium
        tekst = tekst.replace(nazwa, "gracz")
    with open(os.path.join(TESTY, "wynik_play.json"), "w", encoding="utf-8") as f:
        f.write(tekst)
    ok = all(o[1] for o in oceny)
    print("WYNIK: %s (%d/%d)" % ("OK" if ok else "BŁĘDY", sum(o[1] for o in oceny), len(oceny)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
