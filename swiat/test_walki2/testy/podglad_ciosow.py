# -*- coding: utf-8 -*-
"""Zwykły cios, krytyk, unik i blok klatka po klatce, z PRAWDZIWYMI dymkami i liczbami — bez Studia.

    python -B swiat/test_walki2/testy/podglad_ciosow.py --lista                       # przypadki
    python -B swiat/test_walki2/testy/podglad_ciosow.py mlot krytyk --wyj <folder>    # arkusze klatek (Blender)
    python -B swiat/test_walki2/testy/podglad_ciosow.py --grupa wojownik --wyj <folder>
    ... --licz                 bez Blendera: czasy, tempo sceny, napisy
    ... --zrodla <folder>      inne źródła Luau (np. kopia sprzed zmiany) — do arkuszy „przed”
    ... --tempo 4              inne tempo walki
    python -B swiat/test_walki2/testy/podglad_ciosow.py --dymki <plik.jpg> [--ekran 705x338]     # same dymki, bez walki
    python -B swiat/test_walki2/testy/podglad_ciosow.py --cala wojownik:cierniowy_wilk:5:2 [--tempo 4]
                               # cała walka: ile napisów zamówiono, ile weszło, nakładanie, najmniejsza litera na telefonie

Scenę liczy walka_bez_studia.py (kod gry z dysku), kadr rysuje Blender jak w podglad_umiejetnosci.py. Dymki to kod
InterfejsWalki2.luau (Interfejs:napis, _aktualizujNapisy) na atrapach Instance; rysuje je Pillow czcionką Luckiest Guy.
Nie ma tu cząstek, smug (Trail), świateł ani dźwięku — odbiór końcowy zawsze w Play.
"""
import argparse
import math
import os
import shutil
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (REPO, TU):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import podglad_umiejetnosci as P  # noqa: E402
import walka_bez_studia as W  # noqa: E402

LM, V3, CF, tab = W.LM, W.V3, W.CF, W.tab
CZCIONKA = os.path.join(REPO, "assets", "fonts", "LuckiestGuy-Regular.ttf")
IKONY = os.path.join(REPO, "assets", "processed", "Kuznia")
OBRAZY = {"trucizna": "EnchanterZakTrucizna", "ogien": "EnchanterZakOgien", "krew": "EnchanterZakKrew", "lod": "EnchanterZakLod", "przebicie": "EnchanterZakPrzebicie",
          "krytyk": "EnchanterZakKrytyk", "mana": "EnchanterZakMana", "swiatlo": "EnchanterZakSwiatlo", "cien": "EnchanterZakCien", "piorun": "EnchanterZakPiorun"}
CHWILE = "h-0.5,h-0.35,h-0.2,h-0.1,h-0.03,h0.03,h0.1,h0.2,h0.35,h0.6"
CHWILE_K = "h-0.7,h-0.45,h-0.25,h-0.1,h-0.02,h0.02,h0.08,h0.2,h0.35,h0.6"
# nazwa: (grupa, klasa:potwór:poziom:ziarno:zdarzenie[:wrog], rodzaj broni, chwile)
PRZYPADKI = {
    "miecz": ("wojownik", "wojownik:cierniowy_wilk:5:2:@cios", "miecz", CHWILE),
    "topor": ("wojownik", "wojownik:cierniowy_wilk:5:3:@cios", "topor", CHWILE),
    "mlot": ("wojownik", "wojownik:cierniowy_wilk:5:2:@cios", "mlot", CHWILE),
    "dzida": ("wojownik", "wojownik:cierniowy_wilk:5:3:@cios", "dzida", CHWILE),
    "krytyk": ("wojownik", "wojownik:cierniowy_wilk:5:6:@krytyk", "mlot", CHWILE_K),
    "unik_wroga": ("wojownik", "wojownik:cierniowy_wilk:5:1:@unik", "mlot", CHWILE),
    "unik_gracza": ("wojownik", "wojownik:cierniowy_wilk:5:4:@unik:wrog", "mlot", CHWILE),
    "blok_gracza": ("wojownik", "wojownik:cierniowy_wilk:5:2:@blok:wrog", "mlot", CHWILE),
    "blok_wroga": ("wojownik", "wojownik:cierniowy_wilk:5:9:@blok", "mlot", CHWILE),
    "sztylet": ("zwiadowca", "zwiadowca:cierniowy_wilk:5:5:@cios", "sztylet", CHWILE),
    "proca": ("zwiadowca", "zwiadowca:cierniowy_wilk:5:5:@cios", "proca", CHWILE),
    "luk": ("zwiadowca", "zwiadowca:cierniowy_wilk:5:3:@cios", "luk", CHWILE),
    "kostur": ("mag", "mag:cierniowy_wilk:5:5:@cios", "kostur", CHWILE),
    "krytyk_maga": ("mag", "mag:cierniowy_wilk:5:6:@krytyk", "kostur", CHWILE_K),
    "unik_maga": ("mag", "mag:cierniowy_wilk:5:4:@unik:wrog", "kostur", CHWILE),
    "troll": ("troll", "wojownik:lesny_troll:5:1:@cios", "mlot", CHWILE),
    "krytyk_trolla": ("troll", "wojownik:lesny_troll:5:6:@krytyk", "mlot", CHWILE_K),
    "cios_trolla": ("troll", "wojownik:lesny_troll:5:1:@cios:wrog", "mlot", CHWILE),
}
KADR = (1280, 596)


