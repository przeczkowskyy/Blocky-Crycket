#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba biżuterii w Play (D-271) — sama włącza i wyłącza Play przez tools/studio_mcp.py (znacznik próby: prawdziwy
zapis postępu nietknięty, gracz świeży w pamięci).

    python -B swiat/bizuteria/testy/proba_play.py [--studio <id>]

B01 start serwera (ZgodnoscLogiki, ReplicatedStorage/Bizuteria) · B02 klient „stan” (D-281: jedna sakwa, świeży gracz
— pula tylko Las, cena leśna) · B03 złe wejścia (stary kształt z krainą) i daleko od maga · B04 x10 przy magu (gwarancja
Epic, Rybki zabrane = koszt, sztuki z puli) · B05 „zaloz” → wpis Modyfikatory źródła bizuteria · B06 darmowa sakwa od
Strażnika · B07 konsola bez błędów. Wynik: testy/wynik_play.json.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TESTY = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TESTY)))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

H = ('local HS = game:GetService("HttpService") local Players = game:GetService("Players") '
     'local RS = game:GetService("ReplicatedStorage") local g = Players:GetPlayers()[1] '
     'local function js(v) return HS:JSONEncode(v) end ')
KL = H + ('local rf = RS:WaitForChild("Bizuteria", 10) local function w(...) task.wait(0.35) local ok, r = pcall(function(...) '
          'return rf:InvokeServer(...) end, ...) if not ok then return { ok = false, powod = "pcall", tekst = tostring(r) } end '
          'return r end ')
