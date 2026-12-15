#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba scenki „król daje klucz” przy Bramie Leśnej w Play (29.11.2026) + krótkie demo wideo — wyniki POZA repo.

    python -B swiat/brama_klodka/testy/proba_krola.py <folder wyników POZA repo> [--studio <id>] [--bez-filmu] [--kowal]
                                                      [--bramy-krain [--brama bagno|dzungla|pustynia]] [--film-tylko-bramy] [--bez-okna] [--zrzuty-scenki]

Play tylko przez tools/studio_mcp.py (znacznik próby: serwer stanu gracza nie czyta i nie pisze prawdziwego zapisu;
pakiet bramy i tak jest w trybie próby — stan bramy tylko w pamięci). Przebieg:
  K01 pakiet gotowy (serwer, klient, zgodność logiki, tryb próby), brama zamknięta, bez klucza;
  K02 wybór klasy i rasy jak z ekranu wyboru (ChooseClass, ChooseRace) — kot rasy powstaje (KotyRasSwiatLokalne);
  --kowal (1.12.2026, poprawka po próbie K04 z 30.11): KW1 E przy kowalu z boku przy słupie frontu (kamera za plecami
      oparta o słup) i KW2 od frontu z uliczki — E otwiera okno kowala; zamknięcie jego X;
  K03 król stoi przy bramie z wykrzyknikiem (SterowanieKlienta „krol”), a klucza dalej nie ma (nie ma klucza po 5 s);
  K04 gracz idzie do króla (Humanoid:MoveTo u klienta) — scenka rusza sama i przechodzi przez etapy: start, rzut, lot,
      zlapany, marsz, skok, wisi, otwarcie, brama, pozegnanie, znika, przelot, powrot, koniec (atrybut KrolScena);
  K05 klucz przyznany w chwili złapania (BramaKlucz przed etapem „marsz”), brama otwarta (BramaOtwarta);
  K06 po scence: król zniknął, kamera Custom, skrypt Animate postaci włączony, korzeń postaci nie zakotwiczony;
  K07 konsola bez błędów pakietu (BramaKlodka / scenka króla / KotScenki / CutscenkaBiomu);
  K08 (1.12.2026) zaraz po otwarciu — w tej samej scenie — przelot przez Las (serwer cutscenki: „widział” Las, licznik +1).
  --bramy-krain (swiat/bramy_krain, ten sam Play; od 3.12.2026 scenka z kluczem jak u króla): gracz w krainie 45 st
  przed bramą, serwer ustawia PokonalStraznikaLasu jak po wygranej ze Strażnikiem Gaju → B01 kłódka i łańcuch Bagna,
  wrota zamknięte; B02 scenka rusza sama, a jej etapy idą po kolei (atrybut BramaKrainyCzasy): klucz (wypada ze
  strażnika) → podnosi (kot) → marsz → skok → wisi → obrot → pekniecie → wrota → przelot → koniec, klucz widać w scenie;
  B03 w tej samej scenie przelot przez Bagno (serwer: „widział”, licznik +1); B04 kamera Custom, E włączone, postać
  wolna (Animate, prędkość jak przed scenką), zapora, pasy i klucz zdjęte, brama otwarta; B05 wejście do Bagna po
  scenie nie powtarza przelotu; B06 konsola bez błędów bram krain; zrzuty z dopiskiem _0312.
  B01 sprawdza też, że czarne pasy „Szczelina” oryginalnych skrzydeł są schowane; B07 (3.12.2026, uwaga Karola po filmie):
  w scence pokonany strażnik leży (zwłoki ze szablonu strażnika, klip „upadek”: wysokość części ≤ 70% stojącego,
  atrybut BramaKrainyZwlok), a po scence zwłok nie ma; B08: pasy kinowe (BramaKino) nie znikają na czas przelotu
  (cutscenka nie chowa ich z HUD-em).
  --film-tylko-bramy: film tylko scenki bramy krainy (scenka króla bez filmu).
  --pomin (15.12.2026, Karol: SKIP przy drugim oglądaniu): P01 pierwsza scenka bez przycisku SKIP, po niej gracz „widział”
      (atrybut BramaKrolWidzial); P02 brama od nowa (haczyk serwera „reset”), druga scenka rusza — przycisk SKIP widać,
      co najmniej 44 pkt, w obszarze bezpiecznym (GUI BramaKinoNapisy); P03 SKIP (haczyk „krolPomin” = dotknięcie)
      kończy scenkę w kilka sekund: etap „pominieta”, brama otwarta, król zniknął, kamera Custom, postać wolna, bez
      przelotu; P04 konsola bez błędów pakietu; zrzut scenka_pomin_1512 (z Device Simulatorem: telefon); P05 (16.12.2026)
      reset próby zamyka skrzydła u klienta (haczyk klienta „reset”) — druga scenka gra przy zamkniętych wrotach.
  --bez-okna: nie wysuwa okna Studio na wierzch (zrzut i film mogą wyjść czarne, gdy okno w tle nie rysuje).
  --zrzuty-scenki (15.12.2026): zrzuty w scenie króla — zdanie o porwanej kotce w dolnym pasie (etap kotka) i dymek
      GOT IT! (etap zlapany); z Device Simulatorem ustawionym przed próbą pokazują pasy i napisy na telefonie.
