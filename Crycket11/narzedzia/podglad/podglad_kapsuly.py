"""Podgląd otwierania kapsuły poza Studio (bez poświaty i lamp) oraz testy sceny i zagród.
python -B Crycket11/narzedzia/podglad/podglad_kapsuly.py <plansza.jpg poza repo> <strefa> <zwierzak:wariant:wielkość> [...] [--co 0.3] [--od 0] [--do 9] [--gdzie x,z,kat] [--kam kat] [--roz 480x270] [--kol n]
    jeden wiersz planszy na zwierzaka; gdzie: miejsce kotka na boisku i kąt (stopnie, 0 = patrzy na bramkę); kam: kąt, z którego patrzyła kamera gracza
python -B Crycket11/narzedzia/podglad/podglad_kapsuly.py --test <folder poza repo> [sceny|kadry|zagrody]
Potrzebny program luau w PATH albo w zmiennej LUAU i node."""
import os, subprocess, sys, tempfile, time
from PIL import Image, ImageDraw
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
import podglad as P
ZR = os.path.dirname(P.P)
RAMA = '''
local function puste() return { _ui = true } end
local ustawPole = I.__newindex
I.__newindex = function(s, k, v) if type(v) == "table" and rawget(v, "_ui") then s._p[k] = v else ustawPole(s, k, v) end end
local UDim2 = { new = puste, fromScale = puste, fromOffset = puste }
local UDim, Rect, Font, NumberSequenceKeypoint, ColorSequenceKeypoint = { new = puste }, { new = puste }, { new = puste, fromEnum = puste, fromName = puste }, { new = puste }, { new = puste }
function Obiekt.IsDescendantOf(s, r)
	local p = s.Parent
	while p and p ~= r do p = p.Parent end
	return p ~= nil
end
Obiekt.CreateEditableImage = function() return { WritePixelsBuffer = function() end } end
for _, n in { "Players", "TweenService", "HttpService", "SoundService" } do uslugi[n] = nowy(n) end
local WEZLY = {}
local function wezel(sc)
	if WEZLY[sc] then return WEZLY[sc] end
	local r, n = string.match(sc, "^(.*)/([^/]+)$")
	local w = { _sc = sc, Name = n or sc }
	WEZLY[sc] = w
	local function dziecko(_, k) return if DRZEWO[sc .. "/" .. k] then wezel(sc .. "/" .. k) else nil end
	w.WaitForChild = function(s, k) return dziecko(s, k) or error("brak modułu " .. sc .. "/" .. k, 2) end
	w.FindFirstChild = dziecko
	return setmetatable(w, { __index = function(_, k)
		if k == "Parent" then return if r and r ~= "" then wezel(r) else nil end
		return dziecko(nil, k)
	end })
end
uslugi.ReplicatedStorage = wezel("RS")
local WCZ = {}
local function require(w)
	local sc = w._sc
	if WCZ[sc] == nil then WCZ[sc] = (MOD[sc] or error("brak modułu " .. sc))(w) end
	return WCZ[sc]
end
'''


def moduly():
    w = {}
    for baza, d in (("RS/Pojedynek/Wspolne", os.path.join(ZR, "pojedynek", "Wspolne")), ("RS/Crycket", os.path.join(ZR, "wspolne"))):
        for k, _, pl in os.walk(d):
            r = os.path.relpath(k, d).replace("\\", "/")
            sc = baza if r == "." else baza + "/" + r
            if sc.startswith("RS/Crycket/Modele"):
                continue
            for f in pl:
                if f.endswith(".luau"):
                    w[sc if f == "init.luau" else sc + "/" + f[:-5]] = os.path.join(k, f)
    w["RS/Otwieranie"] = os.path.join(ZR, "klient", "Otwieranie.luau")
    w["RS/DaneKota"] = os.path.join(ZR, "pojedynek", "Ataki", "klebek", "DaneKota.luau")
    return w


def sklej(kod, przed="", podmien=None):
    m = moduly()
    m.update(podmien or {})
    out = [open(os.path.join(TU, "rbx.luau"), encoding="utf-8").read(), "local MOD, DRZEWO = {}, {}", RAMA, przed]
    sciezki = set()
    for sc, f in m.items():
        cz = sc.split("/")
        for i in range(1, len(cz) + 1):
            sciezki.add("/".join(cz[:i]))
        out.append('MOD["%s"] = function(script)\n%s\nend' % (sc, open(f, encoding="utf-8").read()))
    out.append("".join('DRZEWO["%s"] = true\n' % s for s in sorted(sciezki)))
    out.append(kod)
    return "\n".join(out)


