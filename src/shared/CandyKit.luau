-- WYGENEROWANE przez tools/candy_kit.py luau z assets/manifest.json — nie edytuj ręcznie.
-- Części wspólne okien Candy Sky (D-249): ramki kafelków według rzadkości, pusty slot, kolory rzadkości, ikony.
return {
	Ramka = {
		common = "rbxassetid://113500362454032",
		uncommon = "rbxassetid://116032657274862",
		rare = "rbxassetid://137700422791926",
		epic = "rbxassetid://134276858550786",
		legendary = "rbxassetid://107244052720612",
		unique = "rbxassetid://96462084750536",
	},
	Pusty = "rbxassetid://140658192828051",
	Kolor = {
		common = "808A98",
		uncommon = "3AA848",
		rare = "2C84E2",
		epic = "9E5CE2",
		legendary = "E89616",
		unique = "E24896",
	},
	Ikona = {
		Klodka = "rbxassetid://103430583640071",
		Plecak = "rbxassetid://96451820583288",
		Ptaszek = "rbxassetid://101488365444738",
		Plus = "rbxassetid://140529044007135",
		Strzalka = "rbxassetid://95789299401025",
		Lapa = "rbxassetid://122375364816316",
		Gwiazda = "rbxassetid://117512348114029",
		Metka = "rbxassetid://72238831655363",
	},
	-- karta przedmiotu (makieta 03): rama rozciągana w pionie (Slice), nagłówek i plakietka oceny barwione kolorem;
	-- wymiary w pikselach obrazu ramy (tools/karta_candy_czesci.py)
	Karta = {
		Rama = "rbxassetid://140490342502125",
		Naglowek = "rbxassetid://76324825114410",
		Ocena = "rbxassetid://112751394779545",
		Obraz = { 512, 568 },
		SliceGora = 191,
		SliceDol = 122,
		NaglowekRect = { 37, 40, 438, 143 },
		Fiolet = { 44.0, 178.8 },
		DolWnetrza = 63.7,
	},
	-- menu kołowe przedmiotu (makieta 04): pierścień z dwiema podziałkami, rybka, znak anulowania;
	-- ROtworu = promień otworu z obwódką w ułamku średnicy obrazu
	Menu = {
		Pierscien = "rbxassetid://101232934120133",
		Rybka = "rbxassetid://140692028894580",
		Anuluj = "rbxassetid://136135573858171",
		ROtworu = 0.2459,
	},
	-- okno drzewka umiejętności (makieta 05): prostokąty w pikselach ekranu projektu 1920 × 1080
	-- (tools/drzewko_candy_czesci.py); Heks.Lico* = lico kafla w ułamkach wysokości obrazu
	Drzewko = {
		Okno = { "rbxassetid://121459153696156", "rbxassetid://95197648054573", "rbxassetid://101968212351912", "rbxassetid://134588356941499" },
		Panel = { 97, 36, 1823, 1036 },
		Baner = { 623, 42, 1299, 149 },
		Mapa = { 156, 191, 1767, 982 },
		Heks = {
			Bialy = "rbxassetid://72762599209388",
			Niebieski = "rbxassetid://89873917238801",
			Zielony = "rbxassetid://124156064914179",
			Fioletowy = "rbxassetid://100927361671762",
			Zloty = "rbxassetid://118615498131167",
			Szary = "rbxassetid://71495529698096",
			Obraz = { 256, 242 },
			LicoGora = 0.0256,
			LicoDol = 0.8436,
		},
		ZakladkaZolta = "rbxassetid://107188908986624",
		ZakladkaNiebieska = "rbxassetid://116012281434180",
		Licznik = "rbxassetid://132979057329114",
	},
	X = "rbxassetid://82090292590443",
	-- okna Index i sklepu Robux: płyta okna w 4 kaflach i prostokąty w pikselach ekranu projektu 1920 × 1080;
	-- części jako { obraz, szerokość, wysokość } w pikselach obrazu (do SliceCenter i proporcji)
	Okna = {
		Plyta = { "rbxassetid://94782618573775", "rbxassetid://117291968813105", "rbxassetid://122317524406561", "rbxassetid://128813229583933" },
		Panel = { 97, 36, 1823, 1036 },
		Baner = { 623, 42, 1299, 148 },
		Wnetrze = { 188, 226, 1732, 942 },
		Indeks = {
			KrainaLas = { "rbxassetid://124485700335547", 360, 120 },
			KrainaBagno = { "rbxassetid://85556989509872", 360, 120 },
			KrainaDzungla = { "rbxassetid://115380485389122", 360, 120 },
			KrainaUnique = { "rbxassetid://128784849529121", 360, 120 },
			Pasek = { "rbxassetid://107424755269440", 683, 120 },
			Plakietka = { "rbxassetid://123283427229221", 321, 120 },
			Panel = { "rbxassetid://75055299153127", 640, 208 },
			PanelZloty = { "rbxassetid://71001416299166", 640, 209 },
			Slot = { "rbxassetid://138923716486368", 256, 256 },
			SlotPusty = { "rbxassetid://127828159450302", 256, 258 },
			Kafel = { "rbxassetid://118365509667869", 256, 257 },
			Jajko = { las = "rbxassetid://125872585313119", bagno = "rbxassetid://76189557445011", dzungla = "rbxassetid://126237921878104" },
		},
		Sklep = {
			SekcjaPomaranczowa = { "rbxassetid://105308345552911", 405, 120 },
			SekcjaFioletowa = { "rbxassetid://93754401226111", 405, 120 },
			SekcjaNiebieska = { "rbxassetid://101273312563869", 404, 120 },
			Pssst = { "rbxassetid://87000992061426", 816, 120 },
			Karta = { "rbxassetid://117667431527032", 640, 218 },
			RamkaIkony = { "rbxassetid://128639849575076", 256, 243 },
			Kup = { "rbxassetid://133942918676221", 372, 120 },
			Naklejka = { "rbxassetid://108703707192643", 219, 120 },
			Robux = { "rbxassetid://134679802134695", 128, 139 },
			Licznik = { "rbxassetid://88050843622870", 409, 120 },
			Diament = { "rbxassetid://140078364679388", 128, 115 },
			Handlarz = { "rbxassetid://113755926992069", 400, 307 },
		},
	},
}
