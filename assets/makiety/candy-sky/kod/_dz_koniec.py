okno.save(os.path.join(out, 'drzewko_okno.png'))

# ---------- ekran ----------
tlo_im = Image.open(tlo_p).convert('RGB')
tw, th = tlo_im.size
tlo_im = tlo_im.crop((int(tw * 0.1), 0, int(tw * 0.9), th)).resize((EK_W, EK_H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5))
ekran = Image.alpha_composite(tlo_im.convert('RGBA'), Image.new('RGBA', (EK_W, EK_H), (8, 14, 30, 120)))
ekran.alpha_composite(okno, ((EK_W - OK_W) // 2 + 6, (EK_H - OK_H) // 2))
ekran.convert('RGB').save(os.path.join(out, 'drzewko_candy_sky_bez_dymka.jpg' if BEZ else 'drzewko_candy_sky.jpg'), quality=92)
if BEZ:
    cx, cy = srodek(0, 1)
    x0, y0 = int((EK_W - OK_W) // 2 + 6 + cx - 560), int((EK_H - OK_H) // 2 + cy - 330)
    ekran.crop((x0, y0, x0 + 1120, y0 + 660)).convert('RGB').save(os.path.join(out, 'drzewko_zblizenie.jpg'), quality=92)
print('ok; heks', HW, 'x', HH, 'px; okno', okno.size)

# ---------- wszystkie ikony węzłów na jasnych kaflach (kontrola stylu i ustawienia) ----------
if BEZ:
    zr = open(os.path.join(repo, 'src', 'shared', 'SkillTreeData.luau'), encoding='utf-8').read()
    wpisy, bylo = [('HexHero', 'HERO'), ('HexPets', 'PETS')], {'HexHero', 'HexPets'}
    for ik_, nz in re.findall(r'\{\s*"\w+",\s*-?\d+,\s*-?\d+,\s*"[^"]*",\s*"(Hex\w+)",\s*"([^"]+)"', zr):
        if ik_ not in bylo:
            bylo.add(ik_)
            for dl, kr in (('STRENGTH', 'STR'), ('CONSTITUTION', 'CON'), ('INTELLIGENCE', 'INT'), ('DEXTERITY', 'DEX')):
                nz = nz.replace(dl, kr)
            wpisy.append((ik_, nz))
    KOL = 10
    wier = (len(wpisy) + KOL - 1) // KOL
    pl = Image.new('RGBA', (KOL * (HW + 12) + 12, wier * (HH + 12) + 12), (168, 211, 242, 255))
    for i, (ik_, nz) in enumerate(wpisy):
        cx, cy = 12 + (i % KOL) * (HW + 12) + HW / 2, 12 + (i // KOL) * (HH + 12) + HH / 2
        pl.alpha_composite(K_BLADY, (int(cx - HW / 2), int(cy - HH / 2)))
        try:
            tresc_heksa(pl, cx, cy, ik_, nz, 'wolny', 20)
        except FileNotFoundError:
            tyt(ImageDraw.Draw(pl), 'BRAK ' + ik_, cx, cy, 14, barwa=(255, 120, 120))
    pl.convert('RGB').save(os.path.join(out, 'ikony_na_heksach.jpg'), quality=90)
    print('ikon:', len(wpisy))

# ---------- animacja napełniania: Diamenty lecą z licznika, liczba spada po trochu ----------
if BEZ and os.environ.get('ANIMACJA'):
    import random
    random.seed(7)
    CEL = (2, -1)                                  # TREASURE: 0/5 -> 1/5 za 20 Diamentów
    wz = [w for w in WEZLY if (w[0], w[1]) == CEL][0]
    hx, hy = srodek(*CEL)
    CENA, STAN0, N = 20, 860, 10
    T0, ODS, LOT, T_K, T_END, FPS = 0.45, 0.11, 0.38, 1.90, 3.0, 20
    wyloty = [T0 + i * ODS for i in range(N)]
    cele = [(hx + random.uniform(-20, 20), random.choice((-1, 1)) * random.uniform(60, 150), random.uniform(-70, 10), random.uniform(-70, 70)) for _ in range(N)]
    box = (int(hx - 470), int(pas_y - 78), OK_W - 8, int(hy + 235))
    box = (box[0], box[1], box[0] + (box[2] - box[0]) // 2 * 2, box[1] + (box[3] - box[1]) // 2 * 2)

    def warstwa_pusta():
        return Image.new('RGBA', okno.size, (0, 0, 0, 0))

    def klatka(t):
        ob = okno.copy()
        wyszlo = sum(1 for w in wyloty if t >= w)
        doszlo = sum(min(1.0, max(0.0, (t - (w + LOT)) / 0.10)) for w in wyloty)
        po = t >= T_K
        trzyma = T0 - 0.12 <= t < T_K
        # heks: ciecz rośnie z każdym Diamentem, lustro faluje mocniej tuż po trafieniu
        swiezo = max([0.0] + [1 - (t - (w + LOT)) / 0.25 for w in wyloty if 0 <= t - (w + LOT) < 0.25])
        u = 0.2 if po else 0.2 * doszlo / N
        ampl = (1.5 + 4.0 * swiezo) if not po else max(0.0, 3.0 * (1 - (t - T_K) / 0.6))
        ob.alpha_composite(ciecz(u, t * 16, ampl), (int(hx - HW / 2), int(hy - HH / 2)))
        zostalo = CENA - int(round(CENA * doszlo / N))
        if po:
            puls = max(0.0, 1 - (t - T_K) / 0.28)
            tresc_heksa(ob, hx, hy, wz[2], wz[3], 'czesc', (1, 5, 30), znaczek_px=R * 0.20 * (1 + 0.7 * puls))
        else:
            tresc_heksa(ob, hx, hy, wz[2], wz[3], 'wolny', zostalo if zostalo > 0 else None)
        dk = ImageDraw.Draw(ob)
        if trzyma:
            dk.polygon(wielokat(hx, hy, R + 3), outline=(255, 255, 255), width=6)
            dk.polygon(wielokat(hx, hy, R + 7), outline=INK, width=3)
        # licznik: spada o porcję w chwili, gdy Diament z niego wylatuje
        mig = any(0 <= t - w < 0.07 for w in wyloty)
        rysuj_licznik(ob, str(STAN0 - (CENA // N) * wyszlo), px=34 if mig else 30, barwa=(255, 236, 150) if mig else (255, 255, 255))
        if 0 < wyszlo and t < T_K + 0.45:
            tyt(dk, f'-{(CENA // N) * wyszlo}', pgx - 12, pas_y, 26, kotw='rm', barwa=(255, 138, 138))
        fx = warstwa_pusta()
        dfx = ImageDraw.Draw(fx)
        # kropelki po trafieniu
        for i, w in enumerate(wyloty):
            dt = t - (w + LOT)
            if 0 <= dt < 0.22 and not po:
                yl = hy + y_lustra(0.2 * (i + 1) / N)
                for znak in (-1, 1):
                    kx_, ky_ = cele[i][0] + znak * (6 + 60 * dt), yl - 70 * dt + 240 * dt * dt
                    rr = 4 * (1 - dt / 0.22) + 1
                    dfx.ellipse((kx_ - rr, ky_ - rr, kx_ + rr, ky_ + rr), fill=(226, 246, 255, 235))
        # Diamenty w locie: łuk Béziera z licznika do lustra cieczy, z krótkim ogonem
        for i, w in enumerate(wyloty):
            for ogon, alfa in ((0.07, 70), (0.035, 130), (0.0, 255)):
                p = (t - ogon - w) / LOT
                if not 0 <= p < 1:
                    continue
                tau = p ** 1.5
                x0_, y0_ = LICZNIK_GEM
                x2_, y2_ = cele[i][0], hy + y_lustra(0.2 * (i + 1) / N)
                x1_, y1_ = (x0_ + x2_) / 2 + cele[i][3], (y0_ + y2_) / 2 + cele[i][2] - abs(cele[i][1]) * 0.6
                bx_ = (1 - tau) ** 2 * x0_ + 2 * (1 - tau) * tau * x1_ + tau ** 2 * x2_
                by_ = (1 - tau) ** 2 * y0_ + 2 * (1 - tau) * tau * y1_ + tau ** 2 * y2_
                roz = (22 + 16 * math.sin(math.pi * p)) * (1 - 0.35 * p) * (1.0 if ogon == 0 else 0.8)
                g = gem(roz).rotate(-300 * p + 40 * i, expand=True, resample=Image.BICUBIC)
                if alfa < 255:
                    g = g.copy()
                    g.putalpha(g.getchannel('A').point(lambda v, a=alfa: v * a // 255))
                fx.alpha_composite(g, (int(bx_ - g.width / 2), int(by_ - g.height / 2)))
        # palec
        if trzyma:
            px_, py_ = hx + 26, hy + 34
            dfx.ellipse((px_ - 30, py_ - 30, px_ + 30, py_ + 30), fill=(255, 255, 255, 95), outline=(255, 255, 255, 230), width=4)
        # finał: błysk, pierścień, iskry z Diamentów
        if po:
            e = (t - T_K) / 0.45
            if e < 1:
                a_ = int(255 * (1 - e))
                dfx.polygon(wielokat(hx, hy, R + 6 + 46 * e), outline=(255, 255, 255, a_), width=max(2, int(8 * (1 - e))))
                for j in range(10):
                    kat = math.radians(36 * j + 12)
                    gx_, gy_ = hx + math.cos(kat) * (R * 0.7 + 95 * e), hy + math.sin(kat) * (R * 0.7 + 95 * e) + 60 * e * e
                    g = gem(22 * (1 - 0.6 * e)).copy()
                    g.putalpha(g.getchannel('A').point(lambda v, a=a_: v * a // 255))
                    fx.alpha_composite(g, (int(gx_ - g.width / 2), int(gy_ - g.height / 2)))
            if e < 0.3:
                bl = Image.new('RGBA', (HW, HH), (255, 255, 255, int(170 * (1 - e / 0.3))))
                fx.paste(bl, (int(hx - HW / 2), int(hy - HH / 2)), ImageChops.multiply(WN_HEKSA, bl.getchannel('A')))
        ob = Image.alpha_composite(ob, fx)
        tlo_k = Image.new('RGBA', ob.size, (26, 38, 66, 255))
        return Image.alpha_composite(tlo_k, ob).crop(box).convert('RGB')

    klatki = [klatka(i / FPS) for i in range(int(T_END * FPS))]
    W_G = 820
    H_G = round(W_G * klatki[0].height / klatki[0].width / 2) * 2
    male = [k.resize((W_G, H_G), Image.LANCZOS) for k in klatki]
    pal = [m.quantize(colors=200, method=Image.MEDIANCUT) for m in male]
    pal[0].save(os.path.join(out, 'animacja_napelniania.gif'), save_all=True, append_images=pal[1:], duration=1000 // FPS, loop=0)
    try:
        import cv2
        vw = cv2.VideoWriter(os.path.join(out, 'animacja_napelniania.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W_G, H_G))
        for m in male + male[-1:] * 8:
            vw.write(cv2.cvtColor(np.asarray(m), cv2.COLOR_RGB2BGR))
        vw.release()
    except Exception as ex:
        print('mp4 pominięte:', ex)
    # plansza czterech chwil
    chwile = [(0.30, '1. Przed: licznik 860, cena 20'), (0.95, '2. Trzymasz: Diamenty lecą z licznika'), (1.70, '3. Licznik spadł o 20, ciecz dochodzi'), (2.35, '4. Poziom 1/5, nowa cena')]
    kw, kh = 940, round(940 * klatki[0].height / klatki[0].width)
    pls = Image.new('RGB', (2 * kw + 30, 2 * (kh + 56) + 10), (20, 28, 48))
    dp = ImageDraw.Draw(pls)
    for i, (tt, pod) in enumerate(chwile):
        k_ = klatki[int(tt * FPS)].resize((kw, kh), Image.LANCZOS)
        x_, y_ = 10 + (i % 2) * (kw + 10), 10 + (i // 2) * (kh + 56)
        pls.paste(k_, (x_, y_))
        tresc(dp, pod, x_ + 8, y_ + kh + 26, 30, barwa=(236, 244, 255))
    pls.save(os.path.join(out, 'animacja_cztery_chwile.jpg'), quality=90)
    print('animacja:', len(klatki), 'klatek', male[0].size, os.path.getsize(os.path.join(out, 'animacja_napelniania.gif')) // 1024, 'KB')
