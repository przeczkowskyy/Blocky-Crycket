#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba Play progu poziomu przed Strażnikami (D-321, pytanie 253 wariant a). Bez zrzutów, okna Studio nie wysuwa.

    python -B swiat/las_potwory/testy/proba_progu.py [--studio <id>]

W każdej krainie, świeżym graczem w pamięci (znacznik próby, prawdziwy zapis nietknięty):
  a) poniżej progu: podpowiedź „Reach LV N”, klient nie zaczyna walki i pokazuje napis z liczbami, a serwer zapytany
     wprost (z pominięciem klienta) odmawia „poziom_straznika”;
  b) od progu: podpowiedź „Fight”, serwer przyjmuje walkę.
Na końcu: kto już pokonał Strażnika (atrybut), walczy z nim także poniżej progu. Kod 0 = wszystko dobrze.
"""
import argparse
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "tools", "studio"))
import film_walk_krain as F  # noqa: E402

PROGI = [("LasPasGra", 7, 5, "Lasu"), ("BagnoPasGra", 20, 17, "Bagna"), ("DzunglaPasGra", 40, 37, "Dzungli"), ("PustyniaPasGra", 55, 51, "Pustyni"), ("GoryPasGra", 75, 71, "Gor")]
PODP = ('local t = {} for _, d in workspace:GetDescendants() do if d:IsA("ProximityPrompt") and d.Name == "PodpowiedzLasu" and d.Enabled then '
        'table.insert(t, d.ActionText .. "|" .. d.ObjectText) end end return table.concat(t, ";")')
KLIENT = ('local k = workspace.%s local r = k.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s") task.wait(0.4) local n = {} '
          'for _, g in game:GetService("Players").LocalPlayer.PlayerGui:GetDescendants() do if g:IsA("TextLabel") and string.find(g.Text, "Reach level", 1, true) '
          'then table.insert(n, g.Text) end end return H:JSONEncode({ wynik = tostring(r), napis = n[1] or "" })')
SERWER = ('local k = workspace.%s local st = k.Sygnaly.SterowanieKlienta:Invoke("stan") '
          'local o = k.Zdalne.RozpocznijWalke2:InvokeServer({ klasa = st.bohater.klasa, przeciwnik = "%s", poziom = st.bohater.poziom }) '
          'return H:JSONEncode({ ok = type(o) == "table" and o.ok ~= false, powod = type(o) == "table" and o.powod or nil })')
WYNIKI = []


def punkt(nazwa, dobrze, opis):
    WYNIKI.append(bool(dobrze))
    F.log("%s %s: %s" % ("OK  " if dobrze else "ŹLE ", nazwa, opis))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    with F.Film(os.path.join(os.environ.get("TEMP", "."), "proba_progu"), "prog", a.studio, wierzch=False) as f:
        f.bez_poradnika()
        f.luau(F.KOD["cutscenki_oznacz"], "Server")
        for kont, prog, nisko, kraina in PROGI:
            f.czekaj(lambda: f.js(F.KOD["kont_atr"] % (kont, '"SerwerPasaGotowy"'), "Server").get("SerwerPasaGotowy"), 60, 1.0)
            lv = int(float(f.luau(F.POZIOM % nisko, "Server")))
            c = f.czekaj(lambda: (lambda x: x if x.get("id") else None)(
                f.js((F.KOD["potwor_w_strefie"] % "straznik").replace("PustyniaPasGra", kont), "Server")), 30, 1.0)
            if not c:
                punkt(kraina, False, "nie ma Strażnika")
                continue
            p = c["p"]
            if kont != "LasPasGra":                        # zapora bramy cofa gracza bez pokonanego poprzedniego Strażnika
                f.luau(F.KOD["gracz_ustaw"] % ("PokonalStraznika" + PROGI[[x[0] for x in PROGI].index(kont) - 1][3], "true"), "Server")
            for _ in range(2):                             # drugi raz, gdy kraina już się wczyta pod nogami
                f.luau(F.KOD["przestaw"] % (p[0] - 8, p[1] + 3.5, p[2], 1.0), "Server")
                F.time.sleep(1.5)
            nap = f.czekaj(lambda: (lambda x: x if "Reach LV" in x else None)(f.luau(PODP)), 12, 0.4) or f.luau(PODP)
            punkt(kraina + " a1 podpowiedź", lv < prog and "Reach LV %d|" % prog in nap, "poziom %d, próg %d: %s" % (lv, prog, nap))
            k = f.js(KLIENT % (kont, c["id"]))
            punkt(kraina + " a2 klient", k.get("wynik") == "false" and "level %d" % prog in k.get("napis", ""), k)
            s = f.js(SERWER % (kont, c["id"]))
            punkt(kraina + " a3 serwer", s.get("powod") == "poziom_straznika", s)
            if kraina == "Pustyni":
                # znacznik włączamy z miasteczka: włączony przy arenie uruchamia po 2,5 s scenę otwarcia bramy
                # (swiat/bramy_krain), która zabiera postać do bramy w środku dalszych punktów (25.12.2026)
                f.luau(F.KOD["przestaw"] % (990, 3.5, -697, 1.0), "Server")
                F.time.sleep(1.0)
                f.luau(F.KOD["gracz_ustaw"] % ("PokonalStraznikaPustyni", "true"), "Server")
                F.time.sleep(0.5)
                f.luau(F.KOD["przestaw"] % (p[0] - 8, p[1] + 3.5, p[2], 1.0), "Server")
                F.time.sleep(1.0)
                nap = f.czekaj(lambda: (lambda x: x if x.startswith("Fight|") else None)(f.luau(PODP)), 8, 0.4) or f.luau(PODP)
                punkt("c pokonany wcześniej", nap.startswith("Fight|"), "poziom %d: %s" % (lv, nap))
                f.luau(F.KOD["gracz_ustaw"] % ("PokonalStraznikaPustyni", "nil"), "Server")
            lv = int(float(f.luau(F.POZIOM % prog, "Server")))
            nap = f.czekaj(lambda: (lambda x: x if x.startswith("Fight|") else None)(f.luau(PODP)), 12, 0.4) or f.luau(PODP)
            punkt(kraina + " b1 podpowiedź", lv >= prog and nap.startswith("Fight|"), "poziom %d: %s" % (lv, nap))
            F.time.sleep(1.2)
            s = f.js(SERWER % (kont, c["id"]))
            punkt(kraina + " b2 serwer", s.get("ok") is True, s)
    F.log("%d/%d" % (sum(WYNIKI), len(WYNIKI)))
    return 0 if WYNIKI and all(WYNIKI) else 1


if __name__ == "__main__":
    sys.exit(main())
