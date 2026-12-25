"""Podgląd otwierania notatnika poza Studio: kotek, książka, kamera i napisy z tych samych modułów co w grze.
python -B Crycket11/narzedzia/podglad/podglad_notatnik.py <folder poza repo> <notes1|notes2|notes3> <strój> <skill> czasy... [--roz SZERxWYS] [--kol n] [--kat stopnie] [--szansa n] [--odp s] [--but id] [--kamera x,y,z,x,y,z] [--ruch 0-1] [--zamknij s] [--bez-ui]
czasy mogą być zakresem od:do:co, np. 0:5.1:0.3. --odp: po ilu sekundach odpowiada serwer. --kamera: własny kadr w układzie kotka (skąd, na co).
Czas ujemny: chwila przed otwarciem, notatnik pod pachą (z --ruch kotek biegnie). Potrzebny program luau (zmienna LUAU) i node."""
import json, math, os, re, subprocess, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
import podglad as P
Z = os.path.dirname(P.P)
REPO = os.path.dirname(os.path.dirname(Z))
GRAF = os.path.join(REPO, "assets", "processed", "Crycket11")
BANERY = {"baner_dzwiek": "BanerDzwiek", "baner_klebek": "BanerKlebek", "baner_czas": "BanerCzas", "baner_zycia": "BanerZycia", "baner_smok": "BanerSmok"}


def czcionki():
    d = os.path.join(os.environ["LOCALAPPDATA"], "Roblox", "Versions")
    lat = jp = None
    for v in sorted(os.listdir(d)):
        a = os.path.join(d, v, "content", "fonts", "FredokaOne-Regular.ttf")
        b = os.path.join(d, v, "PlatformContent", "pc", "fonts", "NotoSansCJKjp-Regular.otf")
        lat, jp = (a if os.path.exists(a) else lat), (b if os.path.exists(b) else jp)
    return lat, jp or r"C:\Windows\Fonts\YuGothB.ttc"


LAT, JP = czcionki()
_f = {}


def font(p, n):
    if (p, n) not in _f:
        _f[(p, n)] = ImageFont.truetype(p, n)
    return _f[(p, n)]


def gradient(g, w, h):  # (barwy h×w×3, krycie h×w)
    y, x = np.mgrid[0:h, 0:w]
    x, y = (x + 0.5) / w - 0.5 - g["ox"], (y + 0.5) / h - 0.5 - g["oy"]
    if g["typ"].endswith("Radial"):
        t = np.hypot(x * w, y * h) / (max(w, h) / 2 * g["sk"])
    elif g["typ"].endswith("Elliptical"):
        t = np.hypot(x * 2, y * 2) / g["sk"]
    else:
        a = math.radians(g["rot"])
        c, s = math.cos(a), math.sin(a)
        L = min(w / max(1e-6, abs(c)), h / max(1e-6, abs(s)))  # od krawędzi do krawędzi przez środek, tak liczy Roblox (zmierzone)
        t = (x * w * c + y * h * s) / L / g["sk"] + 0.5
    kt = [k[0] for k in g["k"]]
    kol = np.stack([np.interp(t, kt, [k[1][o] for k in g["k"]]) for o in range(3)], -1)
    return kol, 1 - np.interp(t, [q[0] for q in g["q"]], [q[1] for q in g["q"]])


def maska(w, h, r, ss=3):
    m = Image.new("L", (max(1, w * ss), max(1, h * ss)), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=max(0, min(r, w / 2, h / 2)) * ss, fill=255)
    return np.asarray(m.resize((max(1, w), max(1, h)), Image.LANCZOS)).astype(float) / 255


