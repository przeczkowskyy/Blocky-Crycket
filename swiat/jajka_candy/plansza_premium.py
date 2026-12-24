# -*- coding: utf-8 -*-
"""Pety i jajko PREMIUM (Starcandy Egg): budowa, podgląd, eksport i plansza oceny — PROPOZYCJA (Paweł 24.12.2026).
Nic nie wgrywa do Roblox i nie dotyka Studia. Blender w tle, po jednym uruchomieniu naraz.

    python -B swiat/jajka_candy/plansza_premium.py model <id> [--szybko]   # siatki, tekstura i podgląd z 6 stron obok arkusza
    python -B swiat/jajka_candy/plansza_premium.py podglad <id>            # sam podgląd z gotowych siatek
    python -B swiat/jajka_candy/plansza_premium.py klipy <id> [klip,…]     # arkusz klatek klipów (też z boku)
    python -B swiat/jajka_candy/plansza_premium.py kontrola <id>           # rozłączenia, przenikanie, ziemia w klipach (bez Blendera)
    python -B swiat/jajka_candy/plansza_premium.py eksport <id>            # wynik/<id>/: FBX, FBX na klip, GLB, .blend, raport.json
    python -B swiat/jajka_candy/plansza_premium.py jajko [--szybko]        # Starcandy Egg: siatki, tekstury, GLB do modele/, podgląd
    python -B swiat/jajka_candy/plansza_premium.py daleko <id|jajko_premium>  # trzy ujęcia z 20 studów co 1° (mruganie cienkich części)
    python -B swiat/jajka_candy/plansza_premium.py ujecia [id…]            # duże ujęcia do planszy (jedno uruchomienie Blendera na model)
    python -B swiat/jajka_candy/plansza_premium.py plansza [plik]          # jedna plansza jpg: arkusz | 3/4 | bok | tył | z 20 studów

Pliki robocze: folder PREMIUM_TMP (zmienna środowiska) albo systemowy TEMP/modele_premium.
"""
import glob
import importlib
import json
import os
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path[:0] = [TU, REPO]
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

TMP = os.environ.get("PREMIUM_TMP") or os.path.join(tempfile.gettempdir(), "modele_premium")
os.makedirs(TMP, exist_ok=True)
BL = os.path.join(TU, "pety_premium_blender.py")
WYNIK = os.path.join(REPO, "swiat", "postacie", "wynik")
OBRAZY = os.path.join(REPO, "assets", "processed", "SklepPremium")
TUSZ, SZARY, TLO = (46, 26, 62), (110, 100, 130), (240, 247, 255)


def f(px, gruby=True):
    p = r"C:\Windows\Fonts\%s" % ("seguisb.ttf" if gruby else "segoeui.ttf")
    return ImageFont.truetype(p, px)


def wolna_pamiec():
    """Wolna pamięć w GB (Windows)."""
    import ctypes

    class M(ctypes.Structure):
        _fields_ = [("n", ctypes.c_ulong), ("l", ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in "abcdefg"]
    m = M()
    m.n = ctypes.sizeof(M)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.b / 2 ** 30


def blender(skrypt, *arg):
    for i in range(40):                                     # obok pracuje Studio i Blender innej sesji: czekaj na pamięć
        if wolna_pamiec() > 1.6:
            break
        if i == 0:
            print("  czekam na pamięć (%.1f GB wolne)" % wolna_pamiec(), flush=True)
        time.sleep(15)
    exe = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))[-1]
    t = time.time()
    r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "-t", "4", "--python", skrypt, "--"] + list(arg),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    wazne = [x for x in r.stdout.splitlines() if x.startswith(("PREMIUM", "KONTROLA", "POSTAC")) or "Error" in x or "KONTROLA" in x]
    if r.returncode:
        print(r.stdout[-3500:], r.stderr[-3000:])
        raise SystemExit("Blender: błąd %d" % r.returncode)
    print("\n".join(wazne), "| Blender %.0f s" % (time.time() - t), flush=True)
    return r.stdout


def P():
    return importlib.import_module("pety_premium")


def sc(pid, co):
    return os.path.join(TMP, "%s_%s" % (pid, co))


