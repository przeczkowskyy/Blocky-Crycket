--[[
	DaneStrojow — WYGENEROWANE przez swiat/stroje_proba/dane.py (nie edytuj ręcznie), skrót 4db2f69a807d.
	Źródła: swiat/postacie/przedmioty.json, moduły bohaterów (cialo(), przedmioty()), ustawienia.json;
	przedmioty stopni (swiat/postacie/stopnie.py, sklep_przedmioty.json) w modułach DaneStrojowLas, DaneStrojowBagno, DaneStrojowDzungla — scalane na końcu.
	Bryła = { kształt (0 klocek, 1 kula, 2 walec, 3 klin, 4 narożnik), nazwa, x, y, z, rx, ry, rz, sx, sy, sz,
	          kolor, materiał (indeks w materialy), siatka ("" albo SpecialMesh) } — w układzie środka
	          części kości (kąty w radianach dla CFrame.fromOrientation).
	Kość = { nazwa, rodzic (0 = HumanoidRootPart), staw xyz, środek xyz, rozmiar xyz, nazwa stawu Motor6D }.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local D = {}
D.wersja = 1
D.skrot = "4db2f69a807d"
D.kontener = "StrojeProba"
D.atrybut = "StrojProba_"
D.dobor = "klasa"
D.spodnie = "czesc_zbroi"
D.sloty = {
	{ id = "Helmet", nazwa = "Hełm" },
	{ id = "Chest", nazwa = "Zbroja" },
	{ id = "Legs", nazwa = "Spodnie" },
	{ id = "Gloves", nazwa = "Rękawice" },
	{ id = "Boots", nazwa = "Buty" },
	{ id = "Belt", nazwa = "Pas" },
	{ id = "Weapon", nazwa = "Broń" },
	{ id = "OffHand", nazwa = "Druga ręka" },
	{ id = "Amulet", nazwa = "Amulet" },
	{ id = "Ring", nazwa = "Pierścień" },
	{ id = "Trinket", nazwa = "Talizman" },
}
D.slotyGry = { "Amulet", "Belt", "Boots", "Chest", "Gloves", "Helmet", "Ring", "Trinket", "Weapon" }
D.zestawyOkna = { "golas", "komplet" }
D.limit = 0.12
D.klipyPodgladu = { "spoczynek", "ruch", "atak", "blok", "unik", "trafienie", "upadek", "radosc" }
D.nazwyRuchow = {
	spoczynek = "Spoczynek",
	ruch = "Chód",
	atak = "Atak",
	blok = "Blok",
	unik = "Unik",
	trafienie = "Trafienie",
	upadek = "Upadek",
	radosc = "Radość",
	ciecie = "Cięcie",
	miazdzacy_cios = "Miażdżący cios",
	kamienna_skora = "Kamienna skóra",
	uderzenie_z_gory = "Uderzenie z góry",
	zatruta_strzala = "Zatruta strzała",
	skupienie = "Skupienie",
	kula_ognia = "Kula ognia",
	lodowy_pocisk = "Lodowy pocisk",
	bariera = "Bariera",
}
D.stojak = {
	w_grze = false,
	opis = "26.11.2026 (sprzątanie mapy, Karol): przymierzalni przy starym starcie (punkt niżej) już nie ma — gracz zaczyna w bazarze. w_grze = false: zbuduj.py jej nie stawia, KlientStrojow działa bez niej (bez okna i podglądu), a strój dalej zmienia serwer (Zdalne/ZmienStroj, haczyki kowala i prób) i widać go w walce. Gdzie w bazarze przebierać się od teraz — pytanie do Karola.",
	punkt = { 28.6, 0.8, -16.5 },
	promienie = { 24, 30, 36, 42 },
	kierunki = 16,
	omijaj = {},
	wolne = { 13, 9, 11 },
	roznica_wysokosci = 1.5,
	rzut_od = 12,
	rzut_dlugosc = 40,
	zapas_bez_spawnu = { 0, 0, 0 },
	podest_przed = 1.6,
	zasieg_podpowiedzi = 9,
	zasieg_okna = 16,
}
D.kamera = { fov = 50, odleglosc_na_wzrost = 4.4, odleglosc_min = 10, wysokosc_oka = 0.62, srodek_ekranu = 0.21, bok = 0 }
D.ui = {
	kolejnosc_wyswietlania = 15,
	okno_x = { 0.24, 0.76 },
	okno_y = { 0.47, 0.985 },
	okno_maks_px = { 860, 470 },
	tekst_ulamek = 0.034,
	tekst_min = 12,
	tekst_maks = 22,
	czcionka = "FredokaOne",
	kolory = {
		tlo = "2B2F3A",
		ramka = "F2C14E",
		pasek = "4A5163",
		przycisk = "3E7BE0",
		przycisk_wybrany = "F2C14E",
		tekst = "FFF6E0",
		tekst_ciemny = "17121F",
		blad = "E5533D",
		ok = "8CE865",
	},
}
D.teksty = {
	tytul = "PRZYMIERZALNIA — próba (okno tymczasowe)",
	podpowiedz_akcja = "Przymierz strój",
	podpowiedz_obiekt = "Przymierzalnia (próba)",
	tablica = "PRZYMIERZALNIA\n(próba stroju)",
	brak = "— nic —",
	dawny = "Dawny wygląd",
	zestaw_golas = "Goły",
	zestaw_komplet = "Komplet",
	ruch = "Ruch",
	zagraj = "Graj",
	wszystkie = "Wszystkie",
	zamknij = "X",
	zmiana_ok = "Założone — tak wyjdziesz do następnej walki.",
	dawny_ok = "Przywrócono dawny wygląd.",
	odmowa = "Tego nie da się teraz założyć.",
	za_szybko = "Chwileczkę…",
	brak_walki = "Podgląd bez ruchu.",
}
D.materialy = { { "SmoothPlastic", 0 }, { "SmoothPlastic", 0.14 }, { "SmoothPlastic", 0 }, { "Metal", 0 }, { "Neon", 0 } }
D.kolejnoscKlas = { "wojownik", "zwiadowca", "mag" }
D.modulyStopni = { { id = "las", modul = "DaneStrojowLas" }, { id = "bagno", modul = "DaneStrojowBagno" }, { id = "dzungla", modul = "DaneStrojowDzungla" } }
D.brakStopni = {}
D.klasy = {}
D.klasy["wojownik"] = {
	klucz = "wojownik",
	nazwa = "Wojownik",
	model = "rycerz",
	cialo = "czlowiek",
	odniesienie = { "rycerz_helm", "rycerz_zbroja", "rycerz_nogawice", "rycerz_pas", "rycerz_rekawice", "rycerz_buty", "rycerz_miecz", "rycerz_tarcza" },
	przedmioty = { "rycerz_helm", "rycerz_zbroja", "rycerz_nogawice", "rycerz_pas", "rycerz_rekawice", "rycerz_buty", "rycerz_miecz", "rycerz_tarcza" },
	zestawy = {
		{ id = "golas", nazwa = "goły (ciało bazowe)", przedmioty = {} },
		{
			id = "pelny",
			nazwa = "pełny strój",
			przedmioty = { "rycerz_helm", "rycerz_zbroja", "rycerz_nogawice", "rycerz_pas", "rycerz_rekawice", "rycerz_buty", "rycerz_miecz" },
		},
		{
			id = "bojowy",
			nazwa = "pełny strój z tarczą",
			przedmioty = { "rycerz_helm", "rycerz_zbroja", "rycerz_nogawice", "rycerz_pas", "rycerz_rekawice", "rycerz_buty", "rycerz_miecz", "rycerz_tarcza" },
		},
		{ id = "lekki", nazwa = "zbroja bez hełmu i rękawic", przedmioty = { "rycerz_zbroja", "rycerz_nogawice", "rycerz_buty", "rycerz_miecz" } },
		{ id = "helm_i_miecz", nazwa = "sam hełm i miecz", przedmioty = { "rycerz_helm", "rycerz_miecz" } },
		{
			id = "komplet",
			nazwa = "komplet (wygląd z walki)",
			przedmioty = { "rycerz_helm", "rycerz_zbroja", "rycerz_nogawice", "rycerz_pas", "rycerz_rekawice", "rycerz_buty", "rycerz_miecz", "rycerz_tarcza" },
		},
		{
			id = "las",
			nazwa = "komplet leśny",
			przedmioty = {
				"rycerz_las_helm",
				"rycerz_las_zbroja",
				"rycerz_las_nogawice",
				"rycerz_las_pas",
				"rycerz_las_rekawice",
				"rycerz_las_buty",
				"rycerz_las_miecz",
				"rycerz_las_tarcza",
			},
		},
		{
			id = "bagno",
			nazwa = "komplet bagienny",
			przedmioty = {
				"rycerz_bagno_helm",
				"rycerz_bagno_zbroja",
				"rycerz_bagno_nogawice",
				"rycerz_bagno_pas",
				"rycerz_bagno_rekawice",
				"rycerz_bagno_buty",
				"rycerz_bagno_miecz",
				"rycerz_bagno_tarcza",
			},
		},
		{
			id = "dzungla",
			nazwa = "komplet Dżungli",
			przedmioty = {
				"rycerz_dzungla_helm",
				"rycerz_dzungla_zbroja",
				"rycerz_dzungla_nogawice",
				"rycerz_dzungla_pas",
				"rycerz_dzungla_rekawice",
				"rycerz_dzungla_buty",
				"rycerz_dzungla_miecz",
				"rycerz_dzungla_tarcza",
			},
		},
	},
	wysokosc = 5.71,
	szerokosc = 4.972,
	hrp = { 0, 1.9, 0 },
	stopnie = {
		{
			id = "las",
			nazwa = "leśny",
			przedmioty = {
				"rycerz_las_helm",
				"rycerz_las_zbroja",
				"rycerz_las_nogawice",
				"rycerz_las_pas",
				"rycerz_las_rekawice",
				"rycerz_las_buty",
				"rycerz_las_miecz",
				"rycerz_las_tarcza",
			},
		},
		{
			id = "bagno",
			nazwa = "bagienny",
			przedmioty = {
				"rycerz_bagno_helm",
				"rycerz_bagno_zbroja",
				"rycerz_bagno_nogawice",
				"rycerz_bagno_pas",
				"rycerz_bagno_rekawice",
				"rycerz_bagno_buty",
				"rycerz_bagno_miecz",
				"rycerz_bagno_tarcza",
			},
		},
		{
			id = "dzungla",
			nazwa = "Dżungli",
			przedmioty = {
				"rycerz_dzungla_helm",
				"rycerz_dzungla_zbroja",
				"rycerz_dzungla_nogawice",
				"rycerz_dzungla_pas",
				"rycerz_dzungla_rekawice",
				"rycerz_dzungla_buty",
				"rycerz_dzungla_miecz",
				"rycerz_dzungla_tarcza",
			},
		},
		{
			id = "pula",
			nazwa = "broń Lv 1–10",
			przedmioty = {
				"kot_rycerz_kamien_na_kijku",
				"kot_rycerz_podworkowy_miecz",
				"tarcza_wieko_beczki",
				"klasyk_rycerz_miecz",
				"klasyk_rycerz_tarcza",
				"kot_rycerz_targowy_miecz",
				"tarcza_szalka_wagi",
				"klasyk_rycerz_las_tarcza",
				"kot_rycerz_kuchenny_miecz",
				"tarcza_pokrywka_garnka",
				"klasyk_rycerz_las_miecz",
				"kot_rycerz_mleczarz_miecz",
				"tarcza_dno_banki",
				"las_epik_troll",
				"kot_rycerz_giermek_miecz",
				"las_legenda_straznik",
				"tarcza_giermka",
				"bagno_miecz_z_wiosla",
				"tarcza_kolo_ratunkowe",
				"bagno_miecz_z_huby",
				"klasyk_rycerz_bagno_miecz",
				"klasyk_rycerz_bagno_tarcza",
				"tarcza_kapelusz_muchomora",
				"bagno_komarza_szpada",
				"tarcza_packa_na_muchy",
				"lionheart_bron",
				"lionheart_tarcza",
				"bagno_zebata_szabla",
				"tarcza_pancerz_klodoklapa",
				"legenda_krol_topieli",
				"tarcza_muszla_przyplywu",
				"dzungla_maczeta_turysty",
				"klasyk_rycerz_dzungla_tarcza",
				"tarcza_parasol_plazowy",
				"dzungla_ananasowy_miecz",
				"klasyk_rycerz_dzungla_miecz",
				"tarcza_plaster_ananasa",
				"dzungla_pierzasta_szabla",
				"tarcza_kolo_sterowe",
				"dzungla_ostrze_slonca",
				"legenda_pancernik",
				"tarcza_skrzydlo_smoka",
				"tarcza_ster_okretu",
				"tarcza_zwiniety_pancernik",
				"unique_kapitan",
				"unique_smok",
				"pustynia_zwykly_piaskownica",
				"tarcza_sito",
				"pustynia_zwykly_kaktus",
				"tarcza_lisc_opuncji",
				"pustynia_rzadki_karawana",
				"tarcza_straznik_karawany",
				"pustynia_epik_skarabeusz",
				"tarcza_zwiniety_skarabeusz",
				"pustynia_legenda_klepsydra",
				"tarcza_zegar_sloneczny",
				"gory_zwykly_narciarz",
				"tarcza_sanki_talerz",
				"gory_zwykly_baca",
				"tarcza_krazek_sera",
				"gory_rzadki_ratownik",
				"tarcza_lopata_lawinowa",
				"gory_epik_dzwonnik",
				"tarcza_zwiniety_rog",
				"gory_legenda_pasterz",
				"tarcza_mur_kopczykow",
				"kot_rycerz_podworkowy_buty",
				"kot_rycerz_podworkowy_helm",
				"kot_rycerz_podworkowy_pas",
				"kot_rycerz_podworkowy_rekawice",
				"kot_rycerz_podworkowy_zbroja",
				"kot_rycerz_targowy_buty",
				"kot_rycerz_targowy_helm",
				"kot_rycerz_targowy_pas",
				"kot_rycerz_targowy_rekawice",
				"kot_rycerz_targowy_zbroja",
				"kot_rycerz_kuchenny_buty",
				"kot_rycerz_kuchenny_helm",
				"kot_rycerz_kuchenny_pas",
				"kot_rycerz_kuchenny_rekawice",
				"kot_rycerz_kuchenny_zbroja",
				"kot_rycerz_mleczarz_buty",
				"kot_rycerz_mleczarz_helm",
				"kot_rycerz_mleczarz_pas",
				"kot_rycerz_mleczarz_rekawice",
				"kot_rycerz_mleczarz_zbroja",
				"kot_rycerz_giermek_buty",
				"kot_rycerz_giermek_helm",
				"kot_rycerz_giermek_pas",
				"kot_rycerz_giermek_rekawice",
				"kot_rycerz_giermek_zbroja",
			},
		},
	},
}
D.klasy["wojownik"].kosci = {
	{"LowerTorso",0,0,1.9,0,0,2.1,0,2.2,0.4,1.2,"Root"},
	{"UpperTorso",1,0,2.3,0,0,3.05,0,2.2,1.5,1.2,"Waist"},
	{"Head",2,0,3.8,0,0,4.55,0,1.6,1.5,1.45,"Neck"},
	{"LeftUpperArm",2,-1.575,3.55,0,-1.575,3.325,0,0.95,0.95,0.95,"LeftShoulder"},
	{"LeftLowerArm",4,-1.575,2.85,0,-1.575,2.475,0,0.95,0.75,0.95,"LeftElbow"},
	{"LeftHand",5,-1.575,2.1,0,-1.575,1.925,0,0.9,0.35,0.9,"LeftWrist"},
	{"LeftUpperLeg",1,-0.55,1.9,0,-0.55,1.5,0,1.05,0.8,1.05,"LeftHip"},
	{"LeftLowerLeg",7,-0.55,1.1,0,-0.55,0.725,0,1.05,0.75,1.05,"LeftKnee"},
	{"LeftFoot",8,-0.55,0.35,0,-0.55,0.175,-0.15,1.05,0.35,1.35,"LeftAnkle"},
	{"RightUpperArm",2,1.575,3.55,0,1.575,3.325,0,0.95,0.95,0.95,"RightShoulder"},
	{"RightLowerArm",10,1.575,2.85,0,1.575,2.475,0,0.95,0.75,0.95,"RightElbow"},
	{"RightHand",11,1.575,2.1,0,1.575,1.925,0,0.9,0.35,0.9,"RightWrist"},
	{"RightUpperLeg",1,0.55,1.9,0,0.55,1.5,0,1.05,0.8,1.05,"RightHip"},
	{"RightLowerLeg",13,0.55,1.1,0,0.55,0.725,0,1.05,0.75,1.05,"RightKnee"},
	{"RightFoot",14,0.55,0.35,0,0.55,0.175,-0.15,1.05,0.35,1.35,"RightAnkle"},
}
D.klasy["wojownik"].zaczepy = {
	{"FaceCenterAttachment",3,0,0,0,0,0,0},
	{"FaceFrontAttachment",3,0,0,-0.725,0,0,0},
	{"HatAttachment",3,0,0.75,0,0,0,0},
	{"HairAttachment",3,0,0.75,0,0,0,0},
	{"NeckAttachment",2,0,0.75,0,0,0,0},
	{"BodyFrontAttachment",2,0,0,-0.6,0,0,0},
	{"BodyBackAttachment",2,0,0,0.6,0,0,0},
	{"LeftCollarAttachment",2,-1.1,0.75,0,0,0,0},
	{"RightCollarAttachment",2,1.1,0.75,0,0,0,0},
	{"WaistCenterAttachment",1,0,0,0,0,0,0},
	{"WaistFrontAttachment",1,0,0,-0.6,0,0,0},
	{"WaistBackAttachment",1,0,0,0.6,0,0,0},
	{"LeftShoulderAttachment",4,0,0.475,0,0,0,0},
	{"LeftGripAttachment",6,0,0,0,-1.5708,0,0},
	{"LeftFootAttachment",9,0,-0.175,0,0,0,0},
	{"RightShoulderAttachment",10,0,0.475,0,0,0,0},
	{"RightGripAttachment",12,0,0,0,-1.5708,0,0},
	{"RightFootAttachment",15,0,-0.175,0,0,0,0},
}
D.klasy["wojownik"].golas = {
	{ kosc = "LowerTorso", czesci = {
		{0,"LowerTorso",0,0,0,0,3.14159,0,2.2,0.4,1.2,"2C6BE0",1,""},
		{0,"Sciagacz",0,0.12,0,0,3.14159,0,2.22,0.14,1.22,"1F4A9E",3,""},
		{0,"Troczek",-0.08,0,-0.63,0,3.14159,0.17453,0.06,0.2,0.03,"EDE3CC",3,""},
		{0,"Troczek",0.08,0,-0.63,0,3.14159,-0.17453,0.06,0.2,0.03,"EDE3CC",3,""},
	} },
	{ kosc = "UpperTorso", czesci = {
		{0,"UpperTorso",0,0,0,0,3.14159,0,2.2,1.5,1.2,"EDE3CC",1,""},
		{3,"Dekolt obszycie",0.155,0.53,-0.61,0,-1.5708,3.14159,0.03,0.44,0.31,"D3C4A2",3,""},
		{3,"Dekolt obszycie 2",-0.155,0.53,-0.61,0,1.5708,3.14159,0.03,0.44,0.31,"D3C4A2",3,""},
		{3,"Dekolt",0.11,0.58,-0.62,0,-1.5708,3.14159,0.03,0.34,0.22,"F5C9A0",3,""},
		{3,"Dekolt 2",-0.11,0.58,-0.62,0,1.5708,3.14159,0.03,0.34,0.22,"F5C9A0",3,""},
		{0,"Sznurek",0,0.39,-0.635,0,3.14159,0.48869,0.2,0.04,0.03,"8B5A2B",3,""},
		{0,"Sznurek",0,0.39,-0.635,0,3.14159,-0.48869,0.2,0.04,0.03,"8B5A2B",3,""},
		{0,"Lata",-0.58,-0.3,-0.615,0,3.14159,0.13963,0.32,0.3,0.03,"D3C4A2",3,""},
		{0,"Rabek koszuli",0,-0.68,0,0,3.14159,0,2.24,0.12,1.24,"D3C4A2",3,""},
	} },
	{ kosc = "Head", czesci = {
		{0,"Head",0,0,0,0,3.14159,0,1.6,1.5,1.45,"F5C9A0",1,""},
		{0,"Oko L",-0.27,0.1,-0.745,0,3.14159,0,0.2,0.3,0.08,"1B1625",2,""},
		{0,"Blysk L",-0.23,0.18,-0.795,0,3.14159,0,0.08,0.09,0.04,"F4F1EA",1,""},
		{0,"Brew L",-0.28,0.33,-0.755,0,3.14159,0.12217,0.38,0.13,0.1,"5E3A1A",3,""},
		{0,"Rumieniec L",-0.5,-0.17,-0.735,0,3.14159,0,0.14,0.08,0.04,"F08F8F",3,""},
		{0,"Oko P",0.27,0.1,-0.745,0,3.14159,0,0.2,0.3,0.08,"1B1625",2,""},
		{0,"Blysk P",0.31,0.18,-0.795,0,3.14159,0,0.08,0.09,0.04,"F4F1EA",1,""},
		{0,"Brew P",0.28,0.33,-0.755,0,3.14159,-0.12217,0.38,0.13,0.1,"5E3A1A",3,""},
		{0,"Rumieniec P",0.5,-0.17,-0.735,0,3.14159,0,0.14,0.08,0.04,"F08F8F",3,""},
		{0,"Nos",0,-0.04,-0.775,0,3.14159,0,0.2,0.2,0.12,"D9A27A",3,""},
		{0,"Usta",0,-0.38,-0.745,0,3.14159,0,0.9,0.22,0.06,"1B1625",1,""},
		{0,"Zeby",0,-0.33,-0.775,0,3.14159,0,0.78,0.1,0.04,"F4F1EA",1,""},
		{0,"Jezyk",0,-0.45,-0.765,0,3.14159,0,0.36,0.07,0.04,"D9534A",3,""},
		{0,"Kacik L",-0.47,-0.3,-0.745,0,3.14159,0.61087,0.12,0.2,0.06,"1B1625",1,""},
		{0,"Kacik P",0.47,-0.3,-0.745,0,3.14159,-0.61087,0.12,0.2,0.06,"1B1625",1,""},
		{0,"Podbrodek",0,-0.58,-0.745,0,3.14159,0,0.3,0.06,0.04,"D9A27A",3,""},
	} },
	{ kosc = "LeftUpperArm", czesci = {
		{0,"LeftUpperArm",0,0,0,0,3.14159,0,0.95,0.95,0.95,"F5C9A0",1,""},
		{0,"Rekaw",0,0.235,0,0,3.14159,0,0.99,0.52,0.99,"EDE3CC",3,""},
		{0,"Rekaw rabek",0,-0.075,0,0,3.14159,0,0.99,0.1,0.99,"D3C4A2",3,""},
	} },
	{ kosc = "LeftLowerArm", czesci = {
		{0,"LeftLowerArm",0,0,0,0,3.14159,0,0.95,0.75,0.95,"F5C9A0",1,""},
	} },
	{ kosc = "LeftHand", czesci = {
		{0,"LeftHand",0,0,0,0,3.14159,0,0.9,0.35,0.9,"F5C9A0",1,""},
	} },
	{ kosc = "LeftUpperLeg", czesci = {
		{0,"LeftUpperLeg",0,0,0,0,3.14159,0,1.05,0.8,1.05,"F5C9A0",1,""},
		{0,"Nogawka",0,0.18,0,0,3.14159,0,1.07,0.48,1.07,"2C6BE0",3,""},
		{0,"Nogawka rabek",0,-0.1,0,0,3.14159,0,1.09,0.08,1.09,"1F4A9E",3,""},
	} },
	{ kosc = "LeftLowerLeg", czesci = {
		{0,"LeftLowerLeg",0,0,0,0,3.14159,0,1.05,0.75,1.05,"F5C9A0",1,""},
	} },
	{ kosc = "LeftFoot", czesci = {
		{0,"LeftFoot",0,0,0,0,3.14159,0,1.05,0.35,1.35,"F5C9A0",1,""},
		{0,"Palec",0.3,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
		{0,"Palec",0,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
		{0,"Palec",-0.3,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
	} },
	{ kosc = "RightUpperArm", czesci = {
		{0,"RightUpperArm",0,0,0,0,3.14159,0,0.95,0.95,0.95,"F5C9A0",1,""},
		{0,"Rekaw",0,0.235,0,0,3.14159,0,0.99,0.52,0.99,"EDE3CC",3,""},
		{0,"Rekaw rabek",0,-0.075,0,0,3.14159,0,0.99,0.1,0.99,"D3C4A2",3,""},
	} },
	{ kosc = "RightLowerArm", czesci = {
		{0,"RightLowerArm",0,0,0,0,3.14159,0,0.95,0.75,0.95,"F5C9A0",1,""},
	} },
	{ kosc = "RightHand", czesci = {
		{0,"RightHand",0,0,0,0,3.14159,0,0.9,0.35,0.9,"F5C9A0",1,""},
	} },
	{ kosc = "RightUpperLeg", czesci = {
		{0,"RightUpperLeg",0,0,0,0,3.14159,0,1.05,0.8,1.05,"F5C9A0",1,""},
		{0,"Nogawka",0,0.18,0,0,3.14159,0,1.07,0.48,1.07,"2C6BE0",3,""},
		{0,"Nogawka rabek",0,-0.1,0,0,3.14159,0,1.09,0.08,1.09,"1F4A9E",3,""},
	} },
	{ kosc = "RightLowerLeg", czesci = {
		{0,"RightLowerLeg",0,0,0,0,3.14159,0,1.05,0.75,1.05,"F5C9A0",1,""},
	} },
	{ kosc = "RightFoot", czesci = {
		{0,"RightFoot",0,0,0,0,3.14159,0,1.05,0.35,1.35,"F5C9A0",1,""},
		{0,"Palec",0.3,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
		{0,"Palec",0,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
		{0,"Palec",-0.3,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
	} },
}
D.klasy["wojownik"].akcesoria = {
	{ id = "rycerz_wlosy", znacznik = "Wlosy", kosc = "Head", czesci = {
		{0,"Czupryna",0,0.83,0.035,0,3.14159,0,1.7,0.2,1.56,"7A4A24",3,""},
		{0,"Tyl",0,0.33,0.765,0,3.14159,0,1.7,0.86,0.1,"7A4A24",3,""},
		{0,"Bok L",-0.825,0.45,0.12,0,3.14159,0,0.06,0.62,1.12,"7A4A24",3,""},
		{0,"Baczek L",-0.825,0.09,-0.365,0,3.14159,0,0.06,0.3,0.16,"5A3519",3,""},
		{0,"Bok P",0.825,0.45,0.12,0,3.14159,0,0.06,0.62,1.12,"7A4A24",3,""},
		{0,"Baczek P",0.825,0.09,-0.365,0,3.14159,0,0.06,0.3,0.16,"5A3519",3,""},
		{0,"Grzywka",0,0.67,-0.745,0,3.14159,0,1.66,0.16,0.06,"7A4A24",3,""},
		{3,"Kosmyk",-0.4914,0.5744,-0.755,-0.17453,-1.5708,-3.14159,0.06,0.2,0.18,"7A4A24",3,""},
		{3,"Kosmyk 2",-0.6686,0.6056,-0.755,0.17453,1.5708,-3.14159,0.06,0.2,0.18,"7A4A24",3,""},
		{3,"Kosmyk",-0.0966,0.5518,-0.755,-0.17453,-1.5708,-3.14159,0.06,0.24,0.21,"7A4A24",3,""},
		{3,"Kosmyk 2",-0.3034,0.5882,-0.755,0.17453,1.5708,-3.14159,0.06,0.24,0.21,"7A4A24",3,""},
		{3,"Kosmyk",0.2985,0.5626,-0.755,-0.17453,-1.5708,-3.14159,0.06,0.22,0.2,"7A4A24",3,""},
		{3,"Kosmyk 2",0.1015,0.5974,-0.755,0.17453,1.5708,-3.14159,0.06,0.22,0.2,"7A4A24",3,""},
		{3,"Kosmyk",0.6637,0.5852,-0.755,-0.17453,-1.5708,-3.14159,0.06,0.18,0.17,"7A4A24",3,""},
		{3,"Kosmyk 2",0.4963,0.6148,-0.755,0.17453,1.5708,-3.14159,0.06,0.18,0.17,"7A4A24",3,""},
		{4,"Czub",0.1175,1.0558,-0.3245,-0.23216,-1.4939,-0.32313,0.17,0.26,0.17,"5A3519",3,""},
		{4,"Czub 2",0.2825,1.0167,-0.3372,-0.31416,3.14159,0.24435,0.17,0.26,0.17,"5A3519",3,""},
		{4,"Czub 3",0.1175,1.0033,-0.1628,0.31416,0,-0.24435,0.17,0.26,0.17,"5A3519",3,""},
		{4,"Czub 4",0.2825,0.9642,-0.1755,0.23216,1.64769,0.32313,0.17,0.26,0.17,"5A3519",3,""},
	} },
}
D.klasy["zwiadowca"] = {
	klucz = "zwiadowca",
	nazwa = "Zwiadowca",
	model = "zwiadowca",
	cialo = "czlowiek",
	odniesienie = {
		"zwiadowca_kaptur",
		"zwiadowca_kurtka",
		"zwiadowca_spodnie",
		"zwiadowca_pas",
		"zwiadowca_rekawice",
		"zwiadowca_buty",
		"zwiadowca_luk",
		"zwiadowca_sztylet",
	},
	przedmioty = {
		"zwiadowca_kaptur",
		"zwiadowca_kurtka",
		"zwiadowca_spodnie",
		"zwiadowca_pas",
		"zwiadowca_rekawice",
		"zwiadowca_buty",
		"zwiadowca_luk",
		"zwiadowca_sztylet",
	},
	zestawy = {
		{ id = "golas", nazwa = "goły (ciało bazowe)", przedmioty = {} },
		{
			id = "pelny",
			nazwa = "pełny strój",
			przedmioty = {
				"zwiadowca_kaptur",
				"zwiadowca_kurtka",
				"zwiadowca_spodnie",
				"zwiadowca_pas",
				"zwiadowca_rekawice",
				"zwiadowca_buty",
				"zwiadowca_luk",
				"zwiadowca_sztylet",
			},
		},
		{
			id = "bez_kaptura",
			nazwa = "bez kaptura i peleryny",
			przedmioty = { "zwiadowca_kurtka", "zwiadowca_spodnie", "zwiadowca_pas", "zwiadowca_rekawice", "zwiadowca_buty", "zwiadowca_luk", "zwiadowca_sztylet" },
		},
		{ id = "lekki", nazwa = "kirys, buty i łuk", przedmioty = { "zwiadowca_kurtka", "zwiadowca_spodnie", "zwiadowca_buty", "zwiadowca_luk" } },
		{ id = "kaptur_i_sztylet", nazwa = "sam kaptur i sztylet", przedmioty = { "zwiadowca_kaptur", "zwiadowca_sztylet" } },
		{
			id = "komplet",
			nazwa = "komplet (wygląd z walki)",
			przedmioty = {
				"zwiadowca_kaptur",
				"zwiadowca_kurtka",
				"zwiadowca_spodnie",
				"zwiadowca_pas",
				"zwiadowca_rekawice",
				"zwiadowca_buty",
				"zwiadowca_luk",
				"zwiadowca_sztylet",
			},
		},
		{
			id = "las",
			nazwa = "komplet leśny",
			przedmioty = {
				"zwiadowca_las_kaptur",
				"zwiadowca_las_kurtka",
				"zwiadowca_las_spodnie",
				"zwiadowca_las_pas",
				"zwiadowca_las_rekawice",
				"zwiadowca_las_buty",
				"zwiadowca_las_luk",
				"zwiadowca_las_sztylet",
			},
		},
		{
			id = "bagno",
			nazwa = "komplet bagienny",
			przedmioty = {
				"zwiadowca_bagno_kaptur",
				"zwiadowca_bagno_kurtka",
				"zwiadowca_bagno_spodnie",
				"zwiadowca_bagno_pas",
				"zwiadowca_bagno_rekawice",
				"zwiadowca_bagno_buty",
				"zwiadowca_bagno_luk",
				"zwiadowca_bagno_sztylet",
			},
		},
		{
			id = "dzungla",
			nazwa = "komplet Dżungli",
			przedmioty = {
				"zwiadowca_dzungla_kaptur",
				"zwiadowca_dzungla_kurtka",
				"zwiadowca_dzungla_spodnie",
				"zwiadowca_dzungla_pas",
				"zwiadowca_dzungla_rekawice",
				"zwiadowca_dzungla_buty",
				"zwiadowca_dzungla_luk",
				"zwiadowca_dzungla_sztylet",
			},
		},
	},
	wysokosc = 5.947,
	szerokosc = 4.247,
	hrp = { 0, 1.9, 0 },
	stopnie = {
		{
			id = "las",
			nazwa = "leśny",
			przedmioty = {
				"zwiadowca_las_kaptur",
				"zwiadowca_las_kurtka",
				"zwiadowca_las_spodnie",
				"zwiadowca_las_pas",
				"zwiadowca_las_rekawice",
				"zwiadowca_las_buty",
				"zwiadowca_las_luk",
				"zwiadowca_las_sztylet",
			},
		},
		{
			id = "bagno",
			nazwa = "bagienny",
			przedmioty = {
				"zwiadowca_bagno_kaptur",
				"zwiadowca_bagno_kurtka",
				"zwiadowca_bagno_spodnie",
				"zwiadowca_bagno_pas",
				"zwiadowca_bagno_rekawice",
				"zwiadowca_bagno_buty",
				"zwiadowca_bagno_luk",
				"zwiadowca_bagno_sztylet",
			},
		},
		{
			id = "dzungla",
			nazwa = "Dżungli",
			przedmioty = {
				"zwiadowca_dzungla_kaptur",
				"zwiadowca_dzungla_kurtka",
				"zwiadowca_dzungla_spodnie",
				"zwiadowca_dzungla_pas",
				"zwiadowca_dzungla_rekawice",
				"zwiadowca_dzungla_buty",
				"zwiadowca_dzungla_luk",
				"zwiadowca_dzungla_sztylet",
			},
		},
		{
			id = "pula",
			nazwa = "broń Lv 1–10",
			przedmioty = {
				"klasyk_zwiadowca_sztylet",
				"zwiad_proca_z_galezi",
				"klasyk_zwiadowca_luk",
				"zwiad_luk_z_wieszaka",
				"klasyk_zwiadowca_las_luk",
				"zwiad_noz_do_masla",
				"klasyk_zwiadowca_las_sztylet",
				"zwiad_sztylet_z_szyszki",
				"las_epik_wilk",
				"las_legenda_jelen",
				"zwiad_luk_tropiciela",
				"bagno_proca_z_drewna",
				"klasyk_zwiadowca_bagno_luk",
				"bagno_trzcinowy_luk",
				"klasyk_zwiadowca_bagno_sztylet",
				"bagno_luk_wazki",
				"kitsune_bron",
				"bagno_luk_rechotka",
				"legenda_lowca_ognikow",
				"dzungla_luk_z_mapa",
				"klasyk_zwiadowca_dzungla_luk",
				"dzungla_bananowy_luk",
				"klasyk_zwiadowca_dzungla_sztylet",
				"dzungla_teczowy_luk",
				"dzungla_luk_jaguara",
				"legenda_jaguar",
				"unique_kosmokot",
				"unique_ninja",
				"pustynia_zwykly_latawiec",
				"pustynia_zwykly_daktyle",
				"pustynia_rzadki_wydmy",
				"pustynia_epik_cierniogon",
				"pustynia_legenda_sfinks",
				"gory_zwykly_deskarz",
				"gory_zwykly_jodlujacy",
				"gory_rzadki_wspinacz",
				"gory_epik_skalnik",
				"gory_legenda_yeti",
				"zwiad_kaptur_z_worka",
				"zwiad_kurtka_z_kory",
				"zwiad_pasek_z_pnacza",
				"zwiad_rekawiczki_bez_palcow",
				"zwiad_trampki_wiewiorki",
				"zwiad_czapka_grzybiarza",
				"zwiad_kamizelka_z_kieszeniami",
				"zwiad_lapcie_z_lyka",
				"zwiad_pas_zbieracza",
				"zwiad_rekawice_zbieracza_jagod",
				"zwiad_kubrak_drwala",
				"zwiad_mokasyny_z_lisci",
				"zwiad_opaska_z_lopianu",
				"zwiad_opaski_lucznika",
				"zwiad_pas_z_szyszkami",
				"zwiad_buty_klusownika",
				"zwiad_kaptur_klusownika",
				"zwiad_pas_klusownika",
				"zwiad_plaszcz_z_mchu",
				"zwiad_rekawice_z_pajeczyny",
				"tropiciel_buty",
				"tropiciel_kaftan",
				"tropiciel_kaptur",
				"tropiciel_karwasze",
				"tropiciel_pas",
			},
		},
	},
}
D.klasy["zwiadowca"].kosci = {
	{"LowerTorso",0,0,1.9,0,0,2.1,0,2.2,0.4,1.2,"Root"},
	{"UpperTorso",1,0,2.3,0,0,3.05,0,2.2,1.5,1.2,"Waist"},
	{"Head",2,0,3.8,0,0,4.55,0,1.6,1.5,1.45,"Neck"},
	{"LeftUpperArm",2,-1.575,3.55,0,-1.575,3.325,0,0.95,0.95,0.95,"LeftShoulder"},
	{"LeftLowerArm",4,-1.575,2.85,0,-1.575,2.475,0,0.95,0.75,0.95,"LeftElbow"},
	{"LeftHand",5,-1.575,2.1,0,-1.575,1.925,0,0.9,0.35,0.9,"LeftWrist"},
	{"LeftUpperLeg",1,-0.55,1.9,0,-0.55,1.5,0,1.05,0.8,1.05,"LeftHip"},
	{"LeftLowerLeg",7,-0.55,1.1,0,-0.55,0.725,0,1.05,0.75,1.05,"LeftKnee"},
	{"LeftFoot",8,-0.55,0.35,0,-0.55,0.175,-0.15,1.05,0.35,1.35,"LeftAnkle"},
	{"RightUpperArm",2,1.575,3.55,0,1.575,3.325,0,0.95,0.95,0.95,"RightShoulder"},
	{"RightLowerArm",10,1.575,2.85,0,1.575,2.475,0,0.95,0.75,0.95,"RightElbow"},
	{"RightHand",11,1.575,2.1,0,1.575,1.925,0,0.9,0.35,0.9,"RightWrist"},
	{"RightUpperLeg",1,0.55,1.9,0,0.55,1.5,0,1.05,0.8,1.05,"RightHip"},
	{"RightLowerLeg",13,0.55,1.1,0,0.55,0.725,0,1.05,0.75,1.05,"RightKnee"},
	{"RightFoot",14,0.55,0.35,0,0.55,0.175,-0.15,1.05,0.35,1.35,"RightAnkle"},
}
D.klasy["zwiadowca"].zaczepy = {
	{"FaceCenterAttachment",3,0,0,0,0,0,0},
	{"FaceFrontAttachment",3,0,0,-0.725,0,0,0},
	{"HatAttachment",3,0,0.75,0,0,0,0},
	{"HairAttachment",3,0,0.75,0,0,0,0},
	{"NeckAttachment",2,0,0.75,0,0,0,0},
	{"BodyFrontAttachment",2,0,0,-0.6,0,0,0},
	{"BodyBackAttachment",2,0,0,0.6,0,0,0},
	{"LeftCollarAttachment",2,-1.1,0.75,0,0,0,0},
	{"RightCollarAttachment",2,1.1,0.75,0,0,0,0},
	{"WaistCenterAttachment",1,0,0,0,0,0,0},
	{"WaistFrontAttachment",1,0,0,-0.6,0,0,0},
	{"WaistBackAttachment",1,0,0,0.6,0,0,0},
	{"LeftShoulderAttachment",4,0,0.475,0,0,0,0},
	{"LeftGripAttachment",6,0,0,0,-1.5708,0,0},
	{"LeftFootAttachment",9,0,-0.175,0,0,0,0},
	{"RightShoulderAttachment",10,0,0.475,0,0,0,0},
	{"RightGripAttachment",12,0,0,0,-1.5708,0,0},
	{"RightFootAttachment",15,0,-0.175,0,0,0,0},
}
D.klasy["zwiadowca"].golas = {
	{ kosc = "Head", czesci = {
		{0,"Twarz",0,0,0,0,3.14159,0,1.6,1.5,1.45,"F5C9A0",1,""},
		{0,"Oko L",-0.3,0,-0.745,0,3.14159,0,0.26,0.4,0.06,"1B1625",2,""},
		{0,"Blysk L",-0.25,0.1,-0.78,0,3.14159,0,0.1,0.12,0.03,"F4F1EA",1,""},
		{0,"Blysk maly L",-0.36,-0.1,-0.78,0,3.14159,0,0.05,0.05,0.03,"F4F1EA",1,""},
		{0,"Rumieniec L",-0.5,-0.22,-0.735,0,3.14159,0,0.16,0.08,0.03,"F08F8F",3,""},
		{0,"Pieg L0",-0.34,-0.08,-0.737,0,3.14159,0,0.06,0.06,0.03,"C7835A",3,""},
		{0,"Pieg L1",-0.46,-0.13,-0.737,0,3.14159,0,0.06,0.06,0.03,"C7835A",3,""},
		{0,"Oko P",0.3,0,-0.745,0,3.14159,0,0.26,0.4,0.06,"1B1625",2,""},
		{0,"Blysk P",0.35,0.1,-0.78,0,3.14159,0,0.1,0.12,0.03,"F4F1EA",1,""},
		{0,"Blysk maly P",0.24,-0.1,-0.78,0,3.14159,0,0.05,0.05,0.03,"F4F1EA",1,""},
		{0,"Rumieniec P",0.5,-0.22,-0.735,0,3.14159,0,0.16,0.08,0.03,"F08F8F",3,""},
		{0,"Pieg P0",0.34,-0.08,-0.737,0,3.14159,0,0.06,0.06,0.03,"C7835A",3,""},
		{0,"Pieg P1",0.46,-0.13,-0.737,0,3.14159,0,0.06,0.06,0.03,"C7835A",3,""},
		{0,"Brew L",-0.31,0.31,-0.755,0,3.14159,-0.17453,0.34,0.09,0.07,"4A2C17",3,""},
		{0,"Brew P",0.31,0.25,-0.755,0,3.14159,0.08727,0.32,0.09,0.07,"4A2C17",3,""},
		{0,"Nos",0,-0.15,-0.775,0,3.14159,0,0.16,0.16,0.1,"D9A27A",3,""},
		{0,"Usta",-0.02,-0.37,-0.745,0,3.14159,3.14159,0.3,0.2,0.05,"1B1625",1,""},
		{3,"Usta 2",0.185,-0.37,-0.745,0,-1.5708,3.14159,0.05,0.2,0.11,"1B1625",1,""},
		{3,"Usta 3",-0.225,-0.37,-0.745,0,1.5708,3.14159,0.05,0.2,0.11,"1B1625",1,""},
		{0,"Zeby",-0.02,-0.305,-0.775,0,3.14159,0,0.44,0.06,0.03,"F4F1EA",1,""},
		{0,"Jezyk",-0.02,-0.43,-0.775,0,3.14159,0,0.18,0.05,0.03,"D9534A",3,""},
		{0,"Kacik L",-0.3,-0.29,-0.745,0,3.14159,0.61087,0.07,0.13,0.05,"1B1625",1,""},
		{0,"Kosmyk 0",0.42,0.58,-0.765,0,3.14159,-0.24435,0.32,0.24,0.08,"4A2C17",3,""},
		{0,"Kosmyk 1",0.12,0.58,-0.765,0,3.14159,0.13963,0.32,0.3,0.08,"4A2C17",3,""},
		{0,"Kosmyk 2",-0.2,0.58,-0.765,0,3.14159,-0.10472,0.32,0.22,0.08,"4A2C17",3,""},
	} },
	{ kosc = "UpperTorso", czesci = {
		{0,"UpperTorso",0,0,0,0,3.14159,0,2.2,1.5,1.2,"EDE3CC",1,""},
		{0,"Dekolt",0,0.55,-0.615,0,3.14159,3.14159,0.06,0.4,0.03,"F5C9A0",3,""},
		{3,"Dekolt 2",0.105,0.55,-0.615,0,-1.5708,3.14159,0.03,0.4,0.15,"F5C9A0",3,""},
		{3,"Dekolt 3",-0.105,0.55,-0.615,0,1.5708,3.14159,0.03,0.4,0.15,"F5C9A0",3,""},
		{0,"Sznurowanie 0",0,0.63,-0.63,0,3.14159,0.41888,0.3,0.035,0.03,"8A5530",3,""},
		{0,"Sznurowanie 0",0,0.63,-0.63,0,3.14159,-0.41888,0.3,0.035,0.03,"8A5530",3,""},
		{0,"Sznurowanie 1",0,0.49,-0.63,0,3.14159,0.41888,0.3,0.035,0.03,"8A5530",3,""},
		{0,"Sznurowanie 1",0,0.49,-0.63,0,3.14159,-0.41888,0.3,0.035,0.03,"8A5530",3,""},
		{0,"Listek",-0.58,0.12,-0.615,0,3.14159,0.7854,0.2,0.2,0.03,"3F9B4A",3,""},
		{0,"Listek zylka",-0.58,0.1,-0.63,0,3.14159,0.17453,0.03,0.22,0.03,"26633A",3,""},
		{0,"Rabek koszuli",0,-0.68,0,0,3.14159,0,2.24,0.12,1.24,"D3C4A2",3,""},
	} },
	{ kosc = "LowerTorso", czesci = {
		{0,"LowerTorso",0,0,0,0,3.14159,0,2.2,0.4,1.2,"26633A",1,""},
		{0,"Sciagacz",0,0.12,0,0,3.14159,0,2.22,0.14,1.22,"1C4A2B",3,""},
		{0,"Troczek",-0.08,0,-0.63,0,3.14159,0.17453,0.06,0.2,0.03,"EDE3CC",3,""},
		{0,"Troczek",0.08,0,-0.63,0,3.14159,-0.17453,0.06,0.2,0.03,"EDE3CC",3,""},
	} },
	{ kosc = "LeftUpperArm", czesci = {
		{0,"LeftUpperArm",0,0,0,0,3.14159,0,0.95,0.95,0.95,"F5C9A0",1,""},
		{0,"Rekaw",0,0.255,0,0,3.14159,0,0.99,0.48,0.99,"EDE3CC",3,""},
		{0,"Rekaw podwiniecie",0,-0.025,0,0,3.14159,0,1.01,0.14,1.01,"D3C4A2",3,""},
	} },
	{ kosc = "LeftLowerArm", czesci = {
		{0,"LeftLowerArm",0,0,0,0,3.14159,0,0.95,0.75,0.95,"F5C9A0",1,""},
	} },
	{ kosc = "LeftHand", czesci = {
		{0,"LeftHand",0,0,0,0,3.14159,0,0.9,0.35,0.9,"F5C9A0",1,""},
	} },
	{ kosc = "LeftUpperLeg", czesci = {
		{0,"LeftUpperLeg",0,0,0,0,3.14159,0,1.05,0.8,1.05,"F5C9A0",1,""},
		{0,"Nogawka",0,0.165,0,0,3.14159,0,1.07,0.51,1.07,"26633A",3,""},
		{0,"Nogawka rabek",0,-0.1,0,0,3.14159,0,1.09,0.08,1.09,"1C4A2B",3,""},
	} },
	{ kosc = "LeftLowerLeg", czesci = {
		{0,"LeftLowerLeg",0,0,0,0,3.14159,0,1.05,0.75,1.05,"F5C9A0",1,""},
	} },
	{ kosc = "LeftFoot", czesci = {
		{0,"LeftFoot",0,0,0,0,3.14159,0,1.05,0.35,1.35,"F5C9A0",1,""},
		{0,"Palec",0.3,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
		{0,"Palec",0,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
		{0,"Palec",-0.3,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
	} },
	{ kosc = "RightUpperArm", czesci = {
		{0,"RightUpperArm",0,0,0,0,3.14159,0,0.95,0.95,0.95,"F5C9A0",1,""},
		{0,"Rekaw",0,0.255,0,0,3.14159,0,0.99,0.48,0.99,"EDE3CC",3,""},
		{0,"Rekaw podwiniecie",0,-0.025,0,0,3.14159,0,1.01,0.14,1.01,"D3C4A2",3,""},
	} },
	{ kosc = "RightLowerArm", czesci = {
		{0,"RightLowerArm",0,0,0,0,3.14159,0,0.95,0.75,0.95,"F5C9A0",1,""},
	} },
	{ kosc = "RightHand", czesci = {
		{0,"RightHand",0,0,0,0,3.14159,0,0.9,0.35,0.9,"F5C9A0",1,""},
	} },
	{ kosc = "RightUpperLeg", czesci = {
		{0,"RightUpperLeg",0,0,0,0,3.14159,0,1.05,0.8,1.05,"F5C9A0",1,""},
		{0,"Nogawka",0,0.165,0,0,3.14159,0,1.07,0.51,1.07,"26633A",3,""},
		{0,"Nogawka rabek",0,-0.1,0,0,3.14159,0,1.09,0.08,1.09,"1C4A2B",3,""},
	} },
	{ kosc = "RightLowerLeg", czesci = {
		{0,"RightLowerLeg",0,0,0,0,3.14159,0,1.05,0.75,1.05,"F5C9A0",1,""},
	} },
	{ kosc = "RightFoot", czesci = {
		{0,"RightFoot",0,0,0,0,3.14159,0,1.05,0.35,1.35,"F5C9A0",1,""},
		{0,"Palec",0.3,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
		{0,"Palec",0,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
		{0,"Palec",-0.3,-0.1,-0.685,0,3.14159,0,0.035,0.13,0.03,"D9A27A",3,""},
	} },
}
D.klasy["zwiadowca"].akcesoria = {
	{ id = "zwiadowca_wlosy", znacznik = "Wlosy", kosc = "Head", czesci = {
		{0,"Czupryna",0,0.84,0.03,0,3.14159,0,1.7,0.22,1.55,"4A2C17",3,""},
		{0,"Tyl",0,0.31,0.765,0,3.14159,0,1.7,0.92,0.1,"4A2C17",3,""},
		{3,"Kark 0",0.375,-0.23,0.765,0,1.5708,3.14159,0.08,0.16,0.25,"4A2C17",3,""},
		{3,"Kark 0 2",0.625,-0.23,0.765,0,-1.5708,3.14159,0.08,0.16,0.25,"4A2C17",3,""},
		{4,"Kark 0 3",0.375,-0.23,0.81,0,-1.5708,3.14159,0.01,0.16,0.25,"4A2C17",3,""},
		{4,"Kark 0 4",0.625,-0.23,0.81,0,0,3.14159,0.25,0.16,0.01,"4A2C17",3,""},
		{4,"Kark 0 5",0.375,-0.23,0.72,0,3.14159,-3.14159,0.25,0.16,0.01,"4A2C17",3,""},
		{4,"Kark 0 6",0.625,-0.23,0.72,0,1.5708,3.14159,0.01,0.16,0.25,"4A2C17",3,""},
		{3,"Kark 1",-0.125,-0.23,0.765,0,1.5708,3.14159,0.08,0.16,0.25,"4A2C17",3,""},
		{3,"Kark 1 2",0.125,-0.23,0.765,0,-1.5708,3.14159,0.08,0.16,0.25,"4A2C17",3,""},
		{4,"Kark 1 3",-0.125,-0.23,0.81,0,-1.5708,3.14159,0.01,0.16,0.25,"4A2C17",3,""},
		{4,"Kark 1 4",0.125,-0.23,0.81,0,0,3.14159,0.25,0.16,0.01,"4A2C17",3,""},
		{4,"Kark 1 5",-0.125,-0.23,0.72,0,3.14159,-3.14159,0.25,0.16,0.01,"4A2C17",3,""},
		{4,"Kark 1 6",0.125,-0.23,0.72,0,1.5708,3.14159,0.01,0.16,0.25,"4A2C17",3,""},
		{3,"Kark 2",-0.625,-0.23,0.765,0,1.5708,3.14159,0.08,0.16,0.25,"4A2C17",3,""},
		{3,"Kark 2 2",-0.375,-0.23,0.765,0,-1.5708,3.14159,0.08,0.16,0.25,"4A2C17",3,""},
		{4,"Kark 2 3",-0.625,-0.23,0.81,0,-1.5708,3.14159,0.01,0.16,0.25,"4A2C17",3,""},
		{4,"Kark 2 4",-0.375,-0.23,0.81,0,0,3.14159,0.25,0.16,0.01,"4A2C17",3,""},
		{4,"Kark 2 5",-0.625,-0.23,0.72,0,3.14159,-3.14159,0.25,0.16,0.01,"4A2C17",3,""},
		{4,"Kark 2 6",-0.375,-0.23,0.72,0,1.5708,3.14159,0.01,0.16,0.25,"4A2C17",3,""},
		{0,"Bok L",-0.825,0.49,0.16,0,3.14159,0,0.06,0.56,1.03,"4A2C17",3,""},
		{0,"Bok pasmo L",-0.835,0.55,0.36,0,3.14159,0,0.04,0.4,0.12,"34200F",3,""},
		{0,"Bok P",0.825,0.49,0.16,0,3.14159,0,0.06,0.56,1.03,"4A2C17",3,""},
		{0,"Bok pasmo P",0.835,0.55,0.36,0,3.14159,0,0.04,0.4,0.12,"34200F",3,""},
		{0,"Grzywka",0,0.69,-0.745,0,3.14159,0,1.66,0.14,0.06,"4A2C17",3,""},
		{4,"Czub 0",0.3215,1.1147,-0.3149,-0.14446,-1.47251,-0.60053,0.18,0.3,0.2,"4A2C17",3,""},
		{4,"Czub 0 2",0.5185,1.0859,-0.3343,-0.59341,3.14159,0.17453,0.2,0.3,0.18,"4A2C17",3,""},
		{4,"Czub 0 3",0.3215,1.0141,-0.1657,0.59341,0,-0.17453,0.2,0.3,0.18,"4A2C17",3,""},
		{4,"Czub 0 4",0.5185,0.9853,-0.1851,0.14446,1.66908,0.60053,0.18,0.3,0.2,"4A2C17",3,""},
		{4,"Czub 1",-0.1495,1.1325,-0.1239,0.07776,-1.64101,-0.73577,0.18,0.36,0.2,"34200F",3,""},
		{4,"Czub 1 2",0.0495,1.148,-0.1099,-0.73304,3.14159,-0.10472,0.2,0.36,0.18,"34200F",3,""},
		{4,"Czub 1 3",-0.1495,1.012,0.0099,0.73304,0,0.10472,0.2,0.36,0.18,"34200F",3,""},
		{4,"Czub 1 4",0.0495,1.0275,0.0239,-0.07776,1.50058,0.73577,0.18,0.36,0.2,"34200F",3,""},
		{4,"Czub 2",-0.547,1.064,0.11,0.21107,-1.69482,-0.53675,0.18,0.28,0.2,"4A2C17",3,""},
		{4,"Czub 2 2",-0.353,1.106,0.1342,-0.5236,3.14159,-0.24435,0.2,0.28,0.18,"4A2C17",3,""},
		{4,"Czub 2 3",-0.547,0.974,0.2658,0.5236,0,0.24435,0.2,0.28,0.18,"4A2C17",3,""},
		{4,"Czub 2 4",-0.353,1.016,0.29,-0.21107,1.44677,0.53675,0.18,0.28,0.2,"4A2C17",3,""},
		{3,"Kosmyk bok",-0.9154,0.5877,-0.05,-1.22173,1.5708,0,0.04,0.26,0.09,"4A2C17",3,""},
		{3,"Kosmyk bok 2",-0.8846,0.6723,-0.05,1.22173,-1.5708,0,0.04,0.26,0.09,"4A2C17",3,""},
		{4,"Kosmyk bok 3",-0.9154,0.5877,-0.11,1.22173,-1.5708,0,0.08,0.26,0.09,"4A2C17",3,""},
		{4,"Kosmyk bok 4",-0.8846,0.6723,-0.11,0,3.14159,-1.22173,0.09,0.26,0.08,"4A2C17",3,""},
		{4,"Kosmyk bok 5",-0.9154,0.5877,0.01,0,0,1.22173,0.09,0.26,0.08,"4A2C17",3,""},
		{4,"Kosmyk bok 6",-0.8846,0.6723,0.01,-1.22173,1.5708,0,0.08,0.26,0.09,"4A2C17",3,""},
	} },
}
D.klasy["mag"] = {
	klucz = "mag",
	nazwa = "Mag",
	model = "kot_mag",
	cialo = "kot",
	odniesienie = { "kot_mag_kapelusz", "kot_mag_szata", "kot_mag_pas", "kot_mag_kostur" },
	przedmioty = { "kot_mag_kapelusz", "kot_mag_szata", "kot_mag_pas", "kot_mag_kostur" },
	zestawy = {
		{ id = "golas", nazwa = "goły (ciało bazowe)", przedmioty = {} },
		{ id = "pelny", nazwa = "pełny strój", przedmioty = { "kot_mag_kapelusz", "kot_mag_szata", "kot_mag_pas", "kot_mag_kostur" } },
		{ id = "bez_kapelusza", nazwa = "bez kapelusza", przedmioty = { "kot_mag_szata", "kot_mag_pas", "kot_mag_kostur" } },
		{ id = "kapelusz_i_kostur", nazwa = "sam kapelusz i kostur", przedmioty = { "kot_mag_kapelusz", "kot_mag_kostur" } },
		{ id = "sama_szata", nazwa = "sama szata z szarfą", przedmioty = { "kot_mag_szata", "kot_mag_pas" } },
		{ id = "komplet", nazwa = "komplet (wygląd z walki)", przedmioty = { "kot_mag_kapelusz", "kot_mag_szata", "kot_mag_pas", "kot_mag_kostur" } },
		{ id = "las", nazwa = "komplet leśny", przedmioty = { "kot_mag_las_kapelusz", "kot_mag_las_szata", "kot_mag_las_pas", "kot_mag_las_kostur" } },
		{
			id = "bagno",
			nazwa = "komplet bagienny",
			przedmioty = { "kot_mag_bagno_kapelusz", "kot_mag_bagno_szata", "kot_mag_bagno_pas", "kot_mag_bagno_kostur" },
		},
		{
			id = "dzungla",
			nazwa = "komplet Dżungli",
			przedmioty = { "kot_mag_dzungla_kapelusz", "kot_mag_dzungla_szata", "kot_mag_dzungla_pas", "kot_mag_dzungla_kostur" },
		},
	},
	wysokosc = 5.164,
	szerokosc = 2.643,
	hrp = { 0, 0.75, 0 },
	stopnie = {
		{ id = "las", nazwa = "leśny", przedmioty = { "kot_mag_las_kapelusz", "kot_mag_las_szata", "kot_mag_las_pas", "kot_mag_las_kostur" } },
		{ id = "bagno", nazwa = "bagienny", przedmioty = { "kot_mag_bagno_kapelusz", "kot_mag_bagno_szata", "kot_mag_bagno_pas", "kot_mag_bagno_kostur" } },
		{
			id = "dzungla",
			nazwa = "Dżungli",
			przedmioty = { "kot_mag_dzungla_kapelusz", "kot_mag_dzungla_szata", "kot_mag_dzungla_pas", "kot_mag_dzungla_kostur" },
		},
		{
			id = "pula",
			nazwa = "broń Lv 1–10",
			przedmioty = {
				"mag_rozdzka_z_patyka",
				"klasyk_kot_mag_kostur",
				"mag_kostur_z_miotly",
				"mag_walek_czarodziejski",
				"klasyk_kot_mag_las_kostur",
				"mag_rozdzka_ze_swieczki",
				"las_epik_szlam",
				"las_legenda_zoladz",
				"mag_kostur_ucznia",
				"bagno_wedka_czarodzieja",
				"bagno_kostur_zarodnikow",
				"klasyk_kot_mag_bagno_kostur",
				"bagno_kostur_swietlikow",
				"prism_bron",
				"bagno_kostur_bulgotnika",
				"legenda_arcydruid",
				"dzungla_kij_do_selfie",
				"dzungla_kokosowa_laska",
				"klasyk_kot_mag_dzungla_kostur",
				"dzungla_papuzi_kostur",
				"dzungla_kostur_slonca",
				"legenda_kaplan_zacmienia",
				"unique_arcykot",
				"unique_szef",
				"pustynia_zwykly_plazowicz",
				"pustynia_zwykly_zaklinacz",
				"pustynia_rzadki_astronom",
				"pustynia_epik_piaskowir",
				"pustynia_legenda_faraon",
				"gory_zwykly_kakao",
				"gory_zwykly_pogodynka",
				"gory_rzadki_zielarka",
				"gory_epik_orzel",
				"gory_legenda_burza",
				"mag_kapcie_z_pomponem",
				"mag_rekawice_do_zmywania",
				"mag_szlafrok_w_gwiazdki",
				"mag_sznur_od_szlafroka",
				"mag_szpiczasty_lejek",
				"mag_kapelusz_z_gazety",
				"mag_mitenki_w_gwiazdki",
				"mag_peleryna_z_obrusa",
				"mag_sandaly_pielgrzyma",
				"mag_szarfa_w_gwiazdki",
				"mag_pantofle_z_zawijasem",
				"mag_pas_z_fiolkami",
				"mag_rekawiczki_kuglarza",
				"mag_szata_z_zaslony",
				"mag_szlafmyca_medrca",
				"mag_filcowe_buty",
				"mag_kamizelka_alchemika",
				"mag_pas_alchemika",
				"mag_rekawice_alchemika",
				"mag_turban_z_recznika",
				"uczen_kapelusz",
				"uczen_rekawiczki",
				"uczen_szarfa",
				"uczen_szata",
				"uczen_trzewiki",
			},
		},
	},
}
D.klasy["mag"].kosci = {
	{"LowerTorso",0,0,0.75,0,0,0.875,0,1.3,0.25,0.95,"Root"},
	{"UpperTorso",1,0,1,0,0,1.425,0,1.3,0.85,0.95,"Waist"},
	{"Head",2,0,1.85,0,0,2.5,0,1.65,1.3,1.4,"Neck"},
	{"LeftUpperArm",2,-0.86,1.71,0,-0.86,1.64,0,0.42,0.42,0.42,"LeftShoulder"},
	{"LeftLowerArm",4,-0.86,1.43,0,-0.86,1.25,0,0.42,0.36,0.42,"LeftElbow"},
	{"LeftHand",5,-0.86,1.07,0,-0.86,0.96,0,0.4,0.22,0.4,"LeftWrist"},
	{"LeftUpperLeg",1,-0.3,0.75,0,-0.3,0.6,0,0.5,0.3,0.5,"LeftHip"},
	{"LeftLowerLeg",7,-0.3,0.45,0,-0.3,0.315,0,0.45,0.27,0.45,"LeftKnee"},
	{"LeftFoot",8,-0.3,0.18,0,-0.3,0.09,-0.085,0.5,0.18,0.62,"LeftAnkle"},
	{"RightUpperArm",2,0.86,1.71,0,0.86,1.64,0,0.42,0.42,0.42,"RightShoulder"},
	{"RightLowerArm",10,0.86,1.43,0,0.86,1.25,0,0.42,0.36,0.42,"RightElbow"},
	{"RightHand",11,0.86,1.07,0,0.86,0.96,0,0.4,0.22,0.4,"RightWrist"},
	{"RightUpperLeg",1,0.3,0.75,0,0.3,0.6,0,0.5,0.3,0.5,"RightHip"},
	{"RightLowerLeg",13,0.3,0.45,0,0.3,0.315,0,0.45,0.27,0.45,"RightKnee"},
	{"RightFoot",14,0.3,0.18,0,0.3,0.09,-0.085,0.5,0.18,0.62,"RightAnkle"},
	{"LeftEar",3,-0.6,3.24,0.05,-0.77,3.56,0.05,0.56,0.72,0.32,"LeftEar"},
	{"RightEar",3,0.6,3.24,0.05,0.77,3.56,0.05,0.56,0.72,0.32,"RightEar"},
	{"Tail",1,-0.1,0.3,0.5,-0.43,0.24,0.78,0.28,0.28,0.86,"Tail"},
	{"TailTip",18,-0.75,0.24,1.05,-0.75,0.76,1.05,0.28,1.15,0.28,"TailTip"},
	{"HatPivot",3,0,3.15,0,0,3.15,0,0.2,0.2,0.2,"HatPivot"},
	{"StaffPivot",12,0.86,0.96,0,0.86,0.96,0,0.2,0.2,0.2,"StaffPivot"},
}
D.klasy["mag"].zaczepy = {
	{"FaceCenterAttachment",3,0,0,0,0,0,0},
	{"FaceFrontAttachment",3,0,0,-0.7,0,0,0},
	{"HatAttachment",3,0,0.65,0,0,0,0},
	{"HairAttachment",3,0,0.65,0,0,0,0},
	{"NeckAttachment",2,0,0.425,0,0,0,0},
	{"BodyFrontAttachment",2,0,0,-0.475,0,0,0},
	{"BodyBackAttachment",2,0,0,0.475,0,0,0},
	{"LeftCollarAttachment",2,-0.65,0.425,0,0,0,0},
	{"RightCollarAttachment",2,0.65,0.425,0,0,0,0},
	{"WaistCenterAttachment",1,0,0,0,0,0,0},
	{"WaistFrontAttachment",1,0,0,-0.475,0,0,0},
	{"WaistBackAttachment",1,0,0,0.475,0,0,0},
	{"LeftShoulderAttachment",4,0,0.21,0,0,0,0},
	{"LeftGripAttachment",6,0,0,0,-1.5708,0,0},
	{"LeftFootAttachment",9,0,-0.09,0,0,0,0},
	{"RightShoulderAttachment",10,0,0.21,0,0,0,0},
	{"RightGripAttachment",12,0,0,0,-1.5708,0,0},
	{"RightFootAttachment",15,0,-0.09,0,0,0,0},
	{"KapeluszAttachment",20,0,0,0,0,0,0},
	{"KosturAttachment",21,0,0,0,-1.5708,0,0},
}
D.klasy["mag"].golas = {
	{ kosc = "Head", czesci = {
		{0,"Glowa",0,0,0,0,3.14159,0,1.65,1.3,1.4,"F28A2E",1,""},
		{0,"Kepka",-0.895,-0.3,0,0,3.14159,0,0.16,0.42,0.95,"F28A2E",1,""},
		{0,"Kepka mala",-0.995,-0.38,-0.05,0,3.14159,0,0.1,0.22,0.6,"F28A2E",1,""},
		{0,"Kepka",0.895,-0.3,0,0,3.14159,0,0.16,0.42,0.95,"F28A2E",1,""},
		{0,"Kepka mala",0.995,-0.38,-0.05,0,3.14159,0,0.1,0.22,0.6,"F28A2E",1,""},
		{0,"Pasek czolo 0",0.22,0.52,-0.715,0,3.14159,0,0.1,0.24,0.05,"C8601C",3,""},
		{0,"Pasek czolo 1",0,0.49,-0.715,0,3.14159,0,0.1,0.3,0.05,"C8601C",3,""},
		{0,"Pasek czolo 2",-0.22,0.52,-0.715,0,3.14159,0,0.1,0.24,0.05,"C8601C",3,""},
		{0,"Pasek tyl 0",0,0.25,0.715,0,3.14159,0,1.1,0.12,0.05,"C8601C",3,""},
		{0,"Pasek tyl 1",0,-0.05,0.715,0,3.14159,0,0.85,0.12,0.05,"C8601C",3,""},
		{0,"Oko L",-0.38,0.12,-0.72,0,3.14159,0,0.32,0.46,0.06,"1B1625",2,""},
		{0,"Blysk L",-0.33,0.23,-0.755,0,3.14159,0,0.11,0.13,0.03,"F4F1EA",1,""},
		{0,"Blysk maly L",-0.45,0,-0.755,0,3.14159,0,0.05,0.06,0.03,"F4F1EA",1,""},
		{0,"Rumieniec L",-0.62,-0.17,-0.712,0,3.14159,0,0.22,0.1,0.03,"F08F8F",3,""},
		{0,"Was L0",-0.78,-0.2,-0.73,0,3.14159,0.13963,0.6,0.04,0.04,"1B1625",3,""},
		{0,"Was L1",-0.78,-0.32,-0.73,0,3.14159,-0.10472,0.6,0.04,0.04,"1B1625",3,""},
		{0,"Oko P",0.38,0.12,-0.72,0,3.14159,0,0.32,0.46,0.06,"1B1625",2,""},
		{0,"Blysk P",0.43,0.23,-0.755,0,3.14159,0,0.11,0.13,0.03,"F4F1EA",1,""},
		{0,"Blysk maly P",0.31,0,-0.755,0,3.14159,0,0.05,0.06,0.03,"F4F1EA",1,""},
		{0,"Rumieniec P",0.62,-0.17,-0.712,0,3.14159,0,0.22,0.1,0.03,"F08F8F",3,""},
		{0,"Was P0",0.78,-0.2,-0.73,0,3.14159,-0.13963,0.6,0.04,0.04,"1B1625",3,""},
		{0,"Was P1",0.78,-0.32,-0.73,0,3.14159,0.10472,0.6,0.04,0.04,"1B1625",3,""},
		{0,"Mordka",0,-0.36,-0.725,0,3.14159,0,0.8,0.44,0.08,"FFD9A6",3,""},
		{0,"Broda",0,-0.58,-0.58,0,3.14159,0,0.52,0.12,0.3,"FFD9A6",3,""},
		{0,"Nos",0,-0.2,-0.79,0,3.14159,0,0.24,0.13,0.07,"F5879F",2,""},
		{0,"Nos dol",0,-0.27,-0.785,0,3.14159,0,0.1,0.05,0.06,"F5879F",2,""},
		{0,"Usta a",-0.06,-0.37,-0.775,0,3.14159,-0.5236,0.12,0.035,0.04,"1B1625",1,""},
		{0,"Usta b",-0.165,-0.37,-0.775,0,3.14159,0.5236,0.12,0.035,0.04,"1B1625",1,""},
		{0,"Usta a",0.06,-0.37,-0.775,0,3.14159,0.5236,0.12,0.035,0.04,"1B1625",1,""},
		{0,"Usta b",0.165,-0.37,-0.775,0,3.14159,-0.5236,0.12,0.035,0.04,"1B1625",1,""},
	} },
	{ kosc = "LeftEar", czesci = {
		{3,"Ucho L",-0.1447,-0.0796,0,-0.48869,1.5708,0,0.12,0.72,0.23,"F28A2E",1,""},
		{3,"Ucho L 2",0.1025,0.0519,0,0.48869,-1.5708,0,0.12,0.72,0.33,"F28A2E",1,""},
		{4,"Ucho L 3",-0.1447,-0.0796,-0.11,0.48869,-1.5708,0,0.1,0.72,0.23,"F28A2E",1,""},
		{4,"Ucho L 4",0.1025,0.0519,-0.11,0,3.14159,-0.48869,0.33,0.72,0.1,"F28A2E",1,""},
		{4,"Ucho L 5",-0.1447,-0.0796,0.11,0,0,0.48869,0.23,0.72,0.1,"F28A2E",1,""},
		{4,"Ucho L 6",0.1025,0.0519,0.11,-0.48869,1.5708,0,0.1,0.72,0.33,"F28A2E",1,""},
		{3,"Ucho srodek L",-0.0547,-0.0997,-0.17,-0.48869,1.5708,0,0.03,0.5,0.13,"F5879F",3,""},
		{3,"Ucho srodek L 2",0.0866,-0.0246,-0.17,0.48869,-1.5708,0,0.03,0.5,0.19,"F5879F",3,""},
		{4,"Ucho srodek L 3",-0.0547,-0.0997,-0.1875,0.48869,-1.5708,0,0.005,0.5,0.13,"F5879F",3,""},
		{4,"Ucho srodek L 4",0.0866,-0.0246,-0.1875,0,3.14159,-0.48869,0.19,0.5,0.005,"F5879F",3,""},
		{4,"Ucho srodek L 5",-0.0547,-0.0997,-0.1525,0,0,0.48869,0.13,0.5,0.005,"F5879F",3,""},
		{4,"Ucho srodek L 6",0.0866,-0.0246,-0.1525,-0.48869,1.5708,0,0.005,0.5,0.19,"F5879F",3,""},
	} },
	{ kosc = "RightEar", czesci = {
		{3,"Ucho P",-0.1025,0.0519,0,0.48869,1.5708,0,0.12,0.72,0.33,"F28A2E",1,""},
		{3,"Ucho P 2",0.1447,-0.0796,0,-0.48869,-1.5708,0,0.12,0.72,0.23,"F28A2E",1,""},
		{4,"Ucho P 3",-0.1025,0.0519,-0.11,-0.48869,-1.5708,0,0.1,0.72,0.33,"F28A2E",1,""},
		{4,"Ucho P 4",0.1447,-0.0796,-0.11,0,3.14159,0.48869,0.23,0.72,0.1,"F28A2E",1,""},
		{4,"Ucho P 5",-0.1025,0.0519,0.11,0,0,-0.48869,0.33,0.72,0.1,"F28A2E",1,""},
		{4,"Ucho P 6",0.1447,-0.0796,0.11,0.48869,1.5708,0,0.1,0.72,0.23,"F28A2E",1,""},
		{3,"Ucho srodek P",-0.0866,-0.0246,-0.17,0.48869,1.5708,0,0.03,0.5,0.19,"F5879F",3,""},
		{3,"Ucho srodek P 2",0.0547,-0.0997,-0.17,-0.48869,-1.5708,0,0.03,0.5,0.13,"F5879F",3,""},
		{4,"Ucho srodek P 3",-0.0866,-0.0246,-0.1875,-0.48869,-1.5708,0,0.005,0.5,0.19,"F5879F",3,""},
		{4,"Ucho srodek P 4",0.0547,-0.0997,-0.1875,0,3.14159,0.48869,0.13,0.5,0.005,"F5879F",3,""},
		{4,"Ucho srodek P 5",-0.0866,-0.0246,-0.1525,0,0,-0.48869,0.19,0.5,0.005,"F5879F",3,""},
		{4,"Ucho srodek P 6",0.0547,-0.0997,-0.1525,0.48869,1.5708,0,0.005,0.5,0.13,"F5879F",3,""},
	} },
	{ kosc = "UpperTorso", czesci = {
		{0,"Futro tulow",0,0,0,0,3.14159,0,1.3,0.85,0.95,"F28A2E",1,""},
		{0,"Brzuszek",0,-0.13,-0.475,0,3.14159,0,0.8,0.56,0.04,"FFD9A6",3,""},
		{0,"Brzuszek gora",0,0.22,-0.475,0,3.14159,0,0.56,0.16,0.04,"FFD9A6",3,""},
		{3,"Kepka piersi 0",0.1075,0.35,-0.475,0,1.5708,0,0.04,0.13,0.085,"FFD9A6",3,""},
		{3,"Kepka piersi 0 2",0.1925,0.35,-0.475,0,-1.5708,0,0.04,0.13,0.085,"FFD9A6",3,""},
		{3,"Kepka piersi 1",-0.0425,0.35,-0.475,0,1.5708,0,0.04,0.15,0.085,"FFD9A6",3,""},
		{3,"Kepka piersi 1 2",0.0425,0.35,-0.475,0,-1.5708,0,0.04,0.15,0.085,"FFD9A6",3,""},
		{3,"Kepka piersi 2",-0.1925,0.35,-0.475,0,1.5708,0,0.04,0.13,0.085,"FFD9A6",3,""},
		{3,"Kepka piersi 2 2",-0.1075,0.35,-0.475,0,-1.5708,0,0.04,0.13,0.085,"FFD9A6",3,""},
		{0,"Prega plecy 0",0,0.2,0.48,0,3.14159,0,0.9,0.1,0.05,"C8601C",3,""},
		{0,"Prega bok L0",-0.655,0.2,0.225,0,3.14159,0,0.05,0.1,0.5,"C8601C",3,""},
		{0,"Prega bok P0",0.655,0.2,0.225,0,3.14159,0,0.05,0.1,0.5,"C8601C",3,""},
		{0,"Prega plecy 1",0,-0.1,0.48,0,3.14159,0,0.7,0.1,0.05,"C8601C",3,""},
		{0,"Prega bok L1",-0.655,-0.1,0.295,0,3.14159,0,0.05,0.1,0.36,"C8601C",3,""},
		{0,"Prega bok P1",0.655,-0.1,0.295,0,3.14159,0,0.05,0.1,0.36,"C8601C",3,""},
	} },
	{ kosc = "LowerTorso", czesci = {
		{0,"Futro biodra",0,0,0,0,3.14159,0,1.3,0.25,0.95,"F28A2E",1,""},
		{0,"Brzuszek dol",0,0.015,-0.475,0,3.14159,0,0.66,0.2,0.04,"FFD9A6",3,""},
		{0,"Ogon u nasady",-0.1,-0.395,0.5,0,3.14159,0,0.28,0.72,0.28,"F28A2E",1,""},
		{0,"Ogon u nasady pasek",-0.1,-0.355,0.5,0,3.14159,0,0.32,0.08,0.32,"C8601C",3,""},
	} },
	{ kosc = "LeftUpperLeg", czesci = {
		{0,"Udo",0,0,0,0,3.14159,0,0.42,0.3,0.42,"F28A2E",1,""},
	} },
	{ kosc = "LeftLowerLeg", czesci = {
		{0,"Lydka",0,0,0,0,3.14159,0,0.4,0.3,0.4,"F28A2E",1,""},
	} },
	{ kosc = "LeftFoot", czesci = {
		{0,"Lapa",0,0,0,0,3.14159,0,0.5,0.18,0.62,"F28A2E",1,""},
		{0,"Lapa przod",0,-0.01,-0.51,0,3.14159,0,0.5,0.16,0.42,"F28A2E",1,""},
		{0,"Palce",0,-0.01,-0.64,0,3.14159,0,0.54,0.16,0.2,"FFD9A6",3,""},
		{0,"Szpara 0",0.12,0.02,-0.752,0,3.14159,0,0.03,0.1,0.04,"C8601C",1,""},
		{0,"Szpara 1",-0.12,0.02,-0.752,0,3.14159,0,0.03,0.1,0.04,"C8601C",1,""},
	} },
	{ kosc = "RightUpperLeg", czesci = {
		{0,"Udo",0,0,0,0,3.14159,0,0.42,0.3,0.42,"F28A2E",1,""},
	} },
	{ kosc = "RightLowerLeg", czesci = {
		{0,"Lydka",0,0,0,0,3.14159,0,0.4,0.3,0.4,"F28A2E",1,""},
	} },
	{ kosc = "RightFoot", czesci = {
		{0,"Lapa",0,0,0,0,3.14159,0,0.5,0.18,0.62,"F28A2E",1,""},
		{0,"Lapa przod",0,-0.01,-0.51,0,3.14159,0,0.5,0.16,0.42,"F28A2E",1,""},
		{0,"Palce",0,-0.01,-0.64,0,3.14159,0,0.54,0.16,0.2,"FFD9A6",3,""},
		{0,"Szpara 0",0.12,0.02,-0.752,0,3.14159,0,0.03,0.1,0.04,"C8601C",1,""},
		{0,"Szpara 1",-0.12,0.02,-0.752,0,3.14159,0,0.03,0.1,0.04,"C8601C",1,""},
	} },
	{ kosc = "LeftUpperArm", czesci = {
		{0,"Futro ramie",0,0,0,0,3.14159,0,0.42,0.42,0.42,"F28A2E",1,""},
		{0,"Prega ramie",0,-0.05,0,0,3.14159,0,0.46,0.07,0.46,"C8601C",3,""},
	} },
	{ kosc = "LeftLowerArm", czesci = {
		{0,"Futro przedramie",0,0,0,0,3.14159,0,0.42,0.36,0.42,"F28A2E",1,""},
		{0,"Prega przedramie",0,0.04,0,0,3.14159,0,0.46,0.07,0.46,"C8601C",3,""},
	} },
	{ kosc = "LeftHand", czesci = {
		{0,"Lapka",0,-0.08,0,0,3.14159,0,0.38,0.32,0.38,"F28A2E",1,""},
		{0,"Lapka palce",0,-0.2,-0.13,0,3.14159,0,0.3,0.08,0.14,"FFD9A6",3,""},
	} },
	{ kosc = "RightUpperArm", czesci = {
		{0,"Futro ramie",0,0,0,0,3.14159,0,0.42,0.42,0.42,"F28A2E",1,""},
		{0,"Prega ramie",0,-0.05,0,0,3.14159,0,0.46,0.07,0.46,"C8601C",3,""},
	} },
	{ kosc = "RightLowerArm", czesci = {
		{0,"Futro przedramie",0,0,0,0,3.14159,0,0.42,0.36,0.42,"F28A2E",1,""},
		{0,"Prega przedramie",0,0.04,0,0,3.14159,0,0.46,0.07,0.46,"C8601C",3,""},
	} },
	{ kosc = "RightHand", czesci = {
		{0,"Lapka",0,-0.08,0,0,3.14159,0,0.38,0.32,0.38,"F28A2E",1,""},
		{0,"Lapka palce",0,-0.2,-0.13,0,3.14159,0,0.3,0.08,0.14,"FFD9A6",3,""},
	} },
	{ kosc = "Tail", czesci = {
		{0,"Ogon nasada",-0.03,0,0.0221,0,2.26893,0,0.28,0.28,1,"F28A2E",1,""},
		{0,"Ogon pasek",-0.1449,0,0.1185,0,2.26893,0,0.32,0.32,0.08,"C8601C",3,""},
	} },
	{ kosc = "TailTip", czesci = {
		{0,"Ogon srodek",-0.0502,-0.0768,-0.0599,0,2.26893,-0.17453,0.28,1.24,0.28,"F28A2E",1,""},
		{0,"Ogon zawijas",-0.0331,0.583,-0.2261,0,2.26893,-0.17453,0.28,0.26,0.52,"F28A2E",1,""},
		{0,"Ogon koncowka",0.1892,0.514,-0.3968,0,2.26893,-0.17453,0.28,0.22,0.14,"FFD9A6",3,""},
		{0,"Ogon pasek 0",-0.0223,-0.323,-0.0266,0,2.26893,-0.17453,0.32,0.08,0.32,"C8601C",3,""},
		{0,"Ogon pasek 1",-0.0558,-0.0276,-0.0665,0,2.26893,-0.17453,0.32,0.08,0.32,"C8601C",3,""},
		{0,"Ogon pasek 2",-0.0893,0.2678,-0.1064,0,2.26893,-0.17453,0.32,0.08,0.32,"C8601C",3,""},
	} },
}
D.klasy["mag"].akcesoria = {}
D.przedmioty = {}
D.przedmioty["rycerz_helm"] = { nazwa = "Hełm Rycerza", slot = "Helmet", kategoria = "Armor", cialo = "czlowiek", klasy = { "wojownik" }, ukrywa = { "Wlosy" }, zestaw = "rycerz" }
D.przedmioty["rycerz_helm"].segmenty = {
	{ id = "rycerz_helm_glowa", kosc = "Head", zakrywa = false, czesci = {
		{0,"Helm bok L",-0.88,0,0,0,3.14159,0,0.16,1.6,1.77,"A8B4C8",4,""},
		{0,"Policzek L",-0.72,-0.07,-0.805,0,3.14159,0,0.24,0.86,0.16,"A8B4C8",4,""},
		{0,"Nit L",-0.72,0.22,-0.905,0,3.14159,0,0.09,0.09,0.05,"4D576D",4,""},
		{0,"Obrecz bok L",-0.98,0.63,0,0,3.14159,0,0.06,0.18,1.81,"75839C",4,""},
		{0,"Nit bok L",-0.98,-0.25,0.45,0,3.14159,0,0.05,0.1,0.1,"4D576D",4,""},
		{0,"Nit bok L",-0.98,-0.25,0,0,3.14159,0,0.05,0.1,0.1,"4D576D",4,""},
		{0,"Helm bok P",0.88,0,0,0,3.14159,0,0.16,1.6,1.77,"A8B4C8",4,""},
		{0,"Policzek P",0.72,-0.07,-0.805,0,3.14159,0,0.24,0.86,0.16,"A8B4C8",4,""},
		{0,"Nit P",0.72,0.22,-0.905,0,3.14159,0,0.09,0.09,0.05,"4D576D",4,""},
		{0,"Obrecz bok P",0.98,0.63,0,0,3.14159,0,0.06,0.18,1.81,"75839C",4,""},
		{0,"Nit bok P",0.98,-0.25,0.45,0,3.14159,0,0.05,0.1,0.1,"4D576D",4,""},
		{0,"Nit bok P",0.98,-0.25,0,0,3.14159,0,0.05,0.1,0.1,"4D576D",4,""},
		{0,"Helm tyl",0,0,0.805,0,3.14159,0,1.92,1.6,0.16,"A8B4C8",4,""},
		{0,"Obrecz tyl",0,0.63,0.905,0,3.14159,0,1.96,0.18,0.06,"75839C",4,""},
		{0,"Helm tyl listwa",0,-0.12,0.905,0,3.14159,0,0.22,1,0.06,"75839C",4,""},
		{0,"Helm kopula",0,0.85,0,0,3.14159,0,1.92,0.3,1.77,"A8B4C8",4,""},
		{0,"Helm czubek",0,1.03,0,0,3.14159,0,1.4,0.14,1.25,"A8B4C8",4,""},
		{0,"Grzebien",0,1.09,0.02,0,3.14159,0,0.22,0.14,1.53,"75839C",4,""},
		{0,"Czolo",0,0.65,-0.805,0,3.14159,0,1.92,0.24,0.16,"A8B4C8",4,""},
		{0,"Czolo obrecz",0,0.63,-0.905,0,3.14159,0,1.96,0.18,0.06,"75839C",4,""},
	} },
}
D.przedmioty["rycerz_zbroja"] = {
	nazwa = "Zbroja Rycerza z tabardem",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "czlowiek",
	klasy = { "wojownik" },
	ukrywa = {},
	zestaw = "rycerz",
}
D.przedmioty["rycerz_zbroja"].segmenty = {
	{ id = "rycerz_zbroja_tulow", kosc = "UpperTorso", zakrywa = true, czesci = {
		{0,"UpperTorso",0,0,0,0,3.14159,0,2.2,1.5,1.2,"A8B4C8",1,""},
		{0,"Obojczyk",0,0.69,0,0,3.14159,0,1.5,0.28,1.32,"75839C",4,""},
		{0,"Tabard",0,-0.08,-0.63,0,3.14159,0,1.3,1.34,0.06,"2C6BE0",3,""},
		{0,"Tabard tyl",0,-0.08,0.63,0,3.14159,0,1.3,1.34,0.06,"2C6BE0",3,""},
		{0,"Lamowka",-0.68,-0.08,-0.645,0,3.14159,0,0.1,1.34,0.06,"F2C230",4,""},
		{0,"Lamowka tyl",-0.68,-0.08,0.645,0,3.14159,0,0.1,1.34,0.06,"F2C230",4,""},
		{0,"Lamowka",0.68,-0.08,-0.645,0,3.14159,0,0.1,1.34,0.06,"F2C230",4,""},
		{0,"Lamowka tyl",0.68,-0.08,0.645,0,3.14159,0,0.1,1.34,0.06,"F2C230",4,""},
		{0,"Godlo",0,0.05,-0.67,0,3.14159,0.7854,0.34,0.34,0.05,"F2C230",4,""},
		{0,"Godlo srodek",0,0.05,-0.7,0,3.14159,0.7854,0.16,0.16,0.04,"1F4A9E",2,""},
	} },
	{ id = "rycerz_zbroja_ramie_l", kosc = "LeftUpperArm", zakrywa = true, czesci = {
		{0,"LeftUpperArm",0,0,0,0,3.14159,0,0.95,0.95,0.95,"4D576D",1,""},
		{0,"Naramiennik",-0.1,0.415,0,0,3.14159,0,1.32,0.36,1.32,"A8B4C8",4,""},
		{0,"Naramiennik lama 1",-0.16,0.175,0,0,3.14159,0,1.22,0.2,1.24,"75839C",4,""},
		{0,"Naramiennik lama 2",-0.2,-0.005,0,0,3.14159,0,1.1,0.18,1.14,"A8B4C8",4,""},
		{0,"Naramiennik nit",-0.78,0.415,-0.3,0,3.14159,0,0.06,0.1,0.1,"F2C230",4,""},
		{0,"Naramiennik nit 2",-0.78,0.415,0.3,0,3.14159,0,0.06,0.1,0.1,"F2C230",4,""},
	} },
	{ id = "rycerz_zbroja_przedramie_l", kosc = "LeftLowerArm", zakrywa = true, czesci = {
		{0,"LeftLowerArm",0,0,0,0,3.14159,0,0.95,0.75,0.95,"A8B4C8",1,""},
		{0,"Nalokcica",-0.06,0.325,0.08,0,3.14159,0,0.95,0.26,0.9,"75839C",4,""},
	} },
	{ id = "rycerz_zbroja_ramie_p", kosc = "RightUpperArm", zakrywa = true, czesci = {
		{0,"RightUpperArm",0,0,0,0,3.14159,0,0.95,0.95,0.95,"4D576D",1,""},
		{0,"Naramiennik",0.1,0.415,0,0,3.14159,0,1.32,0.36,1.32,"A8B4C8",4,""},
		{0,"Naramiennik lama 1",0.16,0.175,0,0,3.14159,0,1.22,0.2,1.24,"75839C",4,""},
		{0,"Naramiennik lama 2",0.2,-0.005,0,0,3.14159,0,1.1,0.18,1.14,"A8B4C8",4,""},
		{0,"Naramiennik nit",0.78,0.415,-0.3,0,3.14159,0,0.06,0.1,0.1,"F2C230",4,""},
		{0,"Naramiennik nit 2",0.78,0.415,0.3,0,3.14159,0,0.06,0.1,0.1,"F2C230",4,""},
	} },
	{ id = "rycerz_zbroja_przedramie_p", kosc = "RightLowerArm", zakrywa = true, czesci = {
		{0,"RightLowerArm",0,0,0,0,3.14159,0,0.95,0.75,0.95,"A8B4C8",1,""},
		{0,"Nalokcica",0.06,0.325,0.08,0,3.14159,0,0.95,0.26,0.9,"75839C",4,""},
	} },
	{ id = "rycerz_zbroja_biodra", kosc = "LowerTorso", zakrywa = false, czesci = {
		{0,"Pola",0,-0.4891,-0.7528,-0.2618,3.14159,0,1.24,0.64,0.08,"2C6BE0",3,""},
		{0,"Pola lamowka",-0.62,-0.4891,-0.7528,-0.2618,3.14159,0,0.1,0.64,0.12,"F2C230",4,""},
		{0,"Pola lamowka",0.62,-0.4891,-0.7528,-0.2618,3.14159,0,0.1,0.64,0.12,"F2C230",4,""},
		{0,"Pola szpic",0,-0.8013,-0.8241,-0.2618,3.14159,0.7854,0.62,0.62,0.06,"2C6BE0",3,""},
		{0,"Pola rabek",0,-0.853,-0.8244,-0.2618,3.14159,0.7854,0.74,0.74,0.06,"F2C230",4,""},
		{0,"Pola rabek poziom",0,-0.8047,-0.8115,-0.2618,3.14159,0,1.34,0.1,0.06,"F2C230",4,""},
		{0,"Pola tyl",0,-0.4891,0.7528,0.2618,3.14159,0,1.24,0.64,0.08,"2C6BE0",3,""},
		{0,"Pola lamowka tyl",-0.62,-0.4891,0.7528,0.2618,3.14159,0,0.1,0.64,0.12,"F2C230",4,""},
		{0,"Pola lamowka tyl",0.62,-0.4891,0.7528,0.2618,3.14159,0,0.1,0.64,0.12,"F2C230",4,""},
		{0,"Pola szpic tyl",0,-0.8013,0.8241,0.2618,3.14159,0.7854,0.62,0.62,0.06,"2C6BE0",3,""},
		{0,"Pola rabek tyl",0,-0.853,0.8244,0.2618,3.14159,0.7854,0.74,0.74,0.06,"F2C230",4,""},
		{0,"Pola rabek poziom tyl",0,-0.8047,0.8115,0.2618,3.14159,0,1.34,0.1,0.06,"F2C230",4,""},
	} },
}
D.przedmioty["rycerz_nogawice"] = {
	nazwa = "Nogawice Rycerza",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "czlowiek",
	klasy = { "wojownik" },
	czescOd = "rycerz_zbroja",
	ukrywa = {},
	zestaw = "rycerz",
}
D.przedmioty["rycerz_nogawice"].segmenty = {
	{ id = "rycerz_nogawice_biodra", kosc = "LowerTorso", zakrywa = true, czesci = {
		{0,"LowerTorso",0,0,0,0,3.14159,0,2.2,0.4,1.2,"8B5A2B",1,""},
	} },
	{ id = "rycerz_nogawice_udo_l", kosc = "LeftUpperLeg", zakrywa = true, czesci = {
		{0,"LeftUpperLeg",0,0,0,0,3.14159,0,1.05,0.8,1.05,"A8B4C8",1,""},
		{0,"Udo plyta",0,0.05,-0.555,0,3.14159,0,0.8,0.6,0.06,"75839C",4,""},
	} },
	{ id = "rycerz_nogawice_udo_p", kosc = "RightUpperLeg", zakrywa = true, czesci = {
		{0,"RightUpperLeg",0,0,0,0,3.14159,0,1.05,0.8,1.05,"A8B4C8",1,""},
		{0,"Udo plyta",0,0.05,-0.555,0,3.14159,0,0.8,0.6,0.06,"75839C",4,""},
	} },
}
D.przedmioty["rycerz_pas"] = { nazwa = "Pas Rycerza", slot = "Belt", kategoria = "Armor", cialo = "czlowiek", klasy = { "wojownik" }, ukrywa = {}, zestaw = "rycerz" }
D.przedmioty["rycerz_pas"].segmenty = {
	{ id = "rycerz_pas_biodra", kosc = "LowerTorso", zakrywa = false, czesci = {
		{0,"Klamra",0,0,-0.64,0,3.14159,0,0.42,0.34,0.08,"A8B4C8",4,""},
		{0,"Klamra srodek",0,0,-0.68,0,3.14159,0,0.2,0.16,0.04,"5E3A1A",1,""},
	} },
}
D.przedmioty["rycerz_rekawice"] = { nazwa = "Rękawice Rycerza", slot = "Gloves", kategoria = "Armor", cialo = "czlowiek", klasy = { "wojownik" }, ukrywa = {}, zestaw = "rycerz" }
D.przedmioty["rycerz_rekawice"].segmenty = {
	{ id = "rycerz_rekawice_dlon_l", kosc = "LeftHand", zakrywa = true, czesci = {
		{0,"LeftHand",0,0,0,0,3.14159,0,0.9,0.35,0.9,"4D576D",1,""},
		{0,"Mankiet",0,0.195,0,0,3.14159,0,1.04,0.2,1.04,"A8B4C8",4,""},
	} },
	{ id = "rycerz_rekawice_dlon_p", kosc = "RightHand", zakrywa = true, czesci = {
		{0,"RightHand",0,0,0,0,3.14159,0,0.9,0.35,0.9,"4D576D",1,""},
		{0,"Mankiet",0,0.195,0,0,3.14159,0,1.04,0.2,1.04,"A8B4C8",4,""},
	} },
}
D.przedmioty["rycerz_buty"] = {
	nazwa = "Trzewiki z nagolennikami",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "czlowiek",
	klasy = { "wojownik" },
	ukrywa = {},
	zestaw = "rycerz",
}
D.przedmioty["rycerz_buty"].segmenty = {
	{ id = "rycerz_buty_golen_l", kosc = "LeftLowerLeg", zakrywa = true, czesci = {
		{0,"LeftLowerLeg",0,0,0,0,3.14159,0,1.05,0.75,1.05,"A8B4C8",1,""},
		{0,"Nakolannik",0,0.295,-0.585,0,3.14159,0,0.72,0.36,0.2,"75839C",4,""},
		{0,"Nagolennik",0,-0.12,-0.555,0,3.14159,0,0.62,0.42,0.06,"A8B4C8",4,""},
	} },
	{ id = "rycerz_buty_stopa_l", kosc = "LeftFoot", zakrywa = true, czesci = {
		{0,"LeftFoot",0,0,0,0,3.14159,0,1.05,0.35,1.35,"4D576D",1,""},
		{0,"Czubek",0,-0.02,-0.705,0,3.14159,0,0.95,0.28,0.1,"75839C",4,""},
		{0,"Podeszwa",0,-0.135,0,0,3.14159,0,1.09,0.08,1.39,"5E3A1A",3,""},
	} },
	{ id = "rycerz_buty_golen_p", kosc = "RightLowerLeg", zakrywa = true, czesci = {
		{0,"RightLowerLeg",0,0,0,0,3.14159,0,1.05,0.75,1.05,"A8B4C8",1,""},
		{0,"Nakolannik",0,0.295,-0.585,0,3.14159,0,0.72,0.36,0.2,"75839C",4,""},
		{0,"Nagolennik",0,-0.12,-0.555,0,3.14159,0,0.62,0.42,0.06,"A8B4C8",4,""},
	} },
	{ id = "rycerz_buty_stopa_p", kosc = "RightFoot", zakrywa = true, czesci = {
		{0,"RightFoot",0,0,0,0,3.14159,0,1.05,0.35,1.35,"4D576D",1,""},
		{0,"Czubek",0,-0.02,-0.705,0,3.14159,0,0.95,0.28,0.1,"75839C",4,""},
		{0,"Podeszwa",0,-0.135,0,0,3.14159,0,1.09,0.08,1.39,"5E3A1A",3,""},
	} },
}
D.przedmioty["rycerz_miecz"] = { nazwa = "Wielki miecz Rycerza", slot = "Weapon", kategoria = "Weapons", cialo = "dowolne", klasy = { "wojownik" }, ukrywa = {}, zestaw = "rycerz" }
D.przedmioty["rycerz_miecz"].segmenty = {
	{ id = "rycerz_miecz", kosc = "RightHand", zakrywa = false, grupa = "rycerz_miecz", zaczep = "RightGripAttachment", czesci = {
		{0,"Rekojesc",0,0,0,1.5708,-3.14159,0,0.24,1.05,0.24,"5E3A1A",3,""},
		{0,"Owijka",0,0,0.3,1.5708,-3.14159,0,0.28,0.07,0.28,"8B5A2B",3,""},
		{0,"Owijka",0,0,0,1.5708,-3.14159,0,0.28,0.07,0.28,"8B5A2B",3,""},
		{0,"Owijka",0,0,-0.3,1.5708,-3.14159,0,0.28,0.07,0.28,"8B5A2B",3,""},
		{0,"Glowica",0,0,0.66,1.5708,-3.14159,0,0.42,0.3,0.42,"F2C230",4,""},
		{0,"Glowica kamien",0,-0.23,0.66,1.5708,-3.14159,0,0.16,0.14,0.06,"6FA2F2",5,""},
		{0,"Jelec",0,0,-0.64,1.5708,-3.14159,0,1.1,0.24,0.36,"4D576D",4,""},
		{0,"Jelec koniec",-0.58,0,-0.74,1.5708,-3.14159,0,0.24,0.44,0.4,"F2C230",4,""},
		{0,"Jelec koniec",0.58,0,-0.74,1.5708,-3.14159,0,0.24,0.44,0.4,"F2C230",4,""},
		{0,"Jelec srodek",0,0,-0.66,1.5708,-3.14159,0,0.46,0.4,0.44,"F2C230",4,""},
		{0,"Klejnot",0,-0.235,-0.66,1.5708,-3.14159,0,0.2,0.2,0.06,"2C6BE0",5,""},
		{0,"Klejnot tyl",0,0.235,-0.66,1.5708,-3.14159,0,0.2,0.2,0.06,"2C6BE0",5,""},
		{0,"Klinga",0,0,-2.21,1.5708,-3.14159,0,0.62,2.7,0.16,"A8B4C8",4,""},
		{0,"Zbrocze",0,0,-2,1.5708,-3.14159,0,0.14,2.2,0.2,"75839C",4,""},
		{3,"Sztych",-0.155,0,-3.86,0,1.5708,-1.5708,0.16,0.6,0.31,"A8B4C8",4,""},
		{3,"Sztych 2",0.155,0,-3.86,0,-1.5708,1.5708,0.16,0.6,0.31,"A8B4C8",4,""},
	} },
}
D.przedmioty["rycerz_tarcza"] = { nazwa = "Tarcza Rycerza", slot = "OffHand", kategoria = "Weapons", cialo = "dowolne", klasy = { "wojownik" }, ukrywa = {}, zestaw = "rycerz" }
D.przedmioty["rycerz_tarcza"].segmenty = {
	{ id = "rycerz_tarcza", kosc = "LeftHand", zakrywa = false, grupa = "rycerz_tarcza", zaczep = "LeftGripAttachment", czesci = {
		{0,"Pas",-0.6,0.3,0,0,3.14159,0,0.24,0.12,0.44,"5E3A1A",3,""},
		{0,"Pas",-0.6,0.7,0,0,3.14159,0,0.24,0.12,0.44,"5E3A1A",3,""},
		{0,"Rama",-0.78,0.85,0,0,-1.74533,0,1.5,0.7,0.12,"F2C230",4,""},
		{3,"Rama szpic",-0.7149,-0.05,-0.3693,0,-0.17453,3.14159,0.12,1.1,0.75,"F2C230",4,""},
		{3,"Rama szpic 2",-0.8451,-0.05,0.3693,0,2.96706,3.14159,0.12,1.1,0.75,"F2C230",4,""},
		{0,"Pole",-0.8489,0.84,-0.0122,0,-1.74533,0,1.28,0.64,0.06,"2C6BE0",3,""},
		{3,"Pole szpic",-0.7933,0.04,-0.3273,0,-0.17453,3.14159,0.06,0.96,0.64,"2C6BE0",3,""},
		{3,"Pole szpic 2",-0.9045,0.04,0.3029,0,2.96706,3.14159,0.06,0.96,0.64,"2C6BE0",3,""},
		{0,"Glowa tarczy",-0.8637,1.02,-0.0148,0,-1.74533,0,1.28,0.26,0.06,"A8B4C8",4,""},
		{0,"Nit",-0.985,1.02,0.4716,0,-1.74533,0,0.08,0.08,0.04,"F2C230",4,""},
		{0,"Nit 2",-0.8114,1.02,-0.5132,0,-1.74533,0,0.08,0.08,0.04,"F2C230",4,""},
		{0,"Godlo",-0.8883,0.42,-0.0191,0,-1.74533,0.7854,0.5,0.5,0.05,"F2C230",4,""},
		{0,"Godlo srodek",-0.9179,0.42,-0.0243,0,-1.74533,0.7854,0.24,0.24,0.04,"1F4A9E",2,""},
		{0,"Tyl",-0.7012,0.65,0.0139,0,-1.74533,0,0.9,0.8,0.06,"4D576D",4,""},
	} },
}
D.przedmioty["zwiadowca_kaptur"] = {
	nazwa = "Kaptur z peleryną",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "czlowiek",
	klasy = { "zwiadowca" },
	ukrywa = { "Wlosy" },
	zestaw = "zwiadowca",
}
D.przedmioty["zwiadowca_kaptur"].segmenty = {
	{ id = "zwiadowca_kaptur_glowa", kosc = "Head", zakrywa = false, czesci = {
		{0,"Kaptur bok L",-0.86,-0.02,0.08,0,3.14159,0,0.12,1.52,1.71,"3F9B4A",3,""},
		{0,"Podszewka L",-0.79,-0.08,-0.76,0,3.14159,0,0.1,1.3,0.08,"26633A",3,""},
		{0,"Kaptur bok P",0.86,-0.02,0.08,0,3.14159,0,0.12,1.52,1.71,"3F9B4A",3,""},
		{0,"Podszewka P",0.79,-0.08,-0.76,0,3.14159,0,0.1,1.3,0.08,"26633A",3,""},
		{0,"Kaptur tyl",0,-0.02,0.875,0,3.14159,0,1.84,1.52,0.12,"3F9B4A",3,""},
		{0,"Kaptur tyl szew",0,0,0.95,0,3.14159,0,0.1,1.4,0.04,"26633A",3,""},
		{0,"Kaptur czubek",0,0.92,0.38,0,3.14159,0,0.92,0.38,0.855,"3F9B4A",3,""},
		{3,"Kaptur czubek 2",-0.69,0.92,0.38,0,1.5708,0,0.855,0.38,0.46,"3F9B4A",3,""},
		{3,"Kaptur czubek 3",0.69,0.92,0.38,0,-1.5708,0,0.855,0.38,0.46,"3F9B4A",3,""},
		{3,"Kaptur czubek 4",0,0.92,-0.4062,0,0,0,0.92,0.38,0.7175,"3F9B4A",3,""},
		{3,"Kaptur czubek 5",0,0.92,0.9263,0,3.14159,0,0.92,0.38,0.2375,"3F9B4A",3,""},
		{4,"Kaptur czubek 6",-0.69,0.92,-0.4062,0,-1.5708,0,0.7175,0.38,0.46,"3F9B4A",3,""},
		{4,"Kaptur czubek 7",0.69,0.92,-0.4062,0,3.14159,0,0.46,0.38,0.7175,"3F9B4A",3,""},
		{4,"Kaptur czubek 8",-0.69,0.92,0.9263,0,0,0,0.46,0.38,0.2375,"3F9B4A",3,""},
		{4,"Kaptur czubek 9",0.69,0.92,0.9263,0,1.5708,0,0.2375,0.38,0.46,"3F9B4A",3,""},
		{0,"Podszewka gora",0,0.69,-0.775,0,3.14159,0,1.72,0.2,0.12,"26633A",3,""},
		{0,"Daszek",0,0.81,-0.785,0,3.14159,0,1.86,0.16,0.14,"3F9B4A",3,""},
		{0,"Daszek szpic",0,0.73,-0.825,0,3.14159,0.7854,0.34,0.34,0.08,"3F9B4A",3,""},
		{0,"Kaptur szpic",0,0.9626,0.8311,-1.32645,3.14159,0,0.5,0.64,0.36,"3F9B4A",3,""},
		{3,"Kaptur szpic 2",-0.335,0.9626,0.8311,0,1.5708,1.32645,0.36,0.64,0.17,"3F9B4A",3,""},
		{3,"Kaptur szpic 3",0.335,0.9626,0.8311,0,-1.5708,-1.32645,0.36,0.64,0.17,"3F9B4A",3,""},
		{3,"Kaptur szpic 4",0,1.1955,0.773,1.32645,0,0,0.5,0.64,0.12,"3F9B4A",3,""},
		{3,"Kaptur szpic 5",0,0.7297,0.8892,-1.32645,3.14159,0,0.5,0.64,0.12,"3F9B4A",3,""},
		{4,"Kaptur szpic 6",-0.335,1.1955,0.773,0,-1.5708,-1.32645,0.12,0.64,0.17,"3F9B4A",3,""},
		{4,"Kaptur szpic 7",0.335,1.1955,0.773,-1.32645,3.14159,0,0.17,0.64,0.12,"3F9B4A",3,""},
		{4,"Kaptur szpic 8",-0.335,0.7297,0.8892,1.32645,0,0,0.17,0.64,0.12,"3F9B4A",3,""},
		{4,"Kaptur szpic 9",0.335,0.7297,0.8892,0,1.5708,1.32645,0.12,0.64,0.17,"3F9B4A",3,""},
		{4,"Kaptur szpic koniec",-0.13,1.1764,1.4113,0,-1.5708,-1.25664,0.25,0.66,0.26,"3F9B4A",3,""},
		{4,"Kaptur szpic koniec 2",0.13,1.1764,1.4113,-1.25664,3.14159,0,0.26,0.66,0.25,"3F9B4A",3,""},
		{4,"Kaptur szpic koniec 3",-0.13,0.9957,1.47,1.25664,0,0,0.26,0.66,0.13,"3F9B4A",3,""},
		{4,"Kaptur szpic koniec 4",0.13,0.9957,1.47,0,1.5708,1.25664,0.13,0.66,0.26,"3F9B4A",3,""},
	} },
	{ id = "zwiadowca_kaptur_tulow", kosc = "UpperTorso", zakrywa = false, czesci = {
		{0,"Kaptur kolnierz",0,0.85,0.04,0,3.14159,0,1.62,0.3,1.16,"3F9B4A",3,""},
		{3,"Kaptur kolnierz 2",-0.9,0.85,0.04,0,1.5708,0,1.16,0.3,0.18,"3F9B4A",3,""},
		{3,"Kaptur kolnierz 3",0.9,0.85,0.04,0,-1.5708,0,1.16,0.3,0.18,"3F9B4A",3,""},
		{3,"Kaptur kolnierz 4",0,0.85,-0.585,0,0,0,1.62,0.3,0.09,"3F9B4A",3,""},
		{3,"Kaptur kolnierz 5",0,0.85,0.665,0,3.14159,0,1.62,0.3,0.09,"3F9B4A",3,""},
		{4,"Kaptur kolnierz 6",-0.9,0.85,-0.585,0,-1.5708,0,0.09,0.3,0.18,"3F9B4A",3,""},
		{4,"Kaptur kolnierz 7",0.9,0.85,-0.585,0,3.14159,0,0.18,0.3,0.09,"3F9B4A",3,""},
		{4,"Kaptur kolnierz 8",-0.9,0.85,0.665,0,0,0,0.18,0.3,0.09,"3F9B4A",3,""},
		{4,"Kaptur kolnierz 9",0.9,0.85,0.665,0,1.5708,0,0.09,0.3,0.18,"3F9B4A",3,""},
		{0,"Peleryna barki",0,0.71,0.04,0,3.14159,0,2.3,0.18,1.34,"3F9B4A",3,""},
		{0,"Peleryna przod",-0.82,0.45,-0.67,0,3.14159,0,0.44,0.44,0.06,"3F9B4A",3,""},
		{0,"Peleryna przod lisc",-0.82,0.23,-0.665,0,3.14159,0.7854,0.31,0.31,0.05,"3F9B4A",3,""},
		{0,"Peleryna przod",0.82,0.45,-0.67,0,3.14159,0,0.44,0.44,0.06,"3F9B4A",3,""},
		{0,"Peleryna przod lisc",0.82,0.23,-0.665,0,3.14159,0.7854,0.31,0.31,0.05,"3F9B4A",3,""},
		{0,"Peleryna plecy",0,-0.05,0.66,0,3.14159,0,2.24,1.4,0.08,"3F9B4A",3,""},
		{0,"Peleryna lisc 0",0.72,-0.73,0.66,0,3.14159,0.7854,0.52,0.52,0.08,"3F9B4A",3,""},
		{0,"Peleryna zylka 0",0.72,-0.69,0.71,0,3.14159,0,0.05,0.4,0.03,"26633A",3,""},
		{0,"Peleryna lisc 1",0,-0.73,0.66,0,3.14159,0.7854,0.52,0.52,0.08,"3F9B4A",3,""},
		{0,"Peleryna zylka 1",0,-0.69,0.71,0,3.14159,0,0.05,0.4,0.03,"26633A",3,""},
		{0,"Peleryna lisc 2",-0.72,-0.73,0.66,0,3.14159,0.7854,0.52,0.52,0.08,"3F9B4A",3,""},
		{0,"Peleryna zylka 2",-0.72,-0.69,0.71,0,3.14159,0,0.05,0.4,0.03,"26633A",3,""},
	} },
}
D.przedmioty["zwiadowca_kurtka"] = {
	nazwa = "Skórzany kirys z tuniką",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "czlowiek",
	klasy = { "zwiadowca" },
	ukrywa = {},
	zestaw = "zwiadowca",
}
D.przedmioty["zwiadowca_kurtka"].segmenty = {
	{ id = "zwiadowca_kurtka_tulow", kosc = "UpperTorso", zakrywa = true, czesci = {
		{0,"Tunika",0,0,0,0,3.14159,0,2.14,1.5,1.14,"3F9B4A",1,""},
		{0,"Kirys",0,-0.14,0,0,3.14159,0,2.22,1.2,1.24,"8A5530",3,""},
		{0,"Kirys brzeg",0,-0.55,0,0,3.14159,0,2.26,0.1,1.28,"553319",3,""},
		{0,"Przeszycie",-0.42,-0.1,-0.635,0,3.14159,0,0.05,0.8,0.04,"553319",3,""},
		{0,"Sznurowanie 0",-0.42,0.05,-0.655,0,3.14159,0.43633,0.22,0.05,0.03,"C49A62",3,""},
		{0,"Sznurowanie 1",-0.42,-0.2,-0.655,0,3.14159,0.43633,0.22,0.05,0.03,"C49A62",3,""},
		{0,"Chusta",0,0.79,-0.1,0,3.14159,0,1.3,0.28,1.06,"FF9F1C",3,""},
		{0,"Chusta wezel",-0.3,0.61,-0.67,0,3.14159,0,0.3,0.24,0.14,"FF9F1C",3,""},
		{0,"Chusta koniec",-0.4181,0.2771,-0.67,0,0,2.89725,0.08,0.5,0.06,"FF9F1C",3,""},
		{3,"Chusta koniec 2",-0.5054,0.2989,-0.67,0.24435,1.5708,3.14159,0.06,0.5,0.1,"FF9F1C",3,""},
		{3,"Chusta koniec 3",-0.3308,0.2553,-0.67,-0.24435,-1.5708,3.14159,0.06,0.5,0.1,"FF9F1C",3,""},
	} },
	{ id = "zwiadowca_kurtka_ramie_l", kosc = "LeftUpperArm", zakrywa = true, czesci = {
		{0,"Rekaw",0,-0.02,0,0,3.14159,0,0.89,0.91,0.89,"3F9B4A",1,""},
		{0,"Naramiennik",-0.05,0.355,0,0,3.14159,-0.13963,0.97,0.26,1.01,"8A5530",3,""},
		{0,"Naramiennik brzeg",-0.08,0.205,0,0,3.14159,-0.13963,0.91,0.1,0.97,"553319",3,""},
	} },
	{ id = "zwiadowca_kurtka_przedramie_l", kosc = "LeftLowerArm", zakrywa = true, czesci = {
		{0,"Karwasz",0,0,0,0,3.14159,0,0.91,0.75,0.91,"8A5530",3,""},
		{0,"Karwasz brzeg",0,0.315,0,0,3.14159,0,0.97,0.12,0.97,"553319",3,""},
		{0,"Karwasz sznur 0",-0.475,0.12,0,0,3.14159,0,0.04,0.06,0.5,"C49A62",3,""},
		{0,"Karwasz sznur 1",-0.475,-0.12,0,0,3.14159,0,0.04,0.06,0.5,"C49A62",3,""},
	} },
	{ id = "zwiadowca_kurtka_ramie_p", kosc = "RightUpperArm", zakrywa = true, czesci = {
		{0,"Rekaw",0,-0.02,0,0,3.14159,0,0.89,0.91,0.89,"3F9B4A",1,""},
		{0,"Naramiennik",0.05,0.355,0,0,3.14159,0.13963,0.97,0.26,1.01,"8A5530",3,""},
		{0,"Naramiennik brzeg",0.08,0.205,0,0,3.14159,0.13963,0.91,0.1,0.97,"553319",3,""},
	} },
	{ id = "zwiadowca_kurtka_przedramie_p", kosc = "RightLowerArm", zakrywa = true, czesci = {
		{0,"Karwasz",0,0,0,0,3.14159,0,0.91,0.75,0.91,"8A5530",3,""},
		{0,"Karwasz brzeg",0,0.315,0,0,3.14159,0,0.97,0.12,0.97,"553319",3,""},
		{0,"Karwasz sznur 0",0.475,0.12,0,0,3.14159,0,0.04,0.06,0.5,"C49A62",3,""},
		{0,"Karwasz sznur 1",0.475,-0.12,0,0,3.14159,0,0.04,0.06,0.5,"C49A62",3,""},
	} },
	{ id = "zwiadowca_kurtka_udo_l", kosc = "LeftUpperLeg", zakrywa = false, czesci = {
		{0,"Pola",0,0.2,0,0,3.14159,0,1.09,0.42,1.09,"3F9B4A",3,""},
		{0,"Pola lisc",-0.12,-0.02,-0.535,0,3.14159,0.7854,0.3,0.3,0.04,"3F9B4A",3,""},
		{0,"Pola lisc tyl",-0.12,-0.02,0.535,0,3.14159,0.7854,0.3,0.3,0.04,"3F9B4A",3,""},
	} },
	{ id = "zwiadowca_kurtka_udo_p", kosc = "RightUpperLeg", zakrywa = false, czesci = {
		{0,"Pola",0,0.2,0,0,3.14159,0,1.09,0.42,1.09,"3F9B4A",3,""},
		{0,"Pola lisc",0.12,-0.02,-0.535,0,3.14159,0.7854,0.3,0.3,0.04,"3F9B4A",3,""},
		{0,"Pola lisc tyl",0.12,-0.02,0.535,0,3.14159,0.7854,0.3,0.3,0.04,"3F9B4A",3,""},
	} },
}
D.przedmioty["zwiadowca_spodnie"] = {
	nazwa = "Spodnie Zwiadowcy",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "czlowiek",
	klasy = { "zwiadowca" },
	czescOd = "zwiadowca_kurtka",
	ukrywa = {},
	zestaw = "zwiadowca",
}
D.przedmioty["zwiadowca_spodnie"].segmenty = {
	{ id = "zwiadowca_spodnie_biodra", kosc = "LowerTorso", zakrywa = true, czesci = {
		{0,"Biodra",0,0,0,0,3.14159,0,2.14,0.4,1.14,"26633A",1,""},
	} },
	{ id = "zwiadowca_spodnie_udo_l", kosc = "LeftUpperLeg", zakrywa = true, czesci = {
		{0,"Udo",0,0,0,0,3.14159,0,0.99,0.8,0.99,"26633A",1,""},
	} },
	{ id = "zwiadowca_spodnie_udo_p", kosc = "RightUpperLeg", zakrywa = true, czesci = {
		{0,"Udo",0,0,0,0,3.14159,0,0.99,0.8,0.99,"26633A",1,""},
	} },
}
D.przedmioty["zwiadowca_pas"] = { nazwa = "Pas z sakwą", slot = "Belt", kategoria = "Armor", cialo = "czlowiek", klasy = { "zwiadowca" }, ukrywa = {}, zestaw = "zwiadowca" }
D.przedmioty["zwiadowca_pas"].segmenty = {
	{ id = "zwiadowca_pas_biodra", kosc = "LowerTorso", zakrywa = false, czesci = {
		{0,"Pas",0,0.04,0,0,3.14159,0,2.24,0.26,1.24,"553319",3,""},
		{0,"Klamra",0,0.04,-0.64,0,3.14159,0,0.34,0.28,0.06,"C49A62",3,""},
		{0,"Klamra srodek",0,0.04,-0.675,0,3.14159,0,0.16,0.12,0.03,"553319",1,""},
		{0,"Sakwa",-0.78,-0.12,0.72,0,3.14159,0,0.46,0.42,0.26,"8A5530",3,""},
		{0,"Sakwa klapka",-0.78,0.02,0.86,0,3.14159,0,0.48,0.18,0.04,"553319",3,""},
	} },
}
D.przedmioty["zwiadowca_rekawice"] = {
	nazwa = "Rękawice bez palców",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "czlowiek",
	klasy = { "zwiadowca" },
	ukrywa = {},
	zestaw = "zwiadowca",
}
D.przedmioty["zwiadowca_rekawice"].segmenty = {
	{ id = "zwiadowca_rekawice_dlon_l", kosc = "LeftHand", zakrywa = true, czesci = {
		{0,"Dlon",0,0,0,0,3.14159,0,0.86,0.35,0.86,"F5C9A0",1,""},
		{0,"Rekawica",0,0.125,0,0,3.14159,0,0.9,0.12,0.9,"553319",3,""},
	} },
	{ id = "zwiadowca_rekawice_dlon_p", kosc = "RightHand", zakrywa = true, czesci = {
		{0,"Dlon",0,0,0,0,3.14159,0,0.86,0.35,0.86,"F5C9A0",1,""},
		{0,"Rekawica",0,0.125,0,0,3.14159,0,0.9,0.12,0.9,"553319",3,""},
	} },
}
D.przedmioty["zwiadowca_buty"] = {
	nazwa = "Buty z wywiniętą cholewą",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "czlowiek",
	klasy = { "zwiadowca" },
	ukrywa = {},
	zestaw = "zwiadowca",
}
D.przedmioty["zwiadowca_buty"].segmenty = {
	{ id = "zwiadowca_buty_golen_l", kosc = "LeftLowerLeg", zakrywa = true, czesci = {
		{0,"Cholewa",0,-0.04,0,0,3.14159,0,0.99,0.67,0.99,"8A5530",3,""},
		{0,"Cholewa wywiniecie",0,0.275,0,0,3.14159,0,1.11,0.2,1.11,"C49A62",3,""},
		{0,"Cholewa pasek",0,-0.12,-0.515,0,3.14159,0,0.85,0.08,0.06,"553319",3,""},
	} },
	{ id = "zwiadowca_buty_stopa_l", kosc = "LeftFoot", zakrywa = true, czesci = {
		{0,"But",0,0.02,0,0,3.14159,0,0.99,0.31,1.35,"553319",1,""},
		{0,"Podeszwa",0,-0.135,-0.02,0,3.14159,0,1.05,0.08,1.39,"8A5530",3,""},
		{0,"Czubek",0,-0.02,-0.695,0,3.14159,0,0.81,0.24,0.1,"553319",3,""},
	} },
	{ id = "zwiadowca_buty_golen_p", kosc = "RightLowerLeg", zakrywa = true, czesci = {
		{0,"Cholewa",0,-0.04,0,0,3.14159,0,0.99,0.67,0.99,"8A5530",3,""},
		{0,"Cholewa wywiniecie",0,0.275,0,0,3.14159,0,1.11,0.2,1.11,"C49A62",3,""},
		{0,"Cholewa pasek",0,-0.12,-0.515,0,3.14159,0,0.85,0.08,0.06,"553319",3,""},
	} },
	{ id = "zwiadowca_buty_stopa_p", kosc = "RightFoot", zakrywa = true, czesci = {
		{0,"But",0,0.02,0,0,3.14159,0,0.99,0.31,1.35,"553319",1,""},
		{0,"Podeszwa",0,-0.135,-0.02,0,3.14159,0,1.05,0.08,1.39,"8A5530",3,""},
		{0,"Czubek",0,-0.02,-0.695,0,3.14159,0,0.81,0.24,0.1,"553319",3,""},
	} },
}
D.przedmioty["zwiadowca_luk"] = { nazwa = "Łuk z kołczanem", slot = "OffHand", kategoria = "Weapons", cialo = "czlowiek", klasy = { "zwiadowca" }, ukrywa = {}, zestaw = "zwiadowca" }
D.przedmioty["zwiadowca_luk"].segmenty = {
	{ id = "zwiadowca_luk_tulow", kosc = "UpperTorso", zakrywa = false, czesci = {
		{0,"Pas kolczanu",0.05,-0.02,-0.65,0,3.14159,-0.73304,2,0.2,0.05,"553319",3,""},
		{0,"Pas kolczanu tyl",0.05,-0.02,0.65,0,3.14159,-0.73304,2,0.2,0.05,"553319",3,""},
		{0,"Sprzaczka pasa",0.32,0.27,-0.685,0,3.14159,-0.73304,0.2,0.2,0.04,"C49A62",3,""},
		{0,"Kolczan",0.16,0.08,0.96,0,3.14159,0.87266,0.56,1.8,0.46,"8A5530",3,""},
		{0,"Kolczan dno",-0.4988,-0.4728,0.96,0,3.14159,0.87266,0.6,0.14,0.5,"553319",3,""},
		{0,"Kolczan wylot",0.8188,0.6328,0.96,0,3.14159,0.87266,0.62,0.14,0.52,"553319",3,""},
		{0,"Kolczan pas",0.3132,0.2086,1.2,0,3.14159,0.87266,0.6,0.12,0.04,"553319",3,""},
		{0,"Drzewce 0",1.2722,0.7709,0.88,0,3.14159,1.01229,0.06,0.8,0.06,"C49A62",3,""},
		{0,"Lotka 0",1.5097,0.9193,0.88,0,3.14159,1.01229,0.2,0.3,0.04,"FF9F1C",3,""},
		{0,"Lotka 0 b",1.5097,0.9193,0.88,0,3.14159,1.01229,0.04,0.3,0.2,"FF9F1C",3,""},
		{0,"Drzewce 1",1.1151,1.0768,1.04,0,3.14159,0.76794,0.06,0.95,0.06,"C49A62",3,""},
		{0,"Lotka 1",1.3617,1.3322,1.04,0,3.14159,0.76794,0.2,0.3,0.04,"FF9F1C",3,""},
		{0,"Lotka 1 b",1.3617,1.3322,1.04,0,3.14159,0.76794,0.04,0.3,0.2,"FF9F1C",3,""},
		{0,"Drzewce 2",1.1099,0.8771,0.84,0,3.14159,0.87266,0.06,0.68,0.06,"C49A62",3,""},
		{0,"Lotka 2",1.2784,1.0185,0.84,0,3.14159,0.87266,0.2,0.3,0.04,"FF9F1C",3,""},
		{0,"Lotka 2 b",1.2784,1.0185,0.84,0,3.14159,0.87266,0.04,0.3,0.2,"FF9F1C",3,""},
	} },
	{ id = "zwiadowca_luk", kosc = "LeftHand", zakrywa = false, grupa = "zwiadowca_luk", zaczep = "LeftGripAttachment", czesci = {
		{0,"Majdan",0,0,0,1.5708,-3.14159,0,0.24,1,0.3,"553319",3,""},
		{0,"Owijka",0,0,0.28,1.5708,-3.14159,0,0.28,0.07,0.34,"C49A62",3,""},
		{0,"Owijka",0,0,0,1.5708,-3.14159,0,0.28,0.07,0.34,"C49A62",3,""},
		{0,"Owijka",0,0,-0.28,1.5708,-3.14159,0,0.28,0.07,0.34,"C49A62",3,""},
		{0,"Ramie 0 gora",0,0.0758,-0.7443,1.29154,3.14159,0,0.2,0.61,0.26,"A8692E",3,""},
		{0,"Ramie 1 gora",0,0.2962,-1.1811,0.87266,3.14159,0,0.17,0.51,0.22,"A8692E",3,""},
		{0,"Ramie 2 gora",0,0.4191,-1.4765,1.39626,0,3.14159,0.14,0.31,0.17,"A8692E",3,""},
		{0,"Okucie gora",0,0.3974,-1.5996,1.5708,-3.14159,0,0.17,0.12,0.2,"C49A62",3,""},
		{0,"Pierscien gora",0,0,-0.53,1.5708,-3.14159,0,0.27,0.08,0.32,"553319",3,""},
		{0,"Ramie 0 dol",0,0.0758,0.7443,1.29154,0,3.14159,0.2,0.61,0.26,"A8692E",3,""},
		{0,"Ramie 1 dol",0,0.2962,1.1811,0.87266,0,3.14159,0.17,0.51,0.22,"A8692E",3,""},
		{0,"Ramie 2 dol",0,0.4191,1.4765,1.39626,3.14159,0,0.14,0.31,0.17,"A8692E",3,""},
		{0,"Okucie dol",0,0.3974,1.5996,1.5708,-3.14159,0,0.17,0.12,0.2,"C49A62",3,""},
		{0,"Pierscien dol",0,0,0.53,1.5708,-3.14159,0,0.27,0.08,0.32,"553319",3,""},
		{0,"Cieciwa",0,0.3974,0,1.5708,-3.14159,0,0.04,3.1992,0.04,"C49A62",3,""},
	} },
}
D.przedmioty["zwiadowca_sztylet"] = { nazwa = "Sztylet Zwiadowcy", slot = "Weapon", kategoria = "Weapons", cialo = "dowolne", klasy = { "zwiadowca" }, ukrywa = {}, zestaw = "zwiadowca" }
D.przedmioty["zwiadowca_sztylet"].segmenty = {
	{ id = "zwiadowca_sztylet", kosc = "RightHand", zakrywa = false, grupa = "zwiadowca_sztylet", zaczep = "RightGripAttachment", czesci = {
		{0,"Rekojesc",0,0,0,1.5708,-3.14159,0,0.2,1,0.2,"553319",3,""},
		{0,"Owijka",0,0,0.25,1.5708,-3.14159,0,0.24,0.07,0.24,"8A5530",3,""},
		{0,"Owijka",0,0,-0.05,1.5708,-3.14159,0,0.24,0.07,0.24,"8A5530",3,""},
		{0,"Owijka",0,0,-0.35,1.5708,-3.14159,0,0.24,0.07,0.24,"8A5530",3,""},
		{0,"Glowica",0,0,0.57,1.5708,-3.14159,0,0.3,0.2,0.3,"C49A62",3,""},
		{0,"Glowica kamien",0,-0.16,0.57,1.5708,-3.14159,0,0.12,0.1,0.04,"FF9F1C",2,""},
		{0,"Jelec",0,0,-0.56,1.5708,-3.14159,0,0.62,0.14,0.24,"7F8A9A",4,""},
		{0,"Jelec koniec",-0.33,0,-0.62,1.5708,-3.14159,0,0.12,0.24,0.24,"7F8A9A",4,""},
		{0,"Jelec koniec",0.33,0,-0.62,1.5708,-3.14159,0,0.12,0.24,0.24,"7F8A9A",4,""},
		{0,"Ostrze dol",0,0,-0.86,-1.5708,-3.14159,0,0.24,0.46,0.1,"B9C3D0",4,""},
		{3,"Ostrze dol 2",-0.165,0,-0.86,0,1.5708,1.5708,0.1,0.46,0.09,"B9C3D0",4,""},
		{3,"Ostrze dol 3",0.165,0,-0.86,0,-1.5708,-1.5708,0.1,0.46,0.09,"B9C3D0",4,""},
		{3,"Ostrze gora",-0.105,0,-1.43,0,1.5708,-1.5708,0.06,0.68,0.21,"B9C3D0",4,""},
		{3,"Ostrze gora 2",0.105,0,-1.43,0,-1.5708,1.5708,0.06,0.68,0.21,"B9C3D0",4,""},
		{4,"Ostrze gora 3",-0.105,-0.04,-1.43,0,-1.5708,1.5708,0.02,0.68,0.21,"B9C3D0",4,""},
		{4,"Ostrze gora 4",0.105,-0.04,-1.43,1.5708,-3.14159,0,0.21,0.68,0.02,"B9C3D0",4,""},
		{4,"Ostrze gora 5",-0.105,0.04,-1.43,-1.5708,0,0,0.21,0.68,0.02,"B9C3D0",4,""},
		{4,"Ostrze gora 6",0.105,0.04,-1.43,0,1.5708,-1.5708,0.02,0.68,0.21,"B9C3D0",4,""},
		{0,"Zbrocze",0,0,-1.05,1.5708,-3.14159,0,0.07,0.62,0.12,"7F8A9A",4,""},
	} },
}
D.przedmioty["kot_mag_kapelusz"] = { nazwa = "Kapelusz Kota-Maga", slot = "Helmet", kategoria = "Armor", cialo = "kot", klasy = { "mag" }, ukrywa = {}, zestaw = "kot_mag" }
D.przedmioty["kot_mag_kapelusz"].segmenty = {
	{ id = "kot_mag_kapelusz", kosc = "HatPivot", zakrywa = false, grupa = "kot_mag_kapelusz", zaczep = "KapeluszAttachment", czesci = {
		{0,"Rondo",0,0.08,0,0,3.14159,1.5708,0.12,2.25,2.05,"7B45CC",3,"Cylinder"},
		{0,"Rondo spod",0,0.02,0,0,3.14159,1.5708,0.03,2.05,1.85,"4F2A93",3,"Cylinder"},
		{0,"Glowa kapelusza",0,0.6,0,0,3.14159,0,0.78,0.95,0.72,"7B45CC",3,""},
		{3,"Glowa kapelusza 2",-0.5075,0.6,0,0,1.5708,0,0.72,0.95,0.235,"7B45CC",3,""},
		{3,"Glowa kapelusza 3",0.5075,0.6,0,0,-1.5708,0,0.72,0.95,0.235,"7B45CC",3,""},
		{3,"Glowa kapelusza 4",0,0.6,-0.4675,0,0,0,0.78,0.95,0.215,"7B45CC",3,""},
		{3,"Glowa kapelusza 5",0,0.6,0.4675,0,3.14159,0,0.78,0.95,0.215,"7B45CC",3,""},
		{4,"Glowa kapelusza 6",-0.5075,0.6,-0.4675,0,-1.5708,0,0.215,0.95,0.235,"7B45CC",3,""},
		{4,"Glowa kapelusza 7",0.5075,0.6,-0.4675,0,3.14159,0,0.235,0.95,0.215,"7B45CC",3,""},
		{4,"Glowa kapelusza 8",-0.5075,0.6,0.4675,0,0,0,0.235,0.95,0.215,"7B45CC",3,""},
		{4,"Glowa kapelusza 9",0.5075,0.6,0.4675,0,1.5708,0,0.215,0.95,0.235,"7B45CC",3,""},
		{0,"Wstazka",0,0.28,0,0,3.14159,0,1.31,0.24,1.21,"F7C531",3,""},
		{0,"Klamra",0,0.28,-0.6,0,3.14159,0,0.34,0.3,0.08,"F2C230",4,""},
		{0,"Klamra srodek",0,0.28,-0.64,0,3.14159,0,0.14,0.12,0.04,"4F2A93",1,""},
		{4,"Szpic",-0.155,1.5144,0.0661,-0.09707,-1.53144,-0.38588,0.495,0.84,0.4,"7B45CC",3,""},
		{4,"Szpic 2",0.2428,1.4757,0.0505,-0.38397,3.14159,0.10472,0.4,0.84,0.495,"7B45CC",3,""},
		{4,"Szpic 3",-0.155,1.374,0.4138,0.38397,0,-0.10472,0.4,0.84,0.255,"7B45CC",3,""},
		{4,"Szpic 4",0.2428,1.3352,0.3981,0.09707,1.61015,0.38588,0.255,0.84,0.4,"7B45CC",3,""},
		{0,"Gwiazdka",-0.38,0.64,-0.44,0.17453,3.14159,0.7854,0.16,0.16,0.06,"F7C531",5,""},
	} },
}
D.przedmioty["kot_mag_szata"] = { nazwa = "Szata Kota-Maga", slot = "Chest", kategoria = "Armor", cialo = "kot", klasy = { "mag" }, ukrywa = {}, zestaw = "kot_mag" }
D.przedmioty["kot_mag_szata"].segmenty = {
	{ id = "kot_mag_szata_tulow", kosc = "UpperTorso", zakrywa = true, czesci = {
		{0,"Szata gora",0,0,0,0,3.14159,0,1.4,0.87,1.05,"7B45CC",3,""},
		{0,"Piers",0,0.225,-0.537,0,3.14159,0,0.36,0.36,0.04,"FFD9A6",3,""},
		{0,"Kolnierz",-0.17,0.225,-0.555,0,3.14159,0.48869,0.15,0.52,0.06,"4F2A93",3,""},
		{0,"Kolnierz",0.17,0.225,-0.555,0,3.14159,-0.48869,0.15,0.52,0.06,"4F2A93",3,""},
		{0,"Listwa",0,-0.12,-0.545,0,3.14159,0,0.16,0.6,0.05,"4F2A93",3,""},
		{0,"Zapinka",0,0.04,-0.575,0,3.14159,0.7854,0.26,0.26,0.06,"F2C230",4,""},
		{0,"Klejnot",0,0.04,-0.615,0,3.14159,0.7854,0.13,0.13,0.04,"9B4DFF",5,""},
		{0,"Ramiona",0,0.395,0,0,3.14159,0,1.56,0.16,1.17,"4F2A93",3,""},
		{0,"Kaptur",0,0.305,0.595,0,3.14159,0,1,0.5,0.26,"4F2A93",3,""},
		{3,"Kaptur szpic",0,-0.075,0.615,0,3.14159,3.14159,0.5,0.3,0.2,"4F2A93",3,""},
	} },
	{ id = "kot_mag_szata_ramie_l", kosc = "LeftUpperArm", zakrywa = true, czesci = {
		{0,"Rekaw",0,0,0,0,3.14159,0,0.5,0.48,0.5,"7B45CC",3,""},
	} },
	{ id = "kot_mag_szata_przedramie_l", kosc = "LeftLowerArm", zakrywa = true, czesci = {
		{0,"Mankiet",0,-0.06,0,0,0,3.14159,0.5,0.48,0.5,"7B45CC",3,""},
		{3,"Mankiet 2",-0.315,-0.06,0,0,1.5708,3.14159,0.5,0.48,0.13,"7B45CC",3,""},
		{3,"Mankiet 3",0.315,-0.06,0,0,-1.5708,3.14159,0.5,0.48,0.13,"7B45CC",3,""},
		{3,"Mankiet 4",0,-0.06,0.315,0,3.14159,-3.14159,0.5,0.48,0.13,"7B45CC",3,""},
		{3,"Mankiet 5",0,-0.06,-0.315,0,0,3.14159,0.5,0.48,0.13,"7B45CC",3,""},
		{4,"Mankiet 6",-0.315,-0.06,0.315,0,-1.5708,3.14159,0.13,0.48,0.13,"7B45CC",3,""},
		{4,"Mankiet 7",0.315,-0.06,0.315,0,0,3.14159,0.13,0.48,0.13,"7B45CC",3,""},
		{4,"Mankiet 8",-0.315,-0.06,-0.315,0,3.14159,-3.14159,0.13,0.48,0.13,"7B45CC",3,""},
		{4,"Mankiet 9",0.315,-0.06,-0.315,0,1.5708,3.14159,0.13,0.48,0.13,"7B45CC",3,""},
		{0,"Obszycie rekawa",0,-0.25,0,0,3.14159,0,0.79,0.1,0.79,"4F2A93",3,""},
		{0,"Wnetrze rekawa",0,-0.305,0,0,3.14159,0,0.62,0.02,0.62,"1B1625",3,""},
	} },
	{ id = "kot_mag_szata_ramie_p", kosc = "RightUpperArm", zakrywa = true, czesci = {
		{0,"Rekaw",0,0,0,0,3.14159,0,0.5,0.48,0.5,"7B45CC",3,""},
	} },
	{ id = "kot_mag_szata_przedramie_p", kosc = "RightLowerArm", zakrywa = true, czesci = {
		{0,"Mankiet",0,-0.06,0,0,0,3.14159,0.5,0.48,0.5,"7B45CC",3,""},
		{3,"Mankiet 2",-0.315,-0.06,0,0,1.5708,3.14159,0.5,0.48,0.13,"7B45CC",3,""},
		{3,"Mankiet 3",0.315,-0.06,0,0,-1.5708,3.14159,0.5,0.48,0.13,"7B45CC",3,""},
		{3,"Mankiet 4",0,-0.06,0.315,0,3.14159,-3.14159,0.5,0.48,0.13,"7B45CC",3,""},
		{3,"Mankiet 5",0,-0.06,-0.315,0,0,3.14159,0.5,0.48,0.13,"7B45CC",3,""},
		{4,"Mankiet 6",-0.315,-0.06,0.315,0,-1.5708,3.14159,0.13,0.48,0.13,"7B45CC",3,""},
		{4,"Mankiet 7",0.315,-0.06,0.315,0,0,3.14159,0.13,0.48,0.13,"7B45CC",3,""},
		{4,"Mankiet 8",-0.315,-0.06,-0.315,0,3.14159,-3.14159,0.13,0.48,0.13,"7B45CC",3,""},
		{4,"Mankiet 9",0.315,-0.06,-0.315,0,1.5708,3.14159,0.13,0.48,0.13,"7B45CC",3,""},
		{0,"Obszycie rekawa",0,-0.25,0,0,3.14159,0,0.79,0.1,0.79,"4F2A93",3,""},
		{0,"Wnetrze rekawa",0,-0.305,0,0,3.14159,0,0.62,0.02,0.62,"1B1625",3,""},
	} },
	{ id = "kot_mag_szata_biodra", kosc = "LowerTorso", zakrywa = true, czesci = {
		{0,"Szata dzwon",0,-0.6625,0.04,0,3.14159,1.5708,0.225,2.0265,1.6887,"7B45CC",3,"Cylinder"},
		{0,"Szata dzwon 2",0,-0.4375,0.04,0,3.14159,1.5708,0.225,1.8795,1.5663,"7B45CC",3,"Cylinder"},
		{0,"Szata dzwon 3",0,-0.2125,0.04,0,3.14159,1.5708,0.225,1.7325,1.4437,"7B45CC",3,"Cylinder"},
		{0,"Szata dzwon 4",0,0.0125,0.04,0,3.14159,1.5708,0.225,1.5855,1.3213,"7B45CC",3,"Cylinder"},
		{0,"Szata rabek",0,-0.735,0.04,0,3.14159,1.5708,0.1,2.1276,1.773,"4F2A93",3,"Cylinder"},
		{0,"Szata lamowka",0,-0.655,0.04,0,3.14159,1.5708,0.05,2.0596,1.7213,"F7C531",3,"Cylinder"},
		{0,"Szata pola",0,-0.325,-0.62,-0.24435,3.14159,0,0.16,0.8,0.06,"4F2A93",3,""},
		{3,"Tren",0,-0.79,1.12,0,3.14159,0,1.6,0.15,0.7,"7B45CC",3,""},
	} },
}
D.przedmioty["kot_mag_pas"] = { nazwa = "Szarfa z klamrą", slot = "Belt", kategoria = "Armor", cialo = "kot", klasy = { "mag" }, ukrywa = {}, zestaw = "kot_mag" }
D.przedmioty["kot_mag_pas"].segmenty = {
	{ id = "kot_mag_pas_biodra", kosc = "LowerTorso", zakrywa = false, czesci = {
		{0,"Pas",0,0.005,0,0,3.14159,0,1.44,0.2,1.1,"4F2A93",3,""},
		{0,"Pas klamra",0,0.005,-0.57,0,3.14159,0,0.26,0.22,0.06,"F7C531",4,""},
	} },
}
D.przedmioty["kot_mag_kostur"] = { nazwa = "Kostur Kota-Maga", slot = "Weapon", kategoria = "Weapons", cialo = "dowolne", klasy = { "mag" }, ukrywa = {}, zestaw = "kot_mag" }
D.przedmioty["kot_mag_kostur"].segmenty = {
	{ id = "kot_mag_kostur", kosc = "StaffPivot", zakrywa = false, grupa = "kot_mag_kostur", zaczep = "KosturAttachment", czesci = {
		{2,"Drzewce",0.08,0.42,0,0,3.14159,1.5708,2.55,0.17,0.17,"7A4A26",3,""},
		{0,"Okucie",0.08,-0.83,0,0,3.14159,0,0.22,0.12,0.22,"F2C230",4,""},
		{0,"Owijka",0.08,0,0,0,3.14159,0,0.23,0.42,0.23,"4F2A93",3,""},
		{0,"Spirala 0",0.08,0.5,0,0,3.14159,0.31416,0.24,0.06,0.24,"9F72E6",3,""},
		{0,"Spirala 1",0.08,0.85,0,0,-2.61799,0.31416,0.24,0.06,0.24,"9F72E6",3,""},
		{0,"Spirala 2",0.08,1.2,0,0,-2.0944,0.31416,0.24,0.06,0.24,"9F72E6",3,""},
		{0,"Pierscien",0.08,1.62,0,0,3.14159,0,0.3,0.1,0.3,"F2C230",4,""},
		{0,"Oprawa",0.08,1.73,0,0,-2.35619,0,0.36,0.12,0.36,"F2C230",4,""},
		{0,"Pazur 0",-0.0402,1.95,-0.1202,0.48869,-2.35619,0,0.07,0.34,0.07,"F2C230",4,""},
		{0,"Pazur 1",-0.0402,1.95,0.1202,0.48869,-0.7854,0,0.07,0.34,0.07,"F2C230",4,""},
		{0,"Pazur 2",0.2002,1.95,0.1202,0.48869,0.7854,0,0.07,0.34,0.07,"F2C230",4,""},
		{0,"Pazur 3",0.2002,1.95,-0.1202,0.48869,2.35619,0,0.07,0.34,0.07,"F2C230",4,""},
		{4,"Krysztal gora",-0.0685,2.29,0,0,-0.7854,0,0.21,0.54,0.21,"9B4DFF",2,""},
		{4,"Krysztal gora 2",0.08,2.29,-0.1485,0,-2.35619,0,0.21,0.54,0.21,"9B4DFF",2,""},
		{4,"Krysztal gora 3",0.08,2.29,0.1485,0,0.7854,0,0.21,0.54,0.21,"9B4DFF",2,""},
		{4,"Krysztal gora 4",0.2285,2.29,0,0,2.35619,0,0.21,0.54,0.21,"9B4DFF",2,""},
		{4,"Krysztal dol",0.08,1.9,0.1485,0,-0.7854,3.14159,0.21,0.24,0.21,"9B4DFF",2,""},
		{4,"Krysztal dol 2",0.2285,1.9,0,0,0.7854,3.14159,0.21,0.24,0.21,"9B4DFF",2,""},
		{4,"Krysztal dol 3",-0.0685,1.9,0,0,-2.35619,-3.14159,0.21,0.24,0.21,"9B4DFF",2,""},
		{4,"Krysztal dol 4",0.08,1.9,-0.1485,0,2.35619,3.14159,0.21,0.24,0.21,"9B4DFF",2,""},
		{0,"Blysk",-0.072,2.16,-0.152,0,-2.35619,0,0.1,0.2,0.03,"C49BFF",5,""},
		{0,"Odlamek",-0.28,2.26,0,0,-2.35619,0.34907,0.1,0.16,0.1,"9B4DFF",5,""},
		{0,"Odlamek",0.44,2.14,0,0,-2.35619,-0.34907,0.1,0.16,0.1,"9B4DFF",5,""},
	} },
}
D.przedmioty["kot_rycerz_kamien_na_kijku"] = {
	nazwa = "Rock on a Stick",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "kot_rycerz_kamien_na_kijku",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -80, -90, 105 } },
	},
}
D.przedmioty["kot_rycerz_kamien_na_kijku"].segmenty = {}
D.przedmioty["kot_rycerz_podworkowy_miecz"] = {
	nazwa = "Picket Fence Sword",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "kot_rycerz_podworkowy_miecz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	},
}
D.przedmioty["kot_rycerz_podworkowy_miecz"].segmenty = {}
D.przedmioty["tarcza_wieko_beczki"] = {
	nazwa = "Barrel Lid",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_wieko_beczki",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_wieko_beczki"].segmenty = {}
D.przedmioty["klasyk_rycerz_miecz"] = {
	nazwa = "Knight's Greatsword",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_rycerz_miecz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -90, 0, 0 } },
	},
}
D.przedmioty["klasyk_rycerz_miecz"].segmenty = {}
D.przedmioty["klasyk_rycerz_tarcza"] = {
	nazwa = "Knight's Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_rycerz_tarcza",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["klasyk_rycerz_tarcza"].segmenty = {}
D.przedmioty["kot_rycerz_targowy_miecz"] = {
	nazwa = "Butcher Bob's Cleaver",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "kot_rycerz_targowy_miecz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	},
}
D.przedmioty["kot_rycerz_targowy_miecz"].segmenty = {}
D.przedmioty["tarcza_szalka_wagi"] = {
	nazwa = "Scale Pan",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_szalka_wagi",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0506, 0.1085, 0.4089 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_szalka_wagi"].segmenty = {}
D.przedmioty["klasyk_rycerz_las_tarcza"] = {
	nazwa = "Oak Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_rycerz_las_tarcza",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["klasyk_rycerz_las_tarcza"].segmenty = {}
D.przedmioty["kot_rycerz_kuchenny_miecz"] = {
	nazwa = "Fireplace Poker",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "kot_rycerz_kuchenny_miecz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	},
}
D.przedmioty["kot_rycerz_kuchenny_miecz"].segmenty = {}
D.przedmioty["tarcza_pokrywka_garnka"] = {
	nazwa = "Pot Lid",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_pokrywka_garnka",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_pokrywka_garnka"].segmenty = {}
D.przedmioty["klasyk_rycerz_las_miecz"] = {
	nazwa = "Leafy Grove Sword",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_rycerz_las_miecz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -74.21, -66.98, 71.32 } },
	},
}
D.przedmioty["klasyk_rycerz_las_miecz"].segmenty = {}
D.przedmioty["kot_rycerz_mleczarz_miecz"] = {
	nazwa = "Rusty Cutlass",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "kot_rycerz_mleczarz_miecz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	},
}
D.przedmioty["kot_rycerz_mleczarz_miecz"].segmenty = {}
D.przedmioty["tarcza_dno_banki"] = {
	nazwa = "Milk Churn Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_dno_banki",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_dno_banki"].segmenty = {}
D.przedmioty["las_epik_troll"] = {
	nazwa = "Troll Stone Cleaver",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "las_epik_troll",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -90, 0, 0 } },
	},
}
D.przedmioty["las_epik_troll"].segmenty = {}
D.przedmioty["kot_rycerz_giermek_miecz"] = {
	nazwa = "Squire's Sword",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "kot_rycerz_giermek_miecz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	},
}
D.przedmioty["kot_rycerz_giermek_miecz"].segmenty = {}
D.przedmioty["las_legenda_straznik"] = {
	nazwa = "Heartwood Blade",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "las_legenda_straznik",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -75, -90, 90 } },
	},
}
D.przedmioty["las_legenda_straznik"].segmenty = {}
D.przedmioty["tarcza_giermka"] = {
	nazwa = "Squire's Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_giermka",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_giermka"].segmenty = {}
D.przedmioty["bagno_miecz_z_wiosla"] = {
	nazwa = "Oar Sword",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_miecz_z_wiosla",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -80, -90, 105 } },
	},
}
D.przedmioty["bagno_miecz_z_wiosla"].segmenty = {}
D.przedmioty["tarcza_kolo_ratunkowe"] = {
	nazwa = "Life Ring",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_kolo_ratunkowe",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0163, 0.0349, 0.332 }, rot = { 70.88, 11.12, -161.14 } },
	},
}
D.przedmioty["tarcza_kolo_ratunkowe"].segmenty = {}
D.przedmioty["bagno_miecz_z_huby"] = {
	nazwa = "Fungus Sword",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_miecz_z_huby",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -79.285, 107.693, -91.937 } },
	},
}
D.przedmioty["bagno_miecz_z_huby"].segmenty = {}
D.przedmioty["klasyk_rycerz_bagno_miecz"] = {
	nazwa = "Bone Cleaver",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_rycerz_bagno_miecz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -45.16, -82.93, 93.65 } },
	},
}
D.przedmioty["klasyk_rycerz_bagno_miecz"].segmenty = {}
D.przedmioty["klasyk_rycerz_bagno_tarcza"] = {
	nazwa = "Shell Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_rycerz_bagno_tarcza",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["klasyk_rycerz_bagno_tarcza"].segmenty = {}
D.przedmioty["tarcza_kapelusz_muchomora"] = {
	nazwa = "Toadstool Cap",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_kapelusz_muchomora",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_kapelusz_muchomora"].segmenty = {}
D.przedmioty["bagno_komarza_szpada"] = {
	nazwa = "Mosquito Rapier",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_komarza_szpada",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -63.905, 114.587, -101.61 } },
	},
}
D.przedmioty["bagno_komarza_szpada"].segmenty = {}
D.przedmioty["tarcza_packa_na_muchy"] = {
	nazwa = "Giant Fly Swatter",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_packa_na_muchy",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0361, 0.0775, 0.3149 }, rot = { 67.06, 30.87, -142.68 } },
	},
}
D.przedmioty["tarcza_packa_na_muchy"].segmenty = {}
D.przedmioty["lionheart_bron"] = {
	nazwa = "Lionheart Blade",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "lionheart_bron",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -90, 10, 0 } },
	},
}
D.przedmioty["lionheart_bron"].segmenty = {}
D.przedmioty["lionheart_tarcza"] = {
	nazwa = "Roaring Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "lionheart_tarcza",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0.0714, -0.1532, 0.4927 }, rot = { 17.97, 94.9, -103.73 } },
	},
}
D.przedmioty["lionheart_tarcza"].segmenty = {}
D.przedmioty["bagno_zebata_szabla"] = {
	nazwa = "Logjaw's Toothy Saber",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_zebata_szabla",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -78.232, 129.383, -115.723 } },
	},
}
D.przedmioty["bagno_zebata_szabla"].segmenty = {}
D.przedmioty["tarcza_pancerz_klodoklapa"] = {
	nazwa = "Logjaw Shell Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_pancerz_klodoklapa",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0452, 0.0969, 0.52 }, rot = { 71.49, 42.38, -131.9 } },
	},
}
D.przedmioty["tarcza_pancerz_klodoklapa"].segmenty = {}
D.przedmioty["legenda_krol_topieli"] = {
	nazwa = "Drowned King's Saber",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "legenda_krol_topieli",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -75, -80, 90 } },
	},
}
D.przedmioty["legenda_krol_topieli"].segmenty = {}
D.przedmioty["tarcza_muszla_przyplywu"] = {
	nazwa = "Tide Shell",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_muszla_przyplywu",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0.0253, -0.0542, 0.2082 }, rot = { 65.13, 6.52, -165.42 } },
	},
}
D.przedmioty["tarcza_muszla_przyplywu"].segmenty = {}
D.przedmioty["dzungla_maczeta_turysty"] = {
	nazwa = "Tourist's Machete",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_maczeta_turysty",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -64.293, -73.524, 75.092 } },
	},
}
D.przedmioty["dzungla_maczeta_turysty"].segmenty = {}
D.przedmioty["klasyk_rycerz_dzungla_tarcza"] = {
	nazwa = "Sun Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_rycerz_dzungla_tarcza",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0506, 0.1085, 0.4089 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["klasyk_rycerz_dzungla_tarcza"].segmenty = {}
D.przedmioty["tarcza_parasol_plazowy"] = {
	nazwa = "Beach Umbrella",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_parasol_plazowy",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0.0043, -0.0092, 0.2859 }, rot = { 63.85, 15.27, -157.1 } },
	},
}
D.przedmioty["tarcza_parasol_plazowy"].segmenty = {}
D.przedmioty["dzungla_ananasowy_miecz"] = {
	nazwa = "Pineapple Sword",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_ananasowy_miecz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -25.014, -82.198, 86.698 } },
	},
}
D.przedmioty["dzungla_ananasowy_miecz"].segmenty = {}
D.przedmioty["klasyk_rycerz_dzungla_miecz"] = {
	nazwa = "Toothed Sun Sword",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_rycerz_dzungla_miecz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -74.21, -66.98, 71.32 } },
	},
}
D.przedmioty["klasyk_rycerz_dzungla_miecz"].segmenty = {}
D.przedmioty["tarcza_plaster_ananasa"] = {
	nazwa = "Pineapple Slice",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_plaster_ananasa",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_plaster_ananasa"].segmenty = {}
