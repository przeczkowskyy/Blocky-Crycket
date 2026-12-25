#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Otwarte okno Studio z plikiem Crycket11.rbxl: wgranie zmienionych źródeł, Play, kod i zrzuty.

python -B Crycket11/narzedzia/okno.py wgraj                    # stop Play → tylko zmienione skrypty (skrót w atrybucie)
python -B Crycket11/narzedzia/okno.py graj | stop
python -B Crycket11/narzedzia/okno.py luau <Client|Server|Edit> "<kod>"
python -B Crycket11/narzedzia/okno.py zrzut <plik.jpg>         # widok gracza w Play
python -B Crycket11/narzedzia/okno.py konsola [ile]            # ostatnie wiersze konsoli
python -B Crycket11/narzedzia/okno.py swieze "<kod>"           # Edit: świeże kopie modułów (bez pamięci starych wersji), potem kod
python -B Crycket11/narzedzia/okno.py zrzut_edit <plik.jpg> x,y,z x,y,z   # Edit: kamera w pierwszym punkcie patrzy na drugi
Gdy ktoś trzyma zamek studio (zamek.py), polecenia innych są odrzucane: ustaw zmienną C11_KTO=<KTO>.
Gdy w oknie gra człowiek, każde polecenie kończy się kodem 4 i niczego nie rusza.
Nowy plik .rbxl ze źródeł: rojo build Crycket11 -o Crycket11/Crycket11.rbxl (przy zamkniętym oknie).
"""
import hashlib, json, os, sys
TU = os.path.dirname(os.path.abspath(__file__))
C11 = os.path.dirname(TU)
sys.path.insert(0, os.path.join(os.path.dirname(C11), "tools"))
import studio_mcp as SM

PLIK = "Crycket11.rbxl"
DRZEWA = [("game.ReplicatedStorage", "Pojedynek", "zrodla/pojedynek"), ("game.ReplicatedStorage", "Crycket", "zrodla/wspolne"),
          ("game.ServerScriptService", "Serwer", "zrodla/serwer"), ("game.StarterPlayer.StarterPlayerScripts", "Gra", "zrodla/klient")]


def rodzaj(f):
    for k, kl in ((".client.luau", "LocalScript"), (".server.luau", "Script"), (".luau", "ModuleScript")):
        if f.endswith(k):
            return f[:-len(k)], kl
    return None, None


def drzewo(p):
    """[(ścieżka w Studio jako krotka nazw, klasa, tekst)] według zasad Rojo."""
    out = []

    def idz(d, sc):
        klasa, tekst = "Folder", ""
        pliki = sorted(os.listdir(d))
        for f in pliki:
            n, kl = rodzaj(f)
            if n == "init":
                klasa, tekst = kl, open(os.path.join(d, f), encoding="utf-8").read()
        out.append((sc, klasa, tekst))
        for f in pliki:
            q = os.path.join(d, f)
            if os.path.isdir(q):
                idz(q, sc + (f,))
            else:
                n, kl = rodzaj(f)
                if n and n != "init":
                    out.append((sc + (n,), kl, open(q, encoding="utf-8").read()))
    idz(p, ())
    return out


class Okno:
    def __init__(self, s):
        moje = [x for x in s.studios() if not x.get("persistedToCloud") and x.get("file") == PLIK]
        if len(moje) != 1:
            sys.exit("Otwórz w Studio plik Crycket11/%s (znalezione okna: %d)." % (PLIK, len(moje)))
        self.s, self.id, self.tryb = s, moje[0]["id"], moje[0].get("mode")
        if self.tryb == "Play" and self.luau("return tostring(workspace:GetAttribute('PlayAgenta'))").strip() != "true":
            print("W tym oknie gra teraz człowiek. Nie przerywaj mu: pracuj poza Studio i wróć później.")
            sys.exit(4)

    def luau(self, kod, gdzie="Client", timeout=60):
        r = self.s.call("execute_luau", dict(code=kod, datamodel_type=gdzie, studio_id=self.id), timeout=timeout)
        if r["is_error"]:
            sys.exit("Błąd Luau: " + r["text"][:1500])
        return r["text"]

    def gra(self, tak):
        w = self.s.call("start_stop_play", dict(is_start=tak, studio_id=self.id), timeout=60)["text"]
        if tak:  # po tym znaku widać, że grę włączył agent, a nie człowiek
            self.luau("workspace:SetAttribute('PlayAgenta', true) return 1")
        return w

    def zrzut(self, plik, gdzie="Client"):
        r = self.s.call("screen_capture", dict(capture_id="k", datamodel_type=gdzie, studio_id=self.id))
        if not r["images"]:
            sys.exit("Brak zrzutu: " + r["text"][:300])
        open(plik, "wb").write(r["images"][0])

    def konsola(self):
        t = self.s.call("get_console_output", dict(studio_id=self.id))["text"]
        return "\n".join(dict.fromkeys(x for x in t.splitlines() if "203785492" not in x))  # stary, nieszkodliwy wpis samego Studio


def wgraj(o):
    if o.tryb == "Play":
        o.gra(False)
    ile = 0
    for rodzic, nazwa, sc in DRZEWA:
        pliki = drzewo(os.path.join(C11, *sc.split("/")))
        ma = json.loads(o.luau("""local r=%s:FindFirstChild('%s') local w={} local function f(x,s) w[s]=x.ClassName..':'..(x:GetAttribute('Skrot') or '') for _,c in x:GetChildren() do f(c,s..'/'..c.Name) end end
