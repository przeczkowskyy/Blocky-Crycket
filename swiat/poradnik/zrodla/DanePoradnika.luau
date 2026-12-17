-- WYGENEROWANY przez swiat/poradnik/dane.py — nie edytować ręcznie (skrót 37cd03e986e8).
-- Ustawienia poradnika v2 (przebieg Karola z 14.12.2026, propozycja) + przypadki wzorcowe logiki.
return {
	wersja = 3,
	kontener = "Poradnik",
	prefiks = "[Poradnik] ",
	pakiet = "poradnik",
	kroki = { "krol", "slime", "kowal", "ulepszenie", "mag", "bizuteria", "jajko", "zagroda", "drzewko", "karczmarz", "mistrz", "koniec", "gotowe" },
	widoczne = 11,
	przejscia = {
		krol = {
			brama_otwarta = "slime",
		},
		slime = {
			wygrana = "kowal",
		},
		kowal = {
			wykucie = "ulepszenie",
		},
		ulepszenie = {
			ulepszenie = "mag",
			pominiety = "mag",
		},
		mag = {
			zaklecie = "bizuteria",
			pominiety = "bizuteria",
		},
		bizuteria = {
			sakwa = "jajko",
		},
		jajko = {
			wyklucie = "zagroda",
		},
		zagroda = {
			plansza = "drzewko",
		},
		drzewko = {
			drzewko = "karczmarz",
		},
		karczmarz = {
			quest = "mistrz",
		},
		mistrz = {
			rzut = "koniec",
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
		ulepszenie = {
			cel = "kowal",
			wydatek = {
				zrodlo = "Kuznia",
				cel = "ulepszenie",
			},
			przygotuj = "przedmiot_kuzni",
			koniec = {
				rodzaj = "atrybut_kontenera",
				kontener = "Kuznia",
				atrybut = "OstatnieUlepszenie",
				zdarzenie = "ulepszenie",
				sukces = ":ok:",
				ponow = ":pudlo:",
			},
		},
		mag = {
			cel = "mag",
			wydatek = {
				zrodlo = "Kuznia",
				cel = "zaklecie",
			},
			przygotuj = "bron_maga",
			koniec = {
				rodzaj = "atrybut_kontenera",
				kontener = "Kuznia",
				atrybut = "OstatnieZaklecie",
				zdarzenie = "zaklecie",
			},
		},
		bizuteria = {
			cel = "mag",
			wydatek = {
				zrodlo = "Bizuteria",
				cel = "sakwa",
				maks_sakwa = "las",
			},
			koniec = {
				rodzaj = "atrybut_kontenera",
				kontener = "Bizuteria",
				atrybut = "OstatnieOtwarcie",
				zdarzenie = "sakwa",
			},
			rada = "bizuteria",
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
			cel = "zagroda",
			plansza = true,
			koniec = {
				rodzaj = "klient",
				zdarzenie = "plansza",
			},
		},
		drzewko = {
			cel = "zagroda",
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
		karczmarz = {
			cel = "karczmarz",
			koniec = {
				rodzaj = "pakiet",
				pakiet = "questy",
				pola = { "sledzone", "odebrane" },
				zdarzenie = "quest",
			},
			rada = "questy",
		},
		mistrz = {
			cel = "mistrz",
			wydatek = {
				zrodlo = "MistrzGier",
				cel = "rzut",
			},
			koniec = {
				rodzaj = "atrybut_gracza_zmiana",
				atrybut = "MistrzPole",
				bez_nil = true,
				zdarzenie = "rzut",
			},
		},
		koniec = {
			cel = "mistrz",
			swiat = false,
			koniec = {
				rodzaj = "klient",
				zdarzenie = "pozegnanie",
			},
		},
	},
	skok = {
		min_odl = 9.0,
		krol_min = 25.0,
		krol_obrot = true,
		krol_od_bramy = 45.0,
		krol_przed = 8.0,
		ciemno_s = 0.22,
		jasno_s = 0.4,
		czekaj_s = 5.0,
		strumien_s = 3.0,
		zapas_y = 0.1,
		pierscienie = { 2.5, 5.0, 7.5 },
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
	bizuteria = {
		kontener = "Bizuteria",
		dane = "DaneBizuterii",
		dar = "Dar",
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
			ulepszenie = 45,
			mag = 150,
			bizuteria = 120,
			jajko = 300,
			mistrz = 0,
		},
		po_kroku = "krol",
		proby_ulepszenia = 3,
	},
	samo = {
		limit_s = 330,
		limity = {
			slime = 450,
		},
		zapis_s = 30,
		czekaj_s = 60,
		atrybut = "PoradnikSamo",
		akcje = {
			kowal = "bron",
			bizuteria = "sztuka",
			jajko = "jajko",
		},
		kuznia = "bron",
		sztuka = {
			rzadkosc = "common",
			kraina = "las",
		},
	},
	pety = {
		kontener = "PetyProba",
		sygnal = "SterowanieSerwera",
		kup = "kup",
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
		mag = {
			sciezka = "MiasteczkoBazarGra/Punkty/E sklep_magiczny",
			znacznik = "sklep_magiczny",
			wejscie = "wejscie_SklepMagiczny",
			krol_bok = 8.5,
			krol_przod = 2.5,
			stoisko = { 1022.303, 0.5, -731.052 },
			kier = { -0.1045, 0.0, 0.9945 },
			baza = { 1021.257, 0.3, -721.107 },
		},
		jajko = {
			sciezka = "JajkoKorowePodglad/Jajko korowe",
			od = "MiasteczkoBazarGra/Punkty/E brama_lesna",
			krol_odl = 7.0,
			krol_bok = 4.5,
			skok_odl = 6.0,
		},
		zagroda = {
			sciezka = "MiasteczkoBazarGra/Punkty/E zagroda_petow",
			znacznik = "zagroda",
			krol_bok = 5.0,
			krol_przod = 3.0,
			stoisko = { 930.8, 0.3, -710.6 },
			kier = { 0.0, 0.0, 1.0 },
		},
		karczmarz = {
			sciezka = "MiasteczkoBazarGra/Punkty/E karczma",
			znacznik = "karczma",
			krol_bok = -5.3,
			krol_przod = 1.0,
			stoisko = { 957.483, 0.5, -732.085 },
			kier = { 0.0698, 0.0, 0.9976 },
		},
		mistrz = {
			sciezka = "MiasteczkoBazarGra/Punkty/E mistrz_gier",
			znacznik = "mistrz_gier",
			krol_jak = "karczmarz",
			stoisko = { 968.125, 0.5, -730.423 },
			kier = { 0.0698, 0.0, 0.9976 },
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
	plansza_auto = {
		pet = "PetAktywny",
		pet2 = "PetAktywny2",
		w_zagrodzie = "PetyWZagrodzie",
		po_ruchu_s = 1.6,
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
			kowal = "Forge your first item",
			ulepszenie = "Upgrade your item",
			mag = "Enchant your weapon",
			bizuteria = "Open a jewelry pouch",
			jajko = "Hatch your first egg",
			zagroda = "Visit the Pet Pen",
			drzewko = "Unlock your first skill",
			karczmarz = "Take your first quest",
			mistrz = "Roll the dice",
			koniec = "Say goodbye to the King",
		},
		znacznik = {
			krol = "!",
			krol_klucz = "GATE",
			slime = "LV 1",
			kowal = "BLACKSMITH",
			ulepszenie = "BLACKSMITH",
			mag = "WIZARD",
			bizuteria = "WIZARD",
			jajko = "EGG",
			zagroda = "PET PEN",
			karczmarz = "QUESTS",
			mistrz = "GAME MASTER",
			blisko_slime = "FIGHT IT!",
			blisko_jajko = "HATCH IT!",
		},
		krok = "STEP %d/%d",
		krol_mowi = {
			kowal = "Forge your first item here!",
			ulepszenie = "Now make it stronger. Spin the wheel!",
			mag = "The Wizard will enchant your weapon!",
			bizuteria = "Jewelry gives bonuses too. Open a pouch!",
			jajko = "Hatch this egg. A friend for the road!",
			zagroda = "Your pets live here. Let me show you!",
			drzewko = "Here are Diamonds. Unlock a skill slot, then a skill!",
			karczmarz = "The Innkeeper has quests. Take one!",
			mistrz = "Play with the Game Master. Roll!",
			koniec = "You're ready, hero. Please, save my cat!",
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
			bizuteria = {
				tytul = "NEW JEWELRY!",
				tekst = "Find it in COLLECTION, tap it and press EQUIP.",
			},
			drzewko = {
				tytul = "SKILL UNLOCKED!",
				tekst = "It is in your skill slot. Level up for more Diamonds!",
			},
			pierwsza_bron = {
				tytul = "WEAPON EQUIPPED!",
				tekst = "Your first weapon. Now you hit harder!",
			},
			questy = {
				tytul = "QUESTS!",
				tekst = "Finish quests, then claim rewards here.",
			},
		},
		plansza = {
			{
				tytul = "PETS HELP YOU",
				tekst = "Your pet follows you and gives a bonus in every fight.",
				s = 5.0,
			},
			{
				tytul = "EQUIP",
				tekst = "Open PETS and drag a pet to EQUIPPED. It follows you!",
				s = 7.0,
				po = "zalozenie",
				maks_s = 25.0,
			},
			{
				tytul = "PET PEN",
				tekst = "Pets left in the Pen catch fish for you!",
				s = 6.0,
			},
		},
		zamknij = "CLOSE",
		koniec = "TUTORIAL COMPLETE!",
		koniec_opis = "Now it's up to you.",
	},
	okna = {
		lista = { "OknoKuzni", "OknoEnchantera", "OknoPetow", "SkillTree", "OknoQuestow", "MistrzGier3D" },
		holder = "Holder",
		zamknij = { "CloseButton", "LeaveButton" },
		hud = "HUD",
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
			ulepszenie = {
				{
					okno = "OknoKuzni",
					strona = "StronaKuzni",
					szukaj = {
						tekst = "UPGRADE",
						nie_w = "Strony",
					},
					napis = "OPEN UPGRADE",
				},
				{
					okno = "OknoKuzni",
					strona = "StronaUlepszania",
					warunek = "tekst_widoczny",
					tekst = "Pick an item",
					szukaj = {
						pierwszy_w = "Lista",
					},
					napis = "TAP YOUR ITEM",
				},
				{
					okno = "OknoKuzni",
					strona = "StronaUlepszania",
					szukaj = {
						nazwa = "Upgrade",
					},
					napis = "PRESS UPGRADE!",
				},
			},
			mag = {
				{
					okno = "OknoEnchantera",
					strona = "StronaBizuterii",
					szukaj = {
						tekst = "ENCHANT",
						nie_w = "Enchant",
					},
					napis = "OPEN ENCHANT",
				},
				{
					okno = "OknoEnchantera",
					warunek = "tekst_widoczny",
					tekst = "PUT A WEAPON HERE",
					szukaj = {
						pierwszy_w = "Przedmioty",
					},
					napis = "TAP YOUR WEAPON",
				},
				{
					okno = "OknoEnchantera",
					szukaj = {
						nazwa = "Enchant",
					},
					napis = "PRESS ENCHANT!",
				},
			},
			bizuteria = {
				{
					okno = "OknoEnchantera",
					nie_strona = "StronaBizuterii",
					szukaj = {
						tekst = "JEWELRY",
					},
					napis = "OPEN JEWELRY",
				},
				{
					okno = "OknoEnchantera",
					strona = "StronaBizuterii",
					szukaj = {
						nazwa = "X1",
					},
					napis = "OPEN ONE!",
				},
			},
			zagroda = {
				{
					okno = "OknoPetow",
					plansza = { 2, 2 },
					warunek = "tekst_widoczny",
					tekst = "EQUIPPED 0/2",
					szukaj = {
						sciezka = "Panel/Backpack/Pet01",
					},
					napis = "DRAG TO EQUIPPED",
				},
				{
					okno = "OknoPetow",
					plansza = { 2, 3 },
					szukaj = {
						nazwa = "Equipped",
					},
					napis = "YOUR PET FOLLOWS YOU",
				},
				{
					okno = "",
					plansza = { 2, 2 },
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
						nazwa = "TabPlayer",
					},
					napis = "OPEN PLAYER",
				},
				{
					okno = "",
					szukaj = {
						hud = "Skills",
					},
					napis = "OPEN SKILLS",
				},
			},
			karczmarz = {
				{
					okno = "OknoQuestow",
					szukaj = {
						tekst = "CLAIM",
					},
					napis = "CLAIM YOUR REWARD!",
				},
				{
					okno = "OknoQuestow",
					szukaj = {
						tekst = "TRACK",
					},
					napis = "TRACK A QUEST",
				},
				{
					okno = "OknoQuestow",
					szukaj = {
						nazwa = "TabGoals",
					},
					napis = "OPEN GOALS",
				},
			},
			mistrz = {
				{
					okno = "MistrzGier3D",
					szukaj = {
						nazwa = "RollButton",
					},
					napis = "ROLL THE DICE!",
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
		strzalka_px = 74,
		strzalka_ruch = 12,
		brzeg_px = 70,
		znacznik_px = 96,
		znacznik_nad = 6.5,
		znacznik_ruch = 0.9,
		napis_wys = 40,
		znacznik_zasieg = 5000,
		plansza_okno = 0.62,
		plansza_min = 0.75,
		plansza_odstep = 6,
	},
	czasy = {
		odswiez_s = 0.2,
		nagroda_s = 3.2,
		rada_s = 4.0,
		pozegnanie_s = 4.2,
		plansza_zasieg = 18.0,
		odstep_zdarzen_s = 0.5,
		petla_serwera_s = 1.0,
		blisko_st = 14.0,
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
					krok = "mag",
					dary = "x",
				},
			},
			w = {
				krok = "mag",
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
				v = 3,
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
				v = 3,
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
				v = 3,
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
				v = 3,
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
				v = 3,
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
					krok = "mag",
					koniec = false,
					sek = -1,
				},
			},
			w = {
				v = 3,
				krok = "mag",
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
					krok = "mag",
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
			a = { "ulepszenie" },
			w = 330,
		},
		{
			f = "limitKroku",
			a = { "mag" },
			w = 330,
		},
		{
			f = "limitKroku",
			a = { "bizuteria" },
			w = 330,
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
			a = { "karczmarz" },
			w = 330,
		},
		{
			f = "limitKroku",
			a = { "mistrz" },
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
			w = "ulepszenie",
		},
		{
			f = "nastepny",
			a = { "kowal", "zaklecie" },
			w = "kowal",
		},
		{
			f = "nastepny",
			a = { "ulepszenie", "ulepszenie" },
			w = "mag",
		},
		{
			f = "nastepny",
			a = { "ulepszenie", "pominiety" },
			w = "mag",
		},
		{
			f = "nastepny",
			a = { "mag", "zaklecie" },
			w = "bizuteria",
		},
		{
			f = "nastepny",
			a = { "mag", "pominiety" },
			w = "bizuteria",
		},
		{
			f = "nastepny",
			a = { "bizuteria", "sakwa" },
			w = "jajko",
		},
		{
			f = "nastepny",
			a = { "jajko", "wyklucie" },
			w = "zagroda",
		},
		{
			f = "nastepny",
			a = { "zagroda", "plansza" },
			w = "drzewko",
		},
		{
			f = "nastepny",
			a = { "drzewko", "drzewko" },
			w = "karczmarz",
		},
		{
			f = "nastepny",
			a = { "drzewko", "plansza" },
			w = "drzewko",
		},
		{
			f = "nastepny",
			a = { "karczmarz", "quest" },
			w = "mistrz",
		},
		{
			f = "nastepny",
			a = { "karczmarz", "rzut" },
			w = "karczmarz",
		},
		{
			f = "nastepny",
			a = { "mistrz", "rzut" },
			w = "koniec",
		},
		{
			f = "nastepny",
			a = { "mistrz", "quest" },
			w = "mistrz",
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
			w = 2,
		},
		{
			f = "wydatek",
			a = { "slime" },
			w = false,
		},
		{
			f = "numer",
			a = { "kowal" },
			w = 3,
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
			a = { "ulepszenie" },
			w = 4,
		},
		{
			f = "wydatek",
			a = { "ulepszenie" },
			w = {
				zrodlo = "Kuznia",
				cel = "ulepszenie",
			},
		},
		{
			f = "numer",
			a = { "mag" },
			w = 5,
		},
		{
			f = "wydatek",
			a = { "mag" },
			w = {
				zrodlo = "Kuznia",
				cel = "zaklecie",
			},
		},
		{
			f = "numer",
			a = { "bizuteria" },
			w = 6,
		},
		{
			f = "wydatek",
			a = { "bizuteria" },
			w = {
				zrodlo = "Bizuteria",
				cel = "sakwa",
			},
		},
		{
			f = "numer",
			a = { "jajko" },
			w = 7,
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
			w = 8,
		},
		{
			f = "wydatek",
			a = { "zagroda" },
			w = false,
		},
		{
			f = "numer",
			a = { "drzewko" },
			w = 9,
		},
		{
			f = "wydatek",
			a = { "drzewko" },
			w = false,
		},
		{
			f = "numer",
			a = { "karczmarz" },
			w = 10,
		},
		{
			f = "wydatek",
			a = { "karczmarz" },
			w = false,
		},
		{
			f = "numer",
			a = { "mistrz" },
			w = 11,
		},
		{
			f = "wydatek",
			a = { "mistrz" },
			w = {
				zrodlo = "MistrzGier",
				cel = "rzut",
			},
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
					rodzaj = "atrybut_kontenera",
					kontener = "Kuznia",
					atrybut = "OstatnieUlepszenie",
					zdarzenie = "ulepszenie",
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
					rodzaj = "atrybut_kontenera",
					kontener = "Kuznia",
					atrybut = "OstatnieUlepszenie",
					zdarzenie = "ulepszenie",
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
					rodzaj = "atrybut_kontenera",
					kontener = "Kuznia",
					atrybut = "OstatnieUlepszenie",
					zdarzenie = "ulepszenie",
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
					rodzaj = "atrybut_kontenera",
					kontener = "Kuznia",
					atrybut = "OstatnieUlepszenie",
					zdarzenie = "ulepszenie",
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
					rodzaj = "atrybut_gracza_zmiana",
					atrybut = "MistrzPole",
					bez_nil = true,
					zdarzenie = "rzut",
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
					rodzaj = "atrybut_gracza_zmiana",
					atrybut = "MistrzPole",
					bez_nil = true,
					zdarzenie = "rzut",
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
					rodzaj = "atrybut_gracza_zmiana",
					atrybut = "MistrzPole",
					bez_nil = true,
					zdarzenie = "rzut",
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
					rodzaj = "atrybut_gracza_zmiana",
					atrybut = "MistrzPole",
					bez_nil = true,
					zdarzenie = "rzut",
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
					rodzaj = "atrybut_gracza_zmiana",
					atrybut = "MistrzPole",
					bez_nil = true,
					zdarzenie = "rzut",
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
	},
	skrot = "37cd03e986e8",
}
