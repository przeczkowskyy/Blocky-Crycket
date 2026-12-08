"""Kaptury bez „maski” (Karol 8.12.2026): siedem hełmów z szablonu `SZ.kaptur` Pawła miało twarz kota w ramce —
dwie listwy przy policzkach i pas zasłaniający brodę pod pyszczkiem. Karol: „ta maska mi się nie podoba, w ogóle bym
ją wyrzucił. Popraw proszę te kapelusze” (zakreślone: Zwiadowca z Worka, Kłusownik, Szperacz, Rechotek, Papuga,
Łowca Błędnych Ogników, Ninja; reszta hełmów zostaje).

Bez zmian w plikach Pawła: na czas polecenia `SZ.kaptur` podmienia się na `kaptur_bez_maski`, a w zestawie zostaje
podmieniony tylko hełm (te same id przedmiotów, więc w grze dostają nową wersję zasobu). Ozdoby, które wisiały na
pasie pod brodą, idą gdzie indziej: sznurek ściągacza i szyszka zwisają z dolnych rogów kaptura, klejnot Łowcy
(świeci, z iskrami) jest na czole.

    python -B swiat/postacie/helmy_nowe.py buduj [<zestaw> ...]   # GLB kaptura + kot przód/bok/tył/3/4 (Blender)
    python -B swiat/postacie/helmy_nowe.py plansza                # jedna plansza: ikona | było | jest
    python -B swiat/postacie/helmy_nowe.py wdroz plan|wgraj|wstaw <zestaw>|wszystkie   # do gry (skrypt Pawła)
"""
import os
import shutil
import sys
import tempfile

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

from swiat.postacie import zbroje_gladkie as ZG  # noqa: E402
from swiat.postacie import zbroje_gladkie_szablony as SZ  # noqa: E402

WYNIK = os.path.join(TU, "wynik", "helmy_nowe")
CACHE = os.path.join(tempfile.gettempdir(), "helmy_nowe_rendery")
STARE = os.path.join(TU, "wynik", "zbroje_gladkie")     # plansze Pawła („było” na planszy)
UJECIA = (("czlowiek", "idle", "przod"), ("czlowiek", "idle", "bok"), ("czlowiek", "idle", "tyl"),
          ("czlowiek", "idle", "bohater"))
ORYG_KAPTUR = SZ.kaptur


def kaptur_bez_maski(S, ton="a", jasny="aj", spod="c", rant=None, szpic=0.6, kolnierz=True, wys=3.66):
    """Jak `SZ.kaptur`, ale twarz cała odsłonięta: bez listew przy policzkach, kołnierz tylko na barkach i karku
    (przód schowany w głowie — kot ma głowę x ±0,85, z ±0,75 od y 1,85, więc przód kołnierza z ≤ 0,57)."""
    r = SZ.skorupa(S, ton, jasny, spod, rant=None, policzki=None, plyty=0)
    r += SZ.sklepienie(S, ton, jasny, rant=rant, wys=wys)
    if szpic:
        r.append(SZ.loft(S, [(0, 3.38, -0.55), (0, 3.42, -0.95), (0, 3.3, -1.25), (0, 3.3 - 0.33 * szpic, -1.42)],
                         [0.6, 0.42, 0.22, 0.04], [0.3, 0.26, 0.16, 0.04], ton, n=2.2, segm=16, szer=(1, 0, 0),
                         konce=("kopula", "szpic"), kopula=0.5, ile=9, tony=[{"ny": [0.5, 1.0], "ton": jasny}]))
    if kolnierz:
        r.append(SZ.loft(S, [(0, 1.86, -0.25), (0, 1.92, -0.25), (0, 1.99, -0.27)], [1.18, 1.22, 1.1],
                         [0.79, 0.82, 0.72], ton, n=2.6, segm=28, kopula=0.35, ile=6,
                         tony=[{"ny": [0.45, 1.0], "ton": jasny}, {"ny": [-1.0, -0.5], "ton": spod}]))
    return r


