#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nagrania z gry do reklamy w pionie (25/26.12.2026, Karol: „Reklama out now musi chyba być z faktycznej gry”).

Play ze znacznikiem próby (tools/studio_mcp.py): prawdziwy zapis nietknięty, miejsce nie jest zapisywane ani publikowane.
Obraz łapie narzędzie Studio (video_capture): cały widok, także część okna poza ekranem i pod zaciemnieniem, ok. 30 kl./s, najwyżej 30 s.
Kamerę w walce prowadzi pomocnik.luau (haczyk na interfejsie walki), a nie gra; wszystko znika po Stop.
"""
import ctypes
import json
import os
import re
import subprocess
import sys
import time
from ctypes import wintypes

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("BC_REPO") or os.path.abspath(os.path.join(TU, "..", "..", ".."))
NAGR = os.environ.get("BC_NAGR") or os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing", "nagrania", "outnow")
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "tools", "studio")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import film_walk_krain as FW  # noqa: E402
import studio_okno as SO  # noqa: E402
from studio_mcp import StudioMCP, StudioError  # noqa: E402
from cel_studio import wybierz_studio  # noqa: E402

KOD, J = FW.KOD, FW.J
u32 = ctypes.windll.user32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:  # noqa: BLE001
    pass
STAN = os.path.join(os.path.dirname(os.path.dirname(NAGR)), "robocze", "reklama_gra_stan.json")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def stan(**zm):
    d = {}
    if os.path.isfile(STAN):
        with open(STAN, encoding="utf-8") as f:
            d = json.load(f)
    if zm:
        d.update(zm)
        os.makedirs(os.path.dirname(STAN), exist_ok=True)
        with open(STAN, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    return d


# ---------------------------------------------------------------- okno
class PLACEMENT(ctypes.Structure):
    _fields_ = [("length", wintypes.UINT), ("flags", wintypes.UINT), ("showCmd", wintypes.UINT), ("ptMin", wintypes.POINT),
                ("ptMax", wintypes.POINT), ("rc", wintypes.RECT)]


def hwnd():
    o = SO.okna_studio()
    z = [x for x in o if "Crycket" in x[1] or "Blocky" in x[1]] or o
    if not z:
        raise SystemExit("nie ma okna Studio")
    return z[0][0]


def okno_zapamietaj():
    h = hwnd()
    p = PLACEMENT()
    p.length = ctypes.sizeof(p)
    u32.GetWindowPlacement(ctypes.c_void_p(h), ctypes.byref(p))
    d = dict(show=p.showCmd, rc=[p.rc.left, p.rc.top, p.rc.right, p.rc.bottom])
    stan(okno=d)
    return d


def okno_przywroc():
    h = hwnd()
    d = stan().get("okno")
    if not d:
        return
    p = PLACEMENT()
    p.length = ctypes.sizeof(p)
    u32.GetWindowPlacement(ctypes.c_void_p(h), ctypes.byref(p))
    p.showCmd = d["show"]
    p.rc = wintypes.RECT(*d["rc"])
    u32.SetWindowPlacement(ctypes.c_void_p(h), ctypes.byref(p))


def okno_ustaw(x, y, w, hh, spod=False):
    """spod = okno leży pod wszystkimi innymi i nie zabiera klawiatury, więc przy komputerze można w tym czasie pracować."""
    h = hwnd()
    if u32.IsZoomed(ctypes.c_void_p(h)) or u32.IsIconic(ctypes.c_void_p(h)):
        u32.ShowWindow(ctypes.c_void_p(h), 4 if spod else 9)
        time.sleep(0.4)
    u32.SetWindowPos(ctypes.c_void_p(h), ctypes.c_void_p(1 if spod else 0), x, y, w, hh, 0x0450 if spod else 0x0440)
    time.sleep(0.5)
    r = wintypes.RECT()
    u32.GetWindowRect(ctypes.c_void_p(h), ctypes.byref(r))
    return [r.left, r.top, r.right - r.left, r.bottom - r.top]


def okno_stan():
    h = hwnd()
    r = wintypes.RECT()
    u32.GetWindowRect(ctypes.c_void_p(h), ctypes.byref(r))
    c = wintypes.RECT()
    u32.GetClientRect(ctypes.c_void_p(h), ctypes.byref(c))
    return dict(hwnd=h, okno=[r.left, r.top, r.right - r.left, r.bottom - r.top], klient=[c.right, c.bottom],
                zoom=bool(u32.IsZoomed(ctypes.c_void_p(h))), styl=hex(u32.GetWindowLongW(ctypes.c_void_p(h), -16) & 0xFFFFFFFF))


def klawisz_win(vk):
    SO.na_wierzch(hwnd())
    time.sleep(0.3)
    u32.keybd_event(vk, 0, 0, 0)
    time.sleep(0.05)
    u32.keybd_event(vk, 0, 2, 0)


# ---------------------------------------------------------------- nagrywanie okna
class Nagranie:
    def __init__(self, plik, wyc=None, fps=60, cq=15):
        os.makedirs(os.path.dirname(plik), exist_ok=True)
        self.plik = plik
        f = "gfxcapture=hwnd=%d:capture_cursor=0:max_framerate=%d" % (hwnd(), fps)
        if wyc:
            f += ":crop_left=%d:crop_top=%d:crop_right=%d:crop_bottom=%d" % tuple(wyc)
        self.log = open(plik + ".log", "w", encoding="utf-8")
        self.p = subprocess.Popen(["ffmpeg", "-hide_banner", "-y", "-loglevel", "warning", "-filter_complex", f + "[v]", "-map", "[v]",
                                   "-c:v", "h264_nvenc", "-preset", "p4", "-cq", str(cq), "-g", "30", plik],
                                  stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=self.log)
        self.t0 = time.time()

    def stop(self):
        try:
            self.p.stdin.write(b"q")
            self.p.stdin.flush()
            self.p.wait(20)
        except Exception:  # noqa: BLE001
            self.p.terminate()
        self.log.close()
        return time.time() - self.t0


class NagranieGry:
    """Nagranie z silnika (narzędzie Studio video_capture): cała wysokość widoku, także ta poza ekranem; ok. 30 kl./s, do 30 s."""
    def __init__(self, r, plik):
        self.r, self.plik = r, plik
        os.makedirs(os.path.dirname(plik), exist_ok=True)
        w = r.call("video_capture", {"is_start": True, "datamodel_type": "Client"}, timeout=60)
        if w.get("is_error"):
            log("nagranie nie ruszyło:", str(w.get("text"))[:200])
        self.t0 = time.time()

    def stop(self):
        w = self.r.call("video_capture", {"is_start": False, "datamodel_type": "Client"}, timeout=300)
        t = time.time() - self.t0
        try:
            a = json.loads(w["text"])
            import shutil
            shutil.move(a["artifacts"]["video"], self.plik)
            shutil.move(a["artifacts"]["frame_times"], self.plik[:-4] + ".pts.json")
            if a.get("status") != "completed" or a.get("warnings"):
                log("  uwaga nagrania:", a.get("status"), a.get("warnings"))
        except Exception as e:  # noqa: BLE001
            log("  BŁĄD nagrania:", e, str(w.get("text"))[:300])
        return t


def klatka(plik, cel, t="0"):
    subprocess.run(["ffmpeg", "-hide_banner", "-y", "-loglevel", "error", "-ss", str(t), "-i", plik, "-frames:v", "1", cel])


# ---------------------------------------------------------------- Studio
ZAMIANY = [
    ("local PROPORCJE = 16 / 9", "local PROPORCJE = 0.01", 1),
    ("local WYS_TABLICZKI = 0.2", "local WYS_TABLICZKI = 0.0735", 1),
    ("self.gornyMargines + 0.31", "self.gornyMargines + 0.125", 2),
    ("math.max(0.35, self.gornyMargines", "math.max(0.14, self.gornyMargines", 1),
    ("0.35 + g", "0.13 + g", 2),
    ("0.355 + (self.gornyMargines", "0.14 + (self.gornyMargines", 1),
    ("self.gornyMargines = math.max(0.045, ", "self.gornyMargines = math.max(0.075, ", 1),
    ("zajete = wstawka.Height * f", "zajete = 0", 1),
    ("self.skalaObrysu = kadrWys / WYS_ODNIESIENIA", "self.skalaObrysu = sz / 900", 1),
    ("self.umiejetnosc.Position = UDim2.fromScale(if self.wstegaNaDole then 0.235 else 0.5, if self.wstegaNaDole then 0.905 else 0.3)",
     "self.umiejetnosc.Position = UDim2.fromScale(0.5, 0.205)", 1),
    ("self.umiejetnosc.Size = UDim2.fromScale(if self.wstegaNaDole then 0.36 else 0.4, if self.wstegaNaDole then 0.08 else 0.07)",
     "self.umiejetnosc.Size = UDim2.fromScale(0.6, 0.04)", 1),
    ("UDim2.fromScale(0.62, 0.2)", "UDim2.fromScale(0.9, 0.11)", 1),
]


def lua_tekst(t):
    n = 1
    while "]" + "=" * n + "]" in t:
        n += 1
    return "[" + "=" * n + "[\n" + t + "]" + "=" * n + "]"


class Rek(FW.Film):
    """Połączenie z trwającym Studio; Play włącza i wyłącza osobne polecenie, więc sceny można puszczać po kolei."""

    def __init__(self):
        super().__init__(NAGR, "outnow", None, True)
        self.n = None

    def __enter__(self):
        os.makedirs(self.folder, exist_ok=True)
        self.mcp = StudioMCP(timeout=180)
        self.m = self.mcp.__enter__()
        self.sid = wybierz_studio(self.m, None)
        self.gra = False
        self.imie = stan().get("_")
        return self

    def __exit__(self, *a):
        if self.n:
            self.n.stop()
            self.n = None
        self.mcp.__exit__(None, None, None)
        return False

    def tryb(self):
        return self.call("get_studio_state")["text"]

    # --- Play
    def play(self, rasa="Human", klasa="Warrior"):
        if "Current Studio Mode: Edit" not in self.tryb():
            raise SystemExit("Studio nie jest w trybie Edit")
        self.call("start_stop_play", {"is_start": True}, timeout=240)
        self.czekaj(lambda: "Client" in self.tryb() and self.luau(KOD["gotowy_klient"]) == "true", 150, 1.0)
        self.imie = self.luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server")
        self.luau('workspace:SetAttribute("NagranieMarketingu", true) return "ok"', "Server")
        self.luau(KOD["bez_nazwy"])
        wyb = (FW.WYBOR_ZDALNY.replace('FireServer("Warrior")', 'FireServer("%s")' % klasa).replace('FireServer("Elf")', 'FireServer("%s")' % rasa))
        # ekran wyboru czeka na zapis gracza (do 2 s w próbie): próbujemy, aż klasa i rasa są ustawione
        for _ in range(12):
            w = self.luau(wyb)
            if w.startswith("%s %s" % (klasa, rasa)):
                break
            time.sleep(1.5)
        log("wybór kota:", w)
        self.luau('local h = game:GetService("Players").LocalPlayer.Character:FindFirstChildOfClass("Humanoid") '
                  'h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None return "ok"')

    def stop_play(self):
        self.call("start_stop_play", {"is_start": False}, timeout=240)
        self.czekaj(lambda: "Current Studio Mode: Edit" in self.tryb(), 60, 0.5)
        log("Stop, Studio w Edit")

    def wstrzyknij(self, pion=True):
        """Kopia interfejsu walki w pionie i skrypt pomocniczy — tylko u klienta tej próby."""
        if pion:
            zam = ",".join("{%s,%s,%d}" % (lua_tekst(a), lua_tekst(b), n) for a, b, n in ZAMIANY)
            zam = zam.replace("[=[\n", "[=[")
            self.luau('local s = workspace.TestWalki2.Moduly:FindFirstChild("InterfejsWalki2Pion") if s then s:Destroy() end return "ok"')
            kod = ('local M = workspace.TestWalki2.Moduly local org = M.InterfejsWalki2 local s = org.Source '
                   'if #s < 1000 then return "BRAK ZRODLA " .. #s end local zle = {} '
                   'for i, z in {' + zam + '} do local n, od = 0, 1 while n < z[3] do local p, q = string.find(s, z[1], od, true) '
                   'if not p then break end s = string.sub(s, 1, p - 1) .. z[2] .. string.sub(s, q + 1) od = p + #z[2] n += 1 end '
                   'if n ~= z[3] then table.insert(zle, i .. ":" .. n) end end '
                   'local ile s, ile = string.gsub(s, "rozmiar = (0%.%d+), zycie", function(x) return string.format("rozmiar = %.4f, zycie", tonumber(x) * 0.56) end) '
                   'local k = org:Clone() k.Name = "InterfejsWalki2Pion" k.Source = s k.Parent = M '
                   'return "ok " .. #s .. " style " .. ile .. " zle " .. table.concat(zle, ",")')
            log("interfejs w pionie:", self.luau(kod)[:200])
        with open(os.path.join(TU, "pomocnik.luau"), encoding="utf-8") as f:
            z = f.read()
        aw = ''
        if pion:
            aw = ('local ko = game:GetService("Players").LocalPlayer.PlayerScripts:FindFirstChild("Client") ko = ko and ko:FindFirstChild("AwansEfekt") '
                  'if ko then local s, n = string.gsub(ko.Source, "min = 0%.6, maks = 0%.95", "min = 0.3, maks = 0.47") local k = ko:Clone() '
                  'k.Name = "AwansEfektPion" k.Source = s if n == 1 then k.Parent = ls end end ')
        self.luau('local a = game:GetService("Players").LocalPlayer.PlayerScripts:FindFirstChild("ReklamaPomocnik") if a then a:Destroy() end '
                  'local b = workspace:FindFirstChild("Reklama") if b then b:Destroy() end for _, g in game:GetService("Players").LocalPlayer.PlayerGui:GetChildren() do '
                  'if g.Name == "Freecam" and g:IsA("ScreenGui") and g.DisplayOrder == 100000 then g:Destroy() end end '
                  'pcall(function() game:GetService("RunService"):UnbindFromRenderStep("ReklamaCzas") end) pcall(function() game:GetService("RunService"):UnbindFromRenderStep("ReklamaTor") end) return "ok"')
        w = self.luau('local ls = Instance.new("LocalScript") ls.Name = "ReklamaPomocnik" ls.Source = ' + lua_tekst(z) + ' ' + aw
                      + ' ls.Parent = game:GetService("Players").LocalPlayer.PlayerScripts task.wait(1.5) '
                      'local r = workspace:FindFirstChild("Reklama") return r and ("gotowy=" .. tostring(r:GetAttribute("Gotowy")) .. " pion=" .. tostring(r:GetAttribute("Pion")) .. " awans=" .. tostring(r:GetAttribute("AwansPion"))) or "NIE RUSZYŁ"')
        log("pomocnik:", w)
        return w

    def rez(self, co, dane=None):
        d = "nil" if dane is None else lua_tekst(json.dumps(dane)).replace("[=[\n", "[=[")
        return self.luau('return tostring(workspace.Reklama.Polecenie:Invoke("%s", %s))' % (co, d))

    # --- nagranie z dziennikiem chwil
    def start(self, nazwa):
        n = self.rez("bezImienia")
        if n not in ("0", ""):
            log("  schowane napisy z nazwą konta:", n[:60])
        self.rez("dziennik", {"wyczysc": True})
        n = 1
        while os.path.exists(os.path.join(self.folder, "%s_%d.mp4" % (nazwa, n))):
            n += 1
        self.baza = os.path.join(self.folder, "%s_%d" % (nazwa, n))
        self.n = NagranieGry(self, self.baza + ".mp4") if stan().get("silnik", True) else Nagranie(self.baza + ".mp4", stan().get("wyciecie"))
        time.sleep(0.4)

    def stop(self, od=None, do=None, **opis):
        if not self.n:
            return None
        s = self.n.stop()
        self.n = None
        t = self.rez("dziennik")
        try:
            d = json.loads(t)
        except ValueError:
            d = []
        with open(self.baza + ".json", "w", encoding="utf-8") as f:
            json.dump(dict(opis, dziennik=d), f, ensure_ascii=False)
        log("  nagranie %s: %.1f s, chwil %d, %.1f MB" % (os.path.basename(self.baza), s, len(d), os.path.getsize(self.baza + ".mp4") / 1e6))
        return self.baza

    # --- bohater
    def poziom(self, n):
        """Doświadczenie z haczyka prób, najwyżej 1 mln na raz (limit gry), aż do poziomu n."""
        kod = ('local g = game:GetService("Players"):GetPlayers()[1] local s = workspace.StanGracza.Sygnaly.SterowanieSerwera local t = os.clock() '
               'for _ = 1, 20000 do local l = g:GetAttribute("Level") or 1 if l >= %d or os.clock() - t > 6 then break end '
               's:Invoke("przyznaj", g, { zloto = 0, doswiadczenie = math.min(1000000, math.max(20, math.floor(l * l * 1.5))) }) end '
               'return tostring(g:GetAttribute("Level"))') % n
        w = "0"
        for _ in range(30):
            w = self.luau(kod, "Server")
            if int(w) >= n:
                break
        return w

    def ubierz(self, przedmioty, rz, kraina):
        w = self.luau(FW.UBIERZ % (", ".join('"%s"' % x for x in przedmioty), rz, kraina), "Server")
        if w not in ("[]", "{}"):
            log("nie założone:", self.maska(w))

    def zdejmij(self):
        """Kot bez przedmiotów (próba: gracz w pamięci)."""
        return self.luau('local g = game:GetService("Players"):GetPlayers()[1] local H = game:GetService("HttpService") '
                         'local s = workspace.Kuznia.Sygnaly.SterowanieSerwera local ok, w = pcall(function() return s:Invoke("stan", g) end) '
                         'return H:JSONEncode({ ok = ok, w = typeof(w) })', "Server")

    def przenies(self, x, y, z, kx=1.0):
        self.luau(KOD["przestaw"] % (x, y, z, kx), "Server")

    # --- walka w krainie
    def potwor(self, kont, strefa, limit=60):
        t0 = time.time()
        while time.time() - t0 < limit:
            c = self.js((KOD["potwor_w_strefie"] % strefa).replace("PustyniaPasGra", kont), "Server")
            if c.get("id"):
                return c
            time.sleep(1.5)
        return None

    def do_potwora(self, kont, strefa, odl=14):
        c = self.potwor(kont, strefa)
        if not c:
            log("BRAK potwora", kont, strefa)
            return None
        p = self.js((KOD["pozycja_potwora"] % c["id"]).replace("PustyniaPasGra", kont), "Server")
        self.przenies(p[0] - odl, p[1] + 3.2, p[2])
        time.sleep(1.2)
        return c

    def st(self):
        return self.odtw('"stan"')

    def walka2(self, kont, strefa, nazwa, plan, po=2.4, limit=70, nagrywaj=True, zamknij=True, odl=14, maks=None, bez_dojscia=False, od=None, wybor=None):
        c = self.potwor(kont, strefa) if bez_dojscia else self.do_potwora(kont, strefa, odl)
        if not c:
            return None
        if plan is not None:
            self.rez("plan", plan)
        if nagrywaj and od is None:
            self.start(nazwa)
        for proba in range(5):
            w = self.luau((KOD["walcz"] % c["id"]).replace("PustyniaPasGra", kont))
            if self.czekaj(lambda: self.st().get("faza") == "odtwarzanie", 5 + proba * 2, 0.2):
                break
            log("  próba %d: walka nie ruszyła (%s), podchodzę jeszcze raz" % (proba + 1, w))
            c = self.do_potwora(kont, strefa, odl - 2 * (proba % 3)) or c
        else:
            log("walka nie ruszyła:", kont, strefa, str(self.st())[:200])
            self.stop()
            return None
        if od is not None:                          # skok pokazu do wybranej chwili: ujemne = względem powalenia, dodatnie = od początku
            time.sleep(1.2)
            s = self.st()
            cel = (s.get("tPokonany") or s.get("czas") or 0) + od if od < 0 else od
            log("  zwycięzca %s, powalenie %.2f, skok do %.2f" % (s.get("zwyciezca"), s.get("tPokonany") or -1, cel))
            if wybor and not wybor(s):
                log("  nie ten wynik, pomijam")
                self.odtw('"zamknij"')
                self.czekaj(lambda: not self.js(KOD["klient_potworow"].replace("PustyniaPasGra", kont)).get("walka"), 20, 0.3)
                return None
            self.odtw('"wstrzymaj", true')
            self.odtw('"przewinDo", %.3f' % max(cel, s.get("tau", 0) + 0.05))
            if nagrywaj:
                self.start(nazwa)
            self.odtw('"wstrzymaj", false')
        t0, ost = time.time(), {}
        while time.time() - t0 < limit:
            s = self.st()
            if s.get("faza") == "odtwarzanie":
                ost = s
                if s.get("tPokonany") and s.get("tau", 0) >= s["tPokonany"] + po:
                    break
                if maks and s.get("tau", 0) > maks:
                    break
            elif ost:
                break
            time.sleep(0.15)
        b = self.stop(strefa=strefa, gatunek=c.get("gatunek"), poziom=c.get("poziom"), zwyciezca=ost.get("zwyciezca"), czas=ost.get("czas"),
                      tPokonany=ost.get("tPokonany"), scena=self.rez("scena")) if nagrywaj else None
        log("%s LV %s: zwycięzca %s, czas %s, zdarzeń %s, blad %s" % (c.get("gatunek"), c.get("poziom"), ost.get("zwyciezca"), ost.get("czas"),
                                                                     ost.get("zdarzen"), self.rez("stan")[:160]))
        if zamknij:
            self.odtw('"zamknij"')
            self.czekaj(lambda: not self.js(KOD["klient_potworow"].replace("PustyniaPasGra", kont)).get("walka"), 20, 0.3)
        return b, ost


# ---------------------------------------------------------------- ujęcia (układ sceny: kot x=-S/2, wróg x=+S/2, y góra, z do widza)
def U(p0, c0, p1=None, c1=None, fov=(55,), czas=1.6, **kw):
    d = dict(p0=p0, c0=c0, fov=list(fov), czas=czas)
    if p1:
        d["p1"] = p1
    if c1:
        d["c1"] = c1
    d.update(kw)
    return d


def P(x, y, z):
    """Współrzędna = [S, hG, hW, stała]; liczba = sama stała."""
    def r(v):
        return [0, 0, 0, v] if isinstance(v, (int, float)) else list(v)
    return [r(x), r(y), r(z)]


L, R_ = [-0.5, 0, 0], [0.5, 0, 0]


def K(dx=0.0):
    return [-0.5, 0, 0, dx]


def W(dx=0.0):
    return [0.5, 0, 0, dx]


def G(a, c=0.0):
    return [0, a, 0, c]


def H(a, c=0.0):
    return [0, 0, a, c]
