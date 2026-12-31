# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — zbroja kota z gładkich siatek z Blendera, wierna ikonom z arkuszy (polecenie Karola 3.12.2026:
„Prompt dla agenta Pawła — zbroje 3D z ikon”; metoda z broni: skill modele-z-ikon). Status: propozycja — pilot
Smoczy Rycerz Burzy (Unique Wojownika, moduł zbroje_gladkie_unique.py).

Czym różni się od zbroi z klocków (pula_wojownika_stroje.py): przedmiot to kilka gładkich siatek, każda przypięta do
jednej kości kota (hełm → Head, kirys → UpperTorso, naramiennik → UpperArm, rękawica → Hand, pas → LowerTorso, but →
LowerLeg + Foot). Części opisujemy w ŚWIECIE kota w spoczynku (studa, +X lewa strona kota, +Y góra, +Z przód), tym
samym językiem co bronie (loft / obrot / kule, bronie_gladkie_blender.py). Siatka jest bryłą pełną, która obejmuje
klocek kości najszerszej z 7 ras (pula_wojownika_stroje.pudla, zapas w obwiedni) — otwory (twarz, szyja) powstają tam,
gdzie bryła chowa się w ciele. Siatki parzyste (rękawice, buty, naramienniki) są symetryczne, więc ta sama siatka
służy obu stronom („para”: „x” — bez obrotu, „y180” — obrót o 180° wokół Y).

    python -B swiat/postacie/zbroje_gladkie.py buduj [zestaw]      # Blender: GLB + rendery części i kota w zbroi
    python -B swiat/postacie/zbroje_gladkie.py kontrola [zestaw]   # przenikanie na 7 rasach (spoczynek i ruch)
    python -B swiat/postacie/zbroje_gladkie.py plansza [zestaw]    # plansza do oceny
    python -B swiat/postacie/zbroje_gladkie.py wszystko [zestaw]
    python -B swiat/postacie/zbroje_gladkie.py ruchome [zestaw]    # same części ruchome: zderzenia w całym zakresie ruchu
    python -B swiat/postacie/zbroje_gladkie.py film [zestaw] [--kadr=bohater] [--kadr=tyl34]

Części ruchome (animacje Unique, 4.12.2026): siatka z polem „ruch” (funkcja ruch()) krąży, obraca się albo kołysze
względem swojej kości — w grze gra to src/shared/StrojeKotaSiatki.luau (Weld „RuchZbroi” i pętla klienta), w filmie
zbroje_gladkie_blender.py; kontrola liczy zderzenia z ciałem 7 ras i z resztą zbroi w całym zakresie ruchu.

