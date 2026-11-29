# -*- coding: utf-8 -*-
"""Próba przejścia pieszo z miasteczka do Lasu przez Bramę Leśną (D-170, 29.11.2026) w Roblox Studio — jeden Play na
MAGAZYNIE PRÓBY (nigdy prawdziwy zapis człowieka; rekord kasowany na początku i na końcu):

    python -B swiat/brama_klodka/testy/proba_przejscia.py <folder wyników POZA repo> [--studio <id>] [--bez-zrzutow]

Lista: P01 serwer bramy, cutscenka i klient gotowe; P02 zamknięta brama: marsz na wschód zatrzymuje się na wrotach;
P03 przy zamkniętej bramie cutscenka Lasu nie rusza (gracz stoi jeszcze w miasteczku); P04 klucz i otwarcie (haczyk
„wcisnij” = przytrzymanie E), scenka do końca, brama otwarta; P05 marsz od bramy na Polanę Przybycia: postać przechodzi
korytarzem, cutscenka pierwszego wejścia rusza dopiero za bramą i kończy się, gracz stoi w Lesie; P06 z Lasu z powrotem
do miasteczka pieszo; P07 Teleport do Lasu (uchwyt PrzeniesDoLasu) działa jak dotąd; P08 konsola bez błędów pakietów.
Zrzuty: 01 widok z otwartej bramy w korytarz, 02 korytarz i brama Pniaków, 03 z Lasu na bramę miasteczka.
Wyniki (wyniki.json, lista.txt, zrzuty jpg) idą do folderu poza repo (logi mogą mieć nazwę konta — nie kopiować do repo).
"""
import importlib.util
import io
import json
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
_spec = importlib.util.spec_from_file_location("proba_bramy", os.path.join(TU, "proba_play.py"))
PB = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PB)                       # KOD, REKORD, magazyn próby i stan gracza — wspólne z próbą bramy
KOD, ZB, ZP, DS, G, D = PB.KOD, PB.ZB, PB.ZP, PB.DS, PB.G, PB.D