def postac(pid):
    """Postac z kośćmi i klipami; bryły pomocnicze tylko po to, żeby rig i kontrola znały rozmiary kości."""
    from swiat.postacie.biblioteka.postac import Postac
    o = P().PETY[pid]
    p = Postac(pid, o["nazwa"], typ="stwor", skala=1.0, faza=0.03, paleta={})
    s = np.load(sc(pid, "c.npz"))
    pud = {}
    for i in range(int(s["ile"])):
        pud.setdefault(str(s["k%d" % i]), []).append(s["V%d" % i])
    wys = max(v[:, 1].max() for l in pud.values() for v in l)
    obce = set(pud) - {k[0] for k in o["kosci"]}
    if obce:
        raise SystemExit("bryły na nieznanych kościach: %s" % obce)
    for k, r, st in o["kosci"]:
        if k in pud:
            v = np.concatenate(pud[k])
            a, b = v.min(0), v.max(0)
            p.kosc(k, r, staw=st, czesc=tuple(float(x) for x in np.maximum(b - a, 0.05)), srodek=tuple(float(x) for x in (a + b) / 2 - st))
            with p.na(k, od="staw"):
                p.kula(k, tuple(float(x) for x in (a + b) / 2 - st), tuple(float(x) for x in np.maximum(b - a, 0.05)), "FFFFFF")
        else:
            p.kosc(k, r, staw=st, czesc=(0.2, 0.2, 0.2), srodek=(0, 0, 0))
    st = {k[0]: k[2] for k in o["kosci"]}
    p.zaczep("RootAttachment", "Tulow", tuple(-np.array([st["Tulow"][0], st["Tulow"][1], 0.0]) - (0, 0, 0)))
    p.zaczep("GlowaAttachment", o["glowa"], (-st[o["glowa"]][0], float(wys) + 0.25 - st[o["glowa"]][1], 0))
    importlib.import_module("pety_premium_klipy").KLIPY[pid](p)
    na_ziemi(p, o["kosci"], {k: np.concatenate(v) for k, v in pud.items()})
    p.ustaw_poze_renderu("spoczynek", 12)
    return p, float(wys)


def swiat_kosci(kosci, kl, fr):
    """Położenie kości w klatce: {kość: (obrót 3 × 3, punkt stawu)}; przesunięcie w osiach rodzica, jak w bibliotece."""
    import bryly_premium as B
    st = {k: np.array(j, float) for k, _r, j in kosci}
    T = {"Root": (np.eye(3), np.zeros(3))}
    for k, r, _j in kosci:
        R0, t0 = T[r]
        o = (kl.wartosc(k, "obrot", fr) if kl else None) or (0, 0, 0)
        q = (kl.wartosc(k, "przes", fr) if kl else None) or (0, 0, 0)
        T[k] = (R0 @ B.obr(*o), t0 + R0 @ (st[k] - st.get(r, np.zeros(3)) + np.array(q)))
    return T


def na_ziemi(p, kosci, V):
    """Tam, gdzie pochylenie tułowia wciska stopy w ziemię, podnosi tułów dokładnie o tyle (klucze co 2 klatki)."""
    st = {k: np.array(j, float) for k, _r, j in kosci}
    for kl in p.klipy:
        if kl.nazwa == "wyklucie":                          # ten klip startuje w głębi jajka
            continue
        n = kl.dlugosc
        L = np.zeros(n + 1)
        for fr in range(n + 1):
            T = swiat_kosci(kosci, kl, fr)
            L[fr] = max(0.0, -0.012 - min(float(((V[k] - st[k]) @ T[k][0].T[:, 1]).min() + T[k][1][1]) for k in V))
        if L.max() < 0.01:
            continue
        X = np.concatenate([L[-6:-1], L, L[1:6]]) if kl.petla else np.pad(L, 5, mode="edge")      # pętla: ten sam początek i koniec
        X = np.array([X[max(0, i - 2):i + 3].max() for i in range(len(X))])
        M = np.array([X[max(0, i - 1):i + 2].mean() for i in range(len(X))])[5:-5]
        kan = kl.kanaly.get(("Tulow", "przes"), {})
        kl.klucz(0, "Tulow", przes=kl.wartosc("Tulow", "przes", 0) or (0, 0, 0))
        kl.klucz(n, "Tulow", przes=kl.wartosc("Tulow", "przes", n) or (0, 0, 0))
        kan = kl.kanaly[("Tulow", "przes")]
        ks = sorted(kan)

        def wart(fr):
            i = min(max(np.searchsorted(ks, fr, "right") - 1, 0), len(ks) - 2)
            a, b = ks[i], ks[i + 1]
            t = (fr - a) / (b - a)
            t = t if kan[a][3] == "liniowo" else t * t * (3 - 2 * t)
            return [kan[a][j] + (kan[b][j] - kan[a][j]) * t for j in range(3)]
        nowe = {}
        for fr in sorted(set(ks) | {i for i in range(0, n + 1) if i % 2 == 0 and M[i] > 0}):
            v = wart(fr)
            nowe[fr] = (v[0], v[1] + float(M[int(round(fr))]), v[2], kan[fr][3] if fr in kan else "gladko")
        for fr, v in nowe.items():
            kl.klucz(fr, "Tulow", przes=v[:3], wyg=v[3])


