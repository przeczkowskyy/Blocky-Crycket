# -*- coding: utf-8 -*-
"""plakaty.py [nazwa ...] : ikona i miniatury gry z prawdziwych modeli (modele/plakat.js), bez generatora obrazów.
Wynik: grafika/<nazwa>.jpg. Szanse na plakatach muszą zgadzać się z gra/wspolne/Dane.luau."""
import base64, io, os, sys, time
TU = os.path.dirname(os.path.abspath(__file__)); NARZ = os.path.join(TU, '..', 'narzedzia'); sys.path.insert(0, NARZ)
from modele import Przegladarka  # noqa: E402
from PIL import Image  # noqa: E402

FONT = base64.b64encode(open(os.path.join(TU, '..', 'pokaz', 'luckiest-guy.woff2'), 'rb').read()).decode()
CSS = """@font-face{font-family:LG;src:url(data:font/woff2;base64,%s) format('woff2')}
*{box-sizing:border-box}body{margin:0;overflow:hidden;font-family:LG;color:#fff;text-align:center}#k{position:relative;overflow:hidden}
#k>*{position:absolute}.t{line-height:.92;white-space:nowrap;-webkit-text-stroke:.24em #2A1138;paint-order:stroke fill;stroke-linejoin:round;filter:drop-shadow(0 .09em 0 #2A1138)}
.pr{position:absolute;left:50%%;top:50%%;width:240%%;aspect-ratio:1;translate:-50%% -50%%}""" % FONT


def promienie(a, b, ile=22, cx=50, cy=50):
    k = 360 / ile
    return f'<div class="pr" style="left:{cx}%;top:{cy}%;background:repeating-conic-gradient({a} 0 {k / 2}deg,{b} {k / 2}deg {k}deg)"></div>'


def tekst(s, x, y, px, kolor='#fff', obr=0, dod=''):
    return f'<div class="t" style="left:{x}%;top:{y}%;font-size:{px}px;color:{kolor};translate:-50% -50%;rotate:{obr}deg;{dod}">{s}</div>'


def kot(id, poz, obr=(0, 0, 0), sk=1, klip='spadanie', t=.2, **o): return dict(typ='kot', id=id, poz=poz, obr=obr, sk=sk, klip=klip, t=t, **o)


# ------------------------------------------------------------------ sceny
BLASK = '<div style="inset:0;background:radial-gradient(circle at 50%% 46%%,rgba(%s),rgba(255,255,255,0) 60%%)"></div>'


def krol_je(w, h, dx=0):
    """Król wciąga armię, bohater ucieka prosto na widza"""
    return dict(w=w, h=h, cam=(0, 9, 52), cel=(0, 13.3, 0), fov=39, przechyl=-3, el=[
        dict(typ='krol', poz=(12.5 + dx, 0, -8), obr=(0, -17, 0), glowa=dict(poz=(-17 - dx, 21.5, 21 - dx * .3), obr=(16, -14, 6), sk=1.2, paszcza=42), luk=(2, 12, -8), dal=16, powieki=(8, 16),
             wSrodku=[kot('banana', (-1.6, 14.5, -.5), (20, 30, 40), 1.1), kot('disco', (2.2, 17.5, -1), (-30, -20, 160), 1.1), kot('yarn', (-1, 21, -1.4), (10, 160, -30), 1.1), kot('donut', (1.6, 24.6, -1), (-20, 20, 70), 1.1)]),
        kot('sushi', (-10.6, 13.2, 14), (-30, 40, 24), 1.05), kot('ninja', (-1.4 + dx * .9, 9.4 + dx * .5, 17), (-20, -50, -46), 1.15), kot('box', (-20.5, 16.4, 8), (-20, 60, -30), 1.1),
        kot('knight', (-24.5, 24.5, 4), (10, 50, 60), 1.1), kot('cactus', (1.2, 22.4, 8), (30, -60, -80), 1)])


