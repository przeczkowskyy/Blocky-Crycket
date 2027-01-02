# -*- coding: utf-8 -*-
"""Próba pakietu swiat/brama_klodka w Roblox Studio (Play, MAGAZYN PRÓBY — nigdy prawdziwy zapis człowieka), D-170:

    python -B swiat/brama_klodka/testy/proba_play.py <folder wyników POZA repo> [--studio <id>] [--bez-zrzutow] [--pomiar-przed]

Dwa Play jeden po drugim na tym samym magazynie próby (BC_StanGracza_v1_Studio_Proba; rekord kasowany na początku i na końcu):
  Play 1: nowy profil → brama zamknięta, na wrotach łańcuchy z kłódką (część lokalna klienta), klucz jeszcze nie dany →
          wybór klasy i rasy zdalnymi zdarzeniami jak z ekranu wyboru (ChooseClass, ChooseRace) → klucz po kilku sekundach, wyskok z ikoną klucza, podpowiedź
          „Unlock” przy kłódce, podpowiedź teleportu do Lasu u tego gracza wyłączona lokalnie → przytrzymanie E (InputHoldBegin)
          → cała scenka (zegar scenki zatrzymywany atrybutem ScenaPauza na zrzuty: 01 kłódka z łańcuchami, 02 dymek OPEN!
          z kluczem przy kłódce, 03 otwarta brama) → po scence: brama otwarta, bez łańcuchów, punkt E teleportu wyłączony na stałe (2.01.2027),
          w profilu pakiety.brama_lesna = { klucz, otwarta }, drugie „otworz” serwer odrzuca („juz_otwarta”).
  Stop  → rekord w magazynie próby ma wpis bramy.
  Play 2: ponowne wejście z tym samym magazynem → brama od razu otwarta, bez łańcuchów, klucz nie dany ponownie.
Wyniki (wyniki.json, lista.txt, zrzuty jpg) idą do folderu poza repo. Przed zrzutami: tools/studio_okno.py --na-wierzch.
Lista kontrolna: P01 serwer i klient gotowe, zgodność logiki; P02 nowy profil zamknięta bez klucza; P03 łańcuchy (30 ogniw)
i brak podpowiedzi bez klucza, teleport włączony; P04 klucz po wyborze rasy, wyskok; P05 podpowiedź kłódki jest, teleport
wyłączony; P06 scenka zagrana (zegar doszedł do końca, kamera wróciła); P07 po scence: otwarta, bez łańcuchów, teleport
wyłączony (2.01.2027), skrzydła obrócone; P08 profil w Play 1 ma wpis; P09 drugie otwarcie odrzucone; P10 rekord po Stop; P11 Play 2:
otwarta od razu, bez łańcuchów, klucz nie dany ponownie; P12 konsola bez błędów BramaKlodka;
P13 (28.11) podejście do bramy: na osi z = -700 od x = 1048 pokazana tylko podpowiedź kłódki, przy kuźni jej własna (pomiar przed
i po przesunięciu punktu E kuźni, podpowiedzi_e w wyniki.json); P14 mapa Teleportu z miniaturami (zrzuty 04–07, rezygnacja wraca do gry).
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


def _wczytaj(nazwa, plik):
    spec = importlib.util.spec_from_file_location(nazwa, plik)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


BD = _wczytaj("brama_dane", os.path.join(PAKIET, "dane.py"))          # moje dane.py pod własną nazwą (jest kilka dane.py)
D = BD.dane_z_przypadkami()
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "tools", "walka"), os.path.join(REPO, "tools")):
    if _s in sys.path:
        sys.path.remove(_s)
    sys.path.insert(0, _s)
SG = os.path.join(REPO, "swiat", "stan_gracza")
sys.path.insert(0, SG)
import dane as SGD  # noqa: E402  (stan_gracza)
import zbuduj as ZB  # noqa: E402  (stan_gracza)
import zapis_prob as ZP  # noqa: E402
sys.path.remove(SG)
DS = SGD.aktualny()[1]
G = DS["zapis"]
MAGAZYN_PROBY = G["magazyn"] + G["przyrostek_studio"] + G["proba"]["przyrostek"]

H = 'local H = game:GetService("HttpService") '
GR = 'local gracz = game:GetService("Players"):GetPlayers()[1] '
K = 'local K = workspace:FindFirstChild("BramaKlodka") '

KOD = {
    "edit": H + ('local o = {} for _, n in { "StanGracza", "MiasteczkoBazar", "MiasteczkoBazarGra", "BramaKlodka" } do '
                 'local k = workspace:FindFirstChild(n) o[n] = k ~= nil end '
                 'local m = workspace.MiasteczkoBazar:FindFirstChild("BramaLesna") '
                 'o.Skrzydla = m ~= nil and m:FindFirstChild("WrotaLewe") ~= nil and m:FindFirstChild("WrotaPrawa") ~= nil '
                 'local k = workspace:FindFirstChild("BramaKlodka") o.Skrot = k and k:GetAttribute("Skrot") '
                 'return H:JSONEncode(o)'),
    "gotowy_klient": 'local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)',
    "serwer": H + GR + K + (
        'if not gracz or not K then return H:JSONEncode({ brak = true }) end '
        'local st = K.Sygnaly.SterowanieSerwera:Invoke("stan", gracz) '
        'return H:JSONEncode({ gotowy = K:GetAttribute("SerwerBramyGotowy"), zgodnosc = K:GetAttribute("ZgodnoscLogikiBramy"), '
        'gotowa = gracz:GetAttribute("BramaGotowa"), klucz = gracz:GetAttribute("BramaKlucz"), otwarta = gracz:GetAttribute("BramaOtwarta"), '
        'wczytany = gracz:GetAttribute("StanGraczaWczytany"), rasa = gracz:GetAttribute("Race"), st = st, '
        'klucze = K:GetAttribute("Klucze"), otwarcia = K:GetAttribute("Otwarcia"), odmowa = K:GetAttribute("OstatniaOdmowa"), '
        'zapis = gracz:GetAttribute("StanGraczaZapis") })'),
    "klient": H + K + (
        'local gl = workspace.MiasteczkoBazar.BramaLesna.WrotaLewe.Wrota local gp = workspace.MiasteczkoBazar.BramaLesna.WrotaPrawa.Wrota '
        'local s = K.Sygnaly.SterowanieKlienta:Invoke("stan") '
        'local pg = game:GetService("Players").LocalPlayer.PlayerGui '
        'return H:JSONEncode({ gotowy = K:GetAttribute("KlientBramyGotowy"), st = s, czas = K:GetAttribute("ScenaCzas"), '
        'pokazano = K:GetAttribute("PokazanoKlucz") ~= nil, wyskok = pg:FindFirstChild("BramaKluczWyskok") ~= nil, '
        'zagrana = K:GetAttribute("ScenkaZagrana") ~= nil, odmowa = K:GetAttribute("OdmowaSerwera"), '
        'leweX = gl.Position.X, praweX = gp.Position.X, zamekLokalny = workspace:FindFirstChild("BramaKlodkaZamek") ~= nil, '
        'dymek = workspace:FindFirstChild("BramaDymekKotwica") ~= nil, kamera = tostring(workspace.CurrentCamera.CameraType) })'),
    # nazwa gracza nie ma być widoczna na zrzutach
    "ukryj_nazwe": GR + ('local h = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid") '
                         'if h then h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end return "ok"'),
    # prawdziwa droga nowego gracza: ChooseClass → ChooseRace (ClassSelect.server.luau); klucz po wyborze rasy i kilku sekundach w miasteczku
    "wybor_klasy_rasy": ('local RS = game:GetService("ReplicatedStorage") RS:WaitForChild("ChooseClass"):FireServer("Warrior") '
                         'task.wait(0.8) RS:WaitForChild("ChooseRace"):FireServer("Elf") return "ok"'),
    "pod_brame": GR + ('local r = gracz.Character.HumanoidRootPart r.CFrame = CFrame.lookAt(Vector3.new(1053.0, 3.6, -698.5), Vector3.new(1058.5, 3.6, -699.5)) '
                       'return "ok"'),
    "pauza": K + 'if K then K:SetAttribute("ScenaPauza", %s) end return "ok"',
    "ukryj_gui": ('local SG = game:GetService("StarterGui") pcall(function() SG:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false) '
                  'SG:SetCoreGuiEnabled(Enum.CoreGuiType.Chat, false) end) return "ok"'),
    # D-171 (28.11): podpowiedzi E widziane przez gracza na podejściu do bramy (kuźnia kontra kłódka) — nasłuch zdarzeń
    # ProximityPromptService (PromptShown / PromptHidden) po stronie klienta i ustawianie postaci na punktach podejścia
    "sledz_e": ('local PPS = game:GetService("ProximityPromptService") local H = game:GetService("HttpService") '
                'local lp = game:GetService("Players").LocalPlayer local poka = {} '
                'local function zapisz() local l = {} for p in poka do table.insert(l, p.Name) end table.sort(l) '
                'lp:SetAttribute("TestPodpowiedzi", H:JSONEncode(l)) end '
                'PPS.PromptShown:Connect(function(p) poka[p] = true zapisz() end) '
                'PPS.PromptHidden:Connect(function(p) poka[p] = nil zapisz() end) lp:SetAttribute("TestPodpowiedzi", "[]") return "ok"'),
    "odczyt_e": 'return game:GetService("Players").LocalPlayer:GetAttribute("TestPodpowiedzi") or "[]"',
    "kuznia_e": ('local e = workspace.KowalProba:FindFirstChild("E", true) e.CFrame = CFrame.new(%s, %s, %s) '
                 'e.Podpowiedz.MaxActivationDistance = %s return tostring(e.Podpowiedz.Enabled)'),
    "stan_na": GR + ('local r = gracz.Character.HumanoidRootPart r.AssemblyLinearVelocity = Vector3.zero '
                     'r.CFrame = CFrame.lookAt(Vector3.new(%s, 3.6, %s), Vector3.new(%s + 5, 3.6, %s)) return "ok"'),
    "tp_stan": H + 'local k = workspace:FindFirstChild("TeleportChmury") return H:JSONEncode(k.Sygnaly.SterowanieKlienta:Invoke("stan"))',
    "tp_polecenie": 'local k = workspace:FindFirstChild("TeleportChmury") k.Sygnaly.SterowanieKlienta:Invoke(%s) return "ok"',
    "kamera_k1": ('local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Scriptable c.FieldOfView = 55 '
                  'c.CFrame = CFrame.lookAt(Vector3.new(1047, 9, -705), Vector3.new(1057.5, 6.2, -700.5)) return "ok"'),
    "kamera_domyslna": 'workspace.CurrentCamera.CameraType = Enum.CameraType.Custom workspace.CurrentCamera.FieldOfView = 70 return "ok"',
    "wybor_klasy": (H + 'local lp = game:GetService("Players").LocalPlayer local g = lp.PlayerGui:FindFirstChild("ClassSelect") '
                    'local hud = lp.PlayerGui:FindFirstChild("HUD") return H:JSONEncode({ ekran = g ~= nil and g.Enabled, '
                    'hud = hud ~= nil and hud.Enabled, klasa = lp:GetAttribute("Class") or false, rasa = lp:GetAttribute("Race") or false })'),
    "zmien_klase": ('local RS = game:GetService("ReplicatedStorage") RS:WaitForChild("ChooseClass"):FireServer("Warrior") '
                    'task.wait(0.7) local r = RS:FindFirstChild("ChooseRace") if r then r:FireServer("Human") end return "ok"'),
    "wcisnij": K + 'return tostring(K.Sygnaly.SterowanieKlienta:Invoke("wcisnij"))',
    "otworz_drugi_raz": K + 'K.Zdalne.ZdarzeniaBramy:FireServer("otworz") return "ok"',
    "konsola_ok": 'return "ok"',
}

REKORD = r'''
local H = game:GetService("HttpService")
local nazwa = "__MAGAZYN__"
if not string.find(nazwa, "__STUDIO__", 1, true) then return "STOP: tylko magazyn Studio" end
local okU, uid = pcall(function() return game:GetService("StudioService"):GetUserId() end)
if not okU or type(uid) ~= "number" or uid <= 0 then return "STOP: nie wiem, kto jest zalogowany" end
local ds = game:GetService("DataStoreService"):GetDataStore(nazwa)
local okG, r = pcall(function() return ds:GetAsync("__KLUCZ__" .. tostring(uid)) end)
if not okG then return "STOP: odczyt nie powiódł się: " .. tostring(r) end
local swieza = type(r) == "table" and type(r.sesja) == "table" and type(r.sesja.czas) == "number" and os.time() - r.sesja.czas < __BLOKADA__
local pak = type(r) == "table" and type(r.profil) == "table" and type(r.profil.pakiety) == "table" and r.profil.pakiety["__PAKIET__"] or nil
return H:JSONEncode({ jest = r ~= nil, swieza = swieza, pakiet = pak })
'''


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
    try:
        from czuwanie import nie_usypiaj  # noqa: E402
    except ImportError:
        def nie_usypiaj():
            return False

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
                    time.sleep(4)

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
            kod = (REKORD.replace("__MAGAZYN__", MAGAZYN_PROBY).replace("__STUDIO__", G["przyrostek_studio"])
                   .replace("__KLUCZ__", G["klucz"]).replace("__BLOKADA__", str(int(G["blokada_s"]))).replace("__PAKIET__", D["pakiet"]))
            return luau(kod, "Edit")

        def rekord_po_stop(limit=60):
            t0, r = time.time(), {}
            while time.time() - t0 < limit:
                w = rekord_proby()
                try:
                    r = json.loads(w)
                except ValueError:
                    r = {"blad": w}
                if r.get("jest") and not r.get("swieza"):
                    return r
                time.sleep(5)
            return r

        def play():
            w = luau(ZP.kod_magazynu(None), "Edit")
            if w != "OK":
                sys.exit("STOP: nie ustawiłem magazynu próby (%s)" % w)
            log("Play:", call("start_stop_play", {"is_start": True})["text"][:60])
            czekaj_na(lambda: "Client" in tryb() and luau(KOD["gotowy_klient"], "Client") == "true", 90, 1.0)
            return czekaj_na(lambda: (lambda w: w if w.get("gotowa") and w.get("gotowy") else None)(js(KOD["serwer"])), 90, 0.7) or {}

        def stop():
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:60])
            czekaj_na(lambda: "Current Studio Mode: Edit" in tryb(), 60, 1.0)
            time.sleep(1.0)

        def zrzut(nazwa):
            if bez_zrzutow:
                return
            luau(KOD["ukryj_gui"], "Client")
            # od 29.11 przy bramie stoi król — tu scenka króla nie ma ruszać sama (próbuje jej testy/proba_krola.py)
            luau('local K = workspace:FindFirstChild("BramaKlodka") if K then K:SetAttribute("KrolBezScenki", true) end return "ok"', "Client")
            subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "studio_okno.py"), "--na-wierzch"], capture_output=True)
            time.sleep(0.5)
            nie_usypiaj()
            r = call("screen_capture", {"capture_id": "brama_" + nazwa}, timeout=150)
            if r["is_error"] or not r.get("images"):
                log("zrzut %s: BŁĄD %s" % (nazwa, r["text"][:120]))
                return
            im = Image.open(io.BytesIO(r["images"][0])).convert("RGB")
            if im.width > 1280:
                im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
            im.save(os.path.join(wyj, nazwa + ".jpg"), "JPEG", quality=85)
            log("zrzut", nazwa)

        def klawisze(lista):
            akcje = []
            for a, v in lista:
                if a == "wait":
                    akcje.append({"action": "wait", "wait_time_ms": v})
                else:
                    akcje.append({"action": a, "key_code": v})
            r = call("user_keyboard_input", {"actions": akcje, "datamodel_type": "Client"}, timeout=120)
            if r["is_error"]:
                log("klawisze: BŁĄD", r["text"][:200])
            return r["text"][:100]

        def czas_sceny():
            return js(KOD["klient"], "Client").get("czas")

        nie_usypiaj()
        if "Current Studio Mode: Edit" not in tryb():
            sys.exit("Studio nie jest w trybie Edit — ta próba sama włącza Play")
        edit = js(KOD["edit"], "Edit")
        zapisz("edit", edit)
        if not all(edit.get(n) for n in ("StanGracza", "MiasteczkoBazar", "MiasteczkoBazarGra", "BramaKlodka", "Skrzydla")):
            sys.exit("STOP: brakuje kontenerów (zbuduj.py pakietów i przebuduj_brame.py): %s" % edit)
        log("kontenery:", edit)
        zapisz("rekord_na_start", rekord_proby(kasuj=True))

        # ============================================================ Play 1
        w = play()
        sv, kl = js(KOD["serwer"]), js(KOD["klient"], "Client")
        zapisz("p1_start_serwer", sv)
        zapisz("p1_start_klient", kl)
        punkt("P01", bool(sv.get("gotowy")) and str(sv.get("zgodnosc", "")).startswith("OK") and bool(kl.get("gotowy")),
              "serwer %s, zgodność logiki %s, klient %s, zapis stanu %s" % (sv.get("gotowy"), sv.get("zgodnosc"), kl.get("gotowy"), sv.get("zapis")))
        punkt("P02", sv.get("gotowa") is True and not sv.get("klucz") and not sv.get("otwarta"),
              "nowy profil: gotowa %s, klucz %s, otwarta %s" % (sv.get("gotowa"), sv.get("klucz"), sv.get("otwarta")))
        czekaj_na(lambda: js(KOD["klient"], "Client").get("st", {}).get("zamek"), 20, 0.5)
        kl = js(KOD["klient"], "Client")
        st = kl.get("st", {})
        punkt("P03", bool(st.get("zamek")) and st.get("ogniw") == 30 and not st.get("prompt") and st.get("teleportWlaczony") is True
              and kl.get("leweX") is not None and kl["leweX"] < 1060,
              "łańcuchy lokalne: %s, ogniw %s, podpowiedź kłódki %s, teleport do Lasu włączony %s, lewe skrzydło x=%.1f (zamknięte)" % (
                  st.get("zamek"), st.get("ogniw"), st.get("prompt"), st.get("teleportWlaczony"), kl.get("leweX", 0)))
        luau(KOD["ukryj_nazwe"], "Server")
        # jak dawne swiat/trening_proba/testy/proba_afk_trener.py (odłożone 30.11.2026): Enter (PLAY) aż ekran wyboru zniknie, a HUD, klasa i rasa będą;
        # dopiero potem brama i zrzuty (inaczej na zrzucie jest ekran „CHOOSE YOUR CLASS / RACE”)
        time.sleep(3)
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
        zapisz("wybor_postaci", wk)
        time.sleep(2.5)
        log("wybór postaci: ", wk)
        # 7.12.2026: od 29.11 w Studio działa tryb próby bramy (Dziennik zmian 29.11 „bramy: król daje klucz”, życzenie
        # Pawła „raz na sesję”): stan bramy tylko w pamięci serwera, bez zapisu w profilu; wyłącznik to atrybut
        # kontenera ScenkaZawsze = false (dane.py tryb_proby). Ustawiony TYLKO w tym Play na serwerze (nic w Edit, miejsce
        # bez zmian), przed kluczem — zapis klucza i otwarcia idzie wtedy do profilu jak poza Studio (P08, P10)
        tryb_proby1 = js('local K = workspace:FindFirstChild("BramaKlodka") local H = game:GetService("HttpService") '
                         'local p = K:GetAttribute("TrybProby") K:SetAttribute("ScenkaZawsze", false) '
                         'return H:JSONEncode({ tryb_proby = p })', "Server")
        zapisz("p1_tryb_proby", tryb_proby1)
        # od 29.11 klucz daje król (scenka — testy/proba_krola.py); tu klucz haczykiem serwera
        luau('local K = workspace:FindFirstChild("BramaKlodka") local g = game:GetService("Players"):GetPlayers()[1] '
             'K.Sygnaly.SterowanieSerwera:Invoke("dajKlucz", g) return "ok"', "Server")
        czekaj_na(lambda: js(KOD["serwer"]).get("klucz") is True, 40, 0.5)
        czekaj_na(lambda: js(KOD["klient"], "Client").get("st", {}).get("prompt"), 15, 0.5)
        sv, kl = js(KOD["serwer"]), js(KOD["klient"], "Client")
        st = kl.get("st", {})
        zapisz("p1_po_kluczu_serwer", sv)
        zapisz("p1_po_kluczu_klient", kl)
        punkt("P04", sv.get("klucz") is True and not sv.get("otwarta") and sv.get("klucze") == 1 and kl.get("pokazano") is True,
              "klucz dany serwerem (licznik %s), wyskok z kluczem pokazany %s, GUI jeszcze jest %s" % (sv.get("klucze"), kl.get("pokazano"), kl.get("wyskok")))
        punkt("P05", st.get("prompt") is True and st.get("teleportWlaczony") is False,
              "podpowiedź „Unlock” przy kłódce: %s; podpowiedź teleportu do Lasu u tego gracza: włączona=%s" % (st.get("prompt"), st.get("teleportWlaczony")))

        # --- D-171 (28.11): która podpowiedź E jest pokazana na podejściu do bramy — kuźnia (przed i po poprawce) czy kłódka
        luau(KOD["sledz_e"], "Client")
        PODEJSCIE = [(x, -700.0) for x in (1043.0, 1045.0, 1046.5, 1048.0, 1049.0, 1050.5, 1052.0, 1054.0)] +                     [(x, -697.5) for x in (1046.0, 1048.0, 1049.0, 1050.5)] + [(1047.5, -696.2)]
        wyn_e = {}
        tryby_e = (("przed_6", (1046.1, 1.5, -696.15, 6)),) if "--pomiar-przed" in argv else ()   # stary układ kuźni, do porównania
        for tryb_e, (ex, ey, ez, zas) in tryby_e + (("po_5", (1045.6, 1.5, -694.35, 5)),):
            luau(KOD["kuznia_e"] % (ex, ey, ez, zas), "Server")
            time.sleep(1.0)
            tab = []
            for (px, pz) in PODEJSCIE:
                luau(KOD["stan_na"] % (px, pz, px, pz), "Server")
                time.sleep(0.9)
                tab.append({"x": px, "z": pz, "pokazane": js(KOD["odczyt_e"], "Client")})
            wyn_e[tryb_e] = tab
            log("podpowiedzi E (%s): %s" % (tryb_e, [(t["x"], t["z"], t["pokazane"]) for t in tab]))
        zapisz("podpowiedzi_e", wyn_e)
        def _pok(t):
            return t["pokazane"] if isinstance(t["pokazane"], list) else []
        po = wyn_e["po_5"]
        os_ok = all("OtworzBrame" in _pok(t) and "Podpowiedz" not in _pok(t) for t in po if t["z"] == -700.0 and t["x"] >= 1048.0)
        przy_kuzni = [t for t in po if t["x"] == 1047.5 and t["z"] == -696.2]
        punkt("P13", os_ok and bool(przy_kuzni) and "Podpowiedz" in _pok(przy_kuzni[0]),
              "po poprawce: na osi podejścia (z = -700, x od 1048) pokazana tylko podpowiedź kłódki %s; przy kuźni (x 1047,5) podpowiedź kuźni %s" % (
                  os_ok, ("Podpowiedz" in _pok(przy_kuzni[0])) if przy_kuzni else None))

        luau(KOD["pod_brame"], "Server")
        time.sleep(1.5)
        luau(KOD["kamera_k1"], "Client")
        time.sleep(0.8)
        zrzut("01_klodka_z_lancuchami")
        luau(KOD["kamera_domyslna"], "Client")
        time.sleep(0.5)
        luau(KOD["pauza"] % "3.15", "Server")
        klawisze([("keyDown", "E"), ("wait", int(D["otwarcie"]["przytrzymanie_s"] * 1000) + 500), ("keyUp", "E")])
        czekaj_na(lambda: (lambda k: k.get("st", {}).get("scena") or k.get("st", {}).get("czeka"))(js(KOD["klient"], "Client")), 4, 0.3)
        k = js(KOD["klient"], "Client").get("st", {})
        if k.get("scena") or k.get("czeka"):
            sposob = "prawdziwy klawisz E (keyDown / keyUp)"
        else:
            sposob = "klawisz nie zadziałał — haczyk: " + luau(KOD["wcisnij"], "Client")
        zapisz("sposob_otwarcia", sposob)
        log("przytrzymanie E:", sposob)
        ok = czekaj_na(lambda: (czas_sceny() or 0) >= 3.14, 40, 0.4)
        log("scena doszła do", czas_sceny())
        zapisz("p1_w_scence_3s", js(KOD["klient"], "Client"))
        zrzut("02_dymek_open_i_klucz")
        luau(KOD["pauza"] % "8.9", "Server")
        czekaj_na(lambda: (czas_sceny() or 0) >= 8.89, 40, 0.4)
        log("scena doszła do", czas_sceny())
        zrzut("03_otwarta_brama")
        luau(KOD["pauza"] % "nil", "Server")
        koniec = czekaj_na(lambda: js(KOD["klient"], "Client").get("zagrana"), 40, 0.5)
        time.sleep(D["scena"]["sprzatanie_po_s"] + 1.5)
        sv, kl = js(KOD["serwer"]), js(KOD["klient"], "Client")
        st = kl.get("st", {})
        zapisz("p1_po_scence_serwer", sv)
        zapisz("p1_po_scence_klient", kl)
        punkt("P06", bool(koniec) and kl.get("czas") is None and st.get("scena") is False and "Custom" in str(kl.get("kamera")),
              "scenka zagrana %s, zegar scenki wyczyszczony %s, kamera %s" % (bool(koniec), kl.get("czas") is None, kl.get("kamera")))
        punkt("P07", sv.get("otwarta") is True and st.get("zamek") is False and st.get("prompt") is False and st.get("teleportWlaczony") is False
              and kl.get("leweX", 0) > 1060 and kl.get("praweX", 0) > 1060 and not kl.get("zamekLokalny"),
              "otwarta %s (serwer) / %s (klient), łańcuchów lokalnych %s, podpowiedź kłódki %s, punkt E teleportu do Lasu włączony %s (ma być False), skrzydła x=%.1f i %.1f (otwarte do środka)" % (
                  sv.get("otwarta"), st.get("otwarta"), kl.get("zamekLokalny"), st.get("prompt"), st.get("teleportWlaczony"), kl.get("leweX", 0), kl.get("praweX", 0)))
        luau(KOD["otworz_drugi_raz"], "Client")
        czekaj_na(lambda: js(KOD["serwer"]).get("odmowa") == "juz_otwarta", 10, 0.5)
        sv = js(KOD["serwer"])
        punkt("P09", sv.get("odmowa") == "juz_otwarta" and sv.get("otwarcia") == 1,
              "drugie „otworz” odrzucone: %s, otwarć w licznika %s" % (sv.get("odmowa"), sv.get("otwarcia")))
        stan_serwera = js('local K = workspace:FindFirstChild("BramaKlodka") ' + GR + 'local H = game:GetService("HttpService") '
                          'return H:JSONEncode(K.Sygnaly.SterowanieSerwera:Invoke("stan", gracz))', "Server")
        zapisz("p1_profil", stan_serwera)
        pr = stan_serwera.get("profil") or {}
        punkt("P08", pr.get("klucz") is True and pr.get("otwarta") is True, "profil gracza (pakiet %s): %s" % (D["pakiet"], pr))
        # --- D-171 (28.11): mapa Teleportu z miniaturami krain — zrzuty z prawdziwego przejścia (kamera gry)
        luau(KOD["tp_polecenie"] % '"otworz"', "Client")
        czekaj_na(lambda: ((js(KOD["tp_stan"], "Client").get("biezacy") or {}).get("faza") == "wybor"), 20, 0.4)
        time.sleep(2.5)
        zrzut("04_mapa_teleportu")
        luau(KOD["tp_polecenie"] % '"kursor", "las"', "Client")
        time.sleep(1.2)
        zrzut("05_mapa_las")
        luau(KOD["tp_polecenie"] % '"kursor", "bagno"', "Client")
        time.sleep(1.2)
        zrzut("06_mapa_bagno")
        luau(KOD["tp_polecenie"] % '"kursor", "dzungla"', "Client")
        time.sleep(1.2)
        zrzut("07_mapa_dzungla")
        luau(KOD["tp_polecenie"] % '"rezygnuj"', "Client")
        czekaj_na(lambda: js(KOD["tp_stan"], "Client").get("trwa") is False, 20, 0.5)
        punkt("P14", js(KOD["tp_stan"], "Client").get("trwa") is False, "mapa Teleportu otwarta, 3 zrzuty miniatur, rezygnacja wróciła do gry")
        stop()

        # ============================================================ po Stop: rekord w magazynie próby
        r = rekord_po_stop()
        zapisz("rekord_po_stop", r)
        pak = r.get("pakiet") or {}
        punkt("P10", pak.get("klucz") is True and pak.get("otwarta") is True, "rekord próby po Stop: pakiet %s = %s" % (D["pakiet"], pak))

        # ============================================================ Play 2: ponowne wejście, ten sam magazyn
        w = play()
        sv, kl = js(KOD["serwer"]), js(KOD["klient"], "Client")
        tryb_proby2 = js('local K = workspace:FindFirstChild("BramaKlodka") local H = game:GetService("HttpService") '
                         'return H:JSONEncode({ tryb_proby = K:GetAttribute("TrybProby"), scenka_zawsze = K:GetAttribute("ScenkaZawsze") })', "Server")
        zapisz("p2_tryb_proby", tryb_proby2)
        w_trybie_proby = tryb_proby2.get("tryb_proby") is True and tryb_proby2.get("scenka_zawsze") is not False
        if not w_trybie_proby:
            czekaj_na(lambda: js(KOD["klient"], "Client").get("leweX", 0) > 1060, 15, 0.5)
        time.sleep(8)
        kl = js(KOD["klient"], "Client")
        st = kl.get("st", {})
        zapisz("p2_serwer", sv)
        zapisz("p2_klient", kl)
        opis11 = ("ponowne wejście: otwarta %s, klucz dany ponownie %s razy, łańcuchy %s, podpowiedź kłódki %s, skrzydła x=%.1f i %.1f, teleport włączony %s" % (
            sv.get("otwarta"), sv.get("klucze") or 0, st.get("zamek"), st.get("prompt"), kl.get("leweX", 0), kl.get("praweX", 0), st.get("teleportWlaczony")))
        if w_trybie_proby:
            # 7.12.2026: Play 2 w trybie próby Studio (Dziennik zmian 29.11 „bramy: król daje klucz”: „scenka przy każdym
            # wejściu, stan bramy w pamięci serwera, bez zapisu w profilu”) — każde wejście zaczyna od zamkniętej bramy
            # bez klucza (scenka króla od nowa), a profil z Play 1 zostaje nietknięty (wpis bramy dalej jest).
            # Odczyt profilu przy wejściu poza Studio (L.zProfilu) sprawdza testy/test_brama.py.
            pr2 = (sv.get("st") or {}).get("profil") or {}
            punkt("P11", sv.get("otwarta") is not True and not sv.get("klucz") and not sv.get("klucze") and st.get("zamek") is True
                  and kl.get("leweX", 9999) < 1060 and pr2.get("klucz") is True and pr2.get("otwarta") is True,
                  "tryb próby Studio — " + opis11 + "; profil z Play 1 w Play 2: %s" % pr2)
        else:
            punkt("P11", sv.get("otwarta") is True and sv.get("klucz") is True and not sv.get("klucze") and st.get("zamek") is False
                  and st.get("prompt") is False and kl.get("leweX", 0) > 1060 and kl.get("praweX", 0) > 1060 and st.get("teleportWlaczony") is False,
                  opis11)
        r = call("get_console_output", {}, timeout=60)
        txt = r.get("text", "") if isinstance(r, dict) else str(r)
        bledy = [l for l in txt.split("\n") if ("BramaKlodka" in l or "ScenkaBramy" in l or "KlientBramy" in l or "SerwerBramy" in l
                                    or "TeleportChmury" in l or "KlientTeleportu" in l)
                 and ("error" in l.lower() or "warn" in l.lower() or "[BramaKlodka]" in l)]
        zapisz("konsola_bramy", bledy[:20])
        punkt("P12", not bledy, "konsola: %d linii z błędami lub ostrzeżeniami pakietu%s" % (len(bledy), (" — " + bledy[0][:160]) if bledy else ""))
        stop()
        zapisz("rekord_na_koniec", rekord_proby(kasuj=True))
        zapisz("lista", LISTA)
    log("Studio wróciło do Edit; wyniki w", wyj)


if __name__ == "__main__":
    main()
