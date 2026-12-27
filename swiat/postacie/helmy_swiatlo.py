# -*- coding: utf-8 -*-
"""Ciepłe barwy nakryć głowy (złoto, piasek, słoma, skóra) pod niebieskie światło gry (Paweł 27.12.2026: „Popraw to żeby było dobrze”).

Światło gry wzmacnia zieleń i błękit, więc złoto z ikony wychodzi oliwkowe, a piasek szary. `popraw` odejmuje ten zafarb
tylko z barw ciepłych; zielenie, błękity, fiolety i czerwienie zostają. Podgląd w grze bez wgrywania:
tools/proba_tab_i_helmow.py --probnik. SILA: 0 = barwa z ikony, 1 = pełne odjęcie zafarbu światła.
"""
import colorsys

ZAFARB = (1.0, 1.85, 2.5)                                   # wzmocnienie G i B względem R (kulki w Play 27.12: 0,43 / 0,80 / 1,07)
SILA = 0.85                                                 # czyste złoto słabiej, żeby nie zlało się z rudym futrem


def _lin(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _srgb(v):
    v = min(1.0, max(0.0, v))
    return v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def _rampa(x, a, b):
    return min(1.0, max(0.0, (x - a) / (b - a)))


def popraw(kolor, sila=SILA):
    rgb = [int(kolor[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    h *= 360.0
    waga = _rampa(h, 12, 24) * (1.0 - _rampa(h, 56, 68)) * (0.35 + 0.65 * _rampa(s, 0.1, 0.3)) * _rampa(v, 0.15, 0.35)
    if waga <= 0.0:
        return kolor
    sila *= 1.0 - 0.4 * _rampa(s, 0.45, 0.65) * (1.0 - _rampa(h, 38, 45))
    lin = [_lin(c) / z ** (sila * waga) for c, z in zip(rgb, ZAFARB)]
    jasniej = min(1.0 / max(lin), 1.0 + 0.35 * waga)        # oddaje jasność zabraną z G i B
    return "".join("%02X" % int(round(255 * _srgb(c * jasniej))) for c in lin)


HELMY = """legenda_jaguar_helm legenda_kaplan_zacmienia_helm las_legenda_jelen_helm pustynia_legenda_klepsydra_helm
pustynia_legenda_sfinks_helm pustynia_legenda_faraon_helm bagno_klodoklap_helm dzungla_straznik_slonca_helm
dzungla_kaplan_slonca_helm kot_rycerz_giermek_helm dzungla_turysta_helm dzungla_pirat_helm dzungla_kokos_helm
dzungla_wrozbita_helm dzungla_ananas_helm pustynia_zwykly_piaskownica_helm sala_wojownik_helm sala_zwiadowca_helm
unique_smok_helm
pustynia_epik_piaskowir_helm pustynia_epik_skarabeusz_helm pustynia_rzadki_astronom_helm pustynia_rzadki_karawana_helm
pustynia_rzadki_wydmy_helm bagno_flisak_helm bagno_wedkarz_helm bagno_trzcinowy_helm dzungla_poszukiwacz_helm
dzungla_influencer_helm pustynia_zwykly_daktyle_helm pustynia_zwykly_plazowicz_helm pustynia_zwykly_latawiec_helm
pustynia_zwykly_zaklinacz_helm sala_mag_helm""".split()


def paleta(iid, pal, sila=None):
    if iid not in HELMY:
        return pal
    return {k: popraw(v, SILA if sila is None else sila) if isinstance(v, str) else v for k, v in pal.items()}