def bohater(w, h, poz=(-10.4, 2.6, 27), obr=(0, 22, 6), sk=1.95, klip='spadanie', t=.2, cel=(0, 13.3, 0)):
    return dict(w=w, h=h, cam=(0, 9, 52), cel=cel, fov=39, przechyl=-3, el=[kot('hero', poz, obr, sk, klip, t, oczy=1.2)])


# kolory pasów = kolory rzadkości w grze: zwykły, rzadki, legendarny, mityczny, sekretny
SZEREG = [('box', '1 IN 2', '#CBD3E0', '#B4BFD1', 440), ('yarn', '1 IN 60', '#4FB4FF', '#2F95EE', 530), ('rocket', '1 IN 500', '#FFC93F', '#F8A81F', 640), ('triton', '1 IN 5,000', '#FF6FB0', '#EE4590', 640), ('blackhole', '1 IN 100,000', '#3A2350', '#1B1022', 900)]
X = [0, 14.5, 30, 47, 66.5, 100]  # lewe krawędzie pasów w %


def szereg(o):
    h = ''
    for i, (id, s, a, b, px) in enumerate(SZEREG):
        l, r = X[i], X[i + 1]; sk = 3.4; p = lambda x, d: ('-2' if x == 0 else '102' if x == 100 else str(x + d))
        h += f'<div style="inset:0;clip-path:polygon({p(l, sk)}% 0,{p(r, sk)}% 0,{p(r, -sk)}% 100%,{p(l, -sk)}% 100%);background:#fff">' + promienie(a, b, 18, (l + r) / 2, 62) + '</div>'
        if i: h += f'<svg viewBox="0 0 100 100" preserveAspectRatio="none" style="inset:0;width:100%;height:100%"><line x1="{l + sk}" y1="0" x2="{l - sk}" y2="100" stroke="#fff" stroke-width=".55"/></svg>'
    for i, (id, s, a, b, px) in enumerate(SZEREG):
        sr = (X[i] + X[i + 1]) / 2 - .6; h += o[id].replace('left:0;top:0', f'left:{sr}%;bottom:{[15, 14, 12.5, 14, 10][i]}%;translate:-50% 0') + tekst('1 IN', sr - 1.6, 82.5, [50, 54, 58, 62, 76][i], '#fff', -3) + tekst(s[5:], sr - 1.4, 91.5, [118, 118, 118, 118, 142][i], '#fff' if i < 4 else '#FFB13D', -3)
    return h + tekst('HOW LUCKY ARE YOU?', 50, 10.5, 168, '#FFE23F', -2)


def jeden(id, px, klip='wiwat', t=.35, ry=0): return dict(w=px, h=int(px * 1.15), cam=(0, 3.6, 17), cel=(0, 3.05, 0), fov=27, el=[kot(id, (0, 0, 0), (0, ry, 0), 1, klip, t)])