# ------------------------------------------------------------------------------------------------ atrapy interfejsu
class D2:
    """UDim2 (skala i piksele w dwóch osiach)."""
    __slots__ = ("a",)

    def __init__(self, xs=0.0, xo=0.0, ys=0.0, yo=0.0):
        self.a = (float(xs), float(xo), float(ys), float(yo))

    def pole(self, k):
        o = {"X": self.a[:2], "Y": self.a[2:]}[k]
        return tab(Scale=o[0], Offset=o[1])

    def lerp(self, o, u):
        return D2(*(x + (y - x) * u for x, y in zip(self.a, o.a)))


def szer_tekstu(tekst, wys):
    """Szerokość napisu o wysokości linii `wys` (w Roblox TextSize = wysokość linii czcionki)."""
    f = czcionka(100)
    asc, desc = f.getmetrics()
    return f.getlength(tekst) * wys / (asc + desc)


_CZ = {}


def czcionka(r):
    from PIL import ImageFont
    r = max(4, int(round(r)))
    if r not in _CZ:
        _CZ[r] = ImageFont.truetype(CZCIONKA, r)
    return _CZ[r]


KLEJ = r'''
function Interfejs.podgladNapisow(warstwa, K, kadr)
	local self = setmetatable({}, Interfejs)
	self.K, self.utworzono, self.obrysy, self.skalaObrysu = K, 0, {}, kadr.wys / 720
	self.napisy, self.kolejkaNapisow, self.ostatnieWejscie, self.trybNapisow, self.skalaStosu, self.kotwice, self.pulaNapisow, self.dojazdy = {}, {}, {}, {}, {}, {}, {}, {}
	self.zegarNapisow, self.skalaZycia, self.zniszczony, self.wspolczynnikPasa = 0, 1, false, 1
	self.plastry, self.polaczenia = {}, {}
	self.paski = { gracz = { tabliczka = { Visible = true } }, wrog = { tabliczka = { Visible = true } } }
	self.warstwaNapisow, self.kadrPx = warstwa, kadr
	self:zerujStatystykiNapisow()
	return self
end
'''


