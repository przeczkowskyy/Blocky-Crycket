#!/usr/bin/env python
"""Przewodnik głosowy panelu (ElevenLabs): tworzenie i aktualizacja agenta z definicji w repozytorium.

    python panel/narzedzia/przewodnik.py stan                 # czy jest klucz, agent, jaki plan konta
    python panel/narzedzia/przewodnik.py utworz               # tworzy agenta z panel/przewodnik/agent.json
    python panel/narzedzia/przewodnik.py aktualizuj           # wysyła zmienioną definicję do istniejącego agenta
    python panel/narzedzia/przewodnik.py glos <id głosu>      # zmienia głos (id z konta albo z biblioteki głosów)
    python panel/narzedzia/przewodnik.py adres                # próba wydania adresu rozmowy (nie zaczyna rozmowy)
    python panel/narzedzia/przewodnik.py rozmowy              # zapisuje zapisy rozmów do danych lokalnych panelu (prywatnie)

Klucz bierze z pliku .env (ELEVENLABS_API_KEY) i nigdy go nie wypisuje. Nie zaczyna rozmów i nie generuje mowy.
"""
import argparse
import copy
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bc import przewodnik as P, rdzen  # noqa: E402
from bc.rdzen import BladHTTP  # noqa: E402

GLOS_Z_BIBLIOTEKI = "Tq9w09mAjuFKRAZRcBR5"                    # „Marek – Conversational”, polski głos do rozmów
MODEL_ZAPASOWY = "eleven_flash_v2_5"


def definicja():
    d = rdzen.czytaj_json(P.PLIK_DEFINICJI, None)
    if not isinstance(d, dict) or "conversation_config" not in d:
        sys.exit("Brak albo zła definicja agenta: " + rdzen.wzgledem_repo(P.PLIK_DEFINICJI))
    return d


def zapamietane():
    d = rdzen.czytaj_json(P.PLIK_ID, {}) or {}
    return d if isinstance(d, dict) else {}


def z_glosem(d, glos):
    d = copy.deepcopy(d)
    if glos:
        d["conversation_config"].setdefault("tts", {})["voice_id"] = glos
    return d


def dodaj_glos_z_biblioteki(glos_id):
    """Dodaje głos z biblioteki do konta; zwraca (id na koncie, nazwa) albo (None, powód)."""
    for g in (P.wolaj("GET", "/v1/voices").get("voices") or []):
        if g.get("voice_id") == glos_id:
            return glos_id, g.get("name")
    try:
        lista = []
        for zapytanie in ("sort=trending", "sort=cloned_by_count", "search=Marek"):
            lista += P.wolaj("GET", "/v1/shared-voices?language=pl&page_size=100&" + zapytanie).get("voices") or []
        g = next((x for x in lista if x.get("voice_id") == glos_id), None)
        if not g:
            return None, "nie ma go w bibliotece polskich głosów"
        r = P.wolaj("POST", "/v1/voices/add/%s/%s" % (g["public_owner_id"], glos_id), {"new_name": (g.get("name") or "Przewodnik")[:60]})
        return r.get("voice_id") or glos_id, g.get("name")
    except BladHTTP as e:
        return None, str(e)[:240]


def wyslij(metoda, sciezka, d):
    try:
        return P.wolaj(metoda, sciezka, d)
    except BladHTTP as e:
        tts = d["conversation_config"].get("tts", {})
        if tts.get("model_id") != MODEL_ZAPASOWY and "model" in str(e).lower():
            print("Model głosu %s odrzucony — próbuję %s." % (tts.get("model_id"), MODEL_ZAPASOWY))
            tts["model_id"] = MODEL_ZAPASOWY
            return P.wolaj(metoda, sciezka, d)
        raise


def cmd_stan(a):
    s = P.stan()
    print("Klucz w .env:", "jest" if P.klucz() else "BRAK")
    print("Agent:", P.agent_id() or "nie utworzony")
    print("Przewodnik dostępny:", "tak" if s["dostepny"] else "nie — " + s["powod"])
    if P.klucz():
        sub = P.wolaj("GET", "/v1/user/subscription")
        print("Plan konta: %s (rozmowy z agentem są liczone w minutach planu)" % sub.get("tier"))
    z = zapamietane()
    if z.get("glos"):
        print("Głos:", z["glos"])


