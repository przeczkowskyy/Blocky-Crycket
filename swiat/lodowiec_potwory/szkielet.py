# -*- coding: utf-8 -*-
"""Gdzie jest zaczep w danej klatce klipu (bez Blendera): składanie kości z danych modelu. Układ: X lewo, Y góra, Z przód."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, razy_wektor  # noqa: E402


class Szkielet:
    def __init__(self, d):
        self.k = {x["n"]: x for x in d["kosci"]}
        self.zacz = {x["n"].replace("Attachment", ""): x for x in d["zaczepy"]}
        self.klipy = {}
        for kl in d["klipy"]:
            w = {}
            for kan in kl["kanaly"]:
                w[(kan["kosc"], kan["typ"])] = {round(q[0]): q[1:4] for q in kan["klucze"]}
            self.klipy[kl["n"]] = (int(kl["dlugosc"]), w)

    def _wart(self, w, kosc, typ, f):
        t = w.get((kosc, typ))
        if not t:
            return (0.0, 0.0, 0.0)
        a = max(0, min(max(t), math.floor(f)))
        b, u = min(max(t), a + 1), f - math.floor(f)
        return tuple(x + (y - x) * u for x, y in zip(t[a], t[b]))

    def kosc(self, klip, f, n):
        w = self.klipy[klip][1] if klip else {}
        k = self.k[n]
        if k["rodzic"]:
            R, t = self.kosc(klip, f, k["rodzic"])
            st = self.k[k["rodzic"]]["staw"]
        else:
            R, t, st = macierz_obrotu(0, 0, 0), (0, 0, 0), (0, 0, 0)
        prz = self._wart(w, n, "przes", f)
        lok = tuple(k["staw"][i] - st[i] + prz[i] for i in range(3))
        q = razy_wektor(R, lok)
        return mnoz(R, macierz_obrotu(*self._wart(w, n, "obrot", f))), tuple(q[i] + t[i] for i in range(3))

    def punkt(self, klip, f, zaczep):
        z = self.zacz.get(zaczep)
        if not z:
            return None
        R, t = self.kosc(klip, f, z["kosc"])
        q = razy_wektor(R, tuple(z["p"][i] - self.k[z["kosc"]]["staw"][i] for i in range(3)))
        return tuple(q[i] + t[i] for i in range(3))
