"""Rekwizyty jasnego miasteczka w pustych miejscach placu (zlecenie Pawła „Jasny świat — przebudowa miasteczka”, 10.12.2026:
„puste miejsca wypełniać rekwizytami wokół istniejącego układu, bez przestawiania tego, co już stoi”; znaki rozpoznawcze:
donice z kwiatami, beczki i skrzynie).

Dwa źródła miejsc:
1. Makieta Pawła (`swiat/miasteczko_jasne/generuj.py`, `detale_miasta`) — donice, rabaty, ławki, worki i drogowskaz w jego
   miejscach (ten sam układ `uklad.json`). Kształty przepisane tutaj w kolorach sali, makieta zostaje bez zmian.
2. Kilka zestawów dobranych z siatki wolnych pól (`kepki_trawy.zbuduj_siatke`): przy ścianach domów i murów, w zasięgu
   wzroku ze startu, z odstępem od rekwizytów, które już stoją.

Każdy rekwizyt staje tylko tam, gdzie siatka jest wolna: bez budynków i ich wnętrz, straganów, punktów E, wejść, ścieżek-kodów,
startu, placu handlarza (wóz D-202), korytarza Bramy Leśnej i wybiegu zagrody. Co nie weszło, trafia do raportu (`odpadly`).
Budować po ścieżkach-kodach i starcie (strefy zakazu biorą się z nich), a przed zielskiem — kępki trawy obrastają wtedy
donice i worki same. Własne ziarno, więc reszta sceny i jej losowania się nie zmieniają."""
import math
import random

from swiat.miasteczko_bazar import kepki_trawy as KT

TUSZ = "6B4220"
DONICA, DONICA_RANT = "EE8A1E", "CA7519"
LISC = ("4FB046", "6FCB4E")
KWIAT = {"czerwien": "DC4A44", "zolty": "F2CC4A", "roz": "F27FAE", "blekit": "4F9BE8", "biel": "F6F0EC", "fiolet": "8E6BD8"}
MUREK, ZIEMIA, SPOINA = "A5C5E1", "B26B22", "5E86B2"
PIASEK, PIASEK2, SZNUR = "F0D8A0", "E4C888", "B26B22"
SLUP, COKOL, ZLOTO = "B26B22", "C2BCB4", "F2C470"

# --- miejsca z makiety Pawła (detale_miasta), w układzie bazaru
DONICE = ((-90.0, 4.0, "roz"), (-76.5, -2.0, "zolty"), (-15.5, -20.6, "czerwien"), (15.5, -20.6, "czerwien"), (58.6, -5.6, "zolty"),
          (58.6, 5.6, "zolty"), (-7.6, 23.6, "roz"), (7.6, 23.6, "roz"), (37.2, 22.0, "blekit"), (51.8, 22.0, "blekit"))
RABATY = ((31.5, 23.2, 9.0, 0.0, ("czerwien", "zolty", "roz")), (56.0, 23.4, 6.0, 0.0, ("roz", "biel", "blekit")),
          (22.8, 39.6, 10.0, 0.0, ("zolty", "czerwien", "biel")), (62.3, 30.0, 12.0, 90.0, ("roz", "zolty", "czerwien")),
          (62.3, -30.0, 12.0, 90.0, ("czerwien", "zolty", "roz")), (-60.0, 39.6, 14.0, 0.0, ("blekit", "biel", "roz")))
LAWKI = ((-26.0, -19.4, 0.0), (13.5, 23.4, 180.0), (-88.5, 14.5, 140.0), (-73.0, 15.0, -140.0), (-80.0, -8.0, 0.0), (48.0, 19.4, 180.0))
WORKI = ((-41.5, 30.4, 1.0), (-43.2, 28.6, 0.8), (-41.8, 28.2, 0.7), (-28.6, 31.2, 0.9))
DROGOWSKAZ = (-20.6, 22.9)

