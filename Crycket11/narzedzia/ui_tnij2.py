"""Drugi arkusz UI: pierścień mocy (pełny i pusty), cyfry 1–3 w płomieniach, gniazda skilli, okno, karta, tablica wyniku. Woła go ui_tnij.py."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
NAZWY = {  # środek części na arkuszu zmniejszonym do 1600 px → nazwa, dłuższy bok
    "C11Digit1": (634, 200, 420), "C11Digit2": (796, 200, 420), "C11Digit3": (966, 200, 420), "C11Window": (1330, 240, 0), "C11Ring": (280, 298, 0),
    "C11Score": (280, 740, 720), "C11Slot1": (640, 740, 380), "C11Slot2": (834, 740, 380), "C11Slot3": (1048, 740, 460), "C11Card": (1296, 674, 512),
    "C11Tile": (1499, 586, 256), "C11Star": (1499, 762, 200),
}


def zrob(T, plik):
    a = np.asarray(Image.open(plik).convert("RGB"))
    sk = a.shape[1] / 1600
    tlo, zew = T.maska(a)
    m = ~zew
    et, n = nd.label(nd.binary_dilation(m[::4, ::4], iterations=3))  # płomyki obok cyfr należą do cyfr
    out = []
    for i, s in enumerate(nd.find_objects(et), 1):
        if (et[s] == i).sum() < 1500:
            continue
        ten = np.kron(et[s] == i, np.ones((4, 4), bool))
        y0, x0 = s[0].start * 4, s[1].start * 4
        ten = ten[:a.shape[0] - y0, :a.shape[1] - x0] & m[y0:y0 + ten.shape[0], x0:x0 + ten.shape[1]]
        ys, xs = np.where(ten)
        box = (y0 + ys.min(), y0 + ys.max() + 1, x0 + xs.min(), x0 + xs.max() + 1)
        sr = ((box[2] + box[3]) / 2 / sk, (box[0] + box[1]) / 2 / sk)
        nazwa = min(NAZWY, key=lambda k: (NAZWY[k][0] - sr[0]) ** 2 + (NAZWY[k][1] - sr[1]) ** 2)
        bok = NAZWY[nazwa][2]
        if nazwa == "C11Ring":
            out += pierscien(T, a, zew, tlo, box)
        elif nazwa == "C11Window":
            okno(T, a, zew, tlo, box).save(os.path.join(T.WY, nazwa + ".png"))
            out.append(nazwa)
        else:
            T.wytnij(a, zew, tlo, box, nazwa, bok).save(os.path.join(T.WY, nazwa + ".png"))
            out.append(nazwa)
    brak = set(NAZWY) - {"C11Ring"} - set(out)
    assert not brak, brak
    return out


def pierscien(T, a, zew, tlo, box):
    """Obrót o 120° w prawo: od godziny 12 zgodnie z zegarem idą kolejno poziom 1 (cyjan), 2 (fiolet), 3 (złoto)."""
    im = T.wytnij(a, zew, tlo, box, "C11Ring", max(box[1] - box[0], box[3] - box[2]) // 2)
    b = np.asarray(im).astype(float)
    # środek i promień z trzech barwnych wycinków: ich zewnętrzny brzeg to okrąg
    jas = (b[..., :3].max(axis=2) > 150) & (b[..., 3] > 200)
    ys, xs = np.where(jas)
    cx, cy = xs.mean(), ys.mean()
    for _ in range(60):
        f, r = np.arctan2(ys - cy, xs - cx), np.hypot(ys - cy, xs - cx)
        kub = np.clip(((f + np.pi) / (2 * np.pi) * 72).astype(int), 0, 71)
        R = np.array([np.percentile(r[kub == k], 99.5) if (kub == k).sum() > 50 else np.nan for k in range(72)])
        u = (np.arange(72) + 0.5) / 72 * 2 * np.pi - np.pi
        ok = ~np.isnan(R)
        A = np.c_[np.cos(u[ok]), np.sin(u[ok]), np.ones(ok.sum())]
        w = np.linalg.lstsq(A, R[ok], rcond=None)[0]
        cx, cy = cx + 0.5 * w[0], cy + 0.5 * w[1]
    pol = int(w[2] * 1.10)
    p = Image.new("RGBA", (2 * pol, 2 * pol), (34, 14, 72, 0))
    p.paste(im, (round(pol - cx), round(pol - cy)))
    p = p.rotate(-120, Image.BICUBIC)
    y, x = np.mgrid[0:2 * pol, 0:2 * pol]
    rr = np.hypot(x - pol + 0.5, y - pol + 0.5) / w[2]
    q = np.asarray(p).astype(float).copy()
    kolo = np.clip((1.055 - rr) * w[2] / 1.5, 0, 1)  # równy, okrągły obrys zamiast nierównych wcięć arkusza
    q[..., :3] = q[..., :3] * (q[..., 3:] / 255) + np.array([42, 20, 80]) * (1 - q[..., 3:] / 255)
    q[..., 3] = 255 * kolo
    pelny = Image.fromarray(q.round().astype(np.uint8), "RGBA").resize((512, 512), Image.LANCZOS)
    z = q.copy()  # pusty tor: te same wycinki zgaszone do ciemnego fioletu
    j = z[..., :3].mean(axis=2, keepdims=True) / 255
    pas = ((rr > 0.53) & (rr < 1.02))[..., None]
    z[..., :3] = np.where(pas, np.array([44, 24, 84]) + np.array([92, 84, 120]) * np.clip(j, 0, 1) * 0.8, z[..., :3])
    pusty = Image.fromarray(z.round().astype(np.uint8), "RGBA").resize((512, 512), Image.LANCZOS)
    pelny.save(os.path.join(T.WY, "C11RingFull.png"))
    pusty.save(os.path.join(T.WY, "C11RingEmpty.png"))
    print("pierścień: środek %.1f %.1f, promień %.1f" % (cx, cy, w[2]))
    return ["C11RingFull", "C11RingEmpty"]


def okno(T, a, zew, tlo, box, prop=1.72):
    """Okno z arkusza jest prawie kwadratowe. Kolumny między rogiem a wstęgą są jednakowe, więc tam je powielamy."""
    im = T.wytnij(a, zew, tlo, box, "C11Window", 1000)
    b = np.asarray(im)
    H, W = b.shape[:2]
    # najszerszy pas jednakowych kolumn z lewej i z prawej strony wstęgi
    roz = np.abs(np.diff(b.astype(float), axis=1)).mean(axis=(0, 2))
    lewa = min(range(int(W * 0.06), int(W * 0.16)), key=lambda x: roz[max(0, x - 2):x + 3].mean())
    prawa = min(range(int(W * 0.84), int(W * 0.94)), key=lambda x: roz[max(0, x - 2):x + 3].mean())
    dod = int(H * prop) - W
    d1 = dod // 2
    print("okno: kolumny", lewa, prawa, "różnica", round(float(roz[lewa]), 2), round(float(roz[prawa]), 2))
    c = np.concatenate([b[:, :lewa], np.repeat(b[:, lewa:lewa + 1], d1, axis=1), b[:, lewa:prawa], np.repeat(b[:, prawa:prawa + 1], dod - d1, axis=1), b[:, prawa:]], axis=1)
    w = Image.fromarray(c, "RGBA")
    return w.resize((1024, round(1024 * w.height / w.width)), Image.LANCZOS)