def cmd_utworz(a):
    if P.agent_id() and not a.nowy:
        sys.exit("Agent już istnieje (%s). Zmiany wyślij poleceniem „aktualizuj”; nowy agent: --nowy." % P.agent_id())
    glos, nazwa = (None, None) if a.bez_biblioteki else dodaj_glos_z_biblioteki(GLOS_Z_BIBLIOTEKI)
    if not a.bez_biblioteki and not glos:
        print("Polski głos z biblioteki niedostępny (%s) — zostaje głos z definicji." % nazwa)
    r = wyslij("POST", "/v1/convai/agents/create", z_glosem(definicja(), glos))
    aid = r.get("agent_id")
    if not aid:
        sys.exit("ElevenLabs nie zwrócił identyfikatora agenta: " + str(r)[:200])
    rdzen.zapisz_json(P.PLIK_ID, {"agent_id": aid, "voice_id": glos or "", "glos": nazwa if glos else "z definicji",
                                  "utworzono": datetime.date.today().isoformat()})
    print("Utworzono agenta:", aid)
    print("Strona agenta: https://elevenlabs.io/app/agents/agents/" + aid)


def cmd_aktualizuj(a):
    aid = P.agent_id() or sys.exit("Najpierw „utworz”.")
    wyslij("PATCH", "/v1/convai/agents/" + aid, z_glosem(definicja(), zapamietane().get("voice_id")))
    print("Zaktualizowano agenta:", aid)


def cmd_glos(a):
    aid = P.agent_id() or sys.exit("Najpierw „utworz”.")
    glos, nazwa = dodaj_glos_z_biblioteki(a.id)
    if not glos:
        sys.exit("Nie udało się użyć tego głosu: " + str(nazwa))
    wyslij("PATCH", "/v1/convai/agents/" + aid, z_glosem(definicja(), glos))
    z = zapamietane()
    z.update({"voice_id": glos, "glos": nazwa})
    rdzen.zapisz_json(P.PLIK_ID, z)
    print("Głos przewodnika:", nazwa)


def cmd_adres(a):
    os.environ.pop("BC_PRZEWODNIK_ATRAPA", None)
    r = P.adres_rozmowy("próba z narzędzia")
    print("Adres rozmowy wydany poprawnie (rozmowa %d dziś; sam adres nie jest wypisywany)." % r["nr"])


def cmd_rozmowy(a):
    """Zapisuje zapisy rozmów z przewodnikiem do danych lokalnych panelu (prywatnie — nigdy do repozytorium).
    Od 7.12.2026 panel robi to sam co 15 minut (bc/przewodnik.py, `uruchom_w_tle`); to polecenie robi to od razu."""
    w = P.zapisz_rozmowy(100)
    print("Rozmów w usłudze: %d, nowo zapisanych: %d, razem w folderze: %d" % (w["w_usludze"], len(w["nowe"]), w["pliki"]))
    print("Folder (prywatny, poza repozytorium):", w["folder"])


def main():
    ap = argparse.ArgumentParser(description="Przewodnik głosowy panelu (ElevenLabs)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stan").set_defaults(f=cmd_stan)
    u = sub.add_parser("utworz")
    u.add_argument("--nowy", action="store_true", help="utwórz nowego agenta, choć jeden już jest zapisany")
    u.add_argument("--bez-biblioteki", action="store_true", help="nie dodawaj polskiego głosu z biblioteki")
    u.set_defaults(f=cmd_utworz)
    sub.add_parser("aktualizuj").set_defaults(f=cmd_aktualizuj)
    g = sub.add_parser("glos")
    g.add_argument("id")
    g.set_defaults(f=cmd_glos)
    sub.add_parser("adres").set_defaults(f=cmd_adres)
    sub.add_parser("rozmowy").set_defaults(f=cmd_rozmowy)
    a = ap.parse_args()
    try:
        a.f(a)
    except BladHTTP as e:
        sys.exit("Błąd: " + str(e)[:500])


if __name__ == "__main__":
    main()
