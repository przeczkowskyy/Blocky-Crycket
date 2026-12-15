# Przepisy na struktury z brył (`swiat/biblioteka/scena.py`)

Szkice kodu na API sceny: `s.blok / s.kula / s.walec / s.klin / s.naroznik / s.belka / s.ostroslup`, `with s.uklad(pos, obrot)`,
`with s.cechy(kolizja, cien)`, `with s.grupa(...)`. Geometria brył: `panel/luau/KSZTALTY.md`. Każdy przepis buduje w układzie
lokalnym: środek obrysu na ziemi = (0, 0, 0), front (strona gracza / ścieżki) = **+Z**. Liczby to punkt wyjścia, nie dogmat —
sprawdź na zbliżeniu (`skrypty/zblizenie.py`). Kolory w przykładach z palety Pustyni (`pu_*`); w innej krainie weź jej paletę.

## 0. Klocki pomocnicze (fazka, wspornik, lukier, pralinka)

**Klin** ma pionową ścianę po +Z, skos opada ku −Z. **Klin narożny** ma wierzchołek w rogu (+X, +Y, −Z).

```python
def fazka_obwodu(s, w, d, y, h, t, kolor):
    """Skośny stopień na obwodzie prostokąta w×d (środek 0,0): pas szer. t przy krawędzi, skos opada NA ZEWNĄTRZ od y+h do y.
    4 kliny + 4 kliny narożne w rogach (dach kopertowy, bez schodków w rogach). 8 części."""
    for ry, dl, odl in ((0, w, d / 2.0), (90, d, w / 2.0), (180, w, d / 2.0), (270, d, w / 2.0)):
        with s.uklad(obrot=(0, ry, 0)):                       # lokalne +Z = ten bok, lokalne +X = róg „po prawej”
            s.klin("Fazka", (0, y + h / 2.0, odl - t / 2.0), (dl - 2 * t, h, t), kolor, rot=(0, 180, 0))
            s.naroznik("Fazka róg", (dl / 2.0 - t / 2.0, y + h / 2.0, odl - t / 2.0), (t, h, t), kolor, rot=(0, 90, 0))

def wspornik(s, x, y_pod, z_sciany, dl, h, wysieg, kolor):
    """Skos POD nawisem (gzyms, czapa skały, okap): płaska góra, pionowa ściana przy murze, skos w dół i na zewnątrz (+Z)."""
    s.klin("Wspornik", (x, y_pod - h / 2.0, z_sciany + wysieg / 2.0), (dl, h, wysieg), kolor, rot=(180, 0, 0))

def lukier(s, rnd, krawedz, y_spod, n, d=(0.7, 1.4), kolor="pu_smietana", sople=0.35):
    """Kapiący lukier pod krawędzią gzymsu/polewy: kule wpół zatopione w spodzie, co któraś z soplem (walec + kula).
    krawedz = lista punktów (x, z) na krawędzi; n kropli; 1–3 części na kroplę."""
    for i in range(n):
        x, z = krawedz[int(i * len(krawedz) / n)]
        dd = rnd.uniform(*d)
        s.kula("Lukier kropla", (x, y_spod, z), dd, kolor)
        if rnd.random() < sople:
            dl = rnd.uniform(0.8, 1.8) * dd
            s.walec("Lukier sopel", (x, y_spod - dl / 2.0, z), dd * 0.32, dl, kolor, os="y")
            s.kula("Lukier sopel", (x, y_spod - dl, z), dd * 0.7, kolor)
```

- **Lukier tylko po stronach widzianych ze ścieżki** (front i bok od strony gracza) — połowa części za ten sam efekt.
- **Pralinka / guzik:** kula d 0,8–1,6 na rogu gzymsu albo na szczycie słupka. Rytm: rogi + co 4–6 st na długich krawędziach.
- **Gzyms tortowy:** płyta 0,4–0,6 grub., wysunięta 0,45–0,6 poza ścianę z każdej strony, kolor śmietany/kremu; pod nią
  opcjonalnie `wspornik` (tylko front) — daje cień i „ciężar”, którego płaski gzyms nie ma.
- **Styk z gruntem:** dolna bryła zanurzona 0,4 w grunt (`y − 0,4`, wys. `+0,8`) — tak robią już generatory; dokładaj kępę
  (3 części) albo 2–3 kamyki przy podstawie, żeby nie było „cięcia nożem”.
- **Nakładanie zamiast szczelin:** sąsiednie bryły zachodzą na siebie o 0,1–0,3; ściany w różnych kolorach w tej samej
  płaszczyźnie — odsuń o ≥ 0,02 (migotanie).

## 1. Piramida schodkowa Candy (landmark, np. Pastelowa Piramida)

