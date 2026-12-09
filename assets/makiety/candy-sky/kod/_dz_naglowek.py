# ---------- nagłówek, zakładki, licznik, podpowiedź sterowania ----------
bx, by = wo(800, 92)
tyt(d, 'SKILL TREE', bx, by, 62, maks=520)
pas_y = (wo(0, 128)[1])
ph = 62
for i, (pg, napis) in enumerate(((P_ZOLTA, 'PLAYER'), (P_NIEB, 'PETS'))):
    p = pg.resize((int(ph * pg.width / pg.height * 0.80), ph), Image.LANCZOS)
    px_ = int(wo(70, 0)[0] + i * (p.width + 12))
    okno.alpha_composite(p, (px_, int(pas_y - ph / 2)))
    tyt(d, napis, px_ + p.width / 2, pas_y, 30, barwa=(255, 255, 255) if i == 0 else (214, 236, 252))
pig = Image.open(os.path.join(TU, 'hud_candy', 'czesc_pigulka_diamenty.png')).convert('RGBA')
pig = pig.resize((int(60 * pig.width / pig.height), 60), Image.LANCZOS)
pgx = int(wo(1392, 0)[0] - pig.width)
LICZNIK_GEM = (pgx + pig.width * 0.2, pas_y)


def rysuj_licznik(ob, tekst, px=30, barwa=(255, 255, 255)):
    ob.alpha_composite(pig, (pgx, int(pas_y - 30)))
    tyt(ImageDraw.Draw(ob), tekst, pgx + pig.width * 0.62, pas_y, px, barwa=barwa)


tresc(d, 'DRAG TO MOVE  ·  PINCH TO ZOOM', WN[2] - 28, WN[3] - 26, 22, kotw='rm', barwa=(78, 122, 172))

