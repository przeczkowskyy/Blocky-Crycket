#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prawdziwy dotyk na symulowanym telefonie — wspólna część prób proba_dotyku_*.py (Play, świeży gracz bez zapisu).

Narzędzie user_mouse_input na symulowanym telefonie dochodzi do gry jako UserInputType.Touch, tylko przesunięte
w poziomie o wcięcie ekranu (Galaxy A06: 47 px); przesunięcie mierzy pierwsze dotknięcie. Kolejność zdarzeń jest jak na
telefonie: MouseEnter i MouseButton1Down przychodzą PRZED UserInputService.InputBegan, a MouseLeave w chwili puszczenia
palca — dlatego podpowiedzi „po najechaniu” gasną na telefonie od razu, jeśli okno ich nie przypnie (22.12.2026).

    with Telefon(folder, studio_id, "samsung_galaxy_a06") as t:
        t.otworz("Skills"); t.zmierz(x, y); t.dotknij(x, y); t.punkt("opis", warunek); kod = t.kod()
"""
import base64
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from studio_mcp import StudioMCP  # noqa: E402


class Telefon:
    def __init__(self, folder, studio, urzadzenie="samsung_galaxy_a06"):
        self.folder, self.studio, self.urzadzenie = folder, studio, urzadzenie
        self.dx, self.wyniki = 0, []
        os.makedirs(folder, exist_ok=True)

    # --- rozmowa ze Studio
    def call(self, n, d=None):
        return self.s.call(n, dict(d or {}, studio_id=self.studio), timeout=150)

    def lu(self, kod, dm="Client"):
        return (self.call("execute_luau", {"code": kod, "datamodel_type": dm})["text"] or "").strip()

    def zrzut(self, n):
        im = self.call("screen_capture", {"capture_id": n}).get("images") or []
        if im:
            d = im[0]
            b = d if isinstance(d, (bytes, bytearray)) else base64.b64decode(d.get("data") if isinstance(d, dict) else d)
            with open(os.path.join(self.folder, n + ".jpg"), "wb") as f:
                f.write(b)

    def punkt(self, nazwa, ok, opis=""):
        self.wyniki.append(bool(ok))
        print(("OK   " if ok else "BLAD ") + nazwa + (" — " + str(opis) if opis else ""), flush=True)

    def kod(self):
        print("WYNIK: %d/%d" % (sum(self.wyniki), len(self.wyniki)))
        return 0 if self.wyniki and all(self.wyniki) else 1

    # --- dotyk
    def dotknij(self, x, y, ms=120, do=None, czekaj=1.1):
        ak = [{"action": "moveTo", "x": x + self.dx, "y": y}, {"action": "mouseButtonDown", "mouse_button": "left"},
              {"action": "wait", "wait_time_ms": ms}]
        for i in range(1, 6) if do else ():
            ak += [{"action": "moveTo", "x": x + self.dx + (do[0] - x) * i / 5, "y": y + (do[1] - y) * i / 5},
                   {"action": "wait", "wait_time_ms": 60}]
        ak.append({"action": "mouseButtonUp", "mouse_button": "left"})
        self.call("user_mouse_input", {"datamodel_type": "Client", "actions": ak})
        time.sleep(czekaj)

    def dwa_razy(self, x, y):
        """Dwa szybkie stuknięcia. Każda czynność narzędzia trwa ok. 0,1–0,2 s, więc bez czekania między nimi."""
        k = {"action": "mouseButtonClick", "mouse_button": "left"}
        self.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": x + self.dx, "y": y}, k, k]})
        time.sleep(1.6)

    def zmierz(self, x, y):
        self.dotknij(x, y)
        t = self.lu('local t=_G.ProbaDotyk return t and (t[1].." "..t[2].." "..t[3]) or ""').split()
        self.punkt("dotyk dochodzi jako Touch" if self.urzadzenie else "myszka dochodzi", len(t) == 3 and (t[0] == "Touch") == bool(self.urzadzenie), t)
        self.dx = round(x - float(t[1])) if len(t) == 3 else 0

    def otworz(self, przycisk):
        self.lu('game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("%s") return "ok"' % przycisk)
        time.sleep(2)

    # --- start i koniec Play
    def __enter__(self):
        self.mcp = StudioMCP(timeout=180)
        self.s = self.mcp.__enter__()
        try:
            if "Current Studio Mode: Edit" not in self.call("get_studio_state")["text"]:
                raise SystemExit("Studio nie jest w trybie Edit — przerywam")
            if self.urzadzenie:  # None = zwykłe okno komputera i myszka
                self.lu('local s=game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("%s") task.wait(.3) '
                        's:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft) task.wait(.4) return "ok"' % self.urzadzenie, "Edit")
            self.gra = True
            self.call("start_stop_play", {"is_start": True})
            for _ in range(60):
                if "true" in self.lu('local p=game:GetService("Players").LocalPlayer return tostring(p~=nil and p.Character~=nil)'):
                    break
                time.sleep(1)
            time.sleep(6)
            for _ in range(10):  # ekran wyboru klasy i rasy
                self.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
                time.sleep(1.6)
                if "Custom" in self.lu("return workspace.CurrentCamera.CameraType.Name"):
                    break
            self.lu('game:GetService("Players").LocalPlayer.PlayerGui:WaitForChild("HUD",20):SetAttribute("TelefonProba",true) '
                    'game:GetService("UserInputService").InputBegan:Connect(function(i) _G.ProbaDotyk={i.UserInputType.Name,i.Position.X,i.Position.Y} end) return "ok"')
        except BaseException:
            self.__exit__(*sys.exc_info())
            raise
        return self

    def __exit__(self, *a):
        try:
            if getattr(self, "gra", False):
                self.gra = False
                self.call("start_stop_play", {"is_start": False})
                self.lu('game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() return "ok"', "Edit")
        finally:
            self.mcp.__exit__(None, None, None)
        return False
