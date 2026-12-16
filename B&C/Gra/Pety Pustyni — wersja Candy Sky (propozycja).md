---
status: propozycja
tags: [pety, grafika, pustynia]
zrodlo: Paweł, 2026-12-16
---
# Pety Pustyni — wersja Candy Sky (propozycja)

Paweł 16.12.2026: „zdesignuj mi według opisu z innej sesji pety dla jaja pustyni”. Pięć petów z opisu w [[Pustynia — plan krainy (propozycja)]] (§5) jest zrobionych tą samą metodą co pety Lasu, Bagna i Dżungli ([[Pety Bagna i Dżungli — wersja Candy Sky (propozycja)]]). Ten etap to same modele do oceny, bez Higgsfield i bez kredytów. **W grze jeszcze ich nie ma.**

| Pet | Rzadkość | Wygląd | Kości do klipów |
|---|---|---|---|
| Cactuskin | Common | kaktus z buzią w terakotowej doniczce na nóżkach; kolce, rączki-ramiona, różowy kwiat na czubku | rączki (przytulanie „au”), nóżki (dreptanie), kwiat |
| Fennec Pup | Uncommon | piaskowy fenek na czterech łapach, wielkie uszy z różowym środkiem, turkusowa chusta z dzwoneczkiem | uszy osobno (kręcą się jak radary), łapy, ogon |
| Camel Calf | Rare | karmelowy wielbłądek, garb jako gałka lodów truskawkowych z posypką i wisienką, kwiatek w pyszczku | szyja, garb, kwiatek (pluje nim), łapy |
| Sun Scarab | Epic | błękitny skarabeusz w złote kropki, pokrywy skrzydeł, świecące czułki i klejnot, przed sobą małe słońce z buzią | pokrywy (rozchylają się), słońce (toczy je i unosi), nóżki |
| Little Sphinx | Legendary | bryła C „Classic” (wybór Pawła): w spoczynku leży jak Wielki Sfinks z wyciągniętymi łapami, do chodu wstaje na cztery łapy; nemes jako egipska chusta (kaptur z opaską i klejnotem, pasy w złote prążki opadające na pierś), uszy kota, za głową świecący pierścień słońca z promieniami, turkusowe kolczyki, kołnierz ze świecącymi kroplami, skrzydła ze świecącymi piórami, kropki-hieroglify na bokach | nemes z uszami, skrzydła, przednie łapy (obrót w barku o 90° przy wstawaniu), uda i podudzia tylnych łap, ogon z dwóch części |

- Limity spełnione: 43–132 części (limit 150), 8–13 kości (limit 13). Common, Uncommon i Rare nic nie świeci; Sun Scarab ma 15 świecących części, Little Sphinx 50.
- Sfinksik po uwagach Pawła (16.12): oczy jak u reszty rodziny Candy Sky (bez kreski kohl, która z ukosa wyglądała jak zamknięte oko). Dodane skrzydełka, kołnierz i gładki ogon. Potem, na prośbę „żeby było widać, że to legendarny pet”: pierścień słońca za głową (pusty w środku, bo pet zwykle idzie tyłem do kamery), większe skrzydła ze świecącymi końcówkami, hieroglify, kolczyki i wzrost 3,2 zamiast 2,85.

## Little Sphinx — wybór bryły (16.12.2026)
- Paweł obejrzał obecną bryłę i trzy nowe: A „Guardian” (stoi), B „Statue” (siedzi jak posąg kota), C „Classic” (leży jak Wielki Sfinks). Wybrał **C**, „tylko żeby miał animację chodu, a nie siedział cały czas”.
- Rozwiązanie jak przy lisie: w spoczynku leży; w chodzie przednie łapy obracają się w barku o 90° w dół, podudzia tylnych łap (osobne kości `StopaTyl`) prostują się, tułów idzie w górę. Na przejściu między klipami rig płynnie przechodzi między pozami (0,16 s).
- Klipy sfinksika są gotowe (spoczynek na leżąco, chód, radość, wyklucie, popis „Riddle of the Sands”); film podglądu jest poza grą. Efekty popisu (hieroglify, rozbłysk oczu, słup światła) dojdą przy wgrywaniu.
- Agent rekomendował B (jedyna siedząca sylwetka wśród petów); C jest najbardziej „sfinksowy”, a wstawanie do chodu usuwa jego wadę.

## Gdzie to jest
- Modele i kości: `swiat/postacie/pety_pustyni_candy.py` (`--sprawdz` wypisuje części i kości); klipy na razie tylko sfinksika (`KLIPY`).
- Plansza (trzy widoki każdego peta): `swiat/pety_proba/klatki/candy_pustynia_modele.jpg`.

## Do zrobienia po akceptacji
- Klipy: spoczynek, chód, radość, wyklucie, plus psota (Common–Rare) albo popis „Sunrise Roll” / „Riddle of the Sands” (Epic, Legendary).
- Motywy efektów w `EfektyPetow.luau` (słońce, piasek) i wpisy w `swiat/pety_proba/ustawienia.json`, potem wgranie do `Workspace/PetyProba` w miejsce starych petów pustyni.

## Powiązane
- [[Pety]] · [[Pustynia — plan krainy (propozycja)]] · [[Pety Bagna i Dżungli — wersja Candy Sky (propozycja)]] · [[Dziennik zmian]]
