#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Celowana próba enchantera i scenek w Roblox Studio (D-214, etap 2) — sama włącza i wyłącza Play przez
tools/studio_mcp.py (znacznik próby: StanGracza nie czyta i nie pisze zapisu postępu — prawdziwy DataStore nietknięty).

    python -B swiat/kuznia/testy/proba_play_enchanter.py [--studio <id>] [--zostaw]

--zostaw: po krokach Play zostaje włączony (np. na zrzuty); zatrzymać: tools/studio_mcp.py call start_stop_play.
Warunki (tryb Edit): zbudowane Workspace/Kuznia, StanGracza, KowalProba, NpcGra, MiasteczkoBazar. Kroki:
  E01 start: SerwerKuzniGotowy, ReplicatedStorage/Enchanter i Kuznia/Scenka, ZgodnoscLogiki „ok”, NPC maga na liście
  E02 przygotowanie haczykami: Rybki i poziom, składniki i tokeny, „wykuj z ziarnem” broń i zbroję przy kowalu
  E03 scenka kuźni u klienta: folder ze sylwetką i iskrami w trakcie, po scenie nic nie zostaje
  E04 Enchanter("stan"): tylko broń, koszt 150 za Las, dwa zaklęcia, tabela 60/28/10/2
  E05 odmowy: daleko od maga; zbroja, nieistniejący uid, uid-liczba, rzadkość od klienta, zła akcja; za mało Rybek —
      Rybki nietknięte
  E06 zaklnij: Rybki −150, zaklęcie z rzadkością, poprzednie brak, egzemplarz ma zaklecie w Kuznia("stan")
  E07 scenka maga u klienta: krąg runiczny w trakcie, klip maga
  E08 załóż → wpis Modyfikatory kuźni z `zaklecie`, złożenie walki z tym zaklęciem
  E09 drugie zaklnij zastępuje i zwraca poprzednie; wpis Modyfikatory z nowym zaklęciem; haczyk „zaklnij z ziarnem”
  E10 po scenkach nic w Workspace, licznik scenek u klienta; E11 konsola bez błędów skryptów kuźni, stanu, NPC
