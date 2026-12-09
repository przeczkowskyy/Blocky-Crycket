# x_czysty.py — czysty przycisk X: osobna część o równym, zaokrąglonym obrysie + naprawiony róg okna pod spodem.
# Paweł 8.12: „pod tym X jest jakiś shadow box i taki biały pikselek w prawym dolnym rogu… żeby on był idealnie wycięty”.
# Arkusz ma X narysowany razem z oknem (cień pod guzikiem i resztka białego tła między cieniem a ramką). Tu:
#   1) guzik wycinamy maską zaokrąglonego kwadratu dopasowaną do jego własnego obrysu (róg wystający poza okno daje promień),
#   2) róg okna pod guzikiem odtwarzamy z lustrzanego odbicia lewego górnego rogu — znika cień i biały piksel,
#   3) guzik wraca na swoje miejsce jako osobna, czysta część (w grze: osobny ImageButton).
import numpy as np
from PIL import Image, ImageDraw


def _maska_zaokr(w, h, r, ss=4):
    m = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def wyczysc_x(okno, info=None):
    """Zwraca (okno_bez_x_z_naprawionym_rogiem, guzik_x, (x, y) guzika w oknie)."""
    a = np.asarray(okno).astype(np.int16)
    H, W = a.shape[:2]
    alfa = a[..., 3] > 128
    r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
    # czerwone ciało guzika w prawym górnym rogu
    czerw = (r_ > 170) & (g_ < 125) & (b_ < 125) & alfa
    czerw[:, :int(W * 0.80)] = False
    czerw[int(H * 0.30):, :] = False
    # sam guzik: największa czerwona plama przy prawym górnym rogu (w oknie bywają inne czerwone rzeczy, np. mikstury)
    from scipy import ndimage
    et, ile = ndimage.label(czerw)
    naj, naj_o = 0, None
    for i, sl in enumerate(ndimage.find_objects(et), start=1):
        pole = int((et[sl] == i).sum())
        if pole < 150:
            continue
        ocena = sl[0].start + (W - sl[1].stop)             # blisko góry i prawej krawędzi
        if naj_o is None or ocena < naj_o:
            naj, naj_o = i, ocena
    czerw = et == naj
    ys, xs = np.where(czerw)
    cx0, cx1, cy0, cy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    # grubość czarnego obrysu: od góry czerwieni w górę i od prawej krawędzi w prawo, aż skończy się rysunek
    xm, ym = (cx0 + cx1) // 2, (cy0 + cy1) // 2
    gt = 0
    while cy0 - gt - 1 >= 0 and alfa[cy0 - gt - 1, xm]:
        gt += 1
    gp = 0
    while cx1 + gp < W and alfa[ym, cx1 + gp]:
        gp += 1
    g = max(gt, gp)
    # obrys z lewej i z dołu taki sam jak z góry i z prawej (guzik jest symetryczny)
    x0, y0, x1, y1 = cx0 - gp, cy0 - gt, cx1 + gp, cy1 + gt
    # dół: ciemniejsza czerwień cienia guzika bywa poniżej progu — dociągamy do końca czarnego obrysu pod spodem
    ciemne = (a[..., :3].max(axis=2) < 95) & alfa
    lim = max(6, 4 * g)                                    # obrys szukamy tylko tuż przy guziku
    yy = cy1
    while yy < min(H, cy1 + lim) and not ciemne[yy, xm]:
        yy += 1
    while yy < min(H, cy1 + 2 * lim) and ciemne[yy, xm]:
        yy += 1
    y1 = yy if yy < cy1 + 2 * lim else cy1 + gt
    xx = cx0 - 1
    while xx > cx0 - lim and not ciemne[ym, xx]:
        xx -= 1
    while xx > cx0 - 2 * lim and ciemne[ym, xx]:
        xx -= 1
    x0 = xx + 1 if xx > cx0 - 2 * lim else cx0 - gp
    bw, bh = x1 - x0, y1 - y0
    # promień: najlepsze dopasowanie do prawdziwego obrysu w prawym górnym rogu (ten róg wystaje poza okno)
    q = max(8, int(min(bw, bh) * 0.45))
    wzor = alfa[y0:y0 + q, x1 - q:x1]
    najl, r_naj = None, 0
    for r in range(6, q):
        m = np.asarray(_maska_zaokr(bw, bh, r))[0:q, bw - q:bw] > 128
        blad = int((m != wzor).sum())
        if najl is None or blad < najl:
            najl, r_naj = blad, r
    maska = _maska_zaokr(bw, bh, r_naj)
    guzik = okno.crop((x0, y0, x1, y1)).copy()
    guzik.putalpha(maska)
    # --- naprawa okna pod guzikiem
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    pol = H // 2
    prawa = int(np.where(alfa[pol])[0].max()) + 1          # prawa krawędź samego okna
    lewa = int(np.where(alfa[pol])[0].min())
    kol = lewa + int((prawa - lewa) * 0.06)
    gora = int(np.where(alfa[:, kol])[0].min())            # górna krawędź okna (poza banerem)
    nowe = okno.copy()
    # 1) pole guzika: czyścimy do zera i wstawiamy róg okna odbity z lewej strony (to, co i tak zasłoni guzik)
    nowe.paste(Image.new('RGBA', (W - x0, y1), (0, 0, 0, 0)), (x0, 0))
    szer = prawa - x0
    zr = okno.crop((lewa, gora, lewa + szer, y1)).transpose(Image.FLIP_LEFT_RIGHT)
    nowe.paste(zr, (x0, gora))
    # 2) cień pod guzikiem i resztka białego tła obok: wiersze pod guzikiem bierzemy z czystych wierszy niżej
    n = np.asarray(nowe).astype(np.float32)
    jasn = n[..., :3].mean(axis=2)
    pas_x0, pas_x1 = x0 + int(bw * 0.12), max(x0 + int(bw * 0.5), min(x1, prawa) - int(bw * 0.14))
    # cień jest krótki (ok. 8% wysokości guzika); czyste wiersze ramki leżą tuż pod nim, jeszcze nad wewnętrznym polem okna
    r0, r1 = y1 + int(bh * 0.13), y1 + int(bh * 0.19)
    wiersze = jasn[y1:r1, pas_x0:pas_x1].mean(axis=1)
    wz = float(np.median(wiersze[r0 - y1:]))
    cien = 0
    while cien < r0 - y1 - 1 and float(wiersze[cien]) < wz * 0.975:
        cien += 1
    cien += 2
    kx0 = max(0, x0 - 16)
    wynik = np.asarray(nowe).copy()
    zr_n = r1 - (y1 + cien)
    PIORO = 12                                             # lewy brzeg łaty wtapiamy w ramkę, żeby nie było widać szwu
    waga = np.clip((np.arange(W - kx0) + 1) / PIORO, 0, 1)[:, None]
    for i in range(cien):
        stary = wynik[y1 + i, kx0:].astype(np.float32)
        nowy_w = wynik[y1 + cien + (i % zr_n), kx0:].astype(np.float32)
        wynik[y1 + i, kx0:] = (stary * (1 - waga) + nowy_w * waga).round().astype(np.uint8)
    nowe = Image.fromarray(wynik, 'RGBA')
    zapas, rx0, ry1 = cien, kx0, y1 + cien
    if info is not None:
        info.update(dict(guzik=(x0, y0, x1, y1), obrys=(gt, gp), promien=r_naj, blad=najl, okno_prawa=prawa, okno_gora=gora, cien=cien, obszar=(rx0, 0, W, ry1)))
    return nowe, guzik, (x0, y0)
