# Próby balansu (propozycja, offline)

Skrypty do notatki `B&C/Gra/Balans v4 — Pancerz, trening i Strażnicy (propozycja).md` (Paweł 29.11.2026).
Niczego w grze ani w silniku nie zmieniają — importują port Pythona `tools/walka/silnik.py` i podmieniają jego funkcje
tylko w swoim procesie.

```
python -B tools/balans_proby/balans_profil.py .                    # dziś: ten sam gracz w czterech profilach treningu
python -B tools/balans_proby/balans_v4.py . 13 1.55 1.4 0.5        # propozycja: K Pancerza, życie i cios Strażnika, wykładnik
python -B tools/balans_proby/balans_v4.py . 13 1.55 1.4 0.5 0.55   # to samo z krótszą walką (życie obu stron × 0,55)
```

Na Windowsie ustaw `PYTHONIOENCODING=utf-8` (tabele mają polskie znaki i strzałki).
