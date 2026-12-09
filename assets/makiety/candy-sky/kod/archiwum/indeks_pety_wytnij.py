# indeks_pety_wytnij.py <repo> <out> — wycina 15 petów z plansz podglądu Karola (swiat/pety_proba/podglad) do makiety indeksu
import sys, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
REPO, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT + '/pety', exist_ok=True)
ids = {'pety_lesne': ['zoledziak', 'mchowy_slimak', 'lisciolis', 'swietlikowka', 'jelonek_gaju'],
       'pety_bagna': ['palkus', 'nenufarek', 'wazeczka', 'ognik', 'perlowa_wydra'],
       'pety_dzungli': ['ananasik', 'leniwczyk', 'tukanik', 'posazek', 'jaguarek']}
pl = Image.new('RGB', (5 * 200, 3 * 200), (255, 255, 255))
for w, (plik, lista) in enumerate(ids.items()):
    im = Image.open(f'{REPO}/swiat/pety_proba/podglad/{plik}.jpg').convert('RGB')
    a = np.asarray(im).astype(int)
    kol = a[:, 20]
    jasne = np.where((kol.min(axis=1) > 120) & ((kol.max(axis=1) - kol.min(axis=1)) < 60))[0]   # wiersze tła renderu przy lewej krawędzi
    y0, y1 = 70, 428   # pas renderów na każdej planszy: od nagłówka do kolorowej kreski rzadkości
    for k, pid in enumerate(lista):
        c = a[y0:y1, k * 360:(k + 1) * 360]
        mx, mn = c.max(axis=2), c.min(axis=2)
        lab, n = ndimage.label(((mx - mn) < 60) & (mn > 118))
        brzeg = (set(lab[0, :]) | set(lab[:, 0]) | set(lab[:, -1]) | set(lab[-1, :])) - {0}
        tlo = ndimage.binary_dilation(np.isin(lab, list(brzeg)), iterations=1)
        # zostaje tylko największy kawałek (pet), drobne resztki tła znikają
        lab2, n2 = ndimage.label(~tlo)
        if n2 > 1:
            roz = ndimage.sum(np.ones_like(lab2), lab2, range(1, n2 + 1))
            tlo = lab2 != (int(np.argmax(roz)) + 1)
        o = Image.fromarray(c.astype(np.uint8)).convert('RGBA')
        o.putalpha(Image.fromarray(((~tlo) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
        o = o.crop(o.getbbox())
        o.save(f'{OUT}/pety/{pid}.png')
        m = o.copy(); m.thumbnail((190, 190))
        pl.paste(m, (k * 200 + 5, w * 200 + 5), m)
    print(plik, y0, y1)
pl.save(OUT + '/pety_wyciete.jpg', quality=88)
