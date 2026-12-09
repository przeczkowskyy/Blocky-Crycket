# indeks_jajka_wytnij.py <arkusz.png> <out> — tnie arkusz 3 ikon jajek (jeden rząd, białe tło) na osobne pliki PNG z przezroczystością
import sys, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ark_p, out = sys.argv[1:3]
os.makedirs(out + '/jajka2d', exist_ok=True)
ID = ['jajko_lesne', 'jajko_bagienne', 'jajko_dzungli']
im = Image.open(ark_p).convert('RGB')
a = np.asarray(im).astype(np.int16)
print('arkusz', im.size)
biale, _ = ndimage.label(a.min(axis=2) > 232)
rog = set(int(biale[y, x]) for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1)) if biale[y, x])
tlo = ndimage.binary_dilation(np.isin(biale, list(rog)), iterations=2)
cz, n = ndimage.label(~tlo)
H, W = tlo.shape
kom = {}
for i, sl in enumerate(ndimage.find_objects(cz), start=1):
    pole = int((cz[sl] == i).sum())
    if pole < 400:
        continue
    cx = (sl[1].start + sl[1].stop) / 2
    kom.setdefault(min(2, int(cx / (W / 3))), []).append((i, pole))
for k, lista in sorted(kom.items()):
    m = np.isin(cz, [i for i, _ in lista])
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    o = Image.fromarray(np.dstack([np.asarray(im)[y0:y1, x0:x1], (m[y0:y1, x0:x1] * 255).astype(np.uint8)]), 'RGBA')
    o.putalpha(o.getchannel('A').filter(ImageFilter.GaussianBlur(0.8)))
    o.thumbnail((640, 640), Image.LANCZOS)
    o.save(f'{out}/jajka2d/{ID[k]}.png')
    print(ID[k], o.size, [p for _, p in lista])
m = im.copy(); m.thumbnail((1600, 900)); m.save(out + '/arkusz_jajka_maly.jpg', quality=88)