Wynik: testy/wynik_play_enchanter.json.
"""
import argparse
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TESTY = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TESTY)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

H = ('local HS = game:GetService("HttpService") local Players = game:GetService("Players") '
     'local RS = game:GetService("ReplicatedStorage") local g = Players:GetPlayers()[1] '
     'local function js(v) return HS:JSONEncode(v) end ')
SRV = H + 'local SK = workspace.Kuznia.Sygnaly.SterowanieSerwera local SG = workspace.StanGracza.Sygnaly '
KLIENT = ('local HS = game:GetService("HttpService") local RS = game:GetService("ReplicatedStorage") '
          'local function js(v) return HS:JSONEncode(v) end '
          'local function wolaj(nazwa, ...) task.wait(0.3) local rf = RS:WaitForChild(nazwa, 10) local ok, r = pcall(function(...) '
          'return rf:InvokeServer(...) end, ...) if not ok then return { ok = false, powod = "pcall", tekst = tostring(r) } end '
          'return r end local function E(...) return wolaj("Enchanter", ...) end local function K(...) return wolaj("Kuznia", ...) end '
          'local W = workspace.Kuznia ')
UID = "__UID__"

KODY = {
    "czekaj": H + '''
local t0 = os.clock()
while os.clock() - t0 < 60 do
	g = Players:GetPlayers()[1]
	local K = workspace:FindFirstChild("Kuznia")
	local SGk = workspace:FindFirstChild("StanGracza")
	if g and g:GetAttribute("StanGraczaWczytany") ~= false and K and K:GetAttribute("SerwerKuzniGotowy") == true
		and SGk and SGk:GetAttribute("SerwerStanuGotowy") == true and RS:FindFirstChild("Enchanter")
		and g.Character and g.Character:FindFirstChild("HumanoidRootPart") then
		return js({ ok = true, zgodnosc = K:GetAttribute("ZgodnoscLogiki"), enchanter = RS.Enchanter.ClassName,
			scenka = RS.Kuznia:FindFirstChild("Scenka") ~= nil, klasa = g:GetAttribute("Class"), zapis = SGk:GetAttribute("ZapisStan"),
			gracz = g.Name })
	end
	task.wait(0.5)
end
return js({ ok = false })''',
    "npc": '''local HS = game:GetService("HttpService")
local f = workspace:WaitForChild("NpcGra", 10):WaitForChild("Sygnaly"):WaitForChild("Polecenie")
local t0 = os.clock()
local l = f:Invoke("lista")
local s = f:Invoke("stan", "sklep_magiczny")
return HS:JSONEncode({ lista = l, mag = s, klient = workspace.Kuznia:FindFirstChild("KlientScenekKuzni") ~= nil })''',
    "przygotuj": SRV + '''
local pr = SG.SterowanieSerwera:Invoke("przyznaj", g, { zloto = 5000, doswiadczenie = 1000000 })
SK:Invoke("daj_skladniki", g, { kula_slime = 12, mech_trolla = 12 })
SK:Invoke("daj_tokeny", g, "las", 3)
local E = workspace.KowalProba.Kuznia.E
g.Character:PivotTo(CFrame.new(E.Position + Vector3.new(0, 3, 5)))
task.wait(0.5)
local b = SK:Invoke("wykuj_ziarno", g, 8, "las", "Chest", { kula_slime = 4, mech_trolla = 4 })
local a = SK:Invoke("wykuj_ziarno", g, 7, "las", "Weapon", { kula_slime = 4, mech_trolla = 4 })
return js({ bron = a.przedmiot and a.przedmiot.uid, bronRz = a.przedmiot and a.przedmiot.rzadkosc, bronOk = a.ok, bronPowod = a.powod,
	zbroja = b.przedmiot and b.przedmiot.uid, zbrojaOk = b.ok, zbrojaPowod = b.powod, rybki = g:GetAttribute("Gold"),
	scenka = workspace.Kuznia:GetAttribute("OstatniaScenka"), klasa = g:GetAttribute("Class"), poziom = g:GetAttribute("Level") })''',
    "scenaKuzni": '''local HS = game:GetService("HttpService")
local f = workspace:FindFirstChild("KuzniaScenka_kuznia")
local n, nIskier = 0, 0
if f then for _, d in f:GetDescendants() do if d:IsA("BasePart") and d.Name == "Sylwetka" then n += 1 end
	if d:IsA("ParticleEmitter") then nIskier += 1 end end end
local W = workspace.Kuznia
local kl = workspace.KowalProba.Sygnaly.SterowanieKlienta:Invoke("stan")
return HS:JSONEncode({ jest = f ~= nil, sylwetka = n, emitery = nIskier, odegrane = W:GetAttribute("ScenkiOdegrane"),
	ostatnia = W:GetAttribute("OstatniaScenkaKlienta"), trwa = W:GetAttribute("ScenkaTrwa"), klipKowala = kl and kl.klip })''',
    "poScenie": '''local HS = game:GetService("HttpService")
task.wait(5.5)
local zostalo = {}
for _, d in workspace:GetChildren() do if d.Name:find("KuzniaScenka") then table.insert(zostalo, d.Name) end end
return HS:JSONEncode({ zostalo = zostalo, trwa = workspace.Kuznia:GetAttribute("ScenkaTrwa"),
	odegrane = workspace.Kuznia:GetAttribute("ScenkiOdegrane") })''',
    "stan": KLIENT + '''
local s = E("stan")
return js({ ok = s.ok, przedmioty = s.przedmioty, zaklecia = s.zaklecia, szanse = s.szanse, koszty = s.koszty,
	szansaZadzialania = s.szansaZadzialania, rybki = s.rybki })''',
    "daleko": SRV + '''
local P = workspace.MiasteczkoBazar.SklepMagiczny._Interakcja["Punkt E sklep_magiczny"]
g.Character:PivotTo(CFrame.new(P.Position + Vector3.new(0, 3, 40)))
task.wait(0.3)
return js({ ok = true })''',
    "zleDaleko": KLIENT + 'return js(E("zaklnij", "__UID__"))',
    "doMaga": SRV + '''
local P = workspace.MiasteczkoBazar.SklepMagiczny._Interakcja["Punkt E sklep_magiczny"]
g.Character:PivotTo(CFrame.new(P.Position + Vector3.new(0, 3, 0)))
task.wait(0.4)
local Q = workspace.MiasteczkoBazar.SklepMagiczny._Interakcja["Podpowiedź E sklep_magiczny"]
return js({ odl = (g.Character.HumanoidRootPart.Position - Q.Position).Magnitude, rybki = g:GetAttribute("Gold") })''',
    "zle": KLIENT + '''
local r = {}
r.zbroja = E("zaklnij", "__ZBROJA__")
r.brak = E("zaklnij", "K999")
r.liczba = E("zaklnij", 12345)
r.rzadkosc = E("zaklnij", "__UID__", "legendary")
r.rzadkoscTab = E("zaklnij", "__UID__", nil, { rzadkosc = "legendary" })
r.zlaAkcja = E("ulepsz", "__UID__")
r.rybki = E("stan").rybki
return js(r)''',
    "zbijRybki": SRV + '''
local zl = g:GetAttribute("Gold") or 0
local w = SG.WydajZloto:Invoke(g, { ile = zl - 60, zrodlo = "Kuznia", cel = "proba_enchantera" })
return js({ rybki = g:GetAttribute("Gold"), w = w })''',
    "zaMalo": KLIENT + 'return js(E("zaklnij", "__UID__"))',
    "oddajRybki": SRV + '''
SG.SterowanieSerwera:Invoke("przyznaj", g, { zloto = 3000, doswiadczenie = 0 })
task.wait(0.2)
return js({ rybki = g:GetAttribute("Gold") })''',
    "zaklnij1": KLIENT + '''
local przed = E("stan")
local r = E("zaklnij", "__UID__")
local ks = K("stan")
local eg = nil
for _, e in ks.egzemplarze or {} do if e.uid == "__UID__" then eg = e end end
local po = E("stan")
return js({ wynik = r, przed = przed.rybki, po = po.rybki, egz = eg and eg.zaklecie })''',
    "scenaMaga": '''local HS = game:GetService("HttpService")
task.wait(0.4)
local f = workspace:FindFirstChild("KuzniaScenka_enchanter")
local n = 0
if f then for _, d in f:GetChildren() do if d:IsA("BasePart") and (d.Name == "Krag" or d.Name == "Runa") then n += 1 end end end
local W = workspace.Kuznia
local m = workspace.NpcGra.Sygnaly.Polecenie:Invoke("stan", "sklep_magiczny")
return HS:JSONEncode({ jest = f ~= nil, krag = n, klipMaga = W:GetAttribute("KlipMaga"), mag = m,
	ostatnia = W:GetAttribute("OstatniaScenkaKlienta") })''',
    "zaloz": KLIENT + 'return js(K("zaloz", "__UID__"))',
    "mod": SRV + '''
task.wait(0.6)
local m = SK:Invoke("mod", g)
local z = SG.Modyfikatory:Invoke("czytaj", g)
return js({ kuznia = m.mod, wyslany = m.wyslany, zlozenie = z, ostatnie = workspace.Kuznia:GetAttribute("OstatnieModyfikatory") })''',
    "zaklnij2": KLIENT + 'return js(E("zaklnij", "__UID__"))',
    "ziarno": SRV + '''
task.wait(0.6)
local m1 = SG.Modyfikatory:Invoke("czytaj", g)
local r = SK:Invoke("zaklnij_ziarno", g, 5, "__UID__")
task.wait(0.4)
local m2 = SG.Modyfikatory:Invoke("czytaj", g)
local zg = SK:Invoke("zgodnosc")
return js({ zlozeniePrzed = m1 and m1.zaklecie, ziarno = r, zlozeniePo = m2 and m2.zaklecie, zgodnosc = { ok = zg.ok, n = zg.n },
	liczniki = { zaklec = workspace.Kuznia:GetAttribute("LicznikZaklec"), scenek = workspace.Kuznia:GetAttribute("LicznikScenek"),
	odmow = workspace.Kuznia:GetAttribute("LicznikOdmow") } })''',
}


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--zostaw", action="store_true", help="nie zatrzymuj Play po krokach")
    a = ap.parse_args()
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP  # noqa: E402
    wyniki, oceny = {}, []
    uid = {"__UID__": "", "__ZBROJA__": ""}

    def ocen(nazwa, warunek, opis=""):
        oceny.append((nazwa, bool(warunek), opis))
        print("  %s %s %s" % ("TAK" if warunek else "NIE", nazwa, opis[:900]))

    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, a.studio)
        stan = s.call("get_studio_state", {"studio_id": sid})["text"]
        if "Current Studio Mode: Edit" not in stan:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (ktoś gra?).\n" + stan)

        def luau(nazwa, model):
            kod = KODY[nazwa]
            for k, v in uid.items():
                kod = kod.replace(k, v)
            r = s.call("execute_luau", {"code": kod, "datamodel_type": model, "studio_id": sid}, timeout=180)
            tekst = r["text"].strip()
            try:
                v = json.loads(tekst[tekst.index("{"):]) if "{" in tekst else tekst
            except ValueError:
                v = {"blad": tekst[:2000]}
            wyniki[nazwa] = v
            return v if isinstance(v, dict) else {"blad": v}

        def js(v):
            return json.dumps(v, ensure_ascii=False)

        print("Play: start")
        s.call("start_stop_play", {"is_start": True, "studio_id": sid}, timeout=180)
        kon = ""
        try:
            for _ in range(30):
                st = s.call("get_studio_state", {"studio_id": sid})["text"]
                if "Server" in st and "Client" in st:
                    break
                time.sleep(1)
            c = luau("czekaj", "Server")
            n = luau("npc", "Client")
            ocen("E01 start", c.get("ok") and str(c.get("zgodnosc", "")).startswith("ok") and c.get("enchanter") == "RemoteFunction"
                 and c.get("scenka") and "sklep_magiczny" in (n.get("lista") or []) and n.get("klient"), js({"c": c, "n": n}))
            if not c.get("ok"):
                raise RuntimeError("serwer kuźni nie wstał")
            p = luau("przygotuj", "Server")
            uid["__UID__"], uid["__ZBROJA__"] = p.get("bron") or "", p.get("zbroja") or ""
            sk = luau("scenaKuzni", "Client")
            ocen("E02 przygotowanie", p.get("bronOk") and p.get("zbrojaOk") and (p.get("rybki") or 0) >= 1000, js(p))
            ps = luau("poScenie", "Client")
            ocen("E03 scenka kuźni", sk.get("jest") and (sk.get("sylwetka") or 0) >= 3 and (sk.get("emitery") or 0) >= 2
                 and str(sk.get("ostatnia", "")).startswith("kuznia:") and not ps.get("zostalo") and ps.get("trwa") is False,
                 js({"w_trakcie": sk, "po": ps}))
            es = luau("stan", "Client")
            prz = es.get("przedmioty") or []
            ocen("E04 Enchanter stan", es.get("ok") and len(prz) == 1 and prz[0].get("uid") == uid["__UID__"]
                 and prz[0].get("koszt") == 150 and [z.get("id") for z in es.get("zaklecia") or []] == ["trucizna", "podpalenie"]
                 and es.get("szanse") == {"common": 60, "rare": 28, "epic": 10, "legendary": 2},
                 js({"przedmioty": prz, "zaklecia": es.get("zaklecia"), "szanse": es.get("szanse"), "koszty": es.get("koszty")}))
            luau("daleko", "Server")
            zd = luau("zleDaleko", "Client")
            ocen("E05a za daleko od maga", zd.get("powod") == "za_daleko_mag", js(zd))
            dm = luau("doMaga", "Server")
            zl = luau("zle", "Client")
            oczek = {"zbroja": "tylko_bron", "brak": "nie_masz", "liczba": "nie_masz", "rzadkosc": "zle_argumenty",
                     "rzadkoscTab": "zle_argumenty", "zlaAkcja": "zla_akcja"}
            powody = {k: (zl.get(k) or {}).get("powod") for k in oczek}
            ocen("E05b odmowy", all(powody[k] == v for k, v in oczek.items()) and zl.get("rybki") == dm.get("rybki"),
                 js({"powody": powody, "teksty": {k: (zl.get(k) or {}).get("tekst") for k in oczek}, "odl": dm.get("odl"),
                     "rybki": [dm.get("rybki"), zl.get("rybki")]}))
            zb = luau("zbijRybki", "Server")
            zm = luau("zaMalo", "Client")
            od = luau("oddajRybki", "Server")
            ocen("E05c za mało Rybek", zm.get("powod") == "za_malo_rybek" and zm.get("brakuje") == 90,
                 js({"odmowa": zm, "rybki": zb.get("rybki"), "potem": od.get("rybki")}))
            z1 = luau("zaklnij1", "Client")
            sm = luau("scenaMaga", "Client")
            w1 = z1.get("wynik") or {}
            zk1 = w1.get("zaklecie") or {}
            ocen("E06 zaklnij", w1.get("ok") and zk1.get("id") in ("trucizna", "podpalenie")
                 and zk1.get("rzadkosc") in ("common", "rare", "epic", "legendary") and w1.get("poprzednie") is None
                 and (z1.get("przed") or 0) - (z1.get("po") or 0) == 150 and w1.get("koszt") == 150
                 and (z1.get("egz") or {}).get("id") == zk1.get("id"), js(z1))
            ocen("E07 scenka maga", sm.get("jest") and (sm.get("krag") or 0) >= 20 and str(sm.get("ostatnia", "")).startswith("enchanter:"),
                 js(sm))
            za = luau("zaloz", "Client")
            md = luau("mod", "Server")
            ocen("E08 założona broń → Modyfikatory", za.get("ok") and (md.get("kuznia") or {}).get("zaklecie") == zk1.get("id")
                 and (md.get("zlozenie") or {}).get("zaklecie") == zk1.get("id"),
                 js({"kuznia": md.get("kuznia"), "zaklecieZlozenia": (md.get("zlozenie") or {}).get("zaklecie"),
                     "zrodla": (md.get("zlozenie") or {}).get("zrodla"), "ostatnie": md.get("ostatnie")}))
            z2 = luau("zaklnij2", "Client")
            zi = luau("ziarno", "Server")
            pop = (z2.get("poprzednie") or {})
            zr = zi.get("ziarno") or {}
            ocen("E09 drugie zaklnij zastępuje", z2.get("ok") and pop.get("id") == zk1.get("id") and pop.get("rzadkosc") == zk1.get("rzadkosc")
                 and zi.get("zlozeniePrzed") == (z2.get("zaklecie") or {}).get("id") and zr.get("ok")
                 and (zr.get("poprzednie") or {}).get("id") == (z2.get("zaklecie") or {}).get("id")
                 and zi.get("zlozeniePo") == (zr.get("zaklecie") or {}).get("id") and (zi.get("zgodnosc") or {}).get("ok"),
                 js({"drugie": z2.get("zaklecie"), "poprzednie": pop, "ziarno": zr.get("zaklecie"), "zlozenie": [zi.get("zlozeniePrzed"), zi.get("zlozeniePo")],
                     "liczniki": zi.get("liczniki"), "zgodnosc": zi.get("zgodnosc")}))
            pk = luau("poScenie", "Client")
            ocen("E10 po scenkach pusto", not pk.get("zostalo") and pk.get("trwa") is False and (pk.get("odegrane") or 0) >= 4, js(pk))
        finally:
            kon = s.call("get_console_output", {"studio_id": sid}, timeout=60)["text"]
            if not a.zostaw:
                print("Play: stop")
                s.call("start_stop_play", {"is_start": False, "studio_id": sid}, timeout=180)
        zle = [l for l in kon.splitlines() if re.search(r"(Kuznia|Enchanter|KlientScenek|StanGracza|KowalProba|NpcGra)", l)
               and re.search(r"(?i)(error|stack|attempt to|błąd|odrzuc|infinite yield)", l)]
        ocen("E11 konsola", not zle, "\n    ".join(zle[:12]))
        wyniki["konsola_kuznia"] = [l for l in kon.splitlines() if re.search(r"Kuznia|Enchanter", l)][-40:]
        wyniki["po_stop"] = s.call("get_studio_state", {"studio_id": sid})["text"]
    wyniki["oceny"] = oceny
    tekst = json.dumps(wyniki, ensure_ascii=False, indent=1)
    nazwa = (wyniki.get("czekaj") or {}).get("gracz") if isinstance(wyniki.get("czekaj"), dict) else None
    if nazwa:  # bez nazw kont w repozytorium
        tekst = tekst.replace(nazwa, "gracz")
    with open(os.path.join(TESTY, "wynik_play_enchanter.json"), "w", encoding="utf-8") as f:
        f.write(tekst)
    ok = all(o[1] for o in oceny)
    print("WYNIK: %s (%d/%d)" % ("OK" if ok else "BŁĘDY", sum(o[1] for o in oceny), len(oceny)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