Dziś (`kulisy.piramida`): 6 stopni po 7,3 wys., każdy węższy tylko o 2,7 z boku → stosunek stopień : podest ≈ 2,7 : 1, czyli
z daleka **wieża ze stosu pudełek**, nie piramida (widać na zbliżeniu z kulis). Przepis:

| Parametr | Wartość |
|---|---|
| Stopnie | 5 (nieparzyście wygląda spokojniej), wysokości malejące: 1,15·h, 1,05·h, h, 0,9·h, 0,8·h |
| Podest (o ile węższy z każdej strony) | **t ≥ 0,7 · wys. stopnia** (zarys ok. 50–55°, czyta się jako piramida) |
| Proporcja całości | wys. do szczytu ≈ 0,7–0,8 × bok podstawy (bez zwieńczenia) |
| Gzyms | każdy stopień: płyta 0,5 grub., +0,9 szerzej, śmietana/krem; co drugi stopień inny pastel, sąsiednie różne o ΔL* ≥ 5 |
| Podesty | płaskie (gzyms) **albo** `fazka_obwodu` (miękka sylwetka, +8 części na stopień) — fazki tylko na 2 dolnych stopniach |
| Schody frontowe | pas 0,18–0,22 × bok, z klina (`s.klin` w pełnej długości skosu) albo z 6–10 bloczków; po bokach dwie balustrady (belki 0,6) zakończone pralinkami |
| Wejście | na dole schodów portal: 2 słupki-cukierki + nadproże z gzymsem; wnęka ciepły brąz (`A8702F`/`6B4220`), nie czerń |
| Zwieńczenie | świątynka: walec r 0,22·bok_szczytu + złoty ostrosłup + kula Neon (jedyny Neon) — z daleka „wisienka” |
| Ornamenty | pralinki na 4 rogach każdego gzymsu, lukier (3–5 kropli) tylko na froncie, 2 proporczyki ze szczytu w dół |
| Części | ok. 5×(1+1+4) + schody 8 + portal 5 + szczyt 4 + lukier 15 ≈ **60–70** (z fazkami ok. 85) |

- **Musi być widoczna:** landmark w kulisach potrzebuje „okna” — w stożku od ścieżki (z 2–3 miejsc na Trakcie) do piramidy
  nic w pierwszym i drugim rzędzie kulis wyższego niż 0,5 × jej wysokość; po bokach okna dwie niższe mesy jako rama.
- Obrót 15–30° wokół pionu (przycinarka nie ściska) — ale **front ze schodami ku ścieżce** (`ry = ku_srodkowi` ± 20°).
- Bez kolizji i cienia, jeśli stoi w tle; w kulisach przy polu gry kolizja tylko dolnego stopnia.

## 2. Łuk skalny z segmentów (przejście, rama kadru)

Dziś (`miejsca.skalny_luk`): 6 belek po prawie płaskiej łamanej (wznios 3,1 na rozpiętość 41 → 0,08) — z oczu gracza
**płyta mostu**, nie łuk. Przepis:

```python
def luk_skalny(s, rnd, uc, a=20.0, y_stopa=5.0, b=13.5, n=9, g0=3.6, g1=2.4, szer0=7.6, szer1=6.2,
               kolory=("pu_koral", "pu_ochra", "pu_koral_jasny")):
    """Półelipsa nad osią: oś łuku v = −a·cos(φ), y = y_stopa + b·sin(φ) + g/2 (spód = y_stopa + b·sin φ).
    Grubość i szerokość maleją od stóp (g0, szer0) do zwornika (g1, szer1). Segmenty wydłużone na stykach (bez szczelin)."""
    pts = []
    for i in range(n + 1):
        f = math.pi * i / n
        g = g0 + (g1 - g0) * math.sin(f)
        pts.append((-a * math.cos(f), y_stopa + b * math.sin(f) + g / 2.0, g))
    for i, ((v1, y1, g), (v2, y2, _)) in enumerate(zip(pts, pts[1:])):
        dv, dy = v2 - v1, y2 - y1
        L = math.hypot(dv, dy)
        e = g * math.tan(math.pi / n / 2.0) / 2.0 + 0.1       # wydłużenie na styk: grub/2 · tg(Δφ/2)
        p1 = (uc, y1 - dy / L * e, v1 - dv / L * e)
        p2 = (uc, y2 + dy / L * e, v2 + dv / L * e)
        sz = szer0 + (szer1 - szer0) * math.sin(math.pi * (i + 0.5) / n)
        s.belka("Łuk segment", p1, p2, g, kolory[min(i, n - 1 - i) % len(kolory)], "SmoothPlastic", szer=sz)
        # polewa: cieńsza belka na grzbiecie (+g/2), szersza o 0,4; lukier 1–2 krople na segment tylko na froncie
```

