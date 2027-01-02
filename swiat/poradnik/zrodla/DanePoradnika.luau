-- WYGENEROWANY przez swiat/poradnik/dane.py — nie edytować ręcznie (skrót 6331ce9c4192).
-- Ustawienia poradnika v3 (film i prowadzenie za rękę, Karol 2.01.2027) + przypadki wzorcowe logiki.
return {
	wersja = 4,
	kontener = "Poradnik",
	prefiks = "[Poradnik] ",
	pakiet = "poradnik",
	kroki = { "krol", "slime", "kowal", "slime2", "jajko", "zagroda", "drzewko", "koniec", "gotowe" },
	numery = {
		krol = 1,
		slime = 1,
		kowal = 2,
		slime2 = 3,
		jajko = 4,
		zagroda = 4,
		drzewko = 5,
	},
	widoczne = 5,
	dawne = {
		ulepszenie = "slime2",
		mag = "jajko",
		bizuteria = "jajko",
		karczmarz = "koniec",
		mistrz = "koniec",
	},
	przejscia = {
		krol = {
			brama_otwarta = "slime",
		},
		slime = {
			wygrana = "kowal",
		},
		kowal = {
			wykucie = "slime2",
		},
		slime2 = {
			wygrana = "jajko",
		},
		jajko = {
			wyklucie = "zagroda",
		},
		zagroda = {
			plansza = "drzewko",
		},
		drzewko = {
			drzewko = "koniec",
		},
		koniec = {
			pozegnanie = "gotowe",
		},
	},
	etapy = {
		krol = {
			cel = nil,
			koniec = {
				rodzaj = "atrybut_gracza",
				atrybut = "BramaOtwarta",
				zdarzenie = "brama_otwarta",
			},
		},
		slime = {
			cel = nil,
			koniec = {
				rodzaj = "walka",
				zdarzenie = "wygrana",
			},
			po = "skladniki",
		},
		kowal = {
			cel = "kowal",
			wydatek = {
				zrodlo = "Kuznia",
				cel = "wykucie",
			},
			przygotuj = "skladniki",
			koniec = {
				rodzaj = "atrybut_kontenera",
				kontener = "Kuznia",
				atrybut = "OstatnieWykucie",
				zdarzenie = "wykucie",
			},
			potem = "pierwsza_bron",
		},
		slime2 = {
			cel = nil,
			koniec = {
				rodzaj = "walka",
				zdarzenie = "wygrana",
			},
		},
		jajko = {
			cel = "jajko",
			wydatek = {
				zrodlo = "PetyProba",
				cel = "jajko_lesne",
			},
			koniec = {
				rodzaj = "atrybut_gracza_rosnie",
				atrybut = "PetyLiczba",
				zdarzenie = "wyklucie",
			},
		},
		zagroda = {
			cel = "jajko",
			swiat = false,
			pokaz = true,
			koniec = {
				rodzaj = "klient",
				zdarzenie = "plansza",
			},
			potem = "zaloz_peta",
		},
		drzewko = {
			cel = "jajko",
			swiat = false,
			dar = "gemy_wezla",
			koniec = {
				rodzaj = "atrybut_gracza_wezly",
				atrybut = "SkillTree",
				wezly = { "Player_Slot1", "klasa" },
				zdarzenie = "drzewko",
			},
			rada = "drzewko",
		},
		koniec = {
			cel = "jajko",
			swiat = false,
			koniec = {
				rodzaj = "klient",
				zdarzenie = "pozegnanie",
			},
		},
	},
	skok = {
		kroki = { "krol" },
		min_odl = 9.0,
		krol_min = 25.0,
		krol_obrot = false,
		krol_od_bramy = 45.0,
		krol_przed = 16.0,
		ciemno_s = 0.22,
		jasno_s = 0.4,
		czekaj_s = 5.0,
		strumien_s = 3.0,
		zapas_y = 0.1,
		pierscienie = { 2.5, 5.0, 7.5 },
		auto_s = 2.5,
		auto_odl = 7.5,
	},
	bieg = {
		predkosc = 25.0,
		min_odl = 10.0,
		osie = {
			{ -9.0, 55.0 },
			{ 82.0, 90.0 },
		},
		punkt_przed = 7.0,
		odswiez_s = 0.12,
		krol_przed = 7.5,
		krol_bok = 2.6,
		krol_maks = 36.0,
		krok_st = 9.6,
		slime_odl = 6.5,
		cel_odl = 3.0,
		rusza_st = 3.0,
		rusza_s = 1.1,
		krol_mija = 3.6,
		przelicz_s = 0.4,
		przelicz_st = 3.0,
		slime_krol = { 5.0, 6.0 },
		kamera = {
			tyl = 13.5,
			gora = 6.4,
			bok = 1.5,
			przed = 9.0,
			pole = 76.0,
			wejscie_s = 0.6,
			wyjscie_s = 0.6,
			przod = 16.0,
			obrot = 4.6,
			skos = {
				slime = 34.0,
				slime2 = 34.0,
				jajko = 24.0,
			},
		},
		utknal_s = 0.9,
		maks_s = 14.0,
		wroc_odl = 45.0,
		wroc_s = 5.0,
	},
	pilnowane_ekrany = { "AutoWalka" },
	przelot = {
		krok = "koniec",
		kadr_s = 2.1,
		odl = 19.0,
		gora = 7.0,
		patrz_gora = 5.5,
		patrz_w_glab = 4.0,
		pole = 62.0,
		ciemno_s = 0.3,
		jasno_s = 0.35,
		kadry = {
			{
				nazwa = "BLACKSMITH",
				napis = "Come back to forge and upgrade items!",
				stoisko = { 1045.106, 0.3, -725.355 },
				kier = { -0.0523, 0.0, 0.9986 },
			},
			{
				nazwa = "WIZARD",
				napis = "Enchants weapons and opens jewelry!",
				stoisko = { 1022.303, 0.5, -731.052 },
				kier = { -0.1045, 0.0, 0.9945 },
			},
			{
				nazwa = "PORTAL",
				napis = "Beat a boss to open the next land!",
				stoisko = { 994.0, 0.5, -727.5 },
				kier = { 0.0, 0.0, 1.0 },
			},
			{
				nazwa = "GAME MASTER",
				napis = "Roll the dice and win prizes!",
				oko_od = { -7.1, 6.7, 8.9 },
				patrz_od = { -1.5, 2.7, -7.6 },
				stoisko = { 968.125, 0.5, -730.423 },
				kier = { 0.0698, 0.0, 0.9976 },
			},
			{
				nazwa = "INNKEEPER",
				napis = "Take quests and claim rewards!",
				stoisko = { 957.483, 0.5, -732.085 },
				kier = { 0.0698, 0.0, 0.9976 },
			},
		},
	},
	atrybuty = {
		konto = "OdNowaDlaGracza",
		stare_konto = "TylkoDlaGracza",
		od_nowa = "PoradnikOdNowa",
		w_probie = "PoradnikWProbie",
		trwa = "PoradnikTrwa",
		krok = "PoradnikKrok",
		brama_od_nowa = "BramaOdNowa",
		zgodnosc = "ZgodnoscLogiki",
		gotowy = "SerwerPoradnikaGotowy",
		klient = "KlientPoradnikaGotowy",
	},
	stan_gracza = {
		kontener = "StanGracza",
		dane = "DanePakietu",
		sterowanie = "SterowanieSerwera",
		wczytany = "StanGraczaWczytany",
		proba_do = "ZapisProbaDo",
		czekaj_s = 6.0,
		maks_s = 90.0,
		zrodlo_daru = "Poradnik",
		zloto = "Gold",
	},
	brama = {
		kontener = "BramaKlodka",
		klucz = "BramaKlucz",
		otwarta = "BramaOtwarta",
		gotowa = "BramaGotowa",
		krol = "BramaKrol",
		kino = "BramaKino",
		punkt = "MiasteczkoBazarGra/Punkty/E brama_lesna",
		oddany = "KrolOddany",
	},
	walka = {
		kontener = "LasPasGra",
		sygnal = "WynikWalki",
		stan = "Stan",
		gatunek = "lesny_slime",
		wygrana = "wygrana",
		ekran = "TestWalki2Cutscenka",
		pozycja = "Pozycja",
		poziom = "Poziom",
		atr_gatunku = "Gatunek",
		straznik = "Straznik",
		widoki = "Widoki",
		pokonany = "Pokonany_",
		pokonany_zapas_s = 8.0,
		przeskok_st = 25.0,
	},
	kuznia = {
		kontener = "Kuznia",
		sygnal = "Poradnik",
		skladnik = "kula_slime",
		ile_skladnika = 6,
		kraina = "las",
		ikona = "KuzniaSklKulaSlime",
		dolozenie_po_s = 1.5,
	},
	weteran = {
		poziom_maks = 1,
		wygrane_maks = 0,
		atrybut_poziomu = "Level",
	},
	drzewko = {
		dane = "SkillTreeData",
		koszt = "TUTORIAL_COST",
		wezel_startowy = "Player_Slot1",
		klasowe = "FIRST_CLASS_SKILL",
		sterowanie = "SkillTreeSerwer",
		start = "start_umiejetnosci",
	},
	rybki = {
		na_start = {
			kowal = 100,
			jajko = 300,
		},
		po_kroku = "krol",
	},
	po_poradniku = {
		polecenie = "po_poradniku",
		flaga = "od_zera",
		sklep = "sklep_robux",
		kupione = "r",
		dawne = { "g", "s", "v" },
	},
	samo = {
		limit_s = 330,
		limity = {
			slime = 450,
			slime2 = 450,
		},
		zapis_s = 30,
		czekaj_s = 60,
		atrybut = "PoradnikSamo",
		akcje = {
			kowal = "bron",
			jajko = "jajko",
		},
		kuznia = "bron",
	},
	pety = {
		kontener = "PetyProba",
		sygnal = "SterowanieSerwera",
		kup = "kup",
		wybierz = "wybierz",
	},
	cele = {
		kowal = {
			sciezka = "KowalProba/Kuznia/E",
			znacznik = "kuznia",
			krol_bok = 6.0,
			krol_przod = 4.5,
			stoisko = { 1045.106, 0.3, -725.355 },
			kier = { -0.0523, 0.0, 0.9986 },
		},
		jajko = {
			sciezka = "JajkoKorowePodglad/Jajko korowe",
			od = "MiasteczkoBazarGra/Punkty/E brama_lesna",
			krol_odl = 0.0,
			krol_bok = 7.0,
			skok_odl = 2.5,
			strona_odl = 12.0,
		},
	},
	krol = {
		skala = 1.12,
		mowi_z = 30.0,
		wita_z = 16.0,
		widac_z = 400.0,
	},
	odmowa = {
		atrybut = "PoradnikOdmowa",
		kolor = "E2453C",
		s = 2.6,
		dol = 22,
	},
	pokaz = {
		okno = "OknoPetow",
		z = "Panel/Backpack/List/Pet01",
		["do"] = "Panel/EquippedStrip/Slot%d",
		pet = "PetAktywny",
		pet2 = "PetAktywny2",
		napis = "DRAG A PET HERE",
		kursor = "rbxassetid://114179480941916",
		grot = { 0.19, 0.105 },
		kursor_px = 76,
		petla_s = 2.6,
		razy = 2,
		po_zalozeniu_s = 1.2,
		maks_s = 45.0,
	},
	krol_portalu = {
		kontener = "TeleportChmury",
		dane = "Dane",
		bok = 6.5,
		przod = 2.0,
		widac_z = 260.0,
		mowi_z = 45.0,
		wita_z = 14.0,
		pozegnanie_s = 3.6,
		teksty = {
			czeka = "Put the Forest Gem here!",
			gotowe = "The portal is open. Well done, hero!",
		},
	},
	teksty = {
		cel = {
			krol = "Talk to the King",
			krol_klucz = "Unlock the Forest Gate",
			slime = "Defeat a Forest Slime",
			kowal = "Forge your first weapon",
			slime2 = "Try your new weapon!",
			jajko = "Hatch your first egg",
			zagroda = "Equip your pet",
			drzewko = "Unlock your first skill",
			koniec = "Say goodbye to the King",
		},
		znak = "!",
		znak_bez = { "krol" },
		znak_obrys = { "slime", "slime2" },
		krok = "STEP %d/%d",
		krol_mowi = {
			slime = "There's a slime. Press FIGHT!",
			kowal = "Forge your first weapon here!",
			slime2 = "Hit it again. Feel the difference!",
			jajko = "Hatch this egg. A friend for the road!",
			zagroda = "Let me show you how to equip a pet!",
			drzewko = "Here are Diamonds. Unlock a skill slot, then a skill!",
			koniec = "You're ready, hero. Please, save my cat!",
		},
		krol_prowadzi = {
			slime = "Follow me, into the Forest!",
			kowal = "To the Blacksmith. Follow me!",
			slime2 = "Back to the Forest. Try it out!",
			jajko = "Now come and see this egg!",
		},
		nagroda_tytul = "+%d SLIME GOO",
		nagroda_opis = "Take it to the Blacksmith!",
		rybki_tytul = "+%d FISH",
		rybki_opis = "A gift from the King for your first items!",
		odmowa = {
			wydatek = "Finish the tutorial first!",
			sprzedaz = "You can sell after the tutorial!",
		},
		rady = {
			drzewko = {
				tytul = "SKILL UNLOCKED!",
				tekst = "It is in your skill slot. Level up for more Diamonds!",
			},
			pierwsza_bron = {
				tytul = "WEAPON EQUIPPED!",
				tekst = "Your first weapon. Now you hit harder!",
			},
		},
		zamknij = "CLOSE",
		koniec = "TUTORIAL COMPLETE!",
		koniec_opis = "Now earn your own fish!",
	},
	okna = {
		lista = { "OknoKuzni", "OknoEnchantera", "OknoPetow", "SkillTree", "OknoQuestow", "MistrzGier3D" },
		holder = "Holder",
		zamknij = { "CloseButton", "LeaveButton" },
		hud = "HUD",
		warstwa_karty = "Scena",
		guzik_karty = "Ok",
		licznik_kuzni = "^(%d+) / %d+",
		minimum_kuzni = 4,
		rodzaj_kuzni = "FORGING: ",
		rodzaj_broni = "WEAPON",
		wskazowki = {
			kowal = {
				{
					okno = "OknoKuzni",
					strona = "StronaUlepszania",
					szukaj = {
						tekst = "FORGE",
						nie_w = "Strony",
					},
					napis = "OPEN FORGE",
				},
				{
					okno = "OknoKuzni",
					strona = "StronaKuzni",
					warunek = "rodzaj_nie_bron",
					szukaj = {
						tekst = "WEAPONS",
					},
					napis = "PICK WEAPONS",
				},
				{
					okno = "OknoKuzni",
					strona = "StronaKuzni",
					warunek = "licznik_kuzni",
					szukaj = {
						sciezka = "Lup/kula_slime",
					},
					napis = "TAP SLIME GOO",
				},
				{
					okno = "OknoKuzni",
					strona = "StronaKuzni",
					szukaj = {
						nazwa = "Forge",
					},
					napis = "PRESS FORGE!",
					dymek = "lewo",
				},
			},
			zagroda = {
				{
					okno = "",
					szukaj = {
						hud = "Pets",
					},
					napis = "OPEN PETS",
				},
			},
			drzewko = {
				{
					okno = "SkillTree",
					warunek = "wezel_nie_kupiony",
					wezel = "Player_Slot1",
					szukaj = {
						wezel = "Player_Slot1",
						dziecko = "Hit",
					},
					napis = "HOLD TO UNLOCK A SLOT",
				},
				{
					okno = "SkillTree",
					warunek = "wezel_nie_kupiony",
					wezel = "klasa",
					szukaj = {
						wezel = "klasa",
						dziecko = "Hit",
					},
					napis = "HOLD TO UNLOCK A SKILL",
				},
				{
					okno = "SkillTree",
					szukaj = {
						nazwa = "TabClass",
					},
					napis = "OPEN YOUR CLASS",
				},
				{
					okno = "",
					szukaj = {
						hud = "Skills",
					},
					napis = "OPEN SKILLS",
				},
			},
		},
	},
	ui = {
		czcionka = "rbxasset://fonts/families/LuckiestGuy.json",
		czcionka_tresci = "rbxasset://fonts/families/FredokaOne.json",
		kolejnosc = 60,
		tusz = "140E12",
		granat = "1A2C58",
		zolty = "FFD640",
		zielony = "3AA848",
		bialy = "FFFFFF",
		pasek_y = 10,
		pasek_wys = 54,
		pasek_tekst = 26,
		pasek_maks = 620,
		telefon_wys = 500,
		telefon_skala = 0.78,
		pasy = 0.085,
		pasy_s = 0.4,
		strzalka_px = 74,
		strzalka_ruch = 12,
		brzeg_px = 70,
		znacznik_nad = 6.5,
		znacznik_ruch = 0.9,
		napis_wys = 40,
		znacznik_zasieg = 5000,
		znak_px = 78,
		znak_obrys_px = 4,
		znak_tetno = 1.2,
		obrys_okres_s = 0.9,
		obrys_wypelnienie = 0.45,
		obrys_linia = 0.3,
		obrys_swiatlo = 3,
		obrys_swiatlo_zasieg = 14,
	},
	czasy = {
		odswiez_s = 0.2,
		nagroda_s = 3.2,
		rada_s = 4.0,
		pozegnanie_s = 4.2,
		odstep_zdarzen_s = 0.5,
		petla_serwera_s = 1.0,
	},
	przypadki = {
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = false,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { true, "ok" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = true,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = false,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { true, "ok" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					proba_do = 1500,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = false,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { false, "proba_gry" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					proba_do = 900,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = false,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { true, "ok" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					proba_do = 1500,
					teraz = 1000,
					w_probie = true,
					koniec = false,
					pominiety = false,
					od_nowa = false,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { true, "ok" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = true,
					pominiety = false,
					od_nowa = false,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { false, "ukonczony" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = true,
					od_nowa = false,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { false, "pominiety" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = false,
					nowy = true,
					poziom = 2,
					wygrane = 0,
				},
			},
			w = { false, "weteran" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = false,
					nowy = true,
					poziom = 1,
					wygrane = 1,
				},
			},
			w = { false, "weteran" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = false,
					nowy = false,
					poziom = 7,
					wygrane = 0,
				},
			},
			w = { true, "ok" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = false,
					nowy = false,
					poziom = 1,
					wygrane = 3,
				},
			},
			w = { true, "ok" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = false,
					nowy = true,
					poziom = "5",
					wygrane = 0,
				},
			},
			w = { true, "ok" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = false,
					nowy = true,
				},
			},
			w = { true, "ok" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = false,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = true,
					pominiety = false,
					od_nowa = true,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { false, "ukonczony" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = true,
					user_id = 42,
					teraz = 1000,
					w_probie = false,
					koniec = true,
					pominiety = false,
					od_nowa = true,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { false, "ukonczony" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = true,
					user_id = 42,
					dla = 42,
					teraz = 1000,
					w_probie = false,
					koniec = true,
					pominiety = false,
					od_nowa = true,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { true, "od_nowa" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = true,
					user_id = 42,
					dla = 42,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = true,
					nowy = true,
					poziom = 9,
					wygrane = 0,
				},
			},
			w = { true, "od_nowa" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = true,
					user_id = 42,
					dla = 7,
					teraz = 1000,
					w_probie = false,
					koniec = true,
					pominiety = false,
					od_nowa = true,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { false, "ukonczony" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = true,
					user_id = 42,
					dla = 42,
					proba_do = 1500,
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = false,
					od_nowa = true,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { false, "proba_gry" },
		},
		{
			f = "czyUruchomic",
			a = {
				{
					studio = true,
					user_id = 42,
					dla = "42",
					teraz = 1000,
					w_probie = false,
					koniec = false,
					pominiety = true,
					od_nowa = true,
					nowy = true,
					poziom = 1,
					wygrane = 0,
				},
			},
			w = { false, "pominiety" },
		},
		{
			f = "czyUruchomic",
			a = { "x" },
			w = { false, "zle_dane" },
		},
		{
			f = "zProfilu",
			a = {
				nil,
			},
			w = {
				krok = "krol",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
				},
			},
			w = {
				krok = "krol",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = "kowal",
				},
			},
			w = {
				krok = "kowal",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = "nie_ma",
				},
			},
			w = {
				krok = "krol",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = 5,
				},
			},
			w = {
				krok = "krol",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = "mag",
					koniec = true,
				},
			},
			w = {
				krok = "gotowe",
				koniec = true,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = { "x" },
			w = {
				krok = "krol",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = "gotowe",
				},
			},
			w = {
				krok = "gotowe",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = "jajko",
					pominiety = true,
				},
			},
			w = {
				krok = "gotowe",
				koniec = true,
				pominiety = true,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = "slime",
					dary = {
						skladniki = true,
						x = 1,
					},
				},
			},
			w = {
				krok = "slime",
				koniec = false,
				pominiety = false,
				dary = {
					skladniki = true,
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = "slime2",
					dary = "x",
				},
			},
			w = {
				krok = "slime2",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					koniec = true,
					dary = {
						gemy = true,
					},
				},
			},
			w = {
				krok = "gotowe",
				koniec = true,
				pominiety = false,
				dary = {
					gemy = true,
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					v = 3,
					krok = "ulepszenie",
					sek = 200,
					dary = {
						rybki = true,
					},
				},
			},
			w = {
				krok = "slime2",
				koniec = false,
				pominiety = false,
				dary = {
					rybki = true,
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					v = 3,
					krok = "mag",
					sek = 12,
				},
			},
			w = {
				krok = "jajko",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					v = 3,
					krok = "bizuteria",
				},
			},
			w = {
				krok = "jajko",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					v = 3,
					krok = "karczmarz",
					dary = {
						gemy = true,
					},
				},
			},
			w = {
				krok = "koniec",
				koniec = false,
				pominiety = false,
				dary = {
					gemy = true,
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					v = 3,
					krok = "mistrz",
				},
			},
			w = {
				krok = "koniec",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = "kowal",
					sek = 125.7,
					samo = {
						krol = true,
						slime = 1,
					},
				},
			},
			w = {
				krok = "kowal",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 125,
				samo = {
					krol = true,
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = "kowal",
					sek = -4,
				},
			},
			w = {
				krok = "kowal",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = "kowal",
					sek = "9",
					samo = "x",
				},
			},
			w = {
				krok = "kowal",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "zProfilu",
			a = {
				{
					krok = "jajko",
					koniec = true,
					sek = 40,
					samo = {
						kowal = true,
					},
				},
			},
			w = {
				krok = "gotowe",
				koniec = true,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
					kowal = true,
				},
			},
		},
		{
			f = "doProfilu",
			a = {
				{
					krok = "jajko",
					koniec = false,
				},
			},
			w = {
				v = 4,
				krok = "jajko",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "doProfilu",
			a = {
				{
					krok = "gotowe",
					koniec = true,
				},
			},
			w = {
				v = 4,
				krok = "gotowe",
				koniec = true,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "doProfilu",
			a = {
				{
					krok = "kowal",
					koniec = false,
					dary = {
						skladniki = true,
						x = false,
					},
				},
			},
			w = {
				v = 4,
				krok = "kowal",
				koniec = false,
				pominiety = false,
				dary = {
					skladniki = true,
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "doProfilu",
			a = {
				{
					krok = "gotowe",
					koniec = true,
					pominiety = true,
					dary = {
					},
				},
			},
			w = {
				v = 4,
				krok = "gotowe",
				koniec = true,
				pominiety = true,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "doProfilu",
			a = {
				{
					krok = "kowal",
					koniec = false,
					sek = 61.9,
					samo = {
						slime = true,
						x = false,
					},
				},
			},
			w = {
				v = 4,
				krok = "kowal",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 61,
				samo = {
					slime = true,
				},
			},
		},
		{
			f = "doProfilu",
			a = {
				{
					krok = "slime2",
					koniec = false,
					sek = -1,
				},
			},
			w = {
				v = 4,
				krok = "slime2",
				koniec = false,
				pominiety = false,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "pomin",
			a = {
				{
					krok = "slime2",
					koniec = false,
					pominiety = false,
					dary = {
						skladniki = true,
					},
				},
			},
			w = {
				krok = "gotowe",
				koniec = true,
				pominiety = true,
				dary = {
					skladniki = true,
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "pomin",
			a = {
				{
					krok = "gotowe",
					koniec = true,
					pominiety = false,
					dary = {
					},
				},
			},
			w = {
				krok = "gotowe",
				koniec = true,
				pominiety = false,
				dary = {
				},
			},
		},
		{
			f = "pomin",
			a = {
				{
					krok = "krol",
					koniec = false,
				},
			},
			w = {
				krok = "gotowe",
				koniec = true,
				pominiety = true,
				dary = {
				},
				sek = 0,
				samo = {
				},
			},
		},
		{
			f = "pomin",
			a = {
				{
					krok = "jajko",
					koniec = false,
					dary = {
					},
					sek = 70,
					samo = {
						kowal = true,
					},
				},
			},
			w = {
				krok = "gotowe",
				koniec = true,
				pominiety = true,
				dary = {
				},
				sek = 0,
				samo = {
					kowal = true,
				},
			},
		},
		{
			f = "limitKroku",
			a = { "krol" },
			w = 330,
		},
		{
			f = "limitKroku",
			a = { "slime" },
			w = 450,
		},
		{
			f = "limitKroku",
			a = { "kowal" },
			w = 330,
		},
		{
			f = "limitKroku",
			a = { "slime2" },
			w = 450,
		},
		{
			f = "limitKroku",
			a = { "jajko" },
			w = 330,
		},
		{
			f = "limitKroku",
			a = { "zagroda" },
			w = 330,
		},
		{
			f = "limitKroku",
			a = { "drzewko" },
			w = 330,
		},
		{
			f = "limitKroku",
			a = { "koniec" },
			w = 330,
		},
		{
			f = "limitKroku",
			a = { "gotowe" },
			w = 0,
		},
		{
			f = "limitKroku",
			a = { "nie_ma" },
			w = 0,
		},
		{
			f = "limitKroku",
			a = {
				nil,
			},
			w = 0,
		},
		{
			f = "limitKroku",
			a = { 5 },
			w = 0,
		},
		{
			f = "czySamo",
			a = { "kowal", 0 },
			w = false,
		},
		{
			f = "czySamo",
			a = { "kowal", 329 },
			w = false,
		},
		{
			f = "czySamo",
			a = { "kowal", 330 },
			w = true,
		},
		{
			f = "czySamo",
			a = { "kowal", 830 },
			w = true,
		},
		{
			f = "czySamo",
			a = { "slime", 330 },
			w = false,
		},
		{
			f = "czySamo",
			a = { "slime", 450 },
			w = true,
		},
		{
			f = "czySamo",
			a = { "slime2", 330 },
			w = false,
		},
		{
			f = "czySamo",
			a = { "slime2", 450 },
			w = true,
		},
		{
			f = "czySamo",
			a = { "gotowe", 99999 },
			w = false,
		},
		{
			f = "czySamo",
			a = { "nie_ma", 99999 },
			w = false,
		},
		{
			f = "czySamo",
			a = {
				"kowal",
				nil,
			},
			w = false,
		},
		{
			f = "czySamo",
			a = { "kowal", "999" },
			w = false,
		},
		{
			f = "czySamo",
			a = { "koniec", 330 },
			w = true,
		},
		{
			f = "nastepny",
			a = { "krol", "brama_otwarta" },
			w = "slime",
		},
		{
			f = "nastepny",
			a = { "krol", "wygrana" },
			w = "krol",
		},
		{
			f = "nastepny",
			a = { "slime", "wygrana" },
			w = "kowal",
		},
		{
			f = "nastepny",
			a = { "kowal", "wykucie" },
			w = "slime2",
		},
		{
			f = "nastepny",
			a = { "kowal", "zaklecie" },
			w = "kowal",
		},
		{
			f = "nastepny",
			a = { "kowal", "wygrana" },
			w = "kowal",
		},
		{
			f = "nastepny",
			a = { "slime2", "wygrana" },
			w = "jajko",
		},
		{
			f = "nastepny",
			a = { "slime2", "wykucie" },
			w = "slime2",
		},
		{
			f = "nastepny",
			a = { "jajko", "wyklucie" },
			w = "zagroda",
		},
		{
			f = "nastepny",
			a = { "jajko", "wygrana" },
			w = "jajko",
		},
		{
			f = "nastepny",
			a = { "zagroda", "plansza" },
			w = "drzewko",
		},
		{
			f = "nastepny",
			a = { "drzewko", "drzewko" },
			w = "koniec",
		},
		{
			f = "nastepny",
			a = { "drzewko", "plansza" },
			w = "drzewko",
		},
		{
			f = "nastepny",
			a = { "koniec", "pozegnanie" },
			w = "gotowe",
		},
		{
			f = "nastepny",
			a = { "gotowe", "pozegnanie" },
			w = "gotowe",
		},
		{
			f = "nastepny",
			a = { "mag", "zaklecie" },
			w = "mag",
		},
		{
			f = "nastepny",
			a = { "nie_ma", "wygrana" },
			w = "nie_ma",
		},
		{
			f = "nastepny",
			a = {
				"slime",
				nil,
			},
			w = "slime",
		},
		{
			f = "nastepny",
			a = { "slime", 5 },
			w = "slime",
		},
		{
			f = "numer",
			a = { "krol" },
			w = 1,
		},
		{
			f = "wydatek",
			a = { "krol" },
			w = false,
		},
		{
			f = "numer",
			a = { "slime" },
			w = 1,
		},
		{
			f = "wydatek",
			a = { "slime" },
			w = false,
		},
		{
			f = "numer",
			a = { "kowal" },
			w = 2,
		},
		{
			f = "wydatek",
			a = { "kowal" },
			w = {
				zrodlo = "Kuznia",
				cel = "wykucie",
			},
		},
		{
			f = "numer",
			a = { "slime2" },
			w = 3,
		},
		{
			f = "wydatek",
			a = { "slime2" },
			w = false,
		},
		{
			f = "numer",
			a = { "jajko" },
			w = 4,
		},
		{
			f = "wydatek",
			a = { "jajko" },
			w = {
				zrodlo = "PetyProba",
				cel = "jajko_lesne",
			},
		},
		{
			f = "numer",
			a = { "zagroda" },
			w = 4,
		},
		{
			f = "wydatek",
			a = { "zagroda" },
			w = false,
		},
		{
			f = "numer",
			a = { "drzewko" },
			w = 5,
		},
		{
			f = "wydatek",
			a = { "drzewko" },
			w = false,
		},
		{
			f = "numer",
			a = { "koniec" },
			w = 0,
		},
		{
			f = "wydatek",
			a = { "koniec" },
			w = false,
		},
		{
			f = "numer",
			a = { "gotowe" },
			w = 0,
		},
		{
			f = "wydatek",
			a = { "gotowe" },
			w = false,
		},
		{
			f = "numer",
			a = { "nie_ma" },
			w = 0,
		},
		{
			f = "wydatek",
			a = { "nie_ma" },
			w = false,
		},
		{
			f = "ileDolozyc",
			a = { 0 },
			w = 6,
		},
		{
			f = "ileDolozyc",
			a = { 1 },
			w = 5,
		},
		{
			f = "ileDolozyc",
			a = { 2 },
			w = 4,
		},
		{
			f = "ileDolozyc",
			a = { 6 },
			w = 0,
		},
		{
			f = "ileDolozyc",
			a = { 9 },
			w = 0,
		},
		{
			f = "ileDolozyc",
			a = { -3 },
			w = 6,
		},
		{
			f = "ileDolozyc",
			a = { 2.5 },
			w = 4,
		},
		{
			f = "ileDolozyc",
			a = {
				nil,
			},
			w = 6,
		},
		{
			f = "ileDolozyc",
			a = { "4" },
			w = 6,
		},
		{
			f = "czyje",
			a = { "Karol:miecz:rare", "Karol" },
			w = true,
		},
		{
			f = "czyje",
			a = { "Karolina:x", "Karol" },
			w = false,
		},
		{
			f = "czyje",
			a = { "Karol", "Karol" },
			w = false,
		},
		{
			f = "czyje",
			a = { "x", "" },
			w = false,
		},
		{
			f = "czyje",
			a = {
				nil,
				"Karol",
			},
			w = false,
		},
		{
			f = "czyje",
			a = { "Gracz1:jajko_lesne:ognik:0z", "Gracz1" },
			w = true,
		},
		{
			f = "koniecZAtrybutu",
			a = {
				{
					sukces = ":ok:",
					ponow = ":pudlo:",
				},
				"Karol:u1:Strength:F>D:ok:1 rolek:0 rybek",
				"Karol",
			},
			w = "koniec",
		},
		{
			f = "koniecZAtrybutu",
			a = {
				{
					sukces = ":ok:",
					ponow = ":pudlo:",
				},
				"Karol:u1:Strength:F>D:pudlo:1 rolek:0 rybek",
				"Karol",
			},
			w = "ponow",
		},
		{
			f = "koniecZAtrybutu",
			a = {
				{
					sukces = ":ok:",
					ponow = ":pudlo:",
				},
				"Inny:u1:Strength:F>D:ok:1 rolek:0 rybek",
				"Karol",
			},
			w = false,
		},
		{
			f = "koniecZAtrybutu",
			a = {
				{
					sukces = ":ok:",
					ponow = ":pudlo:",
				},
				nil,
				"Karol",
			},
			w = false,
		},
		{
			f = "koniecZAtrybutu",
			a = {
				{
					rodzaj = "atrybut_kontenera",
					kontener = "Kuznia",
					atrybut = "OstatnieWykucie",
					zdarzenie = "wykucie",
				},
				"Karol:miecz:rare:las:L4",
				"Karol",
			},
			w = "koniec",
		},
		{
			f = "wygranaSlime",
			a = {
				{
					gatunek = "lesny_slime",
					wynik = "wygrana",
				},
			},
			w = true,
		},
		{
			f = "wygranaSlime",
			a = {
				{
					gatunek = "lesny_slime",
					wynik = "przegrana",
				},
			},
			w = false,
		},
		{
			f = "wygranaSlime",
			a = {
				{
					gatunek = "cierniowy_wilk",
					wynik = "wygrana",
				},
			},
			w = false,
		},
		{
			f = "wygranaSlime",
			a = { "x" },
			w = false,
		},
		{
			f = "podpisPakietu",
			a = {
				{
					sledzone = { "d_walki", "d_jajka" },
					odebrane = {
						d_drzewko = true,
						x = false,
					},
				},
				{ "sledzone", "odebrane" },
			},
			w = "sledzone=d_jajka,d_walki;odebrane=d_drzewko",
		},
		{
			f = "podpisPakietu",
			a = {
				{
					sledzone = { "d_jajka", "d_walki" },
					odebrane = {
						d_drzewko = true,
					},
				},
				{ "sledzone", "odebrane" },
			},
			w = "sledzone=d_jajka,d_walki;odebrane=d_drzewko",
		},
		{
			f = "podpisPakietu",
			a = {
				{
					sledzone = {  },
				},
				{ "sledzone", "odebrane" },
			},
			w = "sledzone=;odebrane=",
		},
		{
			f = "podpisPakietu",
			a = {
				{
				},
				{ "sledzone", "odebrane" },
			},
			w = "sledzone=;odebrane=",
		},
		{
			f = "podpisPakietu",
			a = {
				"x",
				{ "sledzone", "odebrane" },
			},
			w = "sledzone=;odebrane=",
		},
		{
			f = "podpisPakietu",
			a = {
				nil,
				{ "sledzone", "odebrane" },
			},
			w = "sledzone=;odebrane=",
		},
		{
			f = "podpisPakietu",
			a = {
				{
					sledzone = { "d_kostka", 5 },
					odebrane = {  },
				},
				{ "sledzone", "odebrane" },
			},
			w = "sledzone=d_kostka;odebrane=",
		},
		{
			f = "koniecZmiany",
			a = {
				{
					bez_nil = true,
				},
				nil,
				nil,
				1,
			},
			w = false,
		},
		{
			f = "koniecZmiany",
			a = {
				{
					bez_nil = true,
				},
				nil,
				1,
				4,
			},
			w = true,
		},
		{
			f = "koniecZmiany",
			a = {
				{
					bez_nil = true,
				},
				1,
				4,
				4,
			},
			w = false,
		},
		{
			f = "koniecZmiany",
			a = {
				{
					bez_nil = true,
				},
				nil,
				4,
				nil,
			},
			w = false,
		},
		{
			f = "koniecZmiany",
			a = {
				{
					bez_nil = true,
				},
				3,
				3,
				9,
			},
			w = true,
		},
		{
			f = "koniecZmiany",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				nil,
				nil,
				"{}",
			},
			w = true,
		},
		{
			f = "koniecZmiany",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				"{}",
				"{}",
				"{}",
			},
			w = false,
		},
		{
			f = "koniecZmiany",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				"{}",
				"{}",
				"{a}",
			},
			w = true,
		},
		{
			f = "wezlyKupione",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				{
				},
				"Player_Slash",
			},
			w = false,
		},
		{
			f = "wezlyKupione",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				{
					Player_Slot1 = 1,
				},
				"Player_Slash",
			},
			w = false,
		},
		{
			f = "wezlyKupione",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				{
					Player_Slot1 = 1,
					Player_Slash = 1,
				},
				"Player_Slash",
			},
			w = true,
		},
		{
			f = "wezlyKupione",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				{
					Player_Slot1 = 1,
					Player_Dive = 2,
				},
				"Player_Slash",
			},
			w = false,
		},
		{
			f = "wezlyKupione",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				{
					Player_Slot1 = 1,
					Player_Dive = 2,
				},
				"Player_Dive",
			},
			w = true,
		},
		{
			f = "wezlyKupione",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				{
					Player_Slot1 = 1,
				},
				nil,
			},
			w = true,
		},
		{
			f = "wezlyKupione",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				{
					Player_Slot1 = 0,
					Player_Fireball = 1,
				},
				"Player_Fireball",
			},
			w = false,
		},
		{
			f = "wezlyKupione",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				{
					Player_Slot1 = "1",
					Player_Slash = 1,
				},
				"Player_Slash",
			},
			w = false,
		},
		{
			f = "wezlyKupione",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				{
					Player_Slot1 = 1,
				},
				5,
			},
			w = false,
		},
		{
			f = "wezlyKupione",
			a = {
				{
					rodzaj = "atrybut_gracza_wezly",
					atrybut = "SkillTree",
					wezly = { "Player_Slot1", "klasa" },
					zdarzenie = "drzewko",
				},
				"x",
				"Player_Slash",
			},
			w = false,
		},
		{
			f = "wezlyKupione",
			a = {
				"x",
				{
					Player_Slot1 = 1,
				},
				nil,
			},
			w = false,
		},
		{
			f = "trasaBiegu",
			a = {
				{
					predkosc = 25.0,
					min_odl = 10.0,
					osie = {
						{ -9.0, 55.0 },
						{ 82.0, 90.0 },
					},
					punkt_przed = 7.0,
					odswiez_s = 0.12,
					krol_przed = 7.5,
					krol_bok = 2.6,
					krol_maks = 36.0,
					krok_st = 9.6,
					slime_odl = 6.5,
					cel_odl = 3.0,
					rusza_st = 3.0,
					rusza_s = 1.1,
					krol_mija = 3.6,
					przelicz_s = 0.4,
					przelicz_st = 3.0,
					slime_krol = { 5.0, 6.0 },
					kamera = {
						tyl = 13.5,
						gora = 6.4,
						bok = 1.5,
						przed = 9.0,
						pole = 76.0,
						wejscie_s = 0.6,
						wyjscie_s = 0.6,
						przod = 16.0,
						obrot = 4.6,
						skos = {
							slime = 34.0,
							slime2 = 34.0,
							jajko = 24.0,
						},
					},
					utknal_s = 0.9,
					maks_s = 14.0,
					wroc_odl = 45.0,
					wroc_s = 5.0,
				},
				{ 50.0, 0.0 },
				{ 43.0, 0.0 },
				{ 170.0, -5.0 },
			},
			w = {
				{ 43.0, 0.0 },
				{ 105.0, 0.0 },
				{ 132.0, 0.0 },
				{ 140.0, 0.0 },
				{ 170.0, -5.0 },
			},
		},
		{
			f = "trasaBiegu",
			a = {
				{
					predkosc = 25.0,
					min_odl = 10.0,
					osie = {
						{ -9.0, 55.0 },
						{ 82.0, 90.0 },
					},
					punkt_przed = 7.0,
					odswiez_s = 0.12,
					krol_przed = 7.5,
					krol_bok = 2.6,
					krol_maks = 36.0,
					krok_st = 9.6,
					slime_odl = 6.5,
					cel_odl = 3.0,
					rusza_st = 3.0,
					rusza_s = 1.1,
					krol_mija = 3.6,
					przelicz_s = 0.4,
					przelicz_st = 3.0,
					slime_krol = { 5.0, 6.0 },
					kamera = {
						tyl = 13.5,
						gora = 6.4,
						bok = 1.5,
						przed = 9.0,
						pole = 76.0,
						wejscie_s = 0.6,
						wyjscie_s = 0.6,
						przod = 16.0,
						obrot = 4.6,
						skos = {
							slime = 34.0,
							slime2 = 34.0,
							jajko = 24.0,
						},
					},
					utknal_s = 0.9,
					maks_s = 14.0,
					wroc_odl = 45.0,
					wroc_s = 5.0,
				},
				{ 50.0, 0.0 },
				{ 170.0, -5.0 },
				{ 38.0, -21.0 },
			},
			w = {
				{ 140.0, 0.0 },
				{ 132.0, 0.0 },
				{ 105.0, 0.0 },
				{ 41.0, 0.0 },
				{ 38.0, -21.0 },
			},
		},
		{
			f = "trasaBiegu",
			a = {
				{
					predkosc = 25.0,
					min_odl = 10.0,
					osie = {
						{ -9.0, 55.0 },
						{ 82.0, 90.0 },
					},
					punkt_przed = 7.0,
					odswiez_s = 0.12,
					krol_przed = 7.5,
					krol_bok = 2.6,
					krol_maks = 36.0,
					krok_st = 9.6,
					slime_odl = 6.5,
					cel_odl = 3.0,
					rusza_st = 3.0,
					rusza_s = 1.1,
					krol_mija = 3.6,
					przelicz_s = 0.4,
					przelicz_st = 3.0,
					slime_krol = { 5.0, 6.0 },
					kamera = {
						tyl = 13.5,
						gora = 6.4,
						bok = 1.5,
						przed = 9.0,
						pole = 76.0,
						wejscie_s = 0.6,
						wyjscie_s = 0.6,
						przod = 16.0,
						obrot = 4.6,
						skos = {
							slime = 34.0,
							slime2 = 34.0,
							jajko = 24.0,
						},
					},
					utknal_s = 0.9,
					maks_s = 14.0,
					wroc_odl = 45.0,
					wroc_s = 5.0,
				},
				{ 50.0, 0.0 },
				{ 38.0, -21.0 },
				{ 170.0, 6.0 },
			},
			w = {
				{ 41.0, 0.0 },
				{ 105.0, 0.0 },
				{ 132.0, 0.0 },
				{ 140.0, 0.0 },
				{ 170.0, 6.0 },
			},
		},
		{
			f = "trasaBiegu",
			a = {
				{
					predkosc = 25.0,
					min_odl = 10.0,
					osie = {
						{ -9.0, 55.0 },
						{ 82.0, 90.0 },
					},
					punkt_przed = 7.0,
					odswiez_s = 0.12,
					krol_przed = 7.5,
					krol_bok = 2.6,
					krol_maks = 36.0,
					krok_st = 9.6,
					slime_odl = 6.5,
					cel_odl = 3.0,
					rusza_st = 3.0,
					rusza_s = 1.1,
					krol_mija = 3.6,
					przelicz_s = 0.4,
					przelicz_st = 3.0,
					slime_krol = { 5.0, 6.0 },
					kamera = {
						tyl = 13.5,
						gora = 6.4,
						bok = 1.5,
						przed = 9.0,
						pole = 76.0,
						wejscie_s = 0.6,
						wyjscie_s = 0.6,
						przod = 16.0,
						obrot = 4.6,
						skos = {
							slime = 34.0,
							slime2 = 34.0,
							jajko = 24.0,
						},
					},
					utknal_s = 0.9,
					maks_s = 14.0,
					wroc_odl = 45.0,
					wroc_s = 5.0,
				},
				{ 50.0, 0.0 },
				{ 170.0, 6.0 },
				{ 120.0, 20.0 },
			},
			w = {
				{ 140.0, 0.0 },
				{ 132.0, 0.0 },
				{ 120.0, 20.0 },
			},
		},
		{
			f = "trasaBiegu",
			a = {
				{
					predkosc = 25.0,
					min_odl = 10.0,
					osie = {
						{ -9.0, 55.0 },
						{ 82.0, 90.0 },
					},
					punkt_przed = 7.0,
					odswiez_s = 0.12,
					krol_przed = 7.5,
					krol_bok = 2.6,
					krol_maks = 36.0,
					krok_st = 9.6,
					slime_odl = 6.5,
					cel_odl = 3.0,
					rusza_st = 3.0,
					rusza_s = 1.1,
					krol_mija = 3.6,
					przelicz_s = 0.4,
					przelicz_st = 3.0,
					slime_krol = { 5.0, 6.0 },
					kamera = {
						tyl = 13.5,
						gora = 6.4,
						bok = 1.5,
						przed = 9.0,
						pole = 76.0,
						wejscie_s = 0.6,
						wyjscie_s = 0.6,
						przod = 16.0,
						obrot = 4.6,
						skos = {
							slime = 34.0,
							slime2 = 34.0,
							jajko = 24.0,
						},
					},
					utknal_s = 0.9,
					maks_s = 14.0,
					wroc_odl = 45.0,
					wroc_s = 5.0,
				},
				{ 50.0, 0.0 },
				{ 20.0, 4.0 },
				{ 30.0, -25.0 },
			},
			w = {
				{ 30.0, -25.0 },
			},
		},
		{
			f = "trasaBiegu",
			a = {
				{
					predkosc = 25.0,
					min_odl = 10.0,
					osie = {
						{ -9.0, 55.0 },
						{ 82.0, 90.0 },
					},
					punkt_przed = 7.0,
					odswiez_s = 0.12,
					krol_przed = 7.5,
					krol_bok = 2.6,
					krol_maks = 36.0,
					krok_st = 9.6,
					slime_odl = 6.5,
					cel_odl = 3.0,
					rusza_st = 3.0,
					rusza_s = 1.1,
					krol_mija = 3.6,
					przelicz_s = 0.4,
					przelicz_st = 3.0,
					slime_krol = { 5.0, 6.0 },
					kamera = {
						tyl = 13.5,
						gora = 6.4,
						bok = 1.5,
						przed = 9.0,
						pole = 76.0,
						wejscie_s = 0.6,
						wyjscie_s = 0.6,
						przod = 16.0,
						obrot = 4.6,
						skos = {
							slime = 34.0,
							slime2 = 34.0,
							jajko = 24.0,
						},
					},
					utknal_s = 0.9,
					maks_s = 14.0,
					wroc_odl = 45.0,
					wroc_s = 5.0,
				},
				{ 50.0, 0.0 },
				{ 60.0, 8.0 },
				{ 170.0, 0.0 },
			},
			w = {
				{ 68.0, 0.0 },
				{ 105.0, 0.0 },
				{ 132.0, 0.0 },
				{ 140.0, 0.0 },
				{ 170.0, 0.0 },
			},
		},
		{
			f = "trasaBiegu",
			a = {
				{
					predkosc = 25.0,
					min_odl = 10.0,
					osie = {
						{ -9.0, 55.0 },
						{ 82.0, 90.0 },
					},
					punkt_przed = 7.0,
					odswiez_s = 0.12,
					krol_przed = 7.5,
					krol_bok = 2.6,
					krol_maks = 36.0,
					krok_st = 9.6,
					slime_odl = 6.5,
					cel_odl = 3.0,
					rusza_st = 3.0,
					rusza_s = 1.1,
					krol_mija = 3.6,
					przelicz_s = 0.4,
					przelicz_st = 3.0,
					slime_krol = { 5.0, 6.0 },
					kamera = {
						tyl = 13.5,
						gora = 6.4,
						bok = 1.5,
						przed = 9.0,
						pole = 76.0,
						wejscie_s = 0.6,
						wyjscie_s = 0.6,
						przod = 16.0,
						obrot = 4.6,
						skos = {
							slime = 34.0,
							slime2 = 34.0,
							jajko = 24.0,
						},
					},
					utknal_s = 0.9,
					maks_s = 14.0,
					wroc_odl = 45.0,
					wroc_s = 5.0,
				},
				{ 50.0, 0.0 },
				{ 60.0, 8.0 },
				{ 90.0, 3.0 },
			},
			w = {
				{ 68.0, 0.0 },
				{ 87.0, 0.0 },
				{ 90.0, 3.0 },
			},
		},
		{
			f = "trasaBiegu",
			a = {
				{
					predkosc = 25.0,
					min_odl = 10.0,
					osie = {
						{ -9.0, 55.0 },
						{ 82.0, 90.0 },
					},
					punkt_przed = 7.0,
					odswiez_s = 0.12,
					krol_przed = 7.5,
					krol_bok = 2.6,
					krol_maks = 36.0,
					krok_st = 9.6,
					slime_odl = 6.5,
					cel_odl = 3.0,
					rusza_st = 3.0,
					rusza_s = 1.1,
					krol_mija = 3.6,
					przelicz_s = 0.4,
					przelicz_st = 3.0,
					slime_krol = { 5.0, 6.0 },
					kamera = {
						tyl = 13.5,
						gora = 6.4,
						bok = 1.5,
						przed = 9.0,
						pole = 76.0,
						wejscie_s = 0.6,
						wyjscie_s = 0.6,
						przod = 16.0,
						obrot = 4.6,
						skos = {
							slime = 34.0,
							slime2 = 34.0,
							jajko = 24.0,
						},
					},
					utknal_s = 0.9,
					maks_s = 14.0,
					wroc_odl = 45.0,
					wroc_s = 5.0,
				},
				{ 50.0, 0.0 },
				{ 90.0, 3.0 },
				{ 38.0, -21.0 },
			},
			w = {
				{ 87.0, 0.0 },
				{ 41.0, 0.0 },
				{ 38.0, -21.0 },
			},
		},
		{
			f = "trasaBiegu",
			a = {
				{
					predkosc = 25.0,
					min_odl = 10.0,
					osie = {
						{ -9.0, 55.0 },
						{ 82.0, 90.0 },
					},
					punkt_przed = 7.0,
					odswiez_s = 0.12,
					krol_przed = 7.5,
					krol_bok = 2.6,
					krol_maks = 36.0,
					krok_st = 9.6,
					slime_odl = 6.5,
					cel_odl = 3.0,
					rusza_st = 3.0,
					rusza_s = 1.1,
					krol_mija = 3.6,
					przelicz_s = 0.4,
					przelicz_st = 3.0,
					slime_krol = { 5.0, 6.0 },
					kamera = {
						tyl = 13.5,
						gora = 6.4,
						bok = 1.5,
						przed = 9.0,
						pole = 76.0,
						wejscie_s = 0.6,
						wyjscie_s = 0.6,
						przod = 16.0,
						obrot = 4.6,
						skos = {
							slime = 34.0,
							slime2 = 34.0,
							jajko = 24.0,
						},
					},
					utknal_s = 0.9,
					maks_s = 14.0,
					wroc_odl = 45.0,
					wroc_s = 5.0,
				},
				{ 50.0, 0.0 },
				{ 100.0, 9.0 },
				{ 44.0, -9.0 },
			},
			w = {
				{ 91.0, 0.0 },
				{ 53.0, 0.0 },
				{ 44.0, -9.0 },
			},
		},
		{
			f = "trasaBiegu",
			a = {
				{
					predkosc = 25.0,
					min_odl = 10.0,
					osie = {
						{ -9.0, 55.0 },
						{ 82.0, 90.0 },
					},
					punkt_przed = 7.0,
					odswiez_s = 0.12,
					krol_przed = 7.5,
					krol_bok = 2.6,
					krol_maks = 36.0,
					krok_st = 9.6,
					slime_odl = 6.5,
					cel_odl = 3.0,
					rusza_st = 3.0,
					rusza_s = 1.1,
					krol_mija = 3.6,
					przelicz_s = 0.4,
					przelicz_st = 3.0,
					slime_krol = { 5.0, 6.0 },
					kamera = {
						tyl = 13.5,
						gora = 6.4,
						bok = 1.5,
						przed = 9.0,
						pole = 76.0,
						wejscie_s = 0.6,
						wyjscie_s = 0.6,
						przod = 16.0,
						obrot = 4.6,
						skos = {
							slime = 34.0,
							slime2 = 34.0,
							jajko = 24.0,
						},
					},
					utknal_s = 0.9,
					maks_s = 14.0,
					wroc_odl = 45.0,
					wroc_s = 5.0,
				},
				{ 50.0, 0.0 },
				{ 104.0, 9.0 },
				{ 170.0, 0.0 },
			},
			w = {
				{ 105.0, 0.0 },
				{ 132.0, 0.0 },
				{ 140.0, 0.0 },
				{ 170.0, 0.0 },
			},
		},
		{
			f = "trasaBiegu",
			a = {
				{
					predkosc = 25.0,
					min_odl = 10.0,
					osie = {
						{ -9.0, 55.0 },
						{ 82.0, 90.0 },
					},
					punkt_przed = 7.0,
					odswiez_s = 0.12,
					krol_przed = 7.5,
					krol_bok = 2.6,
					krol_maks = 36.0,
					krok_st = 9.6,
					slime_odl = 6.5,
					cel_odl = 3.0,
					rusza_st = 3.0,
					rusza_s = 1.1,
					krol_mija = 3.6,
					przelicz_s = 0.4,
					przelicz_st = 3.0,
					slime_krol = { 5.0, 6.0 },
					kamera = {
						tyl = 13.5,
						gora = 6.4,
						bok = 1.5,
						przed = 9.0,
						pole = 76.0,
						wejscie_s = 0.6,
						wyjscie_s = 0.6,
						przod = 16.0,
						obrot = 4.6,
						skos = {
							slime = 34.0,
							slime2 = 34.0,
							jajko = 24.0,
						},
					},
					utknal_s = 0.9,
					maks_s = 14.0,
					wroc_odl = 45.0,
					wroc_s = 5.0,
				},
				false,
				{ 0.0, 0.0 },
				{ 90.0, 3.0 },
			},
			w = {
				{ 90.0, 3.0 },
			},
		},
	},
	skrot = "6331ce9c4192",
}
