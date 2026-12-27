-- Ustawienia trzeciego i czwartego pokoju dla funkcji pokoj({...}) z miejsce.luau: ogród i gabinet weterynarza.
-- Do wklejenia za łazienką. Korzysta z X, ZP i pi z miejsce.luau. Wcześniej w miejsce.luau trzeba dopisać dane siatek:
--   local D3 = dane("DaneSwiatow3")   oraz w rzecz():   local op = (D3 and D3.kuchnia[id]) or (DL and DL.kuchnia[id]) or …
-- Obrazy: podloga_o, tor_o, sciana_o_kafle, tapeta_o, podloga_w, tor_w, sciana_w_kafle, tapeta_w (wynik/armia/*.png).

local ogrod = pokoj({
	ziarno = 31, podloga = "#90CA6A", sciana = "#A8DFF8", sufit = "#D9F2FE", kafelek = "#4FB35A", listwa = "#FFFDF6", tor = "#E3CC9C", akcent = "#FFFDF6", kafelki = { 9, 101 }, dookola = true,
	t_podloga = "podloga_o", t_tapeta = "tapeta_o", t_sciana = "sciana_o_kafle", t_tor = "tor_o",
	glab = { tlo = "#FFC94F", bok = "#E8A23A", promien = "#FFF3C4", w = 46, h = 69.8, cofnij = 3.4 },
	szafka = "sciana_o", gorna = "gorna_o", dywan = "dywan_o", krag = { "#FFFDF6", "#F2384C", "#FFFDF6" }, plot = { "sztachety_o", "waz_o", "grabie_o", "bambus_o" },
	meble = {
		{ "wejscie_o", 0, 122, ZP + 3.4, pi }, { "fontanna_o", -307, 0, ZP + 62, pi }, { "altanka_o", 307, 0, ZP + 71, pi },
		{ "polka_o", -X + 10.5, 92, -120, pi / 2 + pi }, { "polka2_o", X - 10.5, 92, -90, -pi / 2 + pi }, { "polka2_o", -X + 10.5, 92, 40, pi / 2 + pi },
		{ "basenik_o", 0, 0, 130, 0 }, { "lezak_o", -190, 0, 130, -0.5 }, { "parasol_o", 190, 0, 132, 0 },
	},
	duze = { { "konewka_o", 1.2 }, { "doniczka_o", 1.7 }, { "pilka_o", 1.3 }, { "muchomor_o", 1.45 }, { "kalosz_o", 1.4 }, { "slonecznik_o", 1.45 }, { "karmnik_o", 1.45 }, { "taczka_o", 1.2 }, { "arbuz_o", 1.12 }, { "krzak_o", 1.4 }, { "zolw_o", 1.25 }, { "krasnal_o", 1.45 } },
	blat = { { "doniczka_o", -240, 1.7 }, { "muchomor_o", -196, 1.5 }, { "konewka_o", -150, 1.4 }, { "slonecznik_o", -118, 1.6 }, { "krzak_o", 116, 1.4 }, { "kalosz_o", 158, 1.5 }, { "krasnal_o", 200, 1.6 }, { "doniczka_o", 238, 1.7 } },
	katy = { { "krasnal_o", -284, 38, pi + 0.8, 1.8 }, { "pilka_o", 286, 30, pi - 0.8, 1.9 }, { "zolw_o", -280, 78, pi + 1, 1.7 }, { "taczka_o", 284, 78, pi - 0.6, 1.7 }, { "krzak_o", -322, -86, pi + 0.7, 2.3 }, { "slonecznik_o", -320, -34, pi + 0.8, 2.3 }, { "doniczka_o", 322, -96, pi - 0.7, 2.6 }, { "krzak_o", 320, -34, pi - 0.8, 2.3 } },
})

--[[ graty ogrodu do RODZAJE w gra/klient/Graty.luau (do kompletu zostaje „jablko”)
	mala_doniczka_o = { s = 0.44, pyl = "pop", kolor = hex("#8C5A33"), dzwiek = "lup", tempo = 1.4 },
	zoladz_o = { s = 0.42, pyl = "pop", kolor = hex("#C98A4B"), dzwiek = "lup", tempo = 1.7 },
	plasterek_o = { s = 0.5, pyl = "woda", kolor = hex("#FF6E80"), dzwiek = "plusk", tempo = 1.3 },
	nasiona_o = { s = 0.46, pyl = "pop", kolor = hex("#FFD23A"), dzwiek = "szelest", tempo = 1.1 },
	szyszka_o = { s = 0.44, pyl = "pop", kolor = hex("#B9773F"), dzwiek = "szelest", tempo = 1.4 },
	lopatka_o = { s = 0.42, pyl = "trafienie", dzwiek = "puszka", tempo = 1.3 },
	marchewka_o = { s = 0.42, pyl = "pop", kolor = hex("#FF8A3D"), dzwiek = "plucie", tempo = 1.2 },
	biedronka_o = { s = 0.48, pyl = "gwiazdki", dzwiek = "boing", tempo = 1.6 },
]]

local gabinet = pokoj({
	ziarno = 53, podloga = "#DFF6EF", sciana = "#FEEAED", sufit = "#FFFDF6", kafelek = "#CBE5DD", listwa = "#FFFDF6", tor = "#D9CFFA", akcent = "#FF9CC6", kafelki = { 9, 101 }, dookola = true, polysk = 0.04,
	t_podloga = "podloga_w", t_tapeta = "tapeta_w", t_sciana = "sciana_w_kafle", t_tor = "tor_w",
	glab = { tlo = "#FF9AD6", bok = "#FF7AC8", promien = "#FFE6F1", w = 46, h = 69.8, cofnij = 3.4 },
	szafka = "sciana_w", gorna = "gorna_w", dywan = "dywan_w", krag = { "#FFFDF6", "#FFE1E8", "#FF9CC6" }, plot = { "termometr_w", "bandaz_w", "szczoteczka_w", "patyczki_w" },
	meble = {
		{ "plakat_w", 0, 122, ZP + 3.4, pi }, { "akwarium_w", -307, 0, ZP + 62, pi }, { "regal_w", 307, 0, ZP + 71, pi },
		{ "polka_w", -X + 10.5, 92, -120, pi / 2 + pi }, { "polka2_w", X - 10.5, 92, -90, -pi / 2 + pi }, { "polka2_w", -X + 10.5, 92, 40, pi / 2 + pi },
		{ "stol_w", 0, 0, 130, 0 }, { "waga_w", -205, 0, 132, -0.4 }, { "krzesla_w", 200, 0, 138, 0.25 }, { "lampa_w", -143, 0, 150, -1.35, 1.2 },
	},
	duze = { { "sloik_w", 1.35 }, { "tabletki_w", 1.2 }, { "apteczka_w", 1.35 }, { "kolnierz_w", 1.35 }, { "transporter_w", 1.4 }, { "termofor_w", 1.6 }, { "klepsydra_w", 1.35 }, { "miska_w", 1.5 }, { "pilka_w", 1.45 }, { "kosc_w", 1.1 }, { "drapak_w", 1.4 }, { "szczotka_w", 1.3 } },
	blat = { { "sloik_w", -240, 1.5 }, { "klepsydra_w", -196, 1.4 }, { "miska_w", -152, 1.5 }, { "tabletki_w", -116, 1.4 }, { "termofor_w", 116, 1.7 }, { "apteczka_w", 156, 1.5 }, { "pilka_w", 200, 1.5 }, { "sloik_w", 238, 1.5 } },
	katy = { { "transporter_w", -284, 38, pi + 0.8, 1.9 }, { "pilka_w", 286, 30, pi - 0.8, 1.8 }, { "kosc_w", -286, 80, pi + 1, 1.6 }, { "drapak_w", 290, 78, pi - 0.7, 2.1 }, { "drapak_w", -322, -86, pi + 0.8, 2.6 }, { "kolnierz_w", -320, -34, pi + 0.8, 2.2 }, { "szczotka_w", 320, -100, pi - 0.7, 2.2 }, { "transporter_w", 320, -36, pi - 0.8, 2.2 } },
})

--[[ graty gabinetu do RODZAJE w gra/klient/Graty.luau
	kapsulka_w = { s = 0.44, pyl = "pop", kolor = hex("#FF4F93"), dzwiek = "plucie", tempo = 1.5 },
	rybka_w = { s = 0.48, pyl = "pop", kolor = hex("#DDA05E"), dzwiek = "szelest", tempo = 1.3 },
	plaster_w = { s = 0.42, pyl = "pop", kolor = hex("#F1D2A2"), dzwiek = "pop", tempo = 1.2 },
	rolka_w = { s = 0.5, pyl = "pop", kolor = Color3.new(1, 1, 1), dzwiek = "szelest", tempo = 1.6 },
	myszka_w = { s = 0.44, pyl = "gwiazdki", dzwiek = "boing", tempo = 1.7 },
	lizak_w = { s = 0.38, pyl = "pop", kolor = hex("#FF7AC8"), dzwiek = "lup", tempo = 1.3 },
	puszeczka_w = { s = 0.42, pyl = "trafienie", dzwiek = "puszka", tempo = 1.3 },
	syropek_w = { s = 0.44, pyl = "woda", kolor = hex("#8A4FD0"), dzwiek = "plusk", tempo = 1.2 },
]]
