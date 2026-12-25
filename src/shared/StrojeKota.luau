--!nonstrict
--[[
	StrojeKota — przedmioty zakładane na KOTA gracza (ReplicatedStorage.Shared.StrojeKota). PROPOZYCJA, modele przykładowe.

	Paweł 29.11: „żeby [sety] były widoczne na tych kotkach… zrobić te modele przykładowo” oraz „używajmy tylko tych
	nowych [przedmiotów], które Karol generował” — wzorem są NOWE ikony zestawów (swiat/postacie/ikony_zestawow.json,
	assets/processed/ZestawyIkony/), nie stary katalog na ciało ludzika. Zestawy po pięć części (nakrycie głowy,
	klata, rękawice, pas, buty): wyjątkowe Ucznia (Mag) i Tropiciela (Zwiadowca) oraz osiem zestawów Lasu z puli
	Lv 1–10 (cztery Maga, cztery Zwiadowcy). Każdy przedmiot ma też ikonę 2D (d.ikona) do okien.

	Każdy przedmiot to lista prostych brył przypiętych (WeldConstraint) do kości kota — tych samych nazw co w modelach
	ReplicatedStorage.KotyRasSwiat.Race_<Id> (Head, UpperTorso, LowerTorso, RightUpperArm, …), więc bryły chodzą
	z klipami kota. Pozycje w układzie kości w pozie spoczynkowej: +X = prawa strona kota, +Y = góra, −Z = przód.
	Bryła z kością „P:<Nazwa>” powstaje dwa razy — na Right<Nazwa> i lustrzanie na Left<Nazwa>.

	API:
		S.zaloz(model, id, skala?) -> { BasePart }     -- przypina przedmiot do kota, zwraca nowe bryły
		S.zalozListe(model, "id,id,…", skala?) -> { BasePart }  -- znane id z listy (nieznane pomija)
		S.zdejmij(model)                                -- usuwa wszystkie przypięte przedmioty
		S.znane(napis) -> string                        -- z listy „id,id” zostawia znane id (do porównań)
		S.przedmioty[id] = { nazwa, slot, klasa, zestaw, czesci }, S.zestawy[nazwa] = { id, … }
	Kto zakłada: src/client/KotRasySwiatClient (atrybuty gracza StrojProba_<klasa> — jak broń u kowala — oraz
	StrojKotaProba do przymiarki w Studio) i podgląd tools/studio/koty_zestawy_podglad.py.
]]

local S = {}

local K = {
	granat = "2E3F86", granat_c = "1F2B5E", srebro = "B8C4DA", krem = "F1E3BC", krem_c = "DCCB9C", gwiazda = "EEF2FF",
	biel = "F5F7FB", mankiet = "9FB0D0", braz = "8A4F2A", zloto = "E0A93C",
	zielen = "4C9A3C", zielen_c = "2F6E2B", lisc = "7CC84E", lisc_c = "5FAE3C", skora = "8C5A34", skora_c = "5E3A1F",
	szyszka = "A9713C", kosc = "EFE6CF", czerwien = "D8483A", mosiadz = "B8862D",
}

-- bryła: { kość, kształt, rozmiar, pozycja, kolor, obrót (stopnie X, Y, Z)? }
-- kształty: "blok", "kula" (elipsoida), "walec" (rozmiar = { średnica, wysokość }, oś = lokalne Y), "klin"
local function c(kosc, ksztalt, rozmiar, poz, kolor, obrot)
	return { kosc = kosc, ksztalt = ksztalt, rozmiar = rozmiar, poz = poz, kolor = K[kolor] or kolor, obrot = obrot }
end