SCENA = '''
local BD, Zw, Postac, Swiat = require(wezel("RS/Crycket/BoiskoDane")), require(wezel("RS/Crycket/Zwierzaki")), require(wezel("RS/Crycket/Postac")), require(wezel("RS/Crycket/Swiat"))
local Katalog, Wzory = require(wezel("RS/Crycket/Katalog")), require(wezel("RS/Crycket/Wzory"))
local Otw = require(wezel("RS/Otwieranie"))
local NR = Katalog.wg.STREFY["%(strefa)s"].nr
workspace.CurrentCamera.CFrame = CFrame.new(0, 10, 30)
Swiat.kotwicz(NR)
local tlo, koty = nowy("Folder"), nowy("Folder")
local b = require(wezel("RS/Crycket/Boisko")).nowe(tlo, "%(strefa)s")
b.pilka.m.Parent, b.cien.Parent = nil, nil
local kot = Postac.nowa(require(wezel("RS/DaneKota")), koty, true)
local K = BD.CF * CFrame.new(%(x)s, 0, %(z)s) * CFrame.Angles(0, math.rad(%(kat)s), 0)
local kk = math.rad(%(kam)s)
local gracz = CFrame.lookAt(K.Position + Vector3.new(math.sin(kk) * 15, 9, math.cos(kk) * 15), K.Position + Vector3.new(0, 3.5, 0))
kot:ustaw(K, { t = 1, dt = 0.1 })
local nr = 0
for _, w in { %(kto)s } do
	local wyn = { id = w[1], wariant = w[2], rozmiar = w[3], szansa = Wzory.szansa(w[1], w[2], w[3]) }
	local nap = ""
	local o = Otw.graj({ wynik = wyn, pilka = BD.CF * CFrame.new(0, 0.9, -31), kotek = K, kamera = gracz, napis = function(co, d) nap = if co == "tasma" then "1 in " .. d.szansa .. " (" .. d.klasa .. ")" elseif co == "wynik" then "WYNIK" else co end })
	print(("SCENA %%s %%s %%s: klasa %%d, 1 in %%d, kara %%.1f, otwarcie %%.2f, odsloniecie %%.2f, znika %%.2f, koniec %%.2f"):format(w[1], w[2], w[3], o.klasa, wyn.szansa, o.kara, o.CH.otwarcie, o.CH.odsloniecie, o.CH.powrot, o.CH.koniec))
	local t, dalej = 0, true
	local kl = %(od)s
	while dalej do
		dalej = not o:ustaw(1 / 60)
		t = o.t
		if (dalej and t >= kl and t <= %(do)s) then
			local cf, fov = o:kamera()
			cf = gracz:Lerp(cf, math.clamp(t / 0.7, 0, 1))
			nr += 1
			print("KL|" .. nr .. "|" .. w[1] .. "|" .. string.format("%%.2f", t) .. "|" .. nap)
			local s = {}
			for _, d in workspace._dz do if d ~= workspace.CurrentCamera then table.insert(s, d) end end
			zrzut({ tlo, koty, unpack(s) }, nr, cf, fov)
			kl += %(co)s
		end
	end
	print("KONIEC zostalo", #workspace:GetDescendants(), #uslugi.Lighting:GetDescendants())
end
'''


def scena(a):
    op = {"--co": "0.3", "--od": "0.02", "--do": "9", "--gdzie": "4,10,0", "--kam": "20", "--roz": "480x270", "--kol": "0"}
    for k in list(op):
        if k in a:
            i = a.index(k); op[k] = a[i + 1]; del a[i:i + 2]
    plik, strefa, kto = a[0], a[1], [k.split(":") for k in a[2:]]
    roz = tuple(map(int, op["--roz"].split("x")))
    x, z, kat = op["--gdzie"].split(",")
    out = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(plik)))
    s = sklej(SCENA % {"strefa": strefa, "x": x, "z": z, "kat": kat, "kam": op["--kam"], "od": op["--od"], "do": op["--do"], "co": op["--co"],
                       "kto": ", ".join('{ "%s", "%s", "%s" }' % tuple((x or y) for x, y in zip(k + ["", ""], ("", "zwykly", "normal"))) for k in kto)})
    p, d = os.path.join(out, "_g.luau"), os.path.join(out, "_g.txt")
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    t0 = time.time()
    b = P.luau(p, d)
    if b:
        print("BLAD", b[:2500])
    kl = []
    for l in open(d, encoding="utf-8"):
        if l.startswith("KL|"):
            kl.append(l.strip().split("|")[1:])
        elif l[:2] not in ("M|", "P|", "B|", "F|", "E|"):
            print(l.rstrip()[:300])
    t1 = time.time()
    r = subprocess.run(["node", os.path.join(TU, "maluj.js"), d, out, str(roz[0]), str(roz[1])], capture_output=True, text=True, encoding="utf-8")
    if r.stderr:
        print(r.stderr[:1500])
    wiersze, ost = [], None
    for nr, id_, t, nap in kl:
        f = os.path.join(out, "k%04d.ppm" % (int(nr) * 100))
        if not os.path.exists(f):
            continue
        im = Image.open(f).convert("RGB")
        ImageDraw.Draw(im).text((6, 4), "%s %s s  %s" % (id_, t, nap), fill="white", stroke_width=1, stroke_fill="black")
        if ost is None or float(t) < ost or (int(op["--kol"]) and len(wiersze[-1]) >= int(op["--kol"])):
            wiersze.append([])
        ost = float(t)
        wiersze[-1].append(im)
    if wiersze:
        n = max(map(len, wiersze))
        A = Image.new("RGB", (n * roz[0], len(wiersze) * roz[1]))
        for j, w in enumerate(wiersze):
            for i, im in enumerate(w):
                A.paste(im, (i * roz[0], j * roz[1]))
        A.save(plik, quality=86)
        print("plansza", A.size)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    os.rmdir(out)
    print("luau %.1f s, rysowanie %.1f s" % (t1 - t0, time.time() - t1))


def test(a):
    out = a[0]
    os.makedirs(out, exist_ok=True)
    kod = open(os.path.join(TU, "test_kapsuly.luau"), encoding="utf-8").read()
    przed, kod = kod.split("--#MODULY#--")
    p, d = os.path.join(out, "_test.luau"), os.path.join(out, "_test.txt")
    open(p, "w", encoding="utf-8", newline="\n").write(sklej('local CO = "%s"\n%s' % (a[1] if len(a) > 1 else "", kod), przed))
    b = P.luau(p, d)
    print(open(d, encoding="utf-8").read()[-6000:])
    if b:
        print("BLAD", b[:2500])
    sys.exit(1 if b else 0)


if __name__ == "__main__":
    a = sys.argv[1:]
    test(a[1:]) if a and a[0] == "--test" else scena(a) if len(a) > 2 else print(__doc__)