def buduj(pid, szybko=False):
    import bryly_premium as B
    t = time.time()
    br = P().PETY[pid]["buduj"]()
    B.siatki_wstepne(br, sc(pid, "a.npz"))
    print("  bryły %.0f s" % (time.time() - t))
    blender(BL, "siatki", sc(pid, "a.npz"), sc(pid, "b.npz"))
    t = time.time()
    B.dokoncz(br, sc(pid, "b.npz"), sc(pid, "kolor.png"), sc(pid, "c.npz"), 1024, 1 if szybko else 2)
    print("  tekstura %.0f s" % (time.time() - t))


def opis(pid, **reszta):
    p, wys = postac(pid)
    bl, uw = p.sprawdz()
    for x in bl + uw:
        print("   ", x)
    d = p.json()
    w = dict(d=d, siatki=sc(pid, "c.npz"), png=sc(pid, "kolor.png"), **reszta)
    pl = sc(pid, "opis.json")
    with open(pl, "w", encoding="utf-8") as fh:
        json.dump(w, fh)
    return pl, d, wys


def kadr(pid):
    s = np.load(sc(pid, "c.npz"))
    V = np.concatenate([s["V%d" % i] for i in range(int(s["ile"]))])
    a, b = V.min(0), V.max(0)
    r = np.linalg.norm(b - a) / 2
    return [float(x) for x in (a + b) / 2], float(r)


def podglad(pid, R=520):
    c, r = kadr(pid)
    az = P().PETY[pid].get("az_obrazu", 35)
    W = [("3/4", az, 10), ("przód", 0, 8), ("bok", 90, 8), ("tył", 180, 12), ("z góry za graczem", 205, 32), ("3/4 druga strona", -az, 10)]
    wid = [dict(az=a, wzn=e, cel=c, odl=r * 4.5, ogn=104, rozm=[R, R], plik=sc(pid, "w%d.jpg" % i)) for i, (_n, a, e) in enumerate(W)]
    pl, _d, wys = opis(pid, widoki=wid)
    blender(BL, "model", pl)
    S = Image.new("RGB", (R * 4, R * 2), TLO)
    d = ImageDraw.Draw(S)
    im = Image.open(os.path.join(OBRAZY, P().PETY[pid]["obraz"] + ".png")).convert("RGBA").resize((R, R), Image.LANCZOS)
    S.paste(im, (0, 0), im)
    miejsca = [(1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1)]
    for i, (n, _a, _e) in enumerate(W):
        x, y = miejsca[i][0] * R, miejsca[i][1] * R
        S.paste(Image.open(sc(pid, "w%d.jpg" % i)), (x, y))
        d.text((x + 8, y + 4), n, font=f(18), fill=TUSZ)
    t = Image.open(sc(pid, "kolor.png")).resize((R, R), Image.LANCZOS)
    S.paste(t, (3 * R, R))
    d.text((8, 4), "arkusz · model %.2f studa" % wys, font=f(18), fill=TUSZ)
    S.save(sc(pid, "podglad.jpg"), quality=90)
    print(sc(pid, "podglad.jpg"))