-- Wymiary kota (zmierzone 29.11 na Race_Human, układ kości): głowa x ±0,85, y −0,65…+0,85, z ±0,75; uszy stoją na
-- głowie (środek kości ucha = 1,06 nad środkiem głowy, ucho sięga do 1,53); tułów ±0,75 × ±0,46 × ±0,58; ramię ±0,29;
-- dłoń ±0,21, y −0,25…+0,09; stopa z −0,59…+0,27. Bryły stroju są o 0,04–0,08 większe od ciała.
-- Nakrycia głowy (Paweł 29.11: „żeby dobrze leżały na modelu”): głowa każdej rasy to ten sam blok 1,7 × 1,5 × 1,5,
-- ale rasy mają na niej różne rzeczy — włosy elfów, kok orka, irokez goblina, długie albo szerokie uszy. Dlatego:
--   uszy = { kolor, srodek }  — osłony uszu robią się SAME z prawdziwych uszu tej rasy (kopie brył ucha, o 16% większe,
--                               w kolorze nakrycia), więc pasują do każdej rasy; prawdziwe uszy chowają się pod nimi (D-156);
--   ukrywa = { wzorce nazw }  — bryły głowy, które nakrycie zasłania (włosy pod kapturem); rogi i aureola zostają.
S.przedmioty = {
	------------------------------------------------------------ zestaw Ucznia (Mag)
	uczen_kapelusz = { nazwa = "Apprentice Hat", slot = "Helmet", klasa = "mag", zestaw = "uczen",
		uszy = { kolor = "granat", srodek = "granat_c" },
		ukrywa = { "^Wlosy", "^Kucyk", "^Kok", "^Sznurek", "^Irokez", "^Grzywka", "^Kosmyk", "^Pasmo", "^Warkocz" },
		czesci = {
			-- rondo na wysokości czoła, opaska i denko obejmujące czubek głowy — kapelusz jest NA głowie, nie w niej
			c("Head", "walec", { 3.1, 0.12 }, { 0, 0.64, 0 }, "granat"),
			c("Head", "blok", { 1.9, 0.14, 1.7 }, { 0, 0.74, 0 }, "srebro"),
			c("Head", "blok", { 1.84, 0.36, 1.64 }, { 0, 0.95, 0 }, "granat"),
			c("Head", "walec", { 1.5, 0.4 }, { 0, 1.31, 0.03 }, "granat"),
			c("Head", "walec", { 1.16, 0.4 }, { 0, 1.67, 0.08 }, "granat", { 8, 0, 0 }),
			c("Head", "walec", { 0.84, 0.4 }, { 0.03, 2.01, 0.18 }, "granat", { 20, 0, -6 }),
			c("Head", "walec", { 0.54, 0.36 }, { 0.09, 2.29, 0.35 }, "granat", { 42, 0, -12 }),
			c("Head", "walec", { 0.32, 0.32 }, { 0.17, 2.44, 0.58 }, "granat", { 78, 0, -16 }),
			c("Head", "kula", { 0.28, 0.28, 0.28 }, { 0.22, 2.37, 0.8 }, "srebro"),
			c("Head", "blok", { 0.26, 0.26, 0.05 }, { -0.42, 0.97, -0.83 }, "gwiazda", { 0, 0, 45 }),
			c("Head", "blok", { 0.18, 0.18, 0.05 }, { 0.46, 0.99, -0.83 }, "gwiazda", { 0, 0, 45 }),
			c("Head", "blok", { 0.22, 0.22, 0.05 }, { 0.08, 1.33, -0.74 }, "gwiazda", { 0, 0, 45 }),
			c("Head", "blok", { 0.16, 0.16, 0.05 }, { -0.14, 1.68, -0.5 }, "gwiazda", { 0, 0, 45 }),
			c("Head", "blok", { 0.2, 0.05, 0.2 }, { 0.6, 0.71, -1.15 }, "gwiazda", { 0, 45, 0 }),
			c("Head", "blok", { 0.16, 0.05, 0.16 }, { -0.85, 0.71, -0.95 }, "gwiazda", { 0, 45, 0 }),
		} },
	uczen_szata = { nazwa = "Apprentice Robe", slot = "Chest", klasa = "mag", zestaw = "uczen", czesci = {
		c("UpperTorso", "blok", { 1.6, 0.98, 1.26 }, { 0, 0, 0 }, "granat"),
		c("UpperTorso", "blok", { 1.72, 0.16, 1.38 }, { 0, 0.44, 0 }, "srebro"),
		c("UpperTorso", "blok", { 0.18, 0.78, 0.05 }, { 0, -0.07, -0.64 }, "srebro"),
		c("UpperTorso", "blok", { 0.26, 0.26, 0.06 }, { 0, 0.22, -0.66 }, "gwiazda", { 0, 0, 45 }),
		c("UpperTorso", "blok", { 0.13, 0.13, 0.05 }, { -0.46, 0.44, -0.7 }, "gwiazda", { 0, 0, 45 }),
		c("UpperTorso", "blok", { 0.13, 0.13, 0.05 }, { 0.46, 0.44, -0.7 }, "gwiazda", { 0, 0, 45 }),
		c("LowerTorso", "blok", { 1.64, 0.62, 1.3 }, { 0, -0.33, 0.02 }, "granat"),
		c("LowerTorso", "blok", { 1.7, 0.1, 1.36 }, { 0, -0.63, 0.02 }, "srebro"),
		c("LowerTorso", "blok", { 0.18, 0.62, 0.05 }, { 0, -0.33, -0.64 }, "srebro"),
		c("P:UpperArm", "blok", { 0.68, 0.5, 0.68 }, { 0, 0, 0 }, "granat"),
		c("P:LowerArm", "blok", { 0.72, 0.32, 0.72 }, { 0.01, 0.02, 0 }, "granat"),
		c("P:LowerArm", "blok", { 0.78, 0.1, 0.78 }, { 0.01, -0.17, 0 }, "srebro"),
	} },
	uczen_rekawiczki = { nazwa = "Apprentice Gloves", slot = "Gloves", klasa = "mag", zestaw = "uczen", czesci = {
		c("P:Hand", "blok", { 0.52, 0.4, 0.52 }, { 0, -0.09, 0 }, "biel"),
		c("P:Hand", "blok", { 0.58, 0.12, 0.58 }, { 0, 0.1, 0 }, "mankiet"),
		c("P:Hand", "blok", { 0.05, 0.14, 0.14 }, { 0.3, 0.1, 0 }, "gwiazda", { 45, 0, 0 }),
	} },
	uczen_szarfa = { nazwa = "Spellbook Sash", slot = "Belt", klasa = "mag", zestaw = "uczen", czesci = {
		c("UpperTorso", "blok", { 1.68, 0.2, 1.34 }, { 0, -0.38, 0 }, "krem"),
		c("UpperTorso", "blok", { 0.3, 0.28, 0.12 }, { 0.32, -0.38, -0.7 }, "krem_c"),
		c("LowerTorso", "blok", { 0.18, 0.52, 0.06 }, { 0.24, -0.16, -0.69 }, "krem", { 0, 0, -8 }),
		c("LowerTorso", "blok", { 0.15, 0.42, 0.06 }, { 0.43, -0.12, -0.7 }, "krem_c", { 0, 0, 10 }),
		c("LowerTorso", "blok", { 0.4, 0.48, 0.14 }, { -0.44, -0.22, -0.72 }, "braz"),
		c("LowerTorso", "blok", { 0.34, 0.42, 0.1 }, { -0.42, -0.22, -0.69 }, "krem"),
		c("LowerTorso", "blok", { 0.18, 0.18, 0.04 }, { -0.44, -0.22, -0.8 }, "zloto", { 0, 0, 45 }),
		c("LowerTorso", "blok", { 0.08, 0.56, 0.2 }, { -0.66, 0.12, -0.7 }, "krem", { 0, 20, 18 }),
	} },
	uczen_trzewiki = { nazwa = "Star Buckle Shoes", slot = "Boots", klasa = "mag", zestaw = "uczen", czesci = {
		c("P:Foot", "blok", { 0.6, 0.28, 0.96 }, { 0, 0.03, -0.16 }, "granat"),
		c("P:Foot", "blok", { 0.32, 0.2, 0.3 }, { 0, 0.13, -0.7 }, "granat", { 35, 0, 0 }),
		c("P:Foot", "kula", { 0.2, 0.2, 0.2 }, { 0, 0.3, -0.83 }, "srebro"),
		c("P:Foot", "blok", { 0.63, 0.1, 0.26 }, { 0, 0.17, -0.02 }, "braz"),
		c("P:Foot", "blok", { 0.22, 0.05, 0.2 }, { 0, 0.23, -0.02 }, "zloto"),
		c("P:LowerLeg", "blok", { 0.54, 0.3, 0.54 }, { 0, 0, 0 }, "granat"),
		c("P:LowerLeg", "blok", { 0.05, 0.14, 0.14 }, { 0.29, 0, 0 }, "gwiazda", { 45, 0, 0 }),
	} },
	------------------------------------------------------------ zestaw Tropiciela (Zwiadowca)
	tropiciel_kaptur = { nazwa = "Tracker Hood", slot = "Helmet", klasa = "zwiadowca", zestaw = "tropiciel",
		uszy = { kolor = "zielen", srodek = "zielen_c" },
		ukrywa = { "^Wlosy", "^Kucyk", "^Kok", "^Sznurek", "^Irokez", "^Grzywka", "^Kosmyk", "^Pasmo", "^Warkocz" },
		czesci = {
			-- skorupa: góra, tył, boki — cała głowa w kapturze
			c("Head", "blok", { 2.04, 0.2, 1.86 }, { 0, 0.98, 0.04 }, "zielen"),
			c("Head", "blok", { 2.04, 1.78, 0.2 }, { 0, 0.19, 0.88 }, "zielen"),
			c("P:Head", "blok", { 0.16, 1.78, 1.76 }, { 0.94, 0.19, 0 }, "zielen"),
			-- rama wokół pyszczka: daszek nad czołem i dwa „policzki”, od środka ciemna lamówka
			c("Head", "blok", { 2.04, 0.36, 0.2 }, { 0, 0.9, -0.9 }, "zielen"),
			c("Head", "blok", { 1.64, 0.07, 0.18 }, { 0, 0.7, -0.89 }, "zielen_c"),
			c("P:Head", "blok", { 0.2, 1.42, 0.2 }, { 0.92, 0.01, -0.9 }, "zielen"),
			c("P:Head", "blok", { 0.05, 1.36, 0.18 }, { 0.8, 0.01, -0.89 }, "zielen_c"),
			-- szpic kaptura z tyłu
			c("Head", "klin", { 1.1, 0.5, 1.0 }, { 0, 1.33, 0.44 }, "zielen"),
			c("Head", "blok", { 0.5, 0.3, 0.36 }, { 0, 1.42, 1.04 }, "zielen", { -30, 0, 0 }),
			-- pelerynka na ramionach ze złotą zapinką — domyka ramę od dołu
			c("UpperTorso", "blok", { 1.9, 0.26, 1.7 }, { 0, 0.38, -0.05 }, "zielen_c"),
			c("UpperTorso", "blok", { 0.22, 0.22, 0.08 }, { 0, 0.38, -0.93 }, "zloto", { 0, 0, 45 }),
			-- pióro za prawym uchem
			c("Head", "blok", { 0.1, 0.95, 0.32 }, { 1.08, 0.85, 0.1 }, "lisc", { -18, 0, -20 }),
			c("Head", "blok", { 0.05, 1.0, 0.07 }, { 1.14, 0.85, 0.1 }, "kosc", { -18, 0, -20 }),
		} },
	tropiciel_kaftan = { nazwa = "Tracker Jerkin", slot = "Chest", klasa = "zwiadowca", zestaw = "tropiciel", czesci = {
		c("UpperTorso", "blok", { 1.58, 0.96, 1.24 }, { 0, 0, 0 }, "skora"),
		c("UpperTorso", "blok", { 0.07, 0.58, 0.04 }, { 0, 0.02, -0.63 }, "skora_c"),
		c("UpperTorso", "blok", { 0.36, 0.05, 0.05 }, { 0, 0.2, -0.635 }, "krem", { 0, 0, 22 }),
		c("UpperTorso", "blok", { 0.36, 0.05, 0.05 }, { 0, 0.04, -0.635 }, "krem", { 0, 0, -22 }),
		c("UpperTorso", "blok", { 0.36, 0.05, 0.05 }, { 0, -0.12, -0.635 }, "krem", { 0, 0, 22 }),
		c("UpperTorso", "blok", { 0.18, 0.22, 0.1 }, { 0, 0.36, -0.67 }, "szyszka"),
		c("LowerTorso", "blok", { 1.62, 0.34, 1.28 }, { 0, -0.17, 0.02 }, "skora"),
		c("LowerTorso", "blok", { 1.66, 0.06, 1.32 }, { 0, -0.35, 0.02 }, "skora_c"),
		c("P:UpperArm", "blok", { 0.72, 0.1, 0.62 }, { 0.06, 0.3, 0 }, "lisc", { 0, 0, -18 }),
		c("P:UpperArm", "blok", { 0.52, 0.08, 0.44 }, { 0.2, 0.4, 0.04 }, "lisc_c", { 0, 0, -34 }),
	} },
	tropiciel_karwasze = { nazwa = "Tracker Bracers", slot = "Gloves", klasa = "zwiadowca", zestaw = "tropiciel", czesci = {
		c("P:Hand", "blok", { 0.52, 0.4, 0.52 }, { 0, -0.09, 0 }, "skora"),
		c("P:LowerArm", "blok", { 0.58, 0.38, 0.58 }, { 0.01, 0, 0 }, "skora_c"),
		c("P:LowerArm", "blok", { 0.05, 0.22, 0.22 }, { 0.31, 0, 0 }, "lisc", { 45, 0, 0 }),
	} },
	tropiciel_pas = { nazwa = "Spyglass Belt", slot = "Belt", klasa = "zwiadowca", zestaw = "tropiciel", czesci = {
		c("UpperTorso", "blok", { 1.66, 0.2, 1.32 }, { 0, -0.36, 0 }, "skora_c"),
		c("UpperTorso", "blok", { 0.34, 0.3, 0.06 }, { 0, -0.36, -0.68 }, "zloto"),
		c("UpperTorso", "blok", { 0.17, 0.13, 0.07 }, { 0, -0.36, -0.685 }, "skora_c"),
		c("LowerTorso", "walec", { 0.34, 0.07 }, { -0.44, -0.2, -0.68 }, "zloto", { 90, 0, 0 }),
		c("LowerTorso", "walec", { 0.25, 0.08 }, { -0.44, -0.2, -0.69 }, "biel", { 90, 0, 0 }),
		c("LowerTorso", "blok", { 0.04, 0.17, 0.04 }, { -0.44, -0.2, -0.74 }, "czerwien", { 0, 0, 30 }),
		c("LowerTorso", "walec", { 0.17, 0.42 }, { 0.44, -0.22, -0.7 }, "mosiadz"),
		c("LowerTorso", "walec", { 0.22, 0.08 }, { 0.44, -0.41, -0.7 }, "zloto"),
		c("LowerTorso", "blok", { 0.38, 0.32, 0.2 }, { 0.5, -0.16, 0.74 }, "skora"),
		c("LowerTorso", "blok", { 0.4, 0.12, 0.22 }, { 0.5, -0.04, 0.74 }, "skora_c"),
	} },
	tropiciel_buty = { nazwa = "Tracker Boots", slot = "Boots", klasa = "zwiadowca", zestaw = "tropiciel", czesci = {
		c("P:Foot", "blok", { 0.6, 0.28, 0.96 }, { 0, 0.03, -0.16 }, "skora"),
		c("P:Foot", "blok", { 0.63, 0.06, 0.99 }, { 0, -0.1, -0.16 }, "skora_c"),
		c("P:LowerLeg", "blok", { 0.56, 0.34, 0.56 }, { 0, 0, 0 }, "skora"),
		c("P:LowerLeg", "blok", { 0.64, 0.12, 0.64 }, { 0, 0.14, 0 }, "zielen_c"),
		c("P:LowerLeg", "blok", { 0.05, 0.2, 0.18 }, { 0.33, 0.12, 0.05 }, "lisc", { 30, 0, 0 }),
	} },
}

------------------------------------------------------------ zestawy Lasu (pula Lv 1–10): 4 Maga + 4 Zwiadowcy
-- Paweł 29.11: „dawaj, wrzucaj modele oraz ikonki”. Wzór: ikony 2D Karola (assets/processed/ZestawyIkony/Zestaw_Mag1…4,
-- Zestaw_Zwiadowca1…4). Wspólne bryły (korpus, rękawy, rękawice, pas, but, kaptur) robią funkcje niżej, przedmiot
-- dokłada to, po czym się go poznaje (gwiazdki, fiolki, szyszki…).
local function lacz(...)
	local w = {}
	for _, lista in ipairs({ ... }) do
		for _, e in ipairs(lista) do
			table.insert(w, e)
		end
	end
	return w
end
local function gw(kosc, x, y, zz, kolor, r) -- gwiazdka / romb na przedniej ścianie
	return c(kosc, "blok", { r or 0.2, r or 0.2, 0.05 }, { x, y, zz }, kolor, { 0, 0, 45 })
end
local function korpus(kolor, dlugi, obszycie)
	local t = { c("UpperTorso", "blok", { 1.6, 0.98, 1.26 }, { 0, 0, 0 }, kolor) }
	if dlugi then
		table.insert(t, c("LowerTorso", "blok", { 1.64, 0.62, 1.3 }, { 0, -0.33, 0.02 }, kolor))
		if obszycie then
			table.insert(t, c("LowerTorso", "blok", { 1.7, 0.1, 1.36 }, { 0, -0.63, 0.02 }, obszycie))
		end
	else
		table.insert(t, c("LowerTorso", "blok", { 1.62, 0.34, 1.28 }, { 0, -0.17, 0.02 }, kolor))
		if obszycie then
			table.insert(t, c("LowerTorso", "blok", { 1.66, 0.06, 1.32 }, { 0, -0.35, 0.02 }, obszycie))
		end
	end
	return t
end
local function rekawy(kolor, mankiet)
	local t = {
		c("P:UpperArm", "blok", { 0.68, 0.5, 0.68 }, { 0, 0, 0 }, kolor),
		c("P:LowerArm", "blok", { 0.72, 0.32, 0.72 }, { 0.01, 0.02, 0 }, kolor),
	}
	if mankiet then
		table.insert(t, c("P:LowerArm", "blok", { 0.78, 0.1, 0.78 }, { 0.01, -0.17, 0 }, mankiet))
	end
	return t