Film: narzędzie MCP video_capture (obraz gry z dźwiękiem), ffmpeg tnie do 1280 × 720; plansza klatek obok filmu.
"""
import json
import os
import re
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

ETAPY = ["start", "rzut", "lot", "zlapany", "marsz", "skok", "wisi", "otwarcie", "brama", "pozegnanie", "znika", "przelot",
         "powrot", "koniec"]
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
    # 16.12.2026: obrót skrzydeł u klienta (kąt w stopniach wokół pionu, pierwsza część każdego skrzydła)
    "skrzydla": H + ('local m = workspace.MiasteczkoBazar:FindFirstChild("BramaLesna") '
                     'local function kat(n) local w = m and m:FindFirstChild(n) local g = w and w:FindFirstChild("Wrota") '
                     'local p = g and (if g:IsA("BasePart") then g else g:FindFirstChildWhichIsA("BasePart", true)) '
                     'if not p then return false end local l = p.CFrame.LookVector '
                     'return math.floor(math.deg(math.atan2(l.X, l.Z)) * 10 + 0.5) / 10 end '
                     'return H:JSONEncode({ lewe = kat("WrotaLewe"), prawe = kat("WrotaPrawa") })'),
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
    "czasy": BK + 'return tostring(BK and BK:GetAttribute("BramaKrainyCzasy"))',
    "marsz": BK + 'return tostring(BK and BK:GetAttribute("BramaKrainyMarsz"))',
    "przed": H + ('local k = workspace:FindFirstChild("%s") local m = k and k:FindFirstChild("DanePasa", true) '
                  'local d = m and require(m) return H:JSONEncode(d and d.przedBrama.punkt or {})') % GRA_B,
    "ustaw": GR + ('local r = gracz.Character.HumanoidRootPart r.AssemblyLinearVelocity = Vector3.zero '
                   'r.CFrame = CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)) return "ok"'),
    "pokonal": GR + 'gracz:SetAttribute("%s", true) return "ok"' % ATR_B,
    "zapora": 'return tostring(workspace:FindFirstChild("ZaporaBramyKrainy") ~= nil)',
    # pasy kinowe scenki bramy: istnieją i są włączone ("true"/"false")
    "kino": ('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("BramaKino") '
             'return tostring(g ~= nil and g.Enabled)'),
}


CS = 'local c = workspace:FindFirstChild("CutscenkaBiomu") '
KOD_CS = {
    # stan przelotów krain u gracza (serwer pakietu cutscenki, swiat/cutscenka_biomu)
    "gracz": H + CS + ('if not c then return H:JSONEncode({ brak = true }) end '
                       'local g = game:GetService("Players"):GetPlayers()[1] '
                       'local o = c.Sygnaly.SterowanieCutscenki:Invoke("gracz", g) or {} '
                       'return H:JSONEncode({ faza = o.faza, widziane = o.widziane, ostatnia = o.ostatnia, '
                       'licznik = c:GetAttribute("LicznikCutscenek") or 0 })'),
    "trwa": CS + 'return tostring(c ~= nil and c:GetAttribute("KlientTrwa") == true)',
    # po sekwencji: kamera, E, drążek, kotwica postaci
    "po": H + ('local lp = game:GetService("Players").LocalPlayer local r = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart") '
               'local h = lp.Character and lp.Character:FindFirstChildOfClass("Humanoid") '
               'local a = lp.Character and lp.Character:FindFirstChild("Animate") '
               'return H:JSONEncode({ kamera = workspace.CurrentCamera.CameraType.Name, '
               'e = game:GetService("ProximityPromptService").Enabled, kotwica = r ~= nil and r.Anchored, '
               'zapora = workspace:FindFirstChild("ZaporaBramyKrainy") ~= nil, kino = lp.PlayerGui:FindFirstChild("BramaKino") ~= nil, '
               'ws = h and h.WalkSpeed, animate = a ~= nil and not a.Disabled })'),
}
KW = 'local k = workspace:FindFirstChild("KowalProba") '
KOD_KW = {
    "e": H + KW + ('local e = k and k:FindFirstChild("Kuznia") e = e and e:FindFirstChild("E") '
                   'local pp = e and e:FindFirstChild("Podpowiedz") if not pp then return H:JSONEncode({}) end '
                   'return H:JSONEncode({ p = { e.Position.X, e.Position.Y, e.Position.Z }, wl = pp.Enabled, '
                   'zasieg = pp.MaxActivationDistance })'),
    "okno": H + ('local pg = game:GetService("Players").LocalPlayer.PlayerGui local g = pg:FindFirstChild("OknoKowala") '
                 'local o = pg:FindFirstChild("KowalProbaOkno") '
                 'return H:JSONEncode({ jest = g ~= nil, pawel = g ~= nil and g:IsA("ScreenGui") and g.Enabled, '
                 'proba = o ~= nil and o:IsA("ScreenGui") and o.Enabled })'),
    # gracz w punkcie p przodem do E (serwer przenosi postać)
    "stan": GR + ('local p = Vector3.new(%f, %f, %f) local e = Vector3.new(%f, p.Y, %f) '
                  'gracz.Character:PivotTo(CFrame.lookAt(p, e)) gracz.Character.HumanoidRootPart.AssemblyLinearVelocity = Vector3.zero '
                  'return "ok"'),
    # kamera postaci za plecami (12 st): moduł kamery Robloxa przysuwa ją przed przeszkodę (słup frontu)
    "kamera_za": H + ('local lp = game:GetService("Players").LocalPlayer local cam = workspace.CurrentCamera '
                      'local h = lp.Character.HumanoidRootPart cam.CameraType = Enum.CameraType.Custom '
                      'cam.CFrame = CFrame.lookAt(h.Position - h.CFrame.LookVector * 12 + Vector3.new(0, 3, 0), h.Position) '
                      'task.wait(0.6) local g = lp.Character:FindFirstChild("Head") '
                      'return H:JSONEncode({ (cam.CFrame.Position - (g and g.Position or h.Position)).Magnitude })'),
    "zamknij_probne": KW + 'if k then pcall(function() k.Sygnaly.SterowanieKlienta:Invoke("zamknij") end) end return "ok"',
}


def kowal_e(call, luau, js, czekaj, punkt, zapisz, zrzut):
    """E przy kowalu (1.12.2026, poprawka po próbie K04 z 30.11): z boku przy słupie frontu (kamera oparta o słup)
    i od frontu z uliczki — E otwiera okno kowala (Pawła albo próbne)."""
    e = js(KOD_KW["e"], "Server")
    if not e.get("p"):
        punkt("KW1", False, "brak KowalProba/Kuznia/E")
        return
    ex, ey, ez = e["p"]
    zapisz("kowal_e", e)
    # front kuźni patrzy na −z świata (ry 180): bok = przy prawym słupie frontu, kamera za plecami przez słup
    miejsca = [("KW1", "z boku przy słupie", (ex - 3.25, ez - 3.1)), ("KW2", "od frontu z uliczki", (ex, ez - 5.2))]
    for kod, opis, (px, pz) in miejsca:
        luau(KOD_KW["stan"] % (px, ey + 0.2, pz, ex, ez), "Server")
        time.sleep(1.2)
        odl = (js(KOD_KW["kamera_za"], "Client") or [0])[0]
        time.sleep(0.8)
        if kod == "KW1":
            zrzut("kowal_e_z_boku_0112")
        call("user_keyboard_input", {"actions": [{"action": "keyPress", "key_code": "E"}], "datamodel_type": "Client"},
             timeout=60)
        ok = czekaj(lambda: (lambda w: w if (w.get("pawel") or w.get("proba")) else None)(js(KOD_KW["okno"], "Client")), 6)
        zapisz("kowal_" + kod, {"okno": ok, "kamera_od_glowy": odl})
        punkt(kod, bool(ok), "%s: E → okno kowala %s (kamera %.1f st od głowy, E włączone %s, zasięg %s)"
              % (opis, ok, odl, e.get("wl"), e.get("zasieg")))
        if ok and ok.get("pawel"):
            call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                {"action": "moveTo", "instance_path": "LocalPlayer.PlayerGui.OknoKowala.Panel.CloseButton"},
                {"action": "mouseButtonClick", "mouse_button": "left"}]})
            czekaj(lambda: not js(KOD_KW["okno"], "Client").get("pawel"), 4)
        luau(KOD_KW["zamknij_probne"], "Client")
        time.sleep(0.5)


SKRZYDLA = {}  # obrót skrzydeł przed pierwszą scenką (zamknięte) — P05
ETAPY_BRAMY = ["klucz", "podnosi", "marsz", "skok", "wisi", "obrot", "pekniecie", "wrota", "przelot", "koniec"]


def pominiecie(call, luau, js, czekaj, punkt, zapisz, zrzut, m):
    """--pomin (15.12.2026): SKIP scenki króla przy drugim oglądaniu (P01–P04)."""
    from studio_mcp import StudioError  # noqa: E402
    sterK = H + K + 'return H:JSONEncode(K.Sygnaly.SterowanieKlienta:Invoke("%s"))'
    pierwsza = luau(K + 'return tostring(K:GetAttribute("KrolPomijanie"))', "Client")
    widzial = luau(GR + 'return tostring(gracz:GetAttribute("BramaKrolWidzial"))', "Server")
    punkt("P01", pierwsza == "false" and widzial == "true",
          "pierwsza scenka: SKIP %s (ma nie być), po niej gracz widział: %s" % (pierwsza, widzial))
    # brama od nowa (stan w pamięci serwera; znacznik próby — bez prawdziwego zapisu), król wraca, druga scenka
    r = luau(H + GR + K + 'return H:JSONEncode(K.Sygnaly.SterowanieSerwera:Invoke("reset", gracz))', "Server")
    log("  reset bramy:", r[:120])
    # 16.12.2026: haczyk serwera zamyka bramę tylko w stanie gracza — skrzydła u klienta zostawały otwarte po pierwszej
    # scence (w ujęciu ze zdaniem o kotce skrzydło zasłaniało lewą część kadru); haczyk klienta „reset” je zamyka
    czekaj(lambda: luau(GR + 'return tostring(gracz:GetAttribute("BramaOtwarta"))', "Server") != "true" or None, 5)
    otwarte = js(KOD["skrzydla"], "Client")
    rk = js(sterK % "reset", "Client")
    skrz = js(KOD["skrzydla"], "Client")
    zapisz("pomin_reset", {"klient": rk, "przed_scenka": SKRZYDLA.get("przed"), "po_scence": otwarte, "po_resecie": skrz})

    def blisko_kata(a, b):
        return isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs((a - b + 180) % 360 - 180) < 1.0
    przed = SKRZYDLA.get("przed") or {}
    punkt("P05", rk is True and all(blisko_kata(skrz.get(n), przed.get(n)) for n in ("lewe", "prawe")),
          "reset próby zamyka skrzydła u klienta: przed scenką %s, po scence %s, po resecie %s" % (przed, otwarte, skrz))
    luau(KOD["ustaw"] % (m[0] - 30, m[1], m[2], m[0], m[1], m[2]), "Server")
    kr = czekaj(lambda: (lambda w: w if (w.get("krol") or {}).get("jest") else None)(js(KOD["klient"], "Client")), 20)
    luau(KOD["blisko"] % (m[0], m[1], m[2]), "Server")
    t0 = time.time()
    przycisk = czekaj(lambda: (lambda w: w if w.get("widac") else None)(js(sterK % "krolPrzycisk", "Client")), 12, 0.2)
    przycisk = przycisk or js(sterK % "krolPrzycisk", "Client")
    zapisz("pomin_przycisk", {"krol_przed": (kr or {}).get("krol"), "przycisk": przycisk})
    time.sleep(1.0)
    zrzut("scenka_pomin_1512")
    p = przycisk or {}
    w_bezp = bool(p.get("jest") and p["x"] >= p["gx"] - 1 and p["y"] >= p["gy"] - 1
                  and p["x"] + p["w"] <= p["gx"] + p["gw"] + 1 and p["y"] + p["h"] <= p["gy"] + p["gh"] + 1)
    punkt("P02", bool(p.get("widac") and p.get("h", 0) >= 44 and w_bezp),
          "druga scenka: SKIP widać po %.1f s, %s × %s pkt, w obszarze bezpiecznym %s (GUI %s × %s)"
          % (time.time() - t0, p.get("w"), p.get("h"), w_bezp, p.get("gw"), p.get("gh")))
    etap_przed = luau(K + 'return tostring(K:GetAttribute("KrolScena"))', "Client")
    ok_pomin = luau(K + 'return tostring(K.Sygnaly.SterowanieKlienta:Invoke("krolPomin"))', "Client")
    tp = time.time()
    etapy = []
    while time.time() - tp < 20:
        try:
            e = luau(K + 'return tostring(K:GetAttribute("KrolScena"))', "Client")
        except StudioError:
            time.sleep(0.2)
            continue
        if not etapy or etapy[-1] != e:
            etapy.append(e)
        if e in ("koniec", "przerwana"):
            break
        time.sleep(0.15)
    trwa = time.time() - tp
    time.sleep(1.0)
    sv = js(KOD["serwer"], "Server")
    kl = js(KOD["klient"], "Client")
    po = js(KOD_CS["po"], "Client")
    zapisz("pomin_po", {"etap_przed": etap_przed, "pomin": ok_pomin, "etapy": etapy, "trwa_s": round(trwa, 2), "serwer": sv,
                        "klient": kl, "po": po})
    punkt("P03", ok_pomin == "true" and etapy[-1:] == ["koniec"] and "pominieta" in etapy and "przelot" not in etapy
          and trwa < 6 and sv.get("otwarta") is True and not (kl.get("krol") or {}).get("jest")
          and kl.get("kamera") == "Enum.CameraType.Custom" and not kl.get("kotwica") and po.get("e") is True,
          "SKIP w etapie %s: %s → koniec po %.1f s (%s), brama otwarta %s, król %s, kamera %s, kotwica %s, E %s"
          % (etap_przed, ok_pomin, trwa, " → ".join(etapy), sv.get("otwarta"), (kl.get("krol") or {}).get("jest"),
             kl.get("kamera"), kl.get("kotwica"), po.get("e")))
    kons = call("get_console_output")["text"] or ""
    zle = [l for l in kons.splitlines() if ("BramaKlodka" in l or "KrolBramy" in l or "ScenkaBramy" in l)
           and any(s in l.lower() for s in ("error", "stack", "pominięcie scenki"))]
    zapisz("pomin_konsola", zle[:20])
    punkt("P04", not zle, "konsola po pominięciu: %d wpisów pakietu z błędem" % len(zle))


def bramy_krain(call, luau, js, czekaj, punkt, zapisz, wyj, film, zrzut):
    """Brama krainy (swiat/bramy_krain) w tym samym Play, od 3.12.2026: po „wygranej” ze strażnikiem (haczyk: atrybut
    jak z serwera pasa) jedna scenka na wzór sceny z królem — klucz wypada ze strażnika, kot go podnosi i otwiera nim
    bramę, zaraz przelot krainy za bramą; klucz tylko w scenie (do ekwipunku nic nie przybywa)."""
    stan = js(KOD_BK["stan"], "Client")
    zapisz("bramy_krain_start", stan)
    # okno Studio w tle zwykle nie rysuje (zrzut wisi albo jest czarny) — jeden próbny zrzut z krótkim limitem; gdy nie
    # wyjdzie albo jest czarny, zrzutów i filmu w scence nie robimy (zrzut wisiałby w trakcie scenki i psuł odpytywanie)
    rysuje = False
    cel0 = zrzut("render_sprawdzenie_0312", 20)
    if cel0:
        try:
            from PIL import Image, ImageStat
            rysuje = ImageStat.Stat(Image.open(cel0).convert("L")).mean[0] > 8
        except Exception as e:  # noqa: BLE001
            log("render: ", e)
    zapisz("studio_rysuje", rysuje)
    log("Studio w tle rysuje:", rysuje)
    if not rysuje:
        film = False
    przed = js(KOD_BK["przed"], "Server")
    if not przed or stan.get("brak"):
        punkt("B01", False, "brak kontenera BramyKrain albo danych %s" % GRA_B)
        return
    x, y, zz = przed
    # przelot krainy, w której stoi brama, nie należy do tej próby — jak u gracza, który już go widział
    luau(GR + 'gracz:SetAttribute("%s", true) return "ok"' % PRZELOT_B, "Server")
    # dalsze krainy wpuszczają tylko gracza, który pokonał strażników wcześniejszych (serwer pasa cofa resztę)
    for wczesniejszy in {"dzungla": ["PokonalStraznikaLasu"], "pustynia": ["PokonalStraznikaLasu", "PokonalStraznikaBagna"]}.get(ID_BRAMY, []):
        luau(GR + 'gracz:SetAttribute("%s", true) return "ok"' % wczesniejszy, "Server")
    # gracz w krainie, 45 st przed przedbramiem (za miejscem strażnika — klucz leci od strażnika ku kotowi)
    luau(KOD_BK["ustaw"] % (x - 45, y + 4, zz, x, y + 4, zz), "Server")
    time.sleep(3.0)
    stan = js(KOD_BK["stan"], "Client")
    sb = stan.get(ID_BRAMY) or {}
    punkt("B01", sb.get("stan") == "zamknieta" and not sb.get("szczelinyWidoczne"),
          "brama %s zamknięta z kłódką krainy, czarnych pasów skrzydeł widocznych %s z %s: %s"
          % (ID_BRAMY, sb.get("szczelinyWidoczne"), sb.get("szczeliny"), sb))
    # wejście do krainy bramy mogło puścić jej przelot (serwer cutscenki pamięta „widział” po swojemu) — próba zaczyna
    # się, gdy kamera wróciła za gracza i nic nie trwa (jak po prawdziwej walce: scenka czeka na spokój)
    spokoj = czekaj(lambda: (lambda p: p if p.get("kamera") == "Custom" and luau(KOD_CS["trwa"], "Client") == "false"
                                       else None)(js(KOD_CS["po"], "Client")), 45, 0.5)
    zapisz("spokoj_przed_pokonaniem", bool(spokoj))
    time.sleep(1.0)
    cs0 = js(KOD_CS["gracz"], "Server")
    zapisz("przelot_przed", cs0)
    po0 = js(KOD_CS["po"], "Client")
    zapisz("przed_scenka_bramy", po0)
    klip = False
    if film:
        r = call("video_capture", {"is_start": True, "datamodel_type": "Client"})
        klip = not r["is_error"]
        zapisz("film_bramy_start", time.time())
    luau(KOD_BK["pokonal"], "Server")
    t0 = time.time()
    zapisz("pokonal_t0", t0)
    etapy, zrobione, klucz_w_scenie, zwlok_w_scenie, kino_probki = [], set(), None, None, []
    # zrzuty w chwilach: klucz w locie, klucz w łapie, wrota, przelot (zrzut wstrzymuje odpytywanie — kolejność etapów
    # i tak daje atrybut BramaKrainyCzasy)
    chwile = {"klucz": (1.5, "klucz_wypada"), "podnosi": (1.0, "kot_podnosi_klucz"), "wrota": (0.9, "otwarcie"),
              "przelot": (6.0, "przelot")} if rysuje else {}
    while time.time() - t0 < 120:
        v = luau(KOD_BK["etap"], "Client").strip('"')
        if not etapy or etapy[-1][0] != v:
            etapy.append((v, round(time.time() - t0, 2)))
            print("  brama:", v, flush=True)
        n = v.split(":", 1)[-1] if v.startswith(ID_BRAMY + ":") else None
        if n == "podnosi" and klucz_w_scenie is None:
            st_p = (js(KOD_BK["stan"], "Client") or {}).get(ID_BRAMY) or {}
            klucz_w_scenie, zwlok_w_scenie = st_p.get("klucz"), st_p.get("zwlok")
        if n in ("wrota", "przelot"):
            kino_probki.append((n, luau(KOD_BK["kino"], "Client").strip('"')))
        if n in chwile and n not in zrobione and (n != "przelot" or luau(KOD_CS["trwa"], "Client") == "true"):
            zrobione.add(n)
            time.sleep(chwile[n][0])
            zrzut("brama_%s_%s_0312" % (ID_BRAMY, chwile[n][1]))
        if v.endswith(":koniec"):
            break
        time.sleep(0.15)
    time.sleep(1.5)
    if klip:
        r = call("video_capture", {"is_start": False, "datamodel_type": "Client"}, timeout=300)
        try:
            w = json.loads(r["text"])
            shutil.copyfile(w["artifacts"]["video"], os.path.join(wyj, "brama_%s_surowy.mp4" % ID_BRAMY))
            zapisz("film_bagna_surowy", os.path.join(wyj, "brama_%s_surowy.mp4" % ID_BRAMY))
        except (ValueError, KeyError, OSError) as ex:
            print("film bramy: nie wyszedł:", ex, flush=True)
    zapisz("etapy_bramy", etapy)
    czasy = luau(KOD_BK["czasy"], "Client").strip('"')
    zapisz("czasy_bramy", czasy)
    zapisz("marsz_bramy", luau(KOD_BK["marsz"], "Client").strip('"'))
    # „bagno: start 0.00, klucz 0.01, podnosi 3.10, …” → [(etap, s)]
    lista = []
    if czasy.startswith(ID_BRAMY + ":"):
        for kawalek in czasy.split(":", 1)[1].split(","):
            e = kawalek.strip().rsplit(" ", 1)
            if len(e) == 2:
                lista.append((e[0], float(e[1])))
    nazwy = [e for e, _ in lista if e != "start"]
    start = next((t for e, t in etapy if e.startswith(ID_BRAMY + ":")), None)
    punkt("B02", start is not None and start < 12 and nazwy == ETAPY_BRAMY and klucz_w_scenie is True,
          "scenka ruszyła sama po %s s; etapy po kolei: %s; klucz w scenie %s"
          % (start, " → ".join("%s@%.1f" % x for x in lista), klucz_w_scenie))
    cs1 = js(KOD_CS["gracz"], "Server")
    zapisz("przelot_po", cs1)
    ost = cs1.get("ostatnia") or {}
    if ID_BRAMY == "pustynia":
        # Pustyni nie ma w pakiecie cutscenki: po otwarciu kamera wraca od razu, licznik przelotów bez zmian
        punkt("B03", nazwy[-1:] == ["koniec"] and (cs1.get("licznik") or 0) == (cs0.get("licznik") or 0),
              "Pustynia bez przelotu: etapy kończą się na %s, licznik przelotów %s → %s"
              % (nazwy[-2:], cs0.get("licznik"), cs1.get("licznik")))
    else:
        punkt("B03", nazwy[-1:] == ["koniec"] and "przelot" in nazwy and nazwy.index("przelot") > nazwy.index("wrota")
              and ost.get("biom") == ID_BRAMY and ost.get("wynik") == "koniec" and (cs1.get("widziane") or {}).get(ID_BRAMY) is True
              and (cs1.get("licznik") or 0) == (cs0.get("licznik") or 0) + 1,
              "przelot krainy %s w tej samej scenie: ostatni przelot %s, widział %s, licznik %s → %s"
              % (ID_BRAMY, ost, (cs1.get("widziane") or {}).get(ID_BRAMY), cs0.get("licznik"), cs1.get("licznik")))
    time.sleep(1.5)  # klucz, kłódka i ogniwa znikają 2,5 s po otwarciu
    po = js(KOD_CS["po"], "Client")
    st = (js(KOD_BK["stan"], "Client") or {}).get(ID_BRAMY) or {}
    zapisz("po_sekwencji", {"po": po, "brama": st})
    punkt("B04", po.get("kamera") == "Custom" and po.get("e") is True and not po.get("kotwica") and not po.get("zapora")
          and not po.get("kino") and st.get("stan") == "otwarta" and po.get("animate") is True
          and po.get("ws") == po0.get("ws") and not st.get("klucz"),
          "po scenie: kamera %s, E %s, kotwica %s, zapora %s, pasy %s, brama %s, Animate %s, prędkość %s (przed %s), klucz %s"
          % (po.get("kamera"), po.get("e"), po.get("kotwica"), po.get("zapora"), po.get("kino"), st.get("stan"),
             po.get("animate"), po.get("ws"), po0.get("ws"), st.get("klucz")))
    # B07: pokonany strażnik leży w scence (zwłoki z klipu „upadek”), po scence ich nie ma
    m = re.match(r"^(klip|bryla).*?wysokość ([0-9.]+) z ([0-9.]+)", str(zwlok_w_scenie or ""))
    lezy = bool(m) and float(m.group(2)) <= 0.7 * float(m.group(3))
    zapisz("zwlok_w_scenie", zwlok_w_scenie)
    punkt("B07", lezy and not st.get("zwlokJest"),
          "strażnik w scence: %s (leży: %s); po scence zwłoki zdjęte: %s" % (zwlok_w_scenie, lezy, not st.get("zwlokJest")))
    # B08: pasy kinowe nie znikają na czas przelotu (wcześniej cutscenka chowała je z HUD-em)
    zapisz("kino_probki", kino_probki)
    w_przelocie = [v for e, v in kino_probki if e == "przelot"]
    punkt("B08", all(v == "true" for _, v in kino_probki) and (ID_BRAMY == "pustynia" or len(w_przelocie) >= 2),
          "pasy kinowe w etapach wrota/przelot: %d próbek, wyłączone lub brak: %d (przelot: %d)"
          % (len(kino_probki), sum(1 for _, v in kino_probki if v != "true"), len(w_przelocie)))
    # ponowne wejście: gracz przechodzi przez bramę do krainy za nią — przelot się nie powtarza
    luau(KOD_BK["ustaw"] % (x + 40, y + 4, zz, x + 80, y + 4, zz), "Server")
    time.sleep(6.0)
    cs2 = js(KOD_CS["gracz"], "Server")
    zapisz("przelot_ponowne_wejscie", cs2)
    punkt("B05", cs2.get("faza") == "brak" and cs2.get("licznik") == cs1.get("licznik"),
          "wejście do krainy %s po scenie: faza %s, licznik przelotów %s → %s"
          % (ID_BRAMY, cs2.get("faza"), cs1.get("licznik"), cs2.get("licznik")))
    kons = call("get_console_output")["text"] or ""
    zle = [l for l in kons.splitlines() if ("BramyKrain" in l or "ScenkaKrainy" in l or "KotScenki" in l
                                            or "CutscenkaBiomu" in l)
           and any(s in l.lower() for s in ("error", "błąd", "przerwana", "stack", "brak startu", "scenka:"))]
    inne = [l for l in kons.splitlines() if "error" in l.lower() or "stack begin" in l.lower()]
    zapisz("konsola_bramy", {"zle": zle[:30], "inne_bledy": inne[-30:]})
    punkt("B06", not zle, "konsola: %d wpisów bram krain z błędem (innych wierszy z „error” w całej konsoli: %d)"
          % (len(zle), len(inne)))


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
    if "--bez-okna" in argv:
        log("--bez-okna: okna Studio nie wysuwam (film i zrzuty mogą wyjść czarne, gdy okno w tle nie rysuje)")
    elif idle >= 600:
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

        def zrzut(nazwa, limit=120):
            """Zrzut obrazu gry (Client) do folderu wyników jako JPG; błąd zrzutu nie przerywa próby."""
            try:
                import io
                from PIL import Image
                r = call("screen_capture", {"capture_id": nazwa}, timeout=limit)
                if r["is_error"] or not r.get("images"):
                    log("zrzut %s: %s" % (nazwa, (r.get("text") or "brak obrazu")[:120]))
                    return None
                cel = os.path.join(wyj, nazwa + ".jpg")
                Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(cel, quality=88)
                zapisz("zrzut_" + nazwa, cel)
                return cel
            except Exception as e:  # noqa: BLE001
                log("zrzut %s: %s" % (nazwa, e))
                return None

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
            # 14.12.2026: tryb próby bramy jest w Studio domyślnie wyłączony (zbuduj.py, Karol: król wracał przy każdym
            # wejściu) — próba i tak startuje od świeżego gracza (znacznik próby: bez prawdziwego zapisu), więc tryb
            # nie jest warunkiem; liczy się zamknięta brama bez klucza
            punkt("K01", bool(sv and sv.get("gotowy") and str(sv.get("zgodnosc", "")).startswith("OK")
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
            if "--kowal" in argv:
                kowal_e(call, luau, js, czekaj, punkt, zapisz, zrzut)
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
            SKRZYDLA["przed"] = js(KOD["skrzydla"], "Client")  # zamknięte — wzór dla P05 (16.12.2026)
            zapisz("przed_scenka", {"klient": kl, "serwer": sv, "skrzydla": SKRZYDLA["przed"]})
            punkt("K03", bool(kr.get("jest") and not sv.get("klucz")),
                  "król stoi przy bramie (%s), klucza brak po %.0f s gry" % (kr.get("miejsce"), 0))
            m = kr.get("miejsce") or [0, 0, 0]
            if isinstance(m, dict):
                m = [m.get("X", 0), m.get("Y", 0), m.get("Z", 0)]
            luau(KOD["ustaw"] % (m[0] - 30, m[1], m[2], m[0], m[1], m[2]), "Server")
            time.sleep(1.2)
            if film and "--film-tylko-bramy" not in argv:
                r = call("video_capture", {"is_start": True, "datamodel_type": "Client"})
                klip = not r["is_error"]
                log("film:", r["text"][:120])
            time.sleep(0.8)
            luau(KOD["blisko"] % (m[0], m[1], m[2]), "Server")
            # etapy scenki (co 0,15 s)
            cs0 = js(KOD_CS["gracz"], "Server")
            widziane, t0, klucz_przy, zdjecie = [], time.time(), None, False
            zrobione_zrzuty = set()
            while time.time() - t0 < 110:
                try:
                    e, kz = luau(KOD["etap"], "Client").strip('"').split("|")
                except (StudioError, ValueError):
                    time.sleep(0.2)
                    continue
                if e != "nil" and (not widziane or widziane[-1][0] != e):
                    widziane.append((e, round(time.time() - t0, 2)))
                    log("  etap:", e, "klucz:", kz)
                # --zrzuty-scenki (15.12.2026, telefon z wcięciem w Device Simulatorze): pasy kinowe z napisem króla i dymek GOT IT!
                if "--zrzuty-scenki" in argv and e in ("kotka", "zlapany") and e not in zrobione_zrzuty:
                    zrobione_zrzuty.add(e)
                    time.sleep(1.3 if e == "kotka" else 0.5)
                    zrzut("scenka_%s_1512" % e)
                if e == "przelot" and not zdjecie and luau(KOD_CS["trwa"], "Client") == "true" and "--bramy-krain" not in argv:
                    zdjecie = True
                    time.sleep(6.0)
                    zrzut("przelot_las_po_krolu_0112")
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
            # po przelocie kamera jest już za graczem, więc etap „powrot” trwa chwilę i odpytywanie co 0,15 s może go nie złapać
            pomin = ("start", "otwarcie", "powrot") if "przelot" in nazwy else ("start", "otwarcie")
            punkt("K04", nazwy[-1:] == ["koniec"] and all(e in nazwy for e in ETAPY if e not in pomin),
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
            zle = [l for l in kons.splitlines() if (("BramaKlodka" in l or "KrolBramy" in l or "ScenkaBramy" in l or "RigNpc" in l)
                   and ("error" in l.lower() or "scenka" in l.lower() or "przerwana" in l.lower() or "Stack" in l))
                   # pakiety przelotu: „Cutscenka” zawiera „scenka”, więc tylko błędy, przerwania i ślady stosu
                   or (("KotScenki" in l or "CutscenkaBiomu" in l or "BramyKrain" in l)
                       and any(s in l.lower() for s in ("error", "błąd", "przerwana", "stack", "brak startu")))]
            zapisz("konsola_zle", zle[:30])
            punkt("K07", not zle, "konsola: %d wpisów pakietu z błędem" % len(zle))
            # 1.12.2026: zaraz po otwarciu Bramy Leśnej — w tej samej scenie — przelot przez Las (serwer zapisał „widział”)
            cs1 = js(KOD_CS["gracz"], "Server")
            zapisz("przelot_lasu", {"przed": cs0, "po": cs1})
            ost = cs1.get("ostatnia") or {}
            punkt("K08", "przelot" in nazwy and nazwy.index("przelot") > nazwy.index("znika") and ost.get("biom") == "las"
                  and ost.get("wynik") == "koniec" and (cs1.get("widziane") or {}).get("las") is True
                  and (cs1.get("licznik") or 0) == (cs0.get("licznik") or 0) + 1,
                  "przelot Lasu po scence króla: ostatni %s, widział %s, licznik %s → %s"
                  % (ost, (cs1.get("widziane") or {}).get("las"), cs0.get("licznik"), cs1.get("licznik")))
            if "--pomin" in argv:
                pominiecie(call, luau, js, czekaj, punkt, zapisz, zrzut, m)
            if "--bramy-krain" in argv:
                bramy_krain(call, luau, js, czekaj, punkt, zapisz, wyj, film, zrzut)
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
