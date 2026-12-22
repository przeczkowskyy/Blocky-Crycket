#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Okna Roblox Studio w Windows: sprawdza, czy są zminimalizowane, i w razie potrzeby je przywraca.

    python -B tools/studio_okno.py            # pokaż stan okien Studio
    python -B tools/studio_okno.py --przywroc # przywróć zminimalizowane okna (bez zabierania klawiatury)
    python -B tools/studio_okno.py --na-wierzch  # wysuń Studio na wierzch z fokusem (do pomiaru czasu klatki)
    python -B tools/studio_okno.py --zamknij-rozlaczono  # zamknij okienka „Rozłączono” (klik w „Zamknij”)
    python -B tools/studio_okno.py --zamknij-pakiety     # zamknij okienka „Modyfikacja pakietów…” (klik w „OK”)

Po co: zminimalizowane okno Studio nie rysuje świata 3D, więc zrzuty ekranu (screen_capture) wychodzą czarne —
widać na nich tylko interfejs. Przed serią zrzutów albo nagraniem filmu uruchom to z --przywroc.
Okno Studio w tle albo zasłonięte innym oknem rysuje tylko ok. 15 klatek na sekundę — pomiar czasu klatki ma sens
dopiero po --na-wierzch (zabiera fokus, więc tylko gdy przy komputerze nikt nie pracuje).
Okienko „Rozłączono” (19.12.2026): próba „panel admina” kończy Play wyrzuceniem gracza, a Studio zostawia małe modalne
okno (tytuł „RobloxStudio”, ok. 366×226, właściciel: główne okno). Dopóki wisi, główne okno nie wyjdzie na wierzch, więc
pomiary klatek i publikacja Alt+P stoją. WM_CLOSE i Enter go nie zamykają — pomaga klik w „Zamknij” (prawy dolny róg);
--zamknij-rozlaczono klika tylko w okienka o tym tytule i rozmiarze, innych okien Studio nie rusza.
Okienko „Modyfikacja pakietów wyłącza automatyczną aktualizację…” (18 i 22.12.2026): tytuł „Roblox Studio”, 576×414,
zostaje po pracy skryptów w Studio i tak samo blokuje Alt+P. --zamknij-pakiety klika „OK” (zostawia zmiany; „Cofnij
zmiany” mogłoby je skasować) komunikatami okna, bez ruszania kursora i bez zabierania fokusu innym programom.
Kod wyjścia: 0 — wszystkie okna są widoczne (albo zostały przywrócone); 1 — nie ma okna Studio; 2 — inny system;
3 — nie udało się wysunąć okna na wierzch.
"""
import argparse
import ctypes
import sys

SW_SHOWNOACTIVATE = 4


def okna_studio():
    """Lista (uchwyt, tytuł, zminimalizowane) głównych okien procesu RobloxStudioBeta.exe."""
    u = ctypes.windll.user32
    k = ctypes.windll.kernel32
    wynik = []
    typ = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def jedno(h, _):
        if not u.IsWindowVisible(h) or u.GetWindow(h, 4):  # 4 = GW_OWNER: pomijamy okna podrzędne
            return True
        n = u.GetWindowTextLengthW(h)
        if n == 0:
            return True
        b = ctypes.create_unicode_buffer(n + 1)
        u.GetWindowTextW(h, b, n + 1)
        pid = ctypes.c_ulong()
        u.GetWindowThreadProcessId(h, ctypes.byref(pid))
        p = k.OpenProcess(0x1000, False, pid.value)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not p:
            return True
        try:
            sc = ctypes.create_unicode_buffer(1024)
            dl = ctypes.c_ulong(1024)
            if k.QueryFullProcessImageNameW(p, 0, sc, ctypes.byref(dl)) and sc.value.lower().endswith("robloxstudiobeta.exe"):
                wynik.append((h, b.value, bool(u.IsIconic(h))))
        finally:
            k.CloseHandle(p)
        return True

    u.EnumWindows(typ(jedno), 0)
    return wynik


def na_wierzch(h):
    """Wysuwa okno na wierzch i daje mu fokus. Windows zwykle odmawia SetForegroundWindow procesom z tła, więc gdy
    to nie wystarczy — SwitchToThisWindow."""
    u = ctypes.windll.user32
    hw = ctypes.c_void_p(h)
    if u.IsIconic(hw):
        u.ShowWindow(hw, 9)  # SW_RESTORE
    if u.SetForegroundWindow(hw) and u.GetForegroundWindow() == h:
        return True
    import time
    u.SwitchToThisWindow(hw, True)     # działa także z procesu w tle (sprawdzone 17.11.2026)
    time.sleep(0.6)
    return u.GetForegroundWindow() == h


def okienka_rozlaczono(h_glowne):
    """Widoczne okna podrzędne głównego okna Studio o tytule „RobloxStudio” i rozmiarze okienka „Rozłączono”."""
    u = ctypes.windll.user32
    wynik = []
    typ = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    class RECT(ctypes.Structure):
        _fields_ = [("l", ctypes.c_long), ("t", ctypes.c_long), ("r", ctypes.c_long), ("b", ctypes.c_long)]

    def jedno(h, _):
        if not u.IsWindowVisible(h) or u.GetWindow(h, 4) != h_glowne:  # 4 = GW_OWNER
            return True
        b = ctypes.create_unicode_buffer(64)
        u.GetWindowTextW(h, b, 64)
        r = RECT()
        u.GetWindowRect(h, ctypes.byref(r))
        if b.value == "RobloxStudio" and 300 <= r.r - r.l <= 460 and 180 <= r.b - r.t <= 300:
            wynik.append((h, r.r, r.b))
        return True

    u.EnumWindows(typ(jedno), 0)
    return wynik


def zamknij_rozlaczono(h_glowne):
    """Klika „Zamknij” (prawy dolny róg) w każdym okienku „Rozłączono”. → liczba zamkniętych."""
    import time
    u = ctypes.windll.user32
    zamkniete = 0
    for _ in range(6):
        okienka = okienka_rozlaczono(h_glowne)
        if not okienka:
            break
        h, prawo, dol = okienka[0]
        u.SwitchToThisWindow(ctypes.c_void_p(h), True)
        time.sleep(0.4)
        u.SetCursorPos(prawo - 54, dol - 33)
        time.sleep(0.2)
        u.mouse_event(2, 0, 0, 0, 0)   # lewy w dół
        time.sleep(0.05)
        u.mouse_event(4, 0, 0, 0, 0)   # lewy w górę
        time.sleep(1.0)
        if not u.IsWindowVisible(ctypes.c_void_p(h)):
            zamkniete += 1
    return zamkniete


def okienka_pakietow(h_glowne):
    """Widoczne okna podrzędne głównego okna Studio o tytule „Roblox Studio” i rozmiarze 576×414."""
    from ctypes import wintypes
    u = ctypes.windll.user32
    wynik = []
    typ = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def jedno(h, _):
        hw = ctypes.c_void_p(h)
        if not u.IsWindowVisible(hw) or u.GetWindow(hw, 4) != h_glowne:  # 4 = GW_OWNER
            return True
        b = ctypes.create_unicode_buffer(64)
        u.GetWindowTextW(hw, b, 64)
        r = wintypes.RECT()
        u.GetWindowRect(hw, ctypes.byref(r))
        if b.value == "Roblox Studio" and (r.right - r.left, r.bottom - r.top) == (576, 414):
            wynik.append((h, r.left, r.top))
        return True

    u.EnumWindows(typ(jedno), 0)
    return wynik


def zamknij_pakiety(h_glowne):
    """Klika „OK” w każdym okienku „Modyfikacja pakietów…” (zmiany zostają). → liczba kliknięć."""
    import time
    from ctypes import wintypes
    u = ctypes.windll.user32
    n = 0
    for _ in range(6):
        okienka = okienka_pakietow(h_glowne)
        if not okienka:
            break
        h, lewo, gora = okienka[0]
        hw = ctypes.c_void_p(h)
        p = wintypes.POINT(lewo + 340, gora + 357)
        u.ScreenToClient(hw, ctypes.byref(p))
        for kom, stan in ((0x200, 0), (0x201, 1), (0x202, 0)):  # ruch myszy, lewy w dół, lewy w górę
            u.PostMessageW(hw, kom, stan, (p.y << 16) | (p.x & 0xFFFF))
            time.sleep(0.08)
        time.sleep(1.2)
        n += 1
    return n


def czy_na_wierzchu(h):
    return ctypes.windll.user32.GetForegroundWindow() == h


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Stan okien Roblox Studio (Windows)")
    ap.add_argument("--przywroc", action="store_true", help="przywróć zminimalizowane okna")
    ap.add_argument("--na-wierzch", action="store_true",
                    help="wysuń okno Studio na wierzch z fokusem (do pomiaru czasu klatki: Studio w tle albo "
                         "zasłonięte innym oknem rysuje tylko ok. 15 klatek na sekundę)")
    ap.add_argument("--zamknij-rozlaczono", action="store_true",
                    help="zamknij okienka „Rozłączono” po próbie panelu admina (klik w „Zamknij”; blokują Alt+P)")
    ap.add_argument("--zamknij-pakiety", action="store_true",
                    help="zamknij okienka „Modyfikacja pakietów…” (klik w „OK”, zmiany zostają; blokują Alt+P)")
    a = ap.parse_args()
    if sys.platform != "win32":
        print("To narzędzie działa tylko w Windows.")
        sys.exit(2)
    okna = okna_studio()
    if not okna:
        print("Nie ma okna Roblox Studio.")
        sys.exit(1)
    for h, tytul, zmin in okna:
        if a.zamknij_rozlaczono:
            n = zamknij_rozlaczono(h)
            zostalo = len(okienka_rozlaczono(h))
            print("okienka „Rozłączono”: zamknięte %d, zostało %d" % (n, zostalo))
            if zostalo:
                sys.exit(3)
            continue
        if a.zamknij_pakiety:
            n = zamknij_pakiety(h)
            zostalo = len(okienka_pakietow(h))
            print("okienka „Modyfikacja pakietów”: kliknięte %d, zostało %d" % (n, zostalo))
            if zostalo:
                sys.exit(3)
            continue
        if a.na_wierzch:
            ok = na_wierzch(h) and czy_na_wierzchu(h)
            print("%s: %s" % ("na wierzchu" if ok else "NIE UDAŁO SIĘ wysunąć", tytul))
            if not ok and okienka_rozlaczono(h):
                print("  na wierzchu wisi okienko „Rozłączono” — zamknij je: python -B tools/studio_okno.py --zamknij-rozlaczono")
            if not ok and okienka_pakietow(h):
                print("  na wierzchu wisi okienko „Modyfikacja pakietów” — zamknij je: python -B tools/studio_okno.py --zamknij-pakiety")
            if not ok:
                sys.exit(3)
            break
        if zmin and a.przywroc:
            ctypes.windll.user32.ShowWindow(ctypes.c_void_p(h), SW_SHOWNOACTIVATE)
            print("przywrócone: %s" % tytul)
        else:
            stan = "ZMINIMALIZOWANE" if zmin else ("widoczne, na wierzchu" if czy_na_wierzchu(h) else "widoczne, w tle")
            print("%s: %s" % (stan, tytul))


if __name__ == "__main__":
    main()