end
local function narzutka(kolor) -- peleryna na ramionach zamiast rękawów
	return { c("P:UpperArm", "blok", { 0.74, 0.56, 0.78 }, { 0.02, 0.02, 0 }, kolor) }
end
local function rekawice(kolor, mankiet, bezPalcow)
	local t = {}
	if bezPalcow then
		table.insert(t, c("P:Hand", "blok", { 0.52, 0.26, 0.52 }, { 0, -0.01, 0 }, kolor))
	else
		table.insert(t, c("P:Hand", "blok", { 0.52, 0.4, 0.52 }, { 0, -0.09, 0 }, kolor))
	end
	if mankiet then
		table.insert(t, c("P:Hand", "blok", { 0.58, 0.12, 0.58 }, { 0, 0.1, 0 }, mankiet))
	end
	return t
end
local function karwasz(kolor) -- długi mankiet na przedramieniu
	return { c("P:LowerArm", "blok", { 0.58, 0.38, 0.58 }, { 0.01, 0, 0 }, kolor) }
end
local function pas(kolor, klamra)
	local t = { c("UpperTorso", "blok", { 1.66, 0.2, 1.32 }, { 0, -0.36, 0 }, kolor) }
	if klamra then
		table.insert(t, c("UpperTorso", "blok", { 0.34, 0.3, 0.06 }, { 0, -0.36, -0.68 }, klamra))
		table.insert(t, c("UpperTorso", "blok", { 0.17, 0.13, 0.07 }, { 0, -0.36, -0.685 }, kolor))
	end
	return t
end
local function wisi(x, kolor, rozmiar, sznurek) -- rzecz wisząca na pasie z przodu
	return {
		c("LowerTorso", "blok", { 0.05, 0.2, 0.05 }, { x, -0.06, -0.67 }, sznurek or "krem_c"),
		c("LowerTorso", "blok", rozmiar, { x, -0.06 - 0.1 - rozmiar[2] / 2, -0.69 }, kolor),
	}
end
local function but(kolor, podeszwa, cholewka, niski)
	local t = {}
	if niski then
		table.insert(t, c("P:Foot", "blok", { 0.6, 0.2, 0.96 }, { 0, 0.0, -0.16 }, kolor))
	else
		table.insert(t, c("P:Foot", "blok", { 0.6, 0.28, 0.96 }, { 0, 0.03, -0.16 }, kolor))
	end
	if podeszwa then
		table.insert(t, c("P:Foot", "blok", { 0.63, 0.06, 0.99 }, { 0, -0.1, -0.16 }, podeszwa))
	end
	if cholewka then
		table.insert(t, c("P:LowerLeg", "blok", { 0.56, 0.34, 0.56 }, { 0, 0, 0 }, cholewka))
	end
	return t
end
local function kapturBryly(kolor, lamowka)
	return {
		c("Head", "blok", { 2.04, 0.2, 1.86 }, { 0, 0.98, 0.04 }, kolor),
		c("Head", "blok", { 2.04, 1.78, 0.2 }, { 0, 0.19, 0.88 }, kolor),
		c("P:Head", "blok", { 0.16, 1.78, 1.76 }, { 0.94, 0.19, 0 }, kolor),
		c("Head", "blok", { 2.04, 0.36, 0.2 }, { 0, 0.9, -0.9 }, kolor),
		c("Head", "blok", { 1.64, 0.07, 0.18 }, { 0, 0.7, -0.89 }, lamowka),
		c("P:Head", "blok", { 0.2, 1.42, 0.2 }, { 0.92, 0.01, -0.9 }, kolor),
		c("P:Head", "blok", { 0.05, 1.36, 0.18 }, { 0.8, 0.01, -0.89 }, lamowka),
		c("Head", "klin", { 1.1, 0.5, 1.0 }, { 0, 1.33, 0.44 }, kolor),
		c("Head", "blok", { 0.5, 0.3, 0.36 }, { 0, 1.42, 1.04 }, kolor, { -30, 0, 0 }),
		c("UpperTorso", "blok", { 1.9, 0.26, 1.7 }, { 0, 0.38, -0.05 }, lamowka),
	}
end
-- 25.12.2026 (Paweł: na elfie i mrocznym elfie nie widać kapelusza): włosy kotów v3 to jedna bryła „Wlosy”, więc
-- nakrycie chowa całe włosy, a nie samą „kopułę” i „czapę” ze starych modeli
local WLOSY = { "^Wlosy", "^Kucyk", "^Kok", "^Sznurek", "^Irokez", "^Grzywka", "^Kosmyk", "^Pasmo", "^Warkocz" }
local WLOSY_GORA = WLOSY
local function dodaj(id, slot, klasa, zestaw, czesci, uszy, ukrywa)
	S.przedmioty[id] = { slot = slot, klasa = klasa, zestaw = zestaw, czesci = czesci, uszy = uszy, ukrywa = ukrywa }
end

-- Mag 1 — domowy czarodziej (szaroniebieski, żółte gwiazdki)
dodaj("mag_szpiczasty_lejek", "Helmet", "mag", "mag1", {
	c("Head", "walec", { 2.3, 0.1 }, { 0, 0.8, 0 }, "7C8691"),
	c("Head", "blok", { 1.84, 0.3, 1.64 }, { 0, 0.94, 0 }, "9AA3AE"),
	c("Head", "walec", { 1.5, 0.36 }, { 0, 1.27, 0 }, "9AA3AE"),
	c("Head", "walec", { 1.05, 0.36 }, { 0, 1.61, 0 }, "A7B0BA"),
	c("Head", "walec", { 0.62, 0.34 }, { 0, 1.94, 0 }, "9AA3AE"),
	c("Head", "walec", { 0.28, 0.6 }, { 0, 2.38, 0 }, "7C8691"),
	c("Head", "blok", { 0.34, 0.1, 0.34 }, { 1.26, 0.8, 0.25 }, "7C8691"),
	gw("Head", 0.12, 1.28, -0.75, "F2C744", 0.3),
}, { kolor = "9AA3AE", srodek = "7C8691" }, WLOSY_GORA)
dodaj("mag_szlafrok_w_gwiazdki", "Chest", "mag", "mag1", lacz(korpus("8EA6C8", true), rekawy("8EA6C8", "6F86AB"), {
	c("UpperTorso", "blok", { 1.66, 0.14, 1.32 }, { 0, 0.43, 0 }, "6F86AB"),
	c("UpperTorso", "blok", { 0.2, 0.8, 0.05 }, { -0.2, 0, -0.64 }, "6F86AB", { 0, 0, 14 }),
	c("UpperTorso", "blok", { 0.2, 0.8, 0.05 }, { 0.2, 0, -0.64 }, "6F86AB", { 0, 0, -14 }),
	gw("UpperTorso", 0.52, 0.12, -0.64, "F2C744", 0.18), gw("UpperTorso", -0.54, -0.1, -0.64, "F2C744", 0.16),
	gw("LowerTorso", 0.45, -0.3, -0.64, "F2C744", 0.18), gw("LowerTorso", -0.3, -0.42, -0.64, "F2C744", 0.14),
	c("LowerTorso", "blok", { 0.34, 0.3, 0.05 }, { -0.5, -0.12, -0.64 }, "6F86AB"),
	c("UpperTorso", "blok", { 0.22, 0.2, 0.05 }, { 0.5, -0.2, -0.64 }, "9C6B3A"),
}))
dodaj("mag_rekawice_do_zmywania", "Gloves", "mag", "mag1", lacz(rekawice("F2CF3A"), {
	c("P:LowerArm", "blok", { 0.6, 0.36, 0.6 }, { 0.01, 0, 0 }, "F2CF3A"),
	c("P:LowerArm", "blok", { 0.66, 0.08, 0.66 }, { 0.01, 0.17, 0 }, "F6F1E4"),
}))
dodaj("mag_sznur_od_szlafroka", "Belt", "mag", "mag1", {
	c("UpperTorso", "blok", { 1.66, 0.14, 1.32 }, { 0, -0.36, 0 }, "5A6FA8"),
	c("UpperTorso", "blok", { 1.68, 0.05, 1.34 }, { 0, -0.36, 0 }, "EDE3C8"),
	c("UpperTorso", "blok", { 0.26, 0.22, 0.12 }, { 0, -0.36, -0.69 }, "5A6FA8"),
	c("LowerTorso", "blok", { 0.07, 0.4, 0.07 }, { -0.14, -0.14, -0.68 }, "5A6FA8", { 0, 0, -10 }),
	c("LowerTorso", "blok", { 0.07, 0.34, 0.07 }, { 0.14, -0.11, -0.68 }, "EDE3C8", { 0, 0, 10 }),
	c("LowerTorso", "blok", { 0.16, 0.2, 0.12 }, { -0.19, -0.42, -0.69 }, "5A6FA8"),
	c("LowerTorso", "blok", { 0.16, 0.2, 0.12 }, { 0.18, -0.36, -0.69 }, "EDE3C8"),
})
dodaj("mag_kapcie_z_pomponem", "Boots", "mag", "mag1", lacz(but("5B74B8", "3F5796", nil, true), {
	c("P:Foot", "blok", { 0.44, 0.06, 0.34 }, { 0, 0.11, 0.06 }, "D9D2C0"),
	c("P:Foot", "kula", { 0.34, 0.34, 0.34 }, { 0, 0.2, -0.42 }, "F0C04A"),
}))

