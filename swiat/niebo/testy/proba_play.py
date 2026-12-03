#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w trybie PLAY chmur w ruchu (Workspace/NieboRuch, Lighting.NieboKreskowka) — sama wraca do trybu Edit.

    python -B swiat/niebo/testy/proba_play.py <folder wyjściowy poza repozytorium> [--studio <id>] [--film 12]

Play przez tools/studio_mcp.py (SesjaPlay), więc ze znacznikiem próby: prawdziwy zapis postępu nie jest czytany
ani zmieniany. Zmienia tylko stan sesji Play (kamera klienta, ukryte okna Robloxa na czas nagrania) — znika po Stop.

LISTA KONTROLNA:
  N1 klient gotowy: NieboRuch z KlientNiebaGotowy, Lighting.NieboKreskowka ma ściany z rejestru (ten sam numer co
     obrazy.json według przypisania ROBLOX)
  N2 ruch: SkyboxOrientation.Y rośnie o prędkość × czas (±35%), X = Z = 0; haczyk „stan” liczy klatki
  N3 to samo niebo u wszystkich: kąt ≈ (czas serwera × prędkość) mod 360 (±3°)
  N4 nic przed kamerą: w NieboRuch nie ma części ani ekranów (tylko skrypt, folder i haczyk)
  N5 w krainie (las-pas, uchwyt PrzeniesDoLasu) niebo dalej się obraca, to samo Sky
  N6 konsola bez błędów i ostrzeżeń z KlientNieba / NieboRuch
