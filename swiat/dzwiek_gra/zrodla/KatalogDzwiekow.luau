--[[
	KatalogDzwiekow — WYGENEROWANY przez swiat/dzwiek_gra/zbuduj.py z assets/audio/arkusz/sfx_arkusz_a.json
	(odcinki arkusza efektów), map arkuszy muzyki (assets/audio/arkusz/muzyka_arkusz_*.json), ustawienia.json
	(głośności, zdarzenia, muzyka stref i kontekstów) i identyfikatory.json.
	NIE EDYTUJ RĘCZNIE: zmień pliki źródłowe i uruchom python -B swiat/dzwiek_gra/zbuduj.py --sucho.

	Czytają go: OdtwarzaczWalki2 (prototyp walki: odcinki arkusza zamiast wbudowanych dźwięków, gdy arkusz.id ≠ 0)
	i MuzykaStref (muzyka stref i kontekstów). Identyfikator 0 = plik jeszcze nie wgrany (cisza, utwory zastępcze
	albo dźwięki wbudowane). Czasy efektów: poczatek / koniec = sekundy w pliku arkusza, atak / szczyt = sekundy
	od początku odcinka. Utwór muzyki z polami arkusz / poczatek / koniec to odcinek pliku arkusza muzyki
	(sekundy w pliku, już zwężone o margines); bez nich — osobny plik grany w całości.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

return {
	wersja = 1,
	skrot = "f70ecbfaf39b",
	arkusz = {
		id = 93573204965127,
		plik = "sfx_arkusz_a.ogg",
		wariant = "A",
		sha256 = "7fe60bb9cf95a8de1bc3b102a658e42baa4521a86e5ed3bcf59019f6ac061e15",
		dlugosc = 50.143,
		glosnosc = 0.6,
		naraz = 6,
	},
	efekty = {
		sfx_awans_poziom = {
			poczatek = 0.25,
			koniec = 2.627,
			atak = 0.02,
			szczyt = 0.81,
			glosnosc = 0.8,
		},
		sfx_blok_tarcza = {
			poczatek = 2.977,
			koniec = 5.472,
			atak = 0.13,
			szczyt = 0.23,
			glosnosc = 0.9,
		},
		sfx_cios_krytyczny = {
			poczatek = 5.822,
			koniec = 8.5178,
			atak = 1.36,
			szczyt = 1.44,
			glosnosc = 1.0,
		},
		sfx_cios_trafiony = {
			poczatek = 8.8678,
			koniec = 11.1989,
			atak = 0.92,
			szczyt = 1.08,
			glosnosc = 0.9,
		},
		sfx_fanfara_zwyciestwa = {
			poczatek = 11.5488,
			koniec = 14.692,
			atak = 0.03,
			szczyt = 1.02,
			glosnosc = 0.8,
		},
		sfx_galareta_plusk = {
			poczatek = 15.042,
			koniec = 15.4167,
			atak = 0.02,
			szczyt = 0.06,
			glosnosc = 1.0,
		},
		sfx_klik_przycisk = {
			poczatek = 15.7666,
			koniec = 16.0076,
			atak = 0.01,
			szczyt = 0.01,
			glosnosc = 0.6,
		},
		sfx_kula_ognia = {
			poczatek = 16.3576,
			koniec = 19.3553,
			atak = 0.07,
			szczyt = 1.05,
			glosnosc = 0.9,
		},
		sfx_lodowy_pocisk = {
			poczatek = 19.7053,
			koniec = 21.0173,
			atak = 0.35,
			szczyt = 0.6,
			glosnosc = 0.9,
		},
		sfx_monety = {
			poczatek = 21.3673,
			koniec = 23.047,
			atak = 0.01,
			szczyt = 0.18,
			glosnosc = 0.7,
		},
		sfx_ogluszenie = {
			poczatek = 23.397,
			koniec = 24.2633,
			atak = 0.01,
			szczyt = 0.16,
			glosnosc = 0.8,
		},
		sfx_podpalenie_tik = {
			poczatek = 24.6132,
			koniec = 25.5345,
			atak = 0.01,
			szczyt = 0.22,
			glosnosc = 0.6,
		},
		sfx_porazka = {
			poczatek = 25.8845,
			koniec = 29.326,
			atak = 1.86,
			szczyt = 2.75,
			glosnosc = 0.8,
		},
		sfx_przejscie_chmury = {
			poczatek = 29.676,
			koniec = 32.8937,
			atak = 0.3,
			szczyt = 1.0,
			glosnosc = 0.8,
		},
		sfx_ryk_kolos = {
			poczatek = 33.2437,
			koniec = 36.7778,
			atak = 0.1,
			szczyt = 0.45,
			glosnosc = 0.8,
		},
		sfx_tarcza_magiczna = {
			poczatek = 37.1278,
			koniec = 39.7109,
			atak = 0.05,
			szczyt = 1.17,
			glosnosc = 0.8,
		},
		sfx_troll_chrzakniecie = {
			poczatek = 40.0609,
			koniec = 41.7721,
			atak = 0.06,
			szczyt = 1.27,
			glosnosc = 0.8,
		},
		sfx_trucizna_tik = {
			poczatek = 42.1221,
			koniec = 43.1527,
			atak = 0.04,
			szczyt = 0.08,
			glosnosc = 0.6,
		},
		sfx_umiejetnosc_rzut = {
			poczatek = 43.5027,
			koniec = 44.8285,
			atak = 0.35,
			szczyt = 0.78,
			glosnosc = 0.8,
		},
		sfx_unik = {
			poczatek = 45.1785,
			koniec = 45.8346,
			atak = 0.09,
			szczyt = 0.18,
			glosnosc = 0.8,
		},
		sfx_wilk_warkniecie = {
			poczatek = 46.1846,
			koniec = 48.2576,
			atak = 0.01,
			szczyt = 0.35,
			glosnosc = 0.8,
		},
		sfx_zarodniki = {
			poczatek = 48.6075,
			koniec = 49.7927,
			atak = 0.04,
			szczyt = 0.1,
			glosnosc = 0.8,
		},
	},
	zdarzenia = {
		awans = {
			efekt = "sfx_awans_poziom",
			uderzenie = false,
		},
		blok = {
			efekt = "sfx_blok_tarcza",
			uderzenie = true,
		},
		chmury = {
			efekt = "sfx_przejscie_chmury",
			uderzenie = false,
		},
		cios = {
			efekt = "sfx_cios_trafiony",
			uderzenie = true,
		},
		galareta = {
			efekt = "sfx_galareta_plusk",
			uderzenie = true,
		},
		krytyk = {
			efekt = "sfx_cios_krytyczny",
			uderzenie = true,
		},
		kula_ognia = {
			efekt = "sfx_kula_ognia",
			uderzenie = true,
		},
		lodowy_pocisk = {
			efekt = "sfx_lodowy_pocisk",
			uderzenie = true,
		},
		monety = {
			efekt = "sfx_monety",
			uderzenie = false,
		},
		ogluszenie = {
			efekt = "sfx_ogluszenie",
			uderzenie = false,
		},
		porazka = {
			efekt = "sfx_porazka",
			uderzenie = false,
		},
		przycisk = {
			efekt = "sfx_klik_przycisk",
			uderzenie = false,
		},
		ryk_straznika = {
			efekt = "sfx_ryk_kolos",
			uderzenie = false,
		},
		rzut = {
			efekt = "sfx_umiejetnosc_rzut",
			uderzenie = false,
		},
		tarcza = {
			efekt = "sfx_tarcza_magiczna",
			uderzenie = false,
		},
		tik_podpalenie = {
			efekt = "sfx_podpalenie_tik",
			uderzenie = false,
		},
		tik_trucizna = {
			efekt = "sfx_trucizna_tik",
			uderzenie = false,
		},
		troll = {
			efekt = "sfx_troll_chrzakniecie",
			uderzenie = false,
		},
		unik = {
			efekt = "sfx_unik",
			uderzenie = true,
		},
		wilk = {
			efekt = "sfx_wilk_warkniecie",
			uderzenie = false,
		},
		zarodniki = {
			efekt = "sfx_zarodniki",
			uderzenie = false,
		},
		zwyciestwo = {
			efekt = "sfx_fanfara_zwyciestwa",
			uderzenie = false,
		},
	},
	glosyPotworow = {
		bulgotnik = "zarodniki",
		cierniowy_wilk = "wilk",
		gebokwiat = "zarodniki",
		klodoklap = "wilk",
		kokosowy_silacz = "troll",
		lesny_slime = "galareta",
		lesny_troll = "troll",
		muchomornik = "zarodniki",
		pancernik_ruin = "troll",
		rechotek = "galareta",
		ropucha_z_chatka = "troll",
		straznik_lasu = "ryk_straznika",
		straznik_topieli = "ryk_straznika",
		waz_stu_lian = "ryk_straznika",
		zwijogon = "wilk",
	},
	muzyka = {
		przejscie = 2.5,
		przyciszenieWalki = 0.6,
		przyciszenieCzas = 0.8,
		wersjeSwiateczne = false,
		arkusze = {
			muzyka_arkusz_f = {
				id = 71305599283802,
				plik = "muzyka_arkusz_f.ogg",
				sha256 = "aa07b796b875c4734d6d62232e342ed6dbcdd47541771e53bdbea6655ce5f261",
				dlugosc = 148.255,
			},
			muzyka_arkusz_b = {
				id = 0,
				plik = "muzyka_arkusz_b.ogg",
				sha256 = "00f1167bc9e0abc12fe973c7eea518a91656fe6de15c5084520d70df27f986dc",
				dlugosc = 395.388,
			},
			muzyka_arkusz_c = {
				id = 106850257173626,
				plik = "muzyka_arkusz_c.ogg",
				sha256 = "477964b94f8f4f2c65af5eddfe5f12588efe1abab8f7fb6b93eaff6ae6a678eb",
				dlugosc = 107.668,
			},
			muzyka_arkusz_d = {
				id = 108320722386882,
				plik = "muzyka_arkusz_d.ogg",
				sha256 = "cc33f793e15828099a1e8acfe3f925f2f2549cd714999dd79c94a1e7a54807e3",
				dlugosc = 416.018,
			},
			muzyka_arkusz_e = {
				id = 104042871312916,
				plik = "muzyka_arkusz_e.ogg",
				sha256 = "1bbd528075b04a3e85e532c5d959f5a537ebbdf1e400dcff52e64b8570fb5705",
				dlugosc = 409.966,
			},
		},
		konteksty = {
			walka = {
				glosnosc = 0.7,
				utwory = {
					{
						nazwa = "muzyka_13_walka_petla",
						id = 71305599283802,
						arkusz = "muzyka_arkusz_f",
						poczatek = 0.55,
						koniec = 70.0151,
						swieta = {
							nazwa = "muzyka_13_walka_petla_swieta",
							id = 108320722386882,
							arkusz = "muzyka_arkusz_d",
							poczatek = 268.3123,
							koniec = 337.7774,
						},
					},
				},
			},
			walka_straznik = {
				glosnosc = 0.7,
				utwory = {
					{
						nazwa = "muzyka_14_walka_straznik_petla",
						id = 71305599283802,
						arkusz = "muzyka_arkusz_f",
						poczatek = 71.6151,
						koniec = 147.7054,
						swieta = {
							nazwa = "muzyka_14_walka_straznik_petla_swieta",
							id = 108320722386882,
							arkusz = "muzyka_arkusz_d",
							poczatek = 339.3774,
							koniec = 415.4677,
						},
					},
				},
				gatunki = { "straznik_lasu", "straznik_topieli", "waz_stu_lian" },
			},
		},
		strefy = {
			bazar = {
				glosnosc = 0.8,
				podpiete = true,
				utwory = {
					{
						nazwa = "muzyka_16_bazar_targ_kotow_petla",
						id = 106850257173626,
						arkusz = "muzyka_arkusz_c",
						poczatek = 0.55,
						koniec = 52.8102,
						swieta = {
							nazwa = "muzyka_16_bazar_targ_kotow_petla_swieta",
							id = 108320722386882,
							arkusz = "muzyka_arkusz_d",
							poczatek = 0.55,
							koniec = 52.8102,
						},
					},
					{
						nazwa = "muzyka_17_bazar_psotny_petla",
						id = 106850257173626,
						arkusz = "muzyka_arkusz_c",
						poczatek = 54.4102,
						koniec = 107.1182,
						swieta = {
							nazwa = "muzyka_17_bazar_psotny_petla_swieta",
							id = 108320722386882,
							arkusz = "muzyka_arkusz_d",
							poczatek = 54.4102,
							koniec = 107.1182,
						},
					},
				},
				zastepcze = {
					glosnosc = 0.8,
					utwory = {
						{
							nazwa = "muzyka_02_bazar_targ_petla",
							id = 94425435537814,
						},
						{
							nazwa = "muzyka_03_bazar_rzemieslnicy_petla",
							id = 116217836078354,
						},
						{
							nazwa = "muzyka_04_bazar_wieczor_petla",
							id = 75722490819761,
						},
					},
				},
				kontener = "MiasteczkoBazar",
				prostokaty = {
					{ 882.0, 1066.0, -810.0, -590.0 },
				},
			},
			las = {
				glosnosc = 0.8,
				podpiete = true,
				utwory = {
					{
						nazwa = "muzyka_05_las_a_petla",
						id = 70497074484606,
						swieta = {
							nazwa = "muzyka_05_las_a_petla_swieta",
							id = 108320722386882,
							arkusz = "muzyka_arkusz_d",
							poczatek = 108.7182,
							koniec = 186.8668,
						},
					},
					{
						nazwa = "muzyka_05_las_b_petla",
						id = 106582652985449,
						swieta = {
							nazwa = "muzyka_05_las_b_petla_swieta",
							id = 108320722386882,
							arkusz = "muzyka_arkusz_d",
							poczatek = 188.4668,
							koniec = 266.7123,
						},
					},
				},
				kontener = "LasPas",
				prostokaty = {
					{ 1066.0, 1543.92, -784.0, -616.0 },
				},
			},
			bagno = {
				glosnosc = 0.8,
				podpiete = true,
				utwory = {
					{
						nazwa = "muzyka_06_bagno_petla",
						id = 116759284253061,
						swieta = {
							nazwa = "muzyka_06_bagno_petla_swieta",
							id = 104042871312916,
							arkusz = "muzyka_arkusz_e",
							poczatek = 0.55,
							koniec = 69.0127,
						},
					},
					{
						nazwa = "muzyka_06_bagno_b_petla",
						id = 0,
						arkusz = "muzyka_arkusz_b",
						poczatek = 225.8048,
						koniec = 310.2507,
					},
				},
				zastepcze = {
					glosnosc = 0.7,
					utwory = {
						{
							nazwa = "muzyka_05_las_a_petla",
							id = 70497074484606,
							swieta = {
								nazwa = "muzyka_05_las_a_petla_swieta",
								id = 108320722386882,
								arkusz = "muzyka_arkusz_d",
								poczatek = 108.7182,
								koniec = 186.8668,
							},
						},
						{
							nazwa = "muzyka_05_las_b_petla",
							id = 106582652985449,
							swieta = {
								nazwa = "muzyka_05_las_b_petla_swieta",
								id = 108320722386882,
								arkusz = "muzyka_arkusz_d",
								poczatek = 188.4668,
								koniec = 266.7123,
							},
						},
					},
				},
				kontener = "BagnoPas",
				prostokaty = {
					{ 1543.92, 1963.92, -784.0, -616.0 },
				},
			},
			dzungla = {
				glosnosc = 0.8,
				podpiete = true,
				utwory = {
					{
						nazwa = "muzyka_07_dzungla_petla",
						id = 78060184641141,
						swieta = {
							nazwa = "muzyka_07_dzungla_petla_swieta",
							id = 104042871312916,
							arkusz = "muzyka_arkusz_e",
							poczatek = 70.6127,
							koniec = 150.5215,
						},
					},
					{
						nazwa = "muzyka_07_dzungla_b_petla",
						id = 0,
						arkusz = "muzyka_arkusz_b",
						poczatek = 311.8507,
						koniec = 394.8383,
					},
				},
				zastepcze = {
					glosnosc = 0.7,
					utwory = {
						{
							nazwa = "muzyka_05_las_a_petla",
							id = 70497074484606,
							swieta = {
								nazwa = "muzyka_05_las_a_petla_swieta",
								id = 108320722386882,
								arkusz = "muzyka_arkusz_d",
								poczatek = 108.7182,
								koniec = 186.8668,
							},
						},
						{
							nazwa = "muzyka_05_las_b_petla",
							id = 106582652985449,
							swieta = {
								nazwa = "muzyka_05_las_b_petla_swieta",
								id = 108320722386882,
								arkusz = "muzyka_arkusz_d",
								poczatek = 188.4668,
								koniec = 266.7123,
							},
						},
					},
				},
				kontener = "DzunglaPas",
				prostokaty = {
					{ 1963.92, 2383.78, -784.0, -616.0 },
				},
			},
			pustynia = {
				glosnosc = 0.8,
				podpiete = true,
				utwory = {
					{
						nazwa = "muzyka_08_pustynia_petla",
						id = 114595036162855,
						swieta = {
							nazwa = "muzyka_08_pustynia_petla_swieta",
							id = 104042871312916,
							arkusz = "muzyka_arkusz_e",
							poczatek = 152.1215,
							koniec = 238.4156,
						},
					},
				},
				zastepcze = {
					glosnosc = 0.7,
					utwory = {
						{
							nazwa = "muzyka_05_las_a_petla",
							id = 70497074484606,
							swieta = {
								nazwa = "muzyka_05_las_a_petla_swieta",
								id = 108320722386882,
								arkusz = "muzyka_arkusz_d",
								poczatek = 108.7182,
								koniec = 186.8668,
							},
						},
						{
							nazwa = "muzyka_05_las_b_petla",
							id = 106582652985449,
							swieta = {
								nazwa = "muzyka_05_las_b_petla_swieta",
								id = 108320722386882,
								arkusz = "muzyka_arkusz_d",
								poczatek = 188.4668,
								koniec = 266.7123,
							},
						},
					},
				},
				kontener = "PustyniaPas",
				prostokaty = {
					{ 2356.5, 2776.0, -784.0, -616.0 },
				},
			},
			gory = {
				glosnosc = 0.8,
				podpiete = true,
				utwory = {
					{
						nazwa = "muzyka_09_gory_tundra_petla",
						id = 104042871312916,
						arkusz = "muzyka_arkusz_e",
						poczatek = 325.516,
						koniec = 409.4164,
						swieta = {
							nazwa = "muzyka_09_gory_tundra_petla_swieta",
							id = 104042871312916,
							arkusz = "muzyka_arkusz_e",
							poczatek = 240.0156,
							koniec = 323.916,
						},
					},
				},
				zastepcze = {
					glosnosc = 0.7,
					utwory = {
						{
							nazwa = "muzyka_05_las_b_petla",
							id = 106582652985449,
							swieta = {
								nazwa = "muzyka_05_las_b_petla_swieta",
								id = 108320722386882,
								arkusz = "muzyka_arkusz_d",
								poczatek = 188.4668,
								koniec = 266.7123,
							},
						},
						{
							nazwa = "muzyka_08_pustynia_petla",
							id = 114595036162855,
							swieta = {
								nazwa = "muzyka_08_pustynia_petla_swieta",
								id = 104042871312916,
								arkusz = "muzyka_arkusz_e",
								poczatek = 152.1215,
								koniec = 238.4156,
							},
						},
					},
				},
				kontener = "GoryPas",
				prostokaty = {
					{ 2777.0, 3226.0, -738.0, -664.0 },
					{ 2776.0, 3232.0, -784.0, -616.0 },
				},
			},
			menu = {
				glosnosc = 0.35,
				podpiete = false,
				utwory = {
					{
						nazwa = "muzyka_01_menu_a_petla",
						id = 0,
					},
					{
						nazwa = "muzyka_01_menu_b_petla",
						id = 0,
					},
				},
				prostokaty = {  },
			},
		},
	},
}
