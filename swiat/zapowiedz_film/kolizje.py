"""Wykrywacz przenikania brył w ujęciach filmu (uwaga Karola z 21.12.2026: „niektóre klatki kolidują”).

    python -B swiat/zapowiedz_film/kolizje.py <studio_id> <próg> <ile par> "n:t,n:t,…" [przed.luau]

Play musi trwać w miejscu filmowym. Dla każdej stopklatki wypisuje najgłębsze pary brył (głębokość w studach),
liczbę wszystkich par ponad próg i wiersz `luz` (model wiszący nad podłożem albo w nim zanurzony, 0,05–1,0).
Zamierzone styki zostają na liście (łapa na kluczu, klucz w dziurce, młot na ostrzu) — reszta to błędy do poprawy.
Pudełka siatek są większe niż ich kształt: wynik 0,1–0,3 przy hełmie albo rękawicy sprawdź stopklatką
(`nagraj.py --stopklatki`) albo kadrem pomocniczym (`kadr_pomocniczy.py`).
"""
import os
import sys

sys.path.insert(0, "tools")
from studio_mcp import StudioMCP

if len(sys.argv) < 5:
    sys.exit(__doc__)
sid, prog, ile = sys.argv[1], sys.argv[2], sys.argv[3]
plik = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kolizje.luau")
lista = "{" + ",".join("{%s,%s}" % tuple(x.split(":")) for x in sys.argv[4].split(",")) + "}"
przed = open(sys.argv[5], encoding="utf-8").read() if len(sys.argv) > 5 else ""
kod = (open(plik, encoding="utf-8").read().replace("__LISTA__", lista).replace("__PROG__", prog)
       .replace("__ILE__", ile).replace("__PRZED__", przed)
       .replace("__MODUL__", os.environ.get("FILM_MODUL", "Ujecia")))   # inny film: FILM_MODUL=UjeciaKot
with StudioMCP(timeout=300) as m:
    r = m._call("execute_luau", {"studio_id": sid, "code": kod, "datamodel_type": "Client"}, 280)
    sys.stdout.reconfigure(encoding="utf-8")
    print(r["text"][:14000])
