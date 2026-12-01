# -*- coding: utf-8 -*-
"""Teleport do punktów w krainie (D-175, 30.11.2026) — próba w Roblox Studio (tryb Play). Sama włącza i wyłącza Play
(przez tools/studio_mcp.py, więc ze znacznikiem próby: prawdziwy zapis gracza nietknięty); niczego nie zapisuje w miejscu.

    python -B swiat/teleport_chmury/testy/proba_punktow.py <folder wyników POZA repo> [--studio <id>] [--bez-zrzutow]

  P01 odblokowanie pieszo: świeży gracz ma w Lesie tylko Start; postać w kole strefy Shroomling (m1) → po 2 s m1 otwarty
  P02 zapis: StanGracza/Sygnaly/DanePakietu("czytaj", gracz, "TeleportChmury") ma punkty.las.m1 = true
  P03 przejście w chmurach: wybór Lasu → faza wyboru punktu, chorągiewki (6), zrzut
  P04 zamknięty punkt (t1 — Forest Troll) tylko potrząsa (odmowy +1), faza zostaje
  P05 „wróć” z chorągiewek → znów wybór krain; ponowny wybór Lasu → chorągiewki
  P06 wybór m1 → postać przy punkcie lądowania m1 (≤ 6 st), przejście kończy się sprzątnięte
  P07 serwer: przenies do zamkniętego punktu → odmowa „punkt_zamkniety”
  P08 wszystkie punkty trzech krain (po „odwiedz wszystkie”): przeniesienie ok, postać ≤ 6 st od punktu, zrzut z kamery
      za plecami (plansza w folderze wyników)
"""
import io
import json
import os
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

HRP = 'local hrp = game:GetService("Players"):GetPlayers()[1].Character.HumanoidRootPart '
J = ('local H = game:GetService("HttpService") local function J(v) local t = typeof(v) if t == "Vector3" then return { v.X, v.Y, v.Z } '
     'elseif t == "table" then local o = {} local tab = false for a, b in v do tab = true o[tostring(a)] = J(b) end '
     'if #v > 0 then o = {} for i, b in ipairs(v) do o[i] = J(b) end end return o '
     'elseif t == "Instance" then return v:GetFullName() end return v end ')
SERWER = 'local k = workspace:FindFirstChild("TeleportChmury") local f = k.Sygnaly.SterowanieSerwera '
KLIENT = 'local k = workspace:FindFirstChild("TeleportChmury") local f = k.Sygnaly.SterowanieKlienta '


