# -*- coding: utf-8 -*-
"""Ostatnia scena reklamy: taniec Crycketa i gadający gruz Strażnika jako klipy 30 kl./s dla modułu walki Klipy.

    python -B taniec.py <wyjście.json>          # klipy obu aktorów + ustawienie sceny
Kot: opis pozy w parametrach (biodra, tułów, głowa, kierunki łap, stopy), łączenie póz miękkim przejściem, nogi liczone z kolan (IK),
uszy i ogon doganiają ruch ciała. Przód modelu = −Z, prawa łapa (z mieczem) = +X."""
import json
import math
import os
import sys

import numpy as np

REPO = os.environ.get("BC_REPO") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
FPS = 30
DLUGOSC = 7.0                       # 31.0–38.0 s reklamy
D = {k: json.load(open(os.path.join(REPO, "swiat", "test_walki2", "dane", k + ".json"), encoding="utf-8")) for k in ("kot_wojownik", "straznik_lasu")}
KOSCI = {k: d["kosci"] for k, d in D.items()}
NR = {k: {b[0]: i for i, b in enumerate(KOSCI[k])} for k in D}
rad = math.radians


# ---------------------------------------------------------------- macierze 3x3 i kąty jak CFrame.fromOrientation (Y·X·Z)
def rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def ori(x, y, z):                   # stopnie
    return ry(rad(y)) @ rx(rad(x)) @ rz(rad(z))


def katy(m):
    return [math.asin(max(-1, min(1, -m[1, 2]))), math.atan2(m[0, 2], m[2, 2]), math.atan2(m[1, 0], m[1, 1])]