class Dymki:
    """Prawdziwy kod dymków z InterfejsWalki2.luau w interpreterze podanego świata."""

    def __init__(self, swiat, zrodla, kadr=KADR):
        self.s, self.kadr = swiat, kadr
        s, I, g = swiat, swiat.I, swiat.g
        self.stary_indeks, self.stara_ar = s.indeksuj, s.arytm
        g["UDim2"] = tab(new=lambda xs=0.0, xo=0.0, ys=0.0, yo=0.0: D2(xs, xo, ys, yo), fromScale=lambda x=0.0, y=0.0: D2(x, 0, y, 0), fromOffset=lambda x=0.0, y=0.0: D2(0, x, 0, y))
        g["UDim"] = tab(new=lambda a=0.0, b=0.0: tab(Scale=float(a), Offset=float(b)))
        g["Vector2"].set("zero", V3())
        LM._indeksuj = lambda ob, k: ob.pole(k) if isinstance(ob, D2) else self.stary_indeks(ob, k)
        g["ipairs"] = g["pairs"] = lambda t: t                          # interpreter i tak przechodzi tabelę po kolei
        g["utf8"] = tab(len=lambda x: float(len(x)))
        g["TweenInfo"] = tab(new=lambda *_a: None)
        ts = tab(GetTextSize=lambda _s, t, r, *_a: V3(szer_tekstu(t, r), r, 0))
        tw = tab(Create=lambda _s, ob, _i, cel: tab(Play=lambda _t: [ob.set(k, v) for k, v in cel.d.items()], Completed=tab(Once=lambda *_a: None, Connect=lambda *_a: None)))
        stare = g["game"].get("GetService")
        g["game"].set("GetService", lambda _s, n: ts if n == "TextService" else tw if n == "TweenService" else stare(_s, n))
        g["script"] = tab(Parent=tab(Parent=tab(GetAttribute=lambda *_a: None), WaitForChild=lambda _s, n: tab(Name=n), FindFirstChild=lambda *_a: None))

        def ikona(rodzic, klucz, props):
            o = s.nowa("ImageLabel", None)
            for k, v in props.d.items():
                o.set(k, v)
            o.set("Klucz", klucz)
            if rodzic is not None:
                o.set("Parent", rodzic)
            return o
        kol = lambda r, gg, b: g["Color3"].get("fromRGB")(r, gg, b)
        ce = W.czytaj(os.path.join(zrodla, "CandyWalki.luau"))
        cia = lambda n: ce[ce.index("C.%s = {" % n):ce.index("\n}", ce.index("C.%s = {" % n)) + 2]
        I.laduj("WycinekCandy", W.bez_rzutowan("local C = {}\n" + cia("IKONY_EFEKTOW") + "\n" + cia("BARWY_EFEKTOW") + "\nreturn C"))
        c = I.wymagaj("WycinekCandy")
        for k, v in dict(skrot=lambda x: "%d" % x if x < 10000 else ("%.2f" % (x / 1000)).rstrip("0").rstrip(".") + "K", NAVY=kol(34, 52, 104), INK=kol(20, 14, 18), LG=1.0, ikona=ikona).items():
            c.set(k, v)
        I.moduly["CandyWalki"] = c
        t = W.czytaj(os.path.join(zrodla, "InterfejsWalki2.luau"))
        i = t.rindex("\nreturn Interfejs")
        t = t[:i] + "\n" + KLEJ + t[i:]
        I.laduj("InterfejsPodgladu", W.bez_rzutowan(t))
        # moduły ładowane przez require: atrapa oddaje, co ma w interpreterze, a resztę jako pustą tabelę
        stare_req = g["require"]
        g["require"] = lambda m: I.moduly.get(m.get("Name")) or tab()
        start = g["task"].get("spawn")                                # moduł przy wczytaniu czeka na Kuźnię i Kowala: tu ich nie ma
        g["task"].set("spawn", lambda *_a: None)
        self.M = I.wymagaj("InterfejsPodgladu")
        g["task"].set("spawn", start)
        g["require"] = stare_req
        u = W.czytaj(os.path.join(zrodla, "Ustawienia.luau"))
        kk = u[u.index("U.KOLORY = {") + 11:]
        I.laduj("WycinekKolorow", "local hex = Color3.fromHex\nreturn " + kk[:kk.index("\n}") + 2])
        self.warstwa = s.nowa("Frame", None)
        s.inst.pop()
        self.o = I.wywolaj(self.M.get("podgladNapisow"), [self.warstwa, I.wymagaj("WycinekKolorow"), LM.do_luau({"x": 0, "y": 0, "sz": kadr[0], "wys": kadr[1]})])[0]
        self.zamowione, self.min_litera = [], {}

    def wo(self, n, *a):
        w = self.s.I.wywolaj(self.stary_indeks(self.o, n), [self.o, *a])
        return w[0] if w else None

    def napis(self, *a):
        self.zamowione.append((a[1], a[2] if len(a) > 2 else ""))
        self.wo("napis", *a)

    # ---- drzewo ramek → lista rysowania
    def lista(self):
        """[(ZIndex, rodzaj, środek, rozmiar, obrót°, dane)] widocznych elementów warstwy napisów (piksele kadru)."""
        inst = [x for x in self.s.inst if not x.get("Zniszczona")]
        dzieci = {}
        for x in inst:
            p = x.get("Parent")
            if p is not None:
                dzieci.setdefault(id(p), []).append(x)
        wynik = []

        def idz(x, sr, roz, obr, skala, z0):
            for d in dzieci.get(id(x), ()):
                kl = d.get("ClassName")
                if kl not in ("Frame", "TextLabel", "ImageLabel", "CanvasGroup") or d.get("Visible") is False:
                    continue
                r, p = d.get("Size") or D2(), d.get("Position") or D2()
                a = d.get("AnchorPoint") or V3()
                os_ = getattr(d.get("SizeConstraint"), "n", "RelativeXY")
                bx, by = (roz[1], roz[1]) if os_ == "RelativeYY" else (roz[0], roz[0]) if os_ == "RelativeXX" else roz
                w, h = r.a[0] * bx + r.a[1] * skala, r.a[2] * by + r.a[3] * skala
                wl = dzieci.get(id(d), ())
                moja = next((q.get("Scale") for q in wl if q.get("ClassName") == "UIScale"), 1.0)
                w, h = w * moja, h * moja
                lx = p.a[0] * roz[0] + p.a[1] * skala - roz[0] / 2 + (0.5 - a.x) * w
                ly = p.a[2] * roz[1] + p.a[3] * skala - roz[1] / 2 + (0.5 - a.y) * h
                k = math.radians(obr)
                s2 = (sr[0] + lx * math.cos(k) - ly * math.sin(k), sr[1] + lx * math.sin(k) + ly * math.cos(k))
                o2 = obr + (d.get("Rotation") or 0.0)
                obrys = next((q for q in wl if q.get("ClassName") == "UIStroke" and q.get("Enabled") is not False), None)
                rog = next((q.get("CornerRadius") for q in wl if q.get("ClassName") == "UICorner"), None)
                ob = (obrys.get("Thickness") or 1.0, obrys.get("Color"), obrys.get("Transparency") or 0.0) if obrys else None
                z = z0 + (d.get("ZIndex") or 1.0) * 1e-3 if z0 else (d.get("ZIndex") or 1.0)
                if kl == "TextLabel":
                    if (d.get("Text") or "") != "" and (d.get("TextTransparency") or 0.0) < 0.98:
                        wynik.append((d.get("ZIndex") or 1.0, "tekst", s2, (w, h), o2, (d.get("Text"), d.get("TextColor3"), d.get("TextTransparency") or 0.0, ob, d.get("Name"))))
                elif kl == "ImageLabel":
                    wynik.append((d.get("ZIndex") or 1.0, "obraz", s2, (w, h), o2, (d.get("Klucz"), d.get("ImageTransparency") or 0.0)))
                elif (d.get("BackgroundTransparency") or 0.0) < 0.98:
                    r0 = min(w, h) * rog.get("Scale") + rog.get("Offset") * skala if rog else 0.0
                    wynik.append((d.get("ZIndex") or 1.0, "ramka", s2, (w, h), o2, (d.get("BackgroundColor3"), d.get("BackgroundTransparency") or 0.0, min(r0, w / 2, h / 2), ob)))
                idz(d, s2, (w, h), o2, skala * moja, z)
        idz(self.warstwa, (self.kadr[0] / 2, self.kadr[1] / 2), self.kadr, 0.0, 1.0, 0)
        return sorted(wynik, key=lambda x: x[0])

    def krok(self, dt, kamera=None):
        self.wo("_aktualizujNapisy", dt, kamera)

    def stat(self):
        return {k: v for k, v in self.o.get("statNapisow").d.items()}