# przedpola przejść (portal krain, brama twierdzy, wrota lochów): zestawy z siatki tu nie stają — znacznik portalu wisi nad
# ziemią, więc siatka kępek nie ma przed nim strefy zakazu; pas ±PRZEDPOLE_SZER od osi, PRZEDPOLE_DL st od środka ku placowi
PRZEJSCIA = ("portal_krain", "brama_twierdzy", "brama_lochow")
PRZEDPOLE_SZER, PRZEDPOLE_DL = 10.5, 20.0
AUTO = 10                  # ile zestawów dobrać z siatki
ODSTEP_AUTO = 8.0          # st: odstęp zestawu od innych rekwizytów (stojących i nowych)
ODSTEP_LAWEK = 6.0         # ławka z makiety odpada, gdy bliżej niż tyle stoi już ławka
PRZESUN = 3.0             # st: o tyle najwyżej rekwizyt z makiety może się przesunąć do wolnego pola (budynki stoją u nas inaczej)
PRZESUNIECIA = sorted(((dx * 0.5, dz * 0.5) for dx in range(-6, 7) for dz in range(-6, 7) if (dx * dx + dz * dz) * 0.25 <= PRZESUN ** 2),
                      key=lambda p: p[0] ** 2 + p[1] ** 2)
ISTNIEJACE = ("Beczka", "Skrzynia", "Ławka siedzisko", "Latarnia rama", "Kwiaty ziemia", "Studnia", "Chorągiew maszt")


# =========================================================================== kształty (jak w makiecie, kolory sali)
def donica(s, x, z, y, kwiat="czerwien", k=1.0):
    """Donica: niski walec z rantem, kula krzaka i 3 kwiaty-kule; kontur jako krążek tuszu na ziemi. Kolizję ma donica.
    Części: 7."""
    with s.uklad(pos=(x, y, z), skala=k):
        with s.cechy(cien=False):
            s.walec("Donica kontur", (0, 0.05, 0), 1.0, 0.1, TUSZ, os="y")
        s.walec("Donica", (0, 0.6, 0), 0.8, 1.2, DONICA, os="y")
        s.walec("Donica rant", (0, 1.25, 0), 0.95, 0.3, DONICA_RANT, os="y")
        with s.cechy(kolizja=False):
            s.kula("Krzak donicy", (0, 1.8, 0), 1.6, LISC[0])
            for dx, dy, dz in ((0.4, 2.5, 0.3), (-0.5, 2.3, 0.2), (0.0, 2.6, -0.4)):
                s.kula("Kwiat donicy", (dx, dy, dz), 0.5, KWIAT[kwiat])