GR = PB.GR
H = PB.H
KOD2 = {
    "cutscenka": H + GR + ('local c = workspace:FindFirstChild("CutscenkaBiomu") if not c or not gracz then return "{}" end '
                           'local o = c.Sygnaly.SterowanieCutscenki:Invoke("gracz", gracz.Name) '
                           'local r = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart") '
                           'return H:JSONEncode({ gotowy = c:GetAttribute("SerwerGotowy"), faza = o and o.faza, biom = o and o.biom, '
                           'widzial = o and o.widziane and o.widziane.las, x = r and r.Position.X, z = r and r.Position.Z })'),
    "zapomnij": GR + ('local c = workspace:FindFirstChild("CutscenkaBiomu") '
                      'return tostring(c and c.Sygnaly.SterowanieCutscenki:Invoke("zapomnij", gracz.Name, "las"))'),
    "idz": ('local lp = game:GetService("Players").LocalPlayer local h = lp.Character and lp.Character:FindFirstChildOfClass("Humanoid") '
            'if h then h:MoveTo(Vector3.new(%s, 0, %s)) end return tostring(h ~= nil)'),
    "pozycja": ('local H = game:GetService("HttpService") local lp = game:GetService("Players").LocalPlayer '
                'local r = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart") '
                'return H:JSONEncode({ x = r and r.Position.X, y = r and r.Position.Y, z = r and r.Position.Z, '
                'kamera = tostring(workspace.CurrentCamera.CameraType), kotwica = r and r.Anchored })'),
    "kamera": ('local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Scriptable c.FieldOfView = 62 '
               'c.CFrame = CFrame.lookAt(Vector3.new(%s, %s, %s), Vector3.new(%s, %s, %s)) return "ok"'),
    "zamknij_wybor": ('local lp = game:GetService("Players").LocalPlayer local g = lp.PlayerGui:FindFirstChild("ClassSelect") '
                      'if g then g.Enabled = false end local hud = lp.PlayerGui:FindFirstChild("HUD") if hud then hud.Enabled = true end '
                      'workspace.CurrentCamera.CameraType = Enum.CameraType.Custom return "ok"'),
    "teleport": H + GR + ('local f = workspace.LasPasGra.Sygnaly.PrzeniesDoLasu local ok, w = pcall(function() return f:Invoke(gracz) end) '
                          'task.wait(1.0) local r = gracz.Character.HumanoidRootPart '
                          'return H:JSONEncode({ ok = ok, wynik = tostring(w), x = r.Position.X, z = r.Position.Z })'),
}
WROTA_X, POLANA_X = 1058.5, 1114.0


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8", errors="replace")
    wyj = os.path.abspath(argv[0])
    try:
        w_repo = os.path.commonpath([os.path.normcase(wyj), os.path.normcase(REPO)]) == os.path.normcase(REPO)
    except ValueError:
        w_repo = False
    if w_repo:
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    bez_zrzutow = "--bez-zrzutow" in argv
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    from PIL import Image  # noqa: E402

    WYNIKI, LISTA = {}, []

    def zapisz(k, v):
        WYNIKI[k] = v
        with open(os.path.join(wyj, "wyniki.json"), "w", encoding="utf-8") as f:
            json.dump(WYNIKI, f, ensure_ascii=False, indent=1)

    def punkt(kod, ok, opis):
        LISTA.append((kod, "OK" if ok is True else ("BŁĄD" if ok is False else "?"), opis))
        log("%s %s — %s" % (kod, LISTA[-1][1], opis))
        with open(os.path.join(wyj, "lista.txt"), "w", encoding="utf-8") as f:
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
                    time.sleep(3)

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

        def rekord_proby(kasuj=False):
            if kasuj:
                return luau(ZB.NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", str(ZB.MIEJSCE)) + ZB.kod_zapisu(DS, kasuj=True, proba=True), "Edit")
            return ""

        def zrzut(nazwa):
            if bez_zrzutow:
                return
            luau(KOD["ukryj_gui"], "Client")
            # od 29.11 przy bramie stoi król — tu scenka króla nie ma ruszać sama (próbuje jej testy/proba_krola.py)
            luau('local K = workspace:FindFirstChild("BramaKlodka") if K then K:SetAttribute("KrolBezScenki", true) end return "ok"', "Client")
            subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "studio_okno.py"), "--na-wierzch"], capture_output=True)
            time.sleep(0.6)
            try:
                r = call("screen_capture", {"capture_id": "przejscie_" + nazwa}, timeout=60)
            except StudioError as e:
                log("zrzut %s: brak odpowiedzi (%s)" % (nazwa, str(e)[:80]))
                return
            if r["is_error"] or not r.get("images"):
                log("zrzut %s: BŁĄD %s" % (nazwa, r["text"][:120]))
                return
            im = Image.open(io.BytesIO(r["images"][0])).convert("RGB")
            if im.width > 1280:
                im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
            im.save(os.path.join(wyj, nazwa + ".jpg"), "JPEG", quality=85)
            log("zrzut", nazwa)

        def klawisze(lista):
            akcje = [{"action": a, "key_code": v} if a != "wait" else {"action": "wait", "wait_time_ms": v} for a, v in lista]
            r = call("user_keyboard_input", {"actions": akcje, "datamodel_type": "Client"}, timeout=120)
            return r["text"][:100]

        def marsz(x, z, limit, zatrzymaj_przy_cutscence=False):
            """MoveTo co 2 s (MoveTo wygasa po 8 s), próbki pozycji i fazy cutscenki co 0,3 s."""
            probki, t0, ost = [], time.time(), -9.0
            while time.time() - t0 < limit:
                if time.time() - ost > 2.0:
                    luau(KOD2["idz"] % (x, z), "Client")
                    ost = time.time()
                p = js(KOD2["pozycja"], "Client")
                c = js(KOD2["cutscenka"])
                probki.append({"t": round(time.time() - t0, 2), "x": p.get("x"), "z": p.get("z"), "faza": c.get("faza"),
                               "kamera": p.get("kamera")})
                if zatrzymaj_przy_cutscence and c.get("faza") not in (None, "brak"):
                    break
                if p.get("x") is not None and abs(p["x"] - x) < 1.5 and abs(p["z"] - z) < 1.5:
                    break
                time.sleep(0.3)
            return probki

        def czekaj_koniec_cutscenki(limit=40):
            return czekaj_na(lambda: (lambda c, p: c if c.get("faza") in (None, "brak") and p.get("kamera") == "Enum.CameraType.Custom"
                                      and not p.get("kotwica") else None)(js(KOD2["cutscenka"]), js(KOD2["pozycja"], "Client")), limit, 0.8)

        if "Current Studio Mode: Edit" not in tryb():
            sys.exit("Studio nie jest w trybie Edit — ta próba sama włącza Play")
        edit = js(KOD["edit"], "Edit")
        zapisz("edit", edit)
        if not all(edit.get(n) for n in ("StanGracza", "MiasteczkoBazar", "MiasteczkoBazarGra", "BramaKlodka", "Skrzydla")):
            sys.exit("STOP: brakuje kontenerów: %s" % edit)
        zapisz("rekord_na_start", rekord_proby(kasuj=True))
        w = luau(ZP.kod_magazynu(None), "Edit")
        if w != "OK":
            sys.exit("STOP: nie ustawiłem magazynu próby (%s)" % w)
        log("Play:", call("start_stop_play", {"is_start": True})["text"][:60])
        try:
            czekaj_na(lambda: "Client" in tryb() and luau(KOD["gotowy_klient"], "Client") == "true", 90, 1.0)
            sv = czekaj_na(lambda: (lambda w: w if w.get("gotowa") and w.get("gotowy") else None)(js(KOD["serwer"])), 90, 0.7) or {}
            cu = czekaj_na(lambda: (lambda c: c if c.get("gotowy") else None)(js(KOD2["cutscenka"])), 30, 0.7) or {}
            kl = js(KOD["klient"], "Client")
            punkt("P01", bool(sv.get("gotowy")) and bool(cu.get("gotowy")) and bool(kl.get("gotowy")) and not sv.get("otwarta"),
                  "serwer bramy %s, cutscenka %s, klient %s, nowy profil: otwarta %s" % (sv.get("gotowy"), cu.get("gotowy"), kl.get("gotowy"), sv.get("otwarta")))
            luau(KOD["ukryj_nazwe"], "Server")
            luau(KOD["ukryj_gui"], "Client")
            # od 29.11 przy bramie stoi król — tu scenka króla nie ma ruszać sama (próbuje jej testy/proba_krola.py)
            luau('local K = workspace:FindFirstChild("BramaKlodka") if K then K:SetAttribute("KrolBezScenki", true) end return "ok"', "Client")
            time.sleep(3)
            subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "studio_okno.py"), "--na-wierzch"], capture_output=True)
            time.sleep(0.8)
            wk = js(KOD["wybor_klasy"], "Client")
            for _ in range(10):
                if not wk.get("ekran") and wk.get("klasa") and wk.get("rasa") and wk.get("hud"):
                    break
                klawisze([("keyPress", "Return")])
                time.sleep(1.6)
                wk = js(KOD["wybor_klasy"], "Client")
            if not wk.get("klasa"):
                luau(KOD["zmien_klase"], "Client")
                time.sleep(2)
            wk = js(KOD["wybor_klasy"], "Client")
            if wk.get("ekran"):           # klawisze nie doszły (okno bez fokusu): ekran wyboru zamknięty haczykiem próby
                luau(KOD2["zamknij_wybor"], "Client")
                time.sleep(1.0)
                wk = dict(js(KOD["wybor_klasy"], "Client"), awaryjnie=True)
            zapisz("wybor_postaci", wk)
            log("wybór postaci:", wk)

            # --- zamknięta brama: marsz na wschód z placu
            luau(KOD["stan_na"] % (1049.0, -700.0, 1049.0, -700.0), "Server")
            time.sleep(1.0)
            pr = marsz(1080.0, -700.0, 6.0)
            zapisz("p02_marsz_zamknieta", pr)
            xmax = max((p["x"] or 0) for p in pr)
            punkt("P02", xmax < WROTA_X - 0.4, "zamknięta brama: najdalej x = %.2f (wrota na x %.1f)" % (xmax, WROTA_X))
            time.sleep(1.5)
            c = js(KOD2["cutscenka"])
            zapisz("p03_cutscenka_przy_zamknietej", c)
            ruszyla = any(p["faza"] not in (None, "brak") for p in pr) or c.get("faza") not in (None, "brak") or bool(c.get("widzial"))
            punkt("P03", not ruszyla, "przy zamkniętej bramie (x %.2f) cutscenka Lasu: faza %s, widział %s" % (xmax, c.get("faza"), c.get("widzial")))
            if ruszyla:
                czekaj_koniec_cutscenki()
                log("zapomnij:", luau(KOD2["zapomnij"], "Server"))

            # --- klucz i otwarcie (jak przytrzymanie E), scenka do końca
            # od 29.11 klucz daje król (scenka — testy/proba_krola.py); tu klucz haczykiem serwera
            luau('local K = workspace:FindFirstChild("BramaKlodka") local g = game:GetService("Players"):GetPlayers()[1] '
                 'K.Sygnaly.SterowanieSerwera:Invoke("dajKlucz", g) return "ok"', "Server")
            czekaj_na(lambda: js(KOD["serwer"]).get("klucz") is True, 40, 0.5)
            luau(KOD["pod_brame"], "Server")
            time.sleep(1.2)
            czekaj_na(lambda: js(KOD["klient"], "Client").get("st", {}).get("prompt"), 10, 0.5)
            log("wcisnij:", luau(KOD["wcisnij"], "Client"))
            czekaj_na(lambda: js(KOD["serwer"]).get("otwarta") is True, 15, 0.5)
            koniec = czekaj_na(lambda: (lambda k: k if k.get("zagrana") and not k.get("st", {}).get("scena")
                                        and k.get("kamera") == "Enum.CameraType.Custom" else None)(js(KOD["klient"], "Client")), 30, 0.6) or {}
            sv = js(KOD["serwer"])
            zapisz("p04_po_otwarciu", {"serwer": sv, "klient": koniec})
            punkt("P04", sv.get("otwarta") is True and bool(koniec), "brama otwarta %s, scenka zagrana i kamera wróciła %s" % (sv.get("otwarta"), bool(koniec)))

            # --- marsz z bramy do Lasu
            luau(KOD["stan_na"] % (1052.0, -700.0, 1052.0, -700.0), "Server")
            time.sleep(1.2)
            luau(KOD2["kamera"] % (1047.0, 8.0, -700.0, 1080.0, 4.0, -700.0), "Client")
            time.sleep(1.0)
            zrzut("01_z_bramy_w_korytarz")
            luau(KOD["kamera_domyslna"], "Client")
            pr1 = marsz(POLANA_X + 2.0, -700.0, 12.0, zatrzymaj_przy_cutscence=True)
            start = next((p for p in pr1 if p["faza"] not in (None, "brak")), None)
            log("cutscenka ruszyła przy:", start)
            if start:
                koniec_c = czekaj_koniec_cutscenki(45)
            else:
                koniec_c = None
            pr2 = marsz(POLANA_X + 2.0, -700.0, 10.0)
            p = js(KOD2["pozycja"], "Client")
            c = js(KOD2["cutscenka"])
            zapisz("p05_marsz", {"do_cutscenki": pr1, "po_cutscence": pr2, "start": start, "cutscenka_po": c, "pozycja": p})
            x_start = start["x"] if start and start.get("x") is not None else None
            punkt("P05", bool(start) and x_start is not None and x_start > WROTA_X and bool(koniec_c) and bool(c.get("widzial"))
                  and (p.get("x") or 0) > POLANA_X - 3 and abs((p.get("z") or 0) + 700) < 6,
                  "cutscenka ruszyła przy x %s (za wrotami %.1f), skończyła się %s, widział %s; postać w Lesie x %.1f z %.1f" % (
                      ("%.1f" % x_start) if x_start else None, WROTA_X, bool(koniec_c), c.get("widzial"), p.get("x") or 0, p.get("z") or 0))
            luau(KOD2["kamera"] % (1075.0, 6.5, -700.0, 1104.0, 5.0, -700.0), "Client")
            time.sleep(1.0)
            zrzut("02_korytarz_i_brama_pniakow")
            luau(KOD2["kamera"] % (1108.0, 7.0, -701.0, 1058.5, 5.0, -700.0), "Client")
            time.sleep(1.0)
            zrzut("03_z_lasu_na_brame_miasteczka")
            luau(KOD["kamera_domyslna"], "Client")

            # --- z powrotem pieszo do miasteczka
            pr3 = marsz(1040.0, -700.0, 12.0)
            p = js(KOD2["pozycja"], "Client")
            zapisz("p06_powrot", pr3)
            punkt("P06", (p.get("x") or 9999) < 1045, "z Lasu do miasteczka pieszo: postać na x %.1f" % (p.get("x") or 0))

            # --- Teleport do Lasu jak dotąd
            t = js(KOD2["teleport"])
            zapisz("p07_teleport", t)
            punkt("P07", t.get("ok") is True and abs((t.get("x") or 0) - POLANA_X) < 4 and abs((t.get("z") or 0) + 700) < 4,
                  "uchwyt PrzeniesDoLasu: %s, postać w x %.1f z %.1f (Polana %.0f)" % (t.get("ok"), t.get("x") or 0, t.get("z") or 0, POLANA_X))
            time.sleep(1.0)
            r = call("get_console_output", {}, timeout=60)
            linie = [l for l in r["text"].splitlines() if any(k in l for k in ("[BramaKlodka]", "[LasPasGra]", "[CutscenkaBiomu]", "[MiasteczkoBazarGra]"))
                     and any(k in l.lower() for k in ("error", "błąd", "blad", "warn", "stack"))]
            zapisz("p08_konsola", len(linie))
            punkt("P08", not linie, "konsola: %d linii z błędami lub ostrzeżeniami pakietów%s" % (len(linie), (" — " + linie[0][:160]) if linie else ""))
        finally:
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:60])
            czekaj_na(lambda: "Current Studio Mode: Edit" in tryb(), 60, 1.0)
            time.sleep(2.0)
            try:
                zapisz("rekord_na_koniec", rekord_proby(kasuj=True))
            except Exception as e:  # noqa: BLE001
                log("kasowanie rekordu próby:", str(e)[:200])
            log("tryb:", tryb()[:80])
    ok = all(x[1] == "OK" for x in LISTA)
    log("WYNIK: %d/%d OK" % (sum(1 for x in LISTA if x[1] == "OK"), len(LISTA)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
