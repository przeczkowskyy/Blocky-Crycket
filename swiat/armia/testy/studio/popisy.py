# -*- coding: utf-8 -*-
"""popisy.py [nr pudła albo id kota ...] : z bliska popis każdego kota po otwarciu (szukanie przenikania brył); arkusz na pudło, wiersz = kot, 5 klatek co ok. pół sekundy.
Trzeba stać w domu z włączonym Play (play.py start czekaj)."""
import base64, io, json, os, re, sys, time
from PIL import Image, ImageDraw
from wspolne import StudioMCP, SID, TU, WYNIK, maska

DANE = open(os.path.join(TU, '..', '..', 'gra', 'wspolne', 'Dane.luau'), encoding='utf-8').read()
PUDLA = [re.findall(r'kot = "(\w+)"', w) for w in re.findall(r'\{ id = "\w+", nazwa = "[^"]+", cena = [^\n]+\n\s*koty = \{([^\n]+)', DANE)]
ID = [x for x in sys.argv[1:] if not x.isdigit()]
KTORE = [int(x) for x in sys.argv[1:] if x.isdigit()] + ([0] if ID else []) or range(1, len(PUDLA) + 1)
KL, W, H = 5, 560, 420
with StudioMCP(timeout=60) as s:
    def k(kod): return maska(s.call('execute_luau', dict(studio_id=SID, code='local G=game.Players.LocalPlayer.PlayerGui local P=G:FindFirstChild("ArmiaProba")\n' + kod, datamodel_type='Client'))['text'])
    def klatka():
        b = s.call('screen_capture', dict(studio_id=SID, capture_id='popis', datamodel_type='Client'))['images'][0]
        b = b['data'] if isinstance(b, dict) else b
        im = Image.open(io.BytesIO(base64.b64decode(b) if isinstance(b, str) else b)).convert('RGB')
        w, h = im.size; sr = w / 2; wys = h * 0.80; szer = wys * W / H
        return im.crop((int(sr - szer / 2), int(h * 0.10), int(sr + szer / 2), int(h * 0.90))).resize((W, H))
    for nr in KTORE:
        koty = PUDLA[nr - 1] if nr else ID; ark = Image.new('RGB', (KL * W, len(koty) * H)); t0 = time.time()
        for i, kot in enumerate(koty):
            k('task.spawn(function() P:Invoke("losuj", %d, {{"%s",1}}) end) return 1' % (nr or next(n for n, p in enumerate(PUDLA, 1) if kot in p), kot))
            for _ in range(80):
                time.sleep(0.2)
                if 'tak' in k('for _,t in G:GetDescendants() do if t:IsA("TextLabel") and t.Text=="TAP TO CONTINUE" and t.Visible then return "tak" end end return "nie"'): break
            for j in range(KL):
                im = klatka(); ImageDraw.Draw(im).text((6, 4), '%s %d' % (kot, j), fill=(255, 0, 90)); ark.paste(im, (j * W, i * H)); time.sleep(0.12)
            for _ in range(40):
                k('P:Invoke("dotknij") return 1'); time.sleep(0.25)
                if '"losuje":false' in k('return game:GetService("HttpService"):JSONEncode(P:Invoke("stan"))'): break
        cel = os.path.join(WYNIK, 'zrzuty', 'popisy_%d.jpg' % nr); ark.save(cel, quality=88); print(nr, koty, '%.0f s' % (time.time() - t0), flush=True)
