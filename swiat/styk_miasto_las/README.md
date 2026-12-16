# Styk miasteczka i Lasu (`Workspace/StykMiastoLas`)

> **Status: wykonanie zlecenia Karola 16.12.2026 (D-292, uwagi po grze):** „Przestrzeń między miastem a lasem powinna
> być zakryta, w jakiś sposób.” i „Krzaki spod drzwi do usunięcia.” Wygląd (gęstość, kolory) do oceny w grze.

Za Bramą Leśną (x ≈ 1059) był pusty korytarz trawy szeroki na ok. 10 st: między żywopłotem miasta (x ≈ 1061) a ścianą
lasu (skały i drzewa od x ≈ 1072), otwarty na oba końce, z dwiema łatami podłoża (grunt miasta 8FD65C kończy się na
x 1066, płyta lasu 5FBE49 zaczyna się tam). Pod wrotami leżały dwie kule krzaków i trzy płytki bruku — usunięte
z generatora bramy (`swiat/miasteczko_bazar/budynki/brama_lesna.py`) i z mapy w Studio.

Pakiet (`generuj.py` → `czesci.json`, 423 części, własny kontener z atrybutem `Wygenerowane`):

- **Grunt:** płyty trawy w kolorze płyty lasu (góra 0,16 — nad gruntem miasta 0,10 i lasu 0,00), łata znika;
- **Ścieżka:** piasek F0D092 od progu bramy (x 1060,5) do „Ścieżki Przejście” lasu (x 1066,3), góra 0,30 jak w lesie;
- **Przy ścieżce:** po dwie niskie kępy i kwiaty z każdej strony — kadr na Bramę Pniaków zostaje otwarty;
- **Korytarz:** drzewa na przemian bliżej miasta i bliżej lasu, kępy z owocami, skały w odcieniach ściany lasu;
  za końcem żywopłotu (|z + 700| > 43) korytarz szerszy (x 1056–1072), na końcach duże drzewa-korki;
- kolizja tylko na pniach i największych skałach (gracz i tak nie wejdzie — niewidzialne ściany przy bramie),
  drobiazg bez cienia.

```
python -B swiat/styk_miasto_las/generuj.py                       # → czesci.json
python tools/studio_buduj.py swiat/styk_miasto_las/czesci.json   # buduje / odbudowuje kontener (punkt historii przed i po)
python tools/studio_buduj.py swiat/styk_miasto_las/czesci.json --usun
```

Podgląd offline (Blender, wycinek miasta + lasu + styku): `tools/blender/klocki.py --z-json <wycinek> --render …`.
