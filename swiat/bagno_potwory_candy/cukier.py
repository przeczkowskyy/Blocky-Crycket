# -*- coding: utf-8 -*-
"""Pomocnicze przeróbki gotowych brył (runda 2, 25.12.2026): większe głowy, oczy i pięści bez ruszania kości,
zaczepów i klipów — skalowane i przesuwane są tylko same części modelu."""


def _czy(c, kosci, nazwy):
    return (kosci is None or c["kosc"] in kosci) and (nazwy is None or c["n"].startswith(tuple(nazwy)))


def powieksz(p, kosci, srodek, k, nazwy=None):
    """Skaluje części kości `kosci` (opcjonalnie tylko o nazwach zaczynających się od `nazwy`) wokół punktu modelu `srodek`."""
    for c in p.czesci:
        if not _czy(c, kosci, nazwy):
            continue
        st = p.kosci[c["kosc"]]["staw"]
        c["p"] = tuple(srodek[i] + k * (st[i] + c["p"][i] - srodek[i]) - st[i] for i in range(3))
        c["s"] = tuple(v * k for v in c["s"])
        if "pkt" in c:
            c["pkt"] = [[v * k for v in q] for q in c["pkt"]]
        if "pr" in c:
            c["pr"] = [v * k for v in c["pr"]]


def przesun(p, kosci, d, nazwy=None):
    for c in p.czesci:
        if _czy(c, kosci, nazwy):
            c["p"] = tuple(c["p"][i] + d[i] for i in range(3))


def usun(p, nazwy, kosci=None):
    p.czesci[:] = [c for c in p.czesci if not _czy(c, kosci, nazwy)]


def oczy_wieksze(p, kosc, k, nazwy=("Oko",), srodek_y=0.0):
    """Powiększa każde oko osobno (lewe i prawe wokół własnego środka); srodek_y = o ile wyżej leży punkt stały."""
    for znak in (1, -1):
        g = []
        for c in p.czesci:
            st = p.kosci[c["kosc"]]["staw"]
            if c["kosc"] == kosc and c["n"].startswith(tuple(nazwy)) and (st[0] + c["p"][0]) * znak > 0:
                g.append((c, tuple(st[i] + c["p"][i] for i in range(3))))
        if not g:
            continue
        s = [sum(q[i] for _, q in g) / len(g) for i in range(3)]
        s[1] += srodek_y
        for c, q in g:
            c["p"] = tuple(c["p"][i] + (k - 1) * (q[i] - s[i]) for i in range(3))
            c["s"] = tuple(v * k for v in c["s"])
            if "pkt" in c:
                c["pkt"] = [[v * k for v in pt] for pt in c["pkt"]]
            if "pr" in c:
                c["pr"] = [v * k for v in c["pr"]]


def oszczedz(p, miekkie=2, kule=None, rury=None, tylko=None, gesto=()):
    """Mniej trójkątów: niższy podział poduszek (i opcjonalnie kul oraz rur)."""
    for c in p.czesci:
        if tylko and not c["n"].startswith(tuple(tylko)):
            continue
        lim = {"miekki": miekkie, "kula": kule, "rura": rury}.get(c["k"])
        if lim and c.get("seg", 0) > lim:
            c["seg"] = lim
        if c["k"] == "rura" and c["n"].startswith(tuple(gesto)):
            c["gest"] = 1
