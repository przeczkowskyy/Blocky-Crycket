#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nagrania poglądowe z gry: walka z każdym przeciwnikiem krainy i scenki otwarcia bram (22.12.2026, prośba Karola).

    python -B tools/studio/film_walk_krain.py <folder POZA repo> las|bagno|dzungla|pustynia|gory|krol [--studio <id>]
        [--tylko s1,straznik,brama]

Jedna sesja Play na krainę (tools/studio_mcp.py: znacznik próby, świeży gracz w pamięci — prawdziwy zapis nietknięty).
Bohater dostaje poziom (prawdziwe XP), przedmioty kuźni z poprzedniej albo tej samej krainy i dwie umiejętności, podchodzi
do potwora, zaczyna walkę klawiszem E i walczy w zwykłym tempie do karty wyniku. Po Strażniku scenka bramy rusza sama.
Góry nie mają jeszcze warstwy gry: walki idą przez próbny kontener Workspace/GoryWalka (bohater wzorcowy).

Narzędzie Studio (video_capture) nagrywa najwyżej 30 s, więc dłuższa walka jest zatrzymywana (haczyk „wstrzymaj”) na czas
zmiany nagrania; <folder>/<kraina>.json ma chwile (ms) startu, pauz i końca — skleja je tools/studio/film_walk_sklej.py.
Okno Studio musi być na wierzchu, więc skrypt czeka, aż przy komputerze nikt nie pracuje (600 s bez ruchu).
"""
import argparse
import ctypes
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox"),
           os.path.join(REPO, "swiat", "test_walki2", "testy"), os.path.join(REPO, "swiat", "kuznia", "testy")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
from studio_mcp import StudioMCP, StudioError  # noqa: E402
from cel_studio import wybierz_studio  # noqa: E402

_sp = importlib.util.spec_from_file_location("pp_pustynia", os.path.join(REPO, "swiat", "pustynia_pas_gra", "testy", "proba_play.py"))
PU = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(PU)
KOD, J = PU.KOD, PU.J

CZESCI = ("helm", "klata", "rekawice", "pas", "buty")
LAS1 = ["kot_rycerz_podworkowy_" + c for c in ("miecz", "helm", "zbroja", "rekawice", "pas", "buty")]


def zestaw(wzor, *bron):
    return list(bron) + ["%s_%s" % (wzor, c) for c in CZESCI]


# kraina: kontener gry, klasa, rasa, umiejętności, bramy wcześniejsze; walki: strefa, gatunek, poziom, zestaw (rzadkość, kraina, przedmioty)
KRAINY = {
    "las": dict(kont="LasPasGra", klasa="Warrior", um=("Player_Slash", "Player_Crush"), pokonani=[], brama="bagno", walki=[
        ("s1", "lesny_slime", 3, ("common", "las", LAS1)),
        ("m1", "muchomornik", 5, None),
        ("w1", "cierniowy_wilk", 8, ("epic", "las", zestaw("las_epik_troll", "las_epik_troll"))),
        ("t1", "lesny_troll", 10, None),
        ("straznik", "straznik_lasu", 12, ("legendary", "las", zestaw("las_legenda_straznik", "las_legenda_straznik")))]),
    "bagno": dict(kont="BagnoPasGra", klasa="Scout", um=("Player_Poison", "Player_Dive"), pokonani=["Lasu"], brama="dzungla", walki=[
        ("r1", "rechotek", 14, ("legendary", "las", zestaw("las_legenda_jelen", "las_legenda_jelen"))),
        ("b1", "bulgotnik", 18, None),
        ("k1", "klodoklap", 22, ("epic", "bagno", zestaw("bagno_rechotek", "bagno_luk_rechotka"))),
        ("t1", "ropucha_z_chatka", 25, None),
        ("straznik", "straznik_topieli", 27, ("legendary", "bagno", zestaw("legenda_lowca_ognikow", "legenda_lowca_ognikow")))]),
    "dzungla": dict(kont="DzunglaPasGra", klasa="Mage", um=("Player_Fireball", "Player_Ice"), pokonani=["Lasu", "Bagna"], brama="pustynia", walki=[
        ("z1", "zwijogon", 30, ("legendary", "bagno", zestaw("legenda_arcydruid", "legenda_arcydruid"))),
        ("g1", "gebokwiat", 37, ("epic", "dzungla", zestaw("dzungla_kaplan_slonca", "dzungla_kostur_slonca"))),
        ("o1", "kokosowy_silacz", 43, None),
        ("t1", "pancernik_ruin", 46, None),
        ("straznik", "waz_stu_lian", 48, ("legendary", "dzungla", zestaw("legenda_kaplan_zacmienia", "legenda_kaplan_zacmienia")))]),
    "pustynia": dict(kont="PustyniaPasGra", klasa="Warrior", um=("Player_Slash", "Player_Crush"), pokonani=["Lasu", "Bagna", "Dzungli"], brama=None, walki=[
        ("sr1", "skarabeusz_kulacz", 49, ("epic", "pustynia", zestaw("pustynia_epik_skarabeusz", "pustynia_epik_skarabeusz", "tarcza_zwiniety_skarabeusz"))),
        ("sw1", "piaskowir", 56, None),
        ("ts1", "skorpion_cierniogon", 62, None),
        ("t1", "kamienny_sfinks", 66, None),
        ("straznik", "straznik_klepsydry", 68, ("legendary", "pustynia", zestaw("pustynia_legenda_klepsydra", "pustynia_legenda_klepsydra", "tarcza_zegar_sloneczny")))]),
}
# Góry: przeciwnik, klasa bohatera, strój z przymierzalni (przedmiotów Gór nie ma jeszcze w kuźni)
GORY = [
    ("baran_dzwonnik", "wojownik", zestaw("gory_epik_dzwonnik", "gory_epik_dzwonnik", "tarcza_zwiniety_rog")),
    ("swistak_skalnik", "zwiadowca", zestaw("gory_epik_skalnik", "gory_epik_skalnik")),
    ("orzel_wichroskrzydly", "mag", zestaw("gory_epik_orzel", "gory_epik_orzel")),
    ("yeti_szronobrody", "zwiadowca", zestaw("gory_legenda_yeti", "gory_legenda_yeti")),
    ("kamienny_pasterz", "wojownik", zestaw("gory_legenda_pasterz", "gory_legenda_pasterz", "tarcza_mur_kopczykow")),
]
LIMIT = 25.0        # sekund jednego nagrania, po których walka jest wstrzymywana (narzędzie urywa w 30. sekundzie)
BEZ_RUCHU = 600


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def bez_ruchu():
    class W(ctypes.Structure):
        _fields_ = [("rozmiar", ctypes.c_uint), ("czas", ctypes.c_uint)]
    w = W(8, 0)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(w))
    return (ctypes.windll.kernel32.GetTickCount() - w.czas) / 1000


MS = "return tostring(DateTime.now().UnixTimestampMillis)"
KAMERA_ZA = ('local cam = workspace.CurrentCamera local p = game:GetService("Players").LocalPlayer '
             'local h = p.Character.HumanoidRootPart local f = Vector3.new(%f, 0, %f).Unit '
             'cam.CameraType = Enum.CameraType.Custom cam.CameraSubject = p.Character:FindFirstChildOfClass("Humanoid") '
             'cam.CFrame = CFrame.lookAt(h.Position - f * %f + Vector3.new(0, %f, 0), h.Position + f * 8) return "ok"')
IDZ = ('local ch = game:GetService("Players").LocalPlayer.Character local h, r = ch:FindFirstChildOfClass("Humanoid"), ch.HumanoidRootPart '
       'local c = Vector3.new(%f, r.Position.Y, %f) h:MoveTo(c) local t = os.clock() '
       'while os.clock() - t < %f and (Vector3.new(r.Position.X - c.X, 0, r.Position.Z - c.Z)).Magnitude > 1.5 do task.wait(0.05) end return "ok"')
POZIOM = ('local g = game:GetService("Players"):GetPlayers()[1] local s = workspace.StanGracza.Sygnaly.SterowanieSerwera '
          'for _ = 1, 4000 do local l = g:GetAttribute("Level") or 1 if l >= %d then break end '
          's:Invoke("przyznaj", g, { zloto = 0, doswiadczenie = math.max(20, math.floor(l * l * 1.5)) }) end '
          'return tostring(g:GetAttribute("Level"))')
UBIERZ = ('local g = game:GetService("Players"):GetPlayers()[1] local H = game:GetService("HttpService") '
          'local s = workspace.Kuznia.Sygnaly.SterowanieSerwera local zle = {} '
          'for _, id in { %s } do local r = s:Invoke("daj_przedmiot", g, id, "%s", "%s", 7) '
          'if r and r.ok then local z = s:Invoke("zaloz", g, r.przedmiot.uid) if not (z and z.ok) then table.insert(zle, id .. ":" .. tostring(z and (z.tekst or z.powod))) end '
          'else table.insert(zle, id .. ":" .. tostring(r and r.powod)) end end return H:JSONEncode(zle)')
DRZEWKO = ('local g = game:GetService("Players"):GetPlayers()[1] g:SetAttribute("SkillTree", \'%s\') task.wait(1.2) return "ok"')
SLOTY = ('local f = game:GetService("ReplicatedStorage").SkillSloty f:InvokeServer("wybierz", 1, "%s") task.wait(0.5) '
         'local w = f:InvokeServer("wybierz", 2, "%s") return game:GetService("HttpService"):JSONEncode(w and w.wybrane or {})')
BRAMA = ('local b = workspace:FindFirstChild("BramyKrain") return H:JSONEncode({ etap = tostring(b:GetAttribute("BramaKrainyEtap")), '
         'czasy = tostring(b:GetAttribute("BramaKrainyCzasy")), kamera = workspace.CurrentCamera.CameraType.Name, '
         'ms = DateTime.now().UnixTimestampMillis })')
# próba, gdy ktoś siedzi przy komputerze (25.12.2026): to samo, co robi ekran wyboru kota po PLAY, bez klawiatury
WYBOR_ZDALNY = ('local RS, lp = game:GetService("ReplicatedStorage"), game:GetService("Players").LocalPlayer '
                'if not lp:GetAttribute("Class") then RS:WaitForChild("ChooseClass"):FireServer("Warrior") task.wait(1) end '
                'if not lp:GetAttribute("Race") then RS:WaitForChild("ChooseRace"):FireServer("Elf") task.wait(1) end '
                'pcall(function() game:GetService("RunService"):UnbindFromRenderStep("ClassSelectCam") end) '
                'local g = lp.PlayerGui:FindFirstChild("ClassSelect") if g then g.Enabled = false end '
                'local hud = lp.PlayerGui:FindFirstChild("HUD") if hud then hud.Enabled = true end '
                'local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Custom c.FieldOfView = 70 '
                'c.CameraSubject = lp.Character:FindFirstChildOfClass("Humanoid") task.wait(0.3) '
                'return tostring(lp:GetAttribute("Class")) .. " " .. tostring(lp:GetAttribute("Race")) .. " " .. c.CameraType.Name')
PRZELOT = 'return tostring(workspace.CutscenkaBiomu:GetAttribute("KlientTrwa") == true) .. " " .. workspace.CurrentCamera.CameraType.Name'


class Film:
    def __init__(self, folder, kraina, studio, wierzch=True):
        self.wierzch = wierzch          # False: próba bez nagrań (okna Studio nie wysuwamy)
        self.folder, self.kraina, self.studio = os.path.abspath(folder), kraina, studio
        self.kawalki, self.imie, self.nagr = [], None, None
        self.plik = os.path.join(self.folder, kraina + ".json")
        self.dane = {}
        if os.path.isfile(self.plik):
            with open(self.plik, encoding="utf-8") as f:
                self.dane = json.load(f)

    # --- rozmowa ze Studio
    def call(self, n, a=None, timeout=None):
        return self.m.call(n, dict(a or {}, studio_id=self.sid), timeout=timeout)

    def maska(self, t):
        t = str(t)
        if self.imie:
            t = t.replace(self.imie, "<gracz>")
        return re.sub(r"Players\.[A-Za-z0-9_]+", "Players.<gracz>", t)

    def luau(self, kod, dm="Client", timeout=120):
        for i in range(2):
            r = self.call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=timeout)
            if not r["is_error"]:
                return (r["text"] or "").strip()
            if i:
                raise StudioError(self.maska(r["text"][:600]))
            time.sleep(1.5)

    def js(self, kod, dm="Client"):
        if "local H" not in kod:
            kod = 'local H = game:GetService("HttpService") ' + kod
        t = self.luau(J + kod, dm)
        try:
            w = json.loads(t)
        except ValueError:
            return {"_tekst": self.maska(t[:300])}
        return {} if w == [] else w

    def ms(self):
        return int(re.search(r"\d{12,}", self.luau(MS)).group(0))

    def czekaj(self, warunek, limit, co=0.3):
        t0 = time.time()
        while time.time() - t0 < limit:
            w = warunek()
            if w:
                return w
            time.sleep(co)
        return None

    def klawisz(self, k):
        self.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": k}]})

    # --- nagrania: lista kawałków (plik, start w ms według klienta, od–do do wycięcia)
    def start(self, nazwa):
        r = self.call("video_capture", {"is_start": True, "datamodel_type": "Client"}, timeout=60)
        if r["is_error"]:
            raise StudioError("nagranie nie ruszyło: " + self.maska(r["text"][:300]))
        self.nagr = {"nazwa": nazwa, "t": time.time()}

    def stop(self, od, do):
        n = self.nagr
        self.nagr = None
        r = self.call("video_capture", {"is_start": False, "datamodel_type": "Client"}, timeout=300)
        w = json.loads(r["text"])
        nr = sum(1 for k in self.kawalki if k["nazwa"] == n["nazwa"]) + 1
        cel = os.path.join(self.folder, "%s_%s_%d" % (self.kraina, n["nazwa"], nr))
        shutil.copyfile(w["artifacts"]["video"], cel + ".mp4")
        if w["artifacts"].get("frame_times"):
            shutil.copyfile(w["artifacts"]["frame_times"], cel + "_czasy" + os.path.splitext(w["artifacts"]["frame_times"])[1])
        self.kawalki.append({"nazwa": n["nazwa"], "plik": os.path.basename(cel) + ".mp4", "od": od, "do": do, "status": w.get("status")})
        log("   kawałek %s: %.1f s, %s" % (os.path.basename(cel), (do - od) / 1000, w.get("status")))

    def wiek(self):
        return time.time() - self.nagr["t"] if self.nagr else 0

    def zapisz(self, nazwa, **opis):
        self.dane[nazwa] = dict(opis, kawalki=[k for k in self.kawalki if k["nazwa"] == nazwa])
        with open(self.plik, "w", encoding="utf-8") as f:
            json.dump(self.dane, f, ensure_ascii=False, indent=1)

    # --- wejście do gry
    def __enter__(self):
        os.makedirs(self.folder, exist_ok=True)
        self.mcp = StudioMCP(timeout=180)
        self.m = self.mcp.__enter__()
        self.sid = wybierz_studio(self.m, self.studio)
        if "Current Studio Mode: Edit" not in self.call("get_studio_state")["text"]:
            self.mcp.__exit__(None, None, None)
            sys.exit("Studio nie jest w trybie Edit — nie przerywam cudzego Play")
        if self.wierzch:
            subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "studio_okno.py"), "--na-wierzch"], capture_output=True)
        self.gra = True
        try:
            self.call("start_stop_play", {"is_start": True}, timeout=180)
            self.czekaj(lambda: "Client" in self.call("get_studio_state")["text"] and self.luau(KOD["gotowy_klient"]) == "true", 120, 1.0)
            self.imie = self.luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server")
            self.luau(KOD["bez_nazwy"])
            # od 25.12.2026 ekran wyboru czeka na zapis gracza (do 2 s w próbie), więc „nie ma ekranu” tuż po starcie nic
            # nie znaczy: koniec dopiero z klasą i rasą. Okno Studio w tle nie dostaje klawiszy — wtedy wybór bez klawiatury
            wybrany = 'return tostring(p:GetAttribute("Class") ~= nil and p:GetAttribute("Race") ~= nil)'
            for _ in range(8):
                w = self.js(KOD["wybor_klasy"])
                if not w.get("ekran") and w.get("kamera") == "Custom" and \
                        self.luau('local p = game:GetService("Players").LocalPlayer ' + wybrany) == "true":
                    break
                self.klawisz("Return")
                time.sleep(1.5)
            else:
                log("wybór kota zdalnie:", self.luau(WYBOR_ZDALNY))
            self.luau('local h = game:GetService("Players").LocalPlayer.Character:FindFirstChildOfClass("Humanoid") '
                      'h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None return "ok"')
        except BaseException:
            self.__exit__(*sys.exc_info())
            raise
        return self

    def __exit__(self, *a):
        try:
            if getattr(self, "gra", False):
                self.gra = False
                self.call("start_stop_play", {"is_start": False}, timeout=180)
                self.czekaj(lambda: "Current Studio Mode: Edit" in self.call("get_studio_state")["text"], 40, 0.5)
                log("Stop, Studio w Edit")
        finally:
            self.mcp.__exit__(None, None, None)
        return False

    def bez_poradnika(self):
        w = {}
        for _ in range(12):                                # tuż po wejściu poradnik jeszcze nie zna gracza („brak”)
            w = self.js('local p = workspace:FindFirstChild("Poradnik") local s = p and p:FindFirstChild("Sygnaly") s = s and s:FindFirstChild("SterowanieProby") '
                        'if not s then return H:JSONEncode({ brak = true }) end return H:JSONEncode(J(s:Invoke("pomin")))', "Server")
            if w.get("ok"):
                break
            time.sleep(1.5)
        log("poradnik pominięty:", w.get("ok"), w.get("powod") or "")

    # --- walka
    def odtw(self, arg):
        return self.js(KOD["odtw"] % arg)

    def przebieg(self, nazwa, od, stan, wstrzymaj, zamknij):
        """Od ruszenia sceny do karty wyniku; dłuższa walka jest wstrzymywana na zmianę nagrania."""
        ost = {}
        t0 = time.time()
        while time.time() - t0 < 150:
            st = stan()
            if st.get("faza") not in ("odtwarzanie", None, "brak"):
                break
            if st.get("faza") == "odtwarzanie":
                ost = st
            elif ost:
                break
            if self.wiek() > LIMIT and st.get("faza") == "odtwarzanie":
                t = wstrzymaj(True)
                self.stop(od, t)
                self.start(nazwa)
                time.sleep(0.8)
                od = wstrzymaj(False)
            time.sleep(0.25)
        time.sleep(3.2)
        do = self.ms()
        self.stop(od, do)
        zamknij()
        return ost

    def wstrzymaj_kraina(self, tak):
        t = self.luau('workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("wstrzymaj", %s) ' % ("true" if tak else "false") + MS)
        return int(re.search(r"\d{12,}", t).group(0))

    def walka(self, kont, strefa, gatunek, poziom):
        cel = None
        for _ in range(20):
            cel = self.js((KOD["potwor_w_strefie"] % strefa).replace("PustyniaPasGra", kont), "Server")
            if cel.get("id"):
                break
            time.sleep(2)
        if not (cel or {}).get("id"):
            log("BRAK potwora w strefie", strefa)
            return None
        p = self.js((KOD["pozycja_potwora"] % cel["id"]).replace("PustyniaPasGra", kont), "Server")
        self.luau(KOD["kamera_zwykla"])
        self.luau(KOD["przestaw"] % (p[0] - 15, p[1] + 3.2, p[2], 1.0), "Server")
        time.sleep(2.5)
        self.luau(KAMERA_ZA % (1, 0, 13, 5))
        time.sleep(0.4)
        self.start(strefa)
        time.sleep(0.5)
        od = self.ms()
        p = self.js((KOD["pozycja_potwora"] % cel["id"]).replace("PustyniaPasGra", kont), "Server") or p
        self.luau(IDZ % (p[0] - 6, p[2], 2.5))
        trwa = lambda: self.js(KOD["klient_potworow"].replace("PustyniaPasGra", kont)).get("walka")  # noqa: E731
        self.klawisz("E")
        jak = "E"
        if not self.czekaj(trwa, 2.5, 0.25):
            self.luau((KOD["walcz"] % cel["id"]).replace("PustyniaPasGra", kont))
            jak = "haczyk"
        if not self.czekaj(lambda: self.odtw('"stan"').get("faza") == "odtwarzanie", 15, 0.25):
            self.stop(od, self.ms())
            log("walka nie ruszyła:", strefa)
            return None
        w = self.przebieg(strefa, od, lambda: self.odtw('"stan"'), self.wstrzymaj_kraina, lambda: self.odtw('"zamknij"'))
        wynik = self.js((KOD["kont_atr"] % (kont, '"SerwerOstatniaWalka"')), "Server").get("SerwerOstatniaWalka")
        self.czekaj(lambda: not trwa(), 20, 0.3)
        log("%s: potwór LV %s, bohater LV %s, start %s, czas %s, zwycięzca %s" % (gatunek, cel.get("poziom"), poziom, jak, w.get("czas"), w.get("zwyciezca")))
        self.zapisz(strefa, gatunek=gatunek, poziom=cel.get("poziom"), bohater=poziom, zwyciezca=w.get("zwyciezca"), czas=w.get("czas"),
                    serwer=self.maska(wynik)[:120])
        return w.get("zwyciezca")

    # --- brama po Strażniku: scenka rusza sama (klucz → brama → przelot następnej krainy)
    def brama(self, id_bramy):
        self.start("brama")
        od, etapy, t0 = None, [], time.time()
        koniec = False
        while time.time() - t0 < 75:
            b = self.js(BRAMA)
            e = str(b.get("etap"))
            if not etapy or etapy[-1][0] != e:
                etapy.append((e, b.get("ms")))
            if e.startswith(id_bramy + ":") and od is None:
                od = b["ms"] - 700
            if od is None and self.wiek() > 14:            # scenka jeszcze czeka na spokój — świeże nagranie
                self.stop(0, 0)
                self.kawalki.pop()
                self.start("brama")
            if e == id_bramy + ":koniec" or (od and self.wiek() > 28.5):
                koniec = e.endswith(":koniec")
                break
            time.sleep(0.12)
        do = self.ms()
        self.stop(od or do - 1000, do)
        log("brama %s: %s" % (id_bramy, " → ".join(x[0].split(":")[-1] for x in etapy)))
        self.zapisz("brama", id=id_bramy, etapy=etapy, cala=koniec)
        if not koniec:
            self.czekaj(lambda: self.luau(PRZELOT) == "false Custom", 40, 0.5)
            self.przelot(id_bramy)

    def przelot(self, kraina):
        """Osobne nagranie samego przelotu, gdy scenka z przelotem nie mieści się w 30 sekundach."""
        time.sleep(1.0)
        self.start("przelot")
        time.sleep(0.4)
        od = self.ms()
        self.luau('local g = game:GetService("Players"):GetPlayers()[1] return tostring(workspace.CutscenkaBiomu.Sygnaly.SterowanieCutscenki:Invoke("odtworz", g.Name, "%s"))' % kraina, "Server")
        self.czekaj(lambda: self.luau(PRZELOT).startswith("true"), 12, 0.15)
        t1 = self.ms()
        self.czekaj(lambda: self.luau(PRZELOT) == "false Custom", 22, 0.15)
        self.stop(max(od, t1 - 200), self.ms())
        self.zapisz("przelot", id=kraina)


def kraina(f, k, tylko):
    d = KRAINY[k]
    f.bez_poradnika()
    kont = d["kont"]
    f.czekaj(lambda: f.js(KOD["kont_atr"] % (kont, '"SerwerPasaGotowy"'), "Server").get("SerwerPasaGotowy"), 60, 1.0)
    f.luau('local g = game:GetService("Players"):GetPlayers()[1] g:SetAttribute("Class", "%s") return "ok"' % d["klasa"], "Server")
    for s in d["pokonani"]:
        f.luau(KOD["gracz_ustaw"] % ("PokonalStraznika" + s, "true"), "Server")
    f.luau(KOD["cutscenki_oznacz"], "Server")
    drz = {"Player_Root": 1, "Pets_Root": 1, "Player_Slot1": 1, "Player_Slot2": 1, d["um"][0]: 2, d["um"][1]: 2}
    f.luau(DRZEWKO % json.dumps(drz), "Server")
    log("klasa %s, umiejętności %s" % (d["klasa"], f.luau(SLOTY % d["um"])))
    for strefa, gatunek, poziom, strój in d["walki"]:
        if strój:
            f.luau(POZIOM % poziom, "Server")
            zle = f.luau(UBIERZ % (", ".join('"%s"' % x for x in strój[2]), strój[0], strój[1]), "Server")
            if zle not in ("[]", "{}"):
                log("nie założone:", zle)
        if tylko and strefa not in tylko:
            continue
        lv = f.luau(POZIOM % poziom, "Server")
        if strefa == "straznik" and d["brama"]:            # przelot następnej krainy ma się zagrać w scence bramy
            f.luau(KOD["cutscenki_zapomnij"].replace('"pustynia"', '"%s"' % d["brama"]), "Server")
        for proba in range(3):
            if f.walka(kont, strefa, gatunek, lv) in ("gracz", None):
                break
            log("przegrana — powtarzam")
            f.kawalki = [x for x in f.kawalki if x["nazwa"] != strefa]
            f.luau(POZIOM % (poziom + 2 * proba + 2), "Server")
            time.sleep(4)
        if strefa == "straznik" and d["brama"] and (not tylko or "brama" in tylko):
            f.brama(d["brama"])
        f.luau(KOD["kamera_zwykla"])


def gory(f, tylko):
    f.bez_poradnika()
    f.czekaj(lambda: f.luau('local k = workspace:FindFirstChild("GoryWalka") return tostring(k ~= nil and k:GetAttribute("KlientGotowy") == true)') == "true", 90, 1.0)
    P = 'workspace.GoryWalka.Proba:Invoke(%s)'

    def wstrzymaj(tak):
        t = f.luau((P % ('"wstrzymaj", ' + ("true" if tak else "false"))) + " " + MS)
        return int(re.search(r"\d{12,}", t).group(0))
    for gatunek, klasa, strój in GORY:
        if tylko and gatunek not in tylko:
            continue
        f.luau('local g = game:GetService("Players"):GetPlayers()[1] g:SetAttribute("StrojProba_%s", "%s") '
               'g:SetAttribute("Class", "%s") return "ok"' % (klasa, ",".join(strój), {"wojownik": "Warrior", "zwiadowca": "Scout", "mag": "Mage"}[klasa]), "Server")
        time.sleep(4.0)
        for _ in range(3):
            f.luau('workspace.GoryWalka:SetAttribute("BiomAreny", "gory") return "ok"')
            f.luau('task.spawn(function() for _ = 1, 100 do workspace.GoryWalka:SetAttribute("BiomAreny", "gory") task.wait(0.05) end end) '
                   'workspace.GoryWalka.Zacznij:Fire("%s", "%s", { bezPowtorki = true }) return "ok"' % (gatunek, klasa))
            if not f.czekaj(lambda: f.js("return H:JSONEncode(J(" + P % '"stan"' + "))").get("faza") == "odtwarzanie", 20, 0.25):
                log("walka nie ruszyła:", gatunek)
                break
            wstrzymaj(True)                                # scena pokazuje się kilka sekund po starcie — czekamy na stojącym czasie
            time.sleep(7.0)
            f.start(gatunek)
            time.sleep(0.6)
            od = wstrzymaj(False)
            w = f.przebieg(gatunek, od, lambda: f.js("return H:JSONEncode(J(" + P % '"stan"' + "))"), wstrzymaj,
                           lambda: f.luau('workspace.GoryWalka.Zamknij:Fire() return "ok"'))
            log("%s: czas %s, zwycięzca %s" % (gatunek, w.get("czas"), w.get("zwyciezca")))
            f.zapisz(gatunek, gatunek=gatunek, zwyciezca=w.get("zwyciezca"), czas=w.get("czas"))
            time.sleep(2.0)
            if w.get("zwyciezca") == "gracz":
                break
            f.kawalki = [x for x in f.kawalki if x["nazwa"] != gatunek]


KROL = ('local k = workspace:FindFirstChild("BramaKlodka") local s = k.Sygnaly.SterowanieKlienta:Invoke("krol") '
        'return H:JSONEncode({ etap = tostring(k:GetAttribute("KrolScena")), krol = s, kamera = workspace.CurrentCamera.CameraType.Name, ms = DateTime.now().UnixTimestampMillis })')


def krol(f, _):
    """Brama Leśna: król rzuca klucz, kot łapie i otwiera, potem przelot przez Las."""
    f.bez_poradnika()
    mb = f.js('local b = workspace.MiasteczkoBazar.BramaLesna:GetPivot().Position return H:JSONEncode({ b.X, b.Y, b.Z })', "Server")
    f.luau(KOD["przestaw"] % (mb[0] - 30, mb[1] + 4, mb[2], 1.0), "Server")
    w = f.czekaj(lambda: (lambda x: x if (x.get("krol") or {}).get("jest") else None)(f.js(KROL)), 40, 0.5)
    if not w:
        log("króla nie ma przy bramie:", f.js(KROL))
        return
    m = w["krol"]["miejsce"]
    dx, dz = mb[0] - 30 - m[0], mb[2] - m[2]
    n = (dx * dx + dz * dz) ** 0.5
    x, z = m[0] + dx / n * 24, m[2] + dz / n * 24
    f.luau(KOD["przestaw"] % (x, m[1] + 3.5, z, 1.0), "Server")
    time.sleep(2.0)
    f.luau(KAMERA_ZA % (m[0] - x, m[2] - z, 13, 5))
    time.sleep(0.5)
    f.start("brama")
    time.sleep(0.4)
    od = f.ms()
    f.luau('local h = game:GetService("Players").LocalPlayer.Character:FindFirstChildOfClass("Humanoid") h:MoveTo(Vector3.new(%f, 0, %f)) return "ok"' % (m[0], m[2]))
    etapy, koniec = [], False
    while f.wiek() < 28.8:
        b = f.js(KROL)
        e = b.get("etap")
        if not etapy or etapy[-1][0] != e:
            etapy.append((e, b.get("ms")))
        if e == "koniec":
            koniec = True
            break
        time.sleep(0.12)
    f.stop(od, f.ms())
    log("król:", " → ".join(str(x[0]) for x in etapy))
    f.zapisz("brama", id="las", etapy=etapy, cala=koniec)
    if not koniec:
        f.czekaj(lambda: f.luau(PRZELOT) == "false Custom", 40, 0.5)
        f.przelot("las")


def main():
    for st in (sys.stdout, sys.stderr):
        st.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("kraina", choices=list(KRAINY) + ["gory", "krol"])
    ap.add_argument("--studio", default=None)
    ap.add_argument("--tylko", default="")
    a = ap.parse_args()
    if os.path.normcase(os.path.abspath(a.folder)).startswith(os.path.normcase(REPO) + os.sep):
        sys.exit("Folder nagrań leży w repozytorium — podaj folder poza repo")
    while bez_ruchu() < BEZ_RUCHU:
        time.sleep(5)
    tylko = [x for x in a.tylko.split(",") if x]
    with Film(a.folder, a.kraina, a.studio) as f:
        log("Play:", a.kraina)
        if a.kraina == "krol":
            krol(f, tylko)
        elif a.kraina == "gory":
            gory(f, tylko)
        else:
            kraina(f, a.kraina, tylko)
    return 0


if __name__ == "__main__":
    sys.exit(main())
