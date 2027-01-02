# -*- coding: utf-8 -*-
"""Strona Blendera dla koty.py: kot rasy v3 w zbroi i z bronią na przezroczystym tle (bez podłoża)."""
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(TU), "postacie"))
import koty_ras_v3_blender as K  # noqa: E402

_podloze, _renderuj = K.BP.podloze, K.BP.renderuj


def podloze(r):
    o = _podloze(r)
    o.hide_render = True
    return o


K.BP.podloze = podloze
K.BP.renderuj = lambda sc, p, r, **kw: _renderuj(sc, p, r, przezroczyste=True, fmt="PNG")
K.main()
