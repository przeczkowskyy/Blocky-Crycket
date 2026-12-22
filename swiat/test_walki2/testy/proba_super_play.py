#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba Play super-umiejętności ścieżek (D-325) w PRAWDZIWEJ walce krainy, na silniku wdrożonym w Studio. Ok. 4 min.

    python -B swiat/test_walki2/testy/proba_super_play.py [--studio <id>]

Świeży gracz w pamięci (znacznik próby, zapis nietknięty) staje kolejno każdą klasą i bije w Lesie po dwa potwory: z czwartą
umiejętnością i super-umiejętnością pierwszej ścieżki, potem drugiej (razem 12 nowych). Sprawdza: czwarta umiejętność pada, super pada dokładnie raz, dopiero gdy wróg ma mniej niż połowę życia,
odtwarzacz nie ma braków ani błędów, walka dochodzi do końca, konsola jest czysta. Kod 0 = wszystko dobrze.
"""
import argparse
import os
import re
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "tools", "studio"))
import film_walk_krain as F  # noqa: E402

KONT = "LasPasGra"
KLASY = {"wojownik": ("Warrior", (("dzikie_pazury", "ostrze_niebios", "SKY BLADE"), ("cios_tarcza", "mlot_swiatla", "SUN HAMMER"))),
         "zwiadowca": ("Scout", (("krok_cienia", "taniec_cieni", "SHADOW DANCE"), ("sidla", "ulewa_strzal", "ARROW STORM"))),
         "mag": ("Mage", (("klatwa", "czarna_dziura", "BLACK HOLE"), ("lancuch_blyskawic", "spadajaca_gwiazda", "FALLING STAR")))}
# słuchacz u gracza: ciosy gracza z dziennika (umiejętność i życie wroga na początku zdarzenia) — co klatkę, raz na zdarzenie
SLUCHACZ = """workspace:SetAttribute("ProbaSuper", "") workspace:SetAttribute("ProbaSuperMaks", 0)
local S, ost = workspace.TestWalki2.Sygnaly.Sterowanie, 0
game:GetService("RunService").Heartbeat:Connect(function()
	local ok, st = pcall(function() return S:Invoke("stan") end)
	if not ok or st.faza ~= "odtwarzanie" or not st.biezace then ost = 0 return end
	if (st.paskiWrog or 0) > workspace:GetAttribute("ProbaSuperMaks") then workspace:SetAttribute("ProbaSuperMaks", st.paskiWrog) end
	if st.biezace == ost then return end
	ost = st.biezace
	if st.kto == "gracz" and st.umiejetnosc then
		workspace:SetAttribute("ProbaSuper", workspace:GetAttribute("ProbaSuper") .. st.umiejetnosc .. "@" .. tostring(st.paskiWrog) .. " ")
	end
end)
return "ok" """
WYNIKI = []


def punkt(nazwa, dobrze, opis):
    WYNIKI.append(bool(dobrze))
    F.log("%s %s: %s" % ("OK  " if dobrze else "ŹLE ", nazwa, opis))


def walka(f, klasa, czwarta, um, nazwa, strefa, proba=1):
    f.luau('workspace:SetAttribute("ProbaSuper", "") workspace:SetAttribute("ProbaSuperMaks", 0) return "ok"')
    cel = f.czekaj(lambda: (lambda x: x if x.get("id") else None)(
        f.js((F.KOD["potwor_w_strefie"] % strefa).replace("PustyniaPasGra", KONT), "Server")), 40, 1.0) or {}
    p = f.js((F.KOD["pozycja_potwora"] % cel.get("id")).replace("PustyniaPasGra", KONT), "Server")
    f.luau(F.KOD["przestaw"] % (p[0] - 6, p[1] + 3.2, p[2], 1.0), "Server")
    time.sleep(1.5)
    f.luau('game:GetService("Players"):GetPlayers()[1]:SetAttribute("SkillLoadoutSilnik", \'["%s","%s"]\') return "ok"' % (czwarta, um), "Server")
    f.luau((F.KOD["walcz"] % cel["id"]).replace("PustyniaPasGra", KONT))
    ruszyla = f.czekaj(lambda: f.odtw('"stan"').get("faza") == "odtwarzanie", 15, 0.25)
    punkt("%s: walka rusza" % nazwa, ruszyla, "%s, strefa %s" % (klasa, strefa))
    koniec = f.czekaj(lambda: f.odtw('"stan"').get("faza") != "odtwarzanie", 120, 0.5)
    ciosy = [c.split("@") for c in f.luau('return workspace:GetAttribute("ProbaSuper")').split()]
    maks = float(f.luau('return tostring(workspace:GetAttribute("ProbaSuperMaks"))') or 0)
    super_ = [(float(hp) if hp != "nil" else -1) for u, hp in ciosy if u == um]
    prog = [float(hp) for u, hp in ciosy if hp != "nil" and float(hp) <= maks * 0.5]
    # walka może się skończyć, zanim gracz ma ruch przy wrogu poniżej połowy życia — wtedy super nie ma kiedy paść
    if not prog and proba < 4:
        F.log("%s: bez okazji (ostatni cios padł przy wrogu powyżej połowy życia) — jeszcze raz" % nazwa)
        WYNIKI.pop()
        f.odtw('"zamknij"')
        time.sleep(3.0)
        return walka(f, klasa, czwarta, um, nazwa, strefa, proba + 1)
    if not prog:
        punkt("%s: brak okazji" % nazwa, False, "wróg nie zszedł poniżej połowy przed ostatnim ciosem: %s z %s" % (ciosy, maks))
    else:
        punkt("%s: raz i pod połową życia" % nazwa, len(super_) == 1 and 0 <= super_[0] <= maks * 0.5, "ciosy %s, życie wroga %s" % (ciosy, maks))
    punkt("%s: czwarta umiejętność" % nazwa, any(u == czwarta for u, _ in ciosy), czwarta)
    time.sleep(1.0)
    a = f.js('local t = {} for _, k in { "OstatniWynik", "OstatnieBrakiChoreografii", "OstatnieBledyObslugi", "OstatniaNiezgodnoscPaskow", '
             '"OstatniaNiezgodnoscMany", "OstatnieNieznaneZdarzenia", "OstatnieOstrzezeniaDziennika" } do for _, n in { "TestWalki2", "%s" } do local v = workspace[n]:GetAttribute(k) if v ~= nil then t[k] = v end end end '
             'return H:JSONEncode(t)' % KONT)
    punkt("%s: odtwarzacz" % nazwa, koniec and a.get("OstatniWynik") and all(not v for k, v in a.items() if k != "OstatniWynik" and v not in (0, "0/0")), a)
    f.odtw('"zamknij"')
    time.sleep(3.0)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--studio", default=None)
    ap.add_argument("--strefa", default="s1")
    ap.add_argument("--klasa", choices=list(KLASY))
    a = ap.parse_args()
    with F.Film(os.path.join(os.environ.get("TEMP", "."), "proba_super"), "super", a.studio, wierzch=False) as f:
        f.bez_poradnika()
        f.luau(F.KOD["cutscenki_oznacz"], "Server")
        f.czekaj(lambda: f.js(F.KOD["kont_atr"] % (KONT, '"SerwerPasaGotowy"'), "Server").get("SerwerPasaGotowy"), 60, 1.0)
        f.luau('workspace.%s:SetAttribute("TestBezSesji", true) return "ok"' % KONT, "Server")
        f.luau(SLUCHACZ)
        for klasa, (nazwa_gry, sciezki) in KLASY.items():
            if a.klasa and klasa != a.klasa:
                continue
            f.luau('game:GetService("Players"):GetPlayers()[1]:SetAttribute("Class", "%s") return "ok"' % nazwa_gry, "Server")
            time.sleep(2.0)
            for czwarta, um, nazwa in sciezki:
                walka(f, klasa, czwarta, um, nazwa, a.strefa)
        zle = [w for w in f.call("get_console_output")["text"].splitlines()
               if re.search(r"TestWalki2|LasPasGra|ScenkiWalki|ScenkiDrzewka|Efekty3D|Silnik|OdtwarzaczWalki2", w) and re.search(r"rror|attempt to|Zdarzenie|Efekt:", w)]
        punkt("konsola", not zle, [f.maska(z)[:200] for z in zle[:5]] or "bez błędów walki")
    F.log("%d/%d" % (sum(WYNIKI), len(WYNIKI)))
    return 0 if WYNIKI and all(WYNIKI) else 1


if __name__ == "__main__":
    sys.exit(main())
