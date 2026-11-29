# -*- coding: utf-8 -*-
"""Lustro w Pythonie czystej logiki zrodla/LogikaBramy.luau (stan bramy gracza, zapis w profilu, klucz, otwarcie).

Stan gracza to dwa pola: klucz (czy gracz już dostał klucz) i otwarta (czy otworzył Bramę Leśną). W profilu leży to jako
`pakiety.brama_lesna` (Sygnaly/DanePakietu pakietu StanGracza — profil bez wpisu, czyli każdy stary profil, to brama
zamknięta i klucz jeszcze nie dany). Przypadki wzorcowe liczy to lustro; serwer przy starcie i test offline sprawdzają, że
LogikaBramy.luau daje to samo.
"""


def nowy_stan():
    return {"klucz": False, "otwarta": False}


def z_profilu(wpis):
    """Wpis profilu (dict albo cokolwiek) → stan. Brak wpisu i śmieci = zamknięta, bez klucza; otwarta ⇒ klucz był."""
    st = nowy_stan()
    if not isinstance(wpis, dict):
        return st
    if wpis.get("otwarta") is True:
        return {"klucz": True, "otwarta": True}
    if wpis.get("klucz") is True:
        st["klucz"] = True
    return st


def do_profilu(D, st):
    return {"v": D["wersja"], "klucz": bool(st["klucz"]), "otwarta": bool(st["otwarta"])}


def klucz_od_krola(D, st, ctx):
    """Czy dać klucz teraz — klient prosi w chwili, gdy kot łapie klucz rzucony przez króla (29.11, zamiast klucza po
    5 s). ctx: wczytany (bool), odleglosc (od bramy; None = brak postaci), s_od_ostatniej (None = pierwsza prośba).
    → (dac, powod)."""
    K = D["klucz"]
    if st["otwarta"] or st["klucz"]:
        return False, "juz_ma"
    if not ctx["wczytany"]:
        return False, "profil"
    if ctx["odleglosc"] is None or ctx["odleglosc"] > K["zasieg"]:
        return False, "za_daleko"
    if ctx["s_od_ostatniej"] is not None and ctx["s_od_ostatniej"] < K["odstep_s"]:
        return False, "zbyt_szybko"
    return True, "od_krola"


def otworz(D, st, ctx):
    """Czy wolno zacząć otwieranie. ctx: odleglosc (None = brak postaci), s_od_ostatniej (None = pierwsza próba).
    → (ok, powod)."""
    O = D["otwarcie"]
    if st["otwarta"]:
        return False, "juz_otwarta"
    if not st["klucz"]:
        return False, "brak_klucza"
    if ctx["odleglosc"] is None or ctx["odleglosc"] > O["zasieg"]:
        return False, "za_daleko"
    if ctx["s_od_ostatniej"] is not None and ctx["s_od_ostatniej"] < O["odstep_s"]:
        return False, "zbyt_szybko"
    return True, "ok"


def po_kluczu(st):
    return {"klucz": True, "otwarta": st["otwarta"]}


def po_otwarciu(st):
    return {"klucz": True, "otwarta": True}