def norm(v):
    v = np.array(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def konczyna(kier, zgiecie):
    """Obrót kości wiszącej w −Y tak, żeby patrzyła w `kier`, a staw zginał się w stronę `zgiecie`."""
    u = norm(kier)
    f = np.array(zgiecie, float)
    f = f - u * (f @ u)
    if np.linalg.norm(f) < 1e-3:
        f = np.array([0, 0, -1.0]) - u * (-u[2])
    f = norm(f)
    y, z = -u, -f
    return np.stack([np.cross(y, z), y, z], 1)


# ---------------------------------------------------------------- poza kota z parametrów
SPOCZ = dict(bio=(0, -.03, 0), bior=(0, 0, 0), tul=(0, 0, 0), glo=(0, 0, 0), skok=0.0,
             lu=(.55, -.75, .30), ll=(.35, -.35, .85), ru=(.60, -.70, .35), rl=(.35, -.10, .95), ostrze=(.25, .95, .10),
             sl=(0, 0, 0, 0), sp=(0, 0, 0, 0), uszy=0.0, ogon=(-20, 0), ogon2=(0, 0))


def mix(a, b, u):
    w = {}
    for k in a:
        if isinstance(a[k], tuple):
            w[k] = tuple(x + (y - x) * u for x, y in zip(a[k], b[k]))
        else:
            w[k] = a[k] + (b[k] - a[k]) * u
    return w


def poza(p, ucho=(0, 0), ogon_dod=(0, 0)):
    """Parametry -> {kość: (przesunięcie, obrót względem rodzica)}"""
    o = {}
    H = ori(*p["bior"])
    poz = np.array([p["bio"][0], 0.75 + p["bio"][1] + p["skok"], p["bio"][2]])
    o["LowerTorso"] = (poz - [0, 0.75, 0], H)
    U = H @ ori(*p["tul"])
    o["UpperTorso"] = (np.zeros(3), H.T @ U)
    G = ori(*p["glo"])                              # głowa w układzie sceny kota, nie tułowia
    o["Head"] = (np.zeros(3), U.T @ G)
    for q, zn in (("l", -1), ("r", 1)):
        a, b = [np.array([zn * v[0], v[1], -v[2]], float) for v in (p[q + "u"], p[q + "l"])]
        a, b = norm(a), norm(b)
        A = konczyna(a, b)
        B = konczyna(b, a * -1 if abs(a @ b) < .999 else (0, 0, -1))
        # przedramię: ta sama oś łokcia co ramię
        os_ = A[:, 0]
        y = -b
        B = np.stack([os_, y, np.cross(os_, y)], 1)
        n = "Left" if q == "l" else "Right"
        o[n + "UpperArm"] = (np.zeros(3), U.T @ A)
        o[n + "LowerArm"] = (np.zeros(3), A.T @ B)
        if q == "r":                                 # klinga w zadanym kierunku, uchwyt zostaje w pięści
            k = norm([p["ostrze"][0], p["ostrze"][1], -p["ostrze"][2]])
            x = np.array([1.0, 0, 0]) - k * k[0]
            if np.linalg.norm(x) < .2:
                x = np.array([0, 0, 1.0]) - k * k[2]
            x = norm(x)
            K = np.stack([x, k, np.cross(x, k)], 1)
            o["StaffPivot"] = (np.zeros(3), B.T @ K)
    L1, L2 = 0.30, 0.27
    przod = np.array([0, 0, -1.0])
    for q, zn, n in (("l", -1, "Left"), ("p", 1, "Right")):
        dx, lift, dz, pal = p["s" + q]
        hb = poz + H @ np.array([zn * 0.3, 0, 0])
        A = np.array([zn * (0.3 + dx), 0.18 + lift + p["skok"], -dz])
        v = A - hb
        d = min(np.linalg.norm(v), L1 + L2 - 1e-4)
        e = norm(v)
        a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
        h = math.sqrt(max(0, L1 * L1 - a * a))
        f = przod - e * (przod @ e)
        f = norm(f)
        kol = hb + a * e + h * f
        kos = hb + d * e
        T_, S_ = konczyna(kol - hb, przod), konczyna(kos - kol, przod)
        F = ry(rad(-zn * 14)) @ rx(rad(-pal))
        o[n + "UpperLeg"] = (np.zeros(3), H.T @ T_)
        o[n + "LowerLeg"] = (np.zeros(3), T_.T @ S_)
        o[n + "Foot"] = (np.zeros(3), S_.T @ F)
    if p.get("kreci"):                              # piruet: cały kot obraca się wokół pionu
        K = ry(rad(p["kreci"]))
        o["LowerTorso"] = (K @ poz - [0, 0.75, 0], K @ H)
    u = p["uszy"]
    o["LeftEar"] = (np.zeros(3), ori(ucho[0] - 10 * u, 0, 62 * u + ucho[1]))
    o["RightEar"] = (np.zeros(3), ori(ucho[0] - 10 * u, 0, -62 * u + ucho[1]))
    o["Tail"] = (np.zeros(3), ori(p["ogon"][0] + ogon_dod[0], p["ogon"][1] + ogon_dod[1], 0))
    o["TailTip"] = (np.zeros(3), ori(p["ogon2"][0], p["ogon2"][1] + ogon_dod[1] * .6, 0))
    return o


# ---------------------------------------------------------------- choreografia (s = sekundy od początku sceny; uderzenie co 0.5 s)
def P(**k):
    return dict(SPOCZ, **k)


def lek(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def skok(s, od, wys, czas):
    """Parabola skoku: od startu `od` przez `czas` sekund."""
    u = (s - od) / czas
    return 4 * wys * u * (1 - u) if 0 < u < 1 else 0.0


def ugiecie(s, t, ile=.11, szer=.16):
    """Przysiad przy lądowaniu w chwili t."""
    u = (s - t) / szer
    return -ile * math.exp(-3 * u) * math.sin(min(1, u * 3) * math.pi / 2) if u > 0 else 0.0


# pozy główne ------------------------------------------------------
TADA = P(lu=(.85, .50, .15), ll=(.55, .82, .10), ru=(.88, .42, .15), rl=(.62, .70, .35), ostrze=(.22, .97, .05), glo=(10, 0, 0), tul=(8, 0, 0), uszy=-.05, ogon=(-38, 0))
GORA = P(lu=(.82, .42, .20), ll=(.45, .88, .15), ru=(.62, .78, .05), rl=(.32, .94, .10), ostrze=(.04, .995, .05), glo=(16, -4, -7), tul=(9, -8, -5), bior=(0, -6, -3), uszy=-.08, ogon=(-42, 10))
# machanie do widza: lewa łapa w bok, przedramię chodzi od siebie do siebie („chodź tu”)
MACH_A = P(lu=(.93, .25, .25), ll=(.75, .62, .20), ru=(.78, -.55, .10), rl=(.50, .35, .78), ostrze=(.35, .93, .08), glo=(2, -4, -9), tul=(-2, -10, -6), bior=(0, -6, -4), bio=(-.10, -.06, 0),
           sl=(.06, 0, 0, 0), sp=(.08, .02, 0, 14), ogon=(-28, -22))
MACH_B = P(lu=(.93, .25, .25), ll=(-.28, .93, .22), ru=(.78, -.55, .10), rl=(.50, .35, .78), ostrze=(.35, .93, .08), glo=(4, -8, -13), tul=(-3, -14, -9), bior=(0, -8, -5), bio=(-.14, -.09, 0),
           sl=(.06, 0, 0, 0), sp=(.08, .04, 0, 18), ogon=(-28, -26))
WZRUSZ = P(lu=(.80, -.42, .30), ll=(.86, .34, .38), ru=(.80, -.42, .28), rl=(.84, .30, .42), ostrze=(.62, .76, .18), glo=(3, 4, 16), tul=(-3, 0, -4), bio=(0, -.02, 0), uszy=.42, ogon=(-12, 0))
KUCA = P(bio=(0, -.15, 0), lu=(.70, -.60, .20), ll=(.45, .05, .88), ru=(.74, -.52, .25), rl=(.48, .15, .86), ostrze=(.40, .90, .15), glo=(-9, 0, 0), tul=(-9, 0, 0), uszy=.1)
FINAL = dict(TADA, glo=(9, 0, 9), tul=(8, 0, 5), lu=(.78, .60, .10), ll=(.45, .88, .05), ru=(.70, .70, .05), rl=(.35, .93, .10), ostrze=(.05, .995, .03), bior=(0, 0, 4), bio=(.06, -.04, 0))


def taniec(s, t0=1.0):
    """Podskoki w bok na każde uderzenie (0.5 s): lądowanie z przysiadem, łapa po stronie lądowania w górę, głowa w kontrze."""
    k = math.floor((s - t0) / .5)
    u = ((s - t0) % .5) / .5
    a = 1.0 if k % 2 == 0 else -1.0             # strona, na którą kot właśnie leci (+ = jego prawa)
    lot = min(1, u / .56)
    q = lek(lot)
    x = -a * .34 + 2 * a * .34 * q
    y = 4 * .34 * lot * (1 - lot)
    pr = math.exp(-((u - .66) / .15) ** 2)      # przysiad po lądowaniu
    st = -a + 2 * a * lek((u - .10) / .55)      # −1..1: na którą stronę wychylony
    l, r = lek(.5 - .5 * st), lek(.5 + .5 * st)
    m = lambda c, d, w: tuple(e + (f - e) * w for e, f in zip(c, d))
    w = max(0, 1 - abs(lot - .5) * 2)
    return P(bio=(x, -.04 - .11 * pr, 0), skok=y, bior=(0, 8 * st, -6 * st), tul=(4 - 7 * pr, -10 * st, -8 * st), glo=(3 - 6 * pr + 6 * w, 5 * st, 15 * st),
             lu=m((.85, -.30, .30), (.70, .70, .10), l), ll=m((.45, .55, .70), (.38, .92, .05), l),
             ru=m((.86, -.30, .28), (.66, .74, .08), r), rl=m((.50, .50, .70), (.34, .93, .10), r), ostrze=m((.42, .90, .12), (.02, .995, .05), r),
             sl=(-x + .05, 0, 0, 0), sp=(x + .05, 0, 0, 0), uszy=-.04 + .10 * pr, ogon=(-30 - 10 * w, -26 * st), ogon2=(0, -16 * st))


T_STOP = 2.88                                    # muzyka staje, kot zamiera w pół kroku


def obrot(s, od=2.0, czas=.44):
    """Piruet w powietrzu: 360 stopni w lewo."""
    return 360 * lek((s - od) / czas) if s > od else 0.0


def zamarl(s):
    """Muzyka urwana: kot stoi z łapami w górze, powoli zerka na gruz, potem uszy i łapy opadają."""
    p = dict(FINAL, bio=(0, -.04, 0), bior=(0, 0, 0), glo=(6, 0, -12), tul=(5, 0, -5), uszy=-.08)
    q = lek((s - 3.22) / .30)                    # głowa w stronę gruzu (lewa strona kota = prawa strona kadru)
    opad = lek((s - 4.02) / .50)
    r = P(lu=(.74, -.50, .28), ll=(.52, .02, .85), ru=(.76, -.50, .26), rl=(.55, .02, .83), ostrze=(.42, .90, .12), bio=(0, -.03, 0), uszy=.80, ogon=(-6, 0))
    w = mix(p, r, opad)
    drg = 2.2 * math.sin((s - T_STOP) * 38) * math.exp(-(s - T_STOP) * 9)           # drgnięcie przy zatrzymaniu
    w["glo"] = tuple(a + (b - a) * q for a, b in zip((6 + drg, 0, -12), (-3, 46, 4)))
    w["tul"] = tuple(a + (b - a) * q for a, b in zip(p["tul"], (0, 14, 0)))
    return w


def macha(s, t0, okres):
    return mix(MACH_A, MACH_B, .5 - .5 * math.cos(2 * math.pi * (s - t0) / okres))


def klucze():
    """(początek przejścia, czas przejścia, funkcja pozy)"""
    st = lambda p: (lambda s: p)
    return [
        (-1.0, .01, st(TADA)),
        (.35, .12, st(KUCA)),                    # zamach do skoku
        (.47, .10, st(GORA)),                    # „OUT NOW!”: skok z mieczem w stronę napisu
        (1.00, .14, lambda s: taniec(s)),
        (1.30, .14, lambda s: macha(s, 1.30, .34)),                                  # „PLAY FREE”: macha do widza
        (1.90, .09, st(KUCA)),
        (2.00, .10, st(FINAL)),                  # wyszukiwarka: piruet w powietrzu
        (2.46, .10, lambda s: taniec(s, 2.0)),
        (T_STOP, .05, zamarl),
        (4.95, .20, st(P(glo=(0, 2, 0), uszy=.55, lu=(.74, -.55, .25), ll=(.55, -.05, .83), ru=(.76, -.55, .25), rl=(.55, -.05, .83), ostrze=(.42, .90, .12)))),
        (5.12, .13, st(WZRUSZ)),                 # wzruszenie ramion
        (5.38, .09, st(KUCA)),
        (5.48, .09, lambda s: macha(s, 5.52, .30)),                                  # „Your turn!”
        (6.10, .10, lambda s: taniec(s, 6.0)),
        (6.38, .09, st(KUCA)),
        (6.47, .10, st(FINAL)),
    ]


SKOKI = [(-.16, .80, .38), (.50, .66, .42), (2.00, .72, .46), (5.50, .42, .34), (6.50, .60, .42)]          # (start, wysokość, czas lotu)


def parametry(s):
    K = klucze()
    i = max(j for j, k in enumerate(K) if s >= k[0])
    p = K[i][2](s)
    u = (s - K[i][0]) / K[i][1]
    if u < 1 and i > 0:
        p = mix(K[i - 1][2](s), p, lek(u))
    y = sum(skok(s, *q[:1], q[1], q[2]) for q in SKOKI)
    ug = sum(ugiecie(s, q[0] + q[2]) for q in SKOKI)
    p = dict(p)
    if y > 0:                                    # w locie stopy zwisają i lekko się podkurczają
        w = min(1, y / .3)
        p["sl"] = (p["sl"][0] + .05 * w, p["sl"][1] - .05 * w, p["sl"][2] - .04 * w, 28 * w)
        p["sp"] = (p["sp"][0] + .05 * w, p["sp"][1] - .02 * w, p["sp"][2] + .05 * w, 20 * w)
        p["bio"] = (p["bio"][0], p["bio"][1] + .03 * w, p["bio"][2])
    p["bio"] = (p["bio"][0], p["bio"][1] + ug, p["bio"][2])
    p["skok"] = p["skok"] + y
    p["kreci"] = obrot(s) if s < 2.6 else 0.0
    # lekkie „oddychanie” do rytmu w pozach trzymanych
    return p


def kot():
    """Lista klatek {kość: (przes, obrót)} z dogrywką uszu i ogona (sprężyna goni głowę i biodra)."""
    n = int(DLUGOSC * FPS) + 1
    pod = 4
    dt = 1 / FPS / pod
    ux = uv = zx = zv = ox = ov = gx = gv = 0.0
    stare = None
    klatki = []
    for i in range(n * pod):
        s = i * dt
        p = parametry(s)
        y = p["bio"][1] + p["skok"]
        g, z, h = p["glo"][0], p["glo"][2], p["bior"][1] + p["tul"][1] * .3
        if stare is None:
            stare = (y, g, z, h, 0.0)
        vy = (y - stare[0]) / dt
        vg, vz, vh = (g - stare[1]) / dt, (z - stare[2]) / dt, (h - stare[3]) / dt
        ay = (vy - stare[4]) / dt
        stare = (y, g, z, h, vy)
        cel_x = max(-26, min(26, -vy * 6 - vg * .035))                 # ucho kładzie się przeciwnie do ruchu głowy
        cel_z = max(-22, min(22, -vz * .05))
        uv += (420 * (cel_x - ux) - 24 * uv) * dt
        ux += uv * dt
        zv += (420 * (cel_z - zx) - 24 * zv) * dt
        zx += zv * dt
        cel_o, cel_g = max(-30, min(30, -vy * 7)), max(-30, min(30, -vh * .06))
        ov += (190 * (cel_o - ox) - 15 * ov) * dt
        ox += ov * dt
        gv += (190 * (cel_g - gx) - 15 * gv) * dt
        gx += gv * dt
        if i % pod == 0:
            klatki.append(poza(p, (ux, zx), (ox, gx)))
    return klatki


# ---------------------------------------------------------------- Strażnik: kupka gruzu, a na niej głowa, która mówi
SZCZEKA = []                                     # wypełnia mowa(): [(s, otwarcie 0..1)]
# scena: środek placu, x w prawo kadru, z do kamery; kąt = obrót przodu postaci od kamery (0 = twarzą do niej)
SCENA = dict(kot=(-1.2, 3.0, 8), gruz=(4.25, -10.5, 16), kam=dict(p=(-.12, 1.75, 23.2), c=(-.12, 4.57, 0), fov=41.0, p1=(-.12, 1.75, 22.4), c1=(-.12, 4.50, 0), fov1=41.0))
GLOWA = dict(poz=(3.05, .95, -2.6), obr=(-7, -10, 8))          # staw szyi w scenie; obrót względem kamery


def ustawienie(kl):
    """Obrót i położenie modelu w scenie (przód −Z modelu patrzy na kamerę +Z, obrócony o kąt)."""
    x, z, a = SCENA["kot" if kl == "kot_wojownik" else "gruz"]
    return ry(math.pi + rad(a)), np.array([x, 0.0, z])


def swiat_kosci(kl, pozy):
    """{kość: (przes, obrót)} -> położenia i obroty stawów w układzie modelu"""
    k = KOSCI[kl]
    hrp = np.array(D[kl]["hrp"], float)
    w = []
    for i, b in enumerate(k):
        r = b[1] - 1
        s = np.array(b[2:5], float)
        if r < 0:
            pp, pr, ps = hrp, np.eye(3), hrp
        else:
            pp, pr, ps = w[r][0], w[r][1], w[r][2]
        t, m = pozy.get(b[0], (np.zeros(3), np.eye(3)))
        st = pp + pr @ (s - ps + t)
        w.append((st, pr @ m, s))                # staw w świecie, obrót kości, staw w spoczynku
    return w


def klip_poza(kl, nazwa, s):
    c = next(c for c in D[kl]["klipy"] if c["n"] == nazwa)
    a = c["klatki"][min(int(round(s * c["fps"])), len(c["klatki"]) - 1)]
    o = {}
    for j, idx in enumerate(c["kosci"]):
        v = a[j * 6:j * 6 + 6]
        o[KOSCI[kl][idx - 1][0]] = (np.array(v[:3], float), ry(v[4]) @ rx(v[3]) @ rz(v[5]))
    return o


def mowa(s):
    """Otwarcie szczęki 0..1 z obwiedni głosu (tablica co 20 ms od chwili S1)."""
    if not SZCZEKA:
        return 0.0
    i = (s - S1) / 0.02
    if i < 0 or i >= len(SZCZEKA) - 1:
        return 0.0
    j = int(i)
    return SZCZEKA[j] + (SZCZEKA[j + 1] - SZCZEKA[j]) * (i - j)


S1 = 2.90                                        # „That…” w czasie sceny


def straznik():
    baza = klip_poza("straznik_lasu", "upadek", 80 / 30)
    n = int(DLUGOSC * FPS) + 1
    w0 = swiat_kosci("straznik_lasu", baza)
    tu = NR["straznik_lasu"]["Tulow"]
    sg = np.array(KOSCI["straznik_lasu"][NR["straznik_lasu"]["Glowa"]][2:5], float)
    st = np.array(KOSCI["straznik_lasu"][tu][2:5], float)
    kl = []
    for i in range(n):
        s = i / FPS
        m = mowa(s)
        wsch = lek((s - (S1 - .12)) / .22)                       # głowa „budzi się” tuż przed kwestią
        zas = lek((s - 5.45) / .5)
        px_, py_, pz_ = GLOWA["poz"]
        a, b, c = GLOWA["obr"]
        Rm, tm = ustawienie("straznik_lasu")
        kol = math.sin(2 * math.pi * s / 1.0) * (1.2 if s < 2.9 or s > 5.5 else 0)       # podryguje z muzyką
        R = ori(a + 5 * wsch - 3.5 * m * wsch - 3 * zas, b + (4 * math.sin((s - S1) * 3.1) if S1 < s < 5.4 else 0), c + kol - 4 * wsch * (1 - zas))
        R = Rm.T @ ry(math.pi) @ R
        pg = Rm.T @ (np.array([px_, py_ + .10 * wsch * (1 - zas) + .05 * m, pz_]) - tm)
        Rt = w0[tu][1]
        t = Rt.T @ (pg - w0[tu][0]) - (sg - st)
        o = dict(baza)
        o["Glowa"] = (t, Rt.T @ R)
        o["Szczeka"] = (np.zeros(3), rx(-.42 * m))
        mruga = 0.0
        for q in (3.38, 4.55, 5.75):
            mruga = max(mruga, 1 - abs(s - q) / .07) if abs(s - q) < .07 else mruga
        pow_ = max(.62 - .30 * wsch + .38 * zas, mruga)          # ospałe: powieki w połowie
        o["Powieki"] = (np.array([0, -.52, -.46]) * min(1, pow_), np.eye(3))
        kr_ = NR["straznik_lasu"]["Korona"]
        sk = np.array(KOSCI["straznik_lasu"][kr_][2:5], float)
        Rg = Rt @ o["Glowa"][1]
        o["Korona"] = (Rg.T @ (w0[kr_][0] - pg) - (sk - sg), Rg.T @ w0[kr_][1])
        kl.append(o)
    return kl


# ---------------------------------------------------------------- zapis
def zapisz(plik, scena):
    w = {"fps": FPS, "dl": int(DLUGOSC * FPS), "scena": scena, "aktorzy": {}}
    for kl, f in (("kot_wojownik", kot()), ("straznik_lasu", straznik())):
        nazwy = [b[0] for b in KOSCI[kl] if any(b[0] in x for x in f)]
        kan = {}
        for nz in nazwy:
            t = []
            for x in f:
                q, m = x.get(nz, (np.zeros(3), np.eye(3)))
                t.append([round(float(v), 3) + 0.0 for v in list(q) + katy(m)])
            kan[nz] = t[0] if all(v == t[0] for v in t) else t
        w["aktorzy"][kl] = kan
    with open(plik, "w", encoding="utf-8") as fh:
        json.dump(w, fh, separators=(",", ":"))
    return w


def wczytaj_glos(plik):
    import subprocess
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", plik, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.float32)
    e = np.array([np.sqrt((a[i:i + 320] ** 2).mean()) for i in range(0, len(a) - 320, 320)])
    e = np.clip(e / (np.percentile(e, 97) + 1e-9), 0, 1) ** .7
    e[e < .22] = 0
    g = np.convolve(np.pad(e, 2, mode="edge"), [.15, .22, .26, .22, .15], "valid")
    SZCZEKA[:] = [float(v) for v in g]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    glos = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing", "efekty", "t1", "p_s1.wav")
    wczytaj_glos(glos)
    zapisz(sys.argv[1], dict(SCENA))
    print(os.path.getsize(sys.argv[1]) // 1024, "KB")
