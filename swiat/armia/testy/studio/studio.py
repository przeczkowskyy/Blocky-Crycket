# -*- coding: utf-8 -*-
"""Pomocnik: studio.py luau <plik|-> [Edit|Client|Server] ; studio.py konsola ; studio.py zrzut <nazwa> [Edit|Client] [cx cy cz lx ly lz] ; studio.py play 1|0"""
import sys, re, os, base64, collections
from wspolne import StudioMCP, SID, WYNIK, maska  # noqa: F401
TU = WYNIK
def main(a):
    with StudioMCP() as s:
        if a[0] == 'luau':
            kod = sys.stdin.read() if a[1] == '-' else open(a[1], encoding='utf-8').read()
            r = s.call('execute_luau', dict(studio_id=SID, code=kod, datamodel_type=a[2] if len(a) > 2 else 'Edit'))
            print(maska(r['text'])[:12000])
        elif a[0] == 'k':   # krótki kod po stronie klienta (P = ArmiaProba) albo serwera ("s")
            if a[1] == 's': kod, dm = 'local P=game.ServerScriptService.Armia.ArmiaProba\n' + a[2], 'Server'
            else: kod, dm = 'local P=game.Players.LocalPlayer.PlayerGui.ArmiaProba\n' + a[1], 'Client'
            r = s.call('execute_luau', dict(studio_id=SID, code=kod, datamodel_type=dm)); print(maska(r['text'])[:3000])
        elif a[0] == 'konsola':
            r = s.call('get_console_output', dict(studio_id=SID))
            t = maska(r['text'])
            l = [w for w in t.split('\n') if w.strip() and not w.startswith('Stack ')]
            c = collections.OrderedDict()
            for w in l:
                w = re.sub(r'^\d\d:\d\d:\d\d(\.\d+)?', '', w)
                c[w] = c.get(w, 0) + 1
            for w, n in c.items():
                print(('%4dx ' % n if n > 1 else '      ') + w[:260])
        elif a[0] == 'zrzut':
            d = dict(studio_id=SID, capture_id=a[1], datamodel_type=a[2] if len(a) > 2 else 'Client')
            if len(a) >= 9:
                v = [float(x) for x in a[3:9]]
                d['camera_position'], d['look_at_position'] = v[:3], v[3:]
            r = s.call('screen_capture', d)
            for i, im in enumerate(r['images']):
                b = im['data'] if isinstance(im, dict) else im
                if isinstance(b, str): b = base64.b64decode(b)
                p = os.path.join(TU, 'zrzuty', '%s.jpg' % a[1]); os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, 'wb').write(b); print(p, len(b))
            if not r['images']: print(r['text'][:400])
        elif a[0] == 'seria':
            # seria <nazwa> <ile> <przerwa s> [klik x y] : kolejne klatki na jednym arkuszu
            import time, io
            from PIL import Image
            ile, prz = int(a[2]), float(a[3])
            if len(a) >= 7 and a[4] == 'klik':
                s.call('user_mouse_input', dict(studio_id=SID, datamodel_type='Client', actions=[dict(action='moveTo', x=float(a[5]), y=float(a[6])), dict(action='mouseButtonClick', mouse_button='left')]))
            if len(a) >= 6 and a[4] == 'luau':
                r = s.call('execute_luau', dict(studio_id=SID, code='local P=game.Players.LocalPlayer.PlayerGui.ArmiaProba\n' + a[5], datamodel_type='Client'))
                if r['is_error'] or 'rror' in r['text']: print(maska(r['text'])[:600])
            kl = []; t0 = time.time()
            for i in range(ile):
                r = s.call('screen_capture', dict(studio_id=SID, capture_id='%s_%d' % (a[1], i), datamodel_type='Client'))
                for im in r['images'][:1]:
                    b = im['data'] if isinstance(im, dict) else im
                    if isinstance(b, str): b = base64.b64decode(b)
                    kl.append((time.time() - t0, Image.open(io.BytesIO(b)).convert('RGB')))
                time.sleep(prz)
            kol = 3; sz = 800
            h = int(kl[0][1].height * sz / kl[0][1].width)
            rz = (len(kl) + kol - 1) // kol
            ark = Image.new('RGB', (kol * sz, rz * h))
            for i, (tt, im) in enumerate(kl): ark.paste(im.resize((sz, h)), ((i % kol) * sz, (i // kol) * h))
            p = os.path.join(TU, 'zrzuty', a[1] + '.jpg'); os.makedirs(os.path.dirname(p), exist_ok=True)
            ark.save(p, quality=86); print(p, ark.size, ' '.join('%.1f' % x for x, _ in kl))
        elif a[0] == 'klatki':
            # klatki <nazwa> x,y[,czekaj] x,y ... : klik i zrzut po każdym, wszystko na jednym arkuszu ("-" = bez klikania)
            import time, io
            from PIL import Image
            kl = []
            for i, k in enumerate(a[2:]):
                if k != '-':
                    v = [float(x) for x in k.split(',')]
                    s.call('user_mouse_input', dict(studio_id=SID, datamodel_type='Client', actions=[dict(action='moveTo', x=v[0], y=v[1]), dict(action='mouseButtonClick', mouse_button='left')]))
                    time.sleep(v[2] if len(v) > 2 else 0.7)
                r = s.call('screen_capture', dict(studio_id=SID, capture_id='%s_%d' % (a[1], i), datamodel_type='Client'))
                for im in r['images'][:1]:
                    b = im['data'] if isinstance(im, dict) else im
                    if isinstance(b, str): b = base64.b64decode(b)
                    kl.append(Image.open(io.BytesIO(b)).convert('RGB'))
            kol = 2 if len(kl) <= 4 else 3; sz = 1100 if kol == 2 else 800
            h = int(kl[0].height * sz / kl[0].width)
            rz = (len(kl) + kol - 1) // kol
            ark = Image.new('RGB', (kol * sz, rz * h))
            for i, im in enumerate(kl): ark.paste(im.resize((sz, h)), ((i % kol) * sz, (i // kol) * h))
            p = os.path.join(TU, 'zrzuty', a[1] + '.jpg')
            ark.save(p, quality=86); print(p, ark.size)
        elif a[0] == 'play':
            r = s.call('start_stop_play', dict(studio_id=SID, is_start=a[1] == '1')); print(r['text'][:300])
main(sys.argv[1:])