def rabata(s, x, z, y, dl, ry=0.0, kwiaty=("czerwien", "zolty", "roz")):
    """Rabata: niski murek z błękitnego kamienia sali ze spoinami, ziemia, krzaczki i kwiaty na przemian. Dłuższy bok wzdłuż
    lokalnego X. Kolizję ma murek (0,6 st). Części: ok. 3 + dl/2,4 + 2·dl/1,2."""
    with s.uklad(pos=(x, y - 0.04, z), obrot=(0, ry, 0)):
        with s.cechy(cien=False):
            s.blok("Rabata kontur", (0, 0.05, 0), (dl + 0.64, 0.1, 2.44), TUSZ)
        s.blok("Rabata murek", (0, 0.3, 0), (dl + 0.4, 0.6, 2.2), MUREK)
        s.blok("Rabata ziemia", (0, 0.62, 0), (dl, 0.06, 1.8), ZIEMIA)
        with s.cechy(kolizja=False, cien=False):
            for i in range(1, int(dl // 2.4) + 1):
                s.blok("Rabata spoina", (-dl / 2.0 + i * 2.4 - 0.2, 0.3, 0), (0.1, 0.5, 2.24), SPOINA)
            m = max(3, int(dl / 1.2))
            for i in range(m):
                xx = -dl / 2.0 + 0.6 + i * (dl - 1.2) / (m - 1)
                zz = 0.25 if i % 2 else -0.25
                s.kula("Krzak rabaty", (xx, 0.95, zz), 1.0, LISC[i % 2])
                s.kula("Kwiat rabaty", (xx + 0.1, 1.5, zz + 0.1), 0.5, KWIAT[kwiaty[i % len(kwiaty)]])


def worek(s, x, z, y, k=1.0):
    """Worek: kula piasku, sznurek i czubek. Kolizję ma worek. Części: 3."""
    s.kula("Worek", (x, y + 0.9 * k, z), 2.0 * k, PIASEK2)
    with s.cechy(kolizja=False):
        s.walec("Worek sznur", (x, y + 1.72 * k, z), 0.42 * k, 0.14, SZNUR, os="y")
        s.kula("Worek czubek", (x, y + 2.0 * k, z), 0.7 * k, PIASEK)


STRZALKI = ((7.2, 0, "4FB046"), (6.2, -90, "DC4A44"), (5.2, -40, "8E6BD8"), (4.2, 100, "2FA896"))


def drogowskaz(s, x, z, y, obrot=0.0):
    """Drogowskaz: cokół, słup z gałką i 4 kolorowe strzałki na tle tuszu (grot = kwadrat obrócony o 45°). Kolizję mają
    cokół i słup. Części: 3 + 4·3."""
    with s.uklad(pos=(x, y, z), obrot=(0, obrot, 0)):
        s.walec("Drogowskaz cokół", (0, 0.4, 0), 0.8, 0.8, COKOL, os="y")
        s.walec("Drogowskaz słup", (0, 4.2, 0), 0.28, 7.6, SLUP, os="y")
        s.kula("Drogowskaz gałka", (0, 8.2, 0), 0.8, ZLOTO)
        with s.cechy(kolizja=False):
            for yy, ry, kol in STRZALKI:
                with s.uklad(pos=(0, yy, 0), obrot=(0, ry, 0)):
                    s.blok("Strzałka kontur", (1.6, 0, 0), (2.8 + 0.36, 0.8 + 0.36, 0.12), TUSZ)
                    s.blok("Strzałka", (1.6, 0, 0), (2.8, 0.8, 0.22), kol)
                    s.blok("Strzałka grot", (3.0, 0, 0), (0.85, 0.85, 0.22), kol, rot=(0, 0, 45))


# =========================================================================== miejsca
def _punkty_odcinka(x, z, dl, ry, krok=1.0):
    """Punkty co `krok` wzdłuż lokalnej osi X obróconej o ry (jak s.uklad obrot=(0, ry, 0))."""
    a = math.radians(ry)
    tx, tz = math.cos(a), -math.sin(a)
    n = max(1, int(dl / krok))
    return [(x + tx * (-dl / 2.0 + i * dl / n), z + tz * (-dl / 2.0 + i * dl / n)) for i in range(n + 1)]


def _kierunek(S, ix, iz, zasieg=12):
    """Jednostkowy kierunek od najbliższej zajętej komórki (okno ±zasieg komórek, 3 st) ku miejscu; brak → None.
    (kepki_trawy._normalna patrzy tylko ±5 komórek — za mało dla zestawów stojących 1,6–2,4 st od ściany.)"""
    najb, nd = None, 1e9
    for dj in range(-zasieg, zasieg + 1):
        for di in range(-zasieg, zasieg + 1):
            i, j = ix + di, iz + dj
            if 0 <= i < S.nx and 0 <= j < S.nz and S.zaj[j * S.nx + i]:
                d = di * di + dj * dj
                if d < nd:
                    nd, najb = d, (di, dj)
    if not najb:
        return None
    L = math.hypot(*najb) or 1.0
    return (-najb[0] / L, -najb[1] / L)


def _zajete_pole(S, x, z):
    c = S.komorka(x, z)
    return (not c) or bool(S.zaj[c[1] * S.nx + c[0]])


def buduj(s, U, obrysy, X0, Z0, ziarno):
    """Rekwizyty w pustych miejscach. Wywołać wewnątrz `s.uklad(pos=(X0, 0, Z0))`, po ścieżkach-kodach i starcie, przed
    kepki_trawy.buduj. Zwraca {"Rekwizyty sali (donice, rabaty, worki)": liczba} i listę odrzuconych w s.raport_rekwizytow."""
    rnd = random.Random(ziarno)
    S = KT.zbuduj_siatke(s, U, obrysy, X0, Z0)
    y0 = U["poziomy"]["bruk"]
    n_przed = len(s.czesci)
    grupy = [gr.replace(s.korzen + "/", "", 1) for gr in s.grupy]
    stoja = [(c[2] - X0, c[4] - Z0) for c in s.czesci if c[14].startswith(ISTNIEJACE) and c[3] < 2.5   # bez skrzynek pod oknami
             and not grupy[c[1]].startswith(("Tlo", "Kulisy"))]
    lawki = [(c[2] - X0, c[4] - Z0) for c in s.czesci if c[14] == "Ławka siedzisko"]
    nowe, odpadly = [], []

    def powod(px, pz, r):
        c = S.komorka(px, pz)
        if not c:
            return "poza siatką"
        k = c[1] * S.nx + c[0]
        return "zajęte" if S.zaj[k] else ("strefa" if S.zak[k] else "%.1f st od przeszkody" % S.odl[k])

    def postaw(nazwa, punkty, r):
        """Przesunięcie (dx, dz) do najbliższego miejsca, gdzie wszystkie punkty są wolne (do PRZESUN st), albo None."""
        for dx, dz in PRZESUNIECIA:
            if all(S.wolne(px + dx, pz + dz, r) for px, pz in punkty):
                return dx, dz
        px, pz = punkty[len(punkty) // 2]
        odpadly.append("%s: %s" % (nazwa, powod(px, pz, r)))
        return None

    with s.grupa("Rekwizyty/Donice"):
        for x, z, kw in DONICE:
            d = postaw("donica (%.1f; %.1f)" % (x, z), [(x, z)], 1.3)
            if d:
                donica(s, x + d[0], z + d[1], y0, kw)
                nowe.append((x + d[0], z + d[1]))
    with s.grupa("Rekwizyty/Rabaty"):
        for x, z, dl, ry, kw in RABATY:
            d = postaw("rabata (%.1f; %.1f)" % (x, z), _punkty_odcinka(x, z, dl + 0.4, ry), 1.25)
            if d:
                rabata(s, x + d[0], z + d[1], y0, dl, ry, kw)
                nowe += _punkty_odcinka(x + d[0], z + d[1], dl, ry, krok=4.0)
    with s.grupa("Rekwizyty/Lawki"):
        for x, z, ry in LAWKI:
            if any(math.hypot(x - a, z - b) < ODSTEP_LAWEK for a, b in lawki):
                odpadly.append("ławka (%.1f; %.1f): obok stoi już ławka" % (x, z))
                continue
            d = postaw("ławka (%.1f; %.1f)" % (x, z), _punkty_odcinka(x, z, 5.6, ry), 1.0)
            if d:
                from swiat.krzywe_miasteczko import zestaw
                zestaw.lawka(s, (x + d[0], y0, z + d[1]), ry=ry, dl=5.6)
                nowe.append((x + d[0], z + d[1]))
                lawki.append((x + d[0], z + d[1]))
    with s.grupa("Rekwizyty/Worki"):
        for x, z, k in WORKI:
            d = postaw("worek (%.1f; %.1f)" % (x, z), [(x, z)], 1.1 * k)
            if d:
                worek(s, x + d[0], z + d[1], y0, k)
                nowe.append((x + d[0], z + d[1]))
    with s.grupa("Rekwizyty/Drogowskaz"):
        x, z = DROGOWSKAZ
        d = postaw("drogowskaz", [(x, z)], 1.0)
        if d:
            x, z = x + d[0], z + d[1]
            for obrot in range(0, 360, 15):                    # cały drogowskaz obrócony tak, by strzałki nie weszły w dom
                groty = [(x + 3.7 * math.cos(math.radians(ry + obrot)), z - 3.7 * math.sin(math.radians(ry + obrot)))
                         for _, ry, _ in STRZALKI]
                if not any(_zajete_pole(S, gx, gz) for gx, gz in groty):
                    drogowskaz(s, x, z, y0, obrot)
                    nowe.append((x, z))
                    break
            else:
                odpadly.append("drogowskaz: strzałka wchodzi w budynek")

    # --- zestawy dobrane z siatki: pola 1,6–2,4 st od ściany domu albo muru, w polu gry, ważone widokiem ze startu
    g = U["granice"]
    px0, px1 = g["pole_gry_x"]
    pz0, pz1 = g["pole_gry_z"]
    przedpola = []
    for bud in U["budynki"]:
        if bud["id"] in PRZEJSCIA:
            zk = bud["z"] - math.copysign(PRZEDPOLE_DL, bud["z"])          # ku środkowi placu (z = 0)
            przedpola.append((bud["x"] - PRZEDPOLE_SZER, bud["x"] + PRZEDPOLE_SZER, min(bud["z"], zk), max(bud["z"], zk)))
    kandydaci = []
    for iz in range(0, S.nz, 2):
        for ix in range(0, S.nx, 2):
            k = iz * S.nx + ix
            if S.zaj[k] or S.zak[k] or not (1.6 <= S.odl[k] <= 2.4):
                continue
            x, z = S.srodek(ix, iz)
            if not (px0 + 3 < x < px1 - 3 and pz0 + 3 < z < pz1 - 3):
                continue
            if any(a0 - 2.0 < x < a1 + 2.0 and b0 - 2.0 < z < b1 + 2.0 for a0, a1, b0, b1 in przedpola):
                continue
            if KT._rodzaj_sasiada(S, ix, iz) not in (KT.BUDYNEK, KT.MUR):
                continue
            widok = 1.0 / (1.0 + (math.hypot(x - U["start"]["x"], z - U["start"]["z"]) / KT.ZASIEG_WIDOKU) ** 2)
            kandydaci.append((ix, iz, x, z, (0.15 + S.zamkniecie(ix, iz)) ** 2 * widok))
    rnd.shuffle(kandydaci)
    kandydaci.sort(key=lambda m: -m[4] * rnd.uniform(0.6, 1.0))
    zestawy = 0
    licz = {"odstęp": 0, "bez kierunku": 0, "ciasno": 0}
    with s.grupa("Rekwizyty/Katy"):
        for ix, iz, x, z, _ in kandydaci:
            if zestawy >= AUTO:
                break
            if any(math.hypot(x - a, z - b) < ODSTEP_AUTO for a, b in stoja + nowe):
                licz["odstęp"] += 1
                continue
            nrm = _kierunek(S, ix, iz)
            if not nrm:
                licz["bez kierunku"] += 1
                continue
            tx, tz = -nrm[1], nrm[0]                           # styczna do ściany
            ry = math.degrees(math.atan2(nrm[0], nrm[1]))      # lokalne +Z = od ściany
            rodzaj = ("donice", "beczka", "worki")[zestawy % 3]
            if rodzaj == "donice":
                miejsca = [(x - tx * 1.1, z - tz * 1.1), (x + tx * 1.1, z + tz * 1.1)]
                if not all(S.wolne(a, b, 1.25) for a, b in miejsca):
                    licz["ciasno"] += 1
                    continue
                kw = rnd.sample(list(KWIAT), 2)
                donica(s, miejsca[0][0], miejsca[0][1], y0, kw[0])
                donica(s, miejsca[1][0], miejsca[1][1], y0, kw[1], k=0.85)
            elif rodzaj == "beczka":
                miejsca = [(x - tx * 1.4, z - tz * 1.4), (x + tx * 1.6, z + tz * 1.6)]
                if not all(S.wolne(a, b, 1.55) for a, b in miejsca):
                    licz["ciasno"] += 1
                    continue
                from swiat.krzywe_miasteczko import zestaw
                zestaw.beczka(s, (miejsca[0][0], y0, miejsca[0][1]), rnd.choice(("jablka", "woda")), r=1.3, h=3.0,
                              przechyl=(0, rnd.uniform(-5, 5)), ry=ry)
                zestaw.skrzynia(s, (miejsca[1][0], y0, miejsca[1][1]), ry=ry + rnd.uniform(-15, 15), dl=2.6, a=2.2, przechyl=6)
            else:
                miejsca = [(x - tx * 1.0, z - tz * 1.0), (x + tx * 0.9, z + tz * 0.9), (x + nrm[0] * 1.1, z + nrm[1] * 1.1)]
                if not all(S.wolne(a, b, 1.1) for a, b in miejsca):
                    licz["ciasno"] += 1
                    continue
                for (a, b), k in zip(miejsca, (1.0, 0.85, 0.7)):
                    worek(s, a, b, y0, k)
            nowe.append((x, z))
            zestawy += 1
    s.raport_rekwizytow = {"zestawy_z_siatki": zestawy, "kandydatow": len(kandydaci), "licz": licz, "odpadly": odpadly}
    return {"Rekwizyty sali (donice, rabaty, worki)": len(s.czesci) - n_przed}
