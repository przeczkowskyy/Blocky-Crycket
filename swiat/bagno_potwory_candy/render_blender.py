# -*- coding: utf-8 -*-
"""Renderer plansz Lasu z jednym dodatkiem: zadanie może przygasić światło (`swiatlo`, `tlo`) — kontrola „ciemnej areny”."""
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
LAS = os.path.join(os.path.dirname(TU), "las_potwory_candy", "render_blender.py")
zad = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
kod = open(LAS, encoding="utf-8").read()
if zad.get("swiatlo"):
    kod = kod.replace("o.data.energy *= 0.8", "o.data.energy *= %r" % (0.8 * zad["swiatlo"]))
    kod = kod.replace("bp.przygotuj_render(sc, 24)", "bp.TLO, bp.TLO_GORA, bp.TLO_DOL, TRAWA_ = '2A2440', '1E1A33', '3A3450', 0\n    bp.PODLOZE = '4A4466'\n    bp.przygotuj_render(sc, 24)\n"
                      "    for n_ in sc.world.node_tree.nodes:\n        if n_.type == 'BACKGROUND':\n            n_.inputs[1].default_value *= %r" % zad["swiatlo"])
    kod = kod.replace("ziemia = bp.podloze(600.0)", "bp.PODLOZE = '4A4466'\n    ziemia = bp.podloze(600.0)")
exec(compile(kod, LAS, "exec"), {"__file__": LAS, "__name__": "__main__"})