class _BezMaski:
    def __enter__(self):
        SZ.kaptur = kaptur_bez_maski

    def __exit__(self, *a):
        SZ.kaptur = ORYG_KAPTUR


# róg kaptura przy brodzie (dół skorupy y 2,0 przy x ±0,97 — tam skorupa wychodzi z głowy na z ≈ 0,48)
ROG = (0.97, 2.0, 0.48)


def zwiad1_helm():
    from swiat.postacie import zbroje_gladkie_las as L
    S = "Helm"
    cz = SZ.kaptur(S, "a", "aj", "c", rant="ad", szpic=0.3)
    cz[0]["tony"][0:0] = [{"kat": [k, k + 3], "ton": "ad"} for k in range(10, 175, 12)]             # splot worka
    cz.append(L.kula(S, SZ.czolo_pkt(-0.7, 3.3, 0.0), 0.14, "ad", skala=(1.0, 1.0, 0.3), segm=6, n=5))   # łata
    # druga łata była na listwie przy policzku (0,6; 2,6) — bez listwy wisiałaby przed twarzą, więc idzie na bok kaptura
    cz.append(L.kula(S, (1.17, 2.6, 0.05), 0.14, "ad", skala=(0.3, 1.0, 1.0), segm=6, n=5))
    for zn in (1, -1):                                       # sznurek ściągacza: zwisa z dolnych rogów kaptura
        cz.append(L.stozek(S, (ROG[0] * zn, ROG[1] + 0.02, ROG[2]), (1.0 * zn, 1.7, ROG[2] + 0.04), 0.025, "s",
                           segm=4))
    return L.W1.rzecz("helm", "Kaptur z Worka po Ziemniakach", "Potato Sack Hood", {S: L._s("Head", 4000)}, cz,
                      uszy=L.W1.uszy, okrywa=SZ.GLOWA_OKRYWA, **L.HELM_KW)


def zwiad4_helm():
    from swiat.postacie import zbroje_gladkie_las as L
    S = "Helm"
    cz = SZ.kaptur(S, "a", "aj", "c", rant="b", szpic=0.7)
    q = (0.95, 3.3, -0.35)                                                    # pióro
    cz.append(L.loft(S, [q, (1.08, 3.65, -0.5), (1.12, 3.98, -0.8)], [0.05, 0.14, 0.02], [0.03, 0.035, 0.012], "f",
                     segm=8, szer=(0, 0, 1), konce=("kopula", "szpic"), kopula=0.5, ile=7))           # płaskie pióro
    cz.append(L.szyszka(S, (-ROG[0] - 0.02, ROG[1], ROG[2] + 0.04), "p", "pj", r=0.075, dl=1.3))   # szyszka na rogu
    return L.W4.rzecz("helm", "Kaptur Kłusownika", "Poacher Hood", {S: L._s("Head", 4000)}, cz, uszy=L.W4.uszy,
                      okrywa=SZ.GLOWA_OKRYWA, **L.HELM_KW)


def lowca_helm():
    from swiat.postacie import zbroje_gladkie_legendy as LG
    S, SO = "Helm", "Swiec_Ognik"
    cz = SZ.kaptur(S, "a", "aj", "c", rant="ad", szpic=0.5)
    q = SZ.czolo_pkt(0.0, 3.24, 0.03)                                         # zapinka-ognik na czole
    cz.append(LG.klejnot(SO, q, 0.06, 0.085, "n", segm=4, skala=(1.0, 1.0, 0.6)))
    return LG.LO.rzecz("helm", "Kaptur Łowcy Błędnych Ogników", "Wisp Hunter Hood", (40, 345, 240, 575),
                       {S: LG._s("Head", 3800), SO: LG._s("Head", 60, "6DF3D8")}, cz,
                       {"Efekt_Iskry": (q[0], q[1], q[2] + 0.11)}, {SO: {"neon": "6DF3D8", "puls": 0.8}}, "puls,aura",
                       uszy=LG.LO.uszy, okrywa=SZ.GLOWA_OKRYWA, **LG.HELM_KW)


