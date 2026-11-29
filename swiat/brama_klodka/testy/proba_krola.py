#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba scenki „król daje klucz” przy Bramie Leśnej w Play (29.11.2026) + krótkie demo wideo — wyniki POZA repo.

    python -B swiat/brama_klodka/testy/proba_krola.py <folder wyników POZA repo> [--studio <id>] [--bez-filmu]
                                                      [--bramy-krain [--brama bagno|dzungla|pustynia]]

Play tylko przez tools/studio_mcp.py (znacznik próby: serwer stanu gracza nie czyta i nie pisze prawdziwego zapisu;
pakiet bramy i tak jest w trybie próby — stan bramy tylko w pamięci). Przebieg:
  K01 pakiet gotowy (serwer, klient, zgodność logiki, tryb próby), brama zamknięta, bez klucza;
  K02 wybór klasy i rasy jak z ekranu wyboru (ChooseClass, ChooseRace) — kot rasy powstaje (KotyRasSwiatLokalne);
  K03 król stoi przy bramie z wykrzyknikiem (SterowanieKlienta „krol”), a klucza dalej nie ma (nie ma klucza po 5 s);
  K04 gracz idzie do króla (Humanoid:MoveTo u klienta) — scenka rusza sama i przechodzi przez etapy: start, rzut, lot,
      zlapany, marsz, skok, wisi, otwarcie, brama, pozegnanie, znika, powrot, koniec (atrybut KrolScena);
  K05 klucz przyznany w chwili złapania (BramaKlucz przed etapem „marsz”), brama otwarta (BramaOtwarta);
  K06 po scence: król zniknął, kamera Custom, skrypt Animate postaci włączony, korzeń postaci nie zakotwiczony;
  K07 konsola bez błędów pakietu (BramaKlodka / scenka króla).
  --bramy-krain (swiat/bramy_krain, ten sam Play): gracz przed bramą do Bagna (LasPas), serwer ustawia
  PokonalStraznikaLasu jak po wygranej ze Strażnikiem Gaju → B01 kłódka i łańcuch Bagna, kopie zamkniętych wrót;
  B02 strażnik „wyrzuca” klucz — klucz spada na ziemię przed kotem (etap bagno:lezy); B02a gracz idzie do klucza, kot go
  podnosi (bagno:niesie); B03 gracz idzie pod bramę — scenka do końca (bagno:koniec); B04 kamera Custom, zapora zdjęta;
  drugi film.
