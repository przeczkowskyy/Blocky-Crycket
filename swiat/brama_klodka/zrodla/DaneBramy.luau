-- WYGENEROWANY przez swiat/brama_klodka/dane.py — nie edytować ręcznie (skrót 97dbd5ee8fc7).
-- Ustawienia pakietu Brama Leśna z kłódką i kluczem (D-170) + przypadki wzorcowe logiki.
return {
	wersja = 1,
	kontener = "BramaKlodka",
	pakiet = "brama_lesna",
	atrybuty = {
		klucz = "BramaKlucz",
		otwarta = "BramaOtwarta",
	},
	stan_gracza = {
		kontener = "StanGracza",
		sygnal = "DanePakietu",
		wczytany = "StanGraczaWczytany",
		rasa = "Race",
		czekaj_s = 6.0,
		maks_s = 90.0,
	},
	model = {
		mapa = "MiasteczkoBazar",
		brama = "BramaLesna",
		lewe = "WrotaLewe",
		prawe = "WrotaPrawa",
		skrzydlo = "Wrota",
	},
	teleport = {
		kontener = "MiasteczkoBazarGra",
		folder = "Punkty",
		czesc = "E brama_lesna",
		podpowiedz = "Podpowiedz",
	},
	klucz = {
		opoznienie_s = 5.0,
		awaryjnie_s = 40.0,
		promien_miasteczka = 150.0,
		krok_s = 0.5,
	},
	otwarcie = {
		zasieg = 24.0,
		odstep_s = 3.0,
		przytrzymanie_s = 1.3,
		zasieg_prompta = 10.0,
		klawisz = "E",
	},
	teksty = {
		obiekt = "Forest Gate",
		akcja = "Unlock",
		klucz_tytul = "Forest Gate Key",
		klucz_opis = "You found a key!",
		klucz_podpowiedz = "Hold E at the gate",
		dymek = "OPEN!",
	},
	dymek = {
		obraz = "rbxassetid://105383434661458",
		kolor = "E8452C",
		proporcje = 1.3154,
	},
	scena = {
		dojazd = { 0.0, 1.8 },
		dymek = { 1.8, 3.6 },
		klucz_lot = { 2.3, 3.3 },
		klucz_wsunieciu = { 3.3, 3.7 },
		klucz_obrot = { 3.7, 4.3 },
		pekniecie = 4.5,
		lancuchy = { 4.7, 6.2 },
		wrota = { 6.4, 8.2 },
		najazd = { 6.4, 8.8 },
		trzymanie_do = 9.2,
		powrot = { 9.2, 10.7 },
		koniec = 10.9,
		kat_otwarcia = 88.0,
		kamera = {
			odleglosc = 13.5,
			w_bok = 5.0,
			wysokosc = 2.2,
			fov = 58.0,
			cel_y = 8.0,
		},
		sprzatanie_po_s = 4.0,
	},
	scena_test = {
		atrybut_pauzy = "ScenaPauza",
	},
	przypadki = {
		{
			nazwa = "stary profil bez wpisu",
			f = "zProfilu",
			wpis = nil,
			wynik = {
				klucz = false,
				otwarta = false,
			},
		},
		{
			nazwa = "śmieci: napis",
			f = "zProfilu",
			wpis = "otwarta",
			wynik = {
				klucz = false,
				otwarta = false,
			},
		},
		{
			nazwa = "śmieci: liczba",
			f = "zProfilu",
			wpis = 5,
			wynik = {
				klucz = false,
				otwarta = false,
			},
		},
		{
			nazwa = "pusty wpis",
			f = "zProfilu",
			wpis = {
			},
			wynik = {
				klucz = false,
				otwarta = false,
			},
		},
		{
			nazwa = "klucz bez otwarcia",
			f = "zProfilu",
			wpis = {
				v = 1,
				klucz = true,
				otwarta = false,
			},
			wynik = {
				klucz = true,
				otwarta = false,
			},
		},
		{
			nazwa = "otwarta bez pola klucz",
			f = "zProfilu",
			wpis = {
				v = 1,
				otwarta = true,
			},
			wynik = {
				klucz = true,
				otwarta = true,
			},
		},
		{
			nazwa = "otwarta z kluczem",
			f = "zProfilu",
			wpis = {
				v = 1,
				klucz = true,
				otwarta = true,
			},
			wynik = {
				klucz = true,
				otwarta = true,
			},
		},
		{
			nazwa = "pola nie-logiczne",
			f = "zProfilu",
			wpis = {
				v = 1,
				klucz = 1,
				otwarta = "tak",
			},
			wynik = {
				klucz = false,
				otwarta = false,
			},
		},
		{
			nazwa = "do profilu: nowy",
			f = "doProfilu",
			stan = {
				klucz = false,
				otwarta = false,
			},
			wynik = {
				v = 1,
				klucz = false,
				otwarta = false,
			},
		},
		{
			nazwa = "do profilu: z kluczem",
			f = "doProfilu",
			stan = {
				klucz = true,
				otwarta = false,
			},
			wynik = {
				v = 1,
				klucz = true,
				otwarta = false,
			},
		},
		{
			nazwa = "do profilu: otwarta",
			f = "doProfilu",
			stan = {
				klucz = true,
				otwarta = true,
			},
			wynik = {
				v = 1,
				klucz = true,
				otwarta = true,
			},
		},
		{
			nazwa = "klucz: rasa wybrana, w miasteczku, po opóźnieniu",
			f = "kluczPoWejsciu",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				w_miasteczku = true,
				ma_rase = true,
				s_w_miasteczku = 10.0,
				s_od_wejscia = 12.0,
			},
			wynik = {
				dac = true,
				powod = "wybrana_rasa",
			},
		},
		{
			nazwa = "klucz: za wcześnie po wejściu do miasteczka",
			f = "kluczPoWejsciu",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				w_miasteczku = true,
				ma_rase = true,
				s_w_miasteczku = 4.9,
				s_od_wejscia = 12.0,
			},
			wynik = {
				dac = false,
				powod = "czeka",
			},
		},
		{
			nazwa = "klucz: dokładnie po opóźnieniu",
			f = "kluczPoWejsciu",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				w_miasteczku = true,
				ma_rase = true,
				s_w_miasteczku = 5.0,
				s_od_wejscia = 12.0,
			},
			wynik = {
				dac = true,
				powod = "wybrana_rasa",
			},
		},
		{
			nazwa = "klucz: profil jeszcze się wczytuje",
			f = "kluczPoWejsciu",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = false,
				w_miasteczku = true,
				ma_rase = true,
				s_w_miasteczku = 10.0,
				s_od_wejscia = 12.0,
			},
			wynik = {
				dac = false,
				powod = "profil",
			},
		},
		{
			nazwa = "klucz: poza miasteczkiem",
			f = "kluczPoWejsciu",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				w_miasteczku = false,
				ma_rase = true,
				s_w_miasteczku = 10.0,
				s_od_wejscia = 12.0,
			},
			wynik = {
				dac = false,
				powod = "poza_miasteczkiem",
			},
		},
		{
			nazwa = "klucz: bez rasy, jeszcze nie awaryjnie",
			f = "kluczPoWejsciu",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				w_miasteczku = true,
				ma_rase = false,
				s_w_miasteczku = 10.0,
				s_od_wejscia = 39.0,
			},
			wynik = {
				dac = false,
				powod = "czeka_na_rase",
			},
		},
		{
			nazwa = "klucz: bez rasy, po czasie awaryjnym",
			f = "kluczPoWejsciu",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				w_miasteczku = true,
				ma_rase = false,
				s_w_miasteczku = 10.0,
				s_od_wejscia = 40.0,
			},
			wynik = {
				dac = true,
				powod = "po_czasie",
			},
		},
		{
			nazwa = "klucz: bez rasy, po czasie, ale poza miasteczkiem",
			f = "kluczPoWejsciu",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				w_miasteczku = false,
				ma_rase = false,
				s_w_miasteczku = 10.0,
				s_od_wejscia = 45.0,
			},
			wynik = {
				dac = false,
				powod = "poza_miasteczkiem",
			},
		},
		{
			nazwa = "klucz: już ma klucz",
			f = "kluczPoWejsciu",
			stan = {
				klucz = true,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				w_miasteczku = true,
				ma_rase = true,
				s_w_miasteczku = 10.0,
				s_od_wejscia = 12.0,
			},
			wynik = {
				dac = false,
				powod = "juz_ma",
			},
		},
		{
			nazwa = "klucz: brama już otwarta",
			f = "kluczPoWejsciu",
			stan = {
				klucz = true,
				otwarta = true,
			},
			ctx = {
				wczytany = true,
				w_miasteczku = true,
				ma_rase = true,
				s_w_miasteczku = 10.0,
				s_od_wejscia = 12.0,
			},
			wynik = {
				dac = false,
				powod = "juz_ma",
			},
		},
		{
			nazwa = "otwarcie: z kluczem, blisko, pierwsza próba",
			f = "otworz",
			stan = {
				klucz = true,
				otwarta = false,
			},
			ctx = {
				odleglosc = 6.0,
				s_od_ostatniej = nil,
			},
			wynik = {
				ok = true,
				powod = "ok",
			},
		},
		{
			nazwa = "otwarcie: dokładnie na granicy zasięgu",
			f = "otworz",
			stan = {
				klucz = true,
				otwarta = false,
			},
			ctx = {
				odleglosc = 24.0,
				s_od_ostatniej = nil,
			},
			wynik = {
				ok = true,
				powod = "ok",
			},
		},
		{
			nazwa = "otwarcie: tuż za zasięgiem",
			f = "otworz",
			stan = {
				klucz = true,
				otwarta = false,
			},
			ctx = {
				odleglosc = 24.1,
				s_od_ostatniej = nil,
			},
			wynik = {
				ok = false,
				powod = "za_daleko",
			},
		},
		{
			nazwa = "otwarcie: bez postaci",
			f = "otworz",
			stan = {
				klucz = true,
				otwarta = false,
			},
			ctx = {
				odleglosc = nil,
				s_od_ostatniej = nil,
			},
			wynik = {
				ok = false,
				powod = "za_daleko",
			},
		},
		{
			nazwa = "otwarcie: zbyt szybko po poprzedniej próbie",
			f = "otworz",
			stan = {
				klucz = true,
				otwarta = false,
			},
			ctx = {
				odleglosc = 5.0,
				s_od_ostatniej = 2.9,
			},
			wynik = {
				ok = false,
				powod = "zbyt_szybko",
			},
		},
		{
			nazwa = "otwarcie: po odstępie",
			f = "otworz",
			stan = {
				klucz = true,
				otwarta = false,
			},
			ctx = {
				odleglosc = 5.0,
				s_od_ostatniej = 3.0,
			},
			wynik = {
				ok = true,
				powod = "ok",
			},
		},
		{
			nazwa = "otwarcie: bez klucza",
			f = "otworz",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				odleglosc = 5.0,
				s_od_ostatniej = nil,
			},
			wynik = {
				ok = false,
				powod = "brak_klucza",
			},
		},
		{
			nazwa = "otwarcie: już otwarta",
			f = "otworz",
			stan = {
				klucz = true,
				otwarta = true,
			},
			ctx = {
				odleglosc = 5.0,
				s_od_ostatniej = nil,
			},
			wynik = {
				ok = false,
				powod = "juz_otwarta",
			},
		},
		{
			nazwa = "po kluczu",
			f = "poKluczu",
			stan = {
				klucz = false,
				otwarta = false,
			},
			wynik = {
				klucz = true,
				otwarta = false,
			},
		},
		{
			nazwa = "po otwarciu",
			f = "poOtwarciu",
			stan = {
				klucz = true,
				otwarta = false,
			},
			wynik = {
				klucz = true,
				otwarta = true,
			},
		},
		{
			nazwa = "obieg zapisu: klucz i otwarcie wracają z profilu",
			f = "zProfilu",
			wpis = {
				v = 1,
				klucz = true,
				otwarta = true,
			},
			wynik = {
				klucz = true,
				otwarta = true,
			},
		},
	},
	skrot = "97dbd5ee8fc7",
}
