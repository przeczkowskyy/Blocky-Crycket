# -*- coding: utf-8 -*-
"""Próba zapisu wybranej prędkości walki (D-291, Karol 16.12.2026 „tak”) — na MAGAZYNIE PRÓBY, nigdy na prawdziwym zapisie.

    python -B tools/proba_tempa_zapisu.py <folder wyników POZA repo> [--studio <id>]
    python -B tools/proba_tempa_zapisu.py --sprawdz      # bez Studio: parsuje kawałki Luau (luau_mini)

Wyjście z gry i ponowne wejście symulują dwa Play na magazynie próby (jak swiat/stan_gracza/testy/proba_zapisu.py):
Play idzie przez tools/studio_mcp.py → tools/zapis_prob.py (znacznik próby), przed Play znacznik magazynu próby
(zapis_prob.kod_magazynu). Rekord próby jest kasowany na początku i na końcu. Wyniki (z identyfikatorem gracza) — poza repo.
Warunki (tryb Edit): zbudowane StanGracza (zbuduj.py), w Studio AutoWalka i OdtwarzaczWalki2 z tym tempem.

LISTA KONTROLNA:
  T00 Edit: StanGracza, AutoWalka, OdtwarzaczWalki2 (z tempoNaStart) są; rekord próby skasowany
  T01 Play 1 na magazynie próby (ZapisMagazyn …_Studio_Proba); drzewko „odblokowało” ×3 (ST_BattleSpeed = 2)
  T02 klient prosi: ×4 → „zablokowane”, ×2.5 → „zle_tempo”, ×3 → ok
  T03 serwer: atrybut TempoWalki 3, pakiet „autowalka” w profilu ma t = 3; następna walka ruszy z ×3 (tempoNaStart)
  T04 Stop → rekord w magazynie próby ma pakiety.autowalka.t = 3
  T05 Play 2: TempoWalki wróciło (3); bez drzewka walka rusza z ×1, z ×2 odblokowanym z ×2, z ×3 i ×4 — z ×3
  T06 sprzątanie: rekord próby skasowany; konsola bez błędów AutoWalka / OdtwarzaczWalki2
"""
import json
import os
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
STAN = os.path.join(REPO, "swiat", "stan_gracza")
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "tools", "walka"), TU, STAN):
    if _s in sys.path:
        sys.path.remove(_s)
    sys.path.insert(0, _s)  # STAN na początku: jego dane.py i zbuduj.py
import dane as DANE  # noqa: E402
import zbuduj as ZB  # noqa: E402
import zapis_prob as ZP  # noqa: E402

D = DANE.aktualny()[1]
G = D["zapis"]
MAGAZYN_PROBY = G["magazyn"] + G["przyrostek_studio"] + G["proba"]["przyrostek"]

