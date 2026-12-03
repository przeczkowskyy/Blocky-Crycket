#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tryb nagrania do klipów: w trwającym Play ustawia `Workspace.NagranieMarketingu = true`.

    python tools/marketing/tryb_nagrania.py [--czekaj 180] [--trzymaj 600] [--studio <id>]

Atrybut (dodany 3.12.2026 przez sesję budującą grę) chowa w Studio listę „ANIMACJE (podgląd)”, testowy panel bohatera
i tablice „TEST” petów — rzeczy, których w opublikowanej grze nie ma, a w nagraniu ze Studio psują kadr.
Skrypt nie włącza Play. Czeka (do --czekaj s), aż Play ruszy — np. uruchomiony przez skrypt próby albo `nagraj.py --play`
— i przez --trzymaj s ustawia atrybut co kilka sekund (na serwerze Play; do miejsca w Edit nic nie zapisuje).
Kończy się sam, gdy Studio wróci do Edit. Uruchamiaj w tle obok skryptu, który nagrywa.
"""
import argparse
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(TU)), "tools"))

from studio_mcp import StudioError, StudioMCP, first_studio_id  # noqa: E402

KOD = 'workspace:SetAttribute("NagranieMarketingu", true)\nreturn tostring(workspace:GetAttribute("NagranieMarketingu"))'


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Ustawia Workspace.NagranieMarketingu = true w trwającym Play.")
    ap.add_argument("--czekaj", type=float, default=180.0, help="ile sekund czekać na start Play")
    ap.add_argument("--trzymaj", type=float, default=600.0, help="jak długo pilnować atrybutu po starcie Play")
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    with StudioMCP(timeout=60) as s:
        sid = a.studio or first_studio_id(s)
        if not sid:
            print("BŁĄD: nie widzę okna Studio", file=sys.stderr)
            return 2

        def w_edit():
            return "Current Studio Mode: Edit" in s.call("get_studio_state", {"studio_id": sid})["text"]

        t0 = time.time()
        while w_edit():
            if time.time() - t0 > a.czekaj:
                print("Play nie ruszył w %.0f s — kończę" % a.czekaj)
                return 1
            time.sleep(1.0)
        print("Play ruszył po %.0f s — ustawiam tryb nagrania" % (time.time() - t0), flush=True)
        t1, ustawien = time.time(), 0
        while time.time() - t1 < a.trzymaj:
            try:
                if w_edit():
                    break
                r = s.call("execute_luau", {"studio_id": sid, "code": KOD, "datamodel_type": "Server"}, timeout=30)
                if not r["is_error"] and "true" in r["text"]:
                    ustawien += 1
            except StudioError:
                pass                                           # Play właśnie się przełącza — próbujemy dalej
            time.sleep(4.0)
        print("koniec: atrybut ustawiony %d razy" % ustawien)
    return 0


if __name__ == "__main__":
    sys.exit(main())
