"""Wykrywacz migotania ścianek (z-fighting) w ujęciach filmu — uwaga Karola z 21.12.2026: „buty króla lekko zbugowane”.

    python -B swiat/zapowiedz_film/migotanie.py <studio_id> <pole> <ile wierszy> "n:t,n:t,…" [przed.luau]

Play musi trwać w miejscu filmowym. Dla każdej stopklatki wypisuje pary brył, których ścianki leżą w jednej
płaszczyźnie, patrzą w tę samą stronę, nachodzą na siebie polem co najmniej <pole> (studs²) i różnią się kolorem
albo materiałem. Wiersz `KAMERA` = ścianka zwrócona do kamery ujęcia i w kadrze (to trzeba poprawić albo obejrzeć
stopklatką); `tyl` = odwrócona od kamery. Aktorów i potwory poprawia sam `Aktorzy.odmigotaj` (zrodla/Aktorzy.luau,
wołane przy tworzeniu klonu — rig gry zostaje bez zmian); w planie filmu odsuń jedną bryłę o 0,02 studa. Sprawdza zwykłe bryły sceny i planu filmu do 60 studów od kamery.
"""
import os
import sys

sys.path.insert(0, "tools")
from studio_mcp import StudioMCP

if len(sys.argv) < 5:
    sys.exit(__doc__)
sid, pole, ile = sys.argv[1], sys.argv[2], sys.argv[3]
plik = os.path.join(os.path.dirname(os.path.abspath(__file__)), "migotanie.luau")
lista = "{" + ",".join("{%s,%s}" % tuple(x.split(":")) for x in sys.argv[4].split(",")) + "}"
przed = open(sys.argv[5], encoding="utf-8").read() if len(sys.argv) > 5 else ""
kod = (open(plik, encoding="utf-8").read().replace("__LISTA__", lista).replace("__POLE__", pole)
       .replace("__ILE__", ile).replace("__PRZED__", przed)
       .replace("__MODUL__", os.environ.get("FILM_MODUL", "Ujecia")))   # inny film: FILM_MODUL=UjeciaKot
with StudioMCP(timeout=300) as m:
    r = m._call("execute_luau", {"studio_id": sid, "code": kod, "datamodel_type": "Client"}, 280)
    sys.stdout.reconfigure(encoding="utf-8")
    print(r["text"][:14000])