Film: narzędzie MCP video_capture (obraz gry z dźwiękiem), ffmpeg tnie do 1280 × 720; plansza klatek obok filmu.
"""
import json
import os
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "tools")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

ETAPY = ["start", "rzut", "lot", "zlapany", "marsz", "skok", "wisi", "otwarcie", "brama", "pozegnanie", "znika", "powrot",
         "koniec"]
H = 'local H = game:GetService("HttpService") '
GR = 'local gracz = game:GetService("Players"):GetPlayers()[1] '
K = 'local K = workspace:FindFirstChild("BramaKlodka") '
KOD = {
    "serwer": H + GR + K + (
        'if not gracz or not K then return H:JSONEncode({ brak = true }) end '
        'return H:JSONEncode({ gotowy = K:GetAttribute("SerwerBramyGotowy"), zgodnosc = K:GetAttribute("ZgodnoscLogikiBramy"), '
        'proba = K:GetAttribute("TrybProby"), gotowa = gracz:GetAttribute("BramaGotowa"), klucz = gracz:GetAttribute("BramaKlucz"), '
        'otwarta = gracz:GetAttribute("BramaOtwarta"), klucze = K:GetAttribute("Klucze"), otwarcia = K:GetAttribute("Otwarcia"), '
        'odmowa = K:GetAttribute("OstatniaOdmowa"), rasa = gracz:GetAttribute("Race") })'),
    "klient": H + K + (
        'local lp = game:GetService("Players").LocalPlayer local c = lp.Character '
        'local kr = K and K.Sygnaly.SterowanieKlienta:Invoke("krol") '
        'local lok = workspace:FindFirstChild("KotyRasSwiatLokalne") '
        'local a = c and c:FindFirstChild("Animate") local r = c and c:FindFirstChild("HumanoidRootPart") '
        'return H:JSONEncode({ gotowy = K and K:GetAttribute("KlientBramyGotowy"), krol = kr, etap = K and K:GetAttribute("KrolScena"), '
        'kot = lok ~= nil and lok:FindFirstChild(lp.Name) ~= nil, klucz = lp:GetAttribute("BramaKlucz"), '
        'otwarta = lp:GetAttribute("BramaOtwarta"), kamera = tostring(workspace.CurrentCamera.CameraType), '
        'animate = a and not a.Disabled, kotwica = r and r.Anchored, zamek = workspace:FindFirstChild("BramaKlodkaZamek") ~= nil, '
        'odmowa = K and K:GetAttribute("OdmowaSerwera"), czasy = K and K:GetAttribute("KrolCzasy") })'),
    "etap": K + 'return tostring(K and K:GetAttribute("KrolScena")) .. "|" .. tostring(game:GetService("Players").LocalPlayer:GetAttribute("BramaKlucz"))',
    "wybor_stan": (H + 'local lp = game:GetService("Players").LocalPlayer local g = lp.PlayerGui:FindFirstChild("ClassSelect") '
                   'return H:JSONEncode({ ekran = g ~= nil and g.Enabled, klasa = lp:GetAttribute("Class") or false, '
                   'rasa = lp:GetAttribute("Race") or false, kamera = workspace.CurrentCamera.CameraType.Name })'),
    "wybor": ('local RS = game:GetService("ReplicatedStorage") RS:WaitForChild("ChooseClass"):FireServer("Mage") '
              'task.wait(0.8) RS:WaitForChild("ChooseRace"):FireServer("Elf") return "ok"'),
    "ukryj": ('local SG = game:GetService("StarterGui") pcall(function() SG:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false) '
              'SG:SetCoreGuiEnabled(Enum.CoreGuiType.Chat, false) end) '
              'local h = game:GetService("Players").LocalPlayer.Character:FindFirstChildOfClass("Humanoid") '
              'if h then h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end return "ok"'),
    # gracz 17 st od króla, w stronę placu, przodem do króla (serwer przenosi postać)
    "ustaw": GR + ('local p = Vector3.new(%f, %f, %f) local k = Vector3.new(%f, %f, %f) '
                   'local d = Vector3.new(p.X - k.X, 0, p.Z - k.Z).Unit local s = k + d * 17 + Vector3.new(0, 3.5, 0) '
                   'local r = gracz.Character.HumanoidRootPart r.AssemblyLinearVelocity = Vector3.zero '
                   'r.CFrame = CFrame.lookAt(s, Vector3.new(k.X, s.Y, k.Z)) return "ok"'),
    "idz": ('local c = game:GetService("Players").LocalPlayer.Character local h = c:FindFirstChildOfClass("Humanoid") '
            'h:MoveTo(Vector3.new(%f, c.HumanoidRootPart.Position.Y, %f)) return "ok"'),
    # ekran wyboru klasy po wyborze zdalnymi zdarzeniami zostaje włączony (próba nie klika) — zamykamy go haczykiem próby
    "zamknij_wybor": ('local lp = game:GetService("Players").LocalPlayer local g = lp.PlayerGui:FindFirstChild("ClassSelect") '
                      'if g then g.Enabled = false end local hud = lp.PlayerGui:FindFirstChild("HUD") if hud then hud.Enabled = true end '
                      'return "ok"'),
    # gracz w zasięgu startu scenki (9 st od króla), przodem do króla — scenka rusza sama
    "blisko": GR + ('local k = Vector3.new(%f, %f, %f) local r = gracz.Character.HumanoidRootPart '
                    'local d = Vector3.new(r.Position.X - k.X, 0, r.Position.Z - k.Z).Unit local s = k + d * 9 + Vector3.new(0, 3.5, 0) '
                    'r.CFrame = CFrame.lookAt(s, Vector3.new(k.X, s.Y, k.Z)) return "ok"'),
}


def bezczynnosc_s():
    import ctypes
    try:
        class LII(ctypes.Structure):
            _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]
        li = LII()
        li.cbSize = ctypes.sizeof(LII)
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(li))
        return (ctypes.windll.kernel32.GetTickCount() - li.dwTime) / 1000.0
    except Exception:  # noqa: BLE001
        return 0.0


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# brama krainy do próby (--brama id): kontener gry krainy, atrybut strażnika, atrybut przelotu kamery
BRAMY = {"bagno": ("LasPasGra", "PokonalStraznikaLasu", "WidzialPrzelotLasu"),
         "dzungla": ("BagnoPasGra", "PokonalStraznikaBagna", "WidzialPrzelotBagna"),
         "pustynia": ("DzunglaPasGra", "PokonalStraznikaDzungli", "WidzialPrzelotDzungli")}
ID_BRAMY = sys.argv[sys.argv.index("--brama") + 1] if "--brama" in sys.argv else "bagno"
GRA_B, ATR_B, PRZELOT_B = BRAMY[ID_BRAMY]
BK = 'local BK = workspace:FindFirstChild("BramyKrain") '
KOD_BK = {
    "stan": H + BK + 'if not BK then return H:JSONEncode({ brak = true }) end '
                     'return H:JSONEncode(BK.Sygnaly.SterowanieKlienta:Invoke("stan"))',
    "etap": BK + 'return tostring(BK and BK:GetAttribute("BramaKrainyEtap"))',
    "przed": H + ('local k = workspace:FindFirstChild("%s") local m = k and k:FindFirstChild("DanePasa", true) '
                  'local d = m and require(m) return H:JSONEncode(d and d.przedBrama.punkt or {})') % GRA_B,
    "ustaw": GR + ('local r = gracz.Character.HumanoidRootPart r.AssemblyLinearVelocity = Vector3.zero '
                   'r.CFrame = CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)) return "ok"'),
    "pokonal": GR + 'gracz:SetAttribute("%s", true) return "ok"' % ATR_B,
    "zapora": 'return tostring(workspace:FindFirstChild("ZaporaBramyKrainy") ~= nil)',
}


def bramy_krain(call, luau, js, czekaj, punkt, zapisz, wyj, film):
    """Brama do Bagna (swiat/bramy_krain) w tym samym Play: wyrzut klucza po „wygranej” i scenka otwarcia."""
    stan = js(KOD_BK["stan"], "Client")
    zapisz("bramy_krain_start", stan)
    przed = js(KOD_BK["przed"], "Server")
    if not przed or stan.get("brak"):
        punkt("B01", False, "brak kontenera BramyKrain albo danych %s" % GRA_B)
        return
    x, y, zz = przed
    # przelot kamery Lasu (pierwsze wejście, 13 s) nie należy do tej próby — jak u gracza, który już go widział
    luau(GR + 'gracz:SetAttribute("%s", true) return "ok"' % PRZELOT_B, "Server")
    # dalsze krainy wpuszczają tylko gracza, który pokonał strażników wcześniejszych (serwer pasa cofa resztę)
    for wczesniejszy in {"dzungla": ["PokonalStraznikaLasu"], "pustynia": ["PokonalStraznikaLasu", "PokonalStraznikaBagna"]}.get(ID_BRAMY, []):
        luau(GR + 'gracz:SetAttribute("%s", true) return "ok"' % wczesniejszy, "Server")
    poz = js(H + GR + 'local p = gracz.Character:GetPivot().Position return H:JSONEncode({ p.X, p.Y, p.Z })', "Server")
    zapisz("pozycja_przed_wygrana", poz)
    luau(KOD_BK["ustaw"] % (x - 5, y + 4, zz + 3, x, y + 4, zz), "Server")
    time.sleep(3.0)
    stan = js(KOD_BK["stan"], "Client")
    punkt("B01", (stan.get(ID_BRAMY) or {}).get("stan") == "zamknieta",
          "brama %s zamknięta z kłódką krainy: %s" % (ID_BRAMY, stan.get(ID_BRAMY) or {}))
    klip = False
    if film:
        r = call("video_capture", {"is_start": True, "datamodel_type": "Client"})
        klip = not r["is_error"]
    luau(KOD_BK["pokonal"], "Server")
    t0 = time.time()
    # po wyrzucie klucz leży na ziemi przed kotem (etap „lezy”, od 29.11 wieczorem); gracz stoi w zasięgu startu scenki,
    # więc bez podniesienia scenka ruszyłaby sama (klucz leci do łapy) — tu idziemy po klucz jak gracz: B02a podniesienie
    e = czekaj(lambda: (lambda v: v if v.startswith(ID_BRAMY + ":") and not v.endswith(":klucz") else None)(
        luau(KOD_BK["etap"], "Client").strip('"')), 45, 0.2)
    punkt("B02", bool(e), "wyrzut klucza od strażnika: %s po %.1f s" % (e, time.time() - t0))
    st = (js(KOD_BK["stan"], "Client") or {}).get(ID_BRAMY) or {}
    lezy = st.get("lezy")
    zapisz("klucz_lezy", lezy)
    if lezy:
        luau(KOD["idz"] % (lezy[0], lezy[2]), "Client")   # gracz idzie do klucza — kot go podnosi
        tp = time.time()
        e2 = czekaj(lambda: (lambda v: v if v.endswith(":niesie") or v.endswith(":koniec") else None)(
            luau(KOD_BK["etap"], "Client").strip('"')), 20, 0.2)
        punkt("B02a", bool(e2), "klucz leżał na ziemi (%s), podniesiony: %s po %.1f s" % (
            [round(v, 1) for v in lezy], e2, time.time() - tp))
        luau(KOD["idz"] % (x, zz), "Client")   # z kluczem pod bramę — scenka rusza sama
    else:
        punkt("B02a", False, "klucz nie leży na ziemi po wyrzucie (etap %s)" % e)
    etapy, t1 = [], time.time()
    while time.time() - t1 < 40:
        v = luau(KOD_BK["etap"], "Client").strip('"')
        if not etapy or etapy[-1][0] != v:
            etapy.append((v, round(time.time() - t1, 2)))
            print("  brama:", v, flush=True)
        if v.endswith(":koniec"):
            break
        time.sleep(0.15)
    time.sleep(1.2)
    if klip:
        r = call("video_capture", {"is_start": False, "datamodel_type": "Client"}, timeout=300)
        try:
            w = json.loads(r["text"])
            shutil.copyfile(w["artifacts"]["video"], os.path.join(wyj, "brama_%s_surowy.mp4" % ID_BRAMY))
            zapisz("film_bagna_surowy", os.path.join(wyj, "brama_%s_surowy.mp4" % ID_BRAMY))
        except (ValueError, KeyError, OSError) as ex:
            print("film bramy: nie wyszedł:", ex, flush=True)
    zapisz("etapy_bramy", etapy)
    zapisz("pozycja_po_kluczu", js(H + GR + 'local p = gracz.Character:GetPivot().Position return H:JSONEncode({ p.X, p.Y, p.Z })', "Server"))
    punkt("B03", bool(etapy) and etapy[-1][0] == ID_BRAMY + ":koniec", "etapy: %s" % " → ".join("%s@%.1f" % x for x in etapy))
    kam = luau('return tostring(workspace.CurrentCamera.CameraType)', "Client")
    st = (js(KOD_BK["stan"], "Client") or {}).get(ID_BRAMY) or {}
    punkt("B04", "Custom" in kam and st.get("stan") == "otwarta", "kamera %s, brama %s: %s" % (kam, ID_BRAMY, st.get("stan")))


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    wyj = os.path.abspath(argv[0])
    if os.path.normcase(wyj).startswith(os.path.normcase(REPO)):
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    film = "--bez-filmu" not in argv
    os.makedirs(wyj, exist_ok=True)
    # okno Studio w tle nie rysuje (RenderStepped stoi, film czarny, kot ras się nie buduje) — wysuwamy je na wierzch
    # tylko wtedy, gdy nikt nie pracuje przy komputerze (bezczynność ≥ 600 s), jak w demach Pet Areny
    idle = bezczynnosc_s()
    log("bezczynność %.0f s" % idle)
    if idle >= 600:
        subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "studio_okno.py"), "--na-wierzch"], capture_output=True)
    else:
        log("ktoś pracuje przy komputerze — okna Studio nie wysuwam (film może być czarny)")
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402

    WYNIKI, LISTA = {}, []

    def zapisz(k, v):
        WYNIKI[k] = v
        with open(os.path.join(wyj, "wyniki.json"), "w", encoding="utf-8") as f:
            json.dump(WYNIKI, f, ensure_ascii=False, indent=1)

    def punkt(kod, ok, opis):
        LISTA.append((kod, "OK" if ok else "BŁĄD", opis))
        log("%s %s — %s" % (kod, LISTA[-1][1], opis))
        with open(os.path.join(wyj, "lista.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join("%s %-4s %s" % x for x in LISTA) + "\n")

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, studio)

        def call(n, a=None, timeout=None):
            d = dict(a or {})
            d["studio_id"] = sid
            return s.call(n, d, timeout=timeout)

        def luau(kod, dm):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
            if r["is_error"]:
                raise StudioError(r["text"][:800])
            return (r["text"] or "").strip()

        def js(kod, dm):
            t = luau(kod, dm)
            try:
                v = json.loads(t)
                return json.loads(v) if isinstance(v, str) else v
            except ValueError:
                return {"surowe": t[:300]}

        def czekaj(f, limit, krok=0.3):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    w = f()
                    if w:
                        return w
                except StudioError:
                    pass
                time.sleep(krok)
            return None

        stan = call("get_studio_state")["text"]
        if "Current Studio Mode: Edit" not in stan:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        log("Play:", call("start_stop_play", {"is_start": True})["text"][:80])
        klip = None
        try:
            czekaj(lambda: "true" == luau('local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)', "Client"), 60)
            sv = czekaj(lambda: (lambda w: w if w.get("gotowa") else None)(js(KOD["serwer"], "Server")), 60)
            zapisz("serwer_start", sv)
            punkt("K01", bool(sv and sv.get("gotowy") and str(sv.get("zgodnosc", "")).startswith("OK") and sv.get("proba")
                              and not sv.get("klucz") and not sv.get("otwarta")),
                  "pakiet gotowy, %s, tryb próby %s, brama zamknięta bez klucza" % (sv and sv.get("zgodnosc"), sv and sv.get("proba")))
            # ekran wyboru klasy i rasy: Enter jak gracz (ClassSelectClient trzyma kamerę, dopóki ekran jest otwarty);
            # gdy klawisze nie dojdą — zdalne zdarzenia i zamknięcie ekranu haczykiem (kamera może zostać na sali)
            for _ in range(12):
                w = js(KOD["wybor_stan"], "Client")
                if w.get("klasa") and w.get("rasa") and not w.get("ekran") and w.get("kamera") == "Custom":
                    break
                call("user_keyboard_input", {"actions": [{"action": "keyPress", "key_code": "Return"}],
                                             "datamodel_type": "Client"}, timeout=60)
                time.sleep(1.6)
            w = js(KOD["wybor_stan"], "Client")
            zapisz("wybor", w)
            if not (w.get("klasa") and w.get("rasa")) or w.get("ekran"):
                luau(KOD["wybor"], "Client")
                time.sleep(1.0)
                luau(KOD["zamknij_wybor"], "Client")
            kl = czekaj(lambda: (lambda w: w if w.get("kot") else None)(js(KOD["klient"], "Client")), 25)
            punkt("K02", bool(kl), "klasa i rasa wybrane, kot rasy w KotyRasSwiatLokalne")
            luau(KOD["ukryj"], "Client")
            time.sleep(2.0)
            kl = js(KOD["klient"], "Client")
            kr = (kl or {}).get("krol") or {}
            if not kr.get("jest"):
                # gracz za daleko od bramy (król stoi do 160 st) — przenieś pod bramę i poczekaj
                mb = js(H + 'local b = workspace.MiasteczkoBazar.BramaLesna:GetPivot().Position '
                        'return H:JSONEncode({ b.X, b.Y, b.Z })', "Server")
                luau(GR + 'gracz.Character.HumanoidRootPart.CFrame = CFrame.new(%f, %f, %f)' % (mb[0] - 25, mb[1] + 4, mb[2]) + ' return "ok"', "Server")
                kl = czekaj(lambda: (lambda w: w if (w.get("krol") or {}).get("jest") else None)(js(KOD["klient"], "Client")), 15)
                kr = (kl or {}).get("krol") or {}
            sv = js(KOD["serwer"], "Server")
            zapisz("przed_scenka", {"klient": kl, "serwer": sv})
            punkt("K03", bool(kr.get("jest") and not sv.get("klucz")),
                  "król stoi przy bramie (%s), klucza brak po %.0f s gry" % (kr.get("miejsce"), 0))
            m = kr.get("miejsce") or [0, 0, 0]
            if isinstance(m, dict):
                m = [m.get("X", 0), m.get("Y", 0), m.get("Z", 0)]
            luau(KOD["ustaw"] % (m[0] - 30, m[1], m[2], m[0], m[1], m[2]), "Server")
            time.sleep(1.2)
            if film:
                r = call("video_capture", {"is_start": True, "datamodel_type": "Client"})
                klip = not r["is_error"]
                log("film:", r["text"][:120])
            time.sleep(0.8)
            luau(KOD["blisko"] % (m[0], m[1], m[2]), "Server")
            # etapy scenki (co 0,15 s)
            widziane, t0, klucz_przy = [], time.time(), None
            while time.time() - t0 < 60:
                try:
                    e, kz = luau(KOD["etap"], "Client").strip('"').split("|")
                except (StudioError, ValueError):
                    time.sleep(0.2)
                    continue
                if e != "nil" and (not widziane or widziane[-1][0] != e):
                    widziane.append((e, round(time.time() - t0, 2)))
                    log("  etap:", e, "klucz:", kz)
                if kz == "true" and klucz_przy is None:
                    klucz_przy = widziane[-1][0] if widziane else None
                if e in ("koniec", "przerwana"):
                    break
                time.sleep(0.15)
            time.sleep(1.5)
            if klip:
                r = call("video_capture", {"is_start": False, "datamodel_type": "Client"}, timeout=300)
                try:
                    w = json.loads(r["text"])
                    surowy = os.path.join(wyj, "krol_surowy.mp4")
                    shutil.copyfile(w["artifacts"]["video"], surowy)
                    zapisz("film_surowy", surowy)
                except (ValueError, KeyError, OSError) as e:
                    log("film: nie wyszedł:", e, r["text"][:200])
                    klip = None
            zapisz("etapy", widziane)
            nazwy = [e for e, _ in widziane]
            punkt("K04", nazwy[-1:] == ["koniec"] and all(e in nazwy for e in ETAPY if e not in ("start", "otwarcie")),
                  "etapy: %s" % " → ".join("%s@%.1f" % x for x in widziane))
            sv = js(KOD["serwer"], "Server")
            kl = js(KOD["klient"], "Client")
            zapisz("po_scence", {"serwer": sv, "klient": kl, "klucz_w_etapie": klucz_przy})
            punkt("K05", bool(sv.get("klucz") and sv.get("otwarta") and klucz_przy in ("zlapany", "marsz")),
                  "klucz przyznany w etapie %s, brama otwarta %s (klucze %s, otwarcia %s, odmowa %s)"
                  % (klucz_przy, sv.get("otwarta"), sv.get("klucze"), sv.get("otwarcia"), sv.get("odmowa")))
            punkt("K06", bool(not (kl.get("krol") or {}).get("jest") and kl.get("kamera") == "Enum.CameraType.Custom"
                              and kl.get("animate") and not kl.get("kotwica")),
                  "po scence: król %s, kamera %s, Animate %s, korzeń zakotwiczony %s"
                  % ((kl.get("krol") or {}).get("jest"), kl.get("kamera"), kl.get("animate"), kl.get("kotwica")))
            kons = call("get_console_output")["text"] or ""
            zle = [l for l in kons.splitlines() if ("BramaKlodka" in l or "KrolBramy" in l or "ScenkaBramy" in l or "RigNpc" in l)
                   and ("error" in l.lower() or "scenka" in l.lower() or "przerwana" in l.lower() or "Stack" in l)]
            zapisz("konsola_zle", zle[:30])
            punkt("K07", not zle, "konsola: %d wpisów pakietu z błędem" % len(zle))
            if "--bramy-krain" in argv:
                bramy_krain(call, luau, js, czekaj, punkt, zapisz, wyj, film)
        finally:
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:80])
            czekaj(lambda: "Current Studio Mode: Edit" in call("get_studio_state")["text"], 40, 0.5)
    for nazwa in ("film_bagna_surowy",):
        if WYNIKI.get(nazwa):
            cel = os.path.join(wyj, "brama_%s.mp4" % ID_BRAMY)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", WYNIKI[nazwa], "-map", "0:v:0", "-map", "0:a?",
                            "-vf", r"crop=trunc(min(iw\,ih*16/9)/2)*2:trunc(min(ih\,iw*9/16)/2)*2,scale=1280:720,fps=30,format=yuv420p",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-c:a", "aac", "-b:a", "96k", "-movflags",
                            "+faststart", cel], check=False)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cel, "-vf", "fps=1/1.5,scale=480:-1,tile=4x3", "-frames:v", "1",
                            "-q:v", "4", os.path.join(wyj, "brama_%s_plansza.jpg" % ID_BRAMY)], check=False)
    if klip and WYNIKI.get("film_surowy"):
        surowy = WYNIKI["film_surowy"]
        cel = os.path.join(wyj, "krol_daje_klucz.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", surowy, "-map", "0:v:0", "-map", "0:a?",
                        "-vf", r"crop=trunc(min(iw\,ih*16/9)/2)*2:trunc(min(ih\,iw*9/16)/2)*2,scale=1280:720,fps=30,format=yuv420p",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart",
                        cel], check=False)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cel, "-vf", "fps=1/2,scale=480:-1,tile=4x4", "-frames:v", "1",
                        "-q:v", "4", os.path.join(wyj, "krol_daje_klucz_plansza.jpg")], check=False)
        zapisz("film", cel)
    bledy = [x for x in LISTA if x[1] != "OK"]
    log("WYNIK: %d/%d OK" % (len(LISTA) - len(bledy), len(LISTA)))
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()
