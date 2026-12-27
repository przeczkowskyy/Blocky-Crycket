# -*- coding: utf-8 -*-
"""Wspólne dla prób w Studio: połączenie, numer okna z grą, folder na zrzuty i filmy (poza gitem)."""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, '..', '..', '..', '..', 'tools'))
from studio_mcp import StudioMCP  # noqa: E402
MIEJSCE = 96470881820072
WYNIK = os.path.join(TU, 'wynik')  # zrzuty i filmy; mogą pokazywać nazwę konta, więc nie trafiają do repo
for _k in ('zrzuty', 'filmy'): os.makedirs(os.path.join(WYNIK, _k), exist_ok=True)


def znajdz():
    with StudioMCP() as s: t = s.call('list_roblox_studios', {})['text']
    for x in json.loads(t)['studios']:
        if int(x.get('placeId') or 0) == MIEJSCE: return x['id']
    sys.exit('W Studio nie jest otwarte miejsce gry %d.' % MIEJSCE)


SID = os.environ.get('STUDIO_ID') or znajdz()


def maska(t):
    """zasłania nazwę konta w dziennikach próby"""
    return re.sub(r'Players\.\w+\.', 'Players.X.', t)
