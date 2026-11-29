#!/usr/bin/env python3
"""Podgląd strojów na kocie: buduje Workspace/KotyZestawyPodglad w otwartym Studio (tryb Edit).

Skleja moduł src/shared/StrojeKota.luau z budowniczym tools/studio/koty_zestawy_podglad.luau (jedno źródło brył:
ten sam moduł ubiera kota w grze) i uruchamia wynik przez tools/studio_mcp.py.

Użycie: python tools/studio/koty_zestawy_podglad.py [--sucho]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    modul = (ROOT / "src/shared/StrojeKota.luau").read_text(encoding="utf-8")
    budowniczy = (ROOT / "tools/studio/koty_zestawy_podglad.luau").read_text(encoding="utf-8")
    assert budowniczy.count("--@MODUL@") == 1
    # --!nonstrict musi być pierwszą linią skryptu, w środku funkcji nic nie znaczy — zostaje jako komentarz
    calosc = budowniczy.replace("--@MODUL@", modul)
    dst = ROOT / "build" / "koty_zestawy_podglad.luau"
    dst.parent.mkdir(exist_ok=True)
    dst.write_text(calosc, encoding="utf-8")
    if "--sucho" in sys.argv:
        print("zapisano", dst, len(calosc), "znaków")
        return
    r = subprocess.run([sys.executable, str(ROOT / "tools/studio_mcp.py"), "luau", str(dst), "--dm", "Edit"],
                       capture_output=True)
    sys.stdout.write(r.stdout.decode("utf-8", "replace"))
    sys.stderr.write(r.stderr.decode("utf-8", "replace"))
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
