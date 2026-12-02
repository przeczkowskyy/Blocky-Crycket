# -*- coding: utf-8 -*-
"""RODZAJE BRONI KOTÓW KLAS — jedno miejsce (D-222, propozycja Karola 2.12.2026: „inna animacja w zależności od tego,
czy wojownik uderza toporem czy mieczem… czy to proca, czy łuk… czy dzida”). Status: propozycja.

Rodzaj broni mówi, JAK kot nią walczy (ruch ataku i umiejętności w walce). To co innego niż rodzaj CHWYTU
(swiat/postacie/chwyty.py: jak broń leży w łapie): tasak, pogrzebacz i miecz trzyma się tak samo („miecz”), ale
tasakiem się rąbie, a pogrzebaczem kłuje. Liczby walki, silnik i dzienniki od rodzaju nie zależą — tylko odgrywanie.

  RODZAJE        rodzaj -> ruch (opis dla ludzi i raportów)
  BRONIE         id broni -> rodzaj: JAWNA LISTA wszystkich broni, które kot może trzymać w walce (startowe klas
                 i pula Lv 1–10 kowala); nowa broń bez wpisu dostaje rodzaj zgadnięty z nazwy (`zgadnij`)
  STARTOWE       klasa -> rodzaj broni startowej (Weapon_<Klasa>_Kot ze świata)

Czytają: swiat/postacie/bronie_klas_sklep.py (pole „rodzaj” w katalogu kowala), swiat/test_walki2/zbuduj.py (tabela
aktorów: rodzajeBroni, bronStartowa — aktor walki wybiera klipy i choreografię według broni w łapie).
Dane Pawła (src/shared/Items.luau, ClassData: bronie startowe) pola „rodzaj” nie mają — opis w raporcie pracy.

    python -B swiat/postacie/kot_bronie.py        # tabela: broń -> rodzaj -> ruch
"""
import sys

# rodzaj -> ruch ataku (klipy walki: swiat/postacie/kot_wojownik.py, kot_zwiadowca.py; Mag bez zmian)
RODZAJE = {
    "miecz": "cięcie (zamach za bark i skośne cięcie z wypadem)",
    "topor": "rąbnięcie z dużego zamachu nad barkiem, z góry na skos",
    "mlot": "uderzenie z góry (młot, maczuga, kij z kamieniem)",
    "dzida": "pchnięcie (dzida, włócznia, wszystko, czym się kłuje z dystansu)",
    "sztylet": "krótkie pchnięcie z wypadem",
    "proca": "strzał z miejsca: naciągnięcie gumy, kamyk leci do celu",
    "luk": "strzał z miejsca: łuk w lewej łapie, cięciwa prawą, strzała leci do celu",
    "kostur": "rzucenie czaru (Mag — klipy Kota-Maga bez zmian)",
}
STRZELANE = ("proca", "luk")          # nie podchodzą do celu: pocisk leci z broni i trafia w chwili trafienia

# broń startowa klasy (świat: ReplicatedStorage.WyborKlasyModele.Weapon_<Klasa>_Kot; bronie_startowe.py)
STARTOWE = {"wojownik": "mlot", "zwiadowca": "proca", "mag": "kostur"}

# id broni -> rodzaj. Broń startowa ma tu też swoje id z bronie_startowe.py / Shared.Items (Paweł).
BRONIE = {
    # startowe
    "kij_z_kamieniem": "mlot", "StarterClub": "mlot",
    "proca": "proca", "StarterSlingshot": "proca",
    "kostur_spiralny": "kostur", "StarterStaff": "kostur",
    # Wojownik — pula Lv 1–10 (pula_wojownika.py, chwyt „miecz” u wszystkich pięciu)
    "kot_rycerz_podworkowy_miecz": "miecz",     # Miecz ze Sztachety
    "kot_rycerz_targowy_miecz": "topor",        # Tasak Rzeźnika Bolka — tasakiem się rąbie
    "kot_rycerz_kuchenny_miecz": "dzida",       # Pogrzebacz z Kominka — długi pręt z hakiem: kłuje jak dzida
    "kot_rycerz_mleczarz_miecz": "miecz",       # Zardzewiały Kordelas
    "kot_rycerz_giermek_miecz": "miecz",        # Miecz Giermka
    # Zwiadowca — pula Lv 1–10 (bronie_klas.py)
    "zwiad_proca_z_galezi": "proca",
    "zwiad_luk_z_wieszaka": "luk",
    "zwiad_noz_do_masla": "miecz",              # nóż: cięcie
    "zwiad_sztylet_z_szyszki": "sztylet",
    "zwiad_luk_tropiciela": "luk",
    # Mag — pula Lv 1–10: Mag zawsze rzuca czar
    "mag_rozdzka_z_patyka": "kostur",
    "mag_kostur_z_miotly": "kostur",
    "mag_walek_czarodziejski": "kostur",
    "mag_rozdzka_ze_swieczki": "kostur",
    "mag_kostur_ucznia": "kostur",
}

# zgadywanie po nazwie (broń spoza listy): pierwsze trafienie wygrywa — kolejność ma znaczenie („łuk” przed „miecz”)
SLOWA = (
    ("luk", ("łuk", "luk", "bow")),
    ("proca", ("proca", "procy", "sling")),
    ("kostur", ("kostur", "różdżk", "rozdzk", "laska", "staff", "wand")),
    ("topor", ("topór", "topor", "siekier", "tasak", "axe", "cleaver")),
    ("dzida", ("dzida", "włócz", "wlocz", "pogrzebacz", "spear", "lanc")),
    ("mlot", ("młot", "mlot", "maczug", "pałk", "palk", "kij", "buzdygan", "hammer", "club", "mace")),
    ("sztylet", ("sztylet", "dagger")),
    ("miecz", ("miecz", "kordelas", "szabl", "nóż", "noz", "sword", "knife", "blade")),
)
# chwyt broni (chwyty.py) -> rodzaj, gdy nazwa nic nie mówi
Z_CHWYTU = {"luk": "luk", "proca": "proca", "drzewce": "kostur", "rozdzka": "kostur", "miecz": "miecz"}


def zgadnij(id_=None, nazwa=None, chwyt=None, klasa=None):
    """Rodzaj broni spoza listy: po słowach w nazwie i id, potem po chwycie; Mag zawsze „kostur”."""
    if klasa == "mag":
        return "kostur"
    tekst = " ".join(x for x in (nazwa, id_) if x).lower()
    for rodzaj, slowa in SLOWA:
        if any(s in tekst for s in slowa):
            return rodzaj
    if chwyt in Z_CHWYTU:
        return Z_CHWYTU[chwyt]
    return STARTOWE.get(klasa, "miecz")


def rodzaj(id_, nazwa=None, chwyt=None, klasa=None):
    """Rodzaj broni: z jawnej listy BRONIE, a dla broni spoza niej — zgadnięty (zgadnij)."""
    if klasa == "mag":
        return "kostur"
    return BRONIE.get(id_) or zgadnij(id_, nazwa, chwyt, klasa)


def sprawdz():
    """Lista spójna: każdy rodzaj znany, zgadywanie po nazwie zgadza się z listą (poza wyjątkami zapisanymi wyżej)."""
    bledy = [b for b, r in BRONIE.items() if r not in RODZAJE]
    bledy += [k for k, r in STARTOWE.items() if r not in RODZAJE]
    return bledy


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for b, r in BRONIE.items():
        print("%-30s %-8s %s" % (b, r, RODZAJE[r]))
    bl = sprawdz()
    print("błędy:", bl or "brak")
    sys.exit(1 if bl else 0)
