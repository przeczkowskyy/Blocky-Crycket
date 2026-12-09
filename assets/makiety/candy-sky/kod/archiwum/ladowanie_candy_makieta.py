# ladowanie_candy_makieta.py <arkusz_drzewka.png> <okno_eq.png> <tlo> <repo> <out>   (env: TLO_LADOWANIE — wygenerowane tło)
# Makieta ekranu ładowania w stylu Candy Sky (Paweł 8.12): nowe tło (koty, kuźnia, farmienie, pety, krainy), bez nazwy gry —
# u góry puste miejsce na logo, na dole pasek postępu i wskazówka. Nic nie trafia do gry.
import sys, os
TU = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(TU, 'indeks_candy_makieta.py'), encoding='utf-8').read()
exec(_src[:_src.index('# =====')])
_p = open(os.path.join(TU, 'pety_candy_makieta.py'), encoding='utf-8').read()
exec(_p[_p.index('IK = os.path.join'):_p.index('PETY = {')])
IK = os.path.join(TU, 'pety_candy', 'pety_ikony')
os.makedirs(out, exist_ok=True)

t = Image.open(os.environ['TLO_LADOWANIE']).convert('RGB')
k_ = max(1920 / t.width, 1080 / t.height)
t = t.resize((round(t.width * k_), round(t.height * k_)), Image.LANCZOS)
x, y = (t.width - 1920) // 2, (t.height - 1080) // 2
t = t.crop((x, y, x + 1920, y + 1080))
PRZES = 56                                   # obraz o 56 px w górę: pety z pierwszego planu nie chowają się pod paskiem
e = Image.new('RGB', (1920, 1080))
e.paste(t, (0, -PRZES))
e.paste(t.crop((0, 1080 - PRZES, 1920, 1080)).transpose(Image.FLIP_TOP_BOTTOM), (0, 1080 - PRZES))
e = e.convert('RGBA')
e.convert('RGB').save(os.path.join(out, 'ladowanie_tlo.jpg'), quality=93)

# dół: delikatne przyciemnienie pod paskiem, żeby napisy były czytelne na każdym tle
g = np.zeros((1080, 1920, 4), dtype=np.uint8)
g[..., :3] = (12, 26, 62)
g[..., 3] = (np.clip((np.arange(1080) - 880) / 200.0, 0, 1) ** 1.3 * 175).astype(np.uint8)[:, None]
e.alpha_composite(Image.fromarray(g, 'RGBA'))
d = ImageDraw.Draw(e)

# miejsce na logo (gra nie ma jeszcze nazwy)
if os.environ.get('LOGO', '1') == '1':
    lw, lh = 620, 150
    r = Image.new('RGBA', (lw * 3, lh * 3), (0, 0, 0, 0))
    dr = ImageDraw.Draw(r)
    dr.rounded_rectangle((0, 0, lw * 3 - 1, lh * 3 - 1), radius=120, fill=(255, 255, 255, 70))
    obw = [(0, 0, lw * 3 - 1, lh * 3 - 1)]
    import math
    # przerywana obwódka
    n = 54
    for i in range(n):
        if i % 2:
            continue
        a0, a1 = i / n, (i + 1) / n
        # obwód prostokąta bez zaokrągleń (wystarczy na znacznik miejsca)
        per = 2 * (lw + lh) * 3
        def pkt(u):
            s = u * per
            W_, H_ = lw * 3 - 13, lh * 3 - 13
            if s < W_: return (6 + s, 6)
            s -= W_
            if s < H_: return (6 + W_, 6 + s)
            s -= H_
            if s < W_: return (6 + W_ - s, 6 + H_)
            s -= W_
            return (6, 6 + max(0, H_ - s))
        p0, p1 = pkt(a0), pkt(a1)
        if abs(p0[0] - p1[0]) < 1 or abs(p0[1] - p1[1]) < 1:
            dr.line((p0, p1), fill=(255, 255, 255, 235), width=14)
    r = r.resize((lw, lh), Image.LANCZOS)
    wklej(e, r, 960, 100)
    tyt(d, 'GAME LOGO HERE', 960, 96, 40, barwa=(255, 255, 255))

# pasek postępu
BW, BH, BY = 1180, 60, 990
wklej(e, zaokr(BW, BH, BH // 2, (24, 44, 92, 255), INK + (255,), 5), 960, BY)
wklej(e, zaokr(BW - 16, BH - 16, (BH - 16) // 2, (58, 96, 160, 255)), 960, BY)
ul = 0.64
fw = int((BW - 16) * ul)
wklej(e, pigulka(P_ZOLTA, fw, BH - 12), 960 - (BW - 16) / 2 + fw / 2, BY)
tyt(d, f'{int(ul * 100)}%', 960, BY - 3, 33)
lapa = ik('lapa', 72)
wklej(e, lapa, 960 - (BW - 16) / 2 + fw, BY - 2)
tyt(d, 'LOADING...', 960 - BW / 2 + 12, BY - 56, 28, kotw='lm')
# wskazówka
wklej(e, zaokr(900, 42, 21, (18, 34, 76, 225), INK + (255,), 3), 960, 1050)
tw_ = d.textlength('TIP', font=font('LuckiestGuy.ttf', 23))
tekst = 'Pets in your team give bonuses in every fight'
tw2 = d.textlength(tekst, font=font('Fredoka.ttf', 23, 'SemiBold'))
x0 = 960 - (tw_ + 16 + tw2) / 2
tyt(d, 'TIP', x0, 1048, 23, kotw='lm', barwa=(255, 214, 64))
tresc(d, tekst, x0 + tw_ + 16, 1049, 23, barwa=(232, 244, 255), war='SemiBold')
e.convert('RGB').save(os.path.join(out, 'ekran_ladowania.jpg'), quality=92)
print('ok')