# --------------------------------------------------------------------------- klipy: arkusz klatek i kontrola ruchu
def klatki(kl):
    """Klatki do obejrzenia: równo przez klip, a w psocie i popisie częściej (skrajne pozy)."""
    n, ile = kl["dlugosc"], {"psota": 14, "popis": 16, "wyklucie": 8, "radosc": 8}.get(kl["n"], 6)
    return [round(n * i / (ile if kl["petla"] else ile - 1)) for i in range(ile)]


def klipy(pid, wybrane=None, R=250):
    c, r = kadr(pid)
    o = P().PETY[pid]
    pl, d, _w = opis(pid)
    wid, opisy = [], []
    for kl in d["klipy"]:
        if wybrane and kl["n"] not in wybrane:
            continue
        for az, wys in ((o.get("az_obrazu", 30) or 25, 10), (90, 6)):
            rzad = []
            for fr in klatki(kl):
                wid.append(dict(az=az, wzn=wys, cel=[c[0], c[1] + 0.35, c[2]], odl=r * 5.9, ogn=104, rozm=[R, R], klip=kl["n"], klatka=fr, plik=sc(pid, "k%03d.jpg" % len(wid))))
                rzad.append((wid[-1]["plik"], fr))
            opisy.append((kl["n"], az, rzad))
    pl, _d, _w = opis(pid, widoki=wid)
    blender(BL, "model", pl)
    kol = 8
    wiersze = [(n, az, rz[i:i + kol]) for n, az, rz in opisy for i in range(0, len(rz), kol)]
    S = Image.new("RGB", (kol * R, len(wiersze) * R), TLO)
    dr = ImageDraw.Draw(S)
    for y, (n, az, rz) in enumerate(wiersze):
        for x, (plik, fr) in enumerate(rz):
            S.paste(Image.open(plik), (x * R, y * R))
            dr.text((x * R + 6, y * R + 3), "%s %d%s" % (n, fr, " · bok" if az == 90 else ""), font=f(15), fill=TUSZ)
            os.remove(plik)
    S.save(sc(pid, "klipy.jpg"), quality=86)
    print(sc(pid, "klipy.jpg"), S.size)


ODLACZANE = {"Powieki", "PowiekaL", "PowiekaP", "Gwiazda", "Paczek"}       # wolno im odjechać od rodzica (zabieg klipu)


def kontrola(pid, co=2):
    """Bez Blendera: kinematyka klipów na gotowych siatkach. Ziemia, rozłączenia (dziecko odjeżdża od rodzica) i przenikanie
    (o ile głębiej niż w spoczynku kość wchodzi w inną — liczone z pól odległości brył)."""
    import bryly_premium as B
    from scipy.spatial import cKDTree
    p, _w = postac(pid)
    kosci = P().PETY[pid]["kosci"]
    s = np.load(sc(pid, "c.npz"))
    V = {}
    for i in range(int(s["ile"])):
        V.setdefault(str(s["k%d" % i]), []).append(s["V%d" % i])
    st = {k: np.array(j, float) for k, _r, j in kosci}
    rodz = {k: r for k, r, _j in kosci}
    V = {k: np.concatenate(v) - st[k] for k, v in V.items()}
    pola = {}
    for b in P().PETY[pid]["buduj"]():
        if b.V is None:
            lo, hi = b.zakres()
            pola.setdefault(b.kosc, []).append((lo, hi, b.pole))
            if b.para:
                z = np.array([-1.0, 1, 1])
                pola.setdefault(b.kosc[:-1] + "P", []).append((np.array([-hi[0], lo[1], lo[2]]), np.array([-lo[0], hi[1], hi[2]]), lambda Q, g=b.pole, z=z: g(Q * z)))
    drzewa = {k: cKDTree(v) for k, v in V.items()}

    def swiat(kl, fr):
        return swiat_kosci(kosci, kl, fr)

    def odstep(T, k):
        r = rodz[k]
        while r not in V and r != "Root":
            r = rodz[r]
        if r == "Root":
            return None
        Q = (V[k] @ T[k][0].T + T[k][1] - T[r][1]) @ T[r][0]
        return float(drzewa[r].query(Q)[0].min())

    def glebokosc(T, a, b):
        """Najgłębsze wejście wierzchołków kości a w bryły kości b."""
        Q = (V[a] @ T[a][0].T + T[a][1] - T[b][1]) @ T[b][0] + st[b]
        m = 0.0
        for lo, hi, g in pola[b]:
            w = np.all((Q > lo) & (Q < hi), axis=1)
            if w.any():
                m = max(m, float(-g(Q[w]).min()))
        return m
    T0 = swiat(None, 0)
    rodzina = {(k, r) for k, r, _j in kosci} | {(r, k) for k, r, _j in kosci}
    pary = [(a, b) for a in V for b in pola if a != b and not a.startswith("Powiek") and not b.startswith("Powiek")]
    g0, o0 = {q: glebokosc(T0, *q) for q in pary}, {k: odstep(T0, k) for k in V}
    for kl in p.klipy:
        zle = {}
        for fr in range(0, kl.dlugosc + 1, co):
            T = swiat(kl, fr)
            y, kto = min((float((V[k] @ T[k][0].T + T[k][1])[:, 1].min()), k) for k in V)
            if y < -0.045 and kl.nazwa != "wyklucie":
                zle.setdefault("ziemia " + kto, []).append((round(-y, 2), fr))
            for k in V:
                if o0[k] is not None and k not in ODLACZANE:
                    x = odstep(T, k)
                    if x > o0[k] + 0.05:
                        zle.setdefault("odrywa się " + k, []).append((round(x - o0[k], 2), fr))
            for a, b in pary:
                x = glebokosc(T, a, b) - max(g0[(a, b)], 0.02)
                if x > (0.16 if (a, b) in rodzina else 0.07):
                    zle.setdefault("wchodzi %s → %s" % (a, b), []).append((round(x, 2), fr))
        print("%-18s %-10s %s" % (pid, kl.nazwa, "czysto" if not zle else ""))
        for k, l in sorted(zle.items(), key=lambda w: -max(w[1])[0]):
            print("      %-34s do %.2f (kl. %d), klatek %d" % (k, *max(l), len(l)))