-- Mag 2 — piknikowy (krata niebiesko-biała, gazeta)
dodaj("mag_kapelusz_z_gazety", "Helmet", "mag", "mag2", {
	c("Head", "blok", { 2.1, 0.3, 1.7 }, { 0, 0.96, 0 }, "E6E6E0"),
	c("Head", "blok", { 2.14, 0.08, 1.74 }, { 0, 0.9, 0 }, "4A67B0"),
	c("Head", "klin", { 1.2, 0.8, 0.95 }, { -0.475, 1.51, 0 }, "F1F1EC", { 0, 90, 0 }),
	c("Head", "klin", { 1.2, 0.8, 0.95 }, { 0.475, 1.51, 0 }, "F1F1EC", { 0, -90, 0 }),
	c("Head", "blok", { 0.6, 0.04, 0.03 }, { -0.5, 1.0, -0.86 }, "8A8A86"),
	c("Head", "blok", { 0.5, 0.04, 0.03 }, { 0.45, 0.93, -0.86 }, "8A8A86"),
	c("Head", "blok", { 0.4, 0.04, 0.03 }, { -0.2, 1.3, -0.61 }, "8A8A86"),
	c("Head", "blok", { 0.3, 0.04, 0.03 }, { 0.25, 1.45, -0.61 }, "8A8A86"),
}, { kolor = "E6E6E0", srodek = "C9C9C4" }, WLOSY_GORA)
dodaj("mag_peleryna_z_obrusa", "Chest", "mag", "mag2", lacz(korpus("5D83C9", false, "EDE3C8"), narzutka("5D83C9"), {
	c("UpperTorso", "blok", { 1.7, 0.16, 1.36 }, { 0, 0.43, 0 }, "F4F4F0"),
	c("UpperTorso", "blok", { 0.16, 0.98, 1.28 }, { -0.42, 0, 0 }, "F4F4F0"),
	c("UpperTorso", "blok", { 0.16, 0.98, 1.28 }, { 0.42, 0, 0 }, "F4F4F0"),
	c("UpperTorso", "blok", { 1.62, 0.14, 1.28 }, { 0, 0.05, 0 }, "F4F4F0"),
	c("LowerTorso", "blok", { 0.16, 0.34, 1.3 }, { -0.42, -0.17, 0.02 }, "F4F4F0"),
	c("LowerTorso", "blok", { 0.16, 0.34, 1.3 }, { 0.42, -0.17, 0.02 }, "F4F4F0"),
	c("P:UpperArm", "blok", { 0.76, 0.12, 0.8 }, { 0.02, 0.02, 0 }, "F4F4F0"),
	c("UpperTorso", "blok", { 0.3, 0.1, 0.06 }, { 0, 0.34, -0.66 }, "E0B83C"),
	c("UpperTorso", "blok", { 0.06, 0.34, 0.05 }, { -0.08, 0.14, -0.66 }, "E0B83C", { 0, 0, -8 }),
	c("UpperTorso", "blok", { 0.06, 0.34, 0.05 }, { 0.08, 0.14, -0.66 }, "E0B83C", { 0, 0, 8 }),
}))
dodaj("mag_mitenki_w_gwiazdki", "Gloves", "mag", "mag2", lacz(rekawice("EDE3C8", "D8CBA6", true), {
	c("P:Hand", "blok", { 0.05, 0.14, 0.14 }, { 0.28, -0.01, 0 }, "4A67B0", { 45, 0, 0 }),
}))
dodaj("mag_szarfa_w_gwiazdki", "Belt", "mag", "mag2", {
	c("UpperTorso", "blok", { 1.68, 0.22, 1.34 }, { 0, -0.36, 0 }, "EDE3C8"),
	gw("UpperTorso", -0.45, -0.36, -0.68, "4A67B0", 0.13), gw("UpperTorso", 0.5, -0.36, -0.68, "4A67B0", 0.13),
	c("UpperTorso", "blok", { 0.28, 0.26, 0.12 }, { -0.25, -0.36, -0.7 }, "D8CBA6"),
	c("LowerTorso", "blok", { 0.24, 0.5, 0.06 }, { -0.38, -0.16, -0.69 }, "EDE3C8", { 0, 0, 10 }),
	c("LowerTorso", "blok", { 0.24, 0.42, 0.06 }, { -0.12, -0.12, -0.7 }, "EDE3C8", { 0, 0, -8 }),
	c("LowerTorso", "blok", { 0.26, 0.08, 0.07 }, { -0.42, -0.43, -0.69 }, "D8CBA6", { 0, 0, 10 }),
	c("LowerTorso", "blok", { 0.26, 0.08, 0.07 }, { -0.09, -0.35, -0.7 }, "D8CBA6", { 0, 0, -8 }),
	gw("LowerTorso", -0.38, -0.18, -0.73, "4A67B0", 0.11),
})
dodaj("mag_sandaly_pielgrzyma", "Boots", "mag", "mag2", {
	c("P:Foot", "blok", { 0.62, 0.08, 0.98 }, { 0, -0.1, -0.16 }, "C99A55"),
	c("P:Foot", "blok", { 0.64, 0.24, 0.1 }, { 0, 0.02, -0.4 }, "3F5FA8"),
	c("P:Foot", "blok", { 0.64, 0.24, 0.1 }, { 0, 0.02, -0.02 }, "3F5FA8"),
	c("P:Foot", "blok", { 0.1, 0.06, 0.5 }, { 0, 0.13, -0.2 }, "3F5FA8"),
	c("P:LowerLeg", "blok", { 0.5, 0.08, 0.5 }, { 0, -0.08, 0 }, "3F5FA8"),
})

-- Mag 3 — nocny mędrzec (fiolet, złoto)
dodaj("mag_szlafmyca_medrca", "Helmet", "mag", "mag3", {
	c("Head", "blok", { 1.9, 0.3, 1.7 }, { 0, 0.9, 0 }, "B79AE6"),
	c("Head", "blok", { 1.7, 0.5, 1.5 }, { 0, 1.26, 0 }, "8A55C8"),
	c("Head", "blok", { 1.1, 0.46, 1.1 }, { 0.42, 1.56, 0.05 }, "8A55C8", { 0, 0, -28 }),
	c("Head", "blok", { 0.7, 0.4, 0.7 }, { 0.98, 1.5, 0.08 }, "8A55C8", { 0, 0, -62 }),
	c("Head", "blok", { 0.42, 0.44, 0.42 }, { 1.3, 1.16, 0.1 }, "8A55C8", { 0, 0, -84 }),
	c("Head", "kula", { 0.42, 0.42, 0.42 }, { 1.36, 0.8, 0.1 }, "D9C8F5"),
	c("Head", "blok", { 0.24, 0.24, 0.05 }, { -0.4, 1.28, -0.76 }, "E8DFFA", { 0, 0, 45 }),
	c("Head", "blok", { 0.18, 0.18, 0.05 }, { 0.2, 1.36, -0.76 }, "E8DFFA", { 0, 0, 45 }),
}, { kolor = "8A55C8", srodek = "6B3FA3" }, WLOSY_GORA)
dodaj("mag_szata_z_zaslony", "Chest", "mag", "mag3", lacz(korpus("5B2E8C", true, "D9A441"), rekawy("5B2E8C", "D9A441"), {
	c("UpperTorso", "blok", { 1.74, 0.24, 1.42 }, { 0, 0.42, 0.04 }, "6B3AA0"),
	c("UpperTorso", "blok", { 0.14, 0.8, 0.05 }, { 0, -0.05, -0.64 }, "D9A441"),
	c("LowerTorso", "blok", { 0.14, 0.62, 0.05 }, { 0, -0.33, -0.64 }, "D9A441"),
	c("UpperTorso", "blok", { 0.06, 0.4, 0.05 }, { -0.22, 0.12, -0.66 }, "D9A441", { 0, 0, -10 }),
	c("UpperTorso", "blok", { 0.06, 0.4, 0.05 }, { 0.22, 0.12, -0.66 }, "D9A441", { 0, 0, 10 }),
	c("UpperTorso", "blok", { 0.14, 0.2, 0.1 }, { -0.26, -0.14, -0.67 }, "E8B84A"),
	c("UpperTorso", "blok", { 0.14, 0.2, 0.1 }, { 0.26, -0.14, -0.67 }, "E8B84A"),
}))
dodaj("mag_rekawiczki_kuglarza", "Gloves", "mag", "mag3", lacz(rekawice("8A55C8", "EDE3C8"), {
	c("P:Hand", "blok", { 0.05, 0.22, 0.22 }, { 0.28, -0.1, 0 }, "EDE3C8", { 45, 0, 0 }),
	c("P:Hand", "kula", { 0.13, 0.13, 0.13 }, { 0.3, 0.02, 0.2 }, "C8CEDA"),
	c("P:Hand", "kula", { 0.13, 0.13, 0.13 }, { 0.3, 0.02, -0.2 }, "C8CEDA"),
}))
dodaj("mag_pas_z_fiolkami", "Belt", "mag", "mag3", lacz(pas("8A5A34"), {
	c("LowerTorso", "kula", { 0.24, 0.26, 0.2 }, { -0.5, -0.12, -0.7 }, "9B4FE0"),
	c("LowerTorso", "kula", { 0.28, 0.3, 0.22 }, { -0.17, -0.16, -0.71 }, "B25FF0"),
	c("LowerTorso", "kula", { 0.28, 0.3, 0.22 }, { 0.17, -0.16, -0.71 }, "9B4FE0"),
	c("LowerTorso", "kula", { 0.24, 0.26, 0.2 }, { 0.5, -0.12, -0.7 }, "B25FF0"),
	c("LowerTorso", "blok", { 0.1, 0.12, 0.1 }, { -0.5, 0.04, -0.7 }, "C9A77A"),
	c("LowerTorso", "blok", { 0.1, 0.12, 0.1 }, { -0.17, 0.03, -0.71 }, "C9A77A"),
	c("LowerTorso", "blok", { 0.1, 0.12, 0.1 }, { 0.17, 0.03, -0.71 }, "C9A77A"),
	c("LowerTorso", "blok", { 0.1, 0.12, 0.1 }, { 0.5, 0.04, -0.7 }, "C9A77A"),
}))
dodaj("mag_pantofle_z_zawijasem", "Boots", "mag", "mag3", lacz(but("7B4BC0", "5B2E8C"), {
	c("P:Foot", "blok", { 0.32, 0.2, 0.3 }, { 0, 0.13, -0.7 }, "7B4BC0", { 35, 0, 0 }),
	c("P:Foot", "blok", { 0.22, 0.18, 0.2 }, { 0, 0.32, -0.8 }, "7B4BC0", { 80, 0, 0 }),
	c("P:Foot", "kula", { 0.18, 0.18, 0.18 }, { 0, 0.42, -0.7 }, "C8CEDA"),
}))

