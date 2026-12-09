# wybor_candy_makieta.py <arkusz_drzewka.png> <okno_eq.png> <tlo> <repo> <out>   (env: TLO_KLASA, TLO_RASA — zrzuty sali z Edit)
# Makiety Candy Sky (Paweł 8.12): ekran wyboru klasy i ekran wyboru rasy — te same miejsca elementów co dziś
# (ClassSelect.model.json), nowe ramki: karta klasy ze statystykami i ikoną, panel ras, tytuł, strzałki, PLAY.
# Bez nowej generacji: emblematy klas i ikony ras z gry (wycięte ze złotych obwódek), części z arkusza drzewka. Nic nie trafia do gry.
import sys, os
TU = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(TU, 'indeks_candy_makieta.py'), encoding='utf-8').read()
exec(_src[:_src.index('# =====')])
_p = open(os.path.join(TU, 'pety_candy_makieta.py'), encoding='utf-8').read()
exec(_p[_p.index('IK = os.path.join'):_p.index('PETY = {')])      # ik(), wklej(), P_ZIEL, P_CZERW, guzik()
IK = os.path.join(TU, 'pety_candy', 'pety_ikony')
from PIL import ImageFilter, ImageEnhance
CS = os.path.join(repo, 'assets', 'processed', 'ClassSelect')
RSL = os.path.join(repo, 'assets', 'processed', 'RaceSelect')
BIALY, BRZEG, PANEL = (250, 253, 255, 255), (132, 178, 214, 255), (222, 240, 252, 255)
NIEBO = (96, 190, 246, 255)
os.makedirs(out, exist_ok=True)


def scena(sciezka):
    """Zrzut sali z Edit (1366 px) → 1920×1080; lekko przyciemniony jak nocny nastrój ekranu w grze."""
    t = Image.open(sciezka).convert('RGB')
    k_ = 1080 / t.height
    t = t.resize((round(t.width * k_), 1080), Image.LANCZOS)
    x = (t.width - 1920) // 2
    t = t.crop((x, 0, x + 1920, 1080))
    t.save(os.path.join(out, 'tlo_' + os.path.basename(sciezka).rsplit('.', 1)[0][-12:] + '.jpg'), quality=92)
    if os.environ.get('JASNE') == '1':            # koncept nowej sali: bez przyciemniania
        return t.convert('RGBA')
    a = np.asarray(t).astype(np.float32) * np.array([0.80, 0.76, 0.93], dtype=np.float32)
    yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32)
    win = 1 - 0.32 * np.clip(np.hypot((xx - 960) / 1250, (yy - 600) / 780) - 0.42, 0, 1)
    return Image.fromarray(np.clip(a * win[..., None], 0, 255).astype(np.uint8)).convert('RGBA')