D.przedmioty["dzungla_pierzasta_szabla"] = {
	nazwa = "Feathered Saber",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_pierzasta_szabla",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -9.886, 91.865, -83.496 } },
	},
}
D.przedmioty["dzungla_pierzasta_szabla"].segmenty = {}
D.przedmioty["tarcza_kolo_sterowe"] = {
	nazwa = "Ship's Wheel",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_kolo_sterowe",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0532, 0.114, 0.5131 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_kolo_sterowe"].segmenty = {}
D.przedmioty["dzungla_ostrze_slonca"] = {
	nazwa = "Sunstone Blade",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_ostrze_slonca",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -85, 5, 0 } },
	},
}
D.przedmioty["dzungla_ostrze_slonca"].segmenty = {}
D.przedmioty["legenda_pancernik"] = {
	nazwa = "Ruin Armadillo Hammer",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "legenda_pancernik",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -90, 20, 0 } },
	},
}
D.przedmioty["legenda_pancernik"].segmenty = {}
D.przedmioty["tarcza_skrzydlo_smoka"] = {
	nazwa = "Storm Dragon Wing",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_skrzydlo_smoka",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0506, 0.1085, 0.4089 }, rot = { 58.39, 49.26, -126.26 } },
	},
}
D.przedmioty["tarcza_skrzydlo_smoka"].segmenty = {}
D.przedmioty["tarcza_ster_okretu"] = {
	nazwa = "Ship Helm Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_ster_okretu",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0723, 0.155, 0.5498 }, rot = { 62.83, 65.3, -112.26 } },
	},
}
D.przedmioty["tarcza_ster_okretu"].segmenty = {}
D.przedmioty["tarcza_zwiniety_pancernik"] = {
	nazwa = "Curled Armadillo",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_zwiniety_pancernik",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_zwiniety_pancernik"].segmenty = {}