-- Mag 4 — alchemik (brąz, bursztyn)
dodaj("mag_turban_z_recznika", "Helmet", "mag", "mag4", {
	c("Head", "blok", { 1.94, 0.46, 1.74 }, { 0, 0.98, 0 }, "F2E6C8"),
	c("Head", "blok", { 1.98, 0.1, 1.78 }, { 0, 0.9, 0 }, "E08A3C"),
	c("Head", "kula", { 1.86, 0.96, 1.66 }, { 0, 1.4, 0 }, "F2E6C8"),
	c("Head", "walec", { 1.74, 0.1 }, { 0, 1.42, 0 }, "E08A3C", { 0, 0, 18 }),
	c("Head", "walec", { 1.3, 0.1 }, { 0, 1.66, 0 }, "E08A3C", { 0, 0, -14 }),
	gw("Head", 0, 1.08, -0.89, "E0A93C", 0.36),
	c("Head", "blok", { 0.2, 0.2, 0.1 }, { 0, 1.08, -0.9 }, "E8641C", { 0, 0, 45 }),
}, { kolor = "F2E6C8", srodek = "E08A3C" }, WLOSY_GORA)
dodaj("mag_kamizelka_alchemika", "Chest", "mag", "mag4", lacz(korpus("7A4A26", false, "5A3418"), {
	c("UpperTorso", "blok", { 0.5, 0.5, 0.05 }, { 0, 0.2, -0.64 }, "5A3418"),
	c("UpperTorso", "blok", { 0.4, 0.3, 0.07 }, { -0.5, -0.12, -0.65 }, "5A3418"),
	c("UpperTorso", "blok", { 0.4, 0.3, 0.07 }, { 0.5, -0.12, -0.65 }, "5A3418"),
	c("UpperTorso", "blok", { 0.09, 0.18, 0.08 }, { -0.6, 0.08, -0.66 }, "5FC8E0"),
	c("UpperTorso", "blok", { 0.09, 0.18, 0.08 }, { -0.45, 0.08, -0.66 }, "E05FB0"),
	c("UpperTorso", "blok", { 0.09, 0.18, 0.08 }, { 0.45, 0.08, -0.66 }, "8FE05F"),
	c("UpperTorso", "blok", { 0.09, 0.18, 0.08 }, { 0.6, 0.08, -0.66 }, "B25FF0"),
	c("UpperTorso", "blok", { 0.1, 0.1, 0.06 }, { 0.16, 0.32, -0.67 }, "E0A93C"),
	c("UpperTorso", "blok", { 0.1, 0.1, 0.06 }, { 0.16, 0.1, -0.67 }, "E0A93C"),
	c("UpperTorso", "blok", { 0.2, 0.16, 0.05 }, { -0.3, 0.3, -0.64 }, "E8891C"),
}))
dodaj("mag_rekawice_alchemika", "Gloves", "mag", "mag4", lacz(rekawice("4E3020"), karwasz("5E3A1F"), {
	c("P:LowerArm", "blok", { 0.62, 0.08, 0.62 }, { 0.01, 0.12, 0 }, "3A2416"),
	c("P:LowerArm", "blok", { 0.06, 0.08, 0.08 }, { 0.31, -0.02, 0.14 }, "C9A24A"),
	c("P:LowerArm", "blok", { 0.06, 0.08, 0.08 }, { 0.31, -0.02, -0.14 }, "C9A24A"),
	c("P:Hand", "blok", { 0.54, 0.1, 0.54 }, { 0, -0.26, 0 }, "E8641C"),
}))
dodaj("mag_pas_alchemika", "Belt", "mag", "mag4", lacz(pas("2B2B30", "E0A93C"), wisi(-0.5, "E0A93C", { 0.2, 0.22, 0.16 }, "E0A93C"),
	wisi(-0.22, "B25FF0", { 0.2, 0.24, 0.16 }, "E0A93C"), wisi(0.5, "F2E6C8", { 0.14, 0.28, 0.14 }, "E0A93C"), {
		c("LowerTorso", "blok", { 0.06, 0.1, 0.06 }, { 0.5, -0.1, -0.69 }, "F2A03C"),
	}))
dodaj("mag_filcowe_buty", "Boots", "mag", "mag4", lacz(but("B9B4A6", "8C8778", "B9B4A6"), {
	c("P:LowerLeg", "blok", { 0.63, 0.14, 0.63 }, { 0, 0.13, 0 }, "7A4A26"),
	c("P:Foot", "blok", { 0.63, 0.1, 0.24 }, { 0, 0.16, -0.02 }, "7A4A26"),
	c("P:Foot", "blok", { 0.14, 0.12, 0.06 }, { 0.2, 0.16, -0.16 }, "C9A24A"),
	c("P:LowerLeg", "blok", { 0.16, 0.2, 0.06 }, { 0.1, 0.02, -0.29 }, "F2E6C8"),
}))

-- Zwiadowca 1 — włóczęga (worek, kora)
dodaj("zwiad_kaptur_z_worka", "Helmet", "zwiadowca", "zwiad1", lacz(kapturBryly("C9A46B", "9C7A45"), {
	c("Head", "blok", { 0.5, 0.4, 0.04 }, { -0.55, 0.3, 0.99 }, "9C7A45"),
	c("P:Head", "blok", { 0.04, 0.4, 0.5 }, { 1.03, 0.5, 0.3 }, "B08C55"),
	c("UpperTorso", "blok", { 0.05, 0.4, 0.05 }, { -0.12, 0.2, -0.92 }, "E6D5A8", { 0, 0, -10 }),
	c("UpperTorso", "blok", { 0.05, 0.4, 0.05 }, { 0.12, 0.2, -0.92 }, "E6D5A8", { 0, 0, 10 }),
}), { kolor = "C9A46B", srodek = "9C7A45" }, WLOSY)
dodaj("zwiad_kurtka_z_kory", "Chest", "zwiadowca", "zwiad1", lacz(korpus("8A5A34", false), {
	c("UpperTorso", "blok", { 0.06, 0.98, 0.04 }, { -0.4, 0, -0.64 }, "5E3A1F"),
	c("UpperTorso", "blok", { 0.06, 0.98, 0.04 }, { 0, 0, -0.64 }, "5E3A1F"),
	c("UpperTorso", "blok", { 0.06, 0.98, 0.04 }, { 0.4, 0, -0.64 }, "5E3A1F"),
	c("UpperTorso", "blok", { 1.66, 0.1, 1.32 }, { 0, -0.2, 0 }, "D6BC84"),
	c("UpperTorso", "blok", { 0.3, 0.06, 0.06 }, { 0, 0.22, -0.66 }, "D6BC84", { 0, 0, 30 }),
	c("UpperTorso", "blok", { 0.3, 0.06, 0.06 }, { 0, 0.22, -0.66 }, "D6BC84", { 0, 0, -30 }),
	c("P:UpperArm", "blok", { 0.5, 0.14, 0.7 }, { 0.02, 0.24, 0 }, "6E4526", { 0, 0, -12 }),
	c("LowerTorso", "blok", { 0.06, 0.34, 0.04 }, { -0.4, -0.17, -0.63 }, "5E3A1F"),
	c("LowerTorso", "blok", { 0.06, 0.34, 0.04 }, { 0.4, -0.17, -0.63 }, "5E3A1F"),
}))
dodaj("zwiad_rekawiczki_bez_palcow", "Gloves", "zwiadowca", "zwiad1", lacz(rekawice("7A4A2B", "5E3A1F", true), {
	c("P:Hand", "blok", { 0.05, 0.05, 0.3 }, { 0.28, -0.04, 0 }, "D8483A"),
}))
dodaj("zwiad_pasek_z_pnacza", "Belt", "zwiadowca", "zwiad1", {
	c("UpperTorso", "blok", { 1.66, 0.14, 1.32 }, { 0, -0.36, 0 }, "5FA83C"),
	c("UpperTorso", "blok", { 1.68, 0.05, 1.34 }, { 0, -0.36, 0 }, "3F7F2C"),
	c("UpperTorso", "blok", { 0.22, 0.2, 0.1 }, { 0.2, -0.36, -0.69 }, "3F7F2C"),
	c("LowerTorso", "blok", { 0.26, 0.3, 0.05 }, { 0.3, -0.1, -0.68 }, "7CC84E", { 0, 0, 35 }),
	c("LowerTorso", "blok", { 0.06, 0.24, 0.05 }, { 0.14, -0.08, -0.68 }, "3F7F2C", { 0, 0, -8 }),
})
dodaj("zwiad_trampki_wiewiorki", "Boots", "zwiadowca", "zwiad1", lacz(but("8A7A4A", "F2EEE2", "8A7A4A"), {
	c("P:Foot", "blok", { 0.62, 0.22, 0.28 }, { 0, 0.0, -0.52 }, "F2EEE2"),
	c("P:Foot", "blok", { 0.3, 0.04, 0.05 }, { 0, 0.18, -0.3 }, "D8483A"),
	c("P:Foot", "blok", { 0.3, 0.04, 0.05 }, { 0, 0.18, -0.16 }, "D8483A"),
	c("P:LowerLeg", "blok", { 0.3, 0.04, 0.05 }, { 0, -0.06, -0.29 }, "D8483A"),
	c("P:LowerLeg", "blok", { 0.3, 0.04, 0.05 }, { 0, 0.08, -0.29 }, "D8483A"),
	c("P:LowerLeg", "walec", { 0.2, 0.05 }, { 0.29, 0.02, 0 }, "F2EEE2", { 0, 0, 90 }),
}))

-- Zwiadowca 2 — grzybiarz (oliwka, khaki)
dodaj("zwiad_czapka_grzybiarza", "Helmet", "zwiadowca", "zwiad2", {
	c("Head", "walec", { 2.9, 0.12 }, { 0, 0.66, 0 }, "7C8A3C"),
	c("Head", "blok", { 1.84, 0.5, 1.64 }, { 0, 0.98, 0 }, "7C8A3C"),
	c("Head", "blok", { 1.88, 0.12, 1.68 }, { 0, 0.8, 0 }, "5E6B2A"),
	c("Head", "walec", { 0.1, 0.2 }, { 0.55, 0.98, -0.86 }, "F2EEE2"),
	c("Head", "kula", { 0.26, 0.2, 0.26 }, { 0.55, 1.12, -0.86 }, "D8483A"),
}, { kolor = "7C8A3C", srodek = "5E6B2A" }, WLOSY_GORA)
dodaj("zwiad_kamizelka_z_kieszeniami", "Chest", "zwiadowca", "zwiad2", lacz(korpus("A8A070", false, "8C8456"), {
	c("UpperTorso", "blok", { 0.06, 0.98, 0.04 }, { 0, 0, -0.64 }, "6E6840"),
	c("UpperTorso", "blok", { 0.44, 0.32, 0.07 }, { -0.44, 0.2, -0.65 }, "8C8456"),
	c("UpperTorso", "blok", { 0.44, 0.32, 0.07 }, { 0.44, 0.2, -0.65 }, "8C8456"),
	c("UpperTorso", "blok", { 0.46, 0.34, 0.07 }, { -0.44, -0.22, -0.65 }, "8C8456"),
	c("UpperTorso", "blok", { 0.46, 0.34, 0.07 }, { 0.44, -0.22, -0.65 }, "8C8456"),
	c("UpperTorso", "blok", { 0.08, 0.08, 0.05 }, { -0.44, 0.27, -0.7 }, "C9A24A"),
	c("UpperTorso", "blok", { 0.08, 0.08, 0.05 }, { 0.44, 0.27, -0.7 }, "C9A24A"),
	c("UpperTorso", "blok", { 0.08, 0.4, 0.14 }, { 0.5, 0.48, -0.66 }, "EDE3C8", { 0, 0, -18 }),
	c("UpperTorso", "walec", { 0.08, 0.14 }, { 0.44, -0.02, -0.7 }, "F2EEE2"),
	c("UpperTorso", "kula", { 0.2, 0.14, 0.14 }, { 0.44, 0.06, -0.7 }, "E08A3C"),
	c("UpperTorso", "blok", { 0.14, 0.08, 0.06 }, { 0, 0.2, -0.67 }, "9C6B3A"),
	c("UpperTorso", "blok", { 0.14, 0.08, 0.06 }, { 0, -0.1, -0.67 }, "9C6B3A"),
}))
dodaj("zwiad_rekawice_zbieracza_jagod", "Gloves", "zwiadowca", "zwiad2", lacz(rekawice("D9A04A", "C48A36"), {
	c("P:Hand", "blok", { 0.54, 0.12, 0.54 }, { 0, -0.25, 0 }, "7B3FA0"),
}))
dodaj("zwiad_pas_zbieracza", "Belt", "zwiadowca", "zwiad2", lacz(pas("8A5A34"), {
	c("LowerTorso", "blok", { 0.3, 0.3, 0.2 }, { -0.5, -0.14, -0.71 }, "D8C9A0"),
	c("LowerTorso", "blok", { 0.38, 0.36, 0.22 }, { 0, -0.18, -0.72 }, "D8C9A0"),
	c("LowerTorso", "blok", { 0.3, 0.3, 0.2 }, { 0.5, -0.14, -0.71 }, "D8C9A0"),
	c("LowerTorso", "kula", { 0.14, 0.14, 0.14 }, { -0.07, 0.03, -0.72 }, "3F5FA8"),
	c("LowerTorso", "kula", { 0.14, 0.14, 0.14 }, { 0.07, 0.03, -0.72 }, "4A67B0"),
	c("LowerTorso", "kula", { 0.14, 0.14, 0.14 }, { 0, 0.08, -0.74 }, "3F5FA8"),
	c("LowerTorso", "blok", { 0.32, 0.05, 0.22 }, { -0.5, 0.0, -0.71 }, "9C7A45"),
	c("LowerTorso", "blok", { 0.32, 0.05, 0.22 }, { 0.5, 0.0, -0.71 }, "9C7A45"),
}))
dodaj("zwiad_lapcie_z_lyka", "Boots", "zwiadowca", "zwiad2", lacz(but("E0C98A", "C4A862", nil, true), {
	c("P:Foot", "blok", { 0.62, 0.05, 0.1 }, { 0, 0.11, -0.5 }, "C4A862"),
	c("P:Foot", "blok", { 0.62, 0.05, 0.1 }, { 0, 0.11, -0.28 }, "C4A862"),
	c("P:Foot", "blok", { 0.62, 0.05, 0.1 }, { 0, 0.11, -0.06 }, "C4A862"),
	c("P:Foot", "blok", { 0.1, 0.05, 0.9 }, { 0, 0.12, -0.16 }, "C4A862"),
	c("P:LowerLeg", "blok", { 0.5, 0.08, 0.5 }, { 0, -0.08, 0 }, "E0C98A"),
}))