Zrzuty (dwa kadry tego samego ujęcia co ok. 8 s) i film (--film s, video_capture) idą do folderu wyjściowego.
"""
import argparse
import json
import os
import shutil
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2", "testy"))
from sesja_play import SesjaPlay, log  # noqa: E402
sys.path.insert(0, PAKIET)
import zbuduj as ZB  # noqa: E402

WYNIKI = []


def punkt(kod, ok, opis):
    WYNIKI.append((kod, ok, opis))
    log("%s %s — %s" % (kod, "OK" if ok else "BŁĄD", opis))


STAN = r'''
local HS = game:GetService("HttpService")
local k = workspace:FindFirstChild("NieboRuch")
local n = game:GetService("Lighting"):FindFirstChild("NieboKreskowka")
local t = { kontener = k ~= nil, gotowy = k and k:GetAttribute("KlientNiebaGotowy") or false,
	predkosc = k and k:GetAttribute("StopniNaSekunde"), czas = workspace:GetServerTimeNow(), zegar = os.clock() }
if n then
	local o = n.SkyboxOrientation
	t.orientacja = { o.X, o.Y, o.Z }
	t.sciany = { SkyboxFt = n.SkyboxFt, SkyboxBk = n.SkyboxBk, SkyboxLf = n.SkyboxLf, SkyboxRt = n.SkyboxRt,
		SkyboxUp = n.SkyboxUp, SkyboxDn = n.SkyboxDn }
	local okId, id = pcall(function() return n:GetDebugId() end)
	t.idNieba = if okId then id else n:GetFullName()
end
if k then
	local klasy = {}
	for _, d in k:GetDescendants() do
		klasy[d.ClassName] = (klasy[d.ClassName] or 0) + 1
	end
	t.klasy = klasy
	local s = k:FindFirstChild("Sygnaly") and k.Sygnaly:FindFirstChild("SterowanieKlienta")
	if s then t.haczyk = s:Invoke("stan") end
end
local hrp = game:GetService("Players").LocalPlayer.Character
hrp = hrp and hrp:FindFirstChild("HumanoidRootPart")
t.poz = hrp and { hrp.Position.X, hrp.Position.Y, hrp.Position.Z } or nil
return HS:JSONEncode(t)
'''

KAMERA = r'''
local kam = workspace.CurrentCamera
local hrp = game:GetService("Players").LocalPlayer.Character
hrp = hrp and hrp:FindFirstChild("HumanoidRootPart")
if not hrp then return "brak postaci" end
local oko = hrp.Position + Vector3.new(0, __WYS__, 0)
local az = math.rad(__AZ__)
local kier = Vector3.new(math.sin(az) * math.cos(math.rad(__POCH__)), math.sin(math.rad(__POCH__)), -math.cos(az) * math.cos(math.rad(__POCH__)))
kam.CameraType = Enum.CameraType.Scriptable
kam.FieldOfView = 70
kam.CFrame = CFrame.lookAt(oko, oko + kier)
local SG = game:GetService("StarterGui")
pcall(function() SG:SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
return "ok " .. tostring(kam.CFrame.Position)
'''

KAMERA_POWROT = r'''
local kam = workspace.CurrentCamera
kam.CameraType = Enum.CameraType.Custom
pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, true) end)
return "ok"
'''


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("wyjscie")
    ap.add_argument("--studio", default=None)
    ap.add_argument("--film", type=float, default=0.0, help="sekundy filmu nieba (video_capture), 0 = bez filmu")
    ap.add_argument("--az", type=float, default=200.0, help="kierunek kamery do zrzutów i filmu (stopnie)")
    a = ap.parse_args()
    wyj = os.path.abspath(a.wyjscie)
    if os.path.commonpath([wyj, REPO]) == REPO:
        sys.exit("folder wyjściowy musi być poza repozytorium (logi i zrzuty z sesji Play)")
    os.makedirs(wyj, exist_ok=True)
    nowe, bledy = ZB.sciany_z_rejestru()

    with SesjaPlay(a.studio) as s:
        def stan():
            return json.loads(s.luau(STAN))

        # serwer: tryb nagrania (chowa testowe tablice ze Studio) — tylko w tej sesji Play
        try:
            s.luau('workspace:SetAttribute("NagranieMarketingu", true) return "ok"', "Server")
        except Exception as e:  # noqa: BLE001
            log("tryb nagrania:", e)
        t0 = time.time()
        st = stan()
        while not st.get("gotowy") and time.time() - t0 < 20:
            time.sleep(1)
            st = stan()
        sciany_ok = st.get("sciany") == nowe and not bledy
        punkt("N1", bool(st.get("kontener") and st.get("gotowy") and sciany_ok),
              "kontener %s, gotowy %s, ściany z rejestru %s%s" % (st.get("kontener"), st.get("gotowy"), sciany_ok,
                                                                  "" if sciany_ok else " (%s)" % json.dumps(st.get("sciany"))))
        v = float(st.get("predkosc") or ZB.ATRYBUTY["StopniNaSekunde"])
        a1 = st
        time.sleep(8.0)
        a2 = stan()
        dt = a2["czas"] - a1["czas"]
        dk = ((a2["orientacja"][1] - a1["orientacja"][1]) + 540) % 360 - 180 if a1.get("orientacja") and a2.get("orientacja") else 0
        ok2 = (a2.get("orientacja") and abs(a2["orientacja"][0]) < 1e-6 and abs(a2["orientacja"][2]) < 1e-6
               and abs(dk - v * dt) <= 0.35 * v * dt and (a2.get("haczyk") or {}).get("klatki", 0) > (a1.get("haczyk") or {}).get("klatki", 0))
        punkt("N2", bool(ok2), "kąt %.2f° → %.2f° w %.1f s (oczekiwane +%.2f°), klatki %s → %s, X/Z = %s/%s"
              % (a1["orientacja"][1], a2["orientacja"][1], dt, v * dt, (a1.get("haczyk") or {}).get("klatki"),
                 (a2.get("haczyk") or {}).get("klatki"), a2["orientacja"][0], a2["orientacja"][2]))
        oczek = (a2["czas"] * v) % 360
        odch = ((a2["orientacja"][1] - oczek) + 540) % 360 - 180
        punkt("N3", abs(odch) <= 3.0, "kąt %.2f°, z czasu serwera %.2f° (odchylenie %.2f°)" % (a2["orientacja"][1], oczek, odch))
        klasy = a2.get("klasy") or {}
        dozwolone = {"Script", "Folder", "BindableFunction"}
        punkt("N4", set(klasy) <= dozwolone, "zawartość NieboRuch: %s (bez części i ekranów)" % json.dumps(klasy))

        # zrzuty: to samo ujęcie co ok. 8 s (miasteczko)
        kam = KAMERA.replace("__WYS__", "5").replace("__AZ__", str(a.az)).replace("__POCH__", "14")
        log("kamera:", s.luau(kam))
        time.sleep(1.0)
        for i in (1, 2):
            try:
                s.zrzut().save(os.path.join(wyj, "niebo_miasteczko_%d.png" % i))
            except Exception as e:  # noqa: BLE001
                log("zrzut:", e)
            if i == 1:
                time.sleep(8.0)
        if a.film > 0:
            r = s.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            if r["is_error"]:
                log("film start:", r["text"][:200])
            else:
                time.sleep(a.film)
                r = s.call("video_capture", {"is_start": False, "datamodel_type": "Client"}, timeout=300)
                try:
                    w = json.loads(r["text"])
                    cel = os.path.join(wyj, "niebo_ruch.mp4")
                    shutil.copyfile(w["artifacts"]["video"], cel)
                    log("film:", cel, os.path.getsize(cel), "B")
                except (ValueError, KeyError, OSError) as e:
                    log("film stop:", e, r["text"][:200])
        log("kamera:", s.luau(KAMERA_POWROT))

        # N5: kraina (las-pas)
        try:
            w = s.luau('local p = game:GetService("Players"):GetPlayers()[1] '
                       'local f = workspace:FindFirstChild("LasPasGra") and workspace.LasPasGra:FindFirstChild("Sygnaly") '
                       'and workspace.LasPasGra.Sygnaly:FindFirstChild("PrzeniesDoLasu") '
                       'if not f then return "brak uchwytu" end '
                       'local w = f:Invoke(p, { punkt = "las", przelotPo = 0 }) '
                       'return tostring(w and w.ok) .. " " .. tostring(w and (w.powod or w.punkt))', "Server")
            log("las:", w)
            time.sleep(4.0)
            b1 = stan()
            time.sleep(4.0)
            b2 = stan()
            dkb = ((b2["orientacja"][1] - b1["orientacja"][1]) + 540) % 360 - 180
            dtb = b2["czas"] - b1["czas"]
            ok5 = (w.startswith("true") and b2.get("idNieba") == a2.get("idNieba") and abs(dkb - v * dtb) <= 0.35 * v * dtb)
            punkt("N5", bool(ok5), "las-pas: %s, postać %s, kąt +%.2f° w %.1f s, to samo Sky %s"
                  % (w, [round(x) for x in (b2.get("poz") or [0, 0, 0])], dkb, dtb, b2.get("idNieba") == a2.get("idNieba")))
            kam = KAMERA.replace("__WYS__", "5").replace("__AZ__", str(a.az)).replace("__POCH__", "14")
            s.luau(kam)
            time.sleep(1.0)
            s.zrzut().save(os.path.join(wyj, "niebo_las.png"))
            s.luau(KAMERA_POWROT)
        except Exception as e:  # noqa: BLE001
            punkt("N5", False, "las-pas: %s" % e)

        kons = s.konsola()
        with open(os.path.join(wyj, "konsola.log"), "w", encoding="utf-8") as f:
            f.write(kons)
        zle = [w for w in kons.splitlines() if ("KlientNieba" in w or "NieboRuch" in w)
               and any(x in w.lower() for x in ("error", "warn", "błąd", "stack"))]
        bledy_ogolne = [w for w in kons.splitlines() if "error" in w.lower() or "stack begin" in w.lower()]
        punkt("N6", not zle, "konsola: %d wierszy z KlientNieba/NieboRuch z błędem; wszystkich wierszy z „error”: %d"
              % (len(zle), len(bledy_ogolne)))
        for w in bledy_ogolne[:12]:
            log("  konsola:", w[:220])

    zle = [k for k, ok, _ in WYNIKI if not ok]
    with open(os.path.join(wyj, "wynik.json"), "w", encoding="utf-8") as f:
        json.dump([{"punkt": k, "ok": ok, "opis": o} for k, ok, o in WYNIKI], f, ensure_ascii=False, indent=1)
    log("WYNIK: %d/%d OK%s" % (len(WYNIKI) - len(zle), len(WYNIKI), (" — błędy: " + ", ".join(zle)) if zle else ""))
    return 1 if zle else 0


if __name__ == "__main__":
    sys.exit(main())
