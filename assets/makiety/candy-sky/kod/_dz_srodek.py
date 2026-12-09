# ---------- heksy (wersja 2) ----------
HW, HH = int(2 * R), int(SQ3 * R)
# Lico kafla (płaska część, zmierzona na arkuszu): od 0,12 do 0,84 wysokości; niżej jest rant. Wszystko, co się czyta, leży w licu.
LICO_GORA, LICO_DOL = -0.38, 0.34            # w ułamkach HH od środka kafla
Y_IKONA, BOK_IKONY = -0.185, 0.62            # środek ikony (HH) i bok pola ikony (R) — takie same w każdym heksie
Y_NAZWA1, Y_NAZWA2, Y_DOL = 0.085, 0.045, 0.268


def kafel(im):
    return im.resize((HW, HH), Image.LANCZOS)


K_BLADY, K_NIEB, K_ZLOTY, K_SZARY, K_ZIEL, K_FIOL = [kafel(x) for x in (H_BLADY, H_NIEB, H_ZLOTY, H_SZARY, H_ZIEL, H_FIOL)]
GEM = Image.open(os.path.join(AP, 'Gem.png')).convert('RGBA')
GEM = GEM.crop(GEM.getbbox())
_gem = {}


def gem(px):
    px = max(4, int(px))
    if px not in _gem:
        g = GEM.copy()
        g.thumbnail((px, px), Image.LANCZOS)
        _gem[px] = g
    return _gem[px]


# Statystyki: jeden zestaw ikon w całej grze — ten sam co na kartach przedmiotów i w ekwipunku (assets/processed/StatIkony).
STAT_IKONY = {'HexStr': 'StatIkony/Strength', 'HexCon': 'StatIkony/Constitution', 'HexInt': 'StatIkony/Intelligence',
              'HexDex': 'StatIkony/Dexterity', 'HexArmor': 'StatIkony/Armor', 'HexLuck': 'StatIkony/Luck'}
_ik = {}


def ikona(nazwa, bok):
    """Ikona wyrównana optycznie: skala wg pola nieprzezroczystych pikseli (nie samej ramki), punkt zaczepienia = środek
    między środkiem ramki a środkiem ciężkości. Zwraca (obraz, ax, ay)."""
    sc = STAT_IKONY.get(nazwa, nazwa if '/' in nazwa else 'DrzewkoHeksy/' + nazwa)
    klucz = (sc, bok)
    if klucz in _ik:
        return _ik[klucz]
    im = Image.open(os.path.join(AP, sc + '.png')).convert('RGBA')
    m = np.asarray(im.getchannel('A')) > 140
    ys, xs = np.where(m)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    sk = min(bok / max(x1 - x0, y1 - y0), 0.76 * bok / math.sqrt(m.sum()))
    ax = (0.5 * (x0 + x1) / 2 + 0.5 * xs.mean()) * sk
    ay = (0.5 * (y0 + y1) / 2 + 0.5 * ys.mean()) * sk
    im2 = im.resize((max(1, round(im.width * sk)), max(1, round(im.height * sk))), Image.LANCZOS)
    _ik[klucz] = (im2, ax, ay)
    return _ik[klucz]


WN_HEKSA = Image.new('L', (HW, HH), 0)
ImageDraw.Draw(WN_HEKSA).polygon(wielokat(HW / 2, HH * 0.48, R * 0.86), fill=255)


def ciecz(ulamek, faza=0.0, ampl=0.0):
    """Blady kafel, od dołu niebieska „ciecz” do wysokości poziomu; lustro może falować (animacja)."""
    if ulamek <= 0.003:
        return K_BLADY
    kf = K_BLADY.copy()
    y_l = HH * (0.86 - 0.74 * min(1.0, ulamek))
    pts = [(x, y_l + ampl * math.sin(x / HW * 2 * math.pi * 1.5 + faza)) for x in range(-4, HW + 5, 4)]
    m = Image.new('L', kf.size, 0)
    ImageDraw.Draw(m).polygon(pts + [(HW + 4, HH), (-4, HH)], fill=255)
    kf.paste(K_NIEB, (0, 0), m)
    linia = Image.new('L', kf.size, 0)
    ImageDraw.Draw(linia).line(pts, fill=255, width=5)
    kf.paste(Image.new('RGBA', kf.size, (226, 246, 255, 255)), (0, 0), ImageChops.multiply(linia, WN_HEKSA))
    return kf


def y_lustra(ulamek):
    return HH * (0.86 - 0.74 * ulamek) - HH / 2


def dwie_linie(nazwa):
    if len(nazwa) <= 10 or ' ' not in nazwa:
        return [nazwa]
    cz_ = nazwa.split(' ')
    naj = min(range(1, len(cz_)), key=lambda i: abs(len(' '.join(cz_[:i])) - len(' '.join(cz_[i:]))))
    return [' '.join(cz_[:naj]), ' '.join(cz_[naj:])]


def kafel_stanu(stan, szcz):
    if stan == 'czesc':
        return ciecz(szcz[0] / szcz[1])
    return {'start': K_ZLOTY, 'max': K_NIEB, 'wolny': K_BLADY, 'ukryty': K_SZARY}[stan]