def dane_punktow():
    sys.path.insert(0, PAKIET)
    import zbuduj  # noqa: E402
    with open(zbuduj.DANE_JSON, encoding="utf-8") as f:
        dane = json.load(f)
    punkty, bledy = zbuduj.punkty_krain(dane)
    if bledy:
        sys.exit("dane punktów: " + "; ".join(bledy))
    return punkty


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    wyj = os.path.abspath(argv[0])
    if os.path.normcase(wyj).startswith(os.path.normcase(REPO)):
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    zrzuty = "--bez-zrzutow" not in argv
    os.makedirs(wyj, exist_ok=True)
    PUNKTY = dane_punktow()
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    from PIL import Image  # noqa: E402
    LISTA, OBRAZY = [], []

    def log(*a):
        print(time.strftime("%H:%M:%S"), *a, flush=True)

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

        def luau(kod, dm, timeout=120):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=timeout)
            if r["is_error"]:
                raise StudioError(r["text"][:800])
            return r["text"].strip()

        def js(kod, dm, timeout=120):
            w = json.loads(luau(J + kod, dm, timeout))
            return {} if w == [] else w

        def arg(x):
            return "nil" if x is None else json.dumps(x)

        def serwer(polecenie, a=None, b=None, c=None):
            return js(SERWER + "return H:JSONEncode(J(f:Invoke(%s, %s, %s, %s)))" % (arg(polecenie), arg(a), arg(b), arg(c)), "Server")

        def klient(polecenie, a=None, b=None):
            return js(KLIENT + "return H:JSONEncode(J(f:Invoke(%s, %s, %s)))" % (arg(polecenie), arg(a), arg(b)), "Client")

        def czekaj_na(warunek, limit, co=0.4):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    w = warunek()
                except StudioError:
                    w = None
                if w:
                    return w
                time.sleep(co)
            return None

        def faza():
            return (klient("stan").get("biezacy") or {}).get("faza")

        def kamera_wolna(limit=30):
            # pierwsze wejście do krainy odpala jej przelot kamery — Teleport (i zrzut) czeka, aż kamera wróci do gracza
            return czekaj_na(lambda: (lambda st: st.get("kamera") == "Custom" and st.get("podmiotHumanoid"))(klient("stan")), limit, 0.5)

        def zrzut(nazwa, podpis):
            if not zrzuty:
                return None
            r = call("screen_capture", {"capture_id": "punkty_" + nazwa}, timeout=150)
            if r["is_error"] or not r.get("images"):
                log("zrzut %s: BŁĄD %s" % (nazwa, r["text"][:120]))
                return None
            im = Image.open(io.BytesIO(r["images"][0])).convert("RGB")
            sciezka = os.path.join(wyj, nazwa + ".png")
            im.save(sciezka)
            OBRAZY.append((sciezka, podpis))
            return sciezka

        def przestaw(x, z, y=4.0):
            luau(HRP + 'local p = Vector3.new(%f, %f, %f) hrp.Parent:PivotTo(CFrame.lookAt(p, p + Vector3.new(1, 0, 0))) '
                 'hrp.AssemblyLinearVelocity = Vector3.zero return "ok"' % (x, y, z), "Server")

        def pozycja():
            return js(HRP + 'return H:JSONEncode(J(hrp.Position))', "Server")

        log("Play:", call("start_stop_play", {"is_start": True})["text"][:60])
        try:
            czekaj_na(lambda: "Client" in call("get_studio_state")["text"] and luau(
                'local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)', "Client") == "true",
                90, 1.0)
            luau('local SG = game:GetService("StarterGui") for _, t in { Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Chat } do '
                 'pcall(function() SG:SetCoreGuiEnabled(t, false) end) end return "ok"', "Client")
            for _ in range(20):
                w = js('local p = game:GetService("Players").LocalPlayer local g = p.PlayerGui:FindFirstChild("ClassSelect") '
                       'return H:JSONEncode({ ekran = g ~= nil and g.Enabled, kamera = workspace.CurrentCamera.CameraType.Name })', "Client")
                if not w["ekran"] and w["kamera"] == "Custom":
                    break
                call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
                time.sleep(1.5)
            for k in ("TeleportChmury", "LasPasGra", "BagnoPasGra", "DzunglaPasGra"):
                czekaj_na(lambda: luau('local k = workspace:FindFirstChild("%s") return tostring(k and k:GetAttribute("SerwerGotowy"))' % k,
                                       "Server") == "true", 60, 1.0)
            czekaj_na(lambda: luau('return tostring(workspace.TeleportChmury:GetAttribute("KlientGotowy"))', "Client") == "true", 60, 1.0)
            time.sleep(2)
            for k in ("LasPasGra", "BagnoPasGra"):
                luau('local k = workspace:FindFirstChild("%s") return tostring(k.Sygnaly.SterowaniePasa:Invoke("otworzBrame"))' % k, "Server")
            serwer("portal", "ustaw", "odblokowany")   # 1.12.2026 (D-205): świeży gracz ma Teleport zablokowany
            serwer("odblokuj", "bagno")
            serwer("odblokuj", "dzungla")
            serwer("zapomnij")
            # cutscenka pierwszego wejścia do biomu kotwiczy postać, a od przeglądu 30.11.2026 teleport odmawia
            # zakotwiczonej postaci („postac_zajeta”) — biomy oznaczone jako widziane, jak w proba_play.py
            log("cutscenki biomów oznaczone jako widziane:", luau(
                'local k = workspace:FindFirstChild("CutscenkaBiomu") local s = k and k:FindFirstChild("Sygnaly") '
                'local f = s and s:FindFirstChild("SterowanieCutscenki") local g = game:GetService("Players"):GetPlayers()[1] '
                'if not f or not g then return "brak" end '
                'for _, b in { "las", "bagno", "dzungla" } do f:Invoke("oznacz", g.Name, b) end return "ok"', "Server"))

            # P01: odblokowanie pieszo
            st0 = serwer("stan")
            las0 = (st0.get("punkty") or {}).get("las") or []
            m1 = next(p for p in PUNKTY["las"] if p["id"] == "m1")
            przestaw(m1["srodek"][0], m1["srodek"][1])
            time.sleep(2.5)
            st1 = serwer("stan")
            las1 = (st1.get("punkty") or {}).get("las") or []
            punkt("P01", las0 == ["start"] and "m1" in las1 and "t1" not in las1,
                  "przed: %s, po wejściu w strefę m1: %s" % (las0, las1))

            # P02: zapis w profilu (DanePakietu)
            d = czekaj_na(lambda: js('local f = workspace.StanGracza.Sygnaly.DanePakietu local g = game:GetService("Players"):GetPlayers()[1] '
                                     'return H:JSONEncode(J(f:Invoke("czytaj", g, "TeleportChmury") or {}))', "Server").get("punkty"), 6, 0.5)
            punkt("P02", bool(d) and (d.get("las") or {}).get("m1") is True, "DanePakietu: %s" % json.dumps(d))

            # P03: przejście w chmurach z wyborem punktu (gracz na Starcie Lasu)
            przestaw(1114, -700)
            time.sleep(1.5)
            kamera_wolna()
            w3 = czekaj_na(lambda: klient("otworz").get("ok"), 15, 1.0)
            log("otworz:", w3)
            czekaj_na(lambda: faza() == "wybor", 15)
            time.sleep(0.6)
            klient("wybierz", "las")
            f3 = czekaj_na(lambda: faza() == "wybor_punktu", 8)
            time.sleep(0.8)
            st = klient("stan").get("biezacy") or {}
            zrzut("p03_chorągiewki_las", "Las: chorągiewki (Shroomling otwarty, reszta zamknięta)")
            punkt("P03", bool(f3) and st.get("flagi") == 6, "faza %s, chorągiewek %s" % (st.get("faza"), st.get("flagi")))

            # P04: zamknięty punkt
            od0 = st.get("odmowy", 0)
            w4 = klient("punkt", "t1")
            time.sleep(0.6)
            st = klient("stan").get("biezacy") or {}
            punkt("P04", w4.get("ok") and w4.get("otwarty") is False and st.get("odmowy", 0) == od0 + 1 and st.get("faza") == "wybor_punktu",
                  "odpowiedź %s, odmowy %s → %s, faza %s" % (w4, od0, st.get("odmowy"), st.get("faza")))

            # P05: wróć do krain i znów Las
            klient("wroc")
            f5a = czekaj_na(lambda: faza() == "wybor", 5)
            time.sleep(0.4)
            klient("wybierz", "las")
            f5b = czekaj_na(lambda: faza() == "wybor_punktu", 8)
            punkt("P05", bool(f5a) and bool(f5b), "wróć → wybór krain %s, ponownie Las → chorągiewki %s" % (bool(f5a), bool(f5b)))

            # P06: wybór m1 → lądowanie przy punkcie
            time.sleep(0.5)
            klient("punkt", "m1")
            czekaj_na(lambda: klient("stan").get("trwa") is False, 20, 0.5)
            time.sleep(1.0)
            ks = klient("stan")
            poz = pozycja()
            odl = ((poz[0] - m1["poz"][0]) ** 2 + (poz[2] - m1["poz"][1]) ** 2) ** 0.5
            ost = ks.get("ostatnie") or {}
            punkt("P06", odl <= 6 and ost.get("wynik") == "wybrano las/m1" and ks.get("kamera") == "Custom"
                  and ks.get("sprzatanie") == 0 and not ks.get("wiazanie"),
                  "wynik %s, odległość od punktu %.1f st, kamera %s, sprzątanie %s" % (
                      ost.get("wynik"), odl, ks.get("kamera"), ks.get("sprzatanie")))
            zrzut("p06_po_przejsciu_m1", "Las: po teleporcie do Shroomling (m1)")

            # P07: zamknięty punkt na serwerze
            w7 = serwer("przenies", "las", None, "t1")
            punkt("P07", w7.get("ok") is False and w7.get("powod") == "punkt_zamkniety", "odpowiedź %s" % w7)

            # P08: wszystkie punkty
            for kid in ("las", "bagno", "dzungla"):
                serwer("odwiedz", kid, "wszystkie")
            zle = []
            for kid in ("las", "bagno", "dzungla"):
                for p in PUNKTY[kid]:
                    w = serwer("przenies", kid, None, p["id"])
                    time.sleep(2.2)  # uchwyt krainy: najwyżej jedno przeniesienie na 2 s (odmowa nie przechodzi już na zapas)
                    kamera_wolna(20)  # przelot krainy przy pierwszym wejściu kotwiczy postać — następny skok czeka na jego koniec
                    poz = pozycja()
                    if p["id"] == "start":
                        odl = 0 if w.get("ok") else 99
                    else:
                        odl = ((poz[0] - p["poz"][0]) ** 2 + (poz[2] - p["poz"][1]) ** 2) ** 0.5
                    if not w.get("ok") or odl > 6:
                        zle.append("%s/%s: %s, %.1f st" % (kid, p["id"], w.get("powod") or w.get("zrodlo"), odl))
                    if zrzuty:
                        kod = ('local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Scriptable '
                               'local hrp = game:GetService("Players").LocalPlayer.Character.HumanoidRootPart '
                               'local f = Vector3.new(hrp.CFrame.LookVector.X, 0, hrp.CFrame.LookVector.Z).Unit '
                               'c.CFrame = CFrame.lookAt(hrp.Position - f * 13 + Vector3.new(0, 5, 0), hrp.Position + f * 8) return "ok"')
                        luau(kod, "Client")
                        time.sleep(1.5)
                        luau(kod, "Client")
                        zrzut("p08_%s_%s" % (kid, p["id"]), "%s — %s" % (kid, p["nazwa"]))
                        luau('local c = workspace.CurrentCamera local h = game:GetService("Players").LocalPlayer.Character.Humanoid '
                             'c.CameraType = Enum.CameraType.Custom c.CameraSubject = h return "ok"', "Client")
            punkt("P08", not zle, "15 punktów: " + ("wszystkie OK" if not zle else "; ".join(zle)))
        finally:
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:60])
            for _ in range(60):
                time.sleep(0.5)
                if "Current Studio Mode: Edit" in call("get_studio_state")["text"]:
                    break
    if OBRAZY:
        plansza(OBRAZY, os.path.join(wyj, "plansza_punktow.jpg"))
    print("\n".join("%s %-4s %s" % x for x in LISTA))
    return 0 if all(x[1] == "OK" for x in LISTA) else 1


def plansza(obrazy, sciezka):
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("arialbd.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    w, h, kol = 640, 350, 3
    rzedy = (len(obrazy) + kol - 1) // kol
    out = Image.new("RGB", (w * kol, h * rzedy), "white")
    for i, (p, podpis) in enumerate(obrazy):
        im = Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle((0, h - 34, w, h), fill=(20, 20, 20))
        d.text((10, h - 31), podpis, fill=(255, 255, 255), font=font)
        out.paste(im, ((i % kol) * w, (i // kol) * h))
    out.save(sciezka, quality=85)


if __name__ == "__main__":
    sys.exit(main())