def _oryginal(modul, funkcja):
    def fn():
        m = __import__("swiat.postacie." + modul, fromlist=[funkcja])
        return getattr(m, funkcja)()
    return fn


# zestaw → funkcja nowego hełmu (numery z listy hełmów pokazanej Karolowi 8.12)
HELMY = {
    "las_zwiad1": zwiad1_helm,                                                         # 6
    "las_zwiad4": zwiad4_helm,                                                         # 9
    "bagno_rechotek": _oryginal("zbroje_gladkie_bagno", "rechotek_helm"),              # 20
    "bagno_szperacz": _oryginal("zbroje_gladkie_bagno", "szperacz_helm"),              # 22
    "dzungla_papuga": _oryginal("zbroje_gladkie_dzungla", "papuga_helm"),              # 31
    "legenda_lowca_ognikow": lowca_helm,                                               # 40
    "unique_ninja": _oryginal("zbroje_gladkie_unique", "ninja_helm"),                  # 43
}


def zestaw(zid):
    """Opis zestawu Pawła z podmienionym hełmem (to samo id przedmiotu)."""
    ZG._dolacz()
    fn = ZG.ZESTAWY[zid]
    z = getattr(fn, "_bez_podmiany", fn)()
    stary = next(p for p in z["przedmioty"] if p["rzecz"] == "helm")
    with _BezMaski():
        nowy = HELMY[zid]()
    if nowy["id"] != stary["id"]:
        raise ValueError("%s: id hełmu %s ≠ %s" % (zid, nowy["id"], stary["id"]))
    z["przedmioty"] = [nowy if p["rzecz"] == "helm" else p for p in z["przedmioty"]]
    return z


class _Przelacz:
    """Na czas wdrożenia: ZG.WYNIK = wynik/helmy_nowe i zestawy z nowym hełmem (pliki Pawła nietknięte)."""

    def __enter__(self):
        ZG._dolacz()
        self.stare = (ZG.WYNIK, dict(ZG.ZESTAWY))
        ZG.WYNIK = WYNIK
        for zid in HELMY:
            def nowy(zid=zid):
                return zestaw(zid)
            nowy._bez_podmiany = self.stare[1][zid]
            ZG.ZESTAWY[zid] = nowy
        return self

    def __exit__(self, *a):
        ZG.WYNIK = self.stare[0]
        ZG.ZESTAWY.clear()
        ZG.ZESTAWY.update(self.stare[1])


