# -*- coding: utf-8 -*-
"""Teleport zablokowany do pokonania Strażnika Lasu (gem w gnieździe przy portalu, propozycja D-205, 1.12.2026),
cząsteczki portalu i most okien kuźni — jedna celowana próba w Roblox Studio (tryb Play). Sama włącza i wyłącza Play
przez tools/studio_mcp.py (ze znacznikiem próby: prawdziwy zapis gracza nietknięty); niczego nie zapisuje w miejscu.

    python -B swiat/teleport_chmury/testy/proba_portalu.py <folder wyników POZA repo> [--studio <id>] [--bez-zrzutow]

  G1 nowy gracz: portal „brak”, atrybut TeleportOdblokowany = false, otwarcie Teleportu → odmowa „zablokowany” i napis,
     serwer odmawia „portal_zablokowany”, wskazówka prowadzi do Bramy Leśnej, cząsteczki wiru ciemne (rzadkie)
  G2 haczyk lasu-pasa „otworzBrame” (jak wygrana ze Strażnikiem) → portal „gem”, GemLasu, baner gemu, wskazówka do gniazda
  G2b (D-287, 16.12.2026) z gemem: otwarcie Teleportu → napis „Put the Forest Gem in the portal in town”; w miasteczku
      nad gniazdem strzałka „GEM SOCKET” (atrybut kontenera StrzalkaGniazda), daleko od gniazda — bez strzałki
  G3 E przy gnieździe → scenka (ScenkaPortalu), baner „PORTAL UNLOCKED!”, atrybut true, gem w gnieździe, kamera wraca
  G4 cząsteczki wiru jasne (częstsze) po odblokowaniu; zrzuty: gniazdo z gemem, portal
  G5 most kuźni: ScenkaLosowania("start", "kuznia") → scenka lokalna; zdarzenie serwera (epic) → dokończenie bez drugiej
  G6 Teleport działa: otwarcie, wybór Lasu → postać w lesie, kamera wraca do gracza
  G7 stary zapis: stan „brak” + wczytanie bez pola portal z pokonanym Strażnikiem → odblokowany od razu („stary_zapis”)
  G8 konsola bez błędów pakietów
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

J = ('local H = game:GetService("HttpService") local function J(v) local t = typeof(v) if t == "Vector3" then return { v.X, v.Y, v.Z } '
     'elseif t == "table" then local o = {} for a, b in v do o[tostring(a)] = J(b) end '
     'if #v > 0 then o = {} for i, b in ipairs(v) do o[i] = J(b) end end return o '
     'elseif t == "Instance" then return v:GetFullName() elseif t == "Color3" then return v:ToHex() end return v end ')
SERWER = 'local k = workspace:FindFirstChild("TeleportChmury") local f = k.Sygnaly.SterowanieSerwera '
KLIENT = 'local k = workspace:FindFirstChild("TeleportChmury") local f = k.Sygnaly.SterowanieKlienta '
GRACZ = 'local g = game:GetService("Players"):GetPlayers()[1] '
LP = 'local g = game:GetService("Players").LocalPlayer '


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
    with open(os.path.join(PAKIET, "krainy.json"), encoding="utf-8") as f:
        PO = json.load(f)["portal"]
    T = PO["teksty"]
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    LISTA, WYNIKI = [], {}

    def log(*a):
        print(time.strftime("%H:%M:%S"), *a, flush=True)

    def punkt(kod, ok, opis, dane=None):
        LISTA.append((kod, "OK" if ok else "BŁĄD", opis))
        WYNIKI[kod] = {"ok": bool(ok), "opis": opis, "dane": dane}
        log("%s %s — %s" % (kod, LISTA[-1][1], opis), json.dumps(dane, ensure_ascii=False)[:500] if dane else "")
        with open(os.path.join(wyj, "lista.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join("%s %-4s %s" % x for x in LISTA) + "\n")
        with open(os.path.join(wyj, "wyniki.json"), "w", encoding="utf-8") as f:
            json.dump(WYNIKI, f, ensure_ascii=False, indent=1)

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

        def serwer(*a):
            a = list(a) + [None] * (4 - len(a))
            return js(SERWER + "return H:JSONEncode(J(f:Invoke(%s)))" % ", ".join(arg(x) for x in a[:4]), "Server")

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

        def kamera():
            return js(LP + 'local h = g.Character and g.Character:FindFirstChildOfClass("Humanoid") local c = workspace.CurrentCamera '
                      'return H:JSONEncode({ typ = c.CameraType.Name, podmiot = h ~= nil and c.CameraSubject == h })', "Client")

        def wskazowka():
            return luau(LP + 'local w = g.PlayerGui:FindFirstChild("WskazowkiGry") local t = w and w:FindFirstChild("Tekst", true) '
                        'return if t and t.Visible then t.Text else "(brak)"', "Client")

        def wir():
            return js('local f = workspace:FindFirstChild("MiasteczkoBazarEfektyPortalu") local w = f and f:FindFirstChild("Wir") '
                      'local e = w and w:FindFirstChild("Wir") local r = f and f:FindFirstChild("Iskry") '
                      'return H:JSONEncode({ jest = e ~= nil, rate = e and e.Rate, kolor = e and e.Color.Keypoints[2].Value, '
                      'swiatlo = e and e.LightEmission, iskry = r and r:FindFirstChild("Iskry") and r.Iskry.Rate })', "Client")

        def przestaw(poz, patrz):
            luau(GRACZ + 'local hrp = g.Character.HumanoidRootPart local p = Vector3.new(%f, %f, %f) '
                 'g.Character:PivotTo(CFrame.lookAt(p, Vector3.new(%f, p.Y, %f))) hrp.AssemblyLinearVelocity = Vector3.zero '
                 'return "ok"' % (poz[0], poz[1], poz[2], patrz[0], patrz[2]), "Server")

        def zrzut(nazwa, oko, cel):
            if not zrzuty:
                return None
            luau('local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Scriptable '
                 'c.CFrame = CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)) return "ok"' % (tuple(oko) + tuple(cel)),
                 "Client")
            time.sleep(1.2)
            r = call("screen_capture", {"capture_id": "portal_" + nazwa}, timeout=150)
            luau(LP + 'local c = workspace.CurrentCamera local h = g.Character and g.Character:FindFirstChildOfClass("Humanoid") '
                 'if h then c.CameraSubject = h end c.CameraType = Enum.CameraType.Custom return "ok"', "Client")
            if r["is_error"] or not r.get("images"):
                log("zrzut %s: BŁĄD %s" % (nazwa, r["text"][:120]))
                return None
            from PIL import Image  # noqa: E402
            im = Image.open(io.BytesIO(r["images"][0])).convert("RGB")
            sciezka = os.path.join(wyj, nazwa + ".png")
            im.save(sciezka)
            log("zrzut:", sciezka, im.size)
            return sciezka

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
            czekaj_na(lambda: luau('return tostring(workspace.TeleportChmury:GetAttribute("SerwerGotowy"))', "Server") == "true", 60, 1)
            czekaj_na(lambda: luau('return tostring(workspace.TeleportChmury:GetAttribute("KlientPortaluGotowy"))', "Client") == "true",
                      60, 1)
            czekaj_na(lambda: serwer("portal", "stan").get("wczytany"), 60, 1)
            czekaj_na(lambda: wir().get("jest"), 30, 1)
            log("cutscenki biomów oznaczone jako widziane:", luau(
                'local k = workspace:FindFirstChild("CutscenkaBiomu") local s = k and k:FindFirstChild("Sygnaly") '
                'local f = s and s:FindFirstChild("SterowanieCutscenki") ' + GRACZ +
                'if not f or not g then return "brak" end for _, b in { "las", "bagno", "dzungla" } do f:Invoke("oznacz", g.Name, b) end '
                'return "ok"', "Server"))
            time.sleep(2)

            # G1 nowy gracz
            p0 = serwer("portal", "stan")
            atr = luau(LP + 'return tostring(g:GetAttribute("%s"))' % PO["atrybut_odblokowania"], "Client")
            o = klient("otworz")
            time.sleep(0.4)
            kom = luau('return tostring(workspace.TeleportChmury:GetAttribute("OstatniKomunikat"))', "Client")
            prz = js('local z = workspace.TeleportChmury.Zdalne.Teleport return H:JSONEncode(J(z:InvokeServer("przenies", "las")))',
                     "Client")
            czekaj_na(lambda: "Forest Gate" in wskazowka(), 8, 0.5)
            wsk = wskazowka()
            w0 = wir()
            punkt("G1", p0.get("portal") == "brak" and atr == "false" and o.get("powod") == "zablokowany" and kom == T["zablokowany"]
                  and prz.get("powod") == "portal_zablokowany" and "Forest Gate" in wsk and w0.get("jest")
                  and abs((w0.get("rate") or 0) - 22) < 1,
                  "nowy gracz: Teleport zablokowany, napis, odmowa serwera, wskazówka do Bramy Leśnej, ciemne cząsteczki",
                  {"portal": p0, "atrybut": atr, "otworz": o, "komunikat": kom, "serwer": prz, "wskazowka": wsk, "wir": w0})

            # G2 Strażnik pokonany (haczyk lasu-pasa)
            luau('return tostring(workspace.LasPasGra.Sygnaly.SterowaniePasa:Invoke("otworzBrame"))', "Server")
            p1 = czekaj_na(lambda: (lambda x: x if x.get("portal") == "gem" else None)(serwer("portal", "stan")), 10, 0.5) or {}
            baner = czekaj_na(lambda: luau('return tostring(workspace.TeleportChmury:GetAttribute("OstatniBaner"))', "Client") == "gem",
                              25, 0.5)
            czekaj_na(lambda: "gem" in wskazowka(), 8, 0.5)
            wsk = wskazowka()
            punkt("G2", p1.get("portal") == "gem" and p1.get("gem") is True and p1.get("odblokowany") is False and baner
                  and "gem" in wsk, "po Strażniku: Forest Gem, baner, wskazówka do gniazda", {"portal": p1, "wskazowka": wsk})

            # G2b (D-287): napis przy zamkniętym Teleporcie z gemem i strzałka do gniazda w miasteczku
            gem = js('local g = workspace.TeleportChmury:FindFirstChild("Gniazdo") return H:JSONEncode(J(g and g:GetAttribute("Gem")))',
                     "Server")
            o2 = klient("otworz")
            time.sleep(0.4)
            kom2 = luau('return tostring(workspace.TeleportChmury:GetAttribute("OstatniKomunikat"))', "Client")
            zasieg = (PO.get("strzalka") or {}).get("zasieg", 260)
            przestaw((gem[0] + zasieg + 120, gem[1] + 3, gem[2]), (gem[0], 0, gem[2]))
            time.sleep(1.0)
            daleko = luau('return tostring(workspace.TeleportChmury:GetAttribute("StrzalkaGniazda"))', "Client")
            przestaw((gem[0] + 40, gem[1] + 3, gem[2] + 30), (gem[0], 0, gem[2]))
            blisko = czekaj_na(lambda: luau('return tostring(workspace.TeleportChmury:GetAttribute("StrzalkaGniazda"))',
                                            "Client") == "true", 6, 0.3)
            zs = None
            if zrzuty and blisko:
                # kamera gracza (przy kamerze skryptowej strzałka się chowa); zrzut Studio nie rysuje BillboardGui
                # z AlwaysOnTop — na czas zrzutu bez niego
                luau(LP + 'local b = g.PlayerGui:FindFirstChild("StrzalkaGniazda") if b then b.AlwaysOnTop = false end return "ok"',
                     "Client")
                time.sleep(1.0)
                r = call("screen_capture", {"capture_id": "portal_strzalka_gniazda"}, timeout=150)
                luau(LP + 'local b = g.PlayerGui:FindFirstChild("StrzalkaGniazda") if b then b.AlwaysOnTop = true end return "ok"',
                     "Client")
                if not r["is_error"] and r.get("images"):
                    from PIL import Image  # noqa: E402
                    zs = os.path.join(wyj, "strzalka_gniazda.png")
                    Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(zs)
                    log("zrzut:", zs)
            punkt("G2b", o2.get("powod") == "zablokowany" and kom2 == T.get("zablokowany_gem") and daleko != "true" and blisko,
                  "z gemem: napis „Put the Forest Gem…”, strzałka do gniazda w miasteczku, daleko bez strzałki",
                  {"otworz": o2, "komunikat": kom2, "daleko": daleko, "blisko": bool(blisko), "zrzut": zs})

            # G3 E przy gnieździe
            przestaw((gem[0], gem[1] + 0.5, gem[2] + 5.5), (gem[0], 0, gem[2]))
            time.sleep(1.5)
            e = luau('local pp = workspace.TeleportChmury.Gniazdo["Punkt E"].Podpowiedz pp:InputHoldBegin() task.wait(0.1) '
                     'pp:InputHoldEnd() return "ok"', "Client")
            scenka = czekaj_na(lambda: luau('return tostring(workspace.TeleportChmury:GetAttribute("ScenkaPortalu"))', "Client") == "true",
                               3, 0.15)
            if not scenka and serwer("portal", "stan").get("portal") == "gem":
                log("E przez InputHoldBegin nie dotarło — haczyk serwera „wloz”:", serwer("portal", "wloz"))
                scenka = "haczyk"
            koniec = czekaj_na(lambda: luau('return tostring(workspace.TeleportChmury:GetAttribute("ScenkiPortalu"))', "Client") == "1",
                               8, 0.3)
            time.sleep(0.5)
            p2 = serwer("portal", "stan")
            kam = kamera()
            lok = js(LP + 'local f = workspace:FindFirstChild("TeleportPortalLokalne") local pp = workspace.TeleportChmury.Gniazdo["Punkt E"].Podpowiedz '
                     'return H:JSONEncode({ gem = f ~= nil and f:FindFirstChild("GemWGniezdzie") ~= nil, podpowiedz = pp.Enabled, '
                     'baner = workspace.TeleportChmury:GetAttribute("OstatniBaner"), atr = g:GetAttribute("%s") })'
                     % PO["atrybut_odblokowania"], "Client")
            strz3 = czekaj_na(lambda: luau('return tostring(workspace.TeleportChmury:GetAttribute("StrzalkaGniazda"))',
                                           "Client") == "false", 4, 0.3)
            punkt("G3", scenka and koniec and p2.get("portal") == "odblokowany" and lok.get("atr") is True and lok.get("gem")
                  and lok.get("podpowiedz") is False and lok.get("baner") == "odblokowany" and kam.get("typ") == "Custom"
                  and kam.get("podmiot") and strz3,
                  "E przy gnieździe: scenka, PORTAL UNLOCKED!, atrybut true, gem w gnieździe, kamera wróciła, strzałka zgasła",
                  {"e": e, "scenka": scenka, "portal": p2, "lokalnie": lok, "kamera": kam, "strzalka_zgasla": bool(strz3)})
            z1 = zrzut("gniazdo_z_gemem", (gem[0] - 5, gem[1] + 2.5, gem[2] + 9), (gem[0], gem[1] - 0.8, gem[2]))

            # G4 cząsteczki po odblokowaniu
            time.sleep(1.2)
            w1 = wir()
            z2 = zrzut("portal_czasteczki", (994, 15, -706), (994, 13.3, -736.2))
            punkt("G4", w1.get("jest") and abs((w1.get("rate") or 0) - 70) < 1 and (w1.get("swiatlo") or 0) > 0.9,
                  "cząsteczki wiru jasne po odblokowaniu (przed: rzadsze i ciemne)", {"przed": w0, "po": w1, "zrzuty": [z1, z2]})

            # G5 most kuźni (przed wyjazdem z miasta — kowadło w zasięgu)
            przed = js('local k = workspace:FindFirstChild("Kuznia") return H:JSONEncode({ o = k and k:GetAttribute("ScenkiOdegrane"), '
                       'l = k and k:GetAttribute("ScenkiLokalne"), d = k and k:GetAttribute("ScenkiDokonczone") })', "Client")
            ev = luau('local e = game:GetService("ReplicatedStorage"):FindFirstChild("ScenkaLosowania") if not e then return "brak" end '
                      'e:Fire("start", "kuznia", { czas = 3.3 }) return "ok"', "Client")
            time.sleep(0.8)
            srv = luau(GRACZ + 'local rs = game:GetService("ReplicatedStorage") local e = rs.Kuznia.Scenka '
                       'e:FireClient(g, { miejsce = "kuznia", rzadkosc = "epic", slot = "Weapon", kto = g.UserId, czas = 3.3 }) '
                       'return "ok"', "Server")
            time.sleep(1.0)
            po = js('local k = workspace:FindFirstChild("Kuznia") local n = 0 for _, d in workspace:GetChildren() do '
                    'if d.Name == "KuzniaScenka_kuznia" then n += 1 end end return H:JSONEncode({ o = k:GetAttribute("ScenkiOdegrane"), '
                    'l = k:GetAttribute("ScenkiLokalne"), d = k:GetAttribute("ScenkiDokonczone"), s = k:GetAttribute("OstatniSygnalOkna"), '
                    'ost = k:GetAttribute("OstatniaScenkaKlienta"), foldery = n })', "Client")
            punkt("G5", ev == "ok" and srv == "ok" and (po.get("l") or 0) == (przed.get("l") or 0) + 1
                  and (po.get("d") or 0) == (przed.get("d") or 0) + 1 and po.get("o") == przed.get("o") and po.get("foldery") == 1
                  and str(po.get("ost", "")).startswith("kuznia:epic"),
                  "most kuźni: scenka z okna lokalnie, zdarzenie serwera ją kończy (bez drugiej scenki)", {"przed": przed, "po": po})

            # G6 Teleport działa
            time.sleep(3)
            o = klient("otworz")
            faza = czekaj_na(lambda: (klient("stan").get("biezacy") or {}).get("faza") == "wybor", 15, 0.3)
            wyb = klient("wybierz", "las") if faza else {}
            # 16.12.2026: gdy w Lesie są otwarte punkty (np. po Strażniku), po krainie przychodzi wybór chorągiewki — bierzemy start
            pkt = None
            if wyb.get("ok") and czekaj_na(lambda: (klient("stan").get("biezacy") or {}).get("faza") == "wybor_punktu", 4, 0.3):
                pkt = klient("punkt", "start")
                log("w Lesie wybór punktu — wybrano start:", pkt)
            koniec = czekaj_na(lambda: not klient("stan").get("trwa"), 25, 0.5)
            st = klient("stan")
            kam = czekaj_na(lambda: (lambda k: k if k.get("typ") == "Custom" and k.get("podmiot") else None)(kamera()), 40, 1) or kamera()
            poz = st.get("pozycja") or [0, 0, 0]
            punkt("G6", o.get("ok") and faza and wyb.get("ok") and koniec and (st.get("ostatnie") or {}).get("przeniesiony")
                  and poz[0] > 1056 and kam.get("typ") == "Custom",
                  "Teleport po odblokowaniu: wybór Lasu → postać w lesie, kamera za graczem",
                  {"otworz": o, "wybierz": wyb, "punkt": pkt, "wynik": (st.get("ostatnie") or {}).get("wynik"), "pozycja": poz, "kamera": kam})

            # G7 stary zapis
            serwer("portal", "ustaw", "brak")
            zab = luau(LP + 'return tostring(g:GetAttribute("%s"))' % PO["atrybut_odblokowania"], "Client")
            p3 = serwer("portal", "wczytaj")
            time.sleep(0.5)
            stk = klient("stan")
            sts = js('return H:JSONEncode(J(workspace.TeleportChmury.Zdalne.Teleport:InvokeServer("stan")))', "Client")
            punkt("G7", zab == "false" and p3.get("portal") == "odblokowany" and p3.get("zrodlo") == "stary_zapis"
                  and stk.get("zablokowany") is False and sts.get("zablokowany") is False,
                  "stary zapis z pokonanym Strażnikiem (bez pola portal): Teleport od razu, bez gemu",
                  {"przed": zab, "portal": p3, "klient": stk.get("zablokowany"), "serwer": sts.get("zablokowany")})

            # G8 konsola
            kon = call("get_console_output", {}, timeout=60)["text"]
            zle = [l for l in kon.splitlines() if ("TeleportChmury" in l or "KlientPortalu" in l or "MiasteczkoBazar" in l
                                                  or "Kuznia" in l or "WskazowkiGry" in l or "EfektyPortalu" in l)
                   and ("rror" in l or "Infinite yield" in l or "attempt to" in l)]
            with open(os.path.join(wyj, "konsola.txt"), "w", encoding="utf-8") as f:
                f.write(kon)
            punkt("G8", not zle, "konsola bez błędów pakietów", {"bledy": zle[:12]})
        finally:
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:60])
            czekaj_na(lambda: "Edit" in call("get_studio_state")["text"], 60, 1)
    ok = sum(1 for x in LISTA if x[1] == "OK")
    log("WYNIK: %d/%d" % (ok, len(LISTA)))
    return 0 if ok == len(LISTA) else 1


if __name__ == "__main__":
    sys.exit(main())
