# -*- coding: utf-8 -*-
"""sklep.py [id ...] : ikony karnetów i produktów (512×512) z modeli gry, do założenia sprzedaży w Roblox.
Id, nazwy i ceny są w gra/wspolne/Dane.luau (D.karnety, D.produkty). Karnety Roblox przycina do koła, więc wszystko trzyma się środka.
Wynik: grafika/sklep/<id>.png i arkusz grafika/sklep.jpg."""
import io, os, re, sys
TU = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, TU)
from plakaty import CSS, BLASK, Przegladarka, promienie, tekst  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

DANE = open(os.path.join(TU, '..', 'gra', 'wspolne', 'Dane.luau'), encoding='utf-8').read()
POZ = {m[0]: (m[1], int(m[2])) for m in re.findall(r'\{ id = "(\w+)", nazwa = "([^"]+)", cena = (\d+), nr = \d+', DANE)}
NIEB, ZIEL, FIOL, ZLOTY, ROZ, POM, MORSKI = ('#46BEFF', '#279FEE'), ('#74DB5E', '#50C247'), ('#A277FF', '#8452F2'), ('#FFD24A', '#F8AE22'), ('#FF86B2', '#F2608F'), ('#FFA04A', '#F58223'), ('#3FD9C9', '#20BBB0')
# o = ('kot'|'rzecz', id, bok px, x %, y %, obrót, {opcje ikona()})
def r(id, px, x, y, ob=0, **k): return ('rzecz', id, px, x, y, ob, k)
def k(id, px, x, y, ob=0, **o): return ('kot', id, px, x, y, ob, dict(dict(klip='wiwat', t=.35, ry=0, dir=[0, .12, 1]), **o))
def cien(id, px, x=50, y=44): return k(id, px, x, y) + ('cien',)


IKONY = {
    'rybki2': (NIEB, [r('ryba', 250, 37, 36, -14), r('ryba', 250, 62, 50, 10)], '2X', 150),
    'vip': (ZLOTY, [k('hero', 330, 50, 53), r('korona', 170, 50, 19, -4, ry=0)], 'VIP', 140),
    'luck2': (ZIEL, [r('i_koniczyna', 330, 50, 41, -8)], '2X', 150),
    'auto': (FIOL, [r('karton', 300, 46, 41, -4), r('i_zebatka', 150, 73, 27, 12)], 'AUTO', 118),
    'wiecej': (ROZ, [k('ninja', 210, 25, 46, -8), k('chef', 210, 75, 46, 8), k('hero', 270, 50, 43)], '+6 CATS', 88),
    'zestaw': (POM, [r('i_prezent', 210, 73, 45, 8), k('bucket', 300, 40, 42, -4)], 'STARTER', 92),
    'pudla3': (MORSKI, [r('karton', 200, 29, 33, -8), r('karton', 200, 71, 33, 8), r('karton', 240, 50, 50)], '3 BOXES', 88),
    'pudla10': (ROZ, [r('karton', 150, 50, 17)] + [r('karton', 150, x, 32) for x in (36, 64)] + [r('karton', 150, x, 48) for x in (22, 50, 78)] + [r('karton', 128, x, 63) for x in (17, 39, 61, 83)], '10 BOXES', 88),
    'rybkiM': (NIEB, [r('ryba', 200, 32, 29, -18), r('ryba', 200, 68, 31, 16), r('ryba', 230, 50, 52)], 'FISH', 118),
    'rybkiD': (('#3B7BFF', '#2459E0'), [r('ryba', 150, x, y, o) for x, y, o in ((50, 14, -8), (30, 24, -20), (70, 24, 18), (18, 40, 8), (44, 36, -4), (72, 41, 10), (30, 55, -12), (56, 55, 6), (82, 57, 20))], 'SO MUCH FISH', 58),
    'serwer': (ZIEL, [r('i_koniczyna', 270, 50, 30, -6), k('box', 150, 20, 53, -8), k('sushi', 150, 80, 53, 8), k('hero', 160, 50, 58)], 'FOR EVERYONE', 60),
    'kot_rare': (('#5FC0FF', '#3A9BF0'), [cien('chef', 430)], 'RARE', 112),
    'kot_epic': (('#C98BFF', '#A459F0'), [cien('disco', 430)], 'EPIC', 118),
    'kot_legendary': (('#FFC94A', '#F79A1E'), [cien('rocket', 430)], 'LEGENDARY', 76),
    'kot_mythic': (('#FF72B4', '#E03A86'), [cien('triton', 440)], 'MYTHIC', 100),
}


def obraz(url, o):
    ciemny = len(o) > 7
    f = ' '.join(f'drop-shadow({a}px {b}px 0 #fff)' for a, b in ((4, 0), (-4, 0), (0, 4), (0, -4))) if not ciemny else ''
    f = ('brightness(0) ' + ' '.join(f'drop-shadow({a}px {b}px 0 #FFE46B)' for a, b in ((5, 0), (-5, 0), (0, 5), (0, -5))) if ciemny else f) + ' drop-shadow(0 8px 8px rgba(30,0,60,.35))'
    return f'<img src="{url}" style="left:{o[3]}%;top:{o[4]}%;width:{o[2]}px;translate:-50% -50%;rotate:{o[5]}deg;filter:{f}">'


def main(ktore):
    os.makedirs(os.path.join(TU, 'sklep'), exist_ok=True)
    with Przegladarka(300, 300) as s:
        st = s.context.browser.new_context(viewport=dict(width=512, height=512)).new_page()
        for n in ktore:
            (a, b), el, t, px = IKONY[n]
            h = promienie(a, b, 16, 50, 42) + BLASK % '255,255,255,.7' + ''.join(obraz(s.evaluate('([t,i,p,o])=>ikona(t,i,p,o)', [o[0], o[1], o[2], o[6]]), o) for o in el)
            if len(el[0]) > 7: h += tekst('?', 82, 20, 150, '#FFE46B', 10)
            h += tekst(t, 50, 80, px, '#fff', -3)
            st.set_content(f'<style>{CSS}</style><div id="k" style="width:512px;height:512px">{h}</div>'); st.evaluate('document.fonts.ready.then(()=>1)'); st.wait_for_timeout(60)
            Image.open(io.BytesIO(st.screenshot(type='png'))).convert('RGB').save(os.path.join(TU, 'sklep', n + '.png'))
    ark = Image.new('RGB', (5 * 300, 3 * 340), '#F4EEE6'); d = ImageDraw.Draw(ark)
    for i, n in enumerate(IKONY):
        p = os.path.join(TU, 'sklep', n + '.png'); x, y = (i % 5) * 300, (i // 5) * 340
        if os.path.exists(p): ark.paste(Image.open(p).resize((280, 280)), (x + 10, y + 10))
        d.text((x + 14, y + 298), '%s | %s | %d R$' % (n, *POZ[n]), fill='#2A1138')
    ark.save(os.path.join(TU, 'sklep.jpg'), quality=90)


if __name__ == '__main__': main(sys.argv[1:] or list(IKONY))
