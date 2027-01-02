-- WYGENEROWANY przez swiat/brama_klodka/dane.py — nie edytować ręcznie (skrót 34f4159069e9).
-- Ustawienia pakietu Brama Leśna z kłódką i kluczem (D-170) + przypadki wzorcowe logiki.
return {
	wersja = 1,
	kontener = "BramaKlodka",
	pakiet = "brama_lesna",
	atrybuty = {
		klucz = "BramaKlucz",
		otwarta = "BramaOtwarta",
		widzial = "BramaKrolWidzial",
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
	przelot = "las",
	poradnik = {
		trwa = "PoradnikTrwa",
		oddany = "KrolOddany",
	},
	klucz = {
		zasieg = 34.0,
		odstep_s = 2.0,
	},
	tryb_proby = {
		atrybut = "ScenkaZawsze",
		atrybut_gracza = "BramaOdNowa",
	},
	krol = {
		miejsce = { -10.5, 0.0, 6.0 },
		patrz = { -2.0, 0.0, 26.0 },
		skala = 1.12,
		zasieg_startu = 11.0,
		widac_z = 160.0,
		rusza_z = 60.0,
		imie = "King Acorn",
		rola = "Forest Gate",
		lot_klucza_s = 0.8,
		wysokosc_lotu = 4.2,
		kotka_s = 2.8,
		pomin_zawsze = true,
		pomin_od_s = 0.6,
		pomin_wys = 0.11,
		pomin_maks_pkt = 64.0,
	},
	modele = {
		kontener = "KluczeBram",
		klucz = "klucz_las",
		klodka = "klodka_las",
		ogniwo = "ogniwo_las",
		skala_klucza = 0.82,
		skala_klodki = 1.45,
		skala_ogniwa = 1.15,
	},
	dzwieki = {
		dymek = {
			id = 106984966606682,
			glosnosc = 0.6,
		},
		rzut = {
			id = 93573204965127,
			poczatek = 43.5027,
			koniec = 44.8285,
			glosnosc = 0.7,
		},
		zlapanie = {
			id = 130378474223829,
			glosnosc = 0.6,
		},
		brzdek = {
			id = 93573204965127,
			poczatek = 21.3673,
			koniec = 22.3,
			glosnosc = 0.45,
			tempo = 1.25,
		},
		skok = {
			id = 93573204965127,
			poczatek = 45.1785,
			koniec = 45.8346,
			glosnosc = 0.6,
		},
		wbicie = {
			id = 93573204965127,
			poczatek = 15.7666,
			koniec = 16.0076,
			glosnosc = 0.9,
			tempo = 0.8,
		},
		przekrecenie = {
			id = 93573204965127,
			poczatek = 15.7666,
			koniec = 16.0076,
			glosnosc = 0.9,
			tempo = 0.55,
		},
		pekniecie = {
			id = 94978851787238,
			glosnosc = 0.7,
		},
		metal = {
			id = 93573204965127,
			poczatek = 2.977,
			koniec = 4.2,
			glosnosc = 0.5,
		},
		lancuchy = {
			id = 93573204965127,
			poczatek = 21.3673,
			koniec = 23.047,
			glosnosc = 0.55,
			tempo = 0.62,
		},
		wrota = {
			id = 93573204965127,
			poczatek = 29.676,
			koniec = 32.8937,
			glosnosc = 0.5,
			tempo = 0.8,
		},
		fanfara = {
			id = 9045751375,
			glosnosc = 0.5,
		},
		znika = {
			id = 93573204965127,
			poczatek = 37.1278,
			koniec = 39.7109,
			glosnosc = 0.6,
		},
		blysk = {
			id = 130378474223829,
			glosnosc = 0.5,
		},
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
		krol_klucz = "TAKE THIS KEY!",
		kot_klucz = "GOT IT!",
		krol_pa = "GOOD LUCK!",
		krol_kotka = "An evil wizard stole my beloved cat! Please, help me.",
		pomin = "SKIP",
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
		znikanie = { 7.6, 8.5 },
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
		kontynuacja = {
			start = 3.7,
			kamera_s = 0.6,
			dymek = { 3.8, 5.2 },
			koniec = 9.0,
			koniec_krotka = 8.5,
		},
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
			nazwa = "klucz: kot złapał klucz przy królu",
			f = "kluczOdKrola",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				odleglosc = 12.0,
				s_od_ostatniej = nil,
			},
			wynik = {
				dac = true,
				powod = "od_krola",
			},
		},
		{
			nazwa = "klucz: profil jeszcze się wczytuje",
			f = "kluczOdKrola",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = false,
				odleglosc = 12.0,
				s_od_ostatniej = nil,
			},
			wynik = {
				dac = false,
				powod = "profil",
			},
		},
		{
			nazwa = "klucz: dokładnie na granicy zasięgu",
			f = "kluczOdKrola",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				odleglosc = 34.0,
				s_od_ostatniej = nil,
			},
			wynik = {
				dac = true,
				powod = "od_krola",
			},
		},
		{
			nazwa = "klucz: tuż za zasięgiem",
			f = "kluczOdKrola",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				odleglosc = 34.1,
				s_od_ostatniej = nil,
			},
			wynik = {
				dac = false,
				powod = "za_daleko",
			},
		},
		{
			nazwa = "klucz: bez postaci",
			f = "kluczOdKrola",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				odleglosc = nil,
				s_od_ostatniej = nil,
			},
			wynik = {
				dac = false,
				powod = "za_daleko",
			},
		},
		{
			nazwa = "klucz: zbyt szybko po poprzedniej prośbie",
			f = "kluczOdKrola",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				odleglosc = 12.0,
				s_od_ostatniej = 1.9,
			},
			wynik = {
				dac = false,
				powod = "zbyt_szybko",
			},
		},
		{
			nazwa = "klucz: po odstępie",
			f = "kluczOdKrola",
			stan = {
				klucz = false,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				odleglosc = 12.0,
				s_od_ostatniej = 2.0,
			},
			wynik = {
				dac = true,
				powod = "od_krola",
			},
		},
		{
			nazwa = "klucz: już ma klucz",
			f = "kluczOdKrola",
			stan = {
				klucz = true,
				otwarta = false,
			},
			ctx = {
				wczytany = true,
				odleglosc = 12.0,
				s_od_ostatniej = nil,
			},
			wynik = {
				dac = false,
				powod = "juz_ma",
			},
		},
		{
			nazwa = "klucz: brama już otwarta",
			f = "kluczOdKrola",
			stan = {
				klucz = true,
				otwarta = true,
			},
			ctx = {
				wczytany = true,
				odleglosc = 12.0,
				s_od_ostatniej = nil,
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
	skrot = "34f4159069e9",
}