class Malarz:
    def __init__(self, im, graf):
        self.im, self.graf, self.cache = im.convert("RGB"), graf, {}

    def naloz(self, kol, al, M, x0, y0, q):  # kafel w układzie elementu (q pikseli na jednostkę, początek x0,y0) → ekran
        al = np.clip(al, 0, 1)
        if al.max() < 0.004:
            return
        ka = Image.fromarray((np.clip(kol, 0, 1) * 255).astype("uint8"))
        ma = Image.fromarray((al * 255).astype("uint8"))
        a, b, c, d, e, f = M
        det = a * d - b * c
        if abs(det) < 1e-9:
            return
        W, H = self.im.size
        r = [(a * x + b * y + e, c * x + d * y + f) for x in (x0, x0 + ka.width / q) for y in (y0, y0 + ka.height / q)]
        lx, ly = max(0, int(min(p[0] for p in r)) - 1), max(0, int(min(p[1] for p in r)) - 1)
        px, py = min(W, int(max(p[0] for p in r)) + 2), min(H, int(max(p[1] for p in r)) + 2)
        if px <= lx or py <= ly:
            return
        ia, ib, ic, id_ = d / det, -b / det, -c / det, a / det
        ox, oy = lx - e, ly - f
        T = (ia * q, ib * q, (ia * ox + ib * oy - x0) * q, ic * q, id_ * q, (ic * ox + id_ * oy - y0) * q)
        roz = (px - lx, py - ly)
        ka, ma = ka.transform(roz, Image.AFFINE, T, Image.BICUBIC), ma.transform(roz, Image.AFFINE, T, Image.BICUBIC)
        self.im.paste(ka, (lx, ly), ma)

    def obraz(self, e, w, h):
        n = e["obraz"].lstrip("@")
        if n not in self.cache:
            self.cache[n] = Image.open(os.path.join(self.graf, "C11%s.png" % BANERY.get(n, n))).convert("RGBA")
        im = self.cache[n]
        if e.get("wyc"):
            x, y, a, b = e["wyc"]
            im = im.crop((int(x), int(y), int(x + a), int(y + b)))
        out = Image.new("RGBA", (w, h))
        if e["st"].endswith("Slice") and e.get("sc"):
            l, g, p, d = [int(v) for v in e["sc"]]
            s = e["ss"] * w / e["w"]
            X, Y = [0, l, p, im.width], [0, g, d, im.height]
            U = [0, round(l * s), w - round((im.width - p) * s), w]
            V = [0, round(g * s), h - round((im.height - d) * s), h]
            for i in range(3):
                for j in range(3):
                    if U[i + 1] > U[i] and V[j + 1] > V[j]:
                        out.paste(im.crop((X[i], Y[j], X[i + 1], Y[j + 1])).resize((U[i + 1] - U[i], V[j + 1] - V[j]), Image.LANCZOS), (U[i], V[j]))
        elif e["st"].endswith("Fit") or e["st"].endswith("Crop"):
            f = (min if e["st"].endswith("Fit") else max)(w / im.width, h / im.height)
            k = im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS)
            out.paste(k, ((w - k.width) // 2, (h - k.height) // 2))
        else:
            out = im.resize((w, h), Image.LANCZOS)
        return np.asarray(out).astype(float) / 255

    def element(self, e):
        M, w, h = e["M"], e["w"], e["h"]
        sk = math.sqrt(abs(M[0] * M[3] - M[1] * M[2]))
        if w * sk < 0.5 or h * sk < 0.5:
            return
        q = min(sk * 1.5, 2600 / max(w, h))
        pw, ph = max(1, round(w * q)), max(1, round(h * q))
        gr = gradient(e["gr"], pw, ph) if e.get("gr") else None
        if e["tt"] < 0.995:
            for o in e["ob"]:
                if o["ramka"] and o["t"] < 0.99:
                    g = o["g"]
                    m = maska(round((w + 2 * g) * q), round((h + 2 * g) * q), (e["rog"] + (g if e["rog"] else 0)) * q)
                    self.naloz(np.ones(m.shape + (3,)) * o["k"], m * (1 - o["t"]), M, -g, -g, q)
            k, a = np.ones((ph, pw, 3)) * e["tlo"], maska(pw, ph, e["rog"] * q) * (1 - e["tt"])
            if gr:
                k, a = k * gr[0], a * gr[1]
            self.naloz(k, a, M, 0, 0, q)
        elif not e.get("tekst"):  # sama obwódka (fala)
            for o in e["ob"]:
                if o["ramka"] and o["t"] < 0.99:
                    g = o["g"]
                    m = maska(round((w + 2 * g) * q), round((h + 2 * g) * q), (e["rog"] + g) * q)
                    s = maska(pw, ph, e["rog"] * q)
                    b = round(g * q)
                    m[b:b + ph, b:b + pw] *= 1 - s[:m.shape[0] - b, :m.shape[1] - b]
                    self.naloz(np.ones(m.shape + (3,)) * o["k"], m * (1 - o["t"]), M, -g, -g, q)
        if e.get("obraz") and e["it"] < 0.99:
            x = self.obraz(e, pw, ph)
            k, a = x[..., :3] * e["ik"], x[..., 3] * (1 - e["it"])
            if gr:
                k, a = k * gr[0], a * gr[1]
            self.naloz(k, a, M, 0, 0, q)
        if e.get("tekst"):
            self.napis(e, q)

    def napis(self, e, q):
        t, w, h = e["tekst"], e["w"], e["h"]
        jp = any(ord(c) > 0x2E80 for c in t)
        p = JP if jp else LAT
        f = font(p, 100)
        dl = f.getlength(t) / 100
        sk = math.sqrt(abs(e["M"][0] * e["M"][3] - e["M"][1] * e["M"][2]))
        wys = 1.448 if jp else sum(font(p, 200).getmetrics()) / 200
        n = min(h, 100 / max(0.01, sk)) / wys  # TextScaled: linia ma wysokość pisma, najwyżej 100 pikseli ekranu (zmierzone w Studio)
        n = e["stala"] / wys if e.get("stala") else min(n, w / max(0.01, dl))
        F = font(p, max(1, round(n * q)))
        ob = [o for o in e["ob"] if not o["ramka"]]
        g = max([o["g"] for o in ob] + [0])
        mg = g + 4
        kw, kh = round((w + 2 * mg) * q), round((h + 2 * mg) * q)
        sz = F.getlength(t)
        x = kw / 2 - sz / 2
        if e["wyr"].endswith("Left"):
            x = mg * q
        elif e["wyr"].endswith("Right"):
            x = kw - mg * q - sz
        for o in ob:
            m = Image.new("L", (kw, kh))
            ImageDraw.Draw(m).text((x, kh / 2), t, font=F, fill=255, anchor="lm", stroke_width=round(o["g"] * q), stroke_fill=255)
            m = np.asarray(m) / 255
            self.naloz(np.ones((kh, kw, 3)) * o["k"], m * (1 - o["t"]), e["M"], -mg, -mg, q)
        m = Image.new("L", (kw, kh))
        ImageDraw.Draw(m).text((x, kh / 2), t, font=F, fill=255, anchor="lm")
        k, a = np.ones((kh, kw, 3)) * e["tk"], np.asarray(m) / 255 * (1 - e["ttr"])
        if e.get("gr"):
            K, A = gradient(e["gr"], kw, kh)
            k, a = k * K, a * A
        self.naloz(k, a, e["M"], -mg, -mg, q)


KOD = '''
local Klocki = require({ _mod = "Klocki" })
local Postac, Rzeczy, Notatnik, Ksiega = require({ _mod = "Postac" }), require({ _mod = "Rzeczy" }), require({ _mod = "Notatnik" }), require({ _mod = "Ksiega" })
local Skille, Katalog = require({ _mod = "Skille" }), require({ _mod = "Katalog" })
local SZER, WYS, PASEK = %(szer)d, %(wys)d, %(pasek)d
shared.pasek = PASEK
CurrentCamera.ViewportSize = { X = SZER, Y = WYS }
local skala = math.clamp(math.min(WYS / 580, SZER / 960), 0.62, 1.6)
local swiat = nowy("Folder")
local function plyta(x, z, sx, sz, k, y)
	local p = nowy("Part")
	p.Size, p.CFrame, p.Color, p.Parent = v3(sx, 1, sz), CFrame.new(x, (y or 0) - 0.5, z), Color3.fromHex(k), swiat
end
plyta(0, 0, 160, 160, "86C95A", -0.06) -- trawa i jasny bruk
for i = -9, 9 do for j = -9, 9 do if (i + j) %% 2 == 0 then plyta(i * 5, j * 5, 4.9, 4.9, if (i * 3 + j) %% 4 == 0 then "E9D9C2" else "DFCBB2") end end end
local KAT_KOTKA = math.rad(%(kat)s)
local CK = CFrame.new(3, 0, -2) * CFrame.Angles(0, KAT_KOTKA, 0)
local kot = Postac.nowa(require({ _mod = "DaneKota" }), swiat, Skille.A["%(stroj)s"].szalik)
local buty = Rzeczy.buty()
if "%(but)s" ~= "" then
	buty:zaloz("%(but)s")
	buty:pokaz(swiat)
end
CK += v3(0, buty.wys, 0)
local m = Rzeczy.notatnik("%(notes)s", swiat)
local gui = nowy("ScreenGui")
local ks = Ksiega.nowy(gui)
ks.skala = function() return skala end
ks.przes = 0
rawset(ks.dom, "_p", ks.dom._p)
ks.dom._p.AbsoluteSize, ks.dom._p.AbsolutePosition = Vector2.new(SZER, WYS - PASEK), Vector2.new(0, 0)
ks.dom._p.Size = UDim2.fromScale(1, 1)
print(("ZBUDOWANE, siatek %%d, trojkatow %%d"):format(LICZ.siatki, LICZ.trojkaty))
local czasy = { %(czasy)s }
local W = { skill = "%(skill)s", rzadkosc = Katalog.wg.SKILLE["%(skill)s"].rzadkosc, szansa = %(szansa)s, nowy = true }
local RUCH, ODP, ZAM = %(ruch)s, %(odp)s, %(zamknij)s
local wlasna = { %(kamera)s }
local n, wyslane
local nr = 1
local DT = 1 / 60
local start = -1.2
local function kadr(t)
	local kam, fov = CurrentCamera.CFrame, CurrentCamera.FieldOfView
	if #wlasna == 6 then kam, fov = CK * CFrame.lookAt(v3(wlasna[1], wlasna[2], wlasna[3]), v3(wlasna[4], wlasna[5], wlasna[6])), 50 end
	zrzut({ swiat, workspace }, t + 10, kam, fov)
	if ks.dom.Visible then zrzutUI(t + 10, ks.dom, SZER, WYS, skala, PASEK) end
end
local LOB = CK * CFrame.new(0, 4.2, 0) * CFrame.Angles(0, math.rad(%(orbita)s), 0) * CFrame.Angles(math.rad(-22), 0, 0) * CFrame.new(0, 0, 25)
for k = 0, 9000 do
	local t = start + k * DT
	if nr > #czasy then break end
	if t < 0 then
		CurrentCamera.CFrame, CurrentCamera.FieldOfView = LOB, 55
		kot:ustaw(CK, { t = t + 20, dt = DT, bieg = RUCH, faza = t * 17, niesie = 1, ped = CK.LookVector * 17 * RUCH })
		m:niesiony(kot.R)
	else
		if not n then n = Notatnik.graj({ m = m }) end
		local s = n:ustaw(t + 20, DT, CK)
		s.t, s.dt = t + 20, DT
		kot:ustaw(CK, s)
		n:rysuj(kot.R)
		CurrentCamera.CFrame, CurrentCamera.FieldOfView = n:kamera()
		if t >= ODP and not wyslane then
			wyslane = true
			local za = n:wynik(W)
			ks:notatnik(t + za, W, function() return n:skad() end, function() end)
			print(("odpowiedz %%.2f, literki od %%.2f"):format(t, t + za))
		end
		if ZAM and t >= ZAM and not n.zo then n:zamknij() ks:koniecNotatnika(false) end
		ks:klatka(t)
	end
	buty:ustaw(kot.R)
	while nr <= #czasy and t + DT / 2 >= czasy[nr] do
		kadr(czasy[nr])
		nr += 1
	end
	if SPRAWDZ and t >= 0 then SPRAWDZ(t, kot, m, n) end
end
'''


def modul(n, f):
    s = open(f, encoding="utf-8").read()
    return 'MOD["%s"] = function(script)\n%s\nend' % (n, s)


def sklej(o):
    out = [open(os.path.join(TU, "rbx.luau"), encoding="utf-8").read(), open(os.path.join(TU, "rbx_ui.luau"), encoding="utf-8").read(), "local SPRAWDZ"]
    w = lambda *a: os.path.join(Z, *a)
    pl = {"Klocki": w("pojedynek", "Wspolne", "Klocki.luau"), "Modele": w("wspolne", "Modele", "init.luau"), "DaneKota": w("pojedynek", "Ataki", o["stroj"], "DaneKota.luau"),
          "Baza": w("klient", "Interfejs", "Baza.luau"), "Ksiega": w("klient", "Interfejs", "Ksiega.luau"), "Notatnik": w("klient", "Notatnik.luau"), "Rzeczy": w("klient", "Rzeczy.luau"),
          o["notes"]: w("wspolne", "Modele", "Notatniki", o["notes"] + ".luau")}
    for n in ("Postac", "Katalog", "Wzory", "Skille", "Liczby", "Atlas"):
        pl[n] = w("wspolne", n + ".luau")
    if o["but"]:
        pl[o["but"]], pl["Lustro"] = w("wspolne", "Modele", "Buty", o["but"] + ".luau"), w("wspolne", "Modele", "Buty", "Lustro.luau")
    out += [modul(n, f) for n, f in pl.items()]
    nazwy = set(re.findall(r"^\s*(\w+) = \"rbx", open(w("wspolne", "Grafiki.luau"), encoding="utf-8").read(), re.M)) - set(BANERY) | (set() if o["bez-banera"] else set(BANERY))
    out.append('MOD["Grafiki"] = function() return { %s } end' % ", ".join('%s = "@%s"' % (n, n) for n in sorted(nazwy)))
    out.append(o.get("dodatek") or "")
    out.append(KOD % o)
    return "\n".join(out)


def rob(folder, notes, stroj, skill, czasy, **op):
    o = dict(szer=960, wys=540, pasek=0, kat="35", but="", szansa="0", odp="0.35", kamera="", ruch="0", zamknij="nil", orbita="150", dodatek="")
    o["bez-banera"] = False
    o.update(op)
    o.update(notes=notes, stroj=stroj, skill=skill, czasy=", ".join("%.3f" % c for c in czasy))
    if o["szansa"] == "0":
        o["szansa"] = {"dzwiek": "1.4", "klebek": "4", "czas": "37", "zycia": "357", "smok": "5000"}[skill]
    os.makedirs(folder, exist_ok=True)
    p, d = os.path.join(folder, "_n.luau"), os.path.join(folder, "_n.txt")
    open(p, "w", encoding="utf-8", newline="\n").write(sklej(o))
    b = P.luau(p, d)
    if b:
        print("BLAD", b[:3000])
    ui, reszta, info = {}, [], []
    for l in open(d, encoding="utf-8"):
        if l.startswith("U|"):
            _, t, e = l.split("|", 2)
            ui.setdefault(round(float(t) * 100), []).append(json.loads(e))
        else:
            reszta.append(l)
            if l[:2] not in ("P|", "B|", "M|", "F|", "E|"):
                info.append(l.rstrip())
    open(d, "w", encoding="utf-8").writelines(reszta)
    print("\n".join(info[-40:]))
    subprocess.run(["node", os.path.join(TU, "maluj.js"), d, folder, str(o["szer"]), str(o["wys"])], capture_output=True)
    im = []
    for c in czasy:
        nr = round((c + 10) * 100)
        f = os.path.join(folder, "k%04d.ppm" % nr)
        if not os.path.exists(f):
            continue
        x = Image.open(f).convert("RGB")
        os.remove(f)
        if nr in ui and not o.get("bez_ui"):
            ma = Malarz(x, GRAF)
            for e in ui[nr]:
                ma.element(e)
            x = ma.im
        im.append((c, x))
    return im


def plansza(im, kol, plik, skala=1.0):
    if not im:
        return
    w, h = im[0][1].size
    w, h = int(w * skala), int(h * skala)
    A = Image.new("RGB", (w * kol, h * ((len(im) + kol - 1) // kol)))
    for i, (c, x) in enumerate(im):
        x = x.resize((w, h), Image.LANCZOS) if skala != 1 else x.copy()
        ImageDraw.Draw(x).text((6, h - 14), "%.2f s" % c, fill="white", stroke_width=2, stroke_fill="black")
        A.paste(x, (i % kol * w, i // kol * h))
    A.save(plik, quality=90)
    print(plik, A.size)


def main():
    a = sys.argv[1:]
    op = {"--roz": "960x540", "--kol": "4", "--kat": "35", "--szansa": "0", "--odp": "0.35", "--but": "", "--kamera": "", "--ruch": "0", "--zamknij": "nil", "--orbita": "150", "--skala": "1", "--pasek": "0", "--plik": "plansza.jpg"}
    flagi = {f: f in a for f in ("--bez-ui", "--bez-banera")}
    a = [x for x in a if x not in flagi]
    for k in list(op):
        if k in a:
            i = a.index(k); op[k] = a[i + 1]; del a[i:i + 2]
    czasy = []
    for c in a[4:]:
        if ":" in c:
            x, y, z = map(float, c.split(":"))
            czasy += [x + i * z for i in range(int(round((y - x) / z)) + 1)]
        else:
            czasy.append(float(c))
    sz, wy = map(int, op["--roz"].split("x"))
    t0 = time.time()
    im = rob(a[0], a[1], a[2], a[3], czasy, szer=sz, wys=wy, bez_ui=flagi["--bez-ui"], **{"bez-banera": flagi["--bez-banera"]},
             **{k[2:]: op[k] for k in ("--kat", "--szansa", "--odp", "--but", "--kamera", "--ruch", "--zamknij", "--orbita")}, pasek=int(op["--pasek"]))
    plansza(im, int(op["--kol"]), os.path.join(a[0], op["--plik"]), float(op["--skala"]))
    print("%.1f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