-- Zwiadowca 3 — drwal (czerwona krata, liście)
dodaj("zwiad_opaska_z_lopianu", "Helmet", "zwiadowca", "zwiad3", {
	c("Head", "blok", { 1.8, 0.14, 1.6 }, { 0, 0.52, 0 }, "B99455"),
	c("Head", "blok", { 0.5, 0.62, 0.06 }, { -0.62, 0.86, -0.8 }, "5FA83C", { 0, 0, 24 }),
	c("Head", "blok", { 0.46, 0.56, 0.06 }, { -0.22, 0.9, -0.81 }, "4C9A3C", { 0, 0, -8 }),
	c("Head", "blok", { 0.4, 0.5, 0.06 }, { -0.95, 0.7, -0.6 }, "7CC84E", { 0, 40, 40 }),
	c("Head", "blok", { 0.04, 0.5, 0.07 }, { -0.62, 0.86, -0.81 }, "3F7F2C", { 0, 0, 24 }),
	c("Head", "kula", { 0.36, 0.36, 0.36 }, { 0.5, 0.56, -0.86 }, "8FB84A"),
	c("Head", "blok", { 0.44, 0.06, 0.06 }, { 0.5, 0.56, -0.86 }, "6E8F36", { 0, 0, 45 }),
	c("Head", "blok", { 0.44, 0.06, 0.06 }, { 0.5, 0.56, -0.86 }, "6E8F36", { 0, 0, -45 }),
})
dodaj("zwiad_kubrak_drwala", "Chest", "zwiadowca", "zwiad3", lacz(korpus("C0392B", false, "7A1F1A"), {
	c("UpperTorso", "blok", { 0.12, 0.98, 1.28 }, { -0.4, 0, 0 }, "7A1F1A"),
	c("UpperTorso", "blok", { 0.12, 0.98, 1.28 }, { 0.4, 0, 0 }, "7A1F1A"),
	c("UpperTorso", "blok", { 1.62, 0.1, 1.28 }, { 0, 0.22, 0 }, "7A1F1A"),
	c("UpperTorso", "blok", { 1.62, 0.1, 1.28 }, { 0, -0.14, 0 }, "7A1F1A"),
	c("UpperTorso", "blok", { 1.66, 0.14, 1.32 }, { 0, 0.44, 0 }, "9C2A20"),
	c("UpperTorso", "blok", { 0.5, 0.4, 0.07 }, { 0.48, 0.28, -0.65 }, "8A5A34"),
	c("UpperTorso", "blok", { 0.22, 0.07, 0.07 }, { 0.05, 0.2, -0.67 }, "D6BC84"),
	c("UpperTorso", "blok", { 0.22, 0.07, 0.07 }, { 0.05, -0.1, -0.67 }, "D6BC84"),
	c("LowerTorso", "blok", { 0.12, 0.34, 1.3 }, { -0.4, -0.17, 0.02 }, "7A1F1A"),
	c("LowerTorso", "blok", { 0.12, 0.34, 1.3 }, { 0.4, -0.17, 0.02 }, "7A1F1A"),
}))
dodaj("zwiad_opaski_lucznika", "Gloves", "zwiadowca", "zwiad3", lacz(rekawice("8A5A34", nil, true), karwasz("9C6B3A"), {
	c("P:LowerArm", "blok", { 0.05, 0.05, 0.3 }, { 0.3, 0.1, 0 }, "EDE3C8", { 20, 0, 0 }),
	c("P:LowerArm", "blok", { 0.05, 0.05, 0.3 }, { 0.3, 0.0, 0 }, "EDE3C8", { -20, 0, 0 }),
	c("P:LowerArm", "blok", { 0.05, 0.05, 0.3 }, { 0.3, -0.1, 0 }, "EDE3C8", { 20, 0, 0 }),
	c("P:LowerArm", "blok", { 0.2, 0.2, 0.05 }, { 0.01, 0, -0.3 }, "7CC84E", { 0, 0, 45 }),
}))
dodaj("zwiad_pas_z_szyszkami", "Belt", "zwiadowca", "zwiad3", lacz(pas("8A5A34", "E0A93C"), wisi(-0.52, "6E4526", { 0.2, 0.26, 0.18 }, "D6BC84"),
	wisi(-0.3, "7A4E2C", { 0.2, 0.3, 0.18 }, "D6BC84"), wisi(0.5, "6E4526", { 0.2, 0.26, 0.18 }, "D6BC84")))
dodaj("zwiad_mokasyny_z_lisci", "Boots", "zwiadowca", "zwiad3", lacz(but("5FA83C", "8A5A34", nil, true), {
	c("P:Foot", "blok", { 0.4, 0.06, 0.6 }, { 0.05, 0.12, -0.22 }, "E07B2A", { 0, 20, 0 }),
	c("P:Foot", "blok", { 0.05, 0.07, 0.6 }, { 0.05, 0.13, -0.22 }, "F2C744", { 0, 20, 0 }),
	c("P:Foot", "blok", { 0.3, 0.2, 0.06 }, { 0.12, 0.2, 0.3 }, "7CC84E", { -20, 0, 20 }),
	c("P:LowerLeg", "blok", { 0.5, 0.07, 0.5 }, { 0, -0.09, 0 }, "D6BC84"),
}))

-- Zwiadowca 4 — kłusownik (ciemna zieleń, mech)
dodaj("zwiad_kaptur_klusownika", "Helmet", "zwiadowca", "zwiad4", lacz(kapturBryly("2F5E3A", "B5722E"), {
	c("UpperTorso", "blok", { 0.26, 0.3, 0.14 }, { 0, 0.36, -0.94 }, "7A4E2C"),
	c("UpperTorso", "blok", { 0.3, 0.06, 0.16 }, { 0, 0.42, -0.94 }, "5E3A1F"),
	c("UpperTorso", "blok", { 0.3, 0.06, 0.16 }, { 0, 0.3, -0.94 }, "5E3A1F"),
	c("Head", "blok", { 0.1, 0.95, 0.32 }, { 1.08, 0.85, 0.1 }, "6F7682", { -18, 0, -20 }),
	c("Head", "blok", { 0.05, 1.0, 0.07 }, { 1.14, 0.85, 0.1 }, "D9DDE4", { -18, 0, -20 }),
}), { kolor = "2F5E3A", srodek = "B5722E" }, WLOSY)
dodaj("zwiad_plaszcz_z_mchu", "Chest", "zwiadowca", "zwiad4", lacz(korpus("6B7A3A", true, "4E5A2A"), narzutka("6B7A3A"), {
	c("UpperTorso", "blok", { 1.76, 0.26, 1.44 }, { 0, 0.4, 0.02 }, "5A682E"),
	c("UpperTorso", "blok", { 0.4, 1.0, 0.05 }, { 0, 0, -0.64 }, "4A3526"),
	c("LowerTorso", "blok", { 0.4, 0.62, 0.05 }, { 0, -0.33, -0.64 }, "4A3526"),
	c("UpperTorso", "blok", { 0.5, 0.3, 0.07 }, { -0.5, 0.16, -0.65 }, "8DB04A"),
	c("UpperTorso", "blok", { 0.36, 0.24, 0.07 }, { 0.52, -0.2, -0.65 }, "8DB04A"),
	c("LowerTorso", "blok", { 0.4, 0.26, 0.07 }, { -0.5, -0.36, -0.65 }, "8DB04A"),
	c("LowerTorso", "blok", { 0.3, 0.2, 0.07 }, { 0.54, -0.14, -0.65 }, "A9C860"),
	c("P:UpperArm", "blok", { 0.5, 0.1, 0.5 }, { 0.06, 0.31, 0 }, "8DB04A"),
	c("UpperTorso", "kula", { 0.14, 0.1, 0.14 }, { -0.66, 0.56, -0.5 }, "E08A3C"),
	c("UpperTorso", "kula", { 0.12, 0.09, 0.12 }, { 0.7, 0.56, -0.3 }, "E08A3C"),
	c("UpperTorso", "blok", { 0.2, 0.24, 0.12 }, { 0, 0.36, -0.68 }, "7A4E2C"),
	c("LowerTorso", "blok", { 0.2, 0.2, 0.05 }, { 0.42, -0.46, -0.65 }, "9C6B3A"),
}))
dodaj("zwiad_rekawice_z_pajeczyny", "Gloves", "zwiadowca", "zwiad4", lacz(rekawice("EEF1F6", "D3D9E3"), {
	c("P:Hand", "blok", { 0.6, 0.03, 0.6 }, { 0, 0.14, 0 }, "9AA3B5"),
	c("P:Hand", "blok", { 0.6, 0.03, 0.6 }, { 0, 0.07, 0 }, "9AA3B5"),
	c("P:Hand", "kula", { 0.1, 0.08, 0.1 }, { 0.3, 0.0, 0.1 }, "2B2B30"),
}))
dodaj("zwiad_pas_klusownika", "Belt", "zwiadowca", "zwiad4", lacz(pas("2B2B30"), {
	c("UpperTorso", "blok", { 0.26, 0.32, 0.12 }, { 0, -0.36, -0.7 }, "7A4E2C"),
	c("UpperTorso", "blok", { 0.3, 0.06, 0.14 }, { 0, -0.3, -0.7 }, "5E3A1F"),
	c("UpperTorso", "blok", { 0.3, 0.06, 0.14 }, { 0, -0.42, -0.7 }, "5E3A1F"),
	c("LowerTorso", "walec", { 0.4, 0.08 }, { -0.5, -0.24, -0.7 }, "D6BC84", { 90, 0, 0 }),
	c("LowerTorso", "walec", { 0.22, 0.1 }, { -0.5, -0.24, -0.7 }, "2B2B30", { 90, 0, 0 }),
	c("LowerTorso", "blok", { 0.34, 0.3, 0.2 }, { 0.52, -0.16, -0.7 }, "3A3A40"),
	c("LowerTorso", "blok", { 0.36, 0.1, 0.22 }, { 0.52, -0.05, -0.7 }, "2B2B30"),
}))
dodaj("zwiad_buty_klusownika", "Boots", "zwiadowca", "zwiad4", lacz(but("4A3526", "2E2018", "4A3526"), {
	c("P:UpperLeg", "blok", { 0.6, 0.2, 0.6 }, { 0, -0.08, 0 }, "4A3526"),
	c("P:UpperLeg", "blok", { 0.64, 0.07, 0.64 }, { 0, 0.02, 0 }, "2E2018"),
	c("P:LowerLeg", "blok", { 0.3, 0.04, 0.05 }, { 0, -0.08, -0.29 }, "D6BC84"),
	c("P:LowerLeg", "blok", { 0.3, 0.04, 0.05 }, { 0, 0.06, -0.29 }, "D6BC84"),
	c("P:Foot", "blok", { 0.3, 0.04, 0.05 }, { 0, 0.18, -0.3 }, "D6BC84"),
	c("P:Foot", "blok", { 0.2, 0.08, 0.2 }, { 0.24, -0.06, 0.2 }, "8DB04A"),
	c("P:Foot", "blok", { 0.16, 0.07, 0.2 }, { -0.24, -0.06, -0.5 }, "8DB04A"),
}))

