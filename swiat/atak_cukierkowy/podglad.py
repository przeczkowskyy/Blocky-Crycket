#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd szkicu klatka po klatce w Edit (bez Play). Działa tylko na pliku szkicu, nigdy na grze.

python -B swiat/atak_cukierkowy/podglad.py <folder wyników> 0.1 0.2 0.3 …          # Edit
python -B swiat/atak_cukierkowy/podglad.py --play <folder wyników> 0.1 0.2 0.3 …   # w działającym Play (wierny bloom)
"""
import json, os, sys
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, "..", "..", "tools"))
import studio_mcp as SM

def czytaj(n):
    return open(os.path.join(TU, "zrodla", n), encoding="utf-8").read()

def main():
    arg = [a for a in sys.argv[1:] if a != "--play"]
    play = "--play" in sys.argv
    out, czasy = arg[0], [float(x) for x in arg[1:]]
    os.makedirs(out, exist_ok=True)
    with SM.StudioMCP(timeout=60) as s:
        lista = s.studios()
        moje = [x for x in lista if not x.get("persistedToCloud") and x.get("file")]
        if len(moje) != 1:
            sys.exit("Potrzebny dokładnie jeden otwarty plik szkicu, jest: %d" % len(moje))
        sid = moje[0]["id"]
        if play:
            for t in czasy:
                # trzy kolejne chwile, żeby wstęgi przeszły przez wyłączenie i włączenie jak w pętli
                kod = ("workspace:SetAttribute('BezPrzyciskow',true) workspace:SetAttribute('Tempo',0)\n"
                       "for _,x in {2.1,%f,%f} do workspace:SetAttribute('UstawCzas',x) task.wait(0.08) end return 'ok'") % (max(0, t - 0.02), t)
                s.call("execute_luau", dict(code=kod, datamodel_type="Client", studio_id=sid))
                zapisz(s.call("screen_capture", dict(capture_id="p%03d" % round(t * 100), datamodel_type="Client", studio_id=sid)),
                       os.path.join(out, "k%03d.jpg" % round(t * 100)))
            return arkusz(out, czasy)
        kod = ("local R=game.ReplicatedStorage local z=R:FindFirstChild('Atak') if z then z:Destroy() end\n"
               "local m=Instance.new('ModuleScript') m.Name='Atak' m.Source=[==[%s]==]\n"
               "local n=Instance.new('ModuleScript') n.Name='Studio' n.Source=[==[%s]==] n.Parent=m m.Parent=R\n"
               "local p=game.StarterPlayer.StarterPlayerScripts:FindFirstChild('Pokaz') if p then p.Source=[==[%s]==] end\n"
               "return 'ok'") % (czytaj("Atak/init.luau"), czytaj("Atak/Studio.luau"), czytaj("Pokaz.client.luau"))
        print(tekst(s.call("execute_luau", dict(code=kod, datamodel_type="Edit", studio_id=sid)))[:600])
        s.call("execute_luau", dict(code="for _,n in {'SzkicEpickiAtak','TloSzkicu'} do local x=workspace:FindFirstChild(n) if x then x:Destroy() end end return 1", datamodel_type="Edit", studio_id=sid))
        for t in czasy:
            kod = ("local T=workspace:FindFirstChild('T') if T then T:Destroy() end\n"
                   "local st=workspace:FindFirstChild('SzkicEpickiAtak') if st then st:Destroy() end\n"
                   "local m=game.ReplicatedStorage.Atak:Clone() local A=require(m) require(m.Studio)(workspace,game.Lighting)\n"
                   "workspace.CurrentCamera.FieldOfView=42\n"
                   "local c0=os.clock() local e=A.nowy(workspace) local c1=os.clock() e:ustaw(%f) e:ustaw(%f) local c2=os.clock()\n"
                   "return string.format('budowa %%.0f ms, klatka %%.1f ms',(c1-c0)*1e3,(c2-c1)*500)") % (t, t)
            print(t, tekst(s.call("execute_luau", dict(code=kod, datamodel_type="Edit", studio_id=sid)))[:600])
            w = s.call("screen_capture", dict(capture_id="k%03d" % round(t * 100), datamodel_type="Edit", studio_id=sid,
                                              camera_position=[0.6, 6.8, 23], look_at_position=[0.6, 5, 0]))
            zapisz(w, os.path.join(out, "k%03d.jpg" % round(t * 100)))
    if czasy:
        arkusz(out, czasy)

def tekst(w):
    return w["text"]

def zapisz(w, plik):
    import base64
    for c in w["raw"].get("content", []):
        if c.get("type") == "image":
            open(plik, "wb").write(base64.b64decode(c["data"]))

def arkusz(out, czasy):
    from PIL import Image, ImageDraw
    k = 3
    ims = [(t, Image.open(os.path.join(out, "k%03d.jpg" % round(t * 100))).convert("RGB")) for t in czasy]
    W = 640
    H = round(W * ims[0][1].height / ims[0][1].width)
    a = Image.new("RGB", (W * k, H * ((len(ims) + k - 1) // k)))
    for i, (t, im) in enumerate(ims):
        im = im.resize((W, H))
        ImageDraw.Draw(im).text((8, 6), "%.2f s" % t, fill="white")
        a.paste(im, (i % k * W, i // k * H))
    a.save(os.path.join(out, "arkusz.jpg"), quality=90)

if __name__ == "__main__":
    main()