def z_daleka(pid):
    """Trzy ujęcia z ok. 20 studów (ekran 1080 p, pole widzenia 70°) co 1° — czy nic nie mruga na cienkich częściach."""
    jaj = pid == "jajko_premium"
    c = [0, 1.66, 0] if jaj else kadr(pid)[0]
    R = 300
    wid = [dict(az=a, wzn=22, cel=c, odl=20 / 1.3, ogn=18 / (R / 1080 * 0.7002), rozm=[R, R], plik=sc(pid, "d%d.png" % i)) for i, a in enumerate((205, 206, 207, 35, 36, 37))]
    if jaj:
        jajko_blender([dict(w, otwarte=False) for w in wid])
    else:
        blender(BL, "model", opis(pid, widoki=wid)[0])
    S = Image.new("RGB", (R * 6, R * 2), TLO)
    for i in range(6):
        im = Image.open(sc(pid, "d%d.png" % i)).convert("RGB")
        S.paste(im.crop((75, 75, 225, 225)).resize((R * 2 // 2, R), Image.NEAREST), (i * R, R))
        S.paste(im, (i * R, 0))
    S.save(sc(pid, "daleko.jpg"), quality=93)
    print(sc(pid, "daleko.jpg"))


# --------------------------------------------------------------------------- eksport i plansza oceny
def eksport(pid):
    import shutil
    wyj = os.path.join(WYNIK, pid)
    os.makedirs(wyj, exist_ok=True)
    png = os.path.join(wyj, pid + "_kolor.png")
    shutil.copyfile(sc(pid, "kolor.png"), png)
    ocz = sc(pid, "oczekiwane.json")
    pl, d, wys = opis(pid, eksport=wyj, oczekiwane=ocz)
    with open(pl, encoding="utf-8") as fh:
        o = json.load(fh)
    o["png"] = png
    with open(pl, "w", encoding="utf-8") as fh:
        json.dump(o, fh)
    blender(BL, "model", pl)
    wyjscie = blender(BL, "kontrola", ocz)
    s = np.load(sc(pid, "c.npz"))
    kosc = {}
    for i in range(int(s["ile"])):
        kosc[str(s["k%d" % i])] = kosc.get(str(s["k%d" % i]), 0) + len(s["F%d" % i])
    x = P().PETY[pid]
    r = {"id": pid, "nazwa": x["nazwa"], "pl": x["pl"], "rzadkosc": W_GRZE[x["rzadkosc"]], "status": "propozycja (Paweł ogląda, nic nie wgrane)", "wysokosc": round(wys, 3),
         "trojkaty": sum(kosc.values()), "trojkaty_na_kosc": kosc, "siatki": len(kosc), "kosci": len(x["kosci"]), "materialy": 1, "tekstura": "%s_kolor.png 1024 × 1024" % pid,
         "klipy": [{"n": k["n"], "klatki": k["dlugosc"], "petla": k["petla"]} for k in d["klipy"]], "ponowny_import": "OK" if "BŁĄD" not in wyjscie else "BŁĄD"}
    with open(os.path.join(wyj, "raport.json"), "w", encoding="utf-8") as fh:
        json.dump(r, fh, ensure_ascii=False, indent=1)
    # komplet do podpięcia w grze: stawy, klipy i miejsce siatki każdej kości (środek względem stawu, rozmiar) w studach
    V = {}
    for i in range(int(s["ile"])):
        V.setdefault(str(s["k%d" % i]), []).append(s["V%d" % i])
    st = {k: np.array(j, float) for k, _r, j in x["kosci"]}
    rig = {"id": pid, "nazwa": x["nazwa"], "rzadkosc": W_GRZE[x["rzadkosc"]], "wysokosc": round(wys, 3), "tekstura": pid + "_kolor.png",
           "kosci": [{"n": k, "rodzic": ro, "staw": list(j)} for k, ro, j in x["kosci"]],
           "siatki": {k: {"obiekt": k + "_Geo", "srodek": [round(float(q), 4) for q in (np.concatenate(v).min(0) + np.concatenate(v).max(0)) / 2 - st[k]],
                          "rozmiar": [round(float(q), 4) for q in np.concatenate(v).max(0) - np.concatenate(v).min(0)]} for k, v in V.items()}, "klipy": d["klipy"]}
    with open(os.path.join(wyj, pid + "_rig.json"), "w", encoding="utf-8") as fh:
        json.dump(rig, fh, ensure_ascii=False)
    print(pid, r["trojkaty"], "trójkątów,", r["siatki"], "siatek,", r["wysokosc"], "studa,", r["ponowny_import"])


# --------------------------------------------------------------------------- jajko
def jajko_blender(wid, **reszta):
    """Ujęcia (i ewentualnie eksport GLB) z gotowych siatek i tekstur jajka."""
    pl = sc("jajko_premium", "opis.json")
    with open(pl, "w", encoding="utf-8") as fh:
        json.dump(dict(siatki=sc("jajko_premium", "d.npz"), png=os.path.join(TU, "tekstury", "premium_kolor.png"), blask=os.path.join(TU, "tekstury", "premium_blask.png"),
                       widoki=wid, **reszta), fh)
    return blender(os.path.join(TU, "jajko_premium_blender.py"), pl)


def jajko(szybko=False, R=int(os.environ.get("PREMIUM_R", 520))):
    import bryly_premium as B
    import jajko_premium as J
    br = J.bryly()
    lista = [b for _g, b, _k in br]
    a, b, c = (sc("jajko_premium", x) for x in ("a.npz", "b.npz", "c.npz"))
    B.siatki_wstepne(lista, a)
    blender(BL, "siatki", a, b, "polowa")
    png = os.path.join(TU, "tekstury", "premium_kolor.png")
    maska = os.path.join(TU, "tekstury", "premium_blask.png")
    B.dokoncz(lista, b, png, c, 1024, 1 if szybko else 2, uv_mapa=lambda U: U * (1.0, 0.492), pola=[(J.JAJO.lo, J.JAJO.hi, J.JAJO)])
    k, m = J.skorupa()
    im = Image.open(png).convert("RGB")
    im.paste(k, (0, 0))                                     # górna połowa obrazu = V 0,5…1
    im.save(png, optimize=True)
    bl = Image.new("L", (1024, 1024), 0)
    bl.paste(m, (0, 0))
    bl.convert("RGB").save(maska, optimize=True)
    s = J.siatki_koncowe(c, br)
    np.savez(sc("jajko_premium", "d.npz"), **{"%s_%s" % (n, x): v for n, w in s.items() for x, v in zip("VNFU", w)})
    cel = [0, 1.66, 0]
    W = [("przód", 0, 6, 11, 78), ("3/4", 38, 14, 11, 78), ("bok", 90, 8, 11, 78), ("tył", 180, 10, 11, 78), ("z góry (kamera gracza)", 20, 42, 11, 78),
         ("z 20 studów", 25, 16, 20 / 1.5, 60), ("po wybuchu (siatki scenki)", 18, 12, 14, 70)]
    wid = [dict(az=az, wzn=e, cel=cel if i < 6 else [0, 1.95, 0], odl=o, ogn=g, rozm=[R, R], plik=sc("jajko_premium", "w%d.jpg" % i), otwarte=i == 6) for i, (_n, az, e, o, g) in enumerate(W)]
    jajko_blender(wid, glb=os.path.join(TU, "modele", "jajko_candy_premium.glb"), stat=os.path.join(TU, "modele", "jajko_candy_premium.json"))
    S = Image.new("RGB", (R * 4, R * 2), TLO)
    d = ImageDraw.Draw(S)
    im = Image.open(os.path.join(OBRAZY, "JajkoPremium.png")).convert("RGBA").resize((R, R), Image.LANCZOS)
    S.paste(im, (0, 0), im)
    for i, w in enumerate(W):
        x, y = (i + 1) % 4 * R, (i + 1) // 4 * R
        S.paste(Image.open(sc("jajko_premium", "w%d.jpg" % i)), (x, y))
        d.text((x + 8, y + 4), w[0], font=f(18), fill=TUSZ)
    S.save(sc("jajko_premium", "podglad.jpg"), quality=90)
    print(sc("jajko_premium", "podglad.jpg"))


KOLEJNOSC = ("jajko_premium", "prism_pegasus", "cosmic_axolotl", "cupcake_crab", "lolli_chameleon", "sprinkle_hedgehog", "gummy_cub")
W_GRZE = {"rare": "rzadki", "epic": "epicki", "legendary": "legendarny", "unique": "unikat"}      # id z swiat/pety_proba/ustawienia.json
RZADKOSCI = {"rare": "Rare", "epic": "Epic", "legendary": "Legendary", "unique": "Unique"}


def ujecia(pid, R=640):
    """Trzy duże ujęcia (jak na arkuszu, bok, tył) na przezroczystym tle i jedno z 20 studów w skali ekranu."""
    jaj = pid == "jajko_premium"
    if jaj:
        c, odl, az, bok, tyl = [0, 1.62, 0], 13.0, 0, 62, 180
    else:
        c, r = kadr(pid)
        odl, az = r * 5.1, P().PETY[pid]["az_obrazu"]
        bok, tyl = (90 if az >= 0 else -90), 180
    wid = [dict(az=a, wzn=e, cel=c, odl=odl, ogn=104, rozm=[R, R], przez=True, plik=sc(pid, "p%d.png" % i)) for i, (a, e) in enumerate(((az, 9), (bok, 7), (tyl, 14)))]
    wid.append(dict(az=205 if not jaj else 20, wzn=22, cel=c, odl=20 / 1.3, ogn=18 / (300 / 1080 * 0.7002), rozm=[300, 300], przez=True, plik=sc(pid, "p3.png")))
    if jaj:
        jajko_blender([dict(w, otwarte=False) for w in wid])
    else:
        blender(BL, "model", opis(pid, widoki=wid)[0])


def plansza(plik=None):
    K, W0, D = 440, 330, 14
    szer, wys = W0 + 4 * K + 300 + D, 140 + len(KOLEJNOSC) * (K + D) + 20
    S = Image.new("RGB", (szer, wys), (246, 249, 255))
    d = ImageDraw.Draw(S)
    d.text((24, 18), "STARCANDY EGG — modele 3D do akceptacji", font=f(40), fill=TUSZ)
    d.text((24, 70), "Obraz z arkusza 48i  |  model w Blenderze, światło jak na planszach petów Gór i Lodowca. Nic nie jest wgrane do gry.", font=f(20, False), fill=SZARY)
    for i, t in enumerate(("arkusz", "3/4 jak na arkuszu", "bok", "tył", "z 20 studów")):
        d.text((W0 + i * K + 12, 106), t, font=f(18), fill=TUSZ)
    for w, pid in enumerate(KOLEJNOSC):
        y = 140 + w * (K + D)
        d.rounded_rectangle((10, y, szer - 10, y + K), 22, fill=(230, 239, 252))
        if pid == "jajko_premium":
            with open(os.path.join(TU, "modele", "jajko_candy_premium.json"), encoding="utf-8") as fh:
                t = json.load(fh)
            tyt, obraz = "Starcandy Egg", "JajkoPremium"
            op = ["jajko premium", "w spoczynku %s trójk." % format(t["_spoczynek"], ",").replace(",", " "), "5 siatek, 1 materiał", "+ maska blasku", "", "pęka tą samą", "scenką co inne", "jajka"]
        else:
            x = P().PETY[pid]
            with open(os.path.join(WYNIK, pid, "raport.json"), encoding="utf-8") as fh:
                t = json.load(fh)
            tyt, obraz = x["nazwa"], x["obraz"]
            op = ["%s · %s" % (x["pl"], RZADKOSCI[x["rzadkosc"]]), "%s trójkątów" % format(t["trojkaty"], ",").replace(",", " "), "%d siatek, 1 materiał" % t["siatki"], "%d kości" % t["kosci"],
                  ("%.2f" % t["wysokosc"]).replace(".", ",") + " studa", "", "klipy:"] + [", ".join(k["n"] for k in t["klipy"][:3]) + ",", ", ".join(k["n"] for k in t["klipy"][3:])]
        ty = y + 20
        for sl in tyt.split(" ", 1):
            d.text((30, ty), sl, font=f(34), fill=TUSZ)
            ty += 40
        ty += 8
        for l in op:
            d.text((30, ty), l, font=f(19, False), fill=TUSZ)
            ty += 27
        a = Image.open(os.path.join(OBRAZY, obraz + ".png")).convert("RGBA")
        a = a.crop(a.getchannel("A").getbbox())
        kaf = [a] + [Image.open(sc(pid, "p%d.png" % i)).convert("RGBA") for i in range(3)]
        for i, im in enumerate(kaf):
            if i:
                bb = im.getchannel("A").getbbox()
                im = im.crop(bb)
            m = min((K - 36) / im.width, (K - 30) / im.height)
            if i:                                            # trzy ujęcia modelu w jednej skali
                m = min(min((K - 24) / (q.getchannel("A").getbbox()[2] - q.getchannel("A").getbbox()[0]), (K - 30) / (q.getchannel("A").getbbox()[3] - q.getchannel("A").getbbox()[1])) for q in kaf[1:])
            im = im.resize((max(1, int(im.width * m)), max(1, int(im.height * m))), Image.LANCZOS)
            S.paste(im, (W0 + i * K + (K - im.width) // 2, y + (K - im.height) // 2 + (0 if not i else 0)), im)
        im = Image.open(sc(pid, "p3.png")).convert("RGBA")
        S.paste(im, (W0 + 4 * K, y + (K - 300) // 2), im)
    plik = plik or os.path.join(TU, "filmy", "premium_plansza.jpg")
    S.save(plik, quality=90)
    print(plik, S.size)


def main():
    for st in (sys.stdout, sys.stderr):
        st.reconfigure(encoding="utf-8", errors="replace")
    co, a = sys.argv[1], [x for x in sys.argv[2:] if not x.startswith("--")]
    if co == "model":
        for pid in a:
            buduj(pid, "--szybko" in sys.argv)
            podglad(pid)
    elif co == "jajko":
        jajko("--szybko" in sys.argv)
    elif co == "klipy":
        klipy(a[0], a[1].split(",") if len(a) > 1 else None)
    elif co in ("kontrola", "eksport", "daleko"):
        for pid in a or list(P().PETY):
            {"kontrola": kontrola, "eksport": eksport, "daleko": z_daleka}[co](pid)
    elif co == "ujecia":
        for pid in a or KOLEJNOSC:
            ujecia(pid)
    elif co == "plansza":
        plansza(a[0] if a else None)
    elif co == "podglad":
        for pid in a:
            podglad(pid)


if __name__ == "__main__":
    main()
