"""Podgląd skilla NA BOISKU poza Studio: boisko, gracz w dowolnym miejscu, wąskie plansze i kamera gry. Bez poświaty i świateł.
python -B Crycket11/narzedzia/podglad/podglad_gry.py <atak> <obrona> <Gol|Obrona> <folder poza repo> <x,z gracza> czasy... [--roz SZERxWYS] [--kol n] [--nastroj noc|papier] [--strefa trawa|pustynia|candy]
x,z: miejsce gracza w układzie boiska (0,-33 to bramka, 0,34 to przeciwny koniec)."""
import os, re, subprocess, sys, time
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import podglad as P
WSP = os.path.join(os.path.dirname(P.P), "wspolne")
KOD = '''
local Atak = require({ _mod = "init" })
local Boisko, Dane = require({ _mod = "Boisko" }), require({ _mod = "BoiskoDane" })
workspace.CurrentCamera.FieldOfView = 43
workspace.CurrentCamera.ViewportSize = { X = %(szer)d, Y = %(wys)d }
local swiat, tlo = nowy("Folder"), nowy("Folder")
local b = Boisko.nowe(tlo, "%(strefa)s")
b:oddaj(true)
local G = Dane.CF * Vector3.new(%(x)s, 0, %(z)s)
b:nastroj("%(nastroj)s", G, (Dane.CF * Dane.BRAMKA).Position)
local a = Atak.nowy(swiat)
a:naBoisku({ G = G })
print(("ZBUDOWANE, siatek %%d, trojkatow %%d"):format(LICZ.siatki, LICZ.trojkaty))
for _, t in { %(czasy)s } do
	b:fala(300 * math.clamp((t - 0.05) / 1.1, 0, 1) ^ 2, 300 * math.clamp((t - 12.9) / 1.2, 0, 1) ^ 2)
	b:ustaw(t, 0)
	local kam = a:ujecie(t)
	a:ustaw(t, kam)
	zrzut({ tlo, swiat }, t, kam, 43)
end
'''


def main():
    a = sys.argv[1:]
    op = {"--roz": "960x444", "--kol": "2", "--nastroj": "noc", "--strefa": "trawa"}
    for k in list(op):
        if k in a:
            i = a.index(k); op[k] = a[i + 1]; del a[i:i + 2]
    roz, kol = tuple(map(int, op["--roz"].split("x"))), int(op["--kol"])
    atak, obrona, kon, out, xz, czasy = a[0], a[1], a[2], a[3], a[4].split(","), a[5:]
    os.makedirs(out, exist_ok=True)
    s = P.sklej(atak, obrona, kon, "")
    for n in ("BoiskoDane", "Katalog", "Liczby", "LobbyDane", "Swiat", "Strefy/Bryly", "Strefy/Ozdoby", "Strefy/Korytarz", "Strefy/" + op["--strefa"], "Boisko"):
        m = open(os.path.join(WSP, n + ".luau"), encoding="utf-8").read()
        m = "\n".join(l for l in m.split("\n") if not l.startswith(("local Wspolne =", "local Strefy =")))
        m = re.sub(r'(?:Wspolne|Strefy):(?:WaitForChild|FindFirstChild)\(("?\w+"?)(?:, \d+)?\)', r"{ _mod = \1 }", m)
        m = m.replace("script.Parent.Parent.", "script.Parent.")  # tu wszystkie moduły leżą obok siebie
        n = n.split("/")[-1]
        assert 'MOD["%s"]' % n not in s, "dwa moduły o nazwie " + n
        s += '\nMOD["%s"] = function(script)\n%s\nend' % (n, m)
    s += KOD % dict(szer=roz[0], wys=roz[1], x=xz[0], z=xz[1], czasy=", ".join(czasy), nastroj=op["--nastroj"], strefa=op["--strefa"])
    p, d = os.path.join(out, "_g.luau"), os.path.join(out, "_g.txt")
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    t0 = time.time()
    b = P.luau(p, d)
    if b:
        print("BLAD", b[:2500])
    t1 = time.time()
    print(subprocess.run(["node", os.path.join(P.TU, "maluj.js"), d, out, str(roz[0]), str(roz[1])], capture_output=True, text=True, encoding="utf-8").stdout[-3000:])
    im = []
    for c in czasy:
        f = os.path.join(out, "k%04d.ppm" % round(float(c) * 100))
        if os.path.exists(f):
            x = Image.open(f).convert("RGB")
            ImageDraw.Draw(x).text((6, 4), c + " s", fill="white")
            os.remove(f)
            im.append(x)
    if im:
        A = Image.new("RGB", (roz[0] * kol, roz[1] * ((len(im) + kol - 1) // kol)))
        for i, x in enumerate(im):
            A.paste(x, (i % kol * roz[0], i // kol * roz[1]))
        A.save(os.path.join(out, "arkusz.jpg"), quality=88)
    print("luau %.1f s, rysowanie %.1f s" % (t1 - t0, time.time() - t1))


if __name__ == "__main__":
    main()