- **Proporcja:** wznios spodu / rozpiętość **0,3–0,5** (krzywizna widoczna z daleka); `n` = 7–11 segmentów (Δφ 16–25°).
- **Zasady pasa:** spód nad całym otwarciem ≥ próg otwarcia (12) — dla a = 20, y_stopa = 5 i otwarcia |v| ≤ 16,5 wychodzi
  b ≥ 13,3 (spód w zworniku ≈ 18,5). Zwornik z polewą musi zostawić 2 st luzu pod torem kamery — `sprawdz.py` to policzy.
  Jeśli kamera nie pozwala, zmniejsz `a` (filary bliżej otwarcia) zamiast spłaszczać łuk.
- **Stopy łuku wrastają w filary:** filar z 4–5 warstw tortu, ale warstwy **nie w osi** — każda przesunięta 0,3–0,8 w stronę
  łuku i obrócona ±5–10°; górne dwie warstwy szersze od dolnej (nawis) ze `wspornik` pod spodem. Przy stopie filaru
  2–3 głazy-rumosz (kule spłaszczone nie istnieją — użyj `skala_tort` k 0,4–0,6 albo kul d 1,5–2,5 wpół w gruncie).
- **Kolor:** segmenty symetrycznie od zwornika (jak wyżej) — łuk czyta się jako jedna forma; spód (podniebienie) o ton
  ciemniejszy niż grzbiet; kremowa polewa na grzbiecie + 4–6 kropli lukru na froncie; na zworniku kaktus-kulka albo kwiat.
- **Kadr:** łuk to rama — ustaw go tak, żeby przez otwór było widać następny landmark (Kaktus-Olbrzym, piramidę, bramę).
- **Części:** 9 segmentów + 9 polewy + 6 lukru + 2 filary × 6 + rumosz 6 ≈ **45**.

## 3. Mesa / butte / hoodoo — 5 wariantów sylwetki (kulisy)

Dziś (`rosliny.mesa_tort`) każda „mesa” to 3–5 walców w osi, ten sam typ wszędzie → szereg jednakowych wież. Ustal **typ**
przed skalą:

| Wariant | Sylwetka | Budowa | Części |
|---|---|---|---|
| **A. Mesa-stół** | szersza niż wysoka (szer ≥ 1,5 × wys) | 2–3 **nachodzące na siebie** walce różnych promieni obok siebie (obrys „fasolka”, nie koło) × 2 warstwy; polewa na każdym walcu górnym; 3–4 krople lukru od frontu | 8–12 |
| **B. Butte-schodki** | wys ≈ 1–1,5 × szer, „ściana–półka–ściana” | warstwa stroma (walec) → półka (dysk 0,6 grub., +15 % promienia, krem) → węższa warstwa; u stóp rumosz 3–5 kul/skałek (stożek usypiska) | 8–12 |
| **C. Hoodoo-grzyb** | smukła, wys = 3–5 × szer, **czapa szersza od trzonu** (×1,4–1,8) | 2–4 przysadziste kule/walce zwężające się ku górze + płaski walec-czapa przesunięty 10 % w bok + wisienka/kaktus; stawiaj **grupą 3–5 różnych wysokości** | 4–6 na sztukę |
| **D. Mesa rozłupana** | dwie bryły ze szczeliną 1,5–3 st | wariant A przecięty: dwie połówki z bloków obróconych w kontrze ±8°, jedna niższa o 20–30 %; w szczelinie kaktus albo most linowy | 10–14 |
| **E. Skała z nawisem** | góra szersza niż dół, nachyla się nad Trakt/pole | 3 warstwy kanciaste (bloki), górna przesunięta 20–25 % szerokości w stronę pola gry, pod nią `wspornik`; czapa + lukier na krawędzi nawisu | 6–8 |

- **Nie stawiaj dwóch tych samych wariantów obok siebie.** Na odcinek kulis 64 st: 1 duża forma (A albo D), 1–2 średnie
  (B/E), grupa hoodoo albo nic — i **przerwa** (sam piasek + kępy) 10–20 st. Rytm linii nieba: wysoko–nisko–nisko–średnio.
- **Duży–średni–mały = 1 : 0,6 : 0,35** w każdej grupie; grupy po 3 albo 5, ustawione w trójkąt, nie w linię równoległą do Traktu.
- **Skala wysokości:** przód 0,6–1,0, drugi rząd 0,9–1,3, głąb 1,2–1,6 × wysokość bazowa — rośnie ku tyłowi i jest **jaśniejsza
  i mniej nasycona** ku tyłowi (perspektywa powietrzna: `mgla(s, kolor, t)` z `swiat/pustynia_pas/struktury.py`, t ≈ 0,3 w tle; `ton` przyciemnia).