Wyniki: swiat/postacie/wynik/zbroje_gladkie/<id>.glb, <id>_siatki.json, <zestaw>_plansza.jpg, <zestaw>_kontrola.json.
"""
import json
import math
import os
import shutil
import sys
import tempfile

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

WYNIK = os.path.join(TU, "wynik", "zbroje_gladkie")
SKRYPT = os.path.join(TU, "zbroje_gladkie_blender.py")
CACHE = os.path.join(tempfile.gettempdir(), "zbroje_gladkie_rendery")
PACZKA = os.path.join(REPO, "assets", "refs", "paczka_karol_sety_2026-12-02")
RZECZY = ("helm", "klata", "rekawice", "pas", "buty")
SLOT = {"helm": "Helmet", "klata": "Chest", "rekawice": "Gloves", "pas": "Belt", "buty": "Boots"}
WLOSY_HELMU = ("^Wlosy", "^Kucyk", "^Kok", "^Sznurek", "^Irokez", "^Grzywka", "^Kosmyk", "^Pasmo")

ZESTAWY = {}          # id zestawu -> funkcja() -> opis zestawu (moduły serii rejestrują się w _dolacz)


def _r(v, n=4):
    return [round(float(x), n) for x in v] if isinstance(v, (list, tuple)) else round(float(v), n)


# =========================================================================== kości kota (środki klocków w świecie)
_SRODKI = None


def srodki():
    """{kość: środek klocka kości w świecie kota w spoczynku} — wspólne dla 7 ras (ten sam szkielet)."""
    global _SRODKI
    if _SRODKI is None:
        from swiat.postacie import pula_wojownika_stroje as S
        p = S.cialo_rasy("czlowiek")
        staw = {k["n"]: k["staw"] for k in p.json()["kosci"]}
        _SRODKI = {k: [round(staw[k][i] + p.kosci[k]["srodek"][i], 4) for i in range(3)] for k in S.KOSCI_STROJU}
    return _SRODKI


# =========================================================================== części (język bronie_gladkie_blender)
def gesto(punkty, a, b, ile):
    """Łamana i promienie zagęszczone do `ile` pierścieni (gładko, bez przerzutów — PCHIP po długości)."""
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    P = np.array(punkty, float)
    n = len(P)
    a = np.array(a if isinstance(a, (list, tuple)) else [a] * n, float)
    b = np.array(b if isinstance(b, (list, tuple)) else [b] * n, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    t = np.linspace(0.0, s[-1], ile)
    f = PchipInterpolator(s, np.column_stack([P, a, b]))(t)
    return [_r(list(q[:3])) for q in f], _r(list(f[:, 3])), _r(list(f[:, 4]))


def loft(siatka, punkty, a, b, ton, n=2.0, segm=16, szer=(1, 0, 0), konce=("kopula", "kopula"), kopula=0.9,
         tony=None, ile=0, **kw):
    if ile:
        punkty, a, b = gesto(punkty, a, b, ile)
    cz = {"typ": "loft", "siatka": siatka, "punkty": [list(p) for p in punkty], "a": a, "b": b, "n": n, "segm": segm,
          "szer": list(szer), "konce": list(konce), "kopula": kopula, "ton": ton, "tony": tony or []}
    cz.update(kw)
    return cz


def stozek(siatka, p0, p1, r0, ton, r1=0.012, segm=8, tony=None, srodek=None, **kw):
    """Kieł, pazur, kolec: stożek od p0 (nasada, zaokrąglona) do szpica p1; `srodek` = punkt wygięcia (opcjonalny)."""
    pts = [p0, p1] if srodek is None else [p0, srodek, p1]
    rr = [r0, r1] if srodek is None else [r0, r0 * 0.62, r1]
    return loft(siatka, pts, rr, rr, ton, segm=segm, konce=("kopula", "szpic"), kopula=0.5, tony=tony,
                ile=7 if srodek is not None else 0, **kw)


def kula(siatka, srodek, r, ton, skala=(1, 1, 1), rot=(0, 0, 0), segm=14, n=8, tony=None, kropki=None, **kw):
    prof = [[0.0, -r]] + [[_r(r * math.sin(math.pi * i / n)), _r(-r * math.cos(math.pi * i / n))]
                          for i in range(1, n)] + [[0.0, r]]
    cz = {"typ": "obrot", "siatka": siatka, "profil": prof, "srodek": list(srodek), "skala": list(skala),
          "rot": list(rot), "segm": segm, "ton": ton, "tony": tony or [], "kropki": kropki or []}
    cz.update(kw)
    return cz


def klejnot(siatka, srodek, r, h, ton, segm=6, skala=(1, 1, 1), rot=(0, 0, 0), pas=0.35, **kw):
    """Kryształ: dwa ostrosłupy z pasem (profil obrotowy o `segm` ścianach), oś wzdłuż Y przed obrotem."""
    prof = [[0.0, -h], [r, -h * pas], [r, h * pas], [0.0, h]]
    cz = {"typ": "obrot", "siatka": siatka, "profil": prof, "srodek": list(srodek), "skala": list(skala),
          "rot": list(rot), "segm": segm, "ton": ton, "tony": [], "bez_decymacji": True}
    cz.update(kw)
    return cz


def lustro(cz):
    """Kopia części odbita w X (druga strona kota)."""
    c = json.loads(json.dumps(cz))
    if c["typ"] == "loft":
        c["punkty"] = [[-p[0], p[1], p[2]] for p in c["punkty"]]
    else:
        c["srodek"] = [-c["srodek"][0], c["srodek"][1], c["srodek"][2]]
        r = c.get("rot", [0, 0, 0])
        c["rot"] = [r[0], -r[1], -r[2]]
        for k in c.get("kropki", []):
            if "kier" in k:
                k["kier"] = [-k["kier"][0], k["kier"][1], k["kier"][2]]
    return c


def obie(cz):
    return [cz, lustro(cz)]


def luski(pierscienie, segm, kom_s=4, kom_r=3, ciemny="ld", jasny="lj"):
    """Reguły tonów dla loftu o `pierscienie` pierścieniach (równo rozłożonych) i `segm` segmentach: łuski w cegiełkę —
    komórka kom_s × kom_r ścian, dolne rogi ciemne (zaokrąglony dół łuski), środek górnego rzędu jasny (połysk)."""
    reguly = []
    kw = 360.0 / segm
    for i in range(pierscienie - 1):
        t = i / float(pierscienie - 1)
        rzad, ri = divmod(i, kom_r)
        for j in range(segm):
            jj = (j + (kom_s // 2 if rzad % 2 else 0)) % kom_s
            ton = None
            if ri == kom_r - 1 and jj in (0, kom_s - 1):
                ton = ciemny
            elif ri == 0 and 0 < jj < kom_s - 1:
                ton = jasny
            if ton:
                reguly.append({"t": [t - 1e-4, t + 1e-4], "kat": [j * kw + 0.1, (j + 1) * kw - 0.1], "bez_konca": True,
                               "ton": ton})
    return reguly


def superelipsa_z(x, a, b, n):
    """Głębokość z ≥ 0 punktu superelipsy |x/a|^n + |z/b|^n = 1 i normalna (nx, nz) w płaszczyźnie przekroju."""
    c = min(0.9995, abs(x) / a)
    z = b * (1.0 - c ** n) ** (1.0 / n)
    nx = math.copysign(c ** (n - 1) / a, x)
    nz = (z / b) ** (n - 1) / b
    d = math.hypot(nx, nz) or 1.0
    return z, nx / d, nz / d


# =========================================================================== opis zestawu -> Blender
def opis_zestawu(zestaw):
    _dolacz()
    return ZESTAWY[zestaw]()


def _blender(opis, tmp):
    from swiat.postacie import bronie_gladkie as BG
    stary = BG.SKRYPT_BLENDERA
    BG.SKRYPT_BLENDERA = SKRYPT
    try:
        BG.blender(opis, tmp)
    finally:
        BG.SKRYPT_BLENDERA = stary


def ruch(punkt, os_=(0, 1, 0), predkosc=0.0, kat=0.0, okres=2.5, faza=0.0, unos=None, unos_okres=2.5, rodzic=None,
         bieg_kat=None, bieg_okres=None, odchyl=0.0):
    """Ruch siatki (pole „ruch” w opisie siatki) — gra go StrojeKotaSiatki (pętla klienta), podgląd: polecenie film.
    Obrót wokół `punkt` i osi `os_` (ŚWIAT kota w spoczynku, jak części): kąt(t) = predkosc·t + kat·sin(2π(t/okres +
    faza)) [°/s, °, s, 0–1]. Krążenie = stała `predkosc` wokół punktu poza siatką; kołysanie = sam `kat`. `unos` =
    wektor amplitudy unoszenia (studa, okres `unos_okres`). `rodzic` = nazwa innej ruchomej siatki przedmiotu na tej
    samej kości, której ruch składa się z własnym (człony szala). Siatka ruchoma nie może mieć „para”.
    Ruch zależny od biegu kota (Paweł 4.12: „machanie zależne od ruchu”): `bieg_kat` i `bieg_okres` = amplituda
    i okres kołysania przy pełnej prędkości, `odchyl` = stałe odchylenie (°) przy pełnej prędkości (szal ciągnie się
    za kotem). Gra miesza je z wartościami spoczynku według prędkości kości (0–1); kontrola i film: parametr `bieg`."""
    d = math.sqrt(sum(float(v) ** 2 for v in os_)) or 1.0
    r = {"punkt": _r(list(punkt)), "os": _r([float(v) / d for v in os_], 5), "predkosc": float(predkosc),
         "kat": float(kat), "okres": float(okres), "faza": float(faza)}
    if unos:
        r["unos"], r["unos_okres"] = _r(list(unos)), float(unos_okres)
    if rodzic:
        r["rodzic"] = rodzic
    if bieg_kat is not None:
        r["bieg_kat"] = float(bieg_kat)
    if bieg_okres is not None:
        r["bieg_okres"] = float(bieg_okres)
    if odchyl:
        r["odchyl"] = float(odchyl)
    return r


def kat_i_okres(r, bieg=0.0):
    """Amplituda (°) i okres (s) kołysania przy prędkości `bieg` (0 = kot stoi, 1 = pełny bieg)."""
    kat, okres = r.get("kat", 0.0), r.get("okres", 2.5)
    return kat + (r.get("bieg_kat", kat) - kat) * bieg, okres + (r.get("bieg_okres", okres) - okres) * bieg


def ma_bieg(r):
    return bool(r) and any(k in r for k in ("bieg_kat", "bieg_okres", "odchyl"))


def macierz_ruchu(r, t, srodek=(0.0, 0.0, 0.0), bieg=0.0):
    """Macierz 4×4 ruchu w chwili t (s) w układzie o początku w `srodek` (świat: (0, 0, 0); układ kości: środek
    klocka kości). Ten sam wzór co StrojeKotaSiatki.macierzRuchu i zbroje_gladkie_blender._macierz_ruchu."""
    import numpy as np
    kat = math.radians(r.get("predkosc", 0.0)) * t
    amp, okres = kat_i_okres(r, bieg)
    if amp:
        kat += math.radians(amp) * math.sin(2 * math.pi * (t / okres + r.get("faza", 0.0)))
    kat += math.radians(r.get("odchyl", 0.0)) * bieg
    k = np.array(r["os"], float)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    R = np.eye(3) + math.sin(kat) * K + (1 - math.cos(kat)) * (K @ K)
    p = np.array(r["punkt"], float) - np.array(srodek, float)
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = p - R @ p
    if r.get("unos"):
        M[:3, 3] += np.array(r["unos"], float) * math.sin(2 * math.pi * t / r.get("unos_okres", 2.5))
    return M


def ruch_siatki(prz, nazwa, t, srodek=None, bieg=0.0):
    """Złożony ruch siatki `nazwa` (łańcuch rodziców) w chwili t — macierz 4×4 w układzie środka klocka jej kości."""
    import numpy as np
    opis = prz["siatki"][nazwa]
    s = opis["srodek"] if srodek is None else srodek
    M, n, ile = np.eye(4), nazwa, 0
    while n and ile < 5:
        r = prz["siatki"][n].get("ruch")
        if not r:
            break
        M = macierz_ruchu(r, t, s, bieg) @ M
        n, ile = r.get("rodzic"), ile + 1
    return M


def _uzupelnij(prz):
    """Środki klocków kości i domyślne ujęcia przedmiotu."""
    sr = srodki()
    for nazwa, opis in prz["siatki"].items():
        opis["srodek"] = sr[opis["kosc"]]
        r = opis.get("ruch")
        if r:
            if opis.get("para"):
                raise ValueError("%s/%s: siatka ruchoma nie może mieć pary" % (prz["id"], nazwa))
            rodzic = r.get("rodzic")
            if rodzic and (prz["siatki"].get(rodzic) or {}).get("kosc") != opis["kosc"]:
                raise ValueError("%s/%s: rodzic ruchu musi być siatką na tej samej kości" % (prz["id"], nazwa))
    prz.setdefault("ujecia", [{"nazwa": "czesc", "kamera": (0.55, 0.3, 1.0)}])
    return prz


KADRY = {"przod": (0.0, 0.1, 1.0), "bok": (1.0, 0.1, 0.06), "tyl": (-0.4, 0.16, -1.0), "bohater": (0.5, 0.16, 1.0),
         "tyl34": (0.6, 0.22, -1.0)}
# plansza: (rasa, klip, kadr)
UJECIA_KOTA = (("czlowiek", "idle", "przod"), ("czlowiek", "idle", "bok"), ("czlowiek", "idle", "tyl"),
               ("czlowiek", "atak", "bohater"), ("ork", "idle", "bohater"), ("ork", "atak", "tyl34"),
               ("elf", "idle", "bohater"), ("demon", "idle", "tyl34"))


def _kot(rasa, zestaw, tmp):
    """Pakiet biblioteki z kotem rasy przygotowanym pod zbroję (osłony uszu i schowane włosy, gdy zestaw ma hełm)."""
    from swiat.postacie import pula_wojownika_stroje as S
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    wpisy = []
    for prz in zestaw["przedmioty"]:
        wpisy.append({"uszy": prz.get("uszy"), "ukrywa": prz.get("ukrywa"), "zakrywa": prz.get("zakrywa"), "bryly": []})
    p = S.postac_w_stroju(rasa, wpisy, "kot_%s_%s" % (rasa, zestaw["id"]), "Kot %s w zbroi" % rasa)
    pak = os.path.join(tmp, "kot_%s.json" % rasa)
    zapisz_json(pakiet([p]), pak)
    return p, pak


def buduj(zestaw_id, tmp, koty=True):
    z = opis_zestawu(zestaw_id)
    os.makedirs(WYNIK, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    prz = [_uzupelnij(p) for p in z["przedmioty"]]
    _blender({"wyj": WYNIK, "tmp": tmp, "zbroje": [{k: v for k, v in p.items() if k != "efekty"} for p in prz]}, tmp)
    with open(os.path.join(tmp, "zbroje_wynik.json"), encoding="utf-8") as f:
        wynik = json.load(f)
    for p in prz:
        shutil.copyfile(os.path.join(tmp, p["id"] + "_czesc.png"), os.path.join(CACHE, p["id"] + "_czesc.png"))
        if p.get("efekty"):
            with open(os.path.join(WYNIK, p["id"] + "_efekty.json"), "w", encoding="utf-8", newline="\n") as f:
                json.dump(p["efekty"], f, ensure_ascii=False, indent=1)
    with open(os.path.join(WYNIK, zestaw_id + "_trojkaty.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({i: w["trojkaty"] for i, w in wynik.items()}, f, ensure_ascii=False, indent=1)
    if koty:
        rendery_kota(z, prz, tmp)
    return wynik


def rendery_kota(z, prz, tmp, ujecia=UJECIA_KOTA):
    zbroje = [{"glb": os.path.join(WYNIK, p["id"] + ".glb"), "siatki": p["siatki"]} for p in prz]
    paki, koty = {}, []
    for rasa, klip, kadr in ujecia:
        if rasa not in paki:
            paki[rasa] = _kot(rasa, z, tmp)
        p, pak = paki[rasa]
        kl = next(k for k in p.klipy if k.nazwa == klip)
        klatka = 0 if klip == "idle" else int(round(kl.dlugosc * z.get("chwila_ataku", 0.45)))
        koty.append({"plik_pakietu": pak, "id_modelu": p.id, "zbroje": zbroje, "klip": klip, "klatka": klatka,
                     "kierunek": KADRY[kadr], "tmp": tmp, "rozmiar": 760,
                     "wyj": os.path.join(CACHE, "%s_kot_%s_%s_%s.jpg" % (z["id"], rasa, klip, kadr))})
    _blender({"wyj": WYNIK, "tmp": tmp, "koty": koty}, tmp)
    return [k["wyj"] for k in koty]


def film(zestaw_id, tmp, rasa="czlowiek", kadr="bohater", rozmiar=640, fps=30):
    """Krótki film z Blendera: kot w całej zbroi — spoczynek, chód, atak. Części Swiec_* pulsują, między zaczepami
    Efekt_Luk* migają łuki (podgląd tego, co w grze robi klient efektów; cząsteczki i obwódka są tylko w Roblox)."""
    import subprocess
    z = opis_zestawu(zestaw_id)
    prz = [_uzupelnij(p) for p in z["przedmioty"]]
    zbroje = [{"glb": os.path.join(WYNIK, p["id"] + ".glb"), "siatki": p["siatki"]} for p in prz]
    p, pak = _kot(rasa, z, tmp)
    dl = {k.nazwa: k.dlugosc for k in p.klipy}
    krok = 30.0 / fps
    # dwa przebiegi spoczynku na początku: części ruchome (krążenie, kołysanie) widać najlepiej, gdy kot stoi
    sek = [["idle", 0, dl["idle"], krok], ["idle", krok, min(dl["idle"], 44), krok],
           ["chod", 0, dl["chod"], krok], ["chod", krok, dl["chod"], krok],
           ["atak", 0, dl["atak"], krok], ["idle", 0, 10, krok], ["atak", 0, dl["atak"], krok],
           ["idle", 0, min(dl["idle"], 30), krok]]
    luki = []
    for q in prz:
        zacz = (q.get("efekty") or {}).get("zaczepy") or {}
        glowna = q.get("glowna") or next(n for n, o in q["siatki"].items() if not o.get("neon"))
        i = 0
        while "Efekt_Luk%d" % i in zacz and "Efekt_Luk%d" % (i + 1) in zacz:
            a, b = zacz["Efekt_Luk%d" % i]["pos"], zacz["Efekt_Luk%d" % (i + 1)]["pos"]
            dlug = sum((a[j] - b[j]) ** 2 for j in range(3)) ** 0.5
            luki.append({"kosc": q["siatki"][glowna]["kosc"], "p0": a, "p1": b, "rozrzut": min(0.22, 0.11 * dlug)})
            i += 2
    klatki = os.path.join(tmp, "film_%s_%s" % (zestaw_id, kadr))
    os.makedirs(klatki, exist_ok=True)
    _blender({"wyj": WYNIK, "tmp": tmp, "filmy": [{
        "plik_pakietu": pak, "id_modelu": p.id, "zbroje": zbroje, "tmp": tmp, "wyj": klatki, "sekwencja": sek,
        "luki": luki, "kierunek": KADRY[kadr], "rozmiar": rozmiar, "fps": fps, "margines": 1.16}]}, tmp)
    wyj = os.path.join(WYNIK, "%s_film_%s.mp4" % (zestaw_id, kadr))
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", str(fps), "-i",
                    os.path.join(klatki, "klatka_%04d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21",
                    "-movflags", "+faststart", wyj], check=True)
    print("film:", wyj, "%.1f MB" % (os.path.getsize(wyj) / 1e6))
    return wyj


# =========================================================================== kontrola przenikania (numpy)
def _siatki(prz):
    with open(os.path.join(WYNIK, prz["id"] + "_siatki.json"), encoding="utf-8") as f:
        return json.load(f)


def _probki(v, f, krok=0.03):
    """Próbki powierzchni siatki (punkty + normalne ścian): wierzchołki trójkątów, środki i punkty wnętrza co ~krok."""
    import numpy as np
    V = np.asarray(v, float)
    F = np.asarray(f, int)
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    N = np.cross(B - A, C - A)
    pole = np.linalg.norm(N, axis=1)
    N = N / np.maximum(pole, 1e-12)[:, None]
    pts, nrm = [], []
    ile = np.clip(np.ceil(np.sqrt(pole / 2.0) / krok).astype(int), 1, 6)
    for k in range(1, 7):
        m = ile == k
        if not m.any():
            continue
        for i in range(k + 1):
            for j in range(k + 1 - i):
                u, w = (i + 0.33) / (k + 1.0), (j + 0.33) / (k + 1.0)
                if u + w >= 1.0:
                    continue
                pts.append(A[m] + (B[m] - A[m]) * u + (C[m] - A[m]) * w)
                nrm.append(N[m])
    return np.concatenate(pts), np.concatenate(nrm)


def _skladowe(v, f):
    """Spójne składowe siatki: lista tablic indeksów trójkątów (każda część — loft, kieł, róg — to osobna bryła)."""
    import numpy as np
    rodzic = list(range(len(v)))

    def znajdz(a):
        while rodzic[a] != a:
            rodzic[a] = rodzic[rodzic[a]]
            a = rodzic[a]
        return a
    for a, b, c in f:
        ra, rb, rc = znajdz(a), znajdz(b), znajdz(c)
        rodzic[rb] = ra
        rodzic[rc] = ra
    grupy = {}
    for i, t in enumerate(f):
        grupy.setdefault(znajdz(t[0]), []).append(i)
    return [np.array(g, int) for g in grupy.values()]


def _nawiniecia(Q, T):
    """Liczba nawinięć trójkątów T (m×3×3) wokół punktów Q: ≈ 1 w środku zamkniętej bryły, ≈ 0 na zewnątrz."""
    import numpy as np
    w = np.zeros(len(Q))
    for j, q in enumerate(Q):
        a, b, c = T[:, 0] - q, T[:, 1] - q, T[:, 2] - q
        la, lb, lc = (np.linalg.norm(x, axis=1) for x in (a, b, c))
        licz = np.einsum("ij,ij->i", a, np.cross(b, c))
        mian = (la * lb * lc + np.einsum("ij,ij->i", a, b) * lc + np.einsum("ij,ij->i", b, c) * la
                + np.einsum("ij,ij->i", c, a) * lb)
        w[j] = 2.0 * np.arctan2(licz, mian).sum() / (4.0 * np.pi)
    return w


class Powloka:
    """Siatka przedmiotu w układzie środka klocka kości. Siatka to kilka zamkniętych brył, które na siebie nachodzą,
    więc głębokość punktu liczymy w każdej bryle osobno i bierzemy największą (suma brył)."""

    def __init__(self, nazwa, kosc, v, f, odbicie=None):
        import numpy as np
        from scipy.spatial import cKDTree
        self.nazwa, self.kosc = nazwa, kosc
        V = np.array(v, float)
        F = np.array(f, int)
        if odbicie == "y180":
            V = V * np.array([-1.0, 1.0, -1.0])            # obrót o 180° wokół Y (kolejność wierzchołków bez zmian)
        self.bryly = []
        for g in _skladowe(v, f):
            P, N = _probki(V, F[g])
            self.bryly.append((cKDTree(P), P, N, P.min(axis=0) - 0.02, P.max(axis=0) + 0.02, V[F[g]]))
        self.promien = float(np.linalg.norm(V, axis=1).max())

    def glebokosc(self, Q, potwierdz=False):
        """Przybliżona głębokość punktów Q w sumie brył: > 0 w środku, < 0 = odległość do najbliższej bryły.
        Znak z normalnej najbliższej próbki myli się daleko od bryły (najbliższa próbka bywa na wewnętrznej ściance
        zrośniętych części), dlatego `potwierdz` sprawdza trafienia liczbą nawinięć (suma kątów bryłowych) od
        najgłębszego do pierwszego potwierdzonego; punkty poza bryłami mają wtedy −9 (nie odległość)."""
        import numpy as np
        wyn = np.full(len(Q), -9.0)
        if potwierdz:
            # Karol 22.12 (zadanie: Góry — kontrola setu z setkami brył trwała godzinę): wołającemu wystarcza największa
            # DODATNIA głębokość, a w bryle może leżeć tylko punkt z jej skrzynki — resztę pomijamy bez szukania sąsiada.
            # Każde trafienie ponad 0,05 potwierdza liczba nawinięć (dawniej dopiero ponad 0,2 — stąd fałszywe 0,20).
            for drzewo, P, N, lo, hi, T in self.bryly:
                w = np.nonzero(np.all((Q >= lo) & (Q <= hi), axis=1))[0]
                if not len(w):
                    continue
                d, i = drzewo.query(Q[w])
                g = -np.einsum("ij,ij->i", Q[w] - P[i], N[i])
                x = np.where(g > 0, np.minimum(g, d), -d)
                for j in np.argsort(-x):
                    if x[j] <= 0.05 or abs(_nawiniecia(Q[w[j]:w[j] + 1], T)[0]) >= 0.5:
                        break
                    x[j] = -0.1
                wyn[w] = np.maximum(wyn[w], x)
            return wyn
        for drzewo, P, N, lo, hi, T in self.bryly:
            d, i = drzewo.query(Q)
            g = -np.einsum("ij,ij->i", Q - P[i], N[i])
            x = np.where(g > 0, np.minimum(g, d), -d)
            wyn = np.maximum(wyn, x)
        return wyn


def druga_kosc(kosc):
    return "Right" + kosc[4:] if kosc.startswith("Left") else kosc


def powloki(prz):
    """Lista powłok przedmiotu: każda siatka na swojej kości, siatki parzyste na obu."""
    dane = _siatki(prz)
    wynik = []
    for nazwa, opis in prz["siatki"].items():
        if nazwa not in dane:
            continue
        s = dane[nazwa]
        wynik.append(Powloka(prz["id"] + "/" + nazwa, opis["kosc"], s["v"], s["f"]))
        if opis.get("para"):
            wynik.append(Powloka(prz["id"] + "/" + nazwa + " (P)", druga_kosc(opis["kosc"]), s["v"], s["f"],
                                 odbicie=opis["para"]))
    return wynik


def kontrola(zestaw_id, klipy=True, krok_klatek=3, wypisz=True):
    """Przenikanie zbroi i ciała na 7 rasach — trzy miary (jak pula_wojownika_stroje.kontrola, ale dla siatek):

    POKRYCIE: pole „okrywa” przedmiotu = obszary klocka-rdzenia kości (skrzynki względem środka klocka), które bryła
    zbroi ma mieć W ŚRODKU (wierzch i tył głowy pod hełmem, biodra pod pasem, bark pod naramiennikiem). Wynik =
    najmniejszy zapas (stud); ujemny = róg klocka wystaje przez zbroję. Klocki kości z „zakrywa” gra chowa.
    SPOCZYNEK: detal ciała na tej samej kości co siatka (wąsy, kły, rogi, łaty; uszy = głowa), który jest częściowo
    w bryle zbroi i częściowo widoczny: min(głębokość, wysunięcie) > 0,06. Rogi i aureola rasy są zamierzone;
    pole „przechodzi” przedmiotu wymienia klocki, które z założenia wychodzą spod zbroi (ramię spod naramiennika,
    nasada ogona spod pasa); płaskie wzory na skórze (pręgi, łaty) chowają się pod zbroją razem z klockiem.
    RUCH: klocek innej kości (ramię, udo, ogon) w bryle zbroi w klipach świata, ponad spoczynek i ponad to, jak
    głęboko ten sam klocek wchodzi w gołe ciało tej kości (strój ma nie pogarszać) — miara informacyjna; zbroje
    z klocków przyjęto z wynikami do 0,15–0,16 studa (głównie ogon)."""
    import numpy as np
    from swiat.postacie import pula_wojownika_stroje as S
    z = opis_zestawu(zestaw_id)
    prz = [_uzupelnij(p) for p in z["przedmioty"]]
    pw = [x for p in prz for x in powloki(p)]
    ukrywa = [w for p in prz for w in (p.get("ukrywa") or ())]
    ma_uszy = any(p.get("uszy") for p in prz)
    zakryte = {k for p in prz for k in (p.get("zakrywa") or ())}
    przechodzi = [w for p in prz for w in (p.get("przechodzi") or ())]
    sr = {k: np.array(v, float) for k, v in srodki().items()}
    wynik = {"pokrycie": {}, "spoczynek": {}, "ruch": {}}

    def glowa(k):
        return "Head" if k in ("LeftEar", "RightEar") else k
    for rasa in S.RASY:
        p, wszystkie, _stroj = S.scena(rasa, [])
        rdzen = S._rdzen(wszystkie)
        cialo = [b for b in wszystkie if not (b["kosc"] == "Head" and S._wzorzec(b["n"], ukrywa))
                 and not (ma_uszy and b["kosc"] in ("LeftEar", "RightEar")) and b["kosc"] not in zakryte]
        W0 = S.KM._fk(p, {})
        pkt = [S._punkty(b) for b in cialo]
        swiat0 = [S._swiat(W0, b["kosc"], Q) for b, Q in zip(cialo, pkt)]
        # --- pokrycie
        pokr = []
        for pr in prz:
            for kosc, lo, hi in pr.get("okrywa", ()):
                for strona in ((kosc, 1.0),) + (((druga_kosc(kosc), -1.0),) if kosc.startswith("Left") else ()):
                    k, zn = strona
                    b = rdzen.get(k)
                    moje = [O for O in pw if O.kosc == k]
                    if b is None or not moje:
                        continue
                    Qc = S._swiat(W0, k, S._punkty(b, 0.05)) - sr[k]
                    x = Qc[:, 0] * zn
                    m = ((x >= lo[0]) & (x <= hi[0]) & (Qc[:, 1] >= lo[1]) & (Qc[:, 1] <= hi[1])
                         & (Qc[:, 2] >= lo[2]) & (Qc[:, 2] <= hi[2]))
                    if not m.any():
                        continue
                    g = np.max([O.glebokosc(Qc[m]) for O in moje], axis=0)
                    pokr.append((pr["id"], k, round(float(g.min()), 3)))
        wynik["pokrycie"][rasa] = pokr
        # --- spoczynek: detale tej samej kości
        zle = []
        for b, Qw in zip(cialo, swiat0):
            r = rdzen.get(glowa(b["kosc"]))
            if r is b or S._wzorzec(b["n"], przechodzi):
                continue
            moje = [O for O in pw if O.kosc == glowa(b["kosc"])]
            if not moje:
                continue
            if r is not None and glowa(b["kosc"]) == b["kosc"]:
                # płaski wzór na skórze (pręga, mordka, łata, powieka): nie wystaje z klocka-rdzenia ponad próg, więc
                # nie może wystawać ze zbroi bardziej niż sam klocek
                if float((-S._glebokosc(r, S._lokalnie(W0, b["kosc"], Qw))).max()) <= S.PROG:
                    continue
            G = np.array([O.glebokosc(Qw - sr[O.kosc]) for O in moje])
            unia = G.max(axis=0)
            if unia.max() <= S.PROG or not (unia <= 0).any():
                continue
            x = min(float(unia.max()), float((-unia[unia <= 0]).max()))
            if x > S.PROG:
                rodzaj = "zamierzone" if S._wzorzec(b["n"], S.ZAMIERZONE) else "spoczynek"
                zle.append((rodzaj, b["kosc"] + "/" + b["n"], moje[int(G.max(axis=1).argmax())].nazwa, round(x, 3)))
        wynik["spoczynek"][rasa] = zle
        if not klipy:
            continue
        # --- ruch: klocki innych kości w bryle zbroi
        rdz_np = {k: b for k, b in rdzen.items()}

        def glebokosci(W, swiaty, golas=False):
            g = {}
            for O in pw:
                R, t = W[O.kosc]
                R = np.array(R, float)
                c = R @ (sr[O.kosc] - np.array(W0[O.kosc][1], float)) + np.array(t, float)
                for bi, (b, Qw) in enumerate(zip(cialo, swiaty)):
                    if glowa(b["kosc"]) == O.kosc:
                        continue
                    if np.linalg.norm(Qw - c, axis=1).min() > O.promien + 0.05:
                        continue
                    x = float(O.glebokosc((Qw - c) @ R, potwierdz=True).max())
                    if x <= 0:
                        continue
                    if golas:
                        r = rdz_np.get(O.kosc)
                        if r is not None and r is not b:
                            x -= max(0.0, float(S._glebokosc(r, S._lokalnie(W, O.kosc, Qw)).max()))
                    if x > 0:
                        g[(O.nazwa, bi)] = x
            return g
        g0 = glebokosci(W0, swiat0)
        ruch = {}
        for kl in p.klipy:
            if kl.nazwa not in S.KLIPY + ("atak",):
                continue
            for f in range(0, kl.dlugosc + 1, krok_klatek):
                W = S.KM._fk(p, S.KM._poza_klatki(p, kl, f))
                sw = [S._swiat(W, b["kosc"], Q) for b, Q in zip(cialo, pkt)]
                for (on, bi), x in glebokosci(W, sw, golas=True).items():
                    nad = x - g0.get((on, bi), 0.0)
                    if nad > S.PROG:
                        klucz = (on, cialo[bi]["kosc"] + "/" + cialo[bi]["n"])
                        if nad > ruch.get(klucz, (0, ""))[0]:
                            ruch[klucz] = (round(nad, 3), "%s:%d" % (kl.nazwa, f))
        wynik["ruch"][rasa] = sorted(((k[0], k[1], v[0], v[1]) for k, v in ruch.items()), key=lambda r: -r[2])
    if wypisz:
        for rasa in S.RASY:
            pk = wynik["pokrycie"][rasa]
            sp = [r for r in wynik["spoczynek"][rasa] if r[0] != "zamierzone"]
            zam = [r for r in wynik["spoczynek"][rasa] if r[0] == "zamierzone"]
            ru = wynik["ruch"].get(rasa, [])
            najm = min(pk, key=lambda r: r[2]) if pk else None
            print("%-12s pokrycie: %s | spoczynek: %s%s | ruch: %s" % (
                rasa, ("najmniejszy zapas %+.3f (%s %s)" % (najm[2], najm[0].split("_")[-1], najm[1])) if najm else "-",
                "czysto" if not sp else sp, (" (zamierzone: %d)" % len(zam)) if zam else "",
                ("najwięcej %.2f %s <- %s @ %s, %d par" % (ru[0][2], ru[0][0].split("/")[-1], ru[0][1], ru[0][3],
                                                           len(ru))) if ru else "0"))
    wynik["ruchome"] = kontrola_ruchomych(zestaw_id, klipy=klipy, krok_klatek=krok_klatek, wypisz=wypisz)
    with open(os.path.join(WYNIK, zestaw_id + "_kontrola.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(wynik, f, ensure_ascii=False, indent=1)
    return wynik


# =========================================================================== kontrola części ruchomych
def _chwile(r, ile=24):
    """Chwile próbkowania ruchu: pełny obrót przy samym krążeniu, inaczej rozrzucone po 40 s (złoty podział)."""
    if r.get("predkosc") and not r.get("kat") and not r.get("rodzic") and not r.get("unos"):
        T = 360.0 / abs(r["predkosc"])
        return [T * i / ile for i in range(ile)]
    return [0.0] + [((i * 0.6180339887) % 1.0) * 40.0 for i in range(1, ile)]


def _glebokosc_pewna(O, Q):
    """Głębokość punktów Q w sumie brył powłoki O, każdy dodatni wynik potwierdzony: punkt musi leżeć w skrzynce
    bryły i mieć liczbę nawinięć ≥ 0,5 (znak z normalnej najbliższej próbki myli się daleko od bryły)."""
    import numpy as np
    wyn = np.full(len(Q), -9.0)
    for drzewo, P, N, lo, hi, T in O.bryly:
        d, i = drzewo.query(Q)
        g = -np.einsum("ij,ij->i", Q - P[i], N[i])
        x = np.where(g > 0, np.minimum(g, d), -d)
        m = x > 0
        if m.any():
            wb = m & np.all((Q >= lo) & (Q <= hi), axis=1)
            x[m & ~wb] = -d[m & ~wb]
            idx = np.where(wb)[0]
            if len(idx):
                zle = np.abs(_nawiniecia(Q[idx], T)) < 0.5
                x[idx[zle]] = -d[idx[zle]]
        wyn = np.maximum(wyn, x)
    return wyn


def _dodatnia_pewna(O, Q):
    """max(_glebokosc_pewna, 0) — ten sam wynik, ale każda bryła liczy tylko punkty ze swojej skrzynki (22.12.2026)."""
    import numpy as np
    wyn = np.zeros(len(Q))
    for drzewo, P, N, lo, hi, T in O.bryly:
        w = np.nonzero(np.all((Q >= lo) & (Q <= hi), axis=1))[0]
        if not len(w):
            continue
        d, i = drzewo.query(Q[w])
        x = np.minimum(-np.einsum("ij,ij->i", Q[w] - P[i], N[i]), d)
        idx = np.nonzero(x > wyn[w])[0]
        if len(idx):
            idx = idx[np.abs(_nawiniecia(Q[w[idx]], T)) >= 0.5]
            wyn[w[idx]] = np.maximum(wyn[w[idx]], x[idx])
    return wyn


def _najglebsza_pewna(O, Q, prog):
    """max(_glebokosc_pewna(O, Q)), jeśli jest większe od `prog`, inaczej `prog` — bryły i punkty, które po odległości od
    skrzynki nie mogą przebić dotychczasowego wyniku, są pomijane (22.12.2026: kontrola setów z setkami brył)."""
    import numpy as np
    for drzewo, P, N, lo, hi, T in O.bryly:
        d = np.linalg.norm(np.maximum(np.maximum(lo - Q, Q - hi), 0.0), axis=1)
        w = np.nonzero((-d > prog) if prog < 0 else (d <= 0))[0]
        if not len(w):
            continue
        q = Q[w]
        od, i = drzewo.query(q)
        g = -np.einsum("ij,ij->i", q - P[i], N[i])
        x = np.where((g > 0) & (d[w] <= 0), np.minimum(g, od), -od)
        for j in np.argsort(-x):
            if x[j] <= prog:
                break
            if x[j] > 0 and abs(_nawiniecia(q[j:j + 1], T)[0]) < 0.5:
                prog = max(prog, float(-od[j]))
                continue
            prog = float(x[j])
            break
    return prog


def kontrola_ruchomych(zestaw_id, klipy=True, krok_klatek=3, wypisz=True, tylko=None, rasy=None):
    """Części ruchome (pole „ruch” siatki) w całym zakresie ruchu — trzy miary (studa):

    CIAŁO: największa głębokość bryły ciała kota w części ruchomej, kot w spoczynku, 7 ras. Ujemna = zapas. Uszy
    liczone gołe (osłony uszu z gry są o 16% większe — zapas ma to pokrywać).
    ZBROJA: o ile głębiej niż w modelu punkt części ruchomej wchodzi w inną siatkę zestawu (część wyrastająca
    z hełmu siedzi w nim z założenia; człony jednego łańcucha pomijane).
    KLIPY: największa głębokość klocka innej kości (łapa przy głowie, ogon) w części ruchomej w klipach świata.
    Część zależna od biegu: spoczynek i idle przy biegu 0, klipy ruchu przy biegu 1, atak przy obu.
    tylko = początki nazw siatek do sprawdzenia, rasy = podzbiór ras (szybka próba przy strojeniu kształtu)."""
    import numpy as np
    from swiat.postacie import pula_wojownika_stroje as S
    z = opis_zestawu(zestaw_id)
    prz = [_uzupelnij(p) for p in z["przedmioty"]]
    sr = {k: np.array(v, float) for k, v in srodki().items()}
    wszystkie = [(p, O) for p in prz for O in powloki(p)]
    ruchome = []
    for p in prz:
        for nazwa, opis in p["siatki"].items():
            if opis.get("ruch") and (not tylko or nazwa.startswith(tuple(tylko))):
                O = next((o for _p, o in wszystkie if o.nazwa == p["id"] + "/" + nazwa), None)
                if O is not None:
                    ruchome.append((p, nazwa, O))
    wynik = {}
    if not ruchome:
        return wynik
    ukrywa = [w for p in prz for w in (p.get("ukrywa") or ())]
    zakryte = {k for p in prz for k in (p.get("zakrywa") or ())}

    def glowa(k):
        return "Head" if k in ("LeftEar", "RightEar") else k

    def lancuch(p, nazwa):
        n, w = nazwa, set()
        while n:
            w.add(n)
            n = (p["siatki"][n].get("ruch") or {}).get("rodzic")
        return w

    def w_czesci(O, M, Q, dotad):
        """Największa głębokość punktów Q (układ środka kości) w części O przesuniętej ruchem M, nie mniej niż `dotad`."""
        Qm = (Q - M[:3, 3]) @ M[:3, :3]
        m = np.linalg.norm(Qm, axis=1) <= O.promien + 0.3
        if not m.any():
            return None
        return _najglebsza_pewna(O, Qm[m], dotad)

    for p, nazwa, O in ruchome:
        wynik[O.nazwa] = {"cialo": [-9.0, "", "", 0.0], "zbroja": [0.0, "", 0.0], "klipy": [-9.0, "", "", ""]}
    # --- zbroja: punkty części ruchomej w innych siatkach zestawu (kot w spoczynku)
    for p, nazwa, O in ruchome:
        P = np.concatenate([b[1] for b in O.bryly])
        moje = lancuch(p, nazwa)
        for p2, O2 in wszystkie:
            n2 = O2.nazwa.split("/", 1)[1].replace(" (P)", "")
            if O2 is O or (p2 is p and (n2 in moje or nazwa in lancuch(p2, n2))):
                continue
            r2 = p2["siatki"][n2].get("ruch") if not O2.nazwa.endswith("(P)") else None
            d0 = None
            biegi = (0.0, 1.0) if any(ma_bieg(p["siatki"][x].get("ruch")) for x in moje) else (0.0,)
            for t, bieg in [(t, b) for b in biegi for t in _chwile(p["siatki"][nazwa]["ruch"], 36 if r2 else 24)]:
                M = ruch_siatki(p, nazwa, t, bieg=bieg)
                Pw = P @ M[:3, :3].T + M[:3, 3] + sr[O.kosc] - sr[O2.kosc]
                if r2:
                    M2 = ruch_siatki(p2, n2, t, bieg=bieg)
                    Pw = (Pw - M2[:3, 3]) @ M2[:3, :3]
                if np.linalg.norm(Pw, axis=1).min() > O2.promien + 0.05:
                    continue
                if d0 is None:
                    d0 = _dodatnia_pewna(O2, P + sr[O.kosc] - sr[O2.kosc])
                nad = float((_dodatnia_pewna(O2, Pw) - d0).max())
                if nad > wynik[O.nazwa]["zbroja"][0]:
                    wynik[O.nazwa]["zbroja"] = [round(nad, 3), O2.nazwa, round(t, 2)]
    # --- ciało: spoczynek i klipy
    for rasa in (rasy or S.RASY):
        ps, bryly, _stroj = S.scena(rasa, [])
        cialo = [b for b in bryly if not (b["kosc"] == "Head" and S._wzorzec(b["n"], ukrywa))
                 and b["kosc"] not in zakryte]
        W0 = S.KM._fk(ps, {})
        pkt = [S._punkty(b) for b in cialo]
        swiat0 = [S._swiat(W0, b["kosc"], Q) for b, Q in zip(cialo, pkt)]
        for p, nazwa, O in ruchome:
            w = wynik[O.nazwa]
            for t in _chwile(p["siatki"][nazwa]["ruch"]):
                M = ruch_siatki(p, nazwa, t)
                for b, Qw in zip(cialo, swiat0):
                    x = w_czesci(O, M, Qw - sr[O.kosc], w["cialo"][0])
                    if x is not None and x > w["cialo"][0]:
                        w["cialo"] = [round(x, 3), rasa, b["kosc"] + "/" + b["n"], round(t, 2)]
        if not klipy:
            continue
        for kl in ps.klipy:
            if kl.nazwa not in S.KLIPY + ("atak",):
                continue
            for f in range(0, kl.dlugosc + 1, krok_klatek):
                W = S.KM._fk(ps, S.KM._poza_klatki(ps, kl, f))
                sw = None
                for p, nazwa, O in ruchome:
                    R, tk = W[O.kosc]
                    R = np.array(R, float)
                    c = R @ (sr[O.kosc] - np.array(W0[O.kosc][1], float)) + np.array(tk, float)
                    if sw is None:
                        sw = [S._swiat(W, b["kosc"], Q) for b, Q in zip(cialo, pkt)]
                    w = wynik[O.nazwa]
                    os_r = np.array(p["siatki"][nazwa]["ruch"]["punkt"], float) - sr[O.kosc]
                    zasieg = O.promien + 2.0 * float(np.linalg.norm(os_r)) + 0.4
                    for b, Qw in zip(cialo, sw):
                        if glowa(b["kosc"]) == O.kosc or np.linalg.norm(Qw - c, axis=1).min() > zasieg:
                            continue
                        Ql = (Qw - c) @ R
                        rr = p["siatki"][nazwa]["ruch"]            # ruch zależny od biegu kota
                        zal = any(ma_bieg(p["siatki"][x].get("ruch")) for x in lancuch(p, nazwa))
                        biegi = (0.0,) if (kl.nazwa == "idle" or not zal) else ((0.0, 1.0) if kl.nazwa == "atak" else (1.0,))
                        for t, bieg in [(t, b) for b in biegi for t in _chwile(rr, 8)]:
                            x = w_czesci(O, ruch_siatki(p, nazwa, t, bieg=bieg), Ql, w["klipy"][0])
                            if x is not None and x > w["klipy"][0]:
                                w["klipy"] = [round(x, 3), rasa, b["kosc"] + "/" + b["n"], "%s:%d" % (kl.nazwa, f)]
    if wypisz:
        for n, w in wynik.items():
            print("ruchoma %-34s ciało %+.2f (%s %s) | zbroja +%.2f %s | klipy %+.2f (%s %s @ %s)" % (
                n.split("_", 1)[-1], w["cialo"][0], w["cialo"][1], w["cialo"][2], w["zbroja"][0],
                w["zbroja"][1].split("/")[-1], w["klipy"][0], w["klipy"][1], w["klipy"][2], w["klipy"][3]))
    return wynik


# =========================================================================== plansza
def plansza(zestaw_id, kontr=None):
    from PIL import Image, ImageDraw
    from swiat.postacie import bronie_gladkie as BG
    z = opis_zestawu(zestaw_id)
    f_tyt, f_op, f_mal = BG._czcionki()
    K = 300                                             # kafel ikony i części
    KK = 430                                            # kafel kota
    n = len(z["przedmioty"])
    koty = [os.path.join(CACHE, "%s_kot_%s_%s_%s.jpg" % (z["id"], r, k, kd)) for r, k, kd in UJECIA_KOTA]
    kol_k = 4
    W = max(n * K, kol_k * KK) + 40
    wiersze_k = (len(koty) + kol_k - 1) // kol_k
    H = 90 + 2 * (K + 34) + wiersze_k * (KK + 30) + 100
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.text((20, 16), z["nazwa"], font=f_tyt, fill=(30, 30, 40))
    d.text((20, 56), z.get("podpis", ""), font=f_op, fill=(90, 90, 100))
    arkusz = Image.open(os.path.join(PACZKA, z["arkusz"])).convert("RGB")
    y0 = 90
    for i, prz in enumerate(z["przedmioty"]):
        x = 20 + i * ((W - 40) // n)
        szer = (W - 40) // n
        ik = arkusz.crop(prz["ikona"])
        BG._wklej(im, ik, x, y0, szer - 10, K, tlo=(255, 255, 255))
        d.text((x + 6, y0 + K + 4), "ikona: " + prz["nazwa"].split(" ")[0], font=f_mal, fill=(90, 90, 100))
        cz = Image.open(os.path.join(CACHE, prz["id"] + "_czesc.png"))
        BG._wklej(im, cz, x, y0 + K + 34, szer - 10, K, tlo=(226, 230, 238))
        d.text((x + 6, y0 + 2 * K + 38), "model", font=f_mal, fill=(90, 90, 100))
    y1 = y0 + 2 * (K + 34) + 6
    for i, (sciezka, (rasa, klip, kadr)) in enumerate(zip(koty, UJECIA_KOTA)):
        x = 20 + (i % kol_k) * ((W - 40) // kol_k)
        y = y1 + (i // kol_k) * (KK + 30)
        if os.path.isfile(sciezka):
            BG._wklej(im, Image.open(sciezka), x, y, (W - 40) // kol_k - 10, KK)
        d.text((x + 6, y + KK + 4), "%s · %s · %s" % (rasa, "spoczynek" if klip == "idle" else klip, kadr),
               font=f_mal, fill=(90, 90, 100))
    if kontr:
        sp = sum(1 for v in kontr["spoczynek"].values() for r in v if r[0] != "zamierzone")
        ru = max([r[2] for v in kontr["ruch"].values() for r in v] or [0.0])
        pk = min([r[2] for v in kontr["pokrycie"].values() for r in v] or [0.0])
        d.text((20, H - 84), "Kontrola 7 ras: pokrycie — zapas %+.2f studa; detale w spoczynku — %s; ruch — "
               "najwięcej %.2f studa ponad gołe ciało" % (pk, "czysto" if sp == 0 else "%d do poprawy" % sp, ru),
               font=f_op, fill=(60, 60, 70))
    tr_p = os.path.join(WYNIK, zestaw_id + "_trojkaty.json")
    if os.path.isfile(tr_p):
        with open(tr_p, encoding="utf-8") as f:
            tr = json.load(f)
        d.text((20, H - 30), "Trójkąty: " + ", ".join("%s %d" % (i.split("_")[-1], sum(t.values()))
                                                         for i, t in tr.items()), font=f_mal, fill=(90, 90, 100))
    wyj = os.path.join(WYNIK, zestaw_id + "_plansza.jpg")
    im.save(wyj, quality=90)
    print("plansza:", wyj)
    return wyj


def przeglad(zestaw_id, K=180, KK=450, dopisek=""):
    """Mały arkusz do szybkiej oceny przez agenta: ikony | części | kot z przodu, z boku, z tyłu i w ataku."""
    from PIL import Image
    from swiat.postacie import bronie_gladkie as BG
    z = opis_zestawu(zestaw_id)
    im = Image.new("RGB", (10 * K, K + KK), (244, 241, 234))
    arkusz = Image.open(os.path.join(PACZKA, z["arkusz"])).convert("RGB")
    for i, prz in enumerate(z["przedmioty"]):
        BG._wklej(im, arkusz.crop(prz["ikona"]), i * K, 0, K - 6, K - 6, tlo=(255, 255, 255))
        cz = os.path.join(CACHE, prz["id"] + "_czesc.png")
        if os.path.isfile(cz):
            BG._wklej(im, Image.open(cz), (5 + i) * K, 0, K - 6, K - 6, tlo=(226, 230, 238))
    for i, (r, k, kd) in enumerate(UJECIA_KOTA[:4]):
        sc = os.path.join(CACHE, "%s_kot_%s_%s_%s.jpg" % (z["id"], r, k, kd))
        if os.path.isfile(sc):
            BG._wklej(im, Image.open(sc), i * KK, K, KK - 4, KK)
    wyj = os.path.join(CACHE, zestaw_id + "_przeglad%s.jpg" % dopisek)
    im.save(wyj, quality=86)
    print("przegląd:", wyj)
    return wyj


def zbiorcza(zestawy, nazwa="_zbiorcza", KK=430, kol=3, tytul="Zbroje gładkie — plansza zbiorcza"):
    """Plansza zbiorcza serii: każdy zestaw to kot z przodu i w ataku (rendery z ostatniej budowy) z podpisem."""
    from PIL import Image, ImageDraw, ImageFont
    from swiat.postacie import bronie_gladkie as BG
    try:
        f_tyt = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 34)
        f_op = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 22)
    except OSError:
        f_tyt = f_op = ImageFont.load_default()
    wier = (len(zestawy) + kol - 1) // kol
    W, H = kol * 2 * KK + 20 * (kol + 1), 80 + wier * (KK + 50) + 20
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.text((20, 18), tytul, font=f_tyt, fill=(30, 30, 40))
    for i, zid in enumerate(zestawy):
        z = opis_zestawu(zid)
        x, y = 20 + (i % kol) * (2 * KK + 20), 80 + (i // kol) * (KK + 50)
        for j, (r, k, kd) in enumerate((UJECIA_KOTA[0], UJECIA_KOTA[3])):
            sc = os.path.join(CACHE, "%s_kot_%s_%s_%s.jpg" % (z["id"], r, k, kd))
            if os.path.isfile(sc):
                BG._wklej(im, Image.open(sc), x + j * KK, y, KK - 4, KK)
        d.text((x + 4, y + KK + 6), z["nazwa"], font=f_op, fill=(40, 40, 50))
    wyj = os.path.join(WYNIK, nazwa + ".jpg")
    im.save(wyj, quality=88)
    print("plansza zbiorcza:", wyj)
    return wyj


def main(argv):
    _dolacz()
    if argv and argv[0] == "zbiorcza":                     # zbiorcza <nazwa pliku> <zestaw> <zestaw> …
        zbiorcza([a for a in argv[2:] if not a.startswith("--")] or list(ZESTAWY), nazwa=argv[1] if len(argv) > 1
                 else "_zbiorcza")
        return
    # Karol 22.12 (zadanie: przedmioty Gór): bez zestawu tylko pomoc — domyślny „pierwszy z listy” dwa razy w jedną noc
    # przebudował cudzego unique_smok
    co, zestaw = (argv + ["", ""])[:2]
    if co not in ("buduj", "kontrola", "plansza", "wszystko", "ruchome", "film") or zestaw not in ZESTAWY:
        print("użycie: python -B swiat/postacie/zbroje_gladkie.py {buduj|kontrola|plansza|wszystko|ruchome|film} <zestaw> "
              "[--bez-klipow] [--bez-kota]\nzestawy: " + ", ".join(ZESTAWY))
        return
    with tempfile.TemporaryDirectory(prefix="zbroje_gladkie_") as tmp:
        if co in ("buduj", "wszystko"):
            buduj(zestaw, tmp, koty="--bez-kota" not in argv)
        kontr = None
        if co in ("kontrola", "wszystko"):
            kontr = kontrola(zestaw, klipy="--bez-klipow" not in argv)
        elif os.path.isfile(os.path.join(WYNIK, zestaw + "_kontrola.json")):
            with open(os.path.join(WYNIK, zestaw + "_kontrola.json"), encoding="utf-8") as f:
                kontr = json.load(f)
        if co in ("plansza", "wszystko"):
            plansza(zestaw, kontr)
            przeglad(zestaw)
            przeglad(zestaw, K=110, KK=275, dopisek="_maly")
        if co == "ruchome":
            kontrola_ruchomych(zestaw, klipy="--bez-klipow" not in argv)
        if co == "film":
            kadry = [a.split("=", 1)[1] for a in argv if a.startswith("--kadr=")] or ["bohater"]
            for kadr in kadry:
                film(zestaw, tmp, kadr=kadr)


def _dolacz():
    if not ZESTAWY:
        from swiat.postacie import zbroje_gladkie_unique as ZU
        ja = sys.modules[__name__] if __name__ != "__main__" else None
        ZU.zarejestruj(ja)
        try:
            from swiat.postacie import zbroje_gladkie_legendy as ZL
        except ImportError:
            ZL = None
        if ZL:
            ZL.zarejestruj(ja)
        for nazwa in ("zbroje_gladkie_bagno", "zbroje_gladkie_dzungla", "zbroje_gladkie_las",
                      "zbroje_gladkie_las_wojownik", "zbroje_gladkie_las_legendy",   # legendy Lasu (D-285, 16.12)
                      "zbroje_gladkie_las_epickie",                                  # epiki Lasu (D-285, 16.12)
                      "zbroje_gladkie_pustynia",                     # legendy Pustyni (zlecenie Pawła, 16.12)
                      # Karol 21.12 (zadanie: przedmioty Gór i trzy nowe Unique, D-319): po jednym module na rzadkość
                      "zbroje_gladkie_gory_legendy", "zbroje_gladkie_gory_epickie", "zbroje_gladkie_gory_rzadkie",
                      "zbroje_gladkie_gory_zwykle41", "zbroje_gladkie_gory_zwykle43", "zbroje_gladkie_unique_gory",
                      "zbroje_gladkie_nagrody",                      # Karol 30.12: nakrycia głowy z nagród dziennych (propozycja)
                      "zbroje_gladkie_sala"):                  # zwykłe i epickie zestawy krain; sala: stroje pokazowe
            try:
                modul = __import__("swiat.postacie." + nazwa, fromlist=["zarejestruj"])
            except ImportError as e:
                if getattr(e, "name", None) not in (None, "swiat.postacie." + nazwa) and "gory" in nazwa:
                    raise                    # błąd w środku modułu Gór ma być widoczny, nie pominięty
                continue
            modul.zarejestruj(ja)


if __name__ == "__main__":
    from swiat.postacie import zbroje_gladkie as _ja       # jeden egzemplarz modułu (rejestr ZESTAWY)
    _ja.main(sys.argv[1:])