D.przedmioty["unique_kapitan"] = {
	nazwa = "Goldfish Cutlass",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "unique_kapitan",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -63.194, -87.425, 112.647 } },
	},
}
D.przedmioty["unique_kapitan"].segmenty = {}
D.przedmioty["unique_smok"] = {
	nazwa = "Thunder Sword",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "unique_smok",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -79.176, -62.461, 71.563 } },
	},
}
D.przedmioty["unique_smok"].segmenty = {}
D.przedmioty["pustynia_zwykly_piaskownica"] = {
	nazwa = "Sandbox Knight Shovel",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_zwykly_piaskownica",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -75, -70, 90 } },
	},
}
D.przedmioty["pustynia_zwykly_piaskownica"].segmenty = {}
D.przedmioty["tarcza_sito"] = {
	nazwa = "Sieve Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_sito",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_sito"].segmenty = {}
D.przedmioty["pustynia_zwykly_kaktus"] = {
	nazwa = "Cactus Club",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_zwykly_kaktus",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -45, -70, 90 } },
	},
}
D.przedmioty["pustynia_zwykly_kaktus"].segmenty = {}
D.przedmioty["tarcza_lisc_opuncji"] = {
	nazwa = "Prickly Pear Pad Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_lisc_opuncji",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_lisc_opuncji"].segmenty = {}
D.przedmioty["pustynia_rzadki_karawana"] = {
	nazwa = "Caravan Guard Scimitar",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_rzadki_karawana",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -75, -90, 90 } },
	},
}
D.przedmioty["pustynia_rzadki_karawana"].segmenty = {}
D.przedmioty["tarcza_straznik_karawany"] = {
	nazwa = "Caravan Guard Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_straznik_karawany",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0506, 0.1085, 0.4089 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_straznik_karawany"].segmenty = {}
D.przedmioty["pustynia_epik_skarabeusz"] = {
	nazwa = "Sand Flail",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_epik_skarabeusz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -15.4, -75.36, 86.14 } },
	},
}
D.przedmioty["pustynia_epik_skarabeusz"].segmenty = {}
D.przedmioty["tarcza_zwiniety_skarabeusz"] = {
	nazwa = "Curled Scarab Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_zwiniety_skarabeusz",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_zwiniety_skarabeusz"].segmenty = {}
D.przedmioty["pustynia_legenda_klepsydra"] = {
	nazwa = "Hourglass Warden Hammer",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_legenda_klepsydra",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -80, -160, 180 } },
	},
}
D.przedmioty["pustynia_legenda_klepsydra"].segmenty = {}
D.przedmioty["tarcza_zegar_sloneczny"] = {
	nazwa = "Sundial Shield",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_zegar_sloneczny",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_zegar_sloneczny"].segmenty = {}
