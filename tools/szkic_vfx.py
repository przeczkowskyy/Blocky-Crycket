#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Szkice efektów w jednym osobnym pliku Studio (nigdy w grze): podgląd klatek i płynny film.

Plik: swiat/atak_cukierkowy/EpickiAtak_szkic.rbxl. Wszystkie efekty są w nim razem (ReplicatedStorage.Efekty),
a w Play wybiera się je przyciskami. Nowych okien Studio nie otwieramy (prośba Pawła, 24.12.2026).
Nowy efekt: folder z `init.luau` i `Studio.luau`, wpis w swiat/atak_cukierkowy/default.project.json → Efekty.
Moduł daje: NAZWA, KOLEJNOSC, DLUGOSC, KAMERA = {miejsce, cel, kąt}, nowy(rodzic), ustaw(t), pylDo(t0, t1, tempo).

python -B tools/szkic_vfx.py wgraj                                # Edit: wszystkie efekty do otwartego okna
python -B tools/szkic_vfx.py klatki <efekt> <wyniki> 0.2 0.4 …    # Edit: arkusz klatek
python -B tools/szkic_vfx.py play <efekt> <wyniki> 0.2 0.4 …      # działające Play: wierny obraz
python -B tools/szkic_vfx.py film <efekt> <wyniki>                # działające Play: film 60 kl./s i pomiar szwu
python -B tools/szkic_vfx.py alfa <efekt> <wyniki> [od] [do] [kl/s] # działające Play: klatki PNG z przezroczystością (efekt bez emiterów)
"""
import glob, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio_mcp as SM


SZKICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "swiat", "atak_cukierkowy")
PLIK = "EpickiAtak_szkic.rbxl"


def zrodla():
    """({efekt: {nazwa modułu: tekst}}, tekst odtwarzacza) według default.project.json."""
    czytaj = lambda p: open(p, encoding="utf-8").read()
    d = json.loads(czytaj(os.path.join(SZKICE, "default.project.json")))["tree"]
    efekty = {n: {os.path.basename(p)[:-5]: czytaj(p) for p in glob.glob(os.path.join(SZKICE, w["$path"], "*.luau"))}
              for n, w in d["ReplicatedStorage"]["Efekty"].items() if not n.startswith("$")}
    return efekty, czytaj(os.path.join(SZKICE, d["StarterPlayer"]["StarterPlayerScripts"]["Pokaz"]["$path"]))


class Okno:
    def __init__(self, s):
        # tylko lokalny plik szkicu: miejsc zapisanych w chmurze (gry) nie ruszamy
        moje = [x for x in s.studios() if not x.get("persistedToCloud") and x.get("file") == PLIK]
        if len(moje) != 1:
            sys.exit("Otwórz w Studio plik %s (znalezione okna: %d)." % (PLIK, len(moje)))
        self.s, self.id = s, moje[0]["id"]

    def luau(self, kod, gdzie, timeout=None):
        r = self.s.call("execute_luau", dict(code=kod, datamodel_type=gdzie, studio_id=self.id), timeout=timeout)
        if r["is_error"]:
            sys.exit("Błąd Luau: " + r["text"][:1500])
        return r["text"]

    def zrzut(self, plik, gdzie, kamera=None):
        a = dict(capture_id="k", datamodel_type=gdzie, studio_id=self.id)
        if kamera:
            a.update(camera_position=kamera[0:3], look_at_position=kamera[3:6])
        r = self.s.call("screen_capture", a)
        if not r["images"]:
            sys.exit("Brak zrzutu: " + r["text"][:300])
        open(plik, "wb").write(r["images"][0])


def wgraj(o):
    efekty, pokaz = zrodla()
    kod = ["local R=game.ReplicatedStorage for _,n in {'Atak','Efekty'} do local z=R:FindFirstChild(n) if z then z:Destroy() end end",
           "local F=Instance.new('Folder') F.Name='Efekty'"]
    for e, pliki in efekty.items():
        kod.append("do local m=Instance.new('ModuleScript') m.Name='%s' m.Source=[==[%s]==]" % (e, pliki["init"]))
        kod += ["do local n=Instance.new('ModuleScript') n.Name='%s' n.Source=[==[%s]==] n.Parent=m end" % kv
                for kv in pliki.items() if kv[0] != "init"]
        kod.append("m.Parent=F end")
    kod += ["F.Parent=R game.StarterPlayer.StarterPlayerScripts.Pokaz.Source=[==[%s]==]" % pokaz, SPRZATAJ,
            "for _,a in {'Efekt','Tempo','BezPrzyciskow','UstawCzas','Czas','Gotowy'} do workspace:SetAttribute(a,nil) end return 'ok'"]
    o.luau("\n".join(kod), "Edit")


SPRZATAJ = ("for _,x in workspace:GetChildren() do if x:GetAttribute('Wygenerowane') or x.Name=='TloSzkicu' then x:Destroy() end end "
            "local b=game.Lighting:FindFirstChild('BloomSzkicu') if b then b:Destroy() end")


def klatki(o, efekt, out, czasy):
    wgraj(o)
    kam = json.loads(o.luau("local k=require(game.ReplicatedStorage.Efekty.%s:Clone()).KAMERA workspace.CurrentCamera.FieldOfView=k[3] "
                            "return game.HttpService:JSONEncode({k[1].X,k[1].Y,k[1].Z,k[2].X,k[2].Y,k[2].Z})" % efekt, "Edit"))
    for t in czasy:
        print("%.2f s:" % t, o.luau(SPRZATAJ + (
            "\nlocal m=game.ReplicatedStorage.Efekty.%s:Clone() local A=require(m) require(m.Studio)(workspace,game.Lighting)"
            "\nlocal c0=os.clock() local e=A.nowy(workspace) local c1=os.clock() for i=1,5 do e:ustaw(%f) end"
            "\nreturn string.format('budowa %%.0f ms, klatka %%.1f ms',(c1-c0)*1e3,(os.clock()-c1)*200)") % (efekt, t), "Edit"))
        o.zrzut(os.path.join(out, "k%03d.jpg" % round(t * 100)), "Edit", kam)
    o.luau(SPRZATAJ, "Edit")


def wybierz(o, efekt):
    o.luau("workspace:SetAttribute('Efekt','%s') local k=0 while workspace:GetAttribute('Gotowy')~='%s' do task.wait(0.05) k+=1 assert(k<200,'efekt się nie zbudował') end" % (efekt, efekt), "Client")


def play(o, efekt, out, czasy):
    wybierz(o, efekt)
    for t in czasy:
        # przeskok przez koniec pętli: wstęgi przechodzą wyłączenie i włączenie jak w prawdziwym biegu
        o.luau("local w=workspace w:SetAttribute('BezPrzyciskow',true) w:SetAttribute('Tempo',0) "
               "for _,x in {0,%f,%f} do w:SetAttribute('UstawCzas',x) task.wait(0.08) end" % (max(0, t - 0.02), t), "Client")
        o.zrzut(os.path.join(out, "k%03d.jpg" % round(t * 100)), "Client")


PARZYSTE = "crop=trunc(iw/2)*2:trunc(ih/2)*2,"  # okno Studio miewa nieparzystą szerokość, a x264 jej nie przyjmuje


def film(o, efekt, out):
    wybierz(o, efekt)
    dl = float(o.luau("return require(game.ReplicatedStorage.Efekty.%s).DLUGOSC" % efekt, "Client"))
    tempo = max(0.1, dl / 25)  # nagranie w Studio kończy się po ok. 30 s, a musi zmieścić całą pętlę
    print(o.luau("local w=workspace w:SetAttribute('BezPrzyciskow',true) w:SetAttribute('Tempo',1) local n,m,t0=0,0,os.clock() "
                 "local c=game:GetService('RunService').PreRender:Connect(function(d) n+=1 m=math.max(m,d) end) task.wait(5) c:Disconnect() "
                 "local f=n/(os.clock()-t0) w:SetAttribute('Tempo',%f) w:SetAttribute('UstawCzas',%f) task.wait(8) "
                 "return string.format('Play: %%.0f kl./s, najdłuższa klatka %%.0f ms',f,m*1000)" % (tempo, (dl - 9.2 * tempo) % dl), "Client"))  # 8 s rozbiegu + 1,2 s obcięte niżej: film zaczyna się w t = 0
    v = lambda st: o.s.call("video_capture", dict(is_start=st, datamodel_type="Client", studio_id=o.id), timeout=120)
    v(True)
    czas = dl / tempo + 2.5
    while czas > 0:
        o.luau("task.wait(%f)" % min(czas, 30), "Client", timeout=60)
        czas -= 30
    plik = json.loads(v(False)["text"])["artifacts"]["video"]
    o.luau("workspace:SetAttribute('Tempo',1) workspace:SetAttribute('BezPrzyciskow',nil)", "Client")
    ff = ["ffmpeg", "-v", "error", "-y"]
    we = ["-ss", "1.2", "-t", str(dl / tempo), "-i", plik, "-an"]
    ko = ["-c:v", "libx264", "-crf", "13", "-preset", "veryfast", "-pix_fmt", "yuv420p"]
    n, w = os.path.join(out, "normalnie.mp4"), os.path.join(out, "wolno.mp4")
    ma = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", plik],
                              capture_output=True, text=True, check=True).stdout)
    if ma < 1.2 + dl / tempo:
        sys.exit("Nagranie urwane: %.1f s zamiast %.1f s" % (ma, 1.2 + dl / tempo))
    pp = [subprocess.Popen(ff + we + ["-vf", PARZYSTE + "setpts=PTS*%f,fps=300,tmix=frames=3,fps=60" % tempo] + ko + [n]),
          subprocess.Popen(ff + we + ["-vf", PARZYSTE + "setpts=PTS*%f,fps=60" % (tempo * 4)] + ko + [w])]
    if any(p.wait() for p in pp):
        sys.exit("ffmpeg nie złożył filmu")
    lista = os.path.join(out, "lista.txt")
    open(lista, "w").write("file normalnie.mp4\n" * 3 + "file wolno.mp4\n")
    subprocess.run(ff + ["-f", "concat", "-i", lista, "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-movflags", "+faststart",
                         os.path.join(out, "film.mp4")], check=True)
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-stream_loop", "1", "-i", n, "-vf", "scale=172:80", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True, check=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 80, 172, 3).astype(float)
    d = np.abs(np.diff(a, axis=0)).mean((1, 2, 3))
    k = len(a) // 2
    print("klatek w pętli %d, szew %.2f, sąsiednie %s, największa zmiana %.1f w %.2f s" % (
        k, d[k - 1], np.round(np.r_[d[k - 4:k - 1], d[k:k + 3]], 2).tolist(), d[:k].max(), d[:k].argmax() / 60))


def alfa(o, efekt, out, od=0.0, do=None, fps=60):
    """Każda klatka na czarnym i na szarym tle (atrybut TloKolor w Studio.luau efektu). Z różnicy wychodzi krycie."""
    import io
    import numpy as np
    from concurrent.futures import ThreadPoolExecutor
    from PIL import Image
    wybierz(o, efekt)
    if do is None:
        do = float(o.luau("local m=require(game.ReplicatedStorage.Efekty.%s) return m.FILM or m.DLUGOSC" % efekt, "Client"))
    n0, n1 = round(od * fps), round(do * fps)
    zdj = lambda: o.s.call("screen_capture", dict(capture_id="k", datamodel_type="Client", studio_id=o.id))["images"][0]

    def licz(nr, cz, sz):
        c, s = (np.asarray(Image.open(io.BytesIO(x)).convert("RGB"), np.float32) / 255 for x in (cz, sz))
        # samo tło: mediana pasa u góry kadru
        tc, ts = np.median(c[:6], axis=(0, 1)), np.median(s[:6], axis=(0, 1))
        a = 1 - ((s - c) / (ts - tc)).mean(2)
        a = np.clip((a - 0.03) / 0.94, 0, 1)
        c = np.clip(c - tc, 0, 1)
        a = np.maximum(a, np.where(c.max(2) > 0.035, c.max(2), 0))  # światło dodawane: krycie co najmniej równe jasności
        rgb = np.where(a[..., None] > 0, c / np.maximum(a, 1e-3)[..., None], 0)
        Image.fromarray((np.dstack([np.clip(rgb, 0, 1), a]) * 255 + 0.5).astype(np.uint8), "RGBA").save(
            os.path.join(out, "a%04d.png" % nr), compress_level=1)

    ust = "local w=workspace w:SetAttribute('TloKolor',Color3.fromRGB(%d,%d,%d)) %s for _=1,2 do game:GetService('RunService').PreRender:Wait() end"
    o.luau("local w=workspace w:SetAttribute('BezPrzyciskow',true) w:SetAttribute('Tempo',0)", "Client")
    with ThreadPoolExecutor(4) as pula:
        zad = []
        try:
            for nr in range(n0, n1):
                o.luau(ust % (0, 0, 0, "w:SetAttribute('UstawCzas',%f)" % (nr / fps)), "Client")
                cz = zdj()
                o.luau(ust % (110, 110, 110, ""), "Client")
                zad.append(pula.submit(licz, nr, cz, zdj()))
        finally:
            o.luau("local w=workspace w:SetAttribute('TloKolor',nil) w:SetAttribute('Tempo',1) w:SetAttribute('BezPrzyciskow',nil)", "Client")
        for z in zad:
            z.result()
    print("klatek:", len(zad))


def arkusz(out, czasy, kol=3, W=640):
    from PIL import Image, ImageDraw
    ims = [Image.open(os.path.join(out, "k%03d.jpg" % round(t * 100))).convert("RGB") for t in czasy]
    H = round(W * ims[0].height / ims[0].width)
    a = Image.new("RGB", (W * kol, H * ((len(ims) + kol - 1) // kol)))
    for i, (t, im) in enumerate(zip(czasy, ims)):
        im = im.resize((W, H))
        ImageDraw.Draw(im).text((8, 6), "%.2f s" % t, fill="white")
        a.paste(im, (i % kol * W, i // kol * H))
    a.save(os.path.join(out, "arkusz.jpg"), quality=90)


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("wgraj", "klatki", "play", "film", "alfa") or (a[0] != "wgraj" and len(a) < 3):
        sys.exit(__doc__)
    with SM.StudioMCP(timeout=90) as s:
        o = Okno(s)
        if a[0] == "wgraj":
            return wgraj(o)
        efekt, out, czasy = a[1], a[2], [float(x) for x in a[3:]]
        if efekt not in zrodla()[0]:
            sys.exit("Nie ma efektu %s. Są: %s" % (efekt, ", ".join(zrodla()[0])))
        os.makedirs(out, exist_ok=True)
        if a[0] == "alfa":
            return alfa(o, efekt, out, *czasy)
        if a[0] == "film":
            return film(o, efekt, out)
        (klatki if a[0] == "klatki" else play)(o, efekt, out, czasy)
    if czasy:
        arkusz(out, czasy)


if __name__ == "__main__":
    main()