def buduj(zid, tmp):
    """GLB zestawu z nowym hełmem do wynik/helmy_nowe (GLB Pawła nie ma w repo, a kot na planszy potrzebuje całego
    zestawu; do gry idzie tylko hełm) + rendery kota."""
    z = zestaw(zid)
    prz = [ZG._uzupelnij(p) for p in z["przedmioty"]]
    helm = next(p for p in prz if p["rzecz"] == "helm")
    os.makedirs(WYNIK, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    ZG._blender({"wyj": WYNIK, "tmp": tmp, "zbroje": [{k: v for k, v in p.items() if k != "efekty"} for p in prz]},
                tmp)
    if helm.get("efekty"):
        import json
        with open(os.path.join(WYNIK, helm["id"] + "_efekty.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(helm["efekty"], f, ensure_ascii=False, indent=1)
    src = os.path.join(tmp, helm["id"] + "_czesc.png")
    if os.path.isfile(src):
        shutil.copyfile(src, os.path.join(CACHE, helm["id"] + "_czesc.png"))
    zbroje = [{"glb": os.path.join(WYNIK, p["id"] + ".glb"), "siatki": p["siatki"]} for p in prz]
    paki, koty = {}, []
    for rasa, klip, kadr in UJECIA:
        if rasa not in paki:
            paki[rasa] = ZG._kot(rasa, z, tmp)
        p, pak = paki[rasa]
        koty.append({"plik_pakietu": pak, "id_modelu": p.id, "zbroje": zbroje, "klip": klip, "klatka": 0,
                     "kierunek": ZG.KADRY[kadr], "tmp": tmp, "rozmiar": 520,
                     "wyj": os.path.join(CACHE, "%s_kot_%s.jpg" % (zid, kadr))})
    ZG._blender({"wyj": WYNIK, "tmp": tmp, "koty": koty}, tmp)
    print(zid, "gotowe:", helm["id"])


def plansza(zestawy=None):
    """Jedna plansza: wiersz na kaptur — ikona | było (przód, bok, tył z planszy Pawła) | jest (przód, bok, tył, 3/4)."""
    from PIL import Image, ImageDraw, ImageFont
    zestawy = zestawy or list(HELMY)
    W, H = 230, 200
    try:
        font = ImageFont.truetype("arialbd.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    wiersze = []
    for zid in zestawy:
        st = Image.open(os.path.join(STARE, zid + "_plansza.jpg")).convert("RGB")
        ik = st.crop((20, 105, 345, 375))
        ik.thumbnail((W, H))
        rz = [ik]
        for x0 in (20, 450, 880):                                             # było: przód, bok, tył
            rz.append(st.crop((x0 + 60, 770, x0 + 360, 1030)).resize((W, H)))
        for kadr in ("przod", "bok", "tyl", "bohater"):
            p = os.path.join(CACHE, "%s_kot_%s.jpg" % (zid, kadr))
            im = Image.open(p).convert("RGB")
            w, h = im.size
            rz.append(im.crop((int(w * 0.12), int(h * 0.0), int(w * 0.88), int(h * 0.62))).resize((W, H)))
        wiersze.append((zid, rz))
    out = Image.new("RGB", (W * 8 + 9 * 6, 44 + len(wiersze) * (H + 34)), "white")
    d = ImageDraw.Draw(out)
    d.text((10, 8), "ikona", fill="black", font=font)
    d.text((W + 20, 8), "BYŁO (maska): przód · bok · tył", fill=(170, 30, 30), font=font)
    d.text((4 * W + 40, 8), "JEST (bez maski): przód · bok · tył · 3/4", fill=(20, 120, 40), font=font)
    for i, (zid, rz) in enumerate(wiersze):
        y = 44 + i * (H + 34)
        d.text((10, y), zid, fill="black", font=font)
        for j, im in enumerate(rz):
            x = 6 + j * (W + 6) + (14 if j >= 4 else 0)
            out.paste(im, (x, y + 28))
    os.makedirs(WYNIK, exist_ok=True)
    sciezka = os.path.join(WYNIK, "kaptury_bez_maski_plansza.jpg")
    out.save(sciezka, quality=86)
    print(sciezka)
    return sciezka


def wdroz(etap, zid, reszta=()):
    """Wdrożenie SAMEGO hełmu przez zbroje_gladkie_roblox.py Pawła (bez zmian w jego pliku); wgraj dostaje
    --nowa-wersja (stary kaptur ma już zasób)."""
    from swiat.postacie import zbroje_gladkie_roblox as ZR
    reszta = list(reszta)
    if etap == "wgraj" and "--nowa-wersja" not in reszta:
        reszta.append("--nowa-wersja")
    stary_argv = sys.argv
    try:
        with _Przelacz():
            hid = next(p["id"] for p in ZG.opis_zestawu(zid)["przedmioty"] if p["rzecz"] == "helm")
            sys.argv = ["zbroje_gladkie_roblox.py", etap, zid, "--tylko", hid] + reszta
            ZR.main()
    finally:
        sys.argv = stary_argv


def main(argv):
    co = argv[0] if argv else "buduj"
    if co == "wdroz":
        cele = list(HELMY) if argv[2] == "wszystkie" else [argv[2]]
        for zid in cele:
            wdroz(argv[1], zid, argv[3:])
        return
    if co == "plansza":
        plansza(argv[1:] or None)
        return
    if co == "buduj":
        for zid in (argv[1:] or list(HELMY)):
            with tempfile.TemporaryDirectory(prefix="helmy_nowe_") as tmp:
                buduj(zid, tmp)
        return
    sys.exit("nieznane polecenie: %s" % co)


if __name__ == "__main__":
    main(sys.argv[1:])
