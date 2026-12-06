# -*- coding: utf-8 -*-
"""RODZAJE BRONI KOTÓW KLAS — jedno miejsce (D-222, propozycja Karola 2.12.2026: „inna animacja w zależności od tego,
czy wojownik uderza toporem czy mieczem… czy to proca, czy łuk… czy dzida”). Status: propozycja.

Rodzaj broni mówi, JAK kot nią walczy (ruch ataku i umiejętności w walce). To co innego niż rodzaj CHWYTU
(swiat/postacie/chwyty.py: jak broń leży w łapie): tasak, pogrzebacz i miecz trzyma się tak samo („miecz”), ale
tasakiem się rąbie, a pogrzebaczem kłuje. Liczby walki, silnik i dzienniki od rodzaju nie zależą — tylko odgrywanie.

  RODZAJE        rodzaj -> ruch (opis dla ludzi i raportów)
  RUCH           rodzaj -> ruch walki, którym gra go aktor (rodzaj bez własnych klipów gra ruch podobnej broni:
                 szabla i maczeta — cięcie miecza, różdżka, berło, wędka i kij do selfie — czar kostura)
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
    # 3.12.2026 (pełna lista strony Karola, pytanie 154 — Paweł się zgodził): rodzaje bez własnych klipów grają
    # ruch podobnej broni (RUCH niżej); nowy ruch dopiero, gdy któryś będzie tego wart
    "szabla": "cięcie jak mieczem (zakrzywiona klinga) — ruch miecza",
    "maczeta": "cięcie jak szablą — ruch miecza",
    "berlo": "rzucenie czaru (Mag) — jak kostur",
    "rozdzka": "rzucenie czaru (Mag) — jak kostur",
    "wedka": "rzucenie czaru (Mag) — jak kostur",
    "kij_do_selfie": "rzucenie czaru (Mag) — jak kostur (osobny ruch „zdjęcie” nie jest tani — na później)",
}
# rodzaj -> ruch walki (rodzaj z własnymi klipami: sam siebie)
RUCH = {r: r for r in ("miecz", "topor", "mlot", "dzida", "sztylet", "proca", "luk", "kostur")}
RUCH.update({"szabla": "miecz", "maczeta": "miecz", "berlo": "kostur", "rozdzka": "kostur", "wedka": "kostur",
             "kij_do_selfie": "kostur"})
STRZELANE = ("proca", "luk")          # nie podchodzą do celu: pocisk leci z broni i trafia w chwili trafienia

# broń startowa klasy (świat: ReplicatedStorage.WyborKlasyModele.Weapon_<Klasa>_Kot; bronie_startowe.py)
STARTOWE = {"wojownik": "mlot", "zwiadowca": "proca", "mag": "kostur"}

# id broni -> rodzaj. Broń startowa ma tu też swoje id z bronie_startowe.py / Shared.Items (Paweł).
BRONIE = {
    # startowe
    "kij_z_kamieniem": "mlot", "StarterClub": "mlot",
    "kot_rycerz_kamien_na_kijku": "mlot",        # Kamień na Kijku (D-240, broń startowa w zestawie podstawowym kowala)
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
    # Mag — pula Lv 1–10: Mag zawsze rzuca czar (różdżka gra ruch kostura)
    "mag_rozdzka_z_patyka": "rozdzka",
    "mag_kostur_z_miotly": "kostur",
    "mag_walek_czarodziejski": "kostur",
    "mag_rozdzka_ze_swieczki": "rozdzka",
    "mag_kostur_ucznia": "kostur",
    # bronie setów Bagna (bronie_bagna.py, 3.12.2026): sety 1–3 zwykłe i set epicki
    "bagno_miecz_z_wiosla": "miecz",
    "bagno_miecz_z_huby": "miecz",
    "bagno_komarza_szpada": "dzida",            # szpadą się kłuje (jak Pogrzebaczem)
    "bagno_zebata_szabla": "szabla",
    "bagno_proca_z_drewna": "proca",
    "bagno_trzcinowy_luk": "luk",
    "bagno_luk_wazki": "luk",
    "bagno_luk_rechotka": "luk",
    "bagno_wedka_czarodzieja": "wedka",
    "bagno_kostur_zarodnikow": "kostur",
    "bagno_kostur_swietlikow": "kostur",
    "bagno_kostur_bulgotnika": "kostur",
    # bronie setów Dżungli (bronie_dzungli.py, 3.12.2026)
    "dzungla_maczeta_turysty": "maczeta",
    "dzungla_ananasowy_miecz": "miecz",
    "dzungla_pierzasta_szabla": "szabla",
    "dzungla_ostrze_slonca": "miecz",            # Ostrze Słonecznego Kamienia (epicka)
    "dzungla_luk_z_mapa": "luk",
    "dzungla_bananowy_luk": "luk",
    "dzungla_teczowy_luk": "luk",
    "dzungla_luk_jaguara": "luk",
    "dzungla_kij_do_selfie": "kij_do_selfie",
    "dzungla_kokosowa_laska": "kostur",
    "dzungla_papuzi_kostur": "kostur",
    "dzungla_kostur_slonca": "kostur",          # Kostur Złotego Słońca (epicki)
    # dawny katalog sklepu (sety krain, swiat/postacie/sklep_przedmioty.json) — bez modeli w BronieKlas, rodzaj dla
    # porządku listy
    "kot_mag_dzungla_kostur": "berlo",          # Berło Słońca
}

# zgadywanie po nazwie (broń spoza listy): pierwsze trafienie wygrywa — kolejność ma znaczenie („łuk” przed „miecz”)
SLOWA = (
    ("kij_do_selfie", ("selfie",)),
    ("wedka", ("wędk", "wedk", "fishing")),
    ("berlo", ("berło", "berlo", "scepter", "sceptre")),
    ("rozdzka", ("różdżk", "rozdzk", "wand")),
    ("luk", ("łuk", "luk", "bow")),
    ("proca", ("proca", "procy", "sling")),
    ("kostur", ("kostur", "laska", "staff")),
    ("maczeta", ("maczet", "machete")),
    ("szabla", ("szabl", "saber", "sabre")),
    ("topor", ("topór", "topor", "siekier", "tasak", "axe", "cleaver")),
    ("dzida", ("dzida", "włócz", "wlocz", "pogrzebacz", "spear", "lanc")),
    ("mlot", ("młot", "mlot", "maczug", "pałk", "palk", "kij", "buzdygan", "hammer", "club", "mace")),
    ("sztylet", ("sztylet", "dagger")),
    ("miecz", ("miecz", "kordelas", "nóż", "noz", "sword", "knife", "blade", "ostrze")),
)
# chwyt broni (chwyty.py) -> rodzaj, gdy nazwa nic nie mówi
Z_CHWYTU = {"luk": "luk", "proca": "proca", "drzewce": "kostur", "rozdzka": "rozdzka", "miecz": "miecz"}
MAGA = ("kostur", "berlo", "rozdzka", "wedka", "kij_do_selfie")      # Mag zawsze rzuca czar — tylko te rodzaje


def zgadnij(id_=None, nazwa=None, chwyt=None, klasa=None):
    """Rodzaj broni spoza listy: po słowach w nazwie i id, potem po chwycie; Mag tylko rodzaje czaru (MAGA)."""
    tekst = " ".join(x for x in (nazwa, id_) if x).lower()
    for rodzaj, slowa in SLOWA:
        if any(s in tekst for s in slowa) and (klasa != "mag" or rodzaj in MAGA):
            return rodzaj
    if klasa == "mag":
        return "kostur"
    if chwyt in Z_CHWYTU:
        return Z_CHWYTU[chwyt]
    return STARTOWE.get(klasa, "miecz")


def rodzaj(id_, nazwa=None, chwyt=None, klasa=None):
    """Rodzaj broni: z jawnej listy BRONIE, a dla broni spoza niej — zgadnięty (zgadnij). Mag — tylko MAGA."""
    r = BRONIE.get(id_) or zgadnij(id_, nazwa, chwyt, klasa)
    return r if klasa != "mag" or r in MAGA else "kostur"


def ruch(rodzaj_broni):
    """Ruch walki rodzaju (RUCH): szabla → miecz, różdżka → kostur…"""
    return RUCH.get(rodzaj_broni, rodzaj_broni)


def sprawdz():
    """Lista spójna: każdy rodzaj znany, zgadywanie po nazwie zgadza się z listą (poza wyjątkami zapisanymi wyżej)."""
    bledy = [b for b, r in BRONIE.items() if r not in RODZAJE]
    bledy += [k for k, r in STARTOWE.items() if r not in RODZAJE]
    bledy += ["RUCH: %s" % r for r in RODZAJE if r not in RUCH or RUCH[r] != RUCH.get(RUCH[r])]
    try:                                    # bronie setów: rodzaj w module modeli = rodzaj na liście
        from swiat.postacie import bronie_setow as BS
        for b in BS.bronie_do_gry():
            if BRONIE.get(b["id"]) != b["rodzaj"]:
                bledy.append("%s: %s w %s, %s tutaj" % (b["id"], b["rodzaj"], b["kraina"], BRONIE.get(b["id"])))
    except ImportError:
        pass
    return bledy


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for b, r in BRONIE.items():
        print("%-30s %-14s %s" % (b, r, RODZAJE[r]))
    bl = sprawdz()
    print("błędy:", bl or "brak")
    sys.exit(1 if bl else 0)