def krazek(sciezka, bok, ulamek=0.80):
    """Środek okrągłej ikony z gry bez złotej obwódki."""
    im = Image.open(sciezka).convert('RGBA')
    s = min(im.size)
    im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2))
    r = int(s * ulamek / 2)
    im = im.crop((s // 2 - r, s // 2 - r, s // 2 + r, s // 2 + r)).resize((bok * 3, bok * 3), Image.LANCZOS)
    m = Image.new('L', (bok * 3, bok * 3), 0)
    ImageDraw.Draw(m).ellipse((0, 0, bok * 3 - 1, bok * 3 - 1), fill=255)
    im.putalpha(m)
    return im.resize((bok, bok), Image.LANCZOS)


def znaczek(sciezka, bok, obw=BIALY, gr_obw=6, zablokowany=False):
    """Okrągły kafelek Candy Sky: tusz, kolorowy pierścień, środek ikony."""
    k_ = 3
    o = Image.new('RGBA', (bok * k_, bok * k_), (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    d.ellipse((0, 0, bok * k_ - 1, bok * k_ - 1), fill=INK + (255,))
    d.ellipse((4 * k_, 4 * k_, (bok - 4) * k_ - 1, (bok - 4) * k_ - 1), fill=obw)
    o = o.resize((bok, bok), Image.LANCZOS)
    w = bok - 2 * (4 + gr_obw)
    sr = krazek(sciezka, w)
    if zablokowany:
        sz = ImageEnhance.Brightness(sr.convert('RGB').convert('L').convert('RGB')).enhance(0.62).convert('RGBA')
        sz.putalpha(sr.getchannel('A'))
        sr = sz
    pier = Image.new('RGBA', (w + 6, w + 6), (0, 0, 0, 0))
    ImageDraw.Draw(pier).ellipse((0, 0, w + 5, w + 5), fill=INK + (255,))
    o.alpha_composite(pier.resize((w + 6, w + 6)), ((bok - w - 6) // 2, (bok - w - 6) // 2))
    o.alpha_composite(sr, ((bok - w) // 2, (bok - w) // 2))
    return o


def plyta(ob, x, y, w, h):
    """Panel Candy Sky: błękitna galaretka z tuszem i biała karta w środku."""
    c = Image.new('RGBA', (w + 16, h + 22), (0, 0, 0, 0))
    c.alpha_composite(zaokr(w, h, 36, (10, 16, 40, 120)), (8, 14))
    ob.alpha_composite(c.filter(ImageFilter.GaussianBlur(7)), (int(x - 8), int(y - 6)))
    ob.alpha_composite(zaokr(w, h, 36, NIEBO, INK + (255,), 5), (int(x), int(y)))
    ob.alpha_composite(zaokr(w - 44, 9, 4, (255, 255, 255, 150)), (int(x + 22), int(y + 11)))     # połysk u góry
    ob.alpha_composite(zaokr(w - 28, h - 34, 26, BIALY, (60, 140, 204, 255), 3), (int(x + 14), int(y + 22)))
    return x + 14, y + 22, w - 28, h - 34


def naglowek(ob, x, y, w, h, barwy, ikona_im, nazwa, podpis):
    """Kolorowy pas nagłówka karty: ikona, nazwa, podtytuł."""
    g = np.linspace(0, 1, h)[:, None, None]
    a = (np.array(barwy[0], dtype=np.float32) * (1 - g) + np.array(barwy[1], dtype=np.float32) * g)
    pas = Image.fromarray(np.broadcast_to(a, (h, w, 3)).astype(np.uint8)).convert('RGBA')
    pas.putalpha(zaokr(w, h, 22, (255, 255, 255, 255)).getchannel('A'))
    ob.alpha_composite(pas, (int(x), int(y)))
    ob.alpha_composite(zaokr(w, h, 22, (0, 0, 0, 0), INK + (255,), 4), (int(x), int(y)))
    ob.alpha_composite(zaokr(w - 40, 8, 4, (255, 255, 255, 110)), (int(x + 20), int(y + 9)))
    d = ImageDraw.Draw(ob)
    if ikona_im is not None:
        ob.alpha_composite(ikona_im, (int(x + 12), int(y + (h - ikona_im.height) / 2)))
        tx = x + 12 + ikona_im.width + (w - 24 - ikona_im.width) / 2
        maks = w - ikona_im.width - 44
    else:
        tx, maks = x + w / 2, w - 40
    tyt(d, nazwa, tx, y + h * 0.40, 46, maks=maks)
    tresc(d, podpis, tx, y + h * 0.76, 21, kotw='mm', barwa=(255, 255, 255), war='Bold')


def pasek(ob, x, y, w, h, ulamek, barwy):
    ob.alpha_composite(zaokr(w, h, h // 2, (206, 226, 242, 255), INK + (255,), 3), (int(x), int(y)))
    fw = max(h, int((w - 6) * ulamek))
    g = np.linspace(0, 1, fw)[None, :, None]
    a = (np.array(barwy[0], dtype=np.float32) * (1 - g) + np.array(barwy[1], dtype=np.float32) * g)
    f = Image.fromarray(np.broadcast_to(a, (h - 6, fw, 3)).astype(np.uint8)).convert('RGBA')
    f.putalpha(zaokr(fw, h - 6, (h - 6) // 2, (255, 255, 255, 255)).getchannel('A'))
    ob.alpha_composite(f, (int(x + 3), int(y + 3)))
    ob.alpha_composite(zaokr(max(4, fw - 16), 5, 2, (255, 255, 255, 120)), (int(x + 11), int(y + 6)))


KLASY = {
    'Warrior': ('WARRIOR', 'SHIELD & SWORD', 'CsEmblemWarrior', (25, 27, 6, 9, 9, 24), ((120, 196, 255), (38, 110, 230))),
    'Scout': ('SCOUT', 'BOW & DAGGER', 'CsEmblemScout', (15, 19, 9, 26, 21, 10), ((150, 240, 110), (44, 168, 64))),
    'Mage': ('MAGE', 'STAFF & SPELLS', 'CsEmblemMage', (9, 14, 32, 13, 25, 7), ((214, 150, 255), (128, 58, 214))),
}
STATY = ['STRENGTH', 'CONSTITUTION', 'INTELLIGENCE', 'DEXTERITY', 'LUCK', 'ARMOR']
RASY = [('Human', 'HUMAN', (110, 190, 255), 'BALANCED IN EVERYTHING'), ('Demon', 'DEMON', (255, 92, 80), 'MORE HEALTH & STRENGTH'),
        ('DarkElf', 'DARK ELF', (196, 140, 255), 'MORE DEXTERITY & LUCK'), ('Elf', 'ELF', (120, 230, 140), 'MORE INTELLIGENCE'),
        ('Orc', 'ORC', (170, 200, 90), 'MORE STRENGTH & ARMOR'), ('Goblin', 'GOBLIN', (255, 170, 60), 'MORE LUCK & GOLD'),
        ('Demigod', 'DEMIGOD', (255, 214, 90), 'PREMIUM RACE')]
KW, KH, KX, KY = 452, 668, 44, 206


def karta_klasy(ob, klasa):
    nazwa, podpis, emblemat, staty, barwy = KLASY[klasa]
    x, y, w, h = plyta(ob, KX, KY, KW, KH)
    em = znaczek(os.path.join(CS, emblemat + '.png'), 92)
    naglowek(ob, x + 12, y + 12, w - 24, 112, barwy, em, nazwa, podpis)
    d = ImageDraw.Draw(ob)
    ry = y + 142
    krok = (h - 142 - 14) / 6
    for i, (st, v) in enumerate(zip(STATY, staty)):
        yy = ry + i * krok
        ob.alpha_composite(zaokr(w - 24, int(krok - 8), 16, PANEL, BRZEG, 3), (int(x + 12), int(yy)))
        tresc(d, st, x + 30, yy + 23, 21, barwa=(34, 62, 104), war='Bold')
        pasek(ob, x + 28, yy + 40, w - 56, 24, v / 34.0, barwy)


def tytul(ob, napis):
    wklej(ob, pigulka(P_ZOLTA, 760, 104), 960, 82)
    tyt(ImageDraw.Draw(ob), napis, 960, 78, 58)


def dol(ob, strzalki=True, kropki=None):
    if strzalki:
        s = ik('strzalka', 116)
        wklej(ob, s.transpose(Image.FLIP_LEFT_RIGHT), 652, 846)
        wklej(ob, s, 1268, 846)
    if kropki is not None:
        for i in range(3):
            wyb = i == kropki
            r = 15 if wyb else 11
            wklej(ob, zaokr(2 * r, 2 * r, r, (255, 214, 64, 255) if wyb else (236, 246, 255, 255), INK + (255,), 3), 960 + (i - 1) * 46, 884)
    guzik(ob, P_ZIEL, 960, 986, 440, 112, 'PLAY', 68)


# ---------- 1. wybór klasy ----------
e = scena(os.environ['TLO_KLASA'])
tytul(e, 'CHOOSE YOUR CLASS')
karta_klasy(e, 'Warrior')
dol(e, kropki=0)
e.convert('RGB').save(os.path.join(out, 'wybor_klasy.jpg'), quality=92)

# ---------- 2. wybór rasy ----------
e = scena(os.environ['TLO_RASA'])
tytul(e, 'CHOOSE YOUR RACE')
karta_klasy(e, 'Warrior')
wyb = 1                                                     # DEMON
x, y, w, h = plyta(e, 1920 - KX - KW, KY, KW, KH)
rid, rnazwa, rbarwa, rcecha = RASY[wyb]
ciemna = tuple(int(c * 0.62) for c in rbarwa)
naglowek(e, x + 12, y + 12, w - 24, 112, (rbarwa, ciemna), None, rnazwa, 'RACE')
d = ImageDraw.Draw(e)
e.alpha_composite(zaokr(w - 24, 70, 16, PANEL, BRZEG, 3), (int(x + 12), int(y + 136)))
tresc(d, 'RACE BONUS', x + 30, y + 156, 17, barwa=(72, 118, 170), war='Bold')
tresc(d, rcecha.title().replace('&', 'and'), x + 30, y + 184, 23, barwa=(24, 44, 82), war='SemiBold')
BOK = 104
kol = [x + w * 0.19, x + w * 0.5, x + w * 0.81]
wier = [y + 284, y + 420, y + 556]
for i, (id_, nz, barwa, _c) in enumerate(RASY):
    cx_, cy_ = (kol[i % 3], wier[i // 3]) if i < 6 else (kol[1], wier[2])
    premium = id_ == 'Demigod'
    if i == wyb:
        wklej(e, zaokr(BOK + 22, BOK + 22, (BOK + 22) // 2, (255, 214, 64, 255), INK + (255,), 4), cx_, cy_ - 8)
    wklej(e, znaczek(os.path.join(RSL, f'Race{id_}_v2.png'), BOK, obw=barwa + (255,), zablokowany=premium), cx_, cy_ - 8)
    if premium:
        wklej(e, ik('klodka', 44), cx_, cy_ - 10)
        wklej(e, zaokr(118, 30, 15, (255, 214, 64, 255), INK + (255,), 3), cx_, cy_ + 58)
        tyt(d, 'PREMIUM', cx_, cy_ + 57, 18)
    else:
        tyt(d, nz, cx_, cy_ + 58, 20, maks=132, barwa=(255, 255, 255) if i != wyb else (255, 232, 120))
dol(e, strzalki=True)
e.convert('RGB').save(os.path.join(out, 'wybor_rasy.jpg'), quality=92)
print('ok')