H = 'local H = game:GetService("HttpService") '
GR = 'local gracz = game:GetService("Players"):GetPlayers()[1] '
KS = 'local s = workspace:FindFirstChild("StanGracza") '
MOD = 'local Od = require(workspace:WaitForChild("TestWalki2"):WaitForChild("Moduly"):WaitForChild("OdtwarzaczWalki2")) '
KOD = {
    "edit": H + ('local o = {} local s = workspace:FindFirstChild("StanGracza") o.StanGracza = s ~= nil '
                 'local sv = game:GetService("ServerScriptService"):FindFirstChild("Server") '
                 'local a = sv and sv:FindFirstChild("AutoWalka") '
                 'o.AutoWalka = a ~= nil and string.find(a.Source, "tempoOdblokowane", 1, true) ~= nil '
                 'local t = workspace:FindFirstChild("TestWalki2") local m = t and t:FindFirstChild("Moduly") '
                 'local od = m and m:FindFirstChild("OdtwarzaczWalki2") '
                 'o.Odtwarzacz = od ~= nil and string.find(od.Source, "tempoNaStart", 1, true) ~= nil '
                 'return H:JSONEncode(o)'),
    "gotowy_klient": 'local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)',
    "wczytany": H + GR + KS + ('if not gracz or not s then return H:JSONEncode({ brak = true }) end '
                               'return H:JSONEncode({ w = gracz:GetAttribute("StanGraczaWczytany"), '
                               'gotowy = s:GetAttribute("SerwerStanuGotowy"), magazyn = s:GetAttribute("ZapisMagazyn"), '
                               'stan = s:GetAttribute("ZapisStan") })'),
    "drzewko": GR + 'gracz:SetAttribute("ST_BattleSpeed", %s) return "ok"',
    "serwer": H + GR + KS + ('local d = s.Sygnaly.DanePakietu:Invoke("czytaj", gracz, "autowalka") '
                             'return H:JSONEncode({ tempo = gracz:GetAttribute("TempoWalki"), '
                             'st = gracz:GetAttribute("ST_BattleSpeed"), t = type(d) == "table" and d.t or nil })'),
    "prosba": H + ('local f = game:GetService("ReplicatedStorage"):WaitForChild("AutoWalkaZdalna", 10) local w = {} '
                   'for _, n in { %s } do local ok, r = pcall(function() return f:InvokeServer("tempo", n) end) '
                   'table.insert(w, if ok then r else { blad = tostring(r) }) task.wait(0.35) end '
                   'return H:JSONEncode(w)'),
    "klient": H + MOD + ('local p = game:GetService("Players").LocalPlayer '
                         'return H:JSONEncode({ tempo = p:GetAttribute("TempoWalki"), st = p:GetAttribute("ST_BattleSpeed"), '
                         'start = Od.tempoNaStart(nil) })'),
}
# odczyt rekordu z magazynu PRÓBY (tryb Edit) — tylko pakiet autowalka, nic nie zapisuje
KOD_REKORDU = ZB.NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", str(ZB.MIEJSCE)) + r'''
local nazwa = "__MAGAZYN__"
if not string.find(nazwa, "_Studio_Proba", 1, true) then
	return "STOP: tylko magazyn próby"
end
local uid = game:GetService("StudioService"):GetUserId()
local ok, r = pcall(function()
	return game:GetService("DataStoreService"):GetDataStore(nazwa):GetAsync("__KLUCZ__" .. tostring(uid))
end)
if not ok then
	return "STOP: " .. tostring(r)
