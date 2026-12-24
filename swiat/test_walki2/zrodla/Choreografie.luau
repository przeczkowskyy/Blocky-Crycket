--[[
	Choreografie — DANE odtwarzacza walki v2: co odtwarzacz robi z każdym typem zdarzenia dziennika, jak wygląda każda
	umiejętność i każdy efekt. Sam kod choreografii jest w OdtwarzaczWalki2 (Choreo.<styl>, Obsluga.<nazwa>) i
	Efekty3D (Wyglad.<wyglad>, Pocisk.<pocisk>, Wybuch.<wybuch>).

	Test bez Studio (testy/test_odtwarzacza.py) czyta ten plik i pilnuje, że:
	  • każdy typ zdarzenia z Dziennik.TYPY ma wpis w ZDARZENIA, a każda obsługa istnieje w odtwarzaczu,
	  • każda umiejętność z tools/walka/dane_walki.json ma wpis w UMIEJETNOSCI ze znanym stylem (i odwrotnie),
	  • każdy efekt z danych ma wpis w EFEKTY ze znanym wyglądem,
	  • pociski i wybuchy wskazane w tabelach istnieją w Efekty3D,
	  • własny wygląd umiejętności u aktora (UMIEJETNOSCI_AKTORA) nie zmienia stylu, czasu ani kamery wpisu ogólnego.
	Nowa umiejętność bez wpisu NIE zostanie więc po cichu bez animacji. Gdyby mimo to w grze trafiło się coś bez wpisu,
	odtwarzacz gra styl zastępczy (ZASTEPCZY) i liczy to w atrybucie OstatnieBrakiChoreografii.

	Pola wpisu umiejętności:
	  styl     "wrecz" (doskok i cios), "skok" (wyskok i cios z góry), "pocisk" (coś leci od aktor:punkt("Pocisk") do
	           piersi celu), "chmura" (chmura płynie i otula cel), "korzenie" (korzenie wyrastają spod celu),
	           "w_klipie" (efekt jest w klipie aktora — bańka i kałuża Leśnego Slime'a, korzenie Strażnika Gaju: atakujący
	           stoi, a kości efektu sięgają do celu, patrz Klipy „wydluz”; punkt = punkt efektu w modelu (opis; rozbłysk
	           `wybuch` stoi tam, gdzie efekt ląduje: zasięg klipu + wydłużenie), celPrzod = efekt trafia w przód celu,
	           puszcza = ile sekund klipu po trafieniu efekt trzyma cel — bez odrzutu),
	           "na_siebie" (aura wokół rzucającego; efekt pokazuje zdarzenie efekt_nalozony)
	  pocisk   rodzaj pocisku (Efekty3D: Pocisk.<nazwa>); predkosc w studach na sekundę, luk = wysokość łuku lotu
	  wybuch   rozbłysk przy trafieniu (Efekty3D: Wybuch.<nazwa>)
	  smuga    kolor smugi za bronią w czasie ciosu;  fala = kolor fali uderzeniowej na ziemi;  pazury = kolor śladów
	  aura     błysk przy rzuceniu umiejętności na siebie (Efekty3D: Wybuch.<nazwa>)
	  kamera   ujęcie umiejętności (patrz Kamera w OdtwarzaczWalki2); stronaKamery = -1 → kamera od strony lasu
	  dojazd   0…1 przy ujęciu „boczny” i przy krytyku: tuż przed trafieniem kamera podjeżdża do celu (cios bossa: kot jest większy)
	  odPrzodu stopnie, tylko „na_siebie”: kamera bliżej i od strony twarzy (z boku broń zasłania pierś); wróg zostaje poza kadrem
	  zamach   (ujęcie boczne) studs ponad głowę atakującego, na które sięga broń w zamachu z wyskokiem — kadr liczony
	           z tą wysokością (Miażdżący cios)
	           (np. Zwiadowca przy strzale stoi bokiem, piersią od kamery planu ogólnego)
	  wstrzas  siła drżenia kamery przy trafieniu
	  scenka   (22.12.2026) duży efekt umiejętności z ScenkiWalki.SCENKI (fazy start / wypuszczenie / trafienie);
	           zastępuje rozbłysk `wybuch`, falę i pazury tego wpisu
	  stop     zatrzymanie klatki w chwili trafienia (sekundy rzeczywiste); scena oddaje ten czas zaraz po nim
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local Ch = {}

-- typ zdarzenia dziennika → obsługa w odtwarzaczu (Obsluga.<nazwa>)
Ch.ZDARZENIA = {
	cios = "atak",
	krytyk = "atak",
	blok = "atak",
	unik = "atak",
	umiejetnosc = "umiejetnosc",
	efekt_tick = "tykniecie",
	efekt_nalozony = "nalozenie",
	efekt_koniec = "koniec",
	utrata_tury = "utrata",
	wskrzeszenie = "wskrzeszenie", -- v3 (propozycja D-094): powalony wstaje z częścią życia, raz na walkę
	leczenie = "leczenie", -- Karol 21.12 (zadanie: premie ⚙ biżuterii w walce): Ankh — raz na walkę część życia wraca
}
-- zdarzenie nieznane odtwarzaczowi (nowszy silnik): ostrzeżenie w konsoli, paski i mana z dziennika, bez animacji
Ch.NIEZNANE = "nieznane"

-- style choreografii (Choreo.<styl> w odtwarzaczu)
Ch.STYLE = { "wrecz", "skok", "pocisk", "chmura", "korzenie", "w_klipie", "na_siebie" }

-- zwykły cios aktora: klucz aktora → wpis jak u umiejętności; brak wpisu = ZWYKLY_CIOS
Ch.ZWYKLY_CIOS = { styl = "wrecz", smuga = false }
Ch.ATAK = {
	mag = { styl = "pocisk", pocisk = "iskra_candy", wybuch = "iskra_candy", predkosc = 20 }, -- zwykły atak Maga jest magiczny: mały pocisk z kostura
}

--[[ D-222 (2.12.2026, propozycja Karola): zwykły cios WEDŁUG RODZAJU BRONI w łapie aktora (aktor.rodzajBroni z tabeli
	aktorów: swiat/postacie/kot_bronie.py) — ważniejszy niż ATAK aktora; rodzaj bez wpisu gra ATAK aktora albo
	ZWYKLY_CIOS (cięcie, rąbnięcie, uderzenie z góry, pchnięcie — różnią się klipem, nie choreografią). Broń strzelana
	nie podchodzi do celu: kot strzela z miejsca, pocisk leci z punktu Pocisk (proca — widełki, łuk — PociskLuk w lewej
	łapie) i dolatuje w chwili trafienia z dziennika. Liczby walki bez zmian. ]]
Ch.ATAK_BRONI = {
	proca = { styl = "pocisk", pocisk = "kamyk", wybuch = "cios_candy", predkosc = 19, luk = 0.45 },
	-- grot = 1,09: od środka mniejszej strzały do czubka (3.12.2026; dawniej odtwarzacz zakładał 2,1)
	luk = { styl = "pocisk", pocisk = "strzala_zwykla", wybuch = "cios_candy", predkosc = 22, grot = 1.09 },
}
--[[ CZUCIE ZWYKŁEGO CIOSU (24.12.2026, polecenie Pawła: „poprawił animacje uników, ataków podstawowych, krytyka (…) dymki”).
	Tylko zdarzenia BEZ umiejętności: cios, krytyk, unik i blok; umiejętności grają swoje scenki (D-326) po staremu. Czas
	zdarzenia, chwila trafienia i liczby są z dziennika — tu jest tylko to, jak ten czas wygląda.
	Rytm ciosu wręcz: zamach → `zawis` na szczycie → `uderzenie` (opadnięcie broni) → zatrzymanie klatki → reakcja celu.
	Siła reakcji s = pierwiastek z (obrażenia / życie celu / norma), w granicach `sila`; mnoży odrzut, pochylenie, zgniecenie,
	zatrzymanie klatki, rozbłysk i wielkość liczby. ]]
Ch.CZUCIE = {
	uderzenie = 0.13, zawis = 0.11, zawisKryt = 0.2, -- s czasu sceny
	norma = 0.12, sila = { 0.45, 1.6 }, silaKryt = 1.3, -- krytyk nigdy nie jest słabszy niż silaKryt
	odrzut = 1.15, odrzutKryt = 2.1, podskokKryt = 1.15, -- studs przy s = 1
	stop = { 0.03, 0.08 }, stopKryt = 0.14, stopBlok = 0.05, -- s rzeczywiste (od najsłabszego do najmocniejszego ciosu)
	-- krytyk zwykłym ciosem: scena zwalnia na szczycie zamachu, uderzenie gra pełną prędkością, potem klatka staje i cel leci
	-- wolno. Całość jest krótsza od dawnego zwolnienia 0,22 przez 0,7 s (4,2 s na ekranie → ok. 2,7 s)
	krytZamach = 0.5, krytLot = { od = 0.07, czas = 0.34, tempo = 0.34 },
	-- unik: najkrótsze zwolnienie w chwili, gdy broń mija cel
	unik = { przed = 0.06, po = 0.06, tempo = 0.7 },
	-- rozbłysk stoi tyle drogi od powierzchni celu ku końcowi broni (0 = na celu, 1 = na broni), nie na twarzy atakującego
	kuBroni = 0.35,
}
-- rodzaj broni w łapie → wybuch (Efekty3D: Wybuch.<nazwa>), mnożniki odrzutu i zgniecenia, skręt celu (stopnie), słowa w dymku.
-- Bez pola wybuch: zostaje własny rozbłysk pocisku. Potwory: CZUCIE_POTWORA (klucz aktora), reszta: CZUCIE_ZWYKLE.
Ch.CZUCIE_BRONI = {
	miecz = { wybuch = "cios_ciecie", odrzut = 1, zgniot = 0.8, skret = 11, slowa = { "SLASH!", "SWISH!" } },
	topor = { wybuch = "cios_rabniecie", odrzut = 1.1, zgniot = 1.1, skret = 5, slowa = { "CHOP!", "CRACK!" } },
	mlot = { wybuch = "cios_lupniecie", odrzut = 1.25, zgniot = 1.4, skret = 0, slowa = { "BONK!", "POW!" } },
	dzida = { wybuch = "cios_pchniecie", odrzut = 1.15, zgniot = 0.6, skret = 4, slowa = { "POKE!", "JAB!" } },
	sztylet = { wybuch = "cios_pchniecie", odrzut = 0.8, zgniot = 0.6, skret = 8, slowa = { "SLICE!", "JAB!" } },
	proca = { wybuch = "cios_kulka", odrzut = 0.85, zgniot = 1, skret = 6, slowa = { "POP!", "BONK!" } },
	luk = { wybuch = "cios_kulka", odrzut = 0.95, zgniot = 0.7, skret = 5, slowa = { "ZING!", "THUNK!" } },
	kostur = { odrzut = 0.9, zgniot = 0.8, skret = 0, slowa = { "ZAP!", "POOF!" } },
}
Ch.CZUCIE_ZWYKLE = { wybuch = "cios_lupniecie", odrzut = 1, zgniot = 1, skret = 0, slowa = { "POW!", "BAM!" } }
Ch.CZUCIE_POTWORA = {
	lesny_slime = { wybuch = "cios_plask", odrzut = 0.9, zgniot = 1.2, skret = 0, slowa = { "SPLAT!", "BOING!" } },
	cierniowy_wilk = { wybuch = "cios_klapniecie", odrzut = 1, zgniot = 0.8, skret = 6, slowa = { "CHOMP!", "SNAP!" } },
	muchomornik = { wybuch = "cios_plask", odrzut = 0.9, zgniot = 1.3, skret = 0, slowa = { "BOING!", "POOF!" } },
	lesny_troll = { wybuch = "cios_lupniecie", odrzut = 1.3, zgniot = 1.5, skret = 0, slowa = { "SMASH!", "BONK!" } },
	straznik_lasu = { wybuch = "cios_lupniecie", odrzut = 1.3, zgniot = 1.5, skret = 0, slowa = { "SMASH!", "THUD!" } },
	rechotek = { wybuch = "cios_plask", odrzut = 0.9, zgniot = 1.2, skret = 0, slowa = { "SPLAT!", "BOING!" } },
	klodoklap = { wybuch = "cios_klapniecie", odrzut = 1.1, zgniot = 1, skret = 4, slowa = { "CHOMP!", "SNAP!" } },
	ropucha_z_chatka = { wybuch = "cios_plask", odrzut = 1.1, zgniot = 1.3, skret = 0, slowa = { "SPLAT!", "THUD!" } },
	straznik_topieli = { wybuch = "cios_lupniecie", odrzut = 1.3, zgniot = 1.4, skret = 0, slowa = { "SMASH!", "THUD!" } },
	zwijogon = { wybuch = "cios_ciecie", odrzut = 0.9, zgniot = 0.7, skret = 9, slowa = { "SWISH!", "SLAP!" } },
	gebokwiat = { wybuch = "cios_klapniecie", odrzut = 1, zgniot = 0.9, skret = 0, slowa = { "CHOMP!", "SNAP!" } },
	waz_stu_lian = { wybuch = "cios_klapniecie", odrzut = 1.1, zgniot = 0.9, skret = 5, slowa = { "CHOMP!", "SNAP!" } },
	skorpion_cierniogon = { wybuch = "cios_pchniecie", odrzut = 1, zgniot = 0.7, skret = 5, slowa = { "SNIP!", "JAB!" } },
	orzel_wichroskrzydly = { wybuch = "cios_ciecie", odrzut = 1, zgniot = 0.7, skret = 8, slowa = { "SWISH!", "SLASH!" } },
}
Ch.CZUCIE_POTWORA.wojownik, Ch.CZUCIE_POTWORA.zwiadowca, Ch.CZUCIE_POTWORA.mag = Ch.CZUCIE_BRONI.miecz, Ch.CZUCIE_BRONI.sztylet, Ch.CZUCIE_BRONI.kostur
--[[ Kiedy przy zwykłym trafieniu pada słowo (POW!, BONK!, SLASH!): szansa przy słabym i mocnym ciosie (s ≥ mocny), a przy tempie
	×2 i ×3 mnożnik `szybko`; przy ×4 wcale. Losowanie z ziarna walki i numeru zdarzenia, więc powtórka wygląda tak samo. ]]
Ch.SLOWA = { szansa = 0.28, szansaMocny = 0.75, mocny = 1.12, szybko = 0.5, umiejetnosc = { "BOOM!", "POW!" } }

-- umiejętność według rodzaju broni (jak UMIEJETNOSCI_AKTORA: wpis zastępuje ogólny, pola POLA_CZASU takie same jak we
-- wpisie ogólnym — test pilnuje; zmienia się tylko wygląd): z procy leci zatruty kamyk zamiast strzały
Ch.UMIEJETNOSCI_BRONI = {
	proca = {
		zatruta_strzala = { styl = "pocisk", pocisk = "kamyk_trujacy_candy", wybuch = "trucizna", predkosc = 16, stronaKamery = -1, wstrzas = 0.35, scenka = "zatruta_strzala", stop = 0.06 },
	},
}

-- umiejętność bez wpisu (gdyby się trafiła): magiczna → pocisk, inna → cios wręcz
Ch.ZASTEPCZY = {
	magiczne = { styl = "pocisk", pocisk = "iskra", wybuch = "iskra" },
	fizyczne = { styl = "wrecz", smuga = "#FFFFFF" },
	sam = { styl = "na_siebie", aura = "blask" },
}

Ch.UMIEJETNOSCI = {
	-- Wojownik
	ciecie = { styl = "wrecz", smuga = "#FFC02E", wstrzas = 0.5, kamera = "zaBroniacym", scenka = "ciecie", stop = 0.09 },
	-- 17.11.2026: kamera z boku (jak przy uderzeniu z góry) zamiast zza Wojownika — tam stał za blisko i zamach ucinał mu
	-- głowę; zamach = ile studów nad głową sięga miecz z wyskokiem z klipu (9,2 studa nad ziemią przy wzroście 5,7)
	miazdzacy_cios = { styl = "wrecz", smuga = "#FFC94A", fala = "#B08A58", wstrzas = 0.8, kamera = "boczny", zamach = 3.5, scenka = "miazdzacy_cios", stop = 0.1 },
	kamienna_skora = { styl = "na_siebie", aura = "kamien", scenka = "kamienna_skora", wstrzas = 0.3 },
	-- Zwiadowca
	uderzenie_z_gory = { styl = "skok", smuga = "#FFFFFF", fala = "#B08A58", wysokosc = 4.5, wstrzas = 0.65, scenka = "uderzenie_z_gory", stop = 0.09 },
	-- prędkości pocisków (studs/s) od 15.11 niższe: lot 0,45–0,7 s (odtwarzacz i tak pilnuje tych granic)
	zatruta_strzala = { styl = "pocisk", pocisk = "strzala_trujaca", wybuch = "trucizna", predkosc = 16, stronaKamery = -1, grot = 1.09, wstrzas = 0.35, scenka = "zatruta_strzala", stop = 0.06 },
	skupienie = { styl = "na_siebie", aura = "zloto", scenka = "skupienie" },
	-- Mag
	kula_ognia = { styl = "pocisk", pocisk = "kula_ognia_candy", wybuch = "ogien", predkosc = 15, wstrzas = 0.6, scenka = "kula_ognia", stop = 0.09 },
	lodowy_pocisk = { styl = "pocisk", pocisk = "krysztal_lodu", wybuch = "lod", predkosc = 17, grot = 1.2, wstrzas = 0.5, scenka = "lodowy_pocisk", stop = 0.08 },
	bariera = { styl = "na_siebie", aura = "bariera", scenka = "bariera" },
	-- Karol 22.12 (zadanie: 13 nowych heksów, D-325): czwarte umiejętności ścieżek klas i sześć super-umiejętności (sceny: ScenkiDrzewka)
	dzikie_pazury = { styl = "wrecz", wstrzas = 0.55, kamera = "zaBroniacym", scenka = "dzikie_pazury", stop = 0.08 },
	cios_tarcza = { styl = "wrecz", wstrzas = 0.7, kamera = "boczny", scenka = "cios_tarcza", stop = 0.1 },
	krok_cienia = { styl = "skok", wysokosc = 2.5, wstrzas = 0.5, scenka = "krok_cienia", stop = 0.08 },
	sidla = { styl = "pocisk", pocisk = "potrzask", wybuch = "cios_candy", predkosc = 16, luk = 1.8, grot = 0.6, stronaKamery = -1, wstrzas = 0.5, scenka = "sidla", dzwiekUderzenia = "cios", stop = 0.08 },
	klatwa = { styl = "pocisk", pocisk = "ognik_klatwy", wybuch = "iskra_candy", predkosc = 15, grot = 0.7, wstrzas = 0.45, scenka = "klatwa", dzwiekUderzenia = "lodowy_pocisk", stop = 0.07 },
	lancuch_blyskawic = { styl = "pocisk", pocisk = "kula_pradu", wybuch = "iskra_candy", predkosc = 20, grot = 0.6, wstrzas = 0.65, scenka = "lancuch_blyskawic", dzwiekUderzenia = "lodowy_pocisk", stop = 0.08 },
	ostrze_niebios = { styl = "wrecz", wstrzas = 1, kamera = "boczny", zamach = 5, scenka = "ostrze_niebios", dzwiekUderzenia = "krytyk", stop = 0.12 },
	mlot_swiatla = { styl = "wrecz", wstrzas = 1, kamera = "boczny", zamach = 5, scenka = "mlot_swiatla", dzwiekUderzenia = "krytyk", stop = 0.12 },
	taniec_cieni = { styl = "skok", wysokosc = 4.5, wstrzas = 0.9, scenka = "taniec_cieni", dzwiekUderzenia = "krytyk", stop = 0.12 },
	ulewa_strzal = { styl = "pocisk", pocisk = "strzala_trujaca", wybuch = "cios_candy", predkosc = 14, luk = 7, grot = 1.09, stronaKamery = -1, wstrzas = 0.85, scenka = "ulewa_strzal", dzwiekUderzenia = "krytyk", stop = 0.1 },
	czarna_dziura = { styl = "pocisk", pocisk = "mroczna_kula", wybuch = "iskra_candy", predkosc = 13, luk = 3.5, grot = 0.7, wstrzas = 1, scenka = "czarna_dziura", dzwiekUderzenia = "kula_ognia", stop = 0.12 },
	spadajaca_gwiazda = { styl = "pocisk", pocisk = "iskra_gwiazdy", wybuch = "iskra_candy", predkosc = 13, luk = 5, grot = 0.5, wstrzas = 1, scenka = "spadajaca_gwiazda", dzwiekUderzenia = "kula_ognia", stop = 0.12 },
	-- potwory lasu
	-- bańka i kałuża z klipu modelu; lot = bańka leci od kl. 21 (0,7 s klipu) do trafienia, odtwarzacz gra ten odcinek
	-- wolniej (ok. 0,55 s sceny) ze smugą za kością Kula; kaluza = dysk kwasu na ziemi do końca kałuży w klipie (kl. 65)
	-- (wpis w jednym wierszu: test bez Studio czyta tę tabelę wierszami)
	kwasny_plusk = { styl = "w_klipie", punkt = "Plusk", wybuch = "kwas", celPrzod = true, wstrzas = 0.5, kamera = "boczny", lot = { od = 0.7, czas = 0.5, zamach = 0.5, kosc = "Kula" }, scenka = "kwasny_plusk", stop = 0.07 }, -- glut, korona i kałuża: ScenkaSlime
	rozszarpanie = { styl = "wrecz", pazury = "#FF3B4F", wstrzas = 0.5, kamera = "zaBroniacym", scenka = "rozszarpanie", stop = 0.08 },
	chmura_zarodnikow = { styl = "chmura", kolor = "#B07CFF", wybuch = "zarodniki", wstrzas = 0.3, scenka = "chmura_zarodnikow" },
	ogluszajace_uderzenie = { styl = "wrecz", fala = "#8B6A43", wstrzas = 0.85, kamera = "zaBroniacym", scenka = "ogluszajace_uderzenie", stop = 0.1 },
	uscisk_korzeni = { styl = "w_klipie", punkt = "Korzenie", puszcza = 0.53, wstrzas = 0.45, kamera = "boczny", scenka = "uscisk_korzeni", stop = 0.07 }, -- korzenie z klipu: zaciśnięte kl. 50–66
}

--[[ Efekty na postaci: widoczne od efekt_nalozony do efekt_koniec (albo końca walki).
	wyglad  Efekty3D: Wyglad.<nazwa> (trwała ozdoba na postaci)
	kolor   kolor napisu tyknięcia i ikony
	ikona   ikona z pikseli w interfejsie (InterfejsWalki2)
	napis   napis przy nałożeniu = nazwa efektu z danych silnika wielkimi literami i „!” (test tego pilnuje — napis
	        nie może mówić czego innego niż dziennik)
	znaczek co pokazuje znaczek w lewym górnym rogu ikony (v3): "stosy" = „×N” (trucizna w stosach, gdy N > 1),
	        "procent" = „−N%” (tarcza procentowa: wartosc przy nałożeniu); bez pola — tylko licznik tur
	Statusy v3 mają różny charakter (ZMIANY_SESJA_1611.md): spowolnienie NIE zabiera tury (lód, płatek śniegu),
	ogłuszenie zabiera najbliższą turę (gwiazdki nad głową, napis „TRACI TURĘ!” przy utrata_tury), tarcza z
	umiejętności zmniejsza trafienia o procent przez 3 tury (bez „zapasu” pochłaniania). ]]
Ch.EFEKTY = {
	trucizna = { wyglad = "bable", kolor = "#8BEA4E", ikona = "trucizna", napis = "TRUCIZNA!", znaczek = "stosy" },
	podpalenie = { wyglad = "plomyki", kolor = "#FF9A2E", ikona = "ogien", napis = "PODPALENIE!" },
	krwawienie = { wyglad = "kropelki", kolor = "#FF4A5E", ikona = "kropla", napis = "KRWAWIENIE!" },
	spowolnienie = { wyglad = "szron", kolor = "#7FD8FF", ikona = "sniezynka", napis = "SPOWOLNIENIE!" },
	ogluszenie = { wyglad = "kurczaczki", kolor = "#FFE14A", ikona = "gwiazdki", napis = "OGŁUSZENIE!" },
	zdarcie_pancerza = { wyglad = "pekniety", kolor = "#D9A066", ikona = "pancerz", napis = "ZDARTY PANCERZ!" },
	kamienna_skora = { wyglad = "glazy", kolor = "#C9CED6", ikona = "kamien", napis = "KAMIENNA SKÓRA!", znaczek = "procent" },
	bariera = { wyglad = "kopula", kolor = "#6FE3FF", ikona = "banka", napis = "BARIERA!", znaczek = "procent" },
	skupienie = { wyglad = "celownik", kolor = "#FFD23F", ikona = "oko", napis = "SKUPIENIE!" },
}
--[[ WŁASNY WYGLĄD UMIEJĘTNOŚCI U AKTORA (18.11.2026, propozycja — Dżungla): klucz aktora → id umiejętności → wpis jak
	w UMIEJETNOSCI. Silnik zna tylko id umiejętności („lodowy_pocisk”), a potwory Dżungli pożyczają umiejętności klas
	i lasu — tutaj ta sama umiejętność dostaje inny wygląd, gdy rzuca ją dany aktor (usypiający pyłek Gębokwiata nie
	wygląda jak lodowy sopel Maga). Odtwarzacz bierze wpis stąd, a gdy go nie ma — z UMIEJETNOSCI, więc bohaterowie
	grają jak dotąd. Od 22.12.2026 (polecenie Pawła: „każdy przeciwnik ma mieć unikatowe skille do jego budowy”) wpisy ma
	też Las i Bagno; żadna scenka nie jest wspólna dla dwóch potworów ani dla potwora i gracza (test tego pilnuje).
	Wpis ZASTĘPUJE wpis ogólny w całości. Pola, od których zależą czasy sceny i kamera (POLA_CZASU), MUSZĄ być takie
	same jak we wpisie ogólnym — test bez Studio tego pilnuje; zmienia się tylko wygląd, napis i dźwięk.
	Pola dodatkowe (działają też w UMIEJETNOSCI, tam ich dziś nie ma):
	  nazwa               napis umiejętności na ekranie zamiast nazwy z danych silnika (dziennik i liczby bez zmian)
	  wyglady             efekt → Wyglad.<nazwa>: ozdoba statusu, gdy nałożyła go ta umiejętność tego aktora (ikona,
	                      kolor i napis statusu zostają z EFEKTY — status wygląda w interfejsie jak zawsze)
	  grot                (pocisk) ile studów przed środkiem pocisku jest jego przód
	  kly                 (wręcz) kolor czterech kłów zatrzaskujących się na celu (Efekty3D: fx:ukaszenie)
	  pazuryKrzyz         (wręcz) ślady pazurów na krzyż (dwie łapy)
	  dzwiekUderzenia     zdarzenie katalogu dźwięków (swiat/dzwiek_gra, z „uderzenie”) grane ze szczytem na trafieniu
	                      zamiast domyślnego; false = bez odcinka katalogu na trafieniu
	  dzwiekWypuszczenia  zdarzenie katalogu grane przy wypuszczeniu pocisku zamiast „rzut” (głos potwora na początku
	                      umiejętności milknie, gdy to ten sam dźwięk)
	  dzwiekWbudowany     dźwięk z Ustawienia.DZWIEKI przy trafieniu, gdy katalog się nie wczytał (zamiast „wybuch”) ]]
Ch.POLA_CZASU = { "styl", "predkosc", "luk", "kamera", "stronaKamery", "zamach", "wysokosc", "celPrzod", "puszcza", "punkt", "lot", "kaluza" }
Ch.UMIEJETNOSCI_AKTORA = {
	-- Las: wilk zostawia krąg jeżynowych kolców, Grzybek stawia nad celem wielki kapelusz, Troll wbija pień (Slime i Strażnik
	-- Gaju są jedynymi właścicielami wpisów ogólnych kwasny_plusk i uscisk_korzeni)
	-- (wilk i Muchomornik mają wpisy w swoich plikach: ScenkaWilk, ScenkaMuchomor — patrz WPISY_SCENEK na końcu)
	lesny_troll = {
		ogluszajace_uderzenie = { styl = "wrecz", fala = "#8B6A43", wstrzas = 0.85, kamera = "zaBroniacym", nazwa = "Cios pniem" },
	},
	-- Bagno: żaba plaska brzuchem, Bulgotnik dmucha bańkę i wypuszcza duszki z kija, kłoda zatrzaskuje paszczę, Ropucha
	-- dymi z komina i skacze z chatką, Strażnik podnosi falę błota
	rechotek = {
		uderzenie_z_gory = { styl = "skok", smuga = "#3FB8AA", fala = "#3FB8AA", wysokosc = 4.5, wstrzas = 0.65, nazwa = "Plask brzuchem", dzwiekUderzenia = "galareta", dzwiekWbudowany = "plusk" },
	},
	bulgotnik = {
		bariera = { styl = "na_siebie", aura = "bariera", nazwa = "Wielka bańka", wyglady = { bariera = "banka_candy" } },
		chmura_zarodnikow = { styl = "chmura", kolor = "#8FA83A", wybuch = "zarodniki", wstrzas = 0.3, nazwa = "Błędne ogniki" },
	},
	klodoklap = {
		miazdzacy_cios = { styl = "wrecz", smuga = false, fala = "#A0703E", wstrzas = 0.8, kamera = "boczny", zamach = 3.5, nazwa = "Kłap kłodą" },
	},
	ropucha_z_chatka = {
		chmura_zarodnikow = { styl = "chmura", kolor = "#4A445E", wybuch = "zarodniki", wstrzas = 0.3, nazwa = "Dym z komina" },
		uderzenie_z_gory = { styl = "skok", smuga = false, fala = "#A0703E", wysokosc = 4.5, wstrzas = 0.65, nazwa = "Skok z chatką" },
	},
	straznik_topieli = {
		ogluszajace_uderzenie = { styl = "wrecz", fala = "#66502F", wstrzas = 0.85, kamera = "zaBroniacym", nazwa = "Fala błota", dzwiekUderzenia = "galareta", dzwiekWbudowany = "plusk" },
	},
	-- Zwijogon: „Kamuflaż” (Skupienie) — liście zamiast złotego błysku; rozszarpanie: język przyciąga go do celu, potem łapy na krzyż
	zwijogon = {
		skupienie = { styl = "na_siebie", aura = "kamuflaz", nazwa = "Kamuflaż", wyglady = { skupienie = "kamuflaz_candy" } },
		rozszarpanie = { styl = "wrecz", pazury = "#FF5A3C", pazuryKrzyz = true, wybuch = "liscie", wstrzas = 0.5, kamera = "zaBroniacym", nazwa = "Smagnięcie językiem" },
	},
	-- Gębokwiat: usypiający pyłek (silnik: lodowy pocisk ze spowolnieniem) — żółta chmura, „zzz” nad uśpionym
	gebokwiat = {
		lodowy_pocisk = { styl = "pocisk", pocisk = "pylek", wybuch = "pylek", predkosc = 17, wstrzas = 0.3, grot = 0.9, nazwa = "Usypiający pyłek", wyglady = { spowolnienie = "sen_candy" }, dzwiekUderzenia = false, dzwiekWypuszczenia = "zarodniki" },
	},
	-- Kokosowy Siłacz: oba kokosy z góry (silnik: Potężne cięcie) — brązowa smuga, odłamki łupiny, fala na ziemi
	kokosowy_silacz = {
		ciecie = { styl = "wrecz", smuga = "#C8935A", fala = "#B08A58", wybuch = "kokos", wstrzas = 0.55, kamera = "zaBroniacym", nazwa = "Kokosy z góry" },
	},
	-- Pancernik Ruin: Kamienna skóra — płyty ruin z turkusowym rytem zamiast szarych głazów
	pancernik_ruin = {
		kamienna_skora = { styl = "na_siebie", aura = "ruiny", wstrzas = 0.3, nazwa = "Pradawna skorupa", wyglady = { kamienna_skora = "ruiny" } },
	},
	-- Wąż Stu Lian: jad (silnik: Zatruta strzała) — zielona struga i bąble; ukąszenie (silnik: Rozszarpanie) — kły
	waz_stu_lian = {
		zatruta_strzala = { styl = "pocisk", pocisk = "jad", wybuch = "jad", predkosc = 16, stronaKamery = -1, grot = 0.7, wstrzas = 0.35, nazwa = "Plunięcie jadem", dzwiekUderzenia = "galareta", dzwiekWypuszczenia = "rzut", dzwiekWbudowany = "plusk" },
		rozszarpanie = { styl = "wrecz", kly = "#FFF6DC", wybuch = "ukaszenie", wstrzas = 0.5, kamera = "zaBroniacym", nazwa = "Ukąszenie" },
	},
}

-- efekt bez wpisu (gdyby się trafił)
Ch.EFEKT_ZASTEPCZY = { wyglad = "blask", kolor = "#FFFFFF", ikona = "oko", napis = "EFEKT!" }

-- ten sam efekt nakładają różne umiejętności: wygląd na postaci zależy od tej, która go nałożyła
-- (efekt → umiejętność → Wyglad.<nazwa>). Test pilnuje, że KAŻDA umiejętność, która nakłada ogłuszenie albo
-- spowolnienie, ma tu wpis (lód przy lodowym pocisku, pnącza przy uścisku korzeni, gwiazdki przy ogłuszającym
-- uderzeniu trolla i Miażdżącym ciosie).
Ch.WYGLAD_OD_UMIEJETNOSCI = {
	spowolnienie = { lodowy_pocisk = "szron", sidla = "sidla_candy", ulewa_strzal = "sidla_candy", spadajaca_gwiazda = "szron" },
	ogluszenie = { uscisk_korzeni = "pnacza_candy", ogluszajace_uderzenie = "kurczaczki", miazdzacy_cios = "kurczaczki",
		cios_tarcza = "kurczaczki", sidla = "sidla_candy", lancuch_blyskawic = "kurczaczki", mlot_swiatla = "kurczaczki" },
	zdarcie_pancerza = { kwasny_plusk = "tarcza_peka" }, -- stalowa tarcza pęka od kwasu (22.12.2026, ScenkaSlime)
}
-- efekty, przy których odtwarzacz pulsuje ozdobą w chwili utrata_tury (tylko ogłuszenie zabiera turę)
Ch.TRACI_TURE = { ogluszenie = true }

--[[ Blok (v3: każda klasa i każdy potwór). Aktor z klipem bloku (Wojownik z tarczą) gra klip i iskry przy punkcie
	Tarcza; reszta — parada proceduralna: odchylenie i krok w tył, łuk „odbicia” przed bronią (punkt Bron) albo
	przed piersią, iskry. Napis „BLOK −N%” (N z walka.czesc_przez_blok) i mniejsza liczba = część, która przeszła. ]]
Ch.BLOK = {
	kolor = "#7CF3FF", -- łuk parady i napis
	odchylenie = 14, -- stopnie
	cofniecie = 0.7, -- studs
}

--[[ Etykiety premii w zapowiedzi pasywek na starcie walki (tekst UI; liczby zawsze z danych silnika):
	klucz modyfikatora → { tekst, jednostka } — jednostka "%" (ułamek → procent), "pp" (punkty procentowe),
	"pkt" (punkty), "tury", "stosy", "x" (dodatek do mnożnika). Test pilnuje, że każdy modyfikator z danych ma tu
	etykietę (nowy modyfikator silnika bez etykiety = błąd testu). ]]
Ch.MODYFIKATORY = {
	kolejnosc = {
		"zycie", "cios", "cios_zwykly", "moc", "pancerz", "odpornosc", "unik", "blok", "krytyk", "mnoznik_krytyka",
		"zysk_many", "koszt_many", "mana_startowa", "pancerz_wroga", "szansa_zaklecia", "stosy_trucizny",
		"sila_trucizny", "trwanie_podpalenia", "podpalenie_kryt", "leczenie_prog", "leczenie",
	},
	-- 28.11.2026: teksty po angielsku (pytanie 120) — PlanWalki.opisPasywki składa „+4% HP · +2% damage”
	zycie = { tekst = "HP", jednostka = "%" },
	cios = { tekst = "damage", jednostka = "%" },
	cios_zwykly = { tekst = "basic attack", jednostka = "%" },
	moc = { tekst = "skill power", jednostka = "%" },
	pancerz = { tekst = "Armor", jednostka = "%" },
	odpornosc = { tekst = "magic resist", jednostka = "%" },
	unik = { tekst = "dodge", jednostka = "pp" },
	blok = { tekst = "block", jednostka = "pp" },
	krytyk = { tekst = "crit chance", jednostka = "pp" },
	mnoznik_krytyka = { tekst = "crit multiplier", jednostka = "x" },
	zysk_many = { tekst = "mana gain", jednostka = "%" },
	koszt_many = { tekst = "mana cost reduction", jednostka = "%" },
	mana_startowa = { tekst = "starting mana", jednostka = "pkt" },
	pancerz_wroga = { tekst = "enemy Armor", jednostka = "%" },
	szansa_zaklecia = { tekst = "spell chance", jednostka = "pp" },
	stosy_trucizny = { tekst = "poison", jednostka = "stosy" },
	sila_trucizny = { tekst = "poison strength", jednostka = "%" },
	trwanie_podpalenia = { tekst = "burn", jednostka = "tury" },
	-- Karol 21.12 (zadanie: premie ⚙ biżuterii w walce)
	podpalenie_kryt = { tekst = "chance that crits burn", jednostka = "%" },
	leczenie_prog = { tekst = "HP heal threshold (once per fight)", jednostka = "%" },
	leczenie = { tekst = "HP healed once per fight", jednostka = "%" },
}

-- Karol 21.12 (zadanie: premie ⚙ biżuterii w walce): leczenie raz na walkę (Ankh) — kiedy w zdarzeniu (ułamek trwania)
-- rośnie pasek życia i pojawia się zielone „+N”, kolor napisu i blask
Ch.LECZENIE = { zycie = 0.25, kolor = "#5BE37A", wybuch = "leczenie_candy" }

-- wskrzeszenie (v3): ile trwa każda faza sceny (ułamek trwania zdarzenia z dziennika — czas jest z silnika).
-- Wstawanie = klip upadku odegrany WSTECZ od `wstaje` do `stoi` (przy 1,5 s zdarzenia: 0,33 → 1,17 s, czyli 0,84 s —
-- tyle co szybki upadek przy powaleniu), potem 0,15 s przejścia do spoczynku; całe zdarzenie trwa tyle co dotąd.
Ch.WSKRZESZENIE = { swiatlo = 0.0, wstaje = 0.22, stoi = 0.78, zycie = 0.38, napis = 0.3, kolor = "#FFE58A" }

-- moment trafienia w zdarzeniu (część jego trwania) i zwolnienie
Ch.TRAFIENIE = { cios = 0.5, blok = 0.5, unik = 0.5, krytyk = 0.5, umiejetnosc = 0.56 }
Ch.ZWOLNIENIE = {
	krytyk = { przed = 0.28, po = 0.42, tempo = 0.22 }, -- krytyk: scena zwalnia wokół trafienia (jak w v1)
	nokaut = { przed = 0.12, po = 0.55, tempo = 0.4 }, -- cios kończący walkę
	powalenie = { przed = 0.12, po = 0.45, tempo = 0.45 }, -- cios, po którym strona wstaje (wskrzeszenie, v3)
	-- atak z lotem (pocisk, chmura, bańka z klipu): zwolnienie zaczyna się dopiero w chwili dolotu (przegląd 15.11 —
	-- przy 0,28 s „przed” pocisk dolatywał 1,1–1,3 s i wyglądał, jakby stał przed celem); rampa = wejście w zwolnienie
	lot = { przed = 0, rampa = 0.03 },
}

-- kolory obrażeń (fizyczne i magiczne muszą się różnić) — liczby nad postaciami
Ch.KOLOR_OBRAZEN = { fizyczne = "#FFFFFF", magiczne = "#C08CFF" }

-- Scenki (ScenkiWalki) aktorów z WŁASNYM wyglądem umiejętności: Dżungla (UMIEJETNOSCI_AKTORA), Pustynia i Góry (ich klienci
-- kopiują wpis ogólny w Play). Aktor z własnym pociskiem, wybuchem albo aurą, którego tu nie ma, NIE dziedziczy scenki
-- ogólnej (promień słońca nie dostaje ognia Maga) i gra swój dotychczasowy efekt. zWybuchem = własny wybuch / aura gra
-- razem ze scenką. Pola: scenka, wariant, stop, wstrzas, zWybuchem — sam wygląd, bez pól czasu; wlasnyLot = scenka sama rysuje
-- lot chmury (duszki, wąż dymu) zamiast kul z Efekty3D; nazwa i wyglady = jak w UMIEJETNOSCI_AKTORA (dla krain, których wpis
-- powstaje dopiero w Play).
Ch.SCENKI_AKTORA = {
	lesny_troll = { ogluszajace_uderzenie = { scenka = "pien", stop = 0.1 } },
	rechotek = { uderzenie_z_gory = { scenka = "plask", stop = 0.08 } },
	bulgotnik = { bariera = { scenka = "banka" }, chmura_zarodnikow = { scenka = "ogniki", wlasnyLot = true } },
	klodoklap = { miazdzacy_cios = { scenka = "klapa", stop = 0.1 } },
	ropucha_z_chatka = { chmura_zarodnikow = { scenka = "dym", wlasnyLot = true }, uderzenie_z_gory = { scenka = "chatka", stop = 0.1, wstrzas = 0.9 } },
	straznik_topieli = { ogluszajace_uderzenie = { scenka = "topiel", stop = 0.1, wstrzas = 1 } },
	zwijogon = { skupienie = { scenka = "kamuflaz" }, rozszarpanie = { scenka = "jezyk", stop = 0.08 } },
	gebokwiat = { lodowy_pocisk = { scenka = "pylek", stop = 0.05 } },
	kokosowy_silacz = { ciecie = { scenka = "kokosy", stop = 0.08 } },
	pancernik_ruin = { kamienna_skora = { scenka = "ruiny" } },
	waz_stu_lian = { zatruta_strzala = { scenka = "jad", stop = 0.06 }, rozszarpanie = { scenka = "ukaszenie", stop = 0.08 } },
	skarabeusz_kulacz = { miazdzacy_cios = { scenka = "p_glaz", stop = 0.09, wstrzas = 0.8, zWybuchem = true }, kamienna_skora = { scenka = "pokrywy", wstrzas = 0.3, nazwa = "Beetle Shell" } },
	piaskowir = { kula_ognia = { scenka = "p_szklo", stop = 0.07, wstrzas = 0.55, zWybuchem = true }, bariera = { scenka = "p_wir", zWybuchem = true } },
	skorpion_cierniogon = { zatruta_strzala = { scenka = "p_kolec", stop = 0.06, wstrzas = 0.4, zWybuchem = true }, ogluszajace_uderzenie = { scenka = "p_szczypce", stop = 0.09, wstrzas = 0.75, zWybuchem = true } },
	kamienny_sfinks = { uderzenie_z_gory = { scenka = "p_skok", stop = 0.1, wstrzas = 0.95, zWybuchem = true }, skupienie = { scenka = "p_oko", zWybuchem = true } },
	straznik_klepsydry = { miazdzacy_cios = { scenka = "p_trzesienie", stop = 0.1, wstrzas = 1, zWybuchem = true }, kula_ognia = { scenka = "p_slonce", stop = 0.08, wstrzas = 0.6, zWybuchem = true },
		kamienna_skora = { scenka = "klepsydra", wstrzas = 0.35, nazwa = "Sands of Time", wyglady = { kamienna_skora = "zegar_candy" } } },
	baran_dzwonnik = { miazdzacy_cios = { scenka = "g_szarza", stop = 0.09, wstrzas = 0.8, zWybuchem = true }, ogluszajace_uderzenie = { scenka = "g_dzwon", stop = 0.09, wstrzas = 0.8, zWybuchem = true } },
	swistak_skalnik = { rozszarpanie = { scenka = "g_kilof", stop = 0.08, wstrzas = 0.5, zWybuchem = true }, skupienie = { scenka = "g_gwizd", zWybuchem = true } },
	orzel_wichroskrzydly = { lodowy_pocisk = { scenka = "g_piora", stop = 0.06, wstrzas = 0.45, zWybuchem = true }, uscisk_korzeni = { scenka = "g_klatka", stop = 0.06, wstrzas = 0.4, zWybuchem = true } },
	yeti_szronobrody = { lodowy_pocisk = { scenka = "g_oddech", stop = 0.07, wstrzas = 0.6, zWybuchem = true }, miazdzacy_cios = { scenka = "g_sniezka", stop = 0.1, wstrzas = 0.95, zWybuchem = true } },
	kamienny_pasterz = { ogluszajace_uderzenie = { scenka = "g_dzwon_wielki", stop = 0.1, wstrzas = 0.9, zWybuchem = true }, miazdzacy_cios = { scenka = "g_owca", stop = 0.09, wstrzas = 0.75, zWybuchem = true },
		lodowy_pocisk = { scenka = "g_wiatr", stop = 0.06, wstrzas = 0.5, zWybuchem = true } },
}

--[[ WPISY Z PLIKÓW SCENEK (23.12.2026, arkusze D-326): plik Scenka<Nazwa>.luau może mieć tabelę WPISY — klucz aktora (potwór
	albo klasa gracza) → id umiejętności → PEŁNY wpis: pola UMIEJETNOSCI, UMIEJETNOSCI_AKTORA i SCENKI_AKTORA razem. Odtwarzacz
	dopisuje je przy starcie i mają pierwszeństwo przed tabelami wyżej, także przed wpisami, które klienci Pustyni i Gór
	tworzą w Play. Przebudowa umiejętności to więc jeden własny plik i kilka sesji może pracować naraz.
	  pola czasu (POLA_CZASU) jak we wpisie ogólnym; wolno zmienić tylko kamera, stronaKamery i zamach — to sam kadr
	  nazwa i wyglady trzeba przepisać z dotychczasowego wpisu (nic się nie dziedziczy)
	  bron = { <rodzaj broni> = wpis } zastępuje wpis, gdy aktor trzyma tę broń (proca Zwiadowcy: UMIEJETNOSCI_BRONI)
	Test bez Studia pilnuje tych zasad (test_odtwarzacza: test_wpisy_scenek). ]]
Ch.WPISY_SCENEK = {}
function Ch.dopisz(wpisy)
	for aktor, umiejetnosci in wpisy do
		local cel = Ch.WPISY_SCENEK[aktor] or {}
		Ch.WPISY_SCENEK[aktor] = cel
		for um, wpis in umiejetnosci do
			cel[um] = wpis
		end
	end
end

-- wpis z pliku scenki dla aktora, umiejętności i broni w łapie; nil = obowiązują tabele wyżej
function Ch.zeScenki(aktor: string, um: string, rodzajBroni: string?)
	local wpisy = Ch.WPISY_SCENEK[aktor]
	local w = wpisy and wpisy[um]
	if w and w.bron and rodzajBroni and w.bron[rodzajBroni] then
		return w.bron[rodzajBroni]
	end
	return w
end

return Ch
