#!/usr/bin/env python3
"""Seria grafik do Roblox jednym poleceniem — TYLKO po wyraźnym „tak” użytkownika na całą serię (skill /asset, krok 5b).

Droga przez Roblox Studio (narzędzie MCP `upload_image`), dla komputera bez klucza Open Cloud w `.env`:
serwer HTTP na 127.0.0.1 wystawia `assets/processed/`, Studio pobiera stamtąd pliki i wgrywa je na konto zalogowane
w Studio; odpowiedź to od razu `rbxassetid://…` obrazu (bez zamiany decal → image).
Manifest: `approve` (zgoda + sha256), potem `roblox_image` i `status=in_roblox`. Już wgrane są pomijane.

Użycie: python tools/asset_wgraj_serie.py [--studio <id okna>] HexTile HexFill ...        (Studio w trybie Edit)
"""
import functools
import http.server
import json
import re
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAN = ROOT / "assets/manifest.json"
BAZA = ROOT / "assets/processed"
PY = sys.executable
PACZKA = 9


def run(*args):
    r = subprocess.run([PY, *args], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def main():
    nazwy = sys.argv[1:]
    wskazane = None
    if "--studio" in nazwy:    # wybrane okno Studio (np. osobna gra Crycket 11), żeby nie wgrywać przez okno CatCraftii
        i = nazwy.index("--studio")
        wskazane = nazwy[i + 1]
        del nazwy[i:i + 2]
    assets = json.loads(MAN.read_text(encoding="utf-8"))["assets"]
    kolejka = []
    for n in nazwy:
        w = assets.get(n)
        if not w or not w.get("processed"):
            print("BRAK w manifeście:", n)
        elif w.get("roblox_image"):
            print("już wgrane:", n)
        else:
            kolejka.append((n, Path(w["processed"]).relative_to("assets/processed").as_posix()))
    if not kolejka:
        return
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(BAZA))
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    kod, out = run("tools/studio_mcp.py", "studios")
    # 3.12.2026: przy kilku oknach Studio bierzemy okno w trybie Edit (pierwsze z listy bywa martwe, „Unavailable”)
    studio = None
    try:
        okna = json.loads(out[out.index("["):out.rindex("]") + 1])
        edit = [o for o in okna if o.get("mode") == "Edit"]
        gra = [o for o in edit if "129485428021967" in str(o.get("name", ""))]    # obok bywa plik szkiców VFX (24.12.2026)
        if gra or edit:
            studio = (gra or edit)[0].get("id")
    except (ValueError, KeyError):
        pass
    if wskazane:
        studio = wskazane if wskazane in out else None
        if not studio:
            print("Nie ma otwartego okna Studio o numerze", wskazane)
            return
    if not studio:
        m = re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", out)
        if not m:
            print("Nie znalazłem otwartego Studio:", out[-200:])
            return
        studio = m.group(1)
    ok = 0
    for i in range(0, len(kolejka), PACZKA):
        paczka = kolejka[i:i + PACZKA]
        urls = {f"http://127.0.0.1:{port}/{rel}": n for n, rel in paczka}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump({"imagePaths": list(urls), "studio_id": studio}, f)
        kod, out = run("tools/studio_mcp.py", "call", "upload_image", "--args-file", f.name)
        tekst = out.replace('\\"', '"').replace("\\/", "/")
        for url, n in urls.items():
            mm = re.search(re.escape(url) + r'"\s*:\s*"rbxassetid://(\d+)"', tekst)
            if not mm:
                print("nieudane:", n)
                continue
            run("tools/manifest.py", "approve", n)
            run("tools/manifest.py", "upsert", n, f"roblox_image={mm.group(1)}", "status=in_roblox")
            ok += 1
        if ok == 0 and i == 0:
            print("odpowiedź Studio:", out[-400:])
    srv.shutdown()
    print(f"wgrane: {ok}/{len(kolejka)}")


if __name__ == "__main__":
    main()