if r then f(r,'') end w['#']='1' return game.HttpService:JSONEncode(w)""" % (rodzic, nazwa), "Edit"))
        chce = {"".join("/" + n for n in k): (kl, t, hashlib.md5(t.encode()).hexdigest()[:10] if kl != "Folder" else "") for k, kl, t in pliki}
        kod = ["local R=%s local function daj(s) local x=R:FindFirstChild('%s') if not x then return nil end for n in s:gmatch('[^/]+') do x=x and x:FindFirstChild(n) end return x end" % (rodzic, nazwa)]
        for s in sorted((x for x in ma if x != "#" and x not in chce), key=len, reverse=True):
            kod.append("do local x=daj('%s') if x then x:Destroy() end end" % s)
        for s, (kl, t, sk) in sorted(chce.items(), key=lambda x: x[0].count("/")):
            if ma.get(s) == kl + ":" + sk:
                continue
            ile += 1
            gdzie, n = s.rsplit("/", 1) if s else ("", nazwa)
            zr = "" if kl == "Folder" else "x.Source=[====[\n%s]====] x:SetAttribute('Skrot','%s')" % (t, sk)
            rodz = "daj('%s')" % gdzie if s else "R"
            kod.append("do local x=daj('%s') if x and x.ClassName~='%s' then local z=Instance.new('%s') z.Name=x.Name for _,c in x:GetChildren() do c.Parent=z end z.Parent=x.Parent x:Destroy() x=z end"
                       " if not x then x=Instance.new('%s') x.Name='%s' x.Parent=%s end %s end" % (s, kl, kl, kl, n, rodz, zr))
        # duże pliki w kilku paczkach
        paczka, dl = [kod[0]], 0
        for k in kod[1:] + [None]:
            if k is None or dl + len(k) > 900000:
                if len(paczka) > 1:
                    o.luau("\n".join(paczka) + "\nreturn 'ok'", "Edit")
                paczka, dl = [kod[0]], 0
            if k:
                paczka.append(k)
                dl += len(k)
    print("zmienione skrypty: %d" % ile)


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    import zamek
    z = zamek.czytaj("studio")
    if z and z["kto"] != os.environ.get("C11_KTO", ""):
        print("Okna używa teraz %s (zamek.py). Spróbuj później." % z["kto"])
        sys.exit(3)
    with SM.StudioMCP(timeout=90) as s:
        o = Okno(s)
        if a[0] == "swieze":
            if o.tryb == "Play":
                sys.exit("Okno jest w Play: najpierw stop.")
            print(o.luau("""for _,n in {'Pojedynek','Crycket'} do local x=game.ReplicatedStorage[n] local k=x:Clone() x:Destroy() k.Parent=game.ReplicatedStorage end
do local r=game.StarterPlayer.StarterPlayerScripts local x=r.Gra local k=x:Clone() x:Destroy() k.Parent=r end
""" + a[1], "Edit", 80))
        elif a[0] == "zrzut_edit":
            p = [[float(x) for x in q.split(",")] for q in a[2:4]]
            r = o.s.call("screen_capture", dict(capture_id="k", datamodel_type="Edit", studio_id=o.id, camera_position=p[0], look_at_position=p[1]))
            if not r["images"]:
                sys.exit("Brak zrzutu: " + r["text"][:300])
            open(a[1], "wb").write(r["images"][0])
        elif a[0] == "wgraj":
            wgraj(o)
        elif a[0] in ("graj", "stop"):
            print(o.gra(a[0] == "graj")[:300])
        elif a[0] == "luau":
            print(o.luau(a[2], a[1]))
        elif a[0] == "zrzut":
            o.zrzut(a[1])
        elif a[0] == "konsola":
            print("\n".join(o.konsola().splitlines()[-int(a[1]) if len(a) > 1 else -25:]))


if __name__ == "__main__":
    main()