S.zestawy = {
	mag1 = { "mag_szpiczasty_lejek", "mag_szlafrok_w_gwiazdki", "mag_rekawice_do_zmywania", "mag_sznur_od_szlafroka", "mag_kapcie_z_pomponem" },
	mag2 = { "mag_kapelusz_z_gazety", "mag_peleryna_z_obrusa", "mag_mitenki_w_gwiazdki", "mag_szarfa_w_gwiazdki", "mag_sandaly_pielgrzyma" },
	mag3 = { "mag_szlafmyca_medrca", "mag_szata_z_zaslony", "mag_rekawiczki_kuglarza", "mag_pas_z_fiolkami", "mag_pantofle_z_zawijasem" },
	mag4 = { "mag_turban_z_recznika", "mag_kamizelka_alchemika", "mag_rekawice_alchemika", "mag_pas_alchemika", "mag_filcowe_buty" },
	zwiad1 = { "zwiad_kaptur_z_worka", "zwiad_kurtka_z_kory", "zwiad_rekawiczki_bez_palcow", "zwiad_pasek_z_pnacza", "zwiad_trampki_wiewiorki" },
	zwiad2 = { "zwiad_czapka_grzybiarza", "zwiad_kamizelka_z_kieszeniami", "zwiad_rekawice_zbieracza_jagod", "zwiad_pas_zbieracza", "zwiad_lapcie_z_lyka" },
	zwiad3 = { "zwiad_opaska_z_lopianu", "zwiad_kubrak_drwala", "zwiad_opaski_lucznika", "zwiad_pas_z_szyszkami", "zwiad_mokasyny_z_lisci" },
	zwiad4 = { "zwiad_kaptur_klusownika", "zwiad_plaszcz_z_mchu", "zwiad_rekawice_z_pajeczyny", "zwiad_pas_klusownika", "zwiad_buty_klusownika" },
	uczen = { "uczen_kapelusz", "uczen_szata", "uczen_rekawiczki", "uczen_szarfa", "uczen_trzewiki" },
	tropiciel = { "tropiciel_kaptur", "tropiciel_kaftan", "tropiciel_karwasze", "tropiciel_pas", "tropiciel_buty" },
}
-- nazwy zestawów w grze (EN, propozycja)
S.nazwyZestawow = {
	mag1 = "Homebody Wizard",
	mag2 = "Picnic Mage",
	mag3 = "Night Sage",
	mag4 = "Alchemist",
	zwiad1 = "Vagabond",
	zwiad2 = "Mushroom Picker",
	zwiad3 = "Lumberjack",
	zwiad4 = "Poacher",
	uczen = "Apprentice",
	tropiciel = "Tracker",
}
S.klasaGry = { mag = "Mage", zwiadowca = "Scout", wojownik = "Warrior" }
S.kolejnoscZestawow = { "mag1", "mag2", "mag3", "mag4", "uczen", "zwiad1", "zwiad2", "zwiad3", "zwiad4", "tropiciel" }
S.wyjatkowe = { uczen = true, tropiciel = true } -- zestawy wyjątkowe (poza pulą Lasu)

-- WYGENEROWANE z swiat/postacie/ikony_zestawow.json (tools: scratch 29.11): nazwa w grze (EN — dla Lasu propozycja
-- agenta, pytanie 120), nazwa z sejfu (PL), ikona 2D wycięta z arkusza Higgsfield (wgrana przez Karola 28–29.11,
-- moderacja Approved) i klucz ikony w rejestrze. Paweł 29.11: ikony w oknach mają być 2D z referencji, nie rendery 3D.
local OPISY = {
	mag_szpiczasty_lejek = { "Pointy Funnel", "Szpiczasty Lejek", "rbxassetid://125003704909187", "Zestaw_Mag1_Helm" },
	mag_szlafrok_w_gwiazdki = { "Starry Bathrobe", "Szlafrok w Gwiazdki", "rbxassetid://104149953303796", "Zestaw_Mag1_Klata" },
	mag_rekawice_do_zmywania = { "Dish Gloves", "Rękawice do Zmywania", "rbxassetid://114480681049219", "Zestaw_Mag1_Rekawice" },
	mag_sznur_od_szlafroka = { "Bathrobe Cord", "Sznur od Szlafroka", "rbxassetid://78941108705922", "Zestaw_Mag1_Pas" },
	mag_kapcie_z_pomponem = { "Pom-Pom Slippers", "Kapcie z Pomponem", "rbxassetid://129150219589015", "Zestaw_Mag1_Buty" },
	mag_kapelusz_z_gazety = { "Newspaper Hat", "Kapelusz z Gazety", "rbxassetid://129405089441086", "Zestaw_Mag2_Helm" },
	mag_peleryna_z_obrusa = { "Tablecloth Cape", "Peleryna z Obrusa", "rbxassetid://133138002626959", "Zestaw_Mag2_Klata" },
	mag_mitenki_w_gwiazdki = { "Starry Mittens", "Mitenki w Gwiazdki", "rbxassetid://78943014467997", "Zestaw_Mag2_Rekawice" },
	mag_szarfa_w_gwiazdki = { "Starry Scarf", "Szarfa w Gwiazdki", "rbxassetid://127779041779483", "Zestaw_Mag2_Pas" },
	mag_sandaly_pielgrzyma = { "Pilgrim Sandals", "Sandały Pielgrzyma", "rbxassetid://126354225583221", "Zestaw_Mag2_Buty" },
	mag_szlafmyca_medrca = { "Sage's Nightcap", "Szlafmyca Mędrca", "rbxassetid://102652518917669", "Zestaw_Mag3_Helm" },
	mag_szata_z_zaslony = { "Curtain Robe", "Szata z Zasłony", "rbxassetid://104095275220528", "Zestaw_Mag3_Klata" },
	mag_rekawiczki_kuglarza = { "Juggler Gloves", "Rękawiczki Kuglarza", "rbxassetid://124470476283721", "Zestaw_Mag3_Rekawice" },
	mag_pas_z_fiolkami = { "Vial Belt", "Pas z Fiolkami", "rbxassetid://119219898438751", "Zestaw_Mag3_Pas" },
	mag_pantofle_z_zawijasem = { "Curly Slippers", "Pantofle z Zawijasem", "rbxassetid://117207764234495", "Zestaw_Mag3_Buty" },
	mag_turban_z_recznika = { "Towel Turban", "Turban z Ręcznika", "rbxassetid://123670045689634", "Zestaw_Mag4_Helm" },
	mag_kamizelka_alchemika = { "Alchemist Vest", "Kamizelka Alchemika", "rbxassetid://77479542618705", "Zestaw_Mag4_Klata" },
	mag_rekawice_alchemika = { "Alchemist Gloves", "Rękawice Alchemika", "rbxassetid://128746503555394", "Zestaw_Mag4_Rekawice" },
	mag_pas_alchemika = { "Alchemist Belt", "Pas Alchemika", "rbxassetid://117507326730474", "Zestaw_Mag4_Pas" },
	mag_filcowe_buty = { "Felt Boots", "Filcowe Buty", "rbxassetid://129947272813512", "Zestaw_Mag4_Buty" },
	zwiad_kaptur_z_worka = { "Potato Sack Hood", "Kaptur z Worka po Ziemniakach", "rbxassetid://117956784943812", "Zestaw_Zwiadowca1_Helm" },
	zwiad_kurtka_z_kory = { "Bark Jacket", "Kurtka z Kory", "rbxassetid://106027991326372", "Zestaw_Zwiadowca1_Klata" },
	zwiad_rekawiczki_bez_palcow = { "Fingerless Gloves", "Rękawiczki bez Palców", "rbxassetid://120742399007443", "Zestaw_Zwiadowca1_Rekawice" },
	zwiad_pasek_z_pnacza = { "Vine Belt", "Pasek z Pnącza", "rbxassetid://90066664659030", "Zestaw_Zwiadowca1_Pas" },
	zwiad_trampki_wiewiorki = { "Squirrel Sneakers", "Trampki Wiewiórki", "rbxassetid://93811294216306", "Zestaw_Zwiadowca1_Buty" },
	zwiad_czapka_grzybiarza = { "Mushroom Picker Hat", "Czapka Grzybiarza", "rbxassetid://109275688056238", "Zestaw_Zwiadowca2_Helm" },
	zwiad_kamizelka_z_kieszeniami = { "Pocket Vest", "Kamizelka z Kieszeniami", "rbxassetid://129795248602920", "Zestaw_Zwiadowca2_Klata" },
	zwiad_rekawice_zbieracza_jagod = { "Berry Picker Gloves", "Rękawice Zbieracza Jagód", "rbxassetid://126948012934357", "Zestaw_Zwiadowca2_Rekawice" },
	zwiad_pas_zbieracza = { "Pouch Belt", "Pas Zbieracza z Woreczkami", "rbxassetid://121945840619598", "Zestaw_Zwiadowca2_Pas" },
	zwiad_lapcie_z_lyka = { "Bast Shoes", "Łapcie z Łyka", "rbxassetid://96746354595308", "Zestaw_Zwiadowca2_Buty" },
	zwiad_opaska_z_lopianu = { "Burdock Headband", "Opaska z Łopianu", "rbxassetid://111232405304866", "Zestaw_Zwiadowca3_Helm" },
	zwiad_kubrak_drwala = { "Lumberjack Vest", "Kubrak Drwala", "rbxassetid://77791741010073", "Zestaw_Zwiadowca3_Klata" },
	zwiad_opaski_lucznika = { "Archer Bracers", "Opaski Łucznika", "rbxassetid://136581914737467", "Zestaw_Zwiadowca3_Rekawice" },
	zwiad_pas_z_szyszkami = { "Pinecone Belt", "Pas z Szyszkami", "rbxassetid://105122953562143", "Zestaw_Zwiadowca3_Pas" },
	zwiad_mokasyny_z_lisci = { "Leaf Moccasins", "Mokasyny z Liści", "rbxassetid://103050476060534", "Zestaw_Zwiadowca3_Buty" },
	zwiad_kaptur_klusownika = { "Poacher Hood", "Kaptur Kłusownika", "rbxassetid://100062436026189", "Zestaw_Zwiadowca4_Helm" },
	zwiad_plaszcz_z_mchu = { "Moss Cloak", "Płaszcz z Mchu", "rbxassetid://123584891660857", "Zestaw_Zwiadowca4_Klata" },
	zwiad_rekawice_z_pajeczyny = { "Cobweb Gloves", "Rękawice z Pajęczyny", "rbxassetid://72587241329444", "Zestaw_Zwiadowca4_Rekawice" },
	zwiad_pas_klusownika = { "Poacher Belt", "Pas Kłusownika", "rbxassetid://135195733772087", "Zestaw_Zwiadowca4_Pas" },
	zwiad_buty_klusownika = { "Poacher Boots", "Buty Kłusownika", "rbxassetid://101295966689043", "Zestaw_Zwiadowca4_Buty" },
	uczen_kapelusz = { "Apprentice Hat", "Kapelusz Ucznia", "rbxassetid://113694974700846", "Zestaw_Uczen_Helm" },
	uczen_szata = { "Apprentice Robe", "Szata Ucznia", "rbxassetid://78548198083515", "Zestaw_Uczen_Klata" },
	uczen_rekawiczki = { "Apprentice Gloves", "Rękawiczki Ucznia", "rbxassetid://132132905867021", "Zestaw_Uczen_Rekawice" },
	uczen_szarfa = { "Spellbook Sash", "Szarfa z Księgą", "rbxassetid://140591765435672", "Zestaw_Uczen_Pas" },
	uczen_trzewiki = { "Star Buckle Shoes", "Trzewiki z Gwiazdkami", "rbxassetid://95708787955180", "Zestaw_Uczen_Buty" },
	tropiciel_kaptur = { "Tracker Hood", "Kaptur Tropiciela", "rbxassetid://137515326138262", "Zestaw_Tropiciel_Helm" },
	tropiciel_kaftan = { "Tracker Jerkin", "Kaftan Tropiciela", "rbxassetid://134158165316325", "Zestaw_Tropiciel_Klata" },
	tropiciel_karwasze = { "Tracker Bracers", "Karwasze Tropiciela", "rbxassetid://135480766450068", "Zestaw_Tropiciel_Rekawice" },
	tropiciel_pas = { "Spyglass Belt", "Pas z Lunetą", "rbxassetid://119644710685433", "Zestaw_Tropiciel_Pas" },
	tropiciel_buty = { "Tracker Boots", "Buty Tropiciela", "rbxassetid://125023486118339", "Zestaw_Tropiciel_Buty" },
}
for id, o in pairs(OPISY) do
	local d = S.przedmioty[id]
	if d then
		d.nazwa, d.nazwa_pl, d.ikona, d.klucz_ikony = o[1], o[2], o[3], o[4]
	end
