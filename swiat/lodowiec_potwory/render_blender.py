# -*- coding: utf-8 -*-
"""Ten sam skrypt Blendera co w Pustyni, z podłożem i niebem Lodowca (plik Pustyni bez zmian)."""
import os

ORYG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pustynia_potwory", "render_blender.py")
zrodlo = open(ORYG, encoding="utf-8").read()
for stare, nowe in (('"E3B277", "CFE6F2", "9CCFF0"', '"5FA8C6", "F6CDBE", "8FA6DE"'), ('"C98F5A"', '"3F7FA6"')):
    assert stare in zrodlo, "zmieniły się kolory w skrypcie Pustyni"
    zrodlo = zrodlo.replace(stare, nowe)
exec(compile(zrodlo, ORYG, "exec"), {"__name__": "__main__", "__file__": ORYG})