def tresc_heksa(ob, cx, cy, ik, nazwa, stan, szcz, znaczek_px=None):
    """Zawartość heksa w stałej siatce: ikona, nazwa (1–2 linie), na dole cena / MAX / OPEN — wszystko w licu kafla."""
    d = ImageDraw.Draw(ob)
    if stan == 'ukryty':
        tyt(d, '?', cx, cy - HH * 0.02, R * 0.80, barwa=(226, 236, 248), obrys=0.07)
        return
    im, ax, ay = ikona(ik, int(R * BOK_IKONY))
    ob.alpha_composite(im, (int(round(cx - ax)), int(round(cy + HH * Y_IKONA - ay))))
    linie = dwie_linie(nazwa)
    if len(linie) == 2:
        for i, l in enumerate(linie):
            tyt(d, l, cx, cy + HH * (Y_NAZWA2 + 0.102 * i), R * 0.168, maks=R * (1.22 - 0.10 * i))
    else:
        tyt(d, nazwa, cx, cy + HH * Y_NAZWA1, R * 0.205, maks=R * 1.22)
    y_d = cy + HH * Y_DOL
    if stan == 'start':
        tyt(d, 'OPEN', cx, y_d, R * 0.185, barwa=(255, 246, 170))
    elif stan == 'max':
        tyt(d, 'MAX', cx, y_d, R * 0.20, barwa=(255, 221, 90))
    else:
        cena = szcz[2] if stan == 'czesc' else szcz
        if cena is not None:
            px = R * 0.185
            g = gem(R * 0.21)
            sz = g.width + 4 + d.textlength(str(cena), font=font('LuckiestGuy.ttf', px))
            assert sz <= R * 0.90, (nazwa, cena, sz)          # cena mieści się w licu na tej wysokości
            ob.alpha_composite(g, (int(cx - sz / 2), int(y_d - g.height / 2)))
            tyt(d, str(cena), cx - sz / 2 + g.width + 4, y_d, px, kotw='lm', barwa=(190, 240, 255))
    if stan == 'czesc':   # licznik poziomu w rogu, w całości na własnym kaflu (nie wchodzi na sąsiada)
        tyt(d, f'{szcz[0]}/{szcz[1]}', cx + R * 0.44, cy - HH * 0.285, znaczek_px or R * 0.20, barwa=(255, 221, 90))


# węzły Wojownika: (q, r, ikona, nazwa, stan, szczegół) — stan: start | max | czesc (poziom, maks, cena) | wolny (cena) | ukryty
WEZLY = [
    (0, 0, 'HexHero', 'HERO', 'start', None),
    (-1, 0, 'HexStr', 'STR I', 'czesc', (3, 5, 60)), (-1, 1, 'HexCon', 'CON I', 'czesc', (2, 5, 45)),
    (-1, -1, 'HexInt', 'INT I', 'wolny', 20), (-2, 0, 'HexDex', 'DEX I', 'wolny', 20),
    (-2, 1, 'HexArmor', 'ARMOR I', 'wolny', 20), (-2, 2, 'HexLuck', 'LUCK I', 'max', None),
    (-3, 1, None, '', 'ukryty', None), (-3, 2, None, '', 'ukryty', None), (-3, 3, None, '', 'ukryty', None),
    (1, -1, 'HexGold', 'GOLD I', 'czesc', (2, 5, 45)), (1, 0, 'HexExp', 'EXP I', 'czesc', (1, 5, 30)),
    (2, -1, 'HexTreasure', 'TREASURE', 'wolny', 20), (2, -2, 'HexGold', 'GOLD II', 'wolny', 20), (2, 0, 'HexExp', 'EXP II', 'wolny', 20),
    (0, 1, 'HexSkillSlot', 'SKILL SLOT I', 'max', None), (0, 2, 'HexPowerSlash', 'POWER SLASH', 'wolny', 20),
    (1, 1, 'HexShieldBlock', 'SHIELD BLOCK', 'wolny', 20), (-1, 2, 'HexCrushingBlow', 'CRUSHING BLOW', 'wolny', 20),
    (0, 3, None, '', 'ukryty', None), (1, 2, None, '', 'ukryty', None), (-1, 3, None, '', 'ukryty', None), (2, 1, None, '', 'ukryty', None),
]
WYBRANY = (0, 2)

warstwa = Image.new('RGBA', okno.size, (0, 0, 0, 0))
for q, r, ik, nazwa, stan, szcz in WEZLY:
    cx, cy = srodek(q, r)
    warstwa.alpha_composite(kafel_stanu(stan, szcz), (int(cx - HW / 2), int(cy - HH / 2)))
okno.paste(warstwa, (0, 0), Image.composite(warstwa.getchannel('A'), Image.new('L', okno.size, 0), maska_wn))
for q, r, ik, nazwa, stan, szcz in WEZLY:
    cx, cy = srodek(q, r)
    tresc_heksa(okno, cx, cy, ik, nazwa, stan, szcz)
d = ImageDraw.Draw(okno)
BEZ = bool(os.environ.get('BEZ_DYMKA'))
cx, cy = srodek(*WYBRANY)
if not BEZ:
    d.polygon(wielokat(cx, cy, R + 3), outline=(255, 255, 255), width=6)
    d.polygon(wielokat(cx, cy, R + 7), outline=INK, width=3)