UJECIA = {
    'miniatura_krol': dict(w=1920, h=1080, sceny=[('a', krol_je(1920, 1080), 'left:0;top:0', 0), ('b', bohater(1920, 1080), 'left:0;top:0', 1)],
        html=lambda o: promienie('#7A3FE0', '#6A2FD0', 24, 40, 45) + '<div style="inset:0;background:radial-gradient(circle at 34% 42%,rgba(255,170,240,.8),rgba(255,120,220,0) 48%)"></div>' + o['a'] + o['b']
        + tekst('<span style="color:#FFE23F">GET YOUR</span> CATS BACK!', 63.2, 90, 134, '#fff', -2)),
    # tło ekranu ładowania (gra/pierwsze/Ladowanie.client.luau): bez napisów, dół ciemniejszy pod pasek; telefon obcina górę i dół
    'ladowanie': dict(w=1920, h=1080, sceny=[('a', dict(krol_je(1920, 1080, 6), fov=44, cel=(0, 11, 0)), 'left:0;top:0', 0), ('b', dict(bohater(1920, 1080, poz=(-13.2, 1.9, 25), sk=2), fov=44, cel=(0, 11, 0)), 'left:0;top:0', 1)],
        html=lambda o: promienie('#7A3FE0', '#6A2FD0', 24, 42, 40) + '<div style="inset:0;background:radial-gradient(circle at 38% 40%,rgba(255,170,240,.8),rgba(255,120,220,0) 50%)"></div>' + o['a'] + o['b']
        + '<div style="inset:0;background:linear-gradient(to top,rgba(30,10,46,.85),rgba(30,10,46,.4) 20%,rgba(30,10,46,0) 40%)"></div>'),
    'miniatura_szanse': dict(w=1920, h=1080, sceny=[(id, jeden(id, px), 'left:0;top:0', 1) for id, _, _, _, px in SZEREG], html=szereg),
    'ikona_paszcza': dict(w=1024, h=1024, sceny=[
        ('a', dict(w=1024, h=1024, cam=(0, 12, 38), cel=(0, 3.9, 0), fov=27.5, przechyl=4, el=[dict(typ='krol', samaPaszcza=1, glowa=dict(poz=(0, 5, 0), obr=(-26, 0, 0), sk=1.02, paszcza=80), luk=(0, 10, -30), dal=14)]), 'left:0;top:0', 0),
        ('b', dict(w=1024, h=1024, cam=(0, 12, 38), cel=(0, 3.9, 0), fov=27.5, przechyl=-3, el=[kot('hero', (0, -4.4, 9), (-10, 8, 0), 1.95, 'spadanie', .2, oczy=1.25)]), 'left:0;top:0', 1)],
        html=lambda o: promienie('#FFD43B', '#FFBF1F', 20, 50, 45) + BLASK % '255,255,255,.85' + o['a'] + o['b']),
    'ikona_czarna_dziura': dict(w=1024, h=1024, sceny=[('b', dict(w=1024, h=1024, cam=(0, 4.4, 15), cel=(0, 3.35, 0), fov=24, przechyl=-6, el=[kot('blackhole', (0, 0, 0), (0, 10, 0), 1, 'wiwat', .35)]), 'left:0;top:0', 1)],
        html=lambda o: promienie('#8E3BFF', '#6A1FE0', 20, 50, 45) + BLASK % '255,190,90,.95' + o['b']),
}


def obrys(biel):
    c = '#fff' if biel else '#2A1138'; r = 4 if biel else 2
    return ' '.join(f'drop-shadow({x}px {y}px 0 {c})' for x, y in ((r, 0), (-r, 0), (0, r), (0, -r))) + (' drop-shadow(0 0 2px #2A1138) drop-shadow(0 0 2px #2A1138)' if biel else '') + ' drop-shadow(0 14px 16px rgba(30,0,60,.38))'


def main(ktore):
    t0 = time.time()
    with Przegladarka(400, 300) as s:
        s.evaluate("import('/modele/plakat.js')"); st = s.context.browser.new_context().new_page()
        for n in ktore:
            u = UJECIA[n]; o = {}
            for klucz, sc, styl, biel in u['sceny']:
                url = s.evaluate('o=>plakat(o)', sc); o[klucz] = f'<img src="{url}" style="{styl};width:{sc["w"]}px;height:{sc["h"]}px;filter:{obrys(biel)}">'
            st.set_viewport_size(dict(width=u['w'], height=u['h']))
            st.set_content(f'<style>{CSS}</style><div id="k" style="width:{u["w"]}px;height:{u["h"]}px">{u["html"](o)}</div>'); st.evaluate('document.fonts.ready.then(()=>1)'); st.wait_for_timeout(150)
            Image.open(io.BytesIO(st.screenshot(type='png'))).convert('RGB').save(os.path.join(TU, n + '.jpg'), quality=94, subsampling=0); n == 'ladowanie' and Image.open(os.path.join(TU, n + '.jpg')).resize((1024, 576), Image.LANCZOS).save(os.path.join(TU, n + '.jpg'), quality=93, subsampling=0); print(n, '%.1f s' % (time.time() - t0), flush=True)


if __name__ == '__main__': main(sys.argv[1:] or list(UJECIA))
