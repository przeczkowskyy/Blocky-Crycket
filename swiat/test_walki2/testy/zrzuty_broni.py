#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zrzuty do raportu: ruch ataku według broni (D-222, 2.12.2026) — tryb Play, sam wraca do Edit → klatki/bronie_*.jpg.

    python -B swiat/test_walki2/testy/zrzuty_broni.py [--tylko miecz,luk]

Walka w Lesie z Leśnym Slime'em (jak testy/proba_broni_play.py: haczyki LasPasGra, znacznik próby — prawdziwy zapis
nietknięty), gracz z bronią od kowala (haczyk kowala „daj” + atrybut StrojProba_<klasa>, po zrzutach wraca poprzednia
wartość). Scena walki wstrzymana haczykiem „wstrzymaj”, przewijana do pierwszego zwykłego ciosu gracza: broń wręcz —
tuż przed trafieniem, broń strzelana — pocisk w locie. Zrzuty tylko wtedy, gdy widok rysuje.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
KATALOG = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(KATALOG))
sys.path.insert(0, TU)
from sesja_play import SesjaPlay, log  # noqa: E402
from zrzuty_raportu import kadr169  # noqa: E402
import proba_kotow_play as PK  # noqa: E402

WYJ = os.path.join(KATALOG, "klatki")
# nazwa, klasa, broń od kowala (None = startowa), ile sekund przed trafieniem
PLAN = (("mlot", "wojownik", None, 0.06), ("miecz", "wojownik", "kot_rycerz_giermek_miecz", 0.06),
        ("proca", "zwiadowca", None, 0.22), ("luk", "zwiadowca", "zwiad_luk_z_wieszaka", 0.25))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--tylko", default="")
    a = ap.parse_args()
    tylko = {x for x in a.tylko.split(",") if x}
    KP, J, G = PK.KP, PK.J, PK.GRACZ
    wynik = {}
    with SesjaPlay() as s:
        js = lambda kod, dm="Client", t=120: json.loads(s.luau(kod, dm, timeout=t))  # noqa: E731
        fps = float(s.luau('local n = 0 local c = game:GetService("RunService").RenderStepped:Connect(function() n += 1 end) '
                           'task.wait(1) c:Disconnect() return tostring(n)'))
        if fps < 5:
            log("widok nie rysuje (%s kl./s) — bez zrzutów" % fps)
            return 2
        stare = js(G + 'return game:GetService("HttpService"):JSONEncode({ w = g:GetAttribute("StrojProba_wojownik"), '
                   'z = g:GetAttribute("StrojProba_zwiadowca"), r = g:GetAttribute("Race") })', "Server")
        s.luau(KP + 'k:SetAttribute("TestBohater", true) k:SetAttribute("TestBezSesji", true) return "ok"', "Server")
        js(KP + 'local t0 = os.clock() while os.clock() - t0 < 40 and not k:GetAttribute("SerwerGotowy") do task.wait(0.5) end '
           'return H:JSONEncode({ ok = true })', "Server", 60)
        s.luau(G + 'g:SetAttribute("Race", "Human") return "ok"', "Server")
        try:
            for nazwa, klasa, bron, przed in PLAN:
                if tylko and nazwa not in tylko:
                    continue
                s.luau(KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("bohater", "%s", "auto"))' % klasa)
                time.sleep(1.5)
                if bron:
                    s.luau(G + 'workspace.KowalProba.Sygnaly.SterowanieSerwera:Invoke("daj", g, "%s") return "ok"' % bron, "Server")
                s.luau(G + 'g:SetAttribute("StrojProba_%s", %s) return "ok"' % (klasa, '"%s"' % bron if bron else "nil"), "Server")
                time.sleep(0.5)
                start = False
                for _ in range(4):
                    cel = js(KP + J + 'for _, c in k.Stan:GetChildren() do if c:GetAttribute("Gatunek") == "lesny_slime" '
                             'and c:GetAttribute("Stan") ~= "zajety" then return H:JSONEncode({ id = c.Name, p = J(c:GetAttribute("Pozycja")) }) end end '
                             'return H:JSONEncode({})', "Server")
                    if not cel:
                        time.sleep(3)
                        continue
                    p = cel["p"]
                    s.luau(G + 'local hrp = g.Character.HumanoidRootPart local p = Vector3.new(%f, %f, %f) '
                           'hrp.Parent:PivotTo(CFrame.lookAt(p, p + Vector3.new(1, 0, 0))) hrp.AssemblyLinearVelocity = Vector3.zero '
                           'return "ok"' % (p[0] - 4, p[1] + 3.2, p[2]), "Server")
                    time.sleep(0.8)
                    s.luau(KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s"))' % cel["id"])
                    for _ in range(20):
                        st = json.loads(s.steruj('"stan"'))
                        if st.get("faza") == "odtwarzanie":
                            start = True
                            break
                        time.sleep(0.3)
                    if start:
                        break
                if not start:
                    log(nazwa, "walka nie ruszyła")
                    continue
                s.steruj('"wstrzymaj", true')
                st = json.loads(s.steruj('"stan"'))
                tau, traf = st.get("tau") or 0.0, None
                for _ in range(200):           # krokami po 0,2 s do pierwszego zwykłego ciosu gracza
                    st = json.loads(s.steruj('"przewinDo", %f' % tau))
                    if st.get("kto") == "gracz" and st.get("typ") in ("cios", "krytyk") and not st.get("umiejetnosc") \
                            and st.get("trafienie"):
                        traf = st["trafienie"]
                        break
                    tau += 0.2
                if traf is None:
                    log(nazwa, "brak zwykłego ciosu gracza")
                    s.steruj('"wstrzymaj", false')
                    continue
                s.steruj('"przewinDo", %f' % (traf - przed))
                time.sleep(0.6)
                im, o = s.zrzut_odtwarzacza()
                plik = os.path.join(WYJ, "bronie_%s.jpg" % nazwa)
                kadr169(im).save(plik, "JPEG", quality=88)
                info = json.loads(s.luau('local H = game:GetService("HttpService") for _, d in workspace:GetDescendants() do '
                                         'if d:IsA("Model") and d.Name == "%s_lokalny" and d:GetAttribute("Lokalny") then '
                                         'return H:JSONEncode({ rodzaj = d:GetAttribute("RodzajBroni"), bron = d:GetAttribute("BronKowala"), '
                                         'klipy = d:GetAttribute("ZagraneKlipy") }) end end return "{}"' % klasa))
                wynik[nazwa] = {"plik": os.path.relpath(plik, REPO).replace(os.sep, "/"), "info": info,
                                "ujecie": o.get("ujecie"), "trafienie": traf}
                log("zrzut:", nazwa, klasa, bron, info, o.get("ujecie"))
                s.steruj('"wstrzymaj", false')
                s.steruj('"zamknij"')
                time.sleep(3)
        finally:
            def lua(v):
                return '"%s"' % v if isinstance(v, str) else "nil"
            try:
                s.luau(G + 'g:SetAttribute("StrojProba_wojownik", %s) g:SetAttribute("StrojProba_zwiadowca", %s) '
                       'g:SetAttribute("Race", %s) return "ok"' % (lua(stare.get("w")), lua(stare.get("z")), lua(stare.get("r"))),
                       "Server")
                s.luau(KP + 'k:SetAttribute("TestBezSesji", nil) return "ok"', "Server")
            except Exception:  # noqa: BLE001
                pass
    with open(os.path.join(WYJ, "bronie_zrzuty.json"), "w", encoding="utf-8") as f:
        json.dump(wynik, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
