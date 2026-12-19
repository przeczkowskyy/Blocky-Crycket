"""Generuje src/shared/GrafikiDoWczytania.luau — numery obrazów wpisane w skrypty klienta i moduły pakietów świata
(walka, poradnik, potwory, pety), których PreloadUI nie widział (szuka tylko w oknach i w tabelach Shared).

Karol 19.12.2026 (gra na telefonie): „Wiele grafik, banerów, dymków itd. wolno się wczytują, przez co przez parę sekund
są rozpikselowane”. Moduły walki i poradnika leżą w kontenerach Workspace, więc ich grafiki ściągały się dopiero przy
pierwszym pokazaniu. Uruchomienie: python tools/grafiki_do_wczytania.py (po zmianie grafik w tych plikach).
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
WZOR = re.compile(r"rbxassetid://(\d+)")
# nie obrazy (sprawdzone w Studio 19.12 przez MarketplaceService:GetProductInfo — typ 3 = dźwięk)
NIE_OBRAZY = {"106984966606682", "9125594711", "130378474223829", "94077390731779"}

# widać od pierwszych minut gry: walka, poradnik, potwory w krainach, skrypty klienta
PILNE = [
    "swiat/test_walki2/zrodla/CandyWalki.luau",
    "swiat/test_walki2/zrodla/InterfejsWalki2.luau",
    "swiat/poradnik/zrodla/*.luau",
    "swiat/las_potwory/zrodla/KlientPotworow.client.luau",
    "swiat/bramy_krain/zrodla/DaneBramKrain.luau",
    "swiat/brama_klodka/zrodla/DaneBramy.luau",
    "src/client/*.luau",
]
# większe tabele: po oknach
RESZTA = [
    "swiat/test_walki2/zrodla/PortretyPotworow.luau",
    "swiat/test_walki2/zrodla/IkonyPotworow.luau",
    "swiat/pety_proba/zrodla/*.luau",
]


def zbierz(wzorce, pomin=()):
    ids = []
    for w in wzorce:
        for p in sorted(ROOT.glob(w)):
            for m in WZOR.finditer(p.read_text(encoding="utf-8")):
                i = m.group(1)
                if i != "0" and i not in ids and i not in pomin and i not in NIE_OBRAZY:
                    ids.append(i)
    return ids


def lua_lista(ids):
    wiersze = []
    for k in range(0, len(ids), 4):
        wiersze.append("\t\t" + " ".join(f'"rbxassetid://{i}",' for i in ids[k:k + 4]))
    return "\n".join(wiersze)


def main():
    pilne = zbierz(PILNE)
    reszta = zbierz(RESZTA, pomin=set(pilne))
    tekst = f"""--!strict
-- WYGENEROWANE przez tools/grafiki_do_wczytania.py — nie edytować ręcznie.
-- Obrazy wpisane w skrypty klienta i moduły pakietów świata (walka, poradnik, potwory, pety). PreloadUI wczytuje
-- „pilne” razem z oknami, a „reszta” razem z tabelami ikon (Karol 19.12: grafiki wczytywały się po kilka sekund).
return {{
	pilne = {{
{lua_lista(pilne)}
	}},
	reszta = {{
{lua_lista(reszta)}
	}},
}}
"""
    out = ROOT / "src/shared/GrafikiDoWczytania.luau"
    out.write_text(tekst, encoding="utf-8", newline="\n")
    print(f"pilne {len(pilne)}, reszta {len(reszta)} -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
