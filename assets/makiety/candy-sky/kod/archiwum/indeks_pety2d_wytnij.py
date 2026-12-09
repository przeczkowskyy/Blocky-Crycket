# indeks_pety2d_wytnij.py <arkusz.png> <out> — tnie arkusz 15 ikon petów (5 × 3, białe tło) na osobne pliki PNG z przezroczystością
import sys, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ark_p, out = sys.argv[1:3]
os.makedirs(out + '/pety2d', exist_ok=True)
ID = ['zoledziak', 'mchowy_slimak', 'lisciolis', 'swietlikowka', 'jelonek_gaju', 'palkus', 'nenufarek', 'wazeczka', 'ognik', 'perlowa_wydra',
      'ananasik', 'leniwczyk', 'tukanik', 'posazek', 'jaguarek']
im = Image.open(ark_p).convert('RGB')
a = np.asarray(im).astype(np.int16)
print('arkusz', im.size)
biale, _ = ndimage.label(a.min(axis=2) > 232)
rog = set(int(biale[y, x]) for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1)) if biale[y, x])
tlo = ndimage.binary_dilation(np.isin(biale, list(rog)), iterations=2)
cz, n = ndimage.label(~tlo)
H, W = tlo.shape
# każdy kawałek trafia do komórki siatki 5 × 3 według środka; drobne części (iskry, płomyki) dołączają do swojej komórki
komorki = {}
for i, sl in enumerate(ndimage.find_objects(cz), start=1):
    pole = int((cz[sl] == i).sum())
    if pole < 400:
        continue
    cy, cx = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
    k = (min(2, int(cy / (H / 3))), min(4, int(cx / (W / 5))))
    komorki.setdefault(k, []).append(i)
print('komórek z rysunkiem:', len(komorki))
for (w, k), lista in sorted(komorki.items()):
    m = np.isin(cz, lista)
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    o = Image.fromarray(np.dstack([np.asarray(im)[y0:y1, x0:x1], (m[y0:y1, x0:x1] * 255).astype(np.uint8)]), 'RGBA')
    o.putalpha(o.getchannel('A').filter(ImageFilter.GaussianBlur(0.8)))
    o.save(f'{out}/pety2d/{ID[w * 5 + k]}.png')
    print(ID[w * 5 + k], o.size, len(lista))
m = im.copy(); m.thumbnail((1600, 900)); m.save(out + '/arkusz_pety_maly.jpg', quality=88)
