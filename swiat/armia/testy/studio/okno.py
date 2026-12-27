# -*- coding: utf-8 -*-
# zdjęcie samego okna Studio (bez pulpitu): python okno.py <nazwa> [skala]
# potrzebne, bo screen_capture na symulowanym telefonie nie rysuje napisów AlwaysOnTop (paski życia, liczby, ikony nad wieżami)
import sys, os, ctypes
from ctypes import wintypes
from PIL import Image
TU = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(TU, '..', '..', '..', '..', 'tools'))
import studio_okno
u, g = ctypes.windll.user32, ctypes.windll.gdi32
try: u.SetProcessDPIAware()
except Exception: pass
for f in (u.GetWindowDC, g.CreateCompatibleDC, g.CreateCompatibleBitmap, g.SelectObject): f.restype = ctypes.c_void_p
def zdjecie(h):
    r = wintypes.RECT(); u.GetWindowRect(ctypes.c_void_p(h), ctypes.byref(r)); w, k = r.right - r.left, r.bottom - r.top
    dc = u.GetWindowDC(ctypes.c_void_p(h)); m = g.CreateCompatibleDC(ctypes.c_void_p(dc)); b = g.CreateCompatibleBitmap(ctypes.c_void_p(dc), w, k)
    g.SelectObject(ctypes.c_void_p(m), ctypes.c_void_p(b)); u.PrintWindow(ctypes.c_void_p(h), ctypes.c_void_p(m), 2)
    class BI(ctypes.Structure):
        _fields_ = [('s', ctypes.c_uint32), ('w', ctypes.c_int32), ('h', ctypes.c_int32), ('p', ctypes.c_uint16), ('b', ctypes.c_uint16), ('c', ctypes.c_uint32), ('i', ctypes.c_uint32), ('x', ctypes.c_int32), ('y', ctypes.c_int32), ('u', ctypes.c_uint32), ('m', ctypes.c_uint32)]
    bi = BI(40, w, -k, 1, 32, 0, 0, 0, 0, 0, 0); buf = ctypes.create_string_buffer(w * k * 4)
    g.GetDIBits(ctypes.c_void_p(m), ctypes.c_void_p(b), 0, k, buf, ctypes.byref(bi), 0)
    g.DeleteObject(ctypes.c_void_p(b)); g.DeleteDC(ctypes.c_void_p(m)); u.ReleaseDC(ctypes.c_void_p(h), ctypes.c_void_p(dc))
    return Image.frombuffer('RGB', (w, k), buf, 'raw', 'BGRX', 0, 1)
def telefon():
    """Sam ekran symulowanego telefonu (albo całe pole gry, gdy symulacji nie ma)."""
    l = [x for x in studio_okno.okna_studio() if 'Studio' in x[1]]
    im = zdjecie(l[0][0]); w, h = im.size
    pole = im.crop((4, 200, int(w * 0.798), h - 74)); tlo = pole.getpixel((3, 3))
    from PIL import ImageChops
    r = ImageChops.difference(pole, Image.new('RGB', pole.size, tlo)).convert('L').point(lambda v: 255 if v > 24 else 0).getbbox()
    if not r: return pole
    t = pole.crop(r); m = int(t.width * 0.0205)
    return t.crop((m, m, t.width - m, t.height - m))
if __name__ == '__main__':
    l = [x for x in studio_okno.okna_studio() if 'Cat Army' in x[1] or 'Studio' in x[1]]
    print(len(l), [x[2] for x in l])
    im = zdjecie(l[0][0]); s = float(sys.argv[2]) if len(sys.argv) > 2 else 1
    if s != 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im.save(os.path.join(TU, 'wynik', 'zrzuty', sys.argv[1] + '.jpg'), quality=88); print(im.size)