# ------------------------------------------------------------------ przypadki wzorcowe (dla Luau)
def przypadki(D):
    """Lista {nazwa, funkcja, wejscie…, wynik} — wynik liczy to lustro."""
    P = []

    def prof(nazwa, wpis):
        P.append({"nazwa": nazwa, "f": "zProfilu", "wpis": wpis, "wynik": z_profilu(wpis)})

    prof("stary profil bez wpisu", None)
    prof("śmieci: napis", "otwarta")
    prof("śmieci: liczba", 5)
    prof("pusty wpis", {})
    prof("klucz bez otwarcia", {"v": 1, "klucz": True, "otwarta": False})
    prof("otwarta bez pola klucz", {"v": 1, "otwarta": True})
    prof("otwarta z kluczem", {"v": 1, "klucz": True, "otwarta": True})
    prof("pola nie-logiczne", {"v": 1, "klucz": 1, "otwarta": "tak"})

    for nazwa, st in (("nowy", nowy_stan()), ("z kluczem", {"klucz": True, "otwarta": False}),
                      ("otwarta", {"klucz": True, "otwarta": True})):
        P.append({"nazwa": "do profilu: " + nazwa, "f": "doProfilu", "stan": st, "wynik": do_profilu(D, st)})

    zk, ok_ = D["klucz"]["zasieg"], D["klucz"]["odstep_s"]
    baza = {"wczytany": True, "odleglosc": 12.0, "s_od_ostatniej": None}
    warianty = [
        ("kot złapał klucz przy królu", {}),
        ("profil jeszcze się wczytuje", {"wczytany": False}),
        ("dokładnie na granicy zasięgu", {"odleglosc": zk}),
        ("tuż za zasięgiem", {"odleglosc": zk + 0.1}),
        ("bez postaci", {"odleglosc": None}),
        ("zbyt szybko po poprzedniej prośbie", {"s_od_ostatniej": ok_ - 0.1}),
        ("po odstępie", {"s_od_ostatniej": ok_}),
    ]
    for nazwa, zm in warianty:
        ctx = dict(baza, **zm)
        dac, powod = klucz_od_krola(D, nowy_stan(), ctx)
        P.append({"nazwa": "klucz: " + nazwa, "f": "kluczOdKrola", "stan": nowy_stan(), "ctx": ctx,
                  "wynik": {"dac": dac, "powod": powod}})
    for nazwa, st in (("już ma klucz", {"klucz": True, "otwarta": False}), ("brama już otwarta", {"klucz": True, "otwarta": True})):
        dac, powod = klucz_od_krola(D, st, baza)
        P.append({"nazwa": "klucz: " + nazwa, "f": "kluczOdKrola", "stan": st, "ctx": baza,
                  "wynik": {"dac": dac, "powod": powod}})

    z = D["otwarcie"]["zasieg"]
    o = D["otwarcie"]["odstep_s"]
    kl = {"klucz": True, "otwarta": False}
    for nazwa, st, ctx in (
            ("z kluczem, blisko, pierwsza próba", kl, {"odleglosc": 6.0, "s_od_ostatniej": None}),
            ("dokładnie na granicy zasięgu", kl, {"odleglosc": z, "s_od_ostatniej": None}),
            ("tuż za zasięgiem", kl, {"odleglosc": z + 0.1, "s_od_ostatniej": None}),
            ("bez postaci", kl, {"odleglosc": None, "s_od_ostatniej": None}),
            ("zbyt szybko po poprzedniej próbie", kl, {"odleglosc": 5.0, "s_od_ostatniej": o - 0.1}),
            ("po odstępie", kl, {"odleglosc": 5.0, "s_od_ostatniej": o}),
            ("bez klucza", nowy_stan(), {"odleglosc": 5.0, "s_od_ostatniej": None}),
            ("już otwarta", {"klucz": True, "otwarta": True}, {"odleglosc": 5.0, "s_od_ostatniej": None})):
        ok, powod = otworz(D, st, ctx)
        P.append({"nazwa": "otwarcie: " + nazwa, "f": "otworz", "stan": st, "ctx": ctx, "wynik": {"ok": ok, "powod": powod}})

    P.append({"nazwa": "po kluczu", "f": "poKluczu", "stan": nowy_stan(), "wynik": po_kluczu(nowy_stan())})
    P.append({"nazwa": "po otwarciu", "f": "poOtwarciu", "stan": kl, "wynik": po_otwarciu(kl)})
    # pełny obieg: stary profil → klucz → zapis → odczyt → otwarcie → zapis → odczyt
    st = z_profilu(None)
    st = po_kluczu(st)
    st = z_profilu(do_profilu(D, st))
    st2 = po_otwarciu(st)
    P.append({"nazwa": "obieg zapisu: klucz i otwarcie wracają z profilu", "f": "zProfilu",
              "wpis": do_profilu(D, st2), "wynik": z_profilu(do_profilu(D, st2))})
    return P