end
local p = type(r) == "table" and type(r.profil) == "table" and r.profil or {}
local a = type(p.pakiety) == "table" and p.pakiety.autowalka or nil
return game:GetService("HttpService"):JSONEncode({ jest = r ~= nil, t = type(a) == "table" and a.t or nil })
'''.replace("__MAGAZYN__", MAGAZYN_PROBY).replace("__KLUCZ__", G["klucz"])


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def sprawdz_kod():
    import luau_mini as LM
    kawalki = dict(KOD)
    kawalki["drzewko"] = KOD["drzewko"] % "2"
    kawalki["prosba"] = KOD["prosba"] % "4, 2.5, 3"
    kawalki["rekord"] = KOD_REKORDU
    kawalki["zp_magazyn"] = ZP.kod_magazynu(None)
    bledy = []
    for n, k in kawalki.items():
        try:
            LM.Parser(k, n, LM.Interpreter()).program()
        except LM.BladSkladni as e:
            bledy.append("%s: %s" % (n, e))
    print("sprawdz: %d kawałków Luau, %s" % (len(kawalki), "OK" if not bledy else "BŁĘDY:\n  " + "\n  ".join(bledy)))
    return 1 if bledy else 0


def main():
    argv = sys.argv[1:]
    if "--sprawdz" in argv:
        return sprawdz_kod()
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    wyj = os.path.abspath(argv[0])
    try:
        w_repo = os.path.commonpath([os.path.normcase(wyj), os.path.normcase(REPO)]) == os.path.normcase(REPO)
    except ValueError:
        w_repo = False
    if w_repo:
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402

    WYNIKI, LISTA = {}, []

    def zapisz(k, v):
        WYNIKI[k] = v
        with open(os.path.join(wyj, "wyniki_tempa.json"), "w", encoding="utf-8") as f:
            json.dump(WYNIKI, f, ensure_ascii=False, indent=1)

    def punkt(kod, ok, opis):
        LISTA.append((kod, "OK" if ok else "BŁĄD", opis))
        log("%s %s — %s" % (kod, LISTA[-1][1], opis))
        with open(os.path.join(wyj, "lista_tempa.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join("%s %-4s %s" % x for x in LISTA) + "\n")

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, studio)

        def call(n, a=None, timeout=None):
            d = dict(a or {})
            d["studio_id"] = sid
            return s.call(n, d, timeout=timeout)

        def luau(kod, dm, proby=3):
            for i in range(proby):
                try:
                    r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
                    if r["is_error"]:
                        raise StudioError(r["text"][:800])
                    return r["text"].strip()
                except Exception as e:  # noqa: BLE001
                    if i == proby - 1:
                        raise
                    log("luau: ponawiam po błędzie:", str(e)[:200])
                    time.sleep(5)

        def js(kod, dm="Server"):
            w = json.loads(luau(kod, dm))
            return {} if w == [] else w

        def tryb():
            return call("get_studio_state")["text"]

        def czekaj_na(warunek, limit, co=0.5):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    w = warunek()
                except Exception:  # noqa: BLE001
                    w = None
                if w:
                    return w
                time.sleep(co)
            return None

        def kasuj_rekord(limit=90):
            """Kasuje rekord próby; po Stop zapis wyjścia trzyma sesję chwilę („świeża sesja”) — ponawia co 5 s."""
            t0, r = time.time(), ""
            while time.time() - t0 < limit:
                r = luau(ZB.NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", str(ZB.MIEJSCE))
                         + ZB.kod_zapisu(D, kasuj=True, proba=True), "Edit")
                if "świeża sesja" not in r:
                    return r
                time.sleep(5)
            return r

        def rekord(limit=60):
            t0, w = time.time(), {}
            while time.time() - t0 < limit:
                w = json.loads(luau(KOD_REKORDU, "Edit"))
                if isinstance(w, dict) and w.get("t") is not None:
                    return w
                time.sleep(5)
            return w

        def play():
            w = luau(ZP.kod_magazynu(None), "Edit")
            if w != "OK":
                sys.exit("STOP: nie ustawiłem magazynu próby (%s)" % w)
            log("Play:", call("start_stop_play", {"is_start": True})["text"][:60])
            czekaj_na(lambda: "Client" in tryb() and luau(KOD["gotowy_klient"], "Client") == "true", 90, 1.0)
            w = czekaj_na(lambda: (lambda w: w if w.get("gotowy") and w.get("w") is not False else None)(
                js(KOD["wczytany"])), 90, 0.5) or {}
            if not str(w.get("magazyn") or "").endswith(G["proba"]["przyrostek"]):
                stop()
                sys.exit("STOP: gra nie pracuje na magazynie próby (%s) — przerywam" % w.get("magazyn"))
            return w

        def stop():
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:60])
            czekaj_na(lambda: "Current Studio Mode: Edit" in tryb(), 60, 1.0)
            time.sleep(1.0)

        def klient_start(st):
            luau(KOD["drzewko"] % st, "Server")
            time.sleep(1.0)
            return js(KOD["klient"], "Client")

        if "Current Studio Mode: Edit" not in tryb():
            sys.exit("Studio nie jest w trybie Edit — ta próba sama włącza Play")
        edit = js(KOD["edit"], "Edit")
        zapisz("edit", edit)
        kas = kasuj_rekord()
        zapisz("kasuj_przed", kas)
        punkt("T00", all(edit.get(k) for k in ("StanGracza", "AutoWalka", "Odtwarzacz")) and not kas.startswith("STOP"),
              "Edit %s; rekord próby: %s" % (edit, kas[:60]))
        if not all(edit.get(k) for k in ("StanGracza", "AutoWalka", "Odtwarzacz")):
            sys.exit("STOP: brak wdrożonych skryptów")
        try:
            w1 = play()
            zapisz("play1", w1)
            luau(KOD["drzewko"] % "2", "Server")
            time.sleep(1.5)
            sv0 = js(KOD["serwer"])
            punkt("T01", sv0.get("st") == 2, "Play 1, magazyn %s, ST_BattleSpeed %s" % (w1.get("magazyn"), sv0.get("st")))
            pr = js(KOD["prosba"] % "4, 2.5, 3", "Client")
            zapisz("prosby", pr)
            ok2 = (len(pr) == 3 and pr[0].get("powod") == "zablokowane" and pr[1].get("powod") == "zle_tempo"
                   and pr[2].get("ok") is True and pr[2].get("tempo") == 3)
            punkt("T02", ok2, "×4 %s, ×2.5 %s, ×3 %s" % tuple(
                (p.get("powod") or ("ok" if p.get("ok") else p.get("blad"))) for p in (pr + [{}] * 3)[:3]))
            time.sleep(0.8)
            sv = js(KOD["serwer"])
            kl = js(KOD["klient"], "Client")
            zapisz("po_wyborze", {"serwer": sv, "klient": kl})
            punkt("T03", sv.get("tempo") == 3 and sv.get("t") == 3 and kl.get("tempo") == 3 and kl.get("start") == 3,
                  "TempoWalki %s, pakiet t %s, klient widzi %s, walka ruszy z ×%s" % (
                      sv.get("tempo"), sv.get("t"), kl.get("tempo"), kl.get("start")))
        finally:
            stop()
        rk = rekord()
        zapisz("rekord", rk)
        punkt("T04", rk.get("jest") and rk.get("t") == 3, "rekord po wyjściu: pakiety.autowalka.t = %s" % rk.get("t"))
        try:
            w2 = play()
            zapisz("play2", w2)
            time.sleep(1.5)
            sv2 = js(KOD["serwer"])
            starty = {st: klient_start(st) for st in (0, 1, 2, 3)}
            zapisz("play2_starty", {"serwer": sv2, "starty": {str(k): v for k, v in starty.items()}})
            oczek = {0: 1, 1: 2, 2: 3, 3: 3}
            ok5 = sv2.get("tempo") == 3 and all(starty[k].get("tempo") == 3 and starty[k].get("start") == v
                                               for k, v in oczek.items())
            punkt("T05", ok5, "po wejściu TempoWalki %s; start walki przy ×1/×2/×3/×4 odblokowanym: %s" % (
                sv2.get("tempo"), "/".join("×%s" % starty[k].get("start") for k in (0, 1, 2, 3))))
        finally:
            stop()
        kas2 = kasuj_rekord()
        zapisz("kasuj_po", kas2)
        kons = ""
        try:
            kons = call("get_console_output")["text"]
        except Exception as e:  # noqa: BLE001
            kons = "brak konsoli: %s" % e
        bledy = [ln for ln in kons.splitlines() if ("AutoWalka" in ln or "OdtwarzaczWalki2" in ln)
                 and ("rror" in ln or "błąd" in ln.lower())]
        zapisz("konsola_bledy", bledy)
        punkt("T06", not kas2.startswith("STOP") and not bledy,
              "rekord próby: %s; błędów w konsoli: %d" % (kas2[:50], len(bledy)))
    zle = [x for x in LISTA if x[1] != "OK"]
    log("WYNIK: %d/%d OK" % (len(LISTA) - len(zle), len(LISTA)))
    return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())