D.przedmioty["gory_zwykly_narciarz"] = {
	nazwa = "Ski Blade",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_zwykly_narciarz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -75, -75, 90 } },
	},
}
D.przedmioty["gory_zwykly_narciarz"].segmenty = {}
D.przedmioty["tarcza_sanki_talerz"] = {
	nazwa = "Saucer Sled",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_sanki_talerz",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_sanki_talerz"].segmenty = {}
D.przedmioty["gory_zwykly_baca"] = {
	nazwa = "Herder's Hatchet",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_zwykly_baca",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -84.18, 63.68, -54.13 } },
	},
}
D.przedmioty["gory_zwykly_baca"].segmenty = {}
D.przedmioty["tarcza_krazek_sera"] = {
	nazwa = "Big Cheese",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_krazek_sera",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_krazek_sera"].segmenty = {}
D.przedmioty["gory_rzadki_ratownik"] = {
	nazwa = "Ice Axe",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_rzadki_ratownik",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -90, 10, 0 } },
	},
}
D.przedmioty["gory_rzadki_ratownik"].segmenty = {}
D.przedmioty["tarcza_lopata_lawinowa"] = {
	nazwa = "Avalanche Shovel",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_lopata_lawinowa",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.047, 0.1008, 0.4439 }, rot = { 58.39, 49.26, -126.26 } },
	},
}
D.przedmioty["tarcza_lopata_lawinowa"].segmenty = {}
D.przedmioty["gory_epik_dzwonnik"] = {
	nazwa = "Battering Horn",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_epik_dzwonnik",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -79.35, 118.63, -104.08 } },
	},
}
D.przedmioty["gory_epik_dzwonnik"].segmenty = {}
D.przedmioty["tarcza_zwiniety_rog"] = {
	nazwa = "Curled Horn",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_zwiniety_rog",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 61.57, 59.46, -117.42 } },
	},
}
D.przedmioty["tarcza_zwiniety_rog"].segmenty = {}
D.przedmioty["gory_legenda_pasterz"] = {
	nazwa = "Tolling Maul",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_legenda_pasterz",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -80.94, -158.63, 161.71 } },
	},
}
D.przedmioty["gory_legenda_pasterz"].segmenty = {}
D.przedmioty["tarcza_mur_kopczykow"] = {
	nazwa = "Cairn Wall",
	slot = "OffHand",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	akcesorium = {
		nazwa = "tarcza_mur_kopczykow",
		zaczep = "LeftGripAttachment",
		chwyt = "tarcza",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { -0.0651, 0.1395, 0.5029 }, rot = { 71.82, 26.52, -146.65 } },
	},
}
D.przedmioty["tarcza_mur_kopczykow"].segmenty = {}
D.przedmioty["klasyk_zwiadowca_sztylet"] = {
	nazwa = "Scout's Dagger",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_zwiadowca_sztylet",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -41.64, -71.12, 62.76 } },
	},
}
D.przedmioty["klasyk_zwiadowca_sztylet"].segmenty = {}
D.przedmioty["zwiad_proca_z_galezi"] = {
	nazwa = "Branch Slingshot",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "zwiad_proca_z_galezi",
		zaczep = "RightGripAttachment",
		chwyt = "proca",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -85, 30, 0 } },
	},
}
D.przedmioty["zwiad_proca_z_galezi"].segmenty = {}
D.przedmioty["klasyk_zwiadowca_luk"] = {
	nazwa = "Bow with Quiver",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_zwiadowca_luk",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["klasyk_zwiadowca_luk"].segmenty = {}
D.przedmioty["zwiad_luk_z_wieszaka"] = {
	nazwa = "Coat Hanger Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "zwiad_luk_z_wieszaka",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["zwiad_luk_z_wieszaka"].segmenty = {}
D.przedmioty["klasyk_zwiadowca_las_luk"] = {
	nazwa = "Grove Bow with Quiver",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_zwiadowca_las_luk",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["klasyk_zwiadowca_las_luk"].segmenty = {}
D.przedmioty["zwiad_noz_do_masla"] = {
	nazwa = "Butter Knife",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "zwiad_noz_do_masla",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	},
}
D.przedmioty["zwiad_noz_do_masla"].segmenty = {}
D.przedmioty["klasyk_zwiadowca_las_sztylet"] = {
	nazwa = "Hunting Knife",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_zwiadowca_las_sztylet",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -44.78, -85.02, 82.95 } },
	},
}
D.przedmioty["klasyk_zwiadowca_las_sztylet"].segmenty = {}
D.przedmioty["zwiad_sztylet_z_szyszki"] = {
	nazwa = "Pinecone Dagger",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "zwiad_sztylet_z_szyszki",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	},
}
D.przedmioty["zwiad_sztylet_z_szyszki"].segmenty = {}
D.przedmioty["las_epik_wilk"] = {
	nazwa = "Thornbow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "las_epik_wilk",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["las_epik_wilk"].segmenty = {}
D.przedmioty["las_legenda_jelen"] = {
	nazwa = "Spirit Stag Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "las_legenda_jelen",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["las_legenda_jelen"].segmenty = {}
D.przedmioty["zwiad_luk_tropiciela"] = {
	nazwa = "Tracker's Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	zestaw = "kot_zwiadowca_tropiciel",
	akcesorium = {
		nazwa = "zwiad_luk_tropiciela",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["zwiad_luk_tropiciela"].segmenty = {}
D.przedmioty["bagno_proca_z_drewna"] = {
	nazwa = "Driftwood Slingshot",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_proca_z_drewna",
		zaczep = "RightGripAttachment",
		chwyt = "proca",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -62.867, 64.231, -25.769 } },
	},
}
D.przedmioty["bagno_proca_z_drewna"].segmenty = {}
D.przedmioty["klasyk_zwiadowca_bagno_luk"] = {
	nazwa = "Bone Bow with Quiver",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_zwiadowca_bagno_luk",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["klasyk_zwiadowca_bagno_luk"].segmenty = {}
D.przedmioty["bagno_trzcinowy_luk"] = {
	nazwa = "Reed Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_trzcinowy_luk",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["bagno_trzcinowy_luk"].segmenty = {}
D.przedmioty["klasyk_zwiadowca_bagno_sztylet"] = {
	nazwa = "Drowned Fang",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_zwiadowca_bagno_sztylet",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -60, -90, 90 } },
	},
}
D.przedmioty["klasyk_zwiadowca_bagno_sztylet"].segmenty = {}
D.przedmioty["bagno_luk_wazki"] = {
	nazwa = "Dragonfly Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_luk_wazki",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["bagno_luk_wazki"].segmenty = {}
D.przedmioty["kitsune_bron"] = {
	nazwa = "Foxfire Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "kitsune_bron",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["kitsune_bron"].segmenty = {}
D.przedmioty["bagno_luk_rechotka"] = {
	nazwa = "Croaker Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_luk_rechotka",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["bagno_luk_rechotka"].segmenty = {}
D.przedmioty["legenda_lowca_ognikow"] = {
	nazwa = "Wisp Hunter's Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "legenda_lowca_ognikow",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["legenda_lowca_ognikow"].segmenty = {}
D.przedmioty["dzungla_luk_z_mapa"] = {
	nazwa = "Treasure Map Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_luk_z_mapa",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["dzungla_luk_z_mapa"].segmenty = {}
D.przedmioty["klasyk_zwiadowca_dzungla_luk"] = {
	nazwa = "Sun Bow with Quiver",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_zwiadowca_dzungla_luk",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["klasyk_zwiadowca_dzungla_luk"].segmenty = {}
D.przedmioty["dzungla_bananowy_luk"] = {
	nazwa = "Banana Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_bananowy_luk",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["dzungla_bananowy_luk"].segmenty = {}
D.przedmioty["klasyk_zwiadowca_dzungla_sztylet"] = {
	nazwa = "Jade Sickle",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_zwiadowca_dzungla_sztylet",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -28.02, -78.83, 67.2 } },
	},
}
D.przedmioty["klasyk_zwiadowca_dzungla_sztylet"].segmenty = {}
D.przedmioty["dzungla_teczowy_luk"] = {
	nazwa = "Rainbow Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_teczowy_luk",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["dzungla_teczowy_luk"].segmenty = {}
D.przedmioty["dzungla_luk_jaguara"] = {
	nazwa = "Jaguar Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_luk_jaguara",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["dzungla_luk_jaguara"].segmenty = {}
D.przedmioty["legenda_jaguar"] = {
	nazwa = "Shadow Jaguar Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "legenda_jaguar",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["legenda_jaguar"].segmenty = {}
D.przedmioty["unique_kosmokot"] = {
	nazwa = "Crescent Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "unique_kosmokot",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["unique_kosmokot"].segmenty = {}
D.przedmioty["unique_ninja"] = {
	nazwa = "New Moon Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "unique_ninja",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["unique_ninja"].segmenty = {}
D.przedmioty["pustynia_zwykly_latawiec"] = {
	nazwa = "Kite Flyer Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_zwykly_latawiec",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["pustynia_zwykly_latawiec"].segmenty = {}
D.przedmioty["pustynia_zwykly_daktyle"] = {
	nazwa = "Date Picker Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_zwykly_daktyle",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["pustynia_zwykly_daktyle"].segmenty = {}
D.przedmioty["pustynia_rzadki_wydmy"] = {
	nazwa = "Dune Runner Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_rzadki_wydmy",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["pustynia_rzadki_wydmy"].segmenty = {}
D.przedmioty["pustynia_epik_cierniogon"] = {
	nazwa = "Cactus Bead Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_epik_cierniogon",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["pustynia_epik_cierniogon"].segmenty = {}
D.przedmioty["pustynia_legenda_sfinks"] = {
	nazwa = "Sphinx Gaze Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_legenda_sfinks",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["pustynia_legenda_sfinks"].segmenty = {}
D.przedmioty["gory_zwykly_deskarz"] = {
	nazwa = "Board Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_zwykly_deskarz",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["gory_zwykly_deskarz"].segmenty = {}
D.przedmioty["gory_zwykly_jodlujacy"] = {
	nazwa = "Alphorn Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_zwykly_jodlujacy",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["gory_zwykly_jodlujacy"].segmenty = {}
D.przedmioty["gory_rzadki_wspinacz"] = {
	nazwa = "Carabiner Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_rzadki_wspinacz",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["gory_rzadki_wspinacz"].segmenty = {}
D.przedmioty["gory_epik_skalnik"] = {
	nazwa = "Whistle Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_epik_skalnik",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["gory_epik_skalnik"].segmenty = {}
D.przedmioty["gory_legenda_yeti"] = {
	nazwa = "Avalanche Bow",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_legenda_yeti",
		zaczep = "LeftGripAttachment",
		chwyt = "luk",
		lapa = "lewa",
		kot = { zaczep = "LeftGripAttachment", pos = { 0, 0, 0.08 }, rot = { 66.22, 115.09, 33.35 } },
	},
}
D.przedmioty["gory_legenda_yeti"].segmenty = {}
D.przedmioty["mag_rozdzka_z_patyka"] = {
	nazwa = "Stick Wand",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "mag_rozdzka_z_patyka",
		zaczep = "RightGripAttachment",
		chwyt = "rozdzka",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0, 0 }, rot = { -30, 10, 0 } },
	},
}
D.przedmioty["mag_rozdzka_z_patyka"].segmenty = {}
D.przedmioty["klasyk_kot_mag_kostur"] = {
	nazwa = "Cat Mage Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_kot_mag_kostur",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["klasyk_kot_mag_kostur"].segmenty = {}
D.przedmioty["mag_kostur_z_miotly"] = {
	nazwa = "Broomstick Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "mag_kostur_z_miotly",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["mag_kostur_z_miotly"].segmenty = {}
D.przedmioty["mag_walek_czarodziejski"] = {
	nazwa = "Magic Rolling Pin",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "mag_walek_czarodziejski",
		zaczep = "RightGripAttachment",
		chwyt = "miecz",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	},
}
D.przedmioty["mag_walek_czarodziejski"].segmenty = {}
D.przedmioty["klasyk_kot_mag_las_kostur"] = {
	nazwa = "Root Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_kot_mag_las_kostur",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["klasyk_kot_mag_las_kostur"].segmenty = {}
D.przedmioty["mag_rozdzka_ze_swieczki"] = {
	nazwa = "Candle Wand",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "mag_rozdzka_ze_swieczki",
		zaczep = "RightGripAttachment",
		chwyt = "rozdzka",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.08, 0, 0 }, rot = { -30, 10, 0 } },
	},
}
D.przedmioty["mag_rozdzka_ze_swieczki"].segmenty = {}
D.przedmioty["las_epik_szlam"] = {
	nazwa = "Slime Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "las_epik_szlam",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["las_epik_szlam"].segmenty = {}
D.przedmioty["las_legenda_zoladz"] = {
	nazwa = "Golden Acorn Scepter",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "las_legenda_zoladz",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["las_legenda_zoladz"].segmenty = {}
D.przedmioty["mag_kostur_ucznia"] = {
	nazwa = "Apprentice's Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	zestaw = "kot_mag_uczen",
	akcesorium = {
		nazwa = "mag_kostur_ucznia",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["mag_kostur_ucznia"].segmenty = {}
D.przedmioty["bagno_wedka_czarodzieja"] = {
	nazwa = "Wizard's Fishing Rod",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_wedka_czarodzieja",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["bagno_wedka_czarodzieja"].segmenty = {}
D.przedmioty["bagno_kostur_zarodnikow"] = {
	nazwa = "Spore Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_kostur_zarodnikow",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["bagno_kostur_zarodnikow"].segmenty = {}
D.przedmioty["klasyk_kot_mag_bagno_kostur"] = {
	nazwa = "Skull Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_kot_mag_bagno_kostur",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["klasyk_kot_mag_bagno_kostur"].segmenty = {}
D.przedmioty["bagno_kostur_swietlikow"] = {
	nazwa = "Firefly Net Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_kostur_swietlikow",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["bagno_kostur_swietlikow"].segmenty = {}
D.przedmioty["prism_bron"] = {
	nazwa = "Prism Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "prism_bron",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["prism_bron"].segmenty = {}
D.przedmioty["bagno_kostur_bulgotnika"] = {
	nazwa = "Bubbler's Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "bagno_kostur_bulgotnika",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["bagno_kostur_bulgotnika"].segmenty = {}
D.przedmioty["legenda_arcydruid"] = {
	nazwa = "Ancient Toad Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "legenda_arcydruid",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["legenda_arcydruid"].segmenty = {}
D.przedmioty["dzungla_kij_do_selfie"] = {
	nazwa = "Selfie Stick",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_kij_do_selfie",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["dzungla_kij_do_selfie"].segmenty = {}
D.przedmioty["dzungla_kokosowa_laska"] = {
	nazwa = "Coconut Cane",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_kokosowa_laska",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["dzungla_kokosowa_laska"].segmenty = {}
D.przedmioty["klasyk_kot_mag_dzungla_kostur"] = {
	nazwa = "Sun Scepter",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "klasyk_kot_mag_dzungla_kostur",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["klasyk_kot_mag_dzungla_kostur"].segmenty = {}
D.przedmioty["dzungla_papuzi_kostur"] = {
	nazwa = "Parrot Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_papuzi_kostur",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -39.081, -78.829, 77.865 } },
	},
}
D.przedmioty["dzungla_papuzi_kostur"].segmenty = {}
D.przedmioty["dzungla_kostur_slonca"] = {
	nazwa = "Golden Sun Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "dzungla_kostur_slonca",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -70, -90, 100 } },
	},
}
D.przedmioty["dzungla_kostur_slonca"].segmenty = {}
D.przedmioty["legenda_kaplan_zacmienia"] = {
	nazwa = "Eclipse Scepter",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "legenda_kaplan_zacmienia",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -80, -165, 180 } },
	},
}
D.przedmioty["legenda_kaplan_zacmienia"].segmenty = {}
D.przedmioty["unique_arcykot"] = {
	nazwa = "Black Hole Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "unique_arcykot",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -70, -90, 110 } },
	},
}
D.przedmioty["unique_arcykot"].segmenty = {}
D.przedmioty["unique_szef"] = {
	nazwa = "Master Ladle",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "unique_szef",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { 9.694, -82.113, 90.642 } },
	},
}
D.przedmioty["unique_szef"].segmenty = {}
D.przedmioty["pustynia_zwykly_plazowicz"] = {
	nazwa = "Sunbather Parasol",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_zwykly_plazowicz",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["pustynia_zwykly_plazowicz"].segmenty = {}
D.przedmioty["pustynia_zwykly_zaklinacz"] = {
	nazwa = "Snake Charmer Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_zwykly_zaklinacz",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["pustynia_zwykly_zaklinacz"].segmenty = {}
D.przedmioty["pustynia_rzadki_astronom"] = {
	nazwa = "Star Astronomer Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_rzadki_astronom",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["pustynia_rzadki_astronom"].segmenty = {}
D.przedmioty["pustynia_epik_piaskowir"] = {
	nazwa = "Sand Planet Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_epik_piaskowir",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 5, 0 } },
	},
}
D.przedmioty["pustynia_epik_piaskowir"].segmenty = {}
D.przedmioty["pustynia_legenda_faraon"] = {
	nazwa = "Cat Pharaoh Scepter",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "pustynia_legenda_faraon",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -90, 20, 0 } },
	},
}
D.przedmioty["pustynia_legenda_faraon"].segmenty = {}
D.przedmioty["gory_zwykly_kakao"] = {
	nazwa = "Marshmallow Stick",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_zwykly_kakao",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -70.91, 58.28, -51.59 } },
	},
}
D.przedmioty["gory_zwykly_kakao"].segmenty = {}
D.przedmioty["gory_zwykly_pogodynka"] = {
	nazwa = "Weathervane Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_zwykly_pogodynka",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -39.27, -70.71, 77.04 } },
	},
}
D.przedmioty["gory_zwykly_pogodynka"].segmenty = {}
D.przedmioty["gory_rzadki_zielarka"] = {
	nazwa = "Edelweiss Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_rzadki_zielarka",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -60.45, -75.91, 88.72 } },
	},
}
D.przedmioty["gory_rzadki_zielarka"].segmenty = {}
D.przedmioty["gory_epik_orzel"] = {
	nazwa = "Galewing Staff",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_epik_orzel",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -13.64, 96.65, -96.3 } },
	},
}
D.przedmioty["gory_epik_orzel"].segmenty = {}
D.przedmioty["gory_legenda_burza"] = {
	nazwa = "Lightning Rod",
	slot = "Weapon",
	kategoria = "Weapons",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	akcesorium = {
		nazwa = "gory_legenda_burza",
		zaczep = "RightGripAttachment",
		chwyt = "drzewce",
		lapa = "prawa",
		kot = { zaczep = "KosturAttachment", pos = { -0.12, 0.03, 0 }, rot = { -39.91, -68.58, 80.56 } },
	},
}
D.przedmioty["gory_legenda_burza"].segmenty = {}
D.przedmioty["kot_rycerz_podworkowy_buty"] = {
	nazwa = "Grandpa's Wellies",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_podworkowy_buty",
}
D.przedmioty["kot_rycerz_podworkowy_buty"].segmenty = {}
D.przedmioty["kot_rycerz_podworkowy_helm"] = {
	nazwa = "Soup Pot Helmet",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_podworkowy_helm",
}
D.przedmioty["kot_rycerz_podworkowy_helm"].segmenty = {}
D.przedmioty["kot_rycerz_podworkowy_pas"] = {
	nazwa = "Twine Belt",
	slot = "Belt",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_podworkowy_pas",
}
D.przedmioty["kot_rycerz_podworkowy_pas"].segmenty = {}
D.przedmioty["kot_rycerz_podworkowy_rekawice"] = {
	nazwa = "Holey Sock Gloves",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_podworkowy_rekawice",
}
D.przedmioty["kot_rycerz_podworkowy_rekawice"].segmenty = {}
D.przedmioty["kot_rycerz_podworkowy_zbroja"] = {
	nazwa = "Washboard Breastplate",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_podworkowy_zbroja",
}
D.przedmioty["kot_rycerz_podworkowy_zbroja"].segmenty = {}
D.przedmioty["kot_rycerz_targowy_buty"] = {
	nazwa = "Horseshoe Clogs",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_targowy_buty",
}
D.przedmioty["kot_rycerz_targowy_buty"].segmenty = {}
D.przedmioty["kot_rycerz_targowy_helm"] = {
	nazwa = "Battle Colander",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_targowy_helm",
}
D.przedmioty["kot_rycerz_targowy_helm"].segmenty = {}
D.przedmioty["kot_rycerz_targowy_pas"] = {
	nazwa = "Harness Belt",
	slot = "Belt",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_targowy_pas",
}
D.przedmioty["kot_rycerz_targowy_pas"].segmenty = {}
D.przedmioty["kot_rycerz_targowy_rekawice"] = {
	nazwa = "Gardening Gloves",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_targowy_rekawice",
}
D.przedmioty["kot_rycerz_targowy_rekawice"].segmenty = {}
D.przedmioty["kot_rycerz_targowy_zbroja"] = {
	nazwa = "Bottle Cap Mail",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_targowy_zbroja",
}
D.przedmioty["kot_rycerz_targowy_zbroja"].segmenty = {}
D.przedmioty["kot_rycerz_kuchenny_buty"] = {
	nazwa = "Armored Slippers",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_kuchenny_buty",
}
D.przedmioty["kot_rycerz_kuchenny_buty"].segmenty = {}
D.przedmioty["kot_rycerz_kuchenny_helm"] = {
	nazwa = "Bucket Helmet",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_kuchenny_helm",
}
D.przedmioty["kot_rycerz_kuchenny_helm"].segmenty = {}
D.przedmioty["kot_rycerz_kuchenny_pas"] = {
	nazwa = "Well Chain Belt",
	slot = "Belt",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_kuchenny_pas",
}
D.przedmioty["kot_rycerz_kuchenny_pas"].segmenty = {}
D.przedmioty["kot_rycerz_kuchenny_rekawice"] = {
	nazwa = "Chain Mittens",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_kuchenny_rekawice",
}
D.przedmioty["kot_rycerz_kuchenny_rekawice"].segmenty = {}
D.przedmioty["kot_rycerz_kuchenny_zbroja"] = {
	nazwa = "Frying Pan Breastplate",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_kuchenny_zbroja",
}
D.przedmioty["kot_rycerz_kuchenny_zbroja"].segmenty = {}
D.przedmioty["kot_rycerz_mleczarz_buty"] = {
	nazwa = "Milkman Boots",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_mleczarz_buty",
}
D.przedmioty["kot_rycerz_mleczarz_buty"].segmenty = {}
D.przedmioty["kot_rycerz_mleczarz_helm"] = {
	nazwa = "Milk Churn Helmet",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_mleczarz_helm",
}
D.przedmioty["kot_rycerz_mleczarz_helm"].segmenty = {}
D.przedmioty["kot_rycerz_mleczarz_pas"] = {
	nazwa = "Pan Buckle Belt",
	slot = "Belt",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_mleczarz_pas",
}
D.przedmioty["kot_rycerz_mleczarz_pas"].segmenty = {}
D.przedmioty["kot_rycerz_mleczarz_rekawice"] = {
	nazwa = "Fencing Gloves",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_mleczarz_rekawice",
}
D.przedmioty["kot_rycerz_mleczarz_rekawice"].segmenty = {}
D.przedmioty["kot_rycerz_mleczarz_zbroja"] = {
	nazwa = "Granny's Gambeson",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_mleczarz_zbroja",
}
D.przedmioty["kot_rycerz_mleczarz_zbroja"].segmenty = {}
D.przedmioty["kot_rycerz_giermek_buty"] = {
	nazwa = "Squire Boots",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_giermek_buty",
}
D.przedmioty["kot_rycerz_giermek_buty"].segmenty = {}
D.przedmioty["kot_rycerz_giermek_helm"] = {
	nazwa = "Squire Helmet",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_giermek_helm",
}
D.przedmioty["kot_rycerz_giermek_helm"].segmenty = {}
D.przedmioty["kot_rycerz_giermek_pas"] = {
	nazwa = "Squire Belt",
	slot = "Belt",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_giermek_pas",
}
D.przedmioty["kot_rycerz_giermek_pas"].segmenty = {}
D.przedmioty["kot_rycerz_giermek_rekawice"] = {
	nazwa = "Squire Gloves",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_giermek_rekawice",
}
D.przedmioty["kot_rycerz_giermek_rekawice"].segmenty = {}
D.przedmioty["kot_rycerz_giermek_zbroja"] = {
	nazwa = "Squire Cuirass",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "wojownik" },
	ukrywa = {},
	strojKota = "kot_rycerz_giermek_zbroja",
}
D.przedmioty["kot_rycerz_giermek_zbroja"].segmenty = {}
D.przedmioty["zwiad_kaptur_z_worka"] = {
	nazwa = "Potato Sack Hood",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_kaptur_z_worka",
}
D.przedmioty["zwiad_kaptur_z_worka"].segmenty = {}
D.przedmioty["zwiad_kurtka_z_kory"] = {
	nazwa = "Bark Jacket",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_kurtka_z_kory",
}
D.przedmioty["zwiad_kurtka_z_kory"].segmenty = {}
D.przedmioty["zwiad_pasek_z_pnacza"] = {
	nazwa = "Vine Belt",
	slot = "Belt",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_pasek_z_pnacza",
}
D.przedmioty["zwiad_pasek_z_pnacza"].segmenty = {}
D.przedmioty["zwiad_rekawiczki_bez_palcow"] = {
	nazwa = "Fingerless Gloves",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_rekawiczki_bez_palcow",
}
D.przedmioty["zwiad_rekawiczki_bez_palcow"].segmenty = {}
D.przedmioty["zwiad_trampki_wiewiorki"] = {
	nazwa = "Squirrel Sneakers",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_trampki_wiewiorki",
}
D.przedmioty["zwiad_trampki_wiewiorki"].segmenty = {}
D.przedmioty["zwiad_czapka_grzybiarza"] = {
	nazwa = "Mushroom Picker Hat",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_czapka_grzybiarza",
}
D.przedmioty["zwiad_czapka_grzybiarza"].segmenty = {}
D.przedmioty["zwiad_kamizelka_z_kieszeniami"] = {
	nazwa = "Pocket Vest",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_kamizelka_z_kieszeniami",
}
D.przedmioty["zwiad_kamizelka_z_kieszeniami"].segmenty = {}
D.przedmioty["zwiad_lapcie_z_lyka"] = {
	nazwa = "Bast Shoes",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_lapcie_z_lyka",
}
D.przedmioty["zwiad_lapcie_z_lyka"].segmenty = {}
D.przedmioty["zwiad_pas_zbieracza"] = {
	nazwa = "Pouch Belt",
	slot = "Belt",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_pas_zbieracza",
}
D.przedmioty["zwiad_pas_zbieracza"].segmenty = {}
D.przedmioty["zwiad_rekawice_zbieracza_jagod"] = {
	nazwa = "Berry Picker Gloves",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_rekawice_zbieracza_jagod",
}
D.przedmioty["zwiad_rekawice_zbieracza_jagod"].segmenty = {}
D.przedmioty["zwiad_kubrak_drwala"] = {
	nazwa = "Lumberjack Vest",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_kubrak_drwala",
}
D.przedmioty["zwiad_kubrak_drwala"].segmenty = {}
D.przedmioty["zwiad_mokasyny_z_lisci"] = {
	nazwa = "Leaf Moccasins",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_mokasyny_z_lisci",
}
D.przedmioty["zwiad_mokasyny_z_lisci"].segmenty = {}
D.przedmioty["zwiad_opaska_z_lopianu"] = {
	nazwa = "Burdock Headband",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_opaska_z_lopianu",
}
D.przedmioty["zwiad_opaska_z_lopianu"].segmenty = {}
D.przedmioty["zwiad_opaski_lucznika"] = {
	nazwa = "Archer Bracers",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_opaski_lucznika",
}
D.przedmioty["zwiad_opaski_lucznika"].segmenty = {}
D.przedmioty["zwiad_pas_z_szyszkami"] = {
	nazwa = "Pinecone Belt",
	slot = "Belt",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_pas_z_szyszkami",
}
D.przedmioty["zwiad_pas_z_szyszkami"].segmenty = {}
D.przedmioty["zwiad_buty_klusownika"] = {
	nazwa = "Poacher Boots",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_buty_klusownika",
}
D.przedmioty["zwiad_buty_klusownika"].segmenty = {}
D.przedmioty["zwiad_kaptur_klusownika"] = {
	nazwa = "Poacher Hood",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_kaptur_klusownika",
}
D.przedmioty["zwiad_kaptur_klusownika"].segmenty = {}
D.przedmioty["zwiad_pas_klusownika"] = {
	nazwa = "Poacher Belt",
	slot = "Belt",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_pas_klusownika",
}
D.przedmioty["zwiad_pas_klusownika"].segmenty = {}
D.przedmioty["zwiad_plaszcz_z_mchu"] = {
	nazwa = "Moss Cloak",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_plaszcz_z_mchu",
}
D.przedmioty["zwiad_plaszcz_z_mchu"].segmenty = {}
D.przedmioty["zwiad_rekawice_z_pajeczyny"] = {
	nazwa = "Cobweb Gloves",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "zwiad_rekawice_z_pajeczyny",
}
D.przedmioty["zwiad_rekawice_z_pajeczyny"].segmenty = {}
D.przedmioty["tropiciel_buty"] = {
	nazwa = "Tracker Boots",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "tropiciel_buty",
}
D.przedmioty["tropiciel_buty"].segmenty = {}
D.przedmioty["tropiciel_kaftan"] = {
	nazwa = "Tracker Jerkin",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "tropiciel_kaftan",
}
D.przedmioty["tropiciel_kaftan"].segmenty = {}
D.przedmioty["tropiciel_kaptur"] = {
	nazwa = "Tracker Hood",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "tropiciel_kaptur",
}
D.przedmioty["tropiciel_kaptur"].segmenty = {}
D.przedmioty["tropiciel_karwasze"] = {
	nazwa = "Tracker Bracers",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "zwiadowca" },
	ukrywa = {},
	strojKota = "tropiciel_karwasze",
}
D.przedmioty["tropiciel_karwasze"].segmenty = {}
D.przedmioty["tropiciel_pas"] = { nazwa = "Spyglass Belt", slot = "Belt", kategoria = "Armor", cialo = "dowolne", klasy = { "zwiadowca" }, ukrywa = {}, strojKota = "tropiciel_pas" }
D.przedmioty["tropiciel_pas"].segmenty = {}
D.przedmioty["mag_kapcie_z_pomponem"] = {
	nazwa = "Pom-Pom Slippers",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_kapcie_z_pomponem",
}
D.przedmioty["mag_kapcie_z_pomponem"].segmenty = {}
D.przedmioty["mag_rekawice_do_zmywania"] = {
	nazwa = "Dish Gloves",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_rekawice_do_zmywania",
}
D.przedmioty["mag_rekawice_do_zmywania"].segmenty = {}
D.przedmioty["mag_szlafrok_w_gwiazdki"] = {
	nazwa = "Starry Bathrobe",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_szlafrok_w_gwiazdki",
}
D.przedmioty["mag_szlafrok_w_gwiazdki"].segmenty = {}
D.przedmioty["mag_sznur_od_szlafroka"] = {
	nazwa = "Bathrobe Cord",
	slot = "Belt",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_sznur_od_szlafroka",
}
D.przedmioty["mag_sznur_od_szlafroka"].segmenty = {}
D.przedmioty["mag_szpiczasty_lejek"] = {
	nazwa = "Pointy Funnel",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_szpiczasty_lejek",
}
D.przedmioty["mag_szpiczasty_lejek"].segmenty = {}
D.przedmioty["mag_kapelusz_z_gazety"] = {
	nazwa = "Newspaper Hat",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_kapelusz_z_gazety",
}
D.przedmioty["mag_kapelusz_z_gazety"].segmenty = {}
D.przedmioty["mag_mitenki_w_gwiazdki"] = {
	nazwa = "Starry Mittens",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_mitenki_w_gwiazdki",
}
D.przedmioty["mag_mitenki_w_gwiazdki"].segmenty = {}
D.przedmioty["mag_peleryna_z_obrusa"] = {
	nazwa = "Tablecloth Cape",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_peleryna_z_obrusa",
}
D.przedmioty["mag_peleryna_z_obrusa"].segmenty = {}
D.przedmioty["mag_sandaly_pielgrzyma"] = {
	nazwa = "Pilgrim Sandals",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_sandaly_pielgrzyma",
}
D.przedmioty["mag_sandaly_pielgrzyma"].segmenty = {}
D.przedmioty["mag_szarfa_w_gwiazdki"] = { nazwa = "Starry Scarf", slot = "Belt", kategoria = "Armor", cialo = "dowolne", klasy = { "mag" }, ukrywa = {}, strojKota = "mag_szarfa_w_gwiazdki" }
D.przedmioty["mag_szarfa_w_gwiazdki"].segmenty = {}
D.przedmioty["mag_pantofle_z_zawijasem"] = {
	nazwa = "Curly Slippers",
	slot = "Boots",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_pantofle_z_zawijasem",
}
D.przedmioty["mag_pantofle_z_zawijasem"].segmenty = {}
D.przedmioty["mag_pas_z_fiolkami"] = { nazwa = "Vial Belt", slot = "Belt", kategoria = "Armor", cialo = "dowolne", klasy = { "mag" }, ukrywa = {}, strojKota = "mag_pas_z_fiolkami" }
D.przedmioty["mag_pas_z_fiolkami"].segmenty = {}
D.przedmioty["mag_rekawiczki_kuglarza"] = {
	nazwa = "Juggler Gloves",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_rekawiczki_kuglarza",
}
D.przedmioty["mag_rekawiczki_kuglarza"].segmenty = {}
D.przedmioty["mag_szata_z_zaslony"] = { nazwa = "Curtain Robe", slot = "Chest", kategoria = "Armor", cialo = "dowolne", klasy = { "mag" }, ukrywa = {}, strojKota = "mag_szata_z_zaslony" }
D.przedmioty["mag_szata_z_zaslony"].segmenty = {}
D.przedmioty["mag_szlafmyca_medrca"] = {
	nazwa = "Sage's Nightcap",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_szlafmyca_medrca",
}
D.przedmioty["mag_szlafmyca_medrca"].segmenty = {}
D.przedmioty["mag_filcowe_buty"] = { nazwa = "Felt Boots", slot = "Boots", kategoria = "Armor", cialo = "dowolne", klasy = { "mag" }, ukrywa = {}, strojKota = "mag_filcowe_buty" }
D.przedmioty["mag_filcowe_buty"].segmenty = {}
D.przedmioty["mag_kamizelka_alchemika"] = {
	nazwa = "Alchemist Vest",
	slot = "Chest",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_kamizelka_alchemika",
}
D.przedmioty["mag_kamizelka_alchemika"].segmenty = {}
D.przedmioty["mag_pas_alchemika"] = { nazwa = "Alchemist Belt", slot = "Belt", kategoria = "Armor", cialo = "dowolne", klasy = { "mag" }, ukrywa = {}, strojKota = "mag_pas_alchemika" }
D.przedmioty["mag_pas_alchemika"].segmenty = {}
D.przedmioty["mag_rekawice_alchemika"] = {
	nazwa = "Alchemist Gloves",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_rekawice_alchemika",
}
D.przedmioty["mag_rekawice_alchemika"].segmenty = {}
D.przedmioty["mag_turban_z_recznika"] = {
	nazwa = "Towel Turban",
	slot = "Helmet",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "mag_turban_z_recznika",
}
D.przedmioty["mag_turban_z_recznika"].segmenty = {}
D.przedmioty["uczen_kapelusz"] = { nazwa = "Apprentice Hat", slot = "Helmet", kategoria = "Armor", cialo = "dowolne", klasy = { "mag" }, ukrywa = {}, strojKota = "uczen_kapelusz" }
D.przedmioty["uczen_kapelusz"].segmenty = {}
D.przedmioty["uczen_rekawiczki"] = {
	nazwa = "Apprentice Gloves",
	slot = "Gloves",
	kategoria = "Armor",
	cialo = "dowolne",
	klasy = { "mag" },
	ukrywa = {},
	strojKota = "uczen_rekawiczki",
}
D.przedmioty["uczen_rekawiczki"].segmenty = {}
D.przedmioty["uczen_szarfa"] = { nazwa = "Spellbook Sash", slot = "Belt", kategoria = "Armor", cialo = "dowolne", klasy = { "mag" }, ukrywa = {}, strojKota = "uczen_szarfa" }
D.przedmioty["uczen_szarfa"].segmenty = {}
D.przedmioty["uczen_szata"] = { nazwa = "Apprentice Robe", slot = "Chest", kategoria = "Armor", cialo = "dowolne", klasy = { "mag" }, ukrywa = {}, strojKota = "uczen_szata" }
D.przedmioty["uczen_szata"].segmenty = {}
D.przedmioty["uczen_trzewiki"] = { nazwa = "Star Buckle Shoes", slot = "Boots", kategoria = "Armor", cialo = "dowolne", klasy = { "mag" }, ukrywa = {}, strojKota = "uczen_trzewiki" }
D.przedmioty["uczen_trzewiki"].segmenty = {}
-- Przedmioty stopni (D-106) leżą w osobnych modułach obok (granica długości jednego modułu). Scalenie jest TUTAJ, więc
-- każdy czytelnik dalej bierze jedno D. Moduł szukany obok tego modułu, a gdy go tam nie ma — w
-- Workspace/<kontener>/Moduly. Gdy modułu stopnia nie ma wcale (np. test wczytujący sam ten plik), stopnia po prostu
-- nie ma w danych: znika z list klas i z zestawów, a jego nazwa trafia do D.brakStopni.
local function modulStopnia(nazwa)
	local obok = script and script.Parent
	local m = obok and obok:FindFirstChild(nazwa)
	if m == nil then
		local kontener = workspace and workspace:FindFirstChild(D.kontener)
		local folder = kontener and kontener:FindFirstChild("Moduly")
		m = folder and folder:WaitForChild(nazwa, 5)
	end
	return m
end

local function bezStopnia(lista, stopien)
	local wynik = {}
	for _, x in lista do
		if x.id ~= stopien then
			table.insert(wynik, x)
		end
	end
	return wynik
end

for _, s in D.modulyStopni do
	local m = modulStopnia(s.modul)
	if m ~= nil then
		for id, P in require(m) do
			D.przedmioty[id] = P
		end
	else
		table.insert(D.brakStopni, s.id)
		for _, K in D.klasy do
			K.stopnie = bezStopnia(K.stopnie, s.id)
			K.zestawy = bezStopnia(K.zestawy, s.id)
		end
	end
end
return D