def rysuj_ui(ob, lista, kadr):
    """Lista z Dymki.lista() na obraz (Pillow, 3× nadpróbkowanie w prostokącie z dymkami)."""
    from PIL import Image, ImageDraw
    if not lista:
        return ob
    f = ob.size[0] / kadr[0]
    N = 3
    M = Image.new("RGBA", (ob.size[0] * N, ob.size[1] * N), (0, 0, 0, 0))

    def wielokat(sr, roz, obr, r, zapas=0.0):
        w, h, r = roz[0] / 2 + zapas, roz[1] / 2 + zapas, r + zapas
        r = min(r, w, h)
        k0 = math.radians(obr)
        pkt = []
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for i in range(9 if r > 0.4 else 1):
                a = math.radians(a0 + i * 90 / 8)
                x, y = sx * (w - r) + r * math.cos(a), sy * (h - r) + r * math.sin(a)
                if r <= 0.4:
                    x, y = sx * w, sy * h
                pkt.append(((sr[0] + x * math.cos(k0) - y * math.sin(k0)) * f * N, (sr[1] + x * math.sin(k0) + y * math.cos(k0)) * f * N))
        return pkt

    def barwa(c, prz):
        return tuple(int(max(0, min(1, v)) * 255) for v in (c.r, c.g, c.b)) + (int(255 * (1 - prz)),)
    for _z, rodz, sr, roz, obr, d in lista:
        warstwa = Image.new("RGBA", M.size, (0, 0, 0, 0))
        dr = ImageDraw.Draw(warstwa)
        if rodz == "ramka":
            kol, prz, r, ob_ = d
            if ob_ and ob_[2] < 0.98:
                dr.polygon(wielokat(sr, roz, obr, r, ob_[0]), fill=barwa(ob_[1], ob_[2]))
            dr.polygon(wielokat(sr, roz, obr, r), fill=barwa(kol, prz))
        elif rodz == "obraz":
            kl, prz = d
            bok = max(2, int(min(roz) * f * N))
            p = os.path.join(IKONY, OBRAZY.get(kl, "-") + ".png")
            if os.path.exists(p):
                im = Image.open(p).convert("RGBA").resize((bok, bok), Image.LANCZOS)
            else:
                im = Image.new("RGBA", (bok, bok), (0, 0, 0, 0))
                ImageDraw.Draw(im).ellipse([bok * .12, bok * .12, bok * .88, bok * .88], fill=(255, 226, 120, 255), outline=(60, 40, 30, 255), width=max(2, bok // 14))
            if prz > 0:
                im.putalpha(im.getchannel("A").point(lambda v: int(v * (1 - prz))))
            im = im.rotate(-obr, Image.BICUBIC, expand=True)
            warstwa.paste(im, (int(sr[0] * f * N - im.size[0] / 2), int(sr[1] * f * N - im.size[1] / 2)), im)
        else:
            tekst, kol, prz, ob_, _n = d
            wys = min(roz[1], roz[0] / max(1e-3, szer_tekstu(tekst, 1.0)))
            asc, desc = czcionka(100).getmetrics()
            cz = czcionka(wys * 100 / (asc + desc) * f * N)
            o = int(round((ob_[0] if ob_ else 0) * f * N))
            sz = int(cz.getlength(tekst)) + 2 * o + 6
            wy = int(sum(cz.getmetrics())) + 2 * o + 6
            im = Image.new("RGBA", (sz, wy), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((o + 3, o + 3), tekst, font=cz, fill=barwa(kol, prz), stroke_width=o, stroke_fill=barwa(ob_[1], max(prz, ob_[2])) if ob_ else None)
            im = im.rotate(-obr, Image.BICUBIC, expand=True)
            warstwa.paste(im, (int(sr[0] * f * N - im.size[0] / 2), int(sr[1] * f * N - im.size[1] / 2)), im)
        pudlo = warstwa.getbbox()
        if pudlo:
            M.alpha_composite(warstwa.crop(pudlo), pudlo[:2])
    return Image.alpha_composite(ob.convert("RGBA"), M.resize(ob.size, Image.LANCZOS)).convert("RGB")


def najmniejsza_litera(lista):
    """(wysokość w pikselach kadru, tekst) najmniejszego widocznego napisu."""
    w = [(min(r[1], r[0] / max(1e-3, szer_tekstu(d[0], 1.0))), d[0]) for _z, k, _s, r, _o, d in lista if k == "tekst" and d[2] < 0.3 and d[4] != "Cien"]
    return min(w) if w else None


# ------------------------------------------------------------------------------------------------ walka z dymkami
class WalkaZDymkami(W.Walka):
    kadr = KADR

    def podlacz(self, zrodla):
        self.dymki = Dymki(self.s, zrodla, self.kadr)
        ui, kam = self.ui, self.s.kamera
        d, dym = self.kadr, self.dymki

        def na_ekran(_k, p):
            r = P.rzut({"kamera": [kam.get("CFrame").lista(), kam.get("FieldOfView")]}, p.t())
            return (V3(r[0] * d[0], r[1] * d[1], 1), True)
        kam.set("WorldToViewportPoint", na_ekran)
        ui.d["kadrPx"] = LM.do_luau({"x": 0, "y": 0, "sz": d[0], "wys": d[1]})
        lista = ui.lista

        def napis(_s, poz, tekst, styl="", *a):
            lista.append((self.s.zegar, poz.t(), tekst, styl))
            dym.napis(poz, tekst, styl, *a)
        ui.d["napis"] = napis
        ui.d["ustawKotwice"] = lambda _s, k: dym.o.set("kotwice", k)
        ui.d["usunNapisy"] = lambda *_a: None
        self.pomiar = []

    def krok(self, dt):
        W.Walka.krok(self, dt)
        if getattr(self, "dymki", None):
            sk = self.ui.d.get("skalaZycia")
            if sk is not None:
                self.dymki.o.set("skalaZycia", sk)
            if self.dymki.o.get("napisy").dlugosc() or self.dymki.o.get("kolejkaNapisow").dlugosc():
                self.wo("prawdziweKotwice")
                self.dymki.krok(dt, self.s.kamera)
                self.po_dymkach()

    def po_dymkach(self):
        pass


KLEJ_KOTWIC = "\nSesja.prawdziweKotwice = Sesja.ustawKotwice\n"


def nowa_walka(wpis, bron, zrodla, tempo=1, kadr=KADR):
    """Walka z kodem z folderu `zrodla` (domyślnie z dysku) i podłączonymi dymkami."""
    stare, klej = W.ZRODLA, W.KLEJ_SESJI
    if zrodla:
        W.ZRODLA = zrodla
    # prawdziwe ustawKotwice zostaje pod inną nazwą, zanim klej podmieni je na pustą funkcję
    W.KLEJ_SESJI = KLEJ_KOTWIC + klej
    try:
        p = wpis.split(":")
        w = WalkaZDymkami(p[0], p[1], int(p[2]), int(p[3]), walka=P.walka(p), tempo=tempo, bron=bron)
        w.kadr = kadr
        w.podlacz(W.ZRODLA)
    finally:
        W.ZRODLA, W.KLEJ_SESJI = stare, klej
    return w


def zagraj_przypadek(nazwa, a):
    _g, wpis, bron, chw = PRZYPADKI[nazwa]
    p = wpis.split(":")
    kto = p[5] if len(p) > 5 else "gracz"
    w = nowa_walka(wpis, bron, a.zrodla, a.tempo)
    try:
        nr, z = w.zdarzenie(p[4], kto)
        if not nr:
            raise SystemExit("%s: brak %s w tej walce" % (nazwa, p[4]))
        c = w.czasy(nr)
        ch = P.chwile_wlasne(a.chwile or chw, c)
        lista, stare = [], w.zagraj

        def po():
            lista.append((w.sesja.get("tau"), w.dymki.lista()))
        w.po_dymkach = po
        kl = stare(min(ch[0], c["zdarzenie"]) - 0.02, max(ch[-1], c["koniec"]) + 0.02, fps=a.fps, chwile=ch)
        for k in kl:
            k["ui"] = min(lista, key=lambda q: abs(q[0] - k["tau"]))[1] if lista and abs(min(lista, key=lambda q: abs(q[0] - k["tau"]))[0] - k["tau"]) < 1e-6 else []
        wyb = [k for k in kl if k["wybrana"]]
        tura = [k for k in kl if c["zdarzenie"] <= k["tau"] <= c["koniec"]]
        opis = "%-14s %s %-6s obr. %s | tura %.2f s sceny = %.2f s na ekranie | trafienie %.2f | brył do %d | napisy: %s" % (
            nazwa, z["typ"], bron, z["obrazenia"], c["koniec"] - c["zdarzenie"], len(tura) / a.fps, c["trafienie"] - c["zdarzenie"], max(k["ile"] for k in kl),
            ", ".join("%s[%s]" % x for x in w.dymki.zamowione[-6:]))
        print(opis, flush=True)
        for o in w.s.ostrzezenia[:6]:
            print("   OSTRZEŻENIE:", o[:260])
        print("   stat. napisów:", {k: round(v, 2) for k, v in w.dymki.stat().items()})
        return w, wyb, c
    finally:
        w.zamknij()


def arkusze(nazwy, a):
    from PIL import Image, ImageDraw
    os.makedirs(a.wyj, exist_ok=True)
    grupy = {}
    for n in nazwy:
        grupy.setdefault(PRZYPADKI[n][0], []).append(n)
    for g, lista in grupy.items():
        t0 = time.time()
        gotowe = [(n, *zagraj_przypadek(n, a)) for n in lista]
        if a.licz:
            continue
        a.arena = P.KRAINA.get(PRZYPADKI[lista[0]][1].split(":")[1], "las")
        w = gotowe[0][1]
        wszystkie = [k for _n, _w, kl, _c in gotowe for k in kl]
        tmp, pl = P.blender(w, wszystkie, a, [a.szer, round(a.szer / P.ASP)], 4, lambda _k: None)
        try:
            i = 0
            for n, _w, kl, c in gotowe:
                ob = []
                for k in kl:
                    o = P.jak_w_grze(Image.open(pl[i]).convert("RGB"), P.barwy_neonu(k))
                    i += 1
                    d = ImageDraw.Draw(o, "RGBA")
                    f = o.size[0] / 1280
                    for x0, y0, x1, y1, kol in ((34, 84, 457, 196, (150, 195, 235, 120)), (824, 84, 1246, 196, (150, 195, 235, 120)), (993, 501, 1246, 569, (245, 205, 50, 120))):
                        d.rounded_rectangle([x0 * f, y0 * f, x1 * f, y1 * f], 10 * f, fill=kol)
                    ob.append(rysuj_ui(o, k["ui"], KADR))
                P.arkusz(ob, ["%s | %s | %s" % (n, P.podpis(k, c), k["ujecie"]) for k in kl], os.path.join(a.wyj, n + ".jpg"), a.kol)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print("%s: %.0f s" % (g, time.time() - t0), flush=True)


def zmierz_walke(wpis, tempo=1, ekran=(705, 338), bron=None, zrodla=None, fps=30):
    """Cała walka bez obrazu: słownik z liczbą napisów, nakładaniem, przeskokami i najmniejszą literą (punkty na ekranie)."""
    wpis += ":-" * (4 - wpis.count(":"))          # klasa:potwor:poziom:ziarno wystarczy (bez szukanego zdarzenia)
    w = nowa_walka(wpis, bron, zrodla, tempo, ekran)
    naj, stany, skoki = {}, {}, [0]

    def po():
        l = w.dymki.lista()
        for _z, k, _s, r, _o, d in l:
            if k == "tekst" and d[2] < 0.3 and d[4] != "Cien":
                # największa wysokość, jaką dany tekst osiągnął na ekranie (w wejściu i wygaszaniu jest mniejszy)
                naj[d[0]] = max(naj.get(d[0], 0), min(r[1], r[0] / max(1e-3, szer_tekstu(d[0], 1.0))))
        # przeskok: stos z tym samym napisem zmienił stronę postaci, choć kamera nie zrobiła cięcia
        nap, tryb, kot, teraz = w.dymki.o.get("napisy"), w.dymki.o.get("trybNapisow"), w.dymki.o.get("kotwice"), {}
        for i in range(1, int(nap.dlugosc()) + 1):
            n = nap.get(i)
            if (n.get("wiek") or 0) < (n.get("zycie") or 1) * 0.8:
                k = n.get("klucz")
                R = kot.get(k)
                teraz.setdefault(k, ((tryb.get(k) or "")[:3], set(), (R.get("x0") + R.get("x1")) / 2 if R else 0))[1].add(id(n))
        for k, (m, ids, x) in teraz.items():
            if k in stany and stany[k][0] != m and stany[k][1] & ids and abs(stany[k][2] - x) < 0.06 * ekran[1]:
                skoki[0] += 1
        stany.clear()
        stany.update(teraz)
    w.po_dymkach = po
    kl = w.zagraj(0.0, w.sesja.get("czasKonca") - 0.05, fps=fps, chwile=[], co_kamera=2)
    st = w.dymki.stat()
    wynik = {"czas": len(kl) / fps, "zdarzen": len(w.walka["dziennik"]), "zamowiono": len(w.dymki.zamowione), "pokazano": int(st.get("pokazane", 0)),
             "czeka": int(w.dymki.o.get("kolejkaNapisow").dlugosc()), "nakladanie": int(st.get("nakladania", 0)), "naCelu": int(st.get("naCelu", 0)),
             "naGlowie": st.get("naGlowie", 0) or 0, "przeskoki": skoki[0], "litera": min(((h, t) for t, h in naj.items()), default=(0, "-")),
             "pula": sum(int(x.dlugosc()) for x in w.dymki.o.get("pulaNapisow").d.values()) if w.dymki.o.get("pulaNapisow") else None,
             "ostrzezenia": list(w.s.ostrzezenia)}
    w.zamknij()
    return wynik


def cala(wpis, a):
    t0 = time.time()
    m = zmierz_walke(wpis, a.tempo, tuple(int(x) for x in a.ekran.split("x")), a.bron, a.zrodla, a.fps)
    print("%s ×%d na %s: %.1f s na ekranie, zdarzeń %d, napisów zamówiono %d, pokazano %d, czeka %d | nakładanie %d kl., na małym celu %d kl., na głowie do %.2f, przeskoków %d | najmniejsza litera %.1f pkt (%s) | %.0f s"
          % (wpis, a.tempo, a.ekran, m["czas"], m["zdarzen"], m["zamowiono"], m["pokazano"], m["czeka"], m["nakladanie"], m["naCelu"], m["naGlowie"], m["przeskoki"],
             *m["litera"], time.time() - t0))
    for o in m["ostrzezenia"][:6]:
        print("   OSTRZEŻENIE:", o[:260])


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nazwy", nargs="*")
    ap.add_argument("--grupa")
    ap.add_argument("--wyj", default=os.path.join(os.environ.get("TEMP", "."), "podglad_ciosow"))
    ap.add_argument("--zrodla")
    ap.add_argument("--chwile")
    ap.add_argument("--cala")
    ap.add_argument("--bron")
    ap.add_argument("--dymki")
    ap.add_argument("--ekran", default="705x338")
    ap.add_argument("--tempo", type=int, default=1)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--szer", type=int, default=560)
    ap.add_argument("--kol", type=int, default=5)
    for n in ("licz", "pusto", "lista"):
        ap.add_argument("--" + n, action="store_true")
    a = ap.parse_args()
    a.arena = None
    if a.lista:
        for n, x in PRZYPADKI.items():
            print("%-14s %-10s %s (%s)" % (n, x[0], x[1], x[2]))
        return
    if a.cala:
        return cala(a.cala, a)
    if a.dymki:
        return plansza_dymkow(a)
    nazwy = a.nazwy or [n for n, x in PRZYPADKI.items() if a.grupa in (None, x[0])]
    arkusze(nazwy, a)


# ------------------------------------------------------------------------------------------------ plansza dymków
def plansza_dymkow(a):
    """Wszystkie rodzaje dymków w wielkości telefonu: każdy w kilku chwilach życia (bez walki i Blendera)."""
    from PIL import Image, ImageDraw
    sz, wy = (int(x) for x in a.ekran.split("x"))
    hexk = lambda h: W.Kolor(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
    zestaw = [
        ("cios", [("−42", "zadane", None, {"moc": 0.2}), ]), ("cios mocny + słowo", [("BONK!", "pow", None, {}), ("−372", "zadane", None, {"moc": 1.0})]),
        ("krytyk", [("CRITICAL!", "krytyk", None, {"liczba": "−1240", "moc": 1.0})]), ("unik", [("DODGE!", "unik", None, {})]), ("blok", [("BLOCK!", "blok", None, {}), ("−18", "otrzymane", None, {"moc": 0.1})]),
        ("stan", [("PODPALENIE!", "efekt", hexk("FF9A2E"), {"efekt": "podpalenie", "ikona": "ogien", "tury": 3})]), ("tyknięcie", [("−24 ×3", "tyk", hexk("8BEA4E"), {})]),
        ("leczenie", [("+180", "leczenie", None, {})]), ("tarcza", [("SHIELD −60", "efekt", hexk("9FE8FF"), {})]), ("tura", [("LOSES TURN!", "efekt", hexk("FFE14A"), {})]),
    ]
    rzedy = []
    for opis, napisy in zestaw:
        s = W.Swiat(ziarno=7)
        g = s.g
        g["require"] = lambda m: tab()
        try:
            d = Dymki(s, a.zrodla or W.ZRODLA, (sz, wy))
            r = tab(x0=sz * 0.62, y0=wy * 0.42, x1=sz * 0.76, y1=wy * 0.8, widac=True)
            r.set("glowa", tab(x0=sz * 0.64, y0=wy * 0.42, x1=sz * 0.74, y1=wy * 0.55))
            d.o.set("kotwice", tab(wrog=r))
            for tekst, styl, kol, dane in napisy:
                d.napis(V3(), tekst, styl, None, 4.0, kol, "wrog", LM.do_luau(dane))
            obrazy, t = [], 0.0
            for chw in (0.03, 0.09, 0.16, 0.4, 0.7, 0.86, 1.0):
                while t < chw - 1e-6:
                    d.krok(min(1 / 60, chw - t))
                    t += min(1 / 60, chw - t)
                o = Image.new("RGB", (sz, wy), (96, 158, 92))
                dr = ImageDraw.Draw(o)
                dr.rectangle([0, wy * 0.7, sz, wy], fill=(190, 172, 146))
                dr.rounded_rectangle([r.get("x0"), r.get("y0"), r.get("x1"), r.get("y1")], 12, fill=(84, 88, 128))
                l = d.lista()
                o = rysuj_ui(o, l, (sz, wy)).crop((int(sz * 0.3), int(wy * 0.02), sz, int(wy * 0.86)))
                m = najmniejsza_litera(l)
                ImageDraw.Draw(o).text((5, 3), "%s %.2f s %s" % (opis, t, "%.0f pkt" % m[0] if m else ""), fill=(255, 255, 255), font=P.czcionka(13), stroke_width=2, stroke_fill=(30, 26, 60))
                obrazy.append(o)
            rzedy.append(obrazy)
        finally:
            s.zamknij()
    w0, h0 = rzedy[0][0].size
    A = Image.new("RGB", (w0 * len(rzedy[0]), h0 * len(rzedy)))
    for j, r in enumerate(rzedy):
        for i, o in enumerate(r):
            A.paste(o, (i * w0, j * h0))
    A.save(a.dymki, quality=90)
    print(a.dymki, A.size)


if __name__ == "__main__":
    main()