end

local FOLDER = "StrojKota"

local function bryla(spec, lewa: boolean, skala: number, kosc: BasePart): BasePart
	local p: BasePart
	if spec.ksztalt == "klin" then
		p = Instance.new("WedgePart")
	else
		p = Instance.new("Part")
	end
	local r, poz, o = spec.rozmiar, spec.poz, spec.obrot or { 0, 0, 0 }
	local znak = if lewa then -1 else 1
	local obrot = CFrame.Angles(math.rad(o[1]), math.rad(o[2] * znak), math.rad(o[3] * znak))
	if spec.ksztalt == "walec" then
		(p :: Part).Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(r[2], r[1], r[1]) * skala
		obrot = obrot * CFrame.Angles(0, 0, math.pi / 2) -- oś walca Robloxa (X) na lokalne Y
	elseif spec.ksztalt == "kula" then
		p.Size = Vector3.new(r[1], r[2], r[3]) * skala
		local m = Instance.new("SpecialMesh")
		m.MeshType = Enum.MeshType.Sphere
		m.Parent = p
	else
		p.Size = Vector3.new(r[1], r[2], r[3]) * skala
	end
	p.Color = Color3.fromHex(spec.kolor)
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = false, false, false, false, true
	p.CFrame = kosc.CFrame * CFrame.new(poz[1] * znak * skala, poz[2] * skala, poz[3] * skala) * obrot
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1 = kosc, p
	w.Parent = p
	return p
end

-- widoczne bryły ciała przypięte do kości (bez brył stroju)
local function przypiete(model: Model, kosc: BasePart): { BasePart }
	local w = {}
	local stroj = model:FindFirstChild(FOLDER)
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("WeldConstraint") or d:IsA("Weld") then
			local inny: any = (d.Part0 == kosc and d.Part1) or (d.Part1 == kosc and d.Part0) or nil
			if inny and inny:IsA("BasePart") and inny.Transparency < 0.9 and not (stroj and inny:IsDescendantOf(stroj)) then
				table.insert(w, inny)
			end
		end
	end
	return w
end

local SKALA_OSLONY = 1.16

-- osłony uszu w kształcie uszu rasy: kopie brył ucha powiększone wokół środka ucha, w kolorze nakrycia głowy
local function oslonyUszu(model: Model, uszy, rodzic: Instance, nowe: { BasePart })
	for _, nazwa in ipairs({ "RightEar", "LeftEar" }) do
		local kosc = model:FindFirstChild(nazwa, true)
		if kosc and kosc:IsA("BasePart") then
			local czesci = przypiete(model, kosc)
			local lo, hi = Vector3.one * math.huge, Vector3.one * -math.huge
			for _, p in ipairs(czesci) do
				local rel, pol = kosc.CFrame:ToObjectSpace(p.CFrame), p.Size / 2
				for _, sx in ipairs({ -1, 1 }) do
					for _, sy in ipairs({ -1, 1 }) do
						for _, sz in ipairs({ -1, 1 }) do
							local r = rel:PointToWorldSpace(Vector3.new(pol.X * sx, pol.Y * sy, pol.Z * sz))
							lo, hi = lo:Min(r), hi:Max(r)
						end
					end
				end
			end
			local srodek = (lo + hi) / 2
			for i, p in ipairs(czesci) do
				if not string.find(p.Name, "kepka") then
					local k = p:Clone()
					for _, dz in ipairs(k:GetChildren()) do
						if not dz:IsA("DataModelMesh") then
							dz:Destroy()
						end
					end
					local rel = kosc.CFrame:ToObjectSpace(p.CFrame)
					if k:IsA("MeshPart") then
						k.TextureID = "" -- koty v3 mają uszy z teksturą futra: osłona bierze kolor hełmu
					end
					k.Name = string.format("oslona_%s_%02d", nazwa, i)
					k.Size = p.Size * SKALA_OSLONY
					k.CFrame = kosc.CFrame * (CFrame.new(srodek + (rel.Position - srodek) * SKALA_OSLONY) * rel.Rotation)
					local kol = if string.find(p.Name, "srodek") then uszy.srodek else uszy.kolor
					k.Color = Color3.fromHex(K[kol] or kol)
					k.Material = Enum.Material.SmoothPlastic
					k.Transparency = 0
					k.Anchored, k.CanCollide, k.CanQuery, k.CanTouch, k.Massless = false, false, false, false, true
					local w = Instance.new("WeldConstraint")
					w.Part0, w.Part1 = kosc, k
					w.Parent = k
					k.Parent = rodzic
					table.insert(nowe, k)
				end
			end
			for _, p in ipairs(czesci) do
				p.Transparency = 1 -- prawdziwe ucho siedzi pod osłoną
			end
		end
	end
end

local function schowaj(model: Model, wzorce: { string })
	local glowa = model:FindFirstChild("Head", true)
	if not (glowa and glowa:IsA("BasePart")) then
		return
	end
	for _, p in ipairs(przypiete(model, glowa)) do
		for _, wzor in ipairs(wzorce) do
			if string.find(p.Name, wzor) then
				p.Transparency = 1
				break
			end
		end
	end
end

function S.zaloz(model: Model, id: string, skala: number?): { BasePart }
	local def = S.przedmioty[id]
	local nowe = {}
	if not def then
		return nowe
	end
	local f = model:FindFirstChild(FOLDER)
	if not f then
		f = Instance.new("Folder")
		f.Name = FOLDER
		f.Parent = model
	end
	local stary = f:FindFirstChild(id)
	if stary then
		stary:Destroy()
	end
	local m = Instance.new("Model")
	m.Name = id
	m:SetAttribute("Slot", def.slot)
	for i, spec in ipairs(def.czesci) do
		local nazwy = if string.sub(spec.kosc, 1, 2) == "P:"
			then { { "Right" .. string.sub(spec.kosc, 3), false }, { "Left" .. string.sub(spec.kosc, 3), true } }
			else { { spec.kosc, false } }
		-- „P:Head” = ta sama bryła po obu stronach jednej kości (np. boki kaptura)
		if spec.kosc == "P:Head" then
			nazwy = { { "Head", false }, { "Head", true } }
		end
		for _, para in ipairs(nazwy) do
			local kosc = model:FindFirstChild(para[1], true)
			if kosc and kosc:IsA("BasePart") then
				local p = bryla(spec, para[2], skala or 1, kosc)
				p.Name = string.format("%s_%02d%s", id, i, if para[2] then "L" else "")
				p.Parent = m
				table.insert(nowe, p)
			end
		end
	end
	if def.uszy then
		oslonyUszu(model, def.uszy, m, nowe)
	end
	if def.ukrywa then
		schowaj(model, def.ukrywa)
	end
	m.Parent = f
	return nowe
end

function S.znane(napis: any): string
	if type(napis) ~= "string" then
		return ""
	end
	local w = {}
	for id in string.gmatch(napis, "[^,%s]+") do
		if S.przedmioty[id] then
			table.insert(w, id)
		elseif S.zestawy[id] then
			for _, cz in ipairs(S.zestawy[id]) do
				table.insert(w, cz)
			end
		end
	end
	return table.concat(w, ",")
end

function S.zalozListe(model: Model, napis: any, skala: number?): { BasePart }
	local nowe = {}
	for id in string.gmatch(S.znane(napis), "[^,]+") do
		for _, p in ipairs(S.zaloz(model, id, skala)) do
			table.insert(nowe, p)
		end
	end
	return nowe
end

function S.zdejmij(model: Model)
	local f = model:FindFirstChild(FOLDER)
	if f then
		f:Destroy()
	end
end

return S