KODY = {
    "czekaj": H + '''
local t0 = os.clock()
while os.clock() - t0 < 60 do
	g = Players:GetPlayers()[1]
	local B = workspace:FindFirstChild("Bizuteria")
	local SG = workspace:FindFirstChild("StanGracza")
	if g and B and B:GetAttribute("Stan") == "dziala" and SG and SG:GetAttribute("SerwerStanuGotowy") == true
		and RS:FindFirstChild("Bizuteria") and g.Character and g.Character:FindFirstChild("HumanoidRootPart") then
		return js({ ok = true, zgodnosc = B:GetAttribute("ZgodnoscLogiki"), rf = RS.Bizuteria.ClassName })
	end
	task.wait(0.5)
end
return js({ ok = false })''',
    "stan": KL + '''
local s = w("stan")
local otwarte = {}
for _, k in (s.sakwa and s.sakwa.krainy) or {} do if k.odblokowana then table.insert(otwarte, k.id) end end
return js({ ok = s.ok, katalog = s.katalog and #s.katalog, sakwa = s.sakwa, otwarte = otwarte, szanse = s.szanse and #s.szanse,
	rybki = s.rybki, egz = s.egzemplarze and #s.egzemplarze, lasu = g:GetAttribute("PokonalStraznikaLasu"),
	bagna = g:GetAttribute("PokonalStraznikaBagna") })''',
    "zle": KL + '''
return js({ daleko = w("otworz", 1), staryKsztalt = w("otworz", "las", 1), zleIle = w("otworz", 3),
	zlaAkcja = w("kradnij"), nadmiar = w("otworz", 1, "legendary"), darmowaZKraina = w("darmowa", "las") })''',
    "przygotuj": H + '''
local B = workspace.Bizuteria
local M = require(B.Moduly.DaneBizuterii).mag
local k = workspace:FindFirstChild(M.kontener)
local gr = k and k:FindFirstChild(M.grupa)
local i = gr and gr:FindFirstChild("_Interakcja")
local c = i and i:FindFirstChild(M.czesc)
local p = if c then c.Position else Vector3.new(M.zapas[1], M.zapas[2], M.zapas[3])
g.Character:PivotTo(CFrame.new(p + Vector3.new(0, 3, 4)))
local SGs = workspace.StanGracza.Sygnaly.SterowanieSerwera
local n = SGs:Invoke("nagroda", g, { zloto = 4000 }, "Questy")
task.wait(0.5)
return js({ ok = true, nagroda = n, rybki = g:GetAttribute("Gold"), punkt = tostring(p) })''',
    "x10": KL + '''
local przed = g:GetAttribute("Gold")
local r = w("otworz", 10)
task.wait(0.3)
local wyn = {}
for _, x in r.wyniki or {} do table.insert(wyn, x.rzadkosc .. ":" .. x.id .. ":+" .. tostring(x.plus) .. ":" .. tostring(x.kraina)) end
return js({ ok = r.ok, powod = r.powod, tekst = r.tekst, koszt = r.koszt, zwrot = r.zwrot, przed = przed,
	po = g:GetAttribute("Gold"), rybkiOdp = r.rybki, wyniki = wyn, pierwszy = r.wyniki and r.wyniki[1] })''',
    "zaloz": KL + '''
local s = w("stan")
local e = s.egzemplarze[1]
local z = w("zaloz", e.uid)
return js({ ok = z.ok, powod = z.powod, uid = e.uid, typ = e.typ, statystyki = e.statystyki, zalozone = z.zalozone })''',
    "mod": H + '''
task.wait(0.5)
local m = workspace.StanGracza.Sygnaly.Modyfikatory:Invoke("czytaj", g)
local B = workspace.Bizuteria.Sygnaly.SterowanieSerwera:Invoke("mod", g)
return js({ zrodla = m and m.zrodla, statystyki = m and m.statystyki, biz = B })''',
    "darmowa_daj": H + '''
local B = workspace.Bizuteria.Sygnaly.SterowanieSerwera
return js(B:Invoke("daj_darmowa", g, "straznik_lasu"))''',
    "darmowa": KL + '''
local przed = g:GetAttribute("Gold")
local r = w("darmowa")
local s = w("stan")
return js({ ok = r.ok, powod = r.powod, koszt = r.koszt, darmowe = r.darmowe, przed = przed, po = g:GetAttribute("Gold"),
	wynik = r.wyniki and r.wyniki[1] and r.wyniki[1].id, sakwa = s.sakwa })''',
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
        print("  %s %s %s" % ("TAK" if warunek else "NIE", nazwa, opis[:400]))

    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, a.studio)
        stan = s.call("get_studio_state", {"studio_id": sid})["text"]
        if "Current Studio Mode: Edit" not in stan:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (ktoś gra?).\n" + stan)

        def luau(nazwa, model):
            r = s.call("execute_luau", {"code": KODY[nazwa], "datamodel_type": model, "studio_id": sid}, timeout=180)
            t = r["text"].strip()
            try:
                v = json.loads(t[t.index("{"):]) if "{" in t else {"blad": t}
            except ValueError:
                v = {"blad": t[:2000]}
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
            ocen("B01 start", c.get("ok") and str(c.get("zgodnosc", "")).startswith("ok") and c.get("rf") == "RemoteFunction",
                 json.dumps(c))
            if not c.get("ok"):
                raise RuntimeError("serwer biżuterii nie wstał")
            sn = luau("stan", "Client")
            # pula zależy od atrybutów gracza w tej próbie (świeży gracz: tylko Las)
            pula = ["las"] + (["bagno"] if sn.get("lasu") is True else []) + (["dzungla"] if sn.get("bagna") is True else [])
            ceny = {"las": 120, "bagno": 300, "dzungla": 550}
            sak = sn.get("sakwa") or {}
            ocen("B02 stan", sn.get("ok") and sn.get("katalog") == 33 and len(sak.get("krainy") or []) == 3
                 and sn.get("otwarte") == pula and sak.get("cena") == ceny[pula[-1]] and sn.get("szanse") == 5,
                 json.dumps(sn, ensure_ascii=False))
            zl = luau("zle", "Client")
            oczek = {"daleko": "za_daleko_mag", "staryKsztalt": "zle_argumenty", "zleIle": "zle_argumenty",
                     "zlaAkcja": "zla_akcja", "nadmiar": "zle_argumenty", "darmowaZKraina": "zle_argumenty"}
            pw = {k: (zl.get(k) or {}).get("powod") for k in oczek}
            ocen("B03 złe wejścia", pw == oczek, json.dumps(pw))
            pr = luau("przygotuj", "Server")
            x = luau("x10", "Client")
            rz = [w.split(":")[0] for w in x.get("wyniki") or []]
            kr = [w.split(":")[3] for w in x.get("wyniki") or []]
            ocen("B04 x10", x.get("ok") and len(rz) == 10 and any(r in ("epic", "legendary", "unique") for r in rz)
                 and all(k in pula for k in kr)
                 and x.get("koszt") == 9 * ceny[pula[-1]] - (x.get("zwrot") or 0)
                 and (x.get("przed") or 0) - (x.get("po") or 0) == x.get("koszt"),
                 json.dumps({k: x.get(k) for k in ("koszt", "zwrot", "przed", "po", "wyniki", "powod", "tekst")}, ensure_ascii=False)
                 + " | rybki po nagrodzie: %s" % pr.get("rybki"))
            zz = luau("zaloz", "Client")
            md = luau("mod", "Server")
            ocen("B05 zaloz + Modyfikatory", zz.get("ok") and "bizuteria" in (md.get("zrodla") or [])
                 and (md.get("biz") or {}).get("mod", {}).get("statystyki"),
                 json.dumps({"zaloz": zz, "mod": md}, ensure_ascii=False))
            luau("darmowa_daj", "Server")
            dm = luau("darmowa", "Client")
            ocen("B06 darmowa sakwa", dm.get("ok") and dm.get("koszt") == 0 and dm.get("przed") == dm.get("po")
                 and dm.get("darmowe") == 0, json.dumps(dm, ensure_ascii=False))
            kons = s.call("get_console_output", {"studio_id": sid}, timeout=60)["text"]
            zle = [l for l in kons.splitlines() if ("Bizuteria" in l or "SerwerBizuterii" in l) and
                   ("error" in l.lower() or "błąd" in l.lower() or "odrzuc" in l.lower())]
            ocen("B07 konsola", not zle, "; ".join(zle[:5]))
        finally:
            print("Play: stop")
            s.call("start_stop_play", {"is_start": False, "studio_id": sid}, timeout=180)
    ok = sum(1 for _n, w, _o in oceny if w)
    with open(os.path.join(TESTY, "wynik_play.json"), "w", encoding="utf-8") as f:
        json.dump({"kiedy": time.strftime("%Y-%m-%d %H:%M"), "zaliczone": "%d/%d" % (ok, len(oceny)),
                   "oceny": [{"krok": n, "ok": w, "opis": o} for n, w, o in oceny], "dane": wyniki}, f, ensure_ascii=False, indent=1)
    print("Wynik: %d/%d" % (ok, len(oceny)))
    return 0 if ok == len(oceny) else 1


if __name__ == "__main__":
    sys.exit(main())