- **Kolor strefy:** każda strefa ma 2 dominujące kolory warstw (np. Dunes: ochra + koral; Canyon: koral + lila; Ruins:
  herbatnik + turkus jako akcent), nie całą tęczę `WARSTWY` w każdej mesie.
- Kanciaste (bloki) i okrągłe (walce) mieszaj w proporcji ok. 1 : 2 — same walce wyglądają jak stos ciastek z puszki.

## 4. Zagroda / plac walki z obrzeżem (bez blokowania walki)

Dziś: polanka = dwa płaskie krążki r 27 / 28,6 (0,2 grub.) + bąble — z oczu gracza **płaski placek-naklejka**. Zasady pasa:
w promieniu 12 od węzła nic wyższego niż 1,6; ścieżka wolna na wys. 0,6–7.

| Pierścień (od węzła) | Co | Wysokość |
|---|---|---|
| 0–12 (plac) | czysto; najwyżej płaskie wzory w gruncie: 2 koncentryczne pasy innego tonu (ΔL* 4–6), mozaika, zmarszczki | ≤ 0,35 |
| 12–22 | 3–5 **kęp** (kępka + kwiatki + kamyk, 3–6 części) w nieregularnych odstępach; nic na torze pętli potworów | ≤ 1,6 |
| 22–27 (brzeg) | **cokół tortu:** 3 krążki schodkowo (r 28,6 / 27,8 / 27,0; wierzchy co 0,12) — widać grubość krawędzi; na brzegu pierścień niskich „pralinek”/kamyków 12–20 szt. co 6–9 st, d 0,9–1,6, z **przerwami 8–10 st tam, gdzie wchodzi Trakt** | ≤ 1,2 |
| 27–32 (poza brzegiem) | od strony kulis: płotek z 4–6 słupków-cukierków (1,3–1,6 wys.) + sznur (belka 0,15) i 1 **znak zagrody** — totem, chorągiew albo posąg 5–9 wys. po stronie dalszej od Traktu (każda zagroda inny) | ≤ 9 |

- Obrys nie koło: 2–3 krążki różnych promieni zachodzące na siebie (fasolka/koniczyna), obrócone 8–80° wokół pionu.
- Ziemia zagrody **o ton ciemniejsza albo w innym odcieniu** niż grunt strefy (ΔL* ≥ 5), brzeg jeszcze o ton ciemniejszy —
  wtedy z kamery na telefonie widać arenę, a jasna ścieżka ją przecina.
- Części na zagrodę: krążki 3–5 + brzeg 16 + kępy 20 + płotek 10 + znak 8–15 ≈ **60–70**.

## 5. Brama do następnej krainy (weenie końca pasa)

- Najwyższa rzecz w ostatniej strefie (12–20) i **widoczna od wejścia do strefy**; z daleka sylwetka, z bliska detal.
- Budowa: 2 pylony (cokół z gzymsem → trzon → głowica z pralinką/kulą Neon) + nadproże albo łuk (przepis 2, a = 6–8) +
  szyld; po bokach „skrzydła” niższego muru (0,4 × wys.) schodzące do kulis — brama nie stoi samotnie.
- Za bramą 2–3 bryły **w kolorach następnej krainy** (zapowiedź: sosenki-lody Gór) — leading line koloru.
- Neon tylko na 2–4 punktach (kule na pylonach, klucz w zworniku). Części 60–100.

## 6. Posąg (punkt orientacyjny, strażnik przejścia)

- Skala 2–3 × gracz (8–14 wys.) na cokole 2-stopniowym z gzymsami; sylwetka z 6–12 brył — duże, czytelne cechy (uszy
  z klinów narożnych, łeb z kuli, łapy z walców), bez drobnicy poniżej 0,5 st.
- Twarzą do ścieżki; oczy Neon (2 kule); w parze — lustrzanie, ale z inną pozą/rekwizytem, nie kopia.
- U stóp kępy i 2 lampiony — „ołtarzyk” mówi, że to miejsce ważne. Części 25–40.

## 7. Roślinność i drobiazg kępami

- **Kępa = 3 albo 5 sztuk:** 1 wysoka + 1–2 średnie + 1–2 niskie, w trójkąt (nie w linię), odstępy nierówne; skala ±20 %,
  obrót losowy, kolor z 2–3 tonów.
- Kępy tam, gdzie styka się bryła z gruntem (stopy skał, filary, słupki, brzegi zagród) i **wzdłuż krawędzi ścieżki** —
  nie na środku pola walki.
- Gęsto–pusto: na każde 3 gęste miejsca 1 „oddech” (czysty grunt ≥ 8×8 st). Rozrzut jednostajny („co 5 st po kępie”)
  czyta się jako siatka — losuj z grupowaniem (Poisson + skupiska), nie z jednorodnym krokiem.
