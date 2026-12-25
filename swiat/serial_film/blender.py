#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Uruchamia skrypt filmu w Blenderze bez okna, we wspólnej kolejce karty graficznej (gpu_lock z Warsztatu).

    python -B swiat/serial_film/blender.py <skrypt.py> [argumenty skryptu…]

Kolejka jest wspólna z innymi projektami na tym komputerze: render czeka na swoją kolej, niczego nie przerywa.
"""
import os
import subprocess
import sys

TU = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get("BLENDER_EXE", r"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe")
KOLEJKA = os.path.join(os.path.expanduser("~"), "OneDrive", "Dokumenty", "Obsidian Vault", "Warsztat", "_narzędzia",
                       "render", "gpu_lock.py")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    skrypt = os.path.join(TU, sys.argv[1]) if not os.path.isabs(sys.argv[1]) else sys.argv[1]
    cmd = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", skrypt, "--"] + sys.argv[2:]
    if os.path.exists(KOLEJKA):
        cmd = [sys.executable, "-B", KOLEJKA, "--label", os.environ.get("KOLEJKA_OPIS") or "Serial " + os.path.basename(skrypt), "--"] + cmd
    r = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                       errors="replace", creationflags=0x08004000 if os.name == "nt" else 0)   # bez okna, niższy priorytet
    pomin = ("unreachable", "Code marked", "Fra:", "Saved:", "Time:", "ALSA", "gpu_lock")
    for l in r.stdout.splitlines():
        if l.strip() and not any(x in l for x in pomin):
            print(l[:300])
    return r.returncode


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
