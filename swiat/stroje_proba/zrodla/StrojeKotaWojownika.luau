--!nonstrict
if not game:GetService("RunService"):IsStudio() then
	return {}
end
--[[
	StrojeKotaWojownika — zbroje i hełmy Wojownika na KOCIE gracza w świecie oraz poprawki kocich nakryć głowy
	(D-207 etap 3 część 2 i etap 4, agent Karola 2.12.2026). PROPOZYCJA, liczby i nazwy angielskie robocze.
	Moduł: Workspace/StrojeProba/Moduly/StrojeKotaWojownika (pakiet swiat/stroje_proba). Czyta go klient kotów ras
	(src/client/KotRasySwiatClient.client.luau) OBOK modułu Pawła ReplicatedStorage.Shared.StrojeKota — tamten plik
	bez zmian.

	Format wpisów = format StrojeKota (Paweł 29.11): c(kość, kształt, rozmiar, poz, kolor, obrót) w układzie kości kota
	w pozie spoczynku (+X prawa, +Y góra, −Z przód), „P:<Kość>” = obie strony; pola przedmiotu nazwa, nazwa_pl, slot,
	klasa, zestaw, uszy (osłony z prawdziwych uszu rasy), ukrywa (wzorce nazw brył głowy). Rozszerzenia (stary moduł
	je pomija albo rysuje gorzej):
	  - 7. pole c(...) — materiał Roblox („Metal”, „Neon”, „Glass”); bez pola SmoothPlastic jak w StrojeKota;
	  - kształt „walec” z TRZEMA wymiarami { szer X, wysokość, głęb Z } = walec eliptyczny (SpecialMesh Cylinder);
	  - pole przedmiotu „zakrywa” = lista kości, których bryły ciała rasy chowa powłoka zbroi (w Blenderze powłoka
	    zdejmuje futro kości, EKWIPUNEK.md pkt 2).
	Dane zbroi Wojownika generuje swiat/postacie/pula_wojownika_stroje.py z modeli w Blenderze (pula_wojownika.py)
	przeniesionych na koty ras; poprawki nakryć głowy (S.poprawki, S.ukrywaDodatkowo) są pisane ręcznie niżej.

	Jak połączyć z modułem Pawła (gdy zechce): przenieść S.przedmioty i S.poprawki do StrojeKota (te same pola),
	S.zestawyWojownika i S.nazwyZestawow dopisać do S.zestawy / S.nazwyZestawow, a w funkcji bryla() dodać materiał,
	walec eliptyczny i obsługę „zakrywa” (funkcja bryla i S.zaloz niżej — różnice opisane komentarzem „ROZSZERZENIE”).

	API (jak StrojeKota):
		S.zaloz(model, id, skala?) -> { BasePart }      S.zalozListe(model, "id,id,…", skala?) -> { BasePart }
		S.znane(napis) -> string  (zestawy rozwija w id)  S.zdejmij(model)
		S.ma(id) -> boolean       — czy ten moduł ubiera przedmiot (zbroja Wojownika albo poprawione nakrycie)
		S.zestaw(nazwa) -> { id }? — części zestawu Wojownika („giermek”, …)
		S.ukryjDodatkowo(model, id) — po StrojeKota.zaloz: chowa włosy, których wzorce StrojeKota nie zna
]]

local S = {}

local function c(kosc, ksztalt, rozmiar, poz, kolor, obrot, mat)
	return { kosc = kosc, ksztalt = ksztalt, rozmiar = rozmiar, poz = poz, kolor = kolor, obrot = obrot, mat = mat }
end

S.przedmioty = {}
local P = S.przedmioty
local WLOSY_HELMU = { "^Wlosy", "^Kucyk", "^Kok", "^Sznurek", "^Irokez", "^Grzywka", "^Kosmyk", "^Pasmo" }

-- @dane-wojownika (WYGENEROWANE: swiat/postacie/pula_wojownika_stroje.py — nie edytować ręcznie)
P.kot_rycerz_podworkowy_helm = { nazwa = "Soup Pot Helmet", nazwa_pl = "Garnek po Zupie", slot = "Helmet", klasa = "wojownik", zestaw = "podworkowy", uszy = { kolor = "D2382E", srodek = "A82D25" }, ukrywa = WLOSY_HELMU, czesci = {
	c("Head", "blok", { 2.13, 0.083, 0.99 }, { 0, 0.598, 0 }, "F4EFE6"), -- Brzeg
	c("Head", "blok", { 1.181, 0.083, 1.98 }, { 0, 0.598, 0 }, "F4EFE6"), -- Brzeg
	c("Head", "walec", { 0.97, 0.083 }, { -0.591, 0.598, -0.495 }, "F4EFE6"), -- Brzeg rog
	c("Head", "walec", { 0.97, 0.083 }, { -0.591, 0.598, 0.495 }, "F4EFE6"), -- Brzeg rog
	c("Head", "walec", { 0.97, 0.083 }, { 0.591, 0.598, -0.495 }, "F4EFE6"), -- Brzeg rog
	c("Head", "walec", { 0.97, 0.083 }, { 0.591, 0.598, 0.495 }, "F4EFE6"), -- Brzeg rog
	c("Head", "blok", { 2.046, 0.531, 0.968 }, { 0, 0.905, 0 }, "D2382E"), -- Garnek
	c("Head", "blok", { 1.16, 0.531, 1.892 }, { 0, 0.905, 0 }, "D2382E"), -- Garnek
	c("Head", "walec", { 0.905, 0.531 }, { -0.58, 0.905, -0.484 }, "D2382E"), -- Garnek rog
	c("Head", "walec", { 0.905, 0.531 }, { -0.58, 0.905, 0.484 }, "D2382E"), -- Garnek rog
	c("Head", "walec", { 0.905, 0.531 }, { 0.58, 0.905, -0.484 }, "D2382E"), -- Garnek rog
	c("Head", "walec", { 0.905, 0.531 }, { 0.58, 0.905, 0.484 }, "D2382E"), -- Garnek rog
	c("Head", "walec", { 1.983, 0.1, 1.826 }, { 0, 1.2, 0 }, "D2382E"), -- Garnek dno
	c("Head", "walec", { 1.645, 0.02, 1.496 }, { 0, 1.255, 0 }, "A1261F"), -- Dno
	c("Head", "walec", { 1.308, 0.02, 1.166 }, { 0, 1.26, 0 }, "D2382E"), -- Dno srodek
	c("Head", "walec", { 0.07, 0.169, 0.077 }, { -1.097, 0.95, -0.187 }, "D2382E", { 0, 0, -90 }), -- Uchwyt ramie
	c("Head", "walec", { 0.07, 0.169, 0.077 }, { -1.097, 0.95, 0.187 }, "D2382E", { 0, 0, -90 }), -- Uchwyt ramie
	c("Head", "walec", { 0.082, 0.462 }, { -1.181, 0.95, 0 }, "D2382E", { -90, 0, 0 }), -- Uchwyt
	c("Head", "walec", { 0.07, 0.169, 0.077 }, { 1.097, 0.95, -0.187 }, "D2382E", { 0, 0, -90 }), -- Uchwyt ramie
	c("Head", "walec", { 0.07, 0.169, 0.077 }, { 1.097, 0.95, 0.187 }, "D2382E", { 0, 0, -90 }), -- Uchwyt ramie
	c("Head", "walec", { 0.082, 0.462 }, { 1.181, 0.95, 0 }, "D2382E", { -90, 0, 0 }), -- Uchwyt
	c("Head", "walec", { 0.179, 0.033, 0.201 }, { 0.443, 0.811, -0.946 }, "F4EFE6", { -90, 0, 0 }), -- Kropka 0
	c("Head", "walec", { 0.175, 0.033 }, { 0.105, 1.05, -0.946 }, "F4EFE6", { -90, 0, 0 }), -- Kropka 1
	c("Head", "walec", { 0.179, 0.033, 0.201 }, { -0.232, 0.787, -0.946 }, "F4EFE6", { -90, 0, 0 }), -- Kropka 2
	c("Head", "walec", { 0.175, 0.033 }, { -0.485, 1.04, -0.946 }, "F4EFE6", { -90, 0, 0 }), -- Kropka 3
	c("Head", "walec", { 0.183, 0.032, 0.17 }, { -0.893, 0.91, -0.811 }, "F4EFE6", { -90, 0, 45 }), -- Kropka rog
	c("Head", "walec", { 0.183, 0.032, 0.17 }, { 0.893, 1.01, -0.811 }, "F4EFE6", { -90, 0, -45 }), -- Kropka rog
	c("Head", "walec", { 0.183, 0.032, 0.17 }, { -0.893, 1.04, 0.811 }, "F4EFE6", { -90, 0, 135 }), -- Kropka rog
	c("Head", "walec", { 0.183, 0.032, 0.201 }, { 0.893, 0.834, 0.811 }, "F4EFE6", { -90, 0, -135 }), -- Kropka rog
	c("Head", "walec", { 0.187, 0.032, 0.201 }, { -1.023, 0.775, 0.33 }, "F4EFE6", { -90, 0, 90 }), -- Kropka bok
	c("Head", "walec", { 0.187, 0.032, 0.201 }, { 1.023, 0.775, 0.33 }, "F4EFE6", { -90, 0, -90 }), -- Kropka bok
	c("Head", "walec", { 0.175, 0.033 }, { -0.295, 1.01, 0.946 }, "F4EFE6", { -90, 0, 180 }), -- Kropka tyl
	c("Head", "walec", { 0.179, 0.033, 0.201 }, { 0.316, 0.823, 0.946 }, "F4EFE6", { -90, 0, 180 }), -- Kropka tyl
	c("Head", "walec", { 0.211, 0.039, 0.1 }, { 0.316, 1.09, -0.946 }, "8A4A22", { -90, 0, 0 }), -- Odprysk
	c("Head", "walec", { 0.105, 0.039, 0.08 }, { 0.243, 1.135, -0.946 }, "8A4A22", { -90, 0, 0 }), -- Odprysk
	c("Head", "walec", { 0.162, 0.038, 0.118 }, { -0.893, 0.799, 0.811 }, "8A4A22", { -90, 0, 135 }), -- Odprysk rog
	c("Head", "walec", { 0.151, 0.032, 0.059 }, { 0.926, 0.598, -0.845 }, "8A4A22", { -90, 0, -45 }), -- Odprysk brzegu
	c("Head", "walec", { 0.07, 0.307 }, { -0.949, 0.42, -0.88 }, "F3D98B", { 0, 0, -12 }), -- Makaron
	c("Head", "walec", { 0.07, 0.305 }, { -0.949, 0.147, -0.891 }, "F3D98B", { 0, 0, 18 }), -- Makaron dol
	c("Head", "walec", { 0.071, 0.138 }, { -1.002, -0.03, -0.902 }, "F3D98B", { 0, 0, -30 }), -- Makaron koniec
} }
P.kot_rycerz_podworkowy_zbroja = { nazwa = "Washboard Breastplate", nazwa_pl = "Napierśnik z Tary", slot = "Chest", klasa = "wojownik", zestaw = "podworkowy", czesci = {
	c("UpperTorso", "blok", { 0.147, 1.107, 0.143 }, { 0.487, -0.107, -0.69 }, "9A6A3C"), -- Noga tary
	c("UpperTorso", "blok", { 0.147, 1.107, 0.143 }, { -0.487, -0.107, -0.69 }, "9A6A3C"), -- Noga tary
	c("UpperTorso", "blok", { 1.132, 0.158, 0.155 }, { 0, 0.368, -0.702 }, "C29B62"), -- Gorna listwa
	c("UpperTorso", "blok", { 1.11, 0.113, 0.143 }, { 0, -0.536, -0.69 }, "9A6A3C"), -- Dolna listwa
	c("UpperTorso", "blok", { 0.838, 0.791, 0.059 }, { 0, -0.084, -0.654 }, "A9B3C4", nil, "Metal"), -- Blacha
	c("UpperTorso", "blok", { 0.838, 0.056, 0.059 }, { 0, -0.378, -0.696 }, "D3DBE7", nil, "Metal"), -- Fala 0
	c("UpperTorso", "blok", { 0.838, 0.056, 0.059 }, { 0, -0.242, -0.696 }, "D3DBE7", nil, "Metal"), -- Fala 1
	c("UpperTorso", "blok", { 0.838, 0.056, 0.059 }, { 0, -0.107, -0.696 }, "D3DBE7", nil, "Metal"), -- Fala 2
	c("UpperTorso", "blok", { 0.838, 0.056, 0.059 }, { 0, 0.029, -0.696 }, "D3DBE7", nil, "Metal"), -- Fala 3
	c("UpperTorso", "blok", { 0.838, 0.056, 0.059 }, { 0, 0.164, -0.696 }, "D3DBE7", nil, "Metal"), -- Fala 4
	c("UpperTorso", "blok", { 0.204, 0.113, 0.024 }, { -0.226, -0.231, -0.732 }, "8A4A22", { 0, 0, 10 }), -- Rdza
	c("UpperTorso", "kula", { 0.147, 0.124, 0.119 }, { 0.498, 0.368, -0.809 }, "D8B26A"), -- Wezel
	c("UpperTorso", "kula", { 0.147, 0.124, 0.119 }, { -0.498, 0.368, -0.809 }, "D8B26A"), -- Wezel
	c("UpperTorso", "blok", { 0.057, 0.056, 1.202 }, { -0.764, 0.311, -0.03 }, "D8B26A"), -- Sznur bok
	c("UpperTorso", "blok", { 0.057, 0.056, 1.202 }, { 0.764, 0.311, -0.03 }, "D8B26A"), -- Sznur bok
	c("UpperTorso", "blok", { 1.585, 0.056, 0.059 }, { 0, 0.311, 0.595 }, "D8B26A"), -- Sznur tyl
	c("UpperTorso", "blok", { 0.057, 0.271, 0.059 }, { 0.566, 0.164, -0.809 }, "D8B26A", { 0, 0, 8 }), -- Sznur koniec
	c("UpperTorso", "blok", { 0.091, 0.09, 0.071 }, { 0.589, -0.005, -0.809 }, "A88645"), -- Sznur pedzelek
} }
P.kot_rycerz_podworkowy_pas = { nazwa = "Twine Belt", nazwa_pl = "Sznurek do Snopków", slot = "Belt", klasa = "wojownik", zestaw = "podworkowy", czesci = {
	c("LowerTorso", "blok", { 1.731, 0.139, 0.089 }, { 0, 0.123, -0.682 }, "D8B26A"), -- Sznurek przod
	c("LowerTorso", "blok", { 1.731, 0.139, 0.089 }, { 0, 0.123, 0.553 }, "D8B26A"), -- Sznurek tyl
	c("LowerTorso", "blok", { 0.092, 0.139, 1.148 }, { -0.819, 0.123, -0.064 }, "D8B26A"), -- Sznurek bok L
	c("LowerTorso", "blok", { 0.092, 0.139, 1.148 }, { 0.819, 0.123, -0.064 }, "D8B26A"), -- Sznurek bok P
	c("LowerTorso", "blok", { 1.662, 0.075, 0.078 }, { 0, 0.027, -0.704 }, "A88645"), -- Drugi zwoj
	c("LowerTorso", "kula", { 0.196, 0.171, 0.145 }, { 0.3, 0.101, -0.793 }, "A88645"), -- Supel
	c("LowerTorso", "kula", { 0.413, 0.215, 0.089 }, { 0.058, 0.144, -0.793 }, "D8B26A", { 0, 0, 18 }), -- Petla
	c("LowerTorso", "blok", { 0.069, 0.322, 0.056 }, { 0.208, -0.112, -0.804 }, "D8B26A", { 0, 0, -14 }), -- Koniec
	c("LowerTorso", "kula", { 0.413, 0.215, 0.089 }, { 0.542, 0.144, -0.793 }, "D8B26A", { 0, 0, -18 }), -- Petla
	c("LowerTorso", "blok", { 0.069, 0.322, 0.056 }, { 0.392, -0.112, -0.804 }, "D8B26A", { 0, 0, 14 }), -- Koniec
	c("LowerTorso", "blok", { 0.04, 0.472, 0.039 }, { -0.34, 0.385, -0.76 }, "E3B547", { 0, 0, -12 }), -- Zdzblo 0
	c("LowerTorso", "kula", { 0.115, 0.279, 0.089 }, { -0.272, 0.677, -0.76 }, "E3B547", { 0, 0, -12 }), -- Klos 0
	c("LowerTorso", "blok", { 0.04, 0.47, 0.039 }, { -0.537, 0.389, -0.76 }, "E3B547", { 0, 0, 4 }), -- Zdzblo 1
	c("LowerTorso", "kula", { 0.115, 0.278, 0.089 }, { -0.559, 0.688, -0.76 }, "E3B547", { 0, 0, 4 }), -- Klos 1
	c("LowerTorso", "blok", { 0.04, 0.475, 0.039 }, { -0.721, 0.376, -0.76 }, "E3B547", { 0, 0, 20 }), -- Zdzblo 2
	c("LowerTorso", "kula", { 0.114, 0.28, 0.089 }, { -0.832, 0.657, -0.76 }, "E3B547", { 0, 0, 20 }), -- Klos 2
} }
P.kot_rycerz_podworkowy_rekawice = { nazwa = "Holey Sock Gloves", nazwa_pl = "Rękawice z Dziurawych Skarpet", slot = "Gloves", klasa = "wojownik", zestaw = "podworkowy", zakrywa = { "LeftHand", "RightHand" }, czesci = {
	c("LeftHand", "blok", { 0.533, 0.38, 0.53 }, { 0, -0.08, 0.006 }, "EFE0C2"), -- Skarpeta
	c("LeftHand", "blok", { 0.557, 0.071, 0.554 }, { 0, -0.175, 0.006 }, "C8504A"), -- Pasek
	c("LeftHand", "blok", { 0.557, 0.071, 0.554 }, { 0, -0.021, 0.006 }, "C8504A"), -- Pasek
	c("LeftHand", "blok", { 0.46, 0.131, 0.241 }, { 0, -0.223, -0.175 }, "C8504A"), -- Palce
	c("LeftHand", "blok", { 0.581, 0.154, 0.578 }, { 0, 0.169, 0.006 }, "C8504A"), -- Sciagacz
	c("LeftHand", "blok", { 0.605, 0.036, 0.603 }, { 0, 0.193, 0.006 }, "9C3934"), -- Sciagacz prazek
	c("LeftHand", "blok", { 0.06, 0.083, 0.036 }, { 0.169, 0.282, -0.259 }, "EFE0C2", { 0, 0, -20 }), -- Strzep
	c("LeftHand", "blok", { 0.06, 0.083, 0.036 }, { -0.145, 0.282, -0.259 }, "EFE0C2", { 0, 0, -20 }), -- Strzep
	c("LeftHand", "blok", { 0.109, 0.095, 0.024 }, { -0.097, -0.104, -0.265 }, "2B2018"), -- Dziura
	c("LeftHand", "blok", { 0.024, 0.178, 0.205 }, { -0.272, -0.104, 0.006 }, "5D8FD0"), -- Lata
	c("RightHand", "blok", { 0.533, 0.38, 0.53 }, { 0, -0.08, 0.006 }, "EFE0C2"), -- Skarpeta
	c("RightHand", "blok", { 0.557, 0.071, 0.554 }, { 0, -0.175, 0.006 }, "C8504A"), -- Pasek
	c("RightHand", "blok", { 0.557, 0.071, 0.554 }, { 0, -0.021, 0.006 }, "C8504A"), -- Pasek
	c("RightHand", "blok", { 0.46, 0.131, 0.241 }, { 0, -0.223, -0.175 }, "C8504A"), -- Palce
	c("RightHand", "blok", { 0.581, 0.154, 0.578 }, { 0, 0.169, 0.006 }, "C8504A"), -- Sciagacz
	c("RightHand", "blok", { 0.605, 0.036, 0.603 }, { 0, 0.193, 0.006 }, "9C3934"), -- Sciagacz prazek
	c("RightHand", "blok", { 0.06, 0.083, 0.036 }, { 0.169, 0.282, -0.259 }, "EFE0C2", { 0, 0, -20 }), -- Strzep
	c("RightHand", "blok", { 0.06, 0.083, 0.036 }, { -0.145, 0.282, -0.259 }, "EFE0C2", { 0, 0, -20 }), -- Strzep
	c("RightHand", "blok", { 0.109, 0.095, 0.024 }, { 0.097, -0.104, -0.265 }, "2B2018"), -- Dziura
} }
P.kot_rycerz_podworkowy_buty = { nazwa = "Grandpa's Wellies", nazwa_pl = "Kalosze Dziadka", slot = "Boots", klasa = "wojownik", zestaw = "podworkowy", zakrywa = { "LeftFoot", "RightFoot" }, czesci = {
	c("LeftFoot", "blok", { 0.56, 0.244, 0.929 }, { 0, 0.031, -0.137 }, "3F6D33"), -- Kalosz
	c("LeftFoot", "blok", { 0.58, 0.073, 0.945 }, { 0, -0.079, -0.137 }, "5C4026"), -- Podeszwa
	c("LeftFoot", "blok", { 0.6, 0.11, 0.216 }, { 0, -0.031, -0.514 }, "5C4026"), -- Bloto czubek
	c("LeftFoot", "blok", { 0.6, 0.086, 0.116 }, { 0, -0.043, 0.282 }, "5C4026"), -- Bloto pieta
	c("LeftLowerLeg", "blok", { 0.629, 0.442, 0.609 }, { -0.008, 0.045, 0 }, "3F6D33"), -- Cholewa
	c("LeftLowerLeg", "blok", { 0.677, 0.057, 0.655 }, { -0.008, 0.238, 0 }, "2A4C23"), -- Brzeg
	c("LeftLowerLeg", "blok", { 0.653, 0.057, 0.632 }, { -0.008, -0.147, 0 }, "5C4026"), -- Bloto cholewy
	c("LeftLowerLeg", "blok", { 0.036, 0.147, 0.172 }, { -0.34, -0.023, -0.057 }, "D2382E"), -- Lata
	c("RightFoot", "blok", { 0.56, 0.244, 0.929 }, { 0, 0.031, -0.137 }, "3F6D33"), -- Kalosz
	c("RightFoot", "blok", { 0.58, 0.073, 0.945 }, { 0, -0.079, -0.137 }, "5C4026"), -- Podeszwa
	c("RightFoot", "blok", { 0.6, 0.11, 0.216 }, { 0, -0.031, -0.514 }, "5C4026"), -- Bloto czubek
	c("RightFoot", "blok", { 0.6, 0.086, 0.116 }, { 0, -0.043, 0.282 }, "5C4026"), -- Bloto pieta
	c("RightLowerLeg", "blok", { 0.629, 0.442, 0.609 }, { 0.008, 0.045, 0 }, "3F6D33"), -- Cholewa
	c("RightLowerLeg", "blok", { 0.677, 0.057, 0.655 }, { 0.008, 0.238, 0 }, "2A4C23"), -- Brzeg
	c("RightLowerLeg", "blok", { 0.653, 0.057, 0.632 }, { 0.008, -0.147, 0 }, "5C4026"), -- Bloto cholewy
} }
P.kot_rycerz_targowy_helm = { nazwa = "Battle Colander", nazwa_pl = "Durszlak Bojowy", slot = "Helmet", klasa = "wojownik", zestaw = "targowy", uszy = { kolor = "A9B3C4", srodek = "878F9D" }, ukrywa = WLOSY_HELMU, czesci = {
	c("Head", "blok", { 2.172, 0.071, 1.012 }, { 0, 0.592, 0 }, "D3DBE7", nil, "Metal"), -- Brzeg
	c("Head", "blok", { 1.202, 0.071, 2.024 }, { 0, 0.592, 0 }, "D3DBE7", nil, "Metal"), -- Brzeg
	c("Head", "walec", { 0.991, 0.071 }, { -0.601, 0.592, -0.506 }, "D3DBE7", nil, "Metal"), -- Brzeg rog
	c("Head", "walec", { 0.991, 0.071 }, { -0.601, 0.592, 0.506 }, "D3DBE7", nil, "Metal"), -- Brzeg rog
	c("Head", "walec", { 0.991, 0.071 }, { 0.601, 0.592, -0.506 }, "D3DBE7", nil, "Metal"), -- Brzeg rog
	c("Head", "walec", { 0.991, 0.071 }, { 0.601, 0.592, 0.506 }, "D3DBE7", nil, "Metal"), -- Brzeg rog
	c("Head", "blok", { 2.046, 0.308, 0.968 }, { 0, 0.781, 0 }, "A9B3C4", nil, "Metal"), -- Durszlak
	c("Head", "blok", { 1.16, 0.308, 1.892 }, { 0, 0.781, 0 }, "A9B3C4", nil, "Metal"), -- Durszlak
	c("Head", "walec", { 0.905, 0.308 }, { -0.58, 0.781, -0.484 }, "A9B3C4", nil, "Metal"), -- Durszlak rog
	c("Head", "walec", { 0.905, 0.308 }, { -0.58, 0.781, 0.484 }, "A9B3C4", nil, "Metal"), -- Durszlak rog
	c("Head", "walec", { 0.905, 0.308 }, { 0.58, 0.781, -0.484 }, "A9B3C4", nil, "Metal"), -- Durszlak rog
	c("Head", "walec", { 0.905, 0.308 }, { 0.58, 0.781, 0.484 }, "A9B3C4", nil, "Metal"), -- Durszlak rog
	c("Head", "kula", { 2.046, 0.87, 1.892 }, { 0, 1.04, 0 }, "A9B3C4", nil, "Metal"), -- Kopula
	c("Head", "walec", { 0.078, 0.032 }, { 0, 1.174, -0.9 }, "2B2018", { -57.28, 0, 0 }), -- Dziurka
	c("Head", "walec", { 0.079, 0.032 }, { -0.516, 1.174, -0.763 }, "2B2018", { -59.9, 15.53, 24.79 }), -- Dziurka
	c("Head", "walec", { 0.079, 0.032 }, { 0.516, 1.174, -0.763 }, "2B2018", { -59.9, -15.53, -24.79 }), -- Dziurka
	c("Head", "walec", { 0.082, 0.031, 0.077 }, { -0.874, 1.174, -0.394 }, "2B2018", { -71.2, 30.36, 56.04 }), -- Dziurka
	c("Head", "walec", { 0.082, 0.031, 0.077 }, { 0.874, 1.174, -0.394 }, "2B2018", { -71.2, -30.36, -56.04 }), -- Dziurka
	c("Head", "walec", { 0.079, 0.032 }, { -0.767, 1.174, 0.554 }, "2B2018", { -114.52, 25.22, 136.95 }), -- Dziurka
	c("Head", "walec", { 0.079, 0.032 }, { 0.767, 1.174, 0.554 }, "2B2018", { -114.52, -25.22, -136.95 }), -- Dziurka
	c("Head", "walec", { 0.078, 0.032 }, { -0.333, 1.174, 0.845 }, "2B2018", { -121.76, 9.64, 164.86 }), -- Dziurka
	c("Head", "walec", { 0.078, 0.032 }, { 0.333, 1.174, 0.845 }, "2B2018", { -121.76, -9.64, -164.86 }), -- Dziurka
	c("Head", "walec", { 0.08, 0.031 }, { -0.199, 1.348, -0.643 }, "2B2018", { -27.37, 12.72, 6.5 }), -- Dziurka
	c("Head", "walec", { 0.08, 0.031 }, { 0.199, 1.348, -0.643 }, "2B2018", { -27.37, -12.72, -6.5 }), -- Dziurka
	c("Head", "walec", { 0.08, 0.03 }, { -0.538, 1.348, -0.448 }, "2B2018", { -33.69, 39.33, 22.9 }), -- Dziurka
	c("Head", "walec", { 0.08, 0.03 }, { 0.538, 1.348, -0.448 }, "2B2018", { -33.69, -39.33, -22.9 }), -- Dziurka
	c("Head", "walec", { 0.08, 0.031 }, { -0.362, 1.348, 0.579 }, "2B2018", { -151.06, 24.13, 167.26 }), -- Dziurka
	c("Head", "walec", { 0.08, 0.031 }, { 0.362, 1.348, 0.579 }, "2B2018", { -151.06, -24.13, -167.26 }), -- Dziurka
	c("Head", "walec", { 0.08, 0.031 }, { 0, 1.348, 0.669 }, "2B2018", { -153.17, 0, 180 }), -- Dziurka
	c("Head", "walec", { 0.081, 0.03 }, { 0, 1.443, -0.354 }, "2B2018", { -11.55, 0, 0 }), -- Dziurka
	c("Head", "walec", { 0.081, 0.03 }, { -0.332, 1.443, 0.177 }, "2B2018", { -161.06, 55.45, 164.22 }), -- Dziurka
	c("Head", "walec", { 0.081, 0.03 }, { 0.332, 1.443, 0.177 }, "2B2018", { -161.06, -55.45, -164.22 }), -- Dziurka
	c("Head", "walec", { 0.172, 0.021, 0.116 }, { 0.645, 1.271, -0.537 }, "8592A8", { -46.85, -33.96, -30.79 }, "Metal"), -- Wgniecenie
	c("Head", "walec", { 0.844, 0.15, 0.77 }, { 0, 1.485, 0 }, "8592A8", nil, "Metal"), -- Stopka
	c("Head", "walec", { 0.907, 0.03, 0.836 }, { 0, 1.555, 0 }, "D3DBE7", nil, "Metal"), -- Stopka brzeg
	c("Head", "walec", { 0.675, 0.02, 0.616 }, { 0, 1.565, 0 }, "2B2018"), -- Stopka otwor
	c("Head", "walec", { 0.053, 0.169, 0.05 }, { -1.107, 0.657, -0.165 }, "D3DBE7", { 0, 0, -90 }, "Metal"), -- Uchwyt ramie
	c("Head", "walec", { 0.053, 0.169, 0.05 }, { -1.107, 0.657, 0.165 }, "D3DBE7", { 0, 0, -90 }, "Metal"), -- Uchwyt ramie
	c("Head", "walec", { 0.053, 0.396, 0.059 }, { -1.192, 0.657, 0 }, "D3DBE7", { -90, 0, 0 }, "Metal"), -- Uchwyt
	c("Head", "blok", { 0.053, 0.616, 0.11 }, { -1.044, 0.278, -0.616 }, "8C5631", { 0, 0, -4 }), -- Pasek
	c("Head", "walec", { 0.083, 0.032, 0.077 }, { -1.076, 0.526, -0.616 }, "C9A13A", { 0, 0, -90 }, "Metal"), -- Nit paska
	c("Head", "walec", { 0.053, 0.169, 0.05 }, { 1.107, 0.657, -0.165 }, "D3DBE7", { 0, 0, -90 }, "Metal"), -- Uchwyt ramie
	c("Head", "walec", { 0.053, 0.169, 0.05 }, { 1.107, 0.657, 0.165 }, "D3DBE7", { 0, 0, -90 }, "Metal"), -- Uchwyt ramie
	c("Head", "walec", { 0.053, 0.396, 0.059 }, { 1.192, 0.657, 0 }, "D3DBE7", { -90, 0, 0 }, "Metal"), -- Uchwyt
	c("Head", "blok", { 0.053, 0.616, 0.11 }, { 1.044, 0.278, -0.616 }, "8C5631", { 0, 0, 4 }), -- Pasek
	c("Head", "walec", { 0.083, 0.032, 0.077 }, { 1.076, 0.526, -0.616 }, "C9A13A", { 0, 0, -90 }, "Metal"), -- Nit paska
	c("Head", "blok", { 0.053, 0.142, 0.154 }, { 1.086, 0.112, -0.616 }, "C9A13A", nil, "Metal"), -- Pasek klamra
	c("Head", "blok", { 0.042, 0.083, 0.088 }, { 1.097, 0.112, -0.616 }, "5A361D"), -- Pasek klamra srodek
	c("Head", "walec", { 0.041, 0.021, 0.039 }, { -1.086, 0.159, -0.616 }, "2B2018", { 0, 0, -90 }), -- Dziurka paska
	c("Head", "walec", { 0.041, 0.021, 0.039 }, { -1.086, 0.064, -0.616 }, "2B2018", { 0, 0, -90 }), -- Dziurka paska
} }
P.kot_rycerz_targowy_zbroja = { nazwa = "Bottle Cap Mail", nazwa_pl = "Kolczuga z Kapsli", slot = "Chest", klasa = "wojownik", zestaw = "targowy", zakrywa = { "LowerTorso", "UpperTorso" }, czesci = {
	c("UpperTorso", "blok", { 1.517, 0.971, 1.178 }, { 0, -0.005, -0.006 }, "4A4955"), -- Siatka
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0.51, 0.3, -0.619 }, "D63A35", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0.17, 0.3, -0.619 }, "3A6FD0", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { -0.17, 0.3, -0.619 }, "3E9A45", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { -0.51, 0.3, -0.619 }, "E9C23A", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0.51, 0.051, -0.619 }, "3E9A45", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0.17, 0.051, -0.619 }, "E9C23A", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { -0.17, 0.051, -0.619 }, "D63A35", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { -0.51, 0.051, -0.619 }, "3A6FD0", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0.51, -0.197, -0.619 }, "D63A35", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0.17, -0.197, -0.619 }, "3A6FD0", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { -0.17, -0.197, -0.619 }, "3E9A45", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { -0.51, -0.197, -0.619 }, "E9C23A", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0.51, -0.423, -0.619 }, "3E9A45", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0.17, -0.423, -0.619 }, "E9C23A", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { -0.17, -0.423, -0.619 }, "D63A35", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { -0.51, -0.423, -0.619 }, "3A6FD0", { -90, 0, 0 }), -- Kapsel
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0.34, 0.221, 0.607 }, "3A6FD0", { -90, 0, 0 }), -- Kapsel tyl
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0, 0.221, 0.607 }, "3E9A45", { -90, 0, 0 }), -- Kapsel tyl
	c("UpperTorso", "walec", { 0.226, 0.054 }, { -0.34, 0.221, 0.607 }, "E9C23A", { -90, 0, 0 }), -- Kapsel tyl
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0.34, -0.118, 0.607 }, "E9C23A", { -90, 0, 0 }), -- Kapsel tyl
	c("UpperTorso", "walec", { 0.226, 0.054 }, { 0, -0.118, 0.607 }, "D63A35", { -90, 0, 0 }), -- Kapsel tyl
	c("UpperTorso", "walec", { 0.226, 0.054 }, { -0.34, -0.118, 0.607 }, "3A6FD0", { -90, 0, 0 }), -- Kapsel tyl
	c("UpperTorso", "walec", { 0.232, 0.051 }, { -0.781, 0.131, -0.244 }, "3A6FD0", { 0, 0, -90 }), -- Kapsel bok
	c("UpperTorso", "walec", { 0.232, 0.051 }, { -0.781, -0.231, 0.173 }, "3E9A45", { 0, 0, -90 }), -- Kapsel bok
	c("UpperTorso", "walec", { 0.232, 0.051 }, { 0.781, 0.131, -0.244 }, "D63A35", { 0, 0, -90 }), -- Kapsel bok
	c("UpperTorso", "walec", { 0.232, 0.051 }, { 0.781, -0.231, 0.173 }, "3A6FD0", { 0, 0, -90 }), -- Kapsel bok
	c("LowerTorso", "blok", { 1.546, 0.342, 1.101 }, { 0, 0.069, -0.064 }, "4A4955"), -- Siatka dol
	c("LowerTorso", "walec", { 0.231, 0.05, 0.214 }, { 0.519, 0.005, -0.637 }, "3E9A45", { -90, 0, 0 }), -- Kapsel dol
	c("LowerTorso", "walec", { 0.231, 0.05, 0.214 }, { 0.173, 0.005, -0.637 }, "E9C23A", { -90, 0, 0 }), -- Kapsel dol
	c("LowerTorso", "walec", { 0.231, 0.05, 0.214 }, { -0.173, 0.005, -0.637 }, "D63A35", { -90, 0, 0 }), -- Kapsel dol
	c("LowerTorso", "walec", { 0.231, 0.05, 0.214 }, { -0.519, 0.005, -0.637 }, "3A6FD0", { -90, 0, 0 }), -- Kapsel dol
} }
P.kot_rycerz_targowy_pas = { nazwa = "Harness Belt", nazwa_pl = "Pas z Uprzęży", slot = "Belt", klasa = "wojownik", zestaw = "targowy", czesci = {
	c("LowerTorso", "blok", { 1.731, 0.171, 0.089 }, { 0, 0.091, -0.693 }, "8C5631"), -- Pas przod
	c("LowerTorso", "blok", { 1.731, 0.171, 0.089 }, { 0, 0.091, 0.564 }, "8C5631"), -- Pas tyl
	c("LowerTorso", "blok", { 0.092, 0.171, 1.17 }, { -0.819, 0.091, -0.064 }, "8C5631"), -- Pas bok L
	c("LowerTorso", "blok", { 0.092, 0.171, 1.17 }, { 0.819, 0.091, -0.064 }, "8C5631"), -- Pas bok P
	c("LowerTorso", "blok", { 0.3, 0.235, 0.056 }, { 0.058, 0.091, -0.76 }, "C9A13A", nil, "Metal"), -- Klamra
	c("LowerTorso", "blok", { 0.15, 0.118, 0.033 }, { 0.058, 0.091, -0.782 }, "5A361D"), -- Klamra srodek
	c("LowerTorso", "walec", { 0.254, 0.056, 0.235 }, { 0.577, 0.091, -0.771 }, "C9A13A", { -90, 0, 0 }, "Metal"), -- Kolko
	c("LowerTorso", "walec", { 0.127, 0.045, 0.118 }, { 0.577, 0.091, -0.787 }, "5A361D", { -90, 0, 0 }), -- Kolko srodek
	c("LowerTorso", "walec", { 0.254, 0.056, 0.235 }, { -0.369, 0.091, -0.771 }, "C9A13A", { -90, 0, 0 }, "Metal"), -- Kolko
	c("LowerTorso", "walec", { 0.127, 0.045, 0.118 }, { -0.369, 0.091, -0.787 }, "5A361D", { -90, 0, 0 }), -- Kolko srodek
	c("LowerTorso", "walec", { 0.24, 0.058 }, { -0.888, 0.091, -0.064 }, "C9A13A", { 0, 0, -90 }, "Metal"), -- Kolko bok
	c("LowerTorso", "walec", { 0.24, 0.058 }, { 0.888, 0.091, -0.064 }, "C9A13A", { 0, 0, -90 }, "Metal"), -- Kolko bok
	c("LowerTorso", "walec", { 0.068, 0.085 }, { -0.369, -0.059, -0.793 }, "C9A13A", nil, "Metal"), -- Dzwonek ucho
	c("LowerTorso", "kula", { 0.196, 0.171, 0.189 }, { -0.369, -0.176, -0.793 }, "C9A13A", nil, "Metal"), -- Dzwonek
	c("LowerTorso", "blok", { 0.219, 0.043, 0.211 }, { -0.369, -0.251, -0.793 }, "9A7A22", nil, "Metal"), -- Dzwonek brzeg
} }
P.kot_rycerz_targowy_rekawice = { nazwa = "Gardening Gloves", nazwa_pl = "Rękawice Ogrodnika", slot = "Gloves", klasa = "wojownik", zestaw = "targowy", zakrywa = { "LeftHand", "RightHand" }, czesci = {
	c("LeftHand", "blok", { 0.521, 0.356, 0.518 }, { 0, -0.08, 0.006 }, "DACEB1"), -- Rekawica
	c("LeftHand", "blok", { 0.46, 0.119, 0.241 }, { 0, -0.234, -0.163 }, "B8AA8A"), -- Palce
	c("LeftHand", "blok", { 0.581, 0.166, 0.578 }, { 0, 0.158, 0.006 }, "4E8A3A"), -- Mankiet
	c("LeftHand", "blok", { 0.121, 0.095, 0.024 }, { -0.097, -0.128, -0.265 }, "6B4A2E"), -- Plama 0
	c("LeftHand", "blok", { 0.121, 0.095, 0.024 }, { 0.121, -0.009, -0.265 }, "6B4A2E"), -- Plama 1
	c("LeftHand", "blok", { 0.024, 0.095, 0.121 }, { -0.272, -0.163, 0.066 }, "6B4A2E"), -- Plama 2
	c("LeftHand", "blok", { 0.036, 0.19, 0.036 }, { -0.145, 0.336, -0.114 }, "6CC04A"), -- Kielek
	c("LeftHand", "kula", { 0.121, 0.06, 0.072 }, { -0.218, 0.431, -0.114 }, "6CC04A", { 0, 0, -25 }), -- Listek
	c("LeftHand", "kula", { 0.121, 0.06, 0.072 }, { -0.073, 0.431, -0.114 }, "6CC04A", { 0, 0, 25 }), -- Listek
	c("RightHand", "blok", { 0.521, 0.356, 0.518 }, { 0, -0.08, 0.006 }, "DACEB1"), -- Rekawica
	c("RightHand", "blok", { 0.46, 0.119, 0.241 }, { 0, -0.234, -0.163 }, "B8AA8A"), -- Palce
	c("RightHand", "blok", { 0.581, 0.166, 0.578 }, { 0, 0.158, 0.006 }, "4E8A3A"), -- Mankiet
	c("RightHand", "blok", { 0.121, 0.095, 0.024 }, { -0.097, -0.128, -0.265 }, "6B4A2E"), -- Plama 0
	c("RightHand", "blok", { 0.121, 0.095, 0.024 }, { 0.121, -0.009, -0.265 }, "6B4A2E"), -- Plama 1
	c("RightHand", "blok", { 0.024, 0.095, 0.121 }, { 0.272, -0.163, 0.066 }, "6B4A2E"), -- Plama 2
} }
P.kot_rycerz_targowy_buty = { nazwa = "Horseshoe Clogs", nazwa_pl = "Trepy z Podkową", slot = "Boots", klasa = "wojownik", zestaw = "targowy", zakrywa = { "LeftFoot", "RightFoot" }, czesci = {
	c("LeftFoot", "blok", { 0.58, 0.269, 0.713 }, { 0, 0.037, -0.017 }, "B07A44"), -- Trep
	c("LeftFoot", "blok", { 0.5, 0.073, 0.199 }, { 0, -0.079, 0.232 }, "8A5C30"), -- Trep obcas
	c("LeftFoot", "blok", { 0.6, 0.049, 0.497 }, { 0, 0.177, 0.099 }, "8A5C30"), -- Brzeg trepa
	c("LeftFoot", "blok", { 0.52, 0.215, 0.311 }, { 0, 0.05, -0.496 }, "B07A44", { 16, 0, 0 }), -- Czubek
	c("LeftFoot", "blok", { 0.32, 0.131, 0.159 }, { 0, 0.14, -0.659 }, "B07A44", { 38, 0, 0 }), -- Czubek nos
	c("LeftFoot", "blok", { 0.07, 0.048, 0.208 }, { 0.15, 0.163, -0.449 }, "A9B3C4", { 16, 0, 0 }, "Metal"), -- Podkowa ramie
	c("LeftFoot", "blok", { 0.07, 0.048, 0.208 }, { -0.15, 0.163, -0.449 }, "A9B3C4", { 16, 0, 0 }, "Metal"), -- Podkowa ramie
	c("LeftFoot", "blok", { 0.37, 0.048, 0.061 }, { 0, 0.21, -0.56 }, "A9B3C4", { 16, 0, 0 }, "Metal"), -- Podkowa luk
	c("RightFoot", "blok", { 0.58, 0.269, 0.713 }, { 0, 0.037, -0.017 }, "B07A44"), -- Trep
	c("RightFoot", "blok", { 0.5, 0.073, 0.199 }, { 0, -0.079, 0.232 }, "8A5C30"), -- Trep obcas
	c("RightFoot", "blok", { 0.6, 0.049, 0.497 }, { 0, 0.177, 0.099 }, "8A5C30"), -- Brzeg trepa
	c("RightFoot", "blok", { 0.52, 0.215, 0.311 }, { 0, 0.05, -0.496 }, "B07A44", { 16, 0, 0 }), -- Czubek
	c("RightFoot", "blok", { 0.32, 0.131, 0.159 }, { 0, 0.14, -0.659 }, "B07A44", { 38, 0, 0 }), -- Czubek nos
	c("RightFoot", "blok", { 0.07, 0.048, 0.208 }, { 0.15, 0.163, -0.449 }, "A9B3C4", { 16, 0, 0 }, "Metal"), -- Podkowa ramie
	c("RightFoot", "blok", { 0.07, 0.048, 0.208 }, { -0.15, 0.163, -0.449 }, "A9B3C4", { 16, 0, 0 }, "Metal"), -- Podkowa ramie
	c("RightFoot", "blok", { 0.37, 0.048, 0.061 }, { 0, 0.21, -0.56 }, "A9B3C4", { 16, 0, 0 }, "Metal"), -- Podkowa luk
} }
P.kot_rycerz_kuchenny_helm = { nazwa = "Bucket Helmet", nazwa_pl = "Kask z Kubła", slot = "Helmet", klasa = "wojownik", zestaw = "kuchenny", uszy = { kolor = "A9B3C4", srodek = "878F9D" }, ukrywa = WLOSY_HELMU, czesci = {
	c("Head", "blok", { 2.13, 0.083, 0.99 }, { 0, 0.598, -0.019 }, "D3DBE7", { 4, 0, 0 }, "Metal"), -- Brzeg
	c("Head", "blok", { 1.181, 0.083, 1.981 }, { 0, 0.598, -0.019 }, "D3DBE7", { 4, 0, 0 }, "Metal"), -- Brzeg
	c("Head", "walec", { 0.97, 0.083 }, { -0.591, 0.635, -0.513 }, "D3DBE7", { 4, 0, 0 }, "Metal"), -- Brzeg rog
	c("Head", "walec", { 0.97, 0.083 }, { -0.591, 0.561, 0.475 }, "D3DBE7", { 4, 0, 0 }, "Metal"), -- Brzeg rog
	c("Head", "walec", { 0.97, 0.083 }, { 0.591, 0.635, -0.513 }, "D3DBE7", { 4, 0, 0 }, "Metal"), -- Brzeg rog
	c("Head", "walec", { 0.97, 0.083 }, { 0.591, 0.561, 0.475 }, "D3DBE7", { 4, 0, 0 }, "Metal"), -- Brzeg rog
	c("Head", "blok", { 2.046, 0.338, 0.968 }, { 0, 0.808, -0.006 }, "A9B3C4", { 4, 0, 0 }, "Metal"), -- Kubel
	c("Head", "blok", { 1.16, 0.338, 1.893 }, { 0, 0.808, -0.006 }, "A9B3C4", { 4, 0, 0 }, "Metal"), -- Kubel
	c("Head", "walec", { 0.905, 0.338 }, { -0.58, 0.844, -0.488 }, "A9B3C4", { 4, 0, 0 }, "Metal"), -- Kubel rog
	c("Head", "walec", { 0.905, 0.338 }, { -0.58, 0.772, 0.477 }, "A9B3C4", { 4, 0, 0 }, "Metal"), -- Kubel rog
	c("Head", "walec", { 0.905, 0.338 }, { 0.58, 0.844, -0.488 }, "A9B3C4", { 4, 0, 0 }, "Metal"), -- Kubel rog
	c("Head", "walec", { 0.905, 0.338 }, { 0.58, 0.772, 0.477 }, "A9B3C4", { 4, 0, 0 }, "Metal"), -- Kubel rog
	c("Head", "walec", { 2.025, 0.04, 1.869 }, { 0, 0.965, 0.006 }, "8592A8", { 4, 0, 0 }, "Metal"), -- Przetloczenie 0
	c("Head", "walec", { 1.983, 0.2, 1.825 }, { 0, 1.065, 0.013 }, "A9B3C4", { 4, 0, 0 }, "Metal"), -- Kubel srodek
	c("Head", "walec", { 1.961, 0.04, 1.803 }, { 0, 1.169, 0.021 }, "8592A8", { 4, 0, 0 }, "Metal"), -- Przetloczenie 1
	c("Head", "walec", { 1.877, 0.2, 1.715 }, { 0, 1.269, 0.029 }, "A9B3C4", { 4, 0, 0 }, "Metal"), -- Kubel gora
	c("Head", "walec", { 1.898, 0.05, 1.737 }, { 0, 1.384, 0.038 }, "D3DBE7", { 4, 0, 0 }, "Metal"), -- Kubel dno brzeg
	c("Head", "walec", { 1.687, 0.03, 1.517 }, { 0, 1.409, 0.04 }, "8592A8", { 4, 0, 0 }, "Metal"), -- Kubel dno
	c("Head", "walec", { 0.306, 0.033, 0.284 }, { -0.359, 0.858, -0.951 }, "4F596E", { -86, 0, 0 }, "Metal"), -- Dziura ramka
	c("Head", "walec", { 0.232, 0.033, 0.213 }, { -0.359, 0.859, -0.957 }, "2B2018", { -86, 0, 0 }), -- Dziura
	c("Head", "walec", { 0.306, 0.033, 0.284 }, { 0.359, 0.858, -0.951 }, "4F596E", { -86, 0, 0 }, "Metal"), -- Dziura ramka
	c("Head", "walec", { 0.232, 0.033, 0.213 }, { 0.359, 0.859, -0.957 }, "2B2018", { -86, 0, 0 }), -- Dziura
	c("Head", "walec", { 0.213, 0.022, 0.12 }, { -0.441, 1.327, -0.726 }, "4F596E", { -86, 0, 24.99 }, "Metal"), -- Wgniecenie
	c("Head", "walec", { 0.173, 0.022, 0.1 }, { 0.759, 1.022, 0.599 }, "4F596E", { -86, 0, -133.54 }, "Metal"), -- Wgniecenie
	c("Head", "walec", { 0.194, 0.032, 0.142 }, { 0.893, 0.836, -0.816 }, "B0683A", { -86, 0, -45 }), -- Rdza
	c("Head", "walec", { 0.128, 0.027, 0.09 }, { 0.637, 1.124, -0.683 }, "B0683A", { -86, 0, -36.53 }), -- Rdza
	c("Head", "blok", { 0.063, 0.296, 0.044 }, { 0, 0.715, 0.953 }, "8592A8", { 4, 0, 0 }, "Metal"), -- Szew
	c("Head", "blok", { 0.063, 0.2, 0.044 }, { 0, 1.006, 0.93 }, "8592A8", { 4, 0, 0 }, "Metal"), -- Szew gora
	c("Head", "blok", { 0.28, 0.032, 0.17 }, { -0.737, 1.108, -0.596 }, "9EA6B4", { -86, 0, 44.44 }, "Metal"), -- Lata
	c("Head", "walec", { 0.048, 0.032, 0.045 }, { -0.676, 1.169, -0.684 }, "4F596E", { -86, 0, 44.44 }, "Metal"), -- Nit laty
	c("Head", "walec", { 0.048, 0.032, 0.045 }, { -0.827, 1.159, -0.53 }, "4F596E", { -86, 0, 44.44 }, "Metal"), -- Nit laty
	c("Head", "walec", { 0.176, 0.042, 0.189 }, { -1.023, 0.752, -0.009 }, "4F596E", { -86, 0, 90 }, "Metal"), -- Ucho kabla
	c("Head", "walec", { 0.066, 0.032, 0.071 }, { -1.044, 0.752, -0.009 }, "D3DBE7", { -86, 0, 90 }, "Metal"), -- Nit kabla
	c("Head", "blok", { 0.042, 0.046, 0.967 }, { -1.065, 0.481, 0.436 }, "4F596E", { 32, 0, 0 }, "Metal"), -- Kablak bok
	c("Head", "walec", { 0.176, 0.042, 0.189 }, { 1.023, 0.752, -0.009 }, "4F596E", { -86, 0, -90 }, "Metal"), -- Ucho kabla
	c("Head", "walec", { 0.066, 0.032, 0.071 }, { 1.044, 0.752, -0.009 }, "D3DBE7", { -86, 0, -90 }, "Metal"), -- Nit kabla
	c("Head", "blok", { 0.042, 0.046, 0.967 }, { 1.065, 0.481, 0.436 }, "4F596E", { 32, 0, 0 }, "Metal"), -- Kablak bok
	c("Head", "blok", { 2.13, 0.047, 0.044 }, { 0, 0.21, 0.882 }, "4F596E", { 4, 0, 0 }, "Metal"), -- Kablak tyl
	c("Head", "walec", { 0.118, 0.527, 0.11 }, { 0, 0.21, 0.882 }, "9A6A3C", { 4, 0, -90 }), -- Uchwyt kablaka
} }
P.kot_rycerz_kuchenny_zbroja = { nazwa = "Frying Pan Breastplate", nazwa_pl = "Napierśnik z Patelni", slot = "Chest", klasa = "wojownik", zestaw = "kuchenny", czesci = {
	c("UpperTorso", "walec", { 0.769, 0.143 }, { -0.374, -0.05, -0.654 }, "4A4750", { -90, 0, 0 }, "Metal"), -- Patelnia
	c("UpperTorso", "walec", { 0.588, 0.036 }, { -0.374, -0.05, -0.732 }, "77737D", { -90, 0, 0 }, "Metal"), -- Patelnia dno
	c("UpperTorso", "blok", { 0.159, 0.113, 0.024 }, { -0.283, 0.063, -0.756 }, "B0683A"), -- Rdza
	c("UpperTorso", "blok", { 0.113, 0.294, 0.083 }, { -0.672, 0.313, -0.714 }, "4A4750", { 0, 0, 42 }, "Metal"), -- Trzonek
	c("UpperTorso", "blok", { 0.045, 0.079, 0.024 }, { -0.718, 0.364, -0.758 }, "2B2018", { 0, 0, 42 }), -- Trzonek otwor
	c("UpperTorso", "walec", { 0.769, 0.143 }, { 0.374, -0.05, -0.654 }, "4A4750", { -90, 0, 0 }, "Metal"), -- Patelnia
	c("UpperTorso", "walec", { 0.588, 0.036 }, { 0.374, -0.05, -0.732 }, "77737D", { -90, 0, 0 }, "Metal"), -- Patelnia dno
	c("UpperTorso", "blok", { 0.159, 0.113, 0.024 }, { 0.283, 0.063, -0.756 }, "B0683A"), -- Rdza
	c("UpperTorso", "blok", { 0.113, 0.294, 0.083 }, { 0.672, 0.313, -0.714 }, "4A4750", { 0, 0, -42 }, "Metal"), -- Trzonek
	c("UpperTorso", "blok", { 0.045, 0.079, 0.024 }, { 0.718, 0.364, -0.758 }, "2B2018", { 0, 0, -42 }), -- Trzonek otwor
	c("UpperTorso", "blok", { 1.585, 0.068, 0.071 }, { 0, -0.028, -0.75 }, "D8B26A"), -- Sznur przod
	c("UpperTorso", "blok", { 1.585, 0.068, 0.071 }, { 0, -0.028, 0.738 }, "D8B26A"), -- Sznur tyl
	c("UpperTorso", "blok", { 0.068, 0.068, 1.418 }, { -0.759, -0.028, -0.006 }, "D8B26A"), -- Sznur bok L
	c("UpperTorso", "blok", { 0.068, 0.068, 1.418 }, { 0.759, -0.028, -0.006 }, "D8B26A"), -- Sznur bok P
	c("UpperTorso", "blok", { 1.415, 0.068, 0.071 }, { 0, -0.152, -0.797 }, "A88645"), -- Sznur drugi zwoj
} }
P.kot_rycerz_kuchenny_pas = { nazwa = "Well Chain Belt", nazwa_pl = "Pas z Łańcucha Studni", slot = "Belt", klasa = "wojownik", zestaw = "kuchenny", czesci = {
	c("LowerTorso", "blok", { 1.708, 0.064, 0.056 }, { 0, 0.101, -0.687 }, "8A4A22"), -- Lancuch spod przod
	c("LowerTorso", "blok", { 1.708, 0.064, 0.056 }, { 0, 0.101, 0.559 }, "8A4A22"), -- Lancuch spod tyl
	c("LowerTorso", "blok", { 0.058, 0.064, 1.193 }, { -0.825, 0.101, -0.064 }, "8A4A22"), -- Lancuch spod bok L
	c("LowerTorso", "blok", { 0.058, 0.064, 1.193 }, { 0.825, 0.101, -0.064 }, "8A4A22"), -- Lancuch spod bok P
	c("LowerTorso", "blok", { 0.231, 0.118, 0.056 }, { 0.692, 0.101, -0.737 }, "8A4A22", nil, "Metal"), -- Ogniwo
	c("LowerTorso", "blok", { 0.069, 0.128, 0.134 }, { 0.462, 0.101, -0.737 }, "B0683A", nil, "Metal"), -- Ogniwo bokiem
	c("LowerTorso", "blok", { 0.231, 0.118, 0.056 }, { 0.231, 0.101, -0.737 }, "8A4A22", nil, "Metal"), -- Ogniwo
	c("LowerTorso", "blok", { 0.069, 0.128, 0.134 }, { 0, 0.101, -0.737 }, "B0683A", nil, "Metal"), -- Ogniwo bokiem
	c("LowerTorso", "blok", { 0.231, 0.118, 0.056 }, { -0.231, 0.101, -0.737 }, "8A4A22", nil, "Metal"), -- Ogniwo
	c("LowerTorso", "blok", { 0.069, 0.128, 0.134 }, { -0.462, 0.101, -0.737 }, "B0683A", nil, "Metal"), -- Ogniwo bokiem
	c("LowerTorso", "blok", { 0.231, 0.118, 0.056 }, { -0.692, 0.101, -0.737 }, "8A4A22", nil, "Metal"), -- Ogniwo
	c("LowerTorso", "blok", { 0.058, 0.118, 0.223 }, { -0.865, 0.101, -0.342 }, "8A4A22", nil, "Metal"), -- Ogniwo boku
	c("LowerTorso", "blok", { 0.058, 0.118, 0.223 }, { -0.865, 0.101, 0.103 }, "8A4A22", nil, "Metal"), -- Ogniwo boku
	c("LowerTorso", "blok", { 0.058, 0.118, 0.223 }, { 0.865, 0.101, -0.342 }, "8A4A22", nil, "Metal"), -- Ogniwo boku
	c("LowerTorso", "blok", { 0.058, 0.118, 0.223 }, { 0.865, 0.101, 0.103 }, "8A4A22", nil, "Metal"), -- Ogniwo boku
	c("LowerTorso", "blok", { 0.058, 0.139, 0.111 }, { -0.346, -0.027, -0.771 }, "B0683A", nil, "Metal"), -- Ogniwo wiaderka
	c("LowerTorso", "blok", { 0.254, 0.043, 0.045 }, { -0.346, -0.123, -0.793 }, "4F596E", nil, "Metal"), -- Kablak wiaderka
	c("LowerTorso", "walec", { 0.277, 0.235, 0.223 }, { -0.346, -0.262, -0.804 }, "9EA6B4", nil, "Metal"), -- Wiaderko
	c("LowerTorso", "walec", { 0.312, 0.032, 0.256 }, { -0.346, -0.15, -0.804 }, "D3DBE7", nil, "Metal"), -- Wiaderko brzeg
} }
P.kot_rycerz_kuchenny_rekawice = { nazwa = "Chain Mittens", nazwa_pl = "Mitenki z Łańcucha", slot = "Gloves", klasa = "wojownik", zestaw = "kuchenny", zakrywa = { "LeftHand", "RightHand" }, czesci = {
	c("LeftHand", "blok", { 0.533, 0.404, 0.554 }, { 0, -0.092, -0.018 }, "D08A3E"), -- Mitenka
	c("LeftHand", "blok", { 0.145, 0.202, 0.181 }, { 0.242, -0.009, -0.139 }, "D08A3E"), -- Kciuk
	c("LeftHand", "blok", { 0.569, 0.154, 0.566 }, { 0, 0.158, 0.006 }, "A9672A"), -- Sciagacz
	c("LeftHand", "blok", { 0.03, 0.143, 0.024 }, { 0.121, 0.158, -0.283 }, "D08A3E"), -- Prazek
	c("LeftHand", "blok", { 0.03, 0.143, 0.024 }, { 0, 0.158, -0.283 }, "D08A3E"), -- Prazek
	c("LeftHand", "blok", { 0.03, 0.143, 0.024 }, { -0.121, 0.158, -0.283 }, "D08A3E"), -- Prazek
	c("LeftHand", "blok", { 0.217, 0.072, 0.036 }, { 0.104, 0.066, -0.301 }, "A9B3C4", { 0, 0, -35 }, "Metal"), -- Blaszka
	c("LeftHand", "blok", { 0.217, 0.072, 0.036 }, { -0.104, -0.226, -0.301 }, "A9B3C4", { 0, 0, -35 }, "Metal"), -- Blaszka
	c("LeftHand", "blok", { 0.06, 0.108, 0.042 }, { -0.049, -0.148, -0.307 }, "4F596E", { 0, 0, -35 }, "Metal"), -- Ogniwo
	c("LeftHand", "blok", { 0.036, 0.108, 0.06 }, { 0, -0.08, -0.307 }, "4F596E", { 0, 0, -35 }, "Metal"), -- Ogniwo
	c("LeftHand", "blok", { 0.06, 0.108, 0.042 }, { 0.049, -0.012, -0.307 }, "4F596E", { 0, 0, -35 }, "Metal"), -- Ogniwo
	c("RightHand", "blok", { 0.533, 0.404, 0.554 }, { 0, -0.092, -0.018 }, "D08A3E"), -- Mitenka
	c("RightHand", "blok", { 0.145, 0.202, 0.181 }, { -0.242, -0.009, -0.139 }, "D08A3E"), -- Kciuk
	c("RightHand", "blok", { 0.569, 0.154, 0.566 }, { 0, 0.158, 0.006 }, "A9672A"), -- Sciagacz
	c("RightHand", "blok", { 0.03, 0.143, 0.024 }, { 0.121, 0.158, -0.283 }, "D08A3E"), -- Prazek
	c("RightHand", "blok", { 0.03, 0.143, 0.024 }, { 0, 0.158, -0.283 }, "D08A3E"), -- Prazek
	c("RightHand", "blok", { 0.03, 0.143, 0.024 }, { -0.121, 0.158, -0.283 }, "D08A3E"), -- Prazek
	c("RightHand", "blok", { 0.217, 0.072, 0.036 }, { -0.104, 0.066, -0.301 }, "A9B3C4", { 0, 0, 35 }, "Metal"), -- Blaszka
	c("RightHand", "blok", { 0.217, 0.072, 0.036 }, { 0.104, -0.226, -0.301 }, "A9B3C4", { 0, 0, 35 }, "Metal"), -- Blaszka
	c("RightHand", "blok", { 0.06, 0.108, 0.042 }, { 0.049, -0.148, -0.307 }, "4F596E", { 0, 0, 35 }, "Metal"), -- Ogniwo
	c("RightHand", "blok", { 0.036, 0.108, 0.06 }, { 0, -0.08, -0.307 }, "4F596E", { 0, 0, 35 }, "Metal"), -- Ogniwo
	c("RightHand", "blok", { 0.06, 0.108, 0.042 }, { -0.049, -0.012, -0.307 }, "4F596E", { 0, 0, 35 }, "Metal"), -- Ogniwo
} }
P.kot_rycerz_kuchenny_buty = { nazwa = "Armored Slippers", nazwa_pl = "Kapcie Pancerne", slot = "Boots", klasa = "wojownik", zestaw = "kuchenny", zakrywa = { "LeftFoot", "RightFoot" }, czesci = {
	c("LeftFoot", "blok", { 0.6, 0.244, 0.929 }, { 0, 0.018, -0.133 }, "D9A867"), -- Kapec
	c("LeftFoot", "blok", { 0.6, 0.061, 0.929 }, { 0, -0.086, -0.133 }, "6A4526"), -- Podeszwa
	c("LeftFoot", "blok", { 0.64, 0.086, 0.464 }, { 0, 0.147, 0.116 }, "EBC88E"), -- Futerko
	c("LeftFoot", "blok", { 0.64, 0.098, 0.182 }, { 0, 0.122, -0.241 }, "A9B3C4", nil, "Metal"), -- Opaska
	c("LeftFoot", "blok", { 0.64, 0.098, 0.166 }, { 0, 0.073, -0.481 }, "A9B3C4", nil, "Metal"), -- Opaska czubka
	c("LeftFoot", "blok", { 0.048, 0.037, 0.437 }, { 0, 0.177, -0.357 }, "D8B26A", { 0, 30, 0 }), -- Sznurek
	c("LeftFoot", "blok", { 0.048, 0.037, 0.437 }, { 0, 0.177, -0.357 }, "D8B26A", { 0, -30, 0 }), -- Sznurek
	c("RightFoot", "blok", { 0.6, 0.244, 0.929 }, { 0, 0.018, -0.133 }, "D9A867"), -- Kapec
	c("RightFoot", "blok", { 0.6, 0.061, 0.929 }, { 0, -0.086, -0.133 }, "6A4526"), -- Podeszwa
	c("RightFoot", "blok", { 0.64, 0.086, 0.464 }, { 0, 0.147, 0.116 }, "EBC88E"), -- Futerko
	c("RightFoot", "blok", { 0.64, 0.098, 0.182 }, { 0, 0.122, -0.241 }, "A9B3C4", nil, "Metal"), -- Opaska
	c("RightFoot", "blok", { 0.64, 0.098, 0.166 }, { 0, 0.073, -0.481 }, "A9B3C4", nil, "Metal"), -- Opaska czubka
	c("RightFoot", "blok", { 0.048, 0.037, 0.437 }, { 0, 0.177, -0.357 }, "D8B26A", { 0, 30, 0 }), -- Sznurek
	c("RightFoot", "blok", { 0.048, 0.037, 0.437 }, { 0, 0.177, -0.357 }, "D8B26A", { 0, -30, 0 }), -- Sznurek
} }
P.kot_rycerz_mleczarz_helm = { nazwa = "Milk Churn Helmet", nazwa_pl = "Hełm z Bańki na Mleko", slot = "Helmet", klasa = "wojownik", zestaw = "mleczarz", uszy = { kolor = "A9B3C4", srodek = "878F9D" }, ukrywa = WLOSY_HELMU, czesci = {
	c("Head", "blok", { 2.109, 0.095, 0.99 }, { 0, 0.603, 0 }, "8592A8", nil, "Metal"), -- Podstawa
	c("Head", "blok", { 1.181, 0.095, 1.958 }, { 0, 0.603, 0 }, "8592A8", nil, "Metal"), -- Podstawa
	c("Head", "walec", { 0.948, 0.095 }, { -0.591, 0.603, -0.495 }, "8592A8", nil, "Metal"), -- Podstawa rog
	c("Head", "walec", { 0.948, 0.095 }, { -0.591, 0.603, 0.495 }, "8592A8", nil, "Metal"), -- Podstawa rog
	c("Head", "walec", { 0.948, 0.095 }, { 0.591, 0.603, -0.495 }, "8592A8", nil, "Metal"), -- Podstawa rog
	c("Head", "walec", { 0.948, 0.095 }, { 0.591, 0.603, 0.495 }, "8592A8", nil, "Metal"), -- Podstawa rog
	c("Head", "blok", { 2.046, 0.279, 0.968 }, { 0, 0.79, 0 }, "A9B3C4", nil, "Metal"), -- Banka
	c("Head", "blok", { 1.16, 0.279, 1.892 }, { 0, 0.79, 0 }, "A9B3C4", nil, "Metal"), -- Banka
	c("Head", "walec", { 0.905, 0.279 }, { -0.58, 0.79, -0.484 }, "A9B3C4", nil, "Metal"), -- Banka rog
	c("Head", "walec", { 0.905, 0.279 }, { -0.58, 0.79, 0.484 }, "A9B3C4", nil, "Metal"), -- Banka rog
	c("Head", "walec", { 0.905, 0.279 }, { 0.58, 0.79, -0.484 }, "A9B3C4", nil, "Metal"), -- Banka rog
	c("Head", "walec", { 0.905, 0.279 }, { 0.58, 0.79, 0.484 }, "A9B3C4", nil, "Metal"), -- Banka rog
	c("Head", "walec", { 2.025, 0.04, 1.87 }, { 0, 0.935, 0 }, "8592A8", nil, "Metal"), -- Obrecz 0
	c("Head", "walec", { 2.025, 0.04, 1.87 }, { 0, 1.175, 0 }, "8592A8", nil, "Metal"), -- Obrecz 1
	c("Head", "walec", { 2.004, 0.24, 1.848 }, { 0, 1.055, 0 }, "A9B3C4", nil, "Metal"), -- Banka gora
	c("Head", "kula", { 2.004, 0.6, 1.848 }, { 0, 1.175, 0 }, "A9B3C4", nil, "Metal"), -- Ramiona banki
	c("Head", "walec", { 0.759, 0.34, 0.704 }, { 0, 1.51, 0 }, "A9B3C4", nil, "Metal"), -- Szyjka
	c("Head", "walec", { 0.861, 0.05 }, { 0, 1.45, 0 }, "8592A8", nil, "Metal"), -- Kolnierz
	c("Head", "walec", { 1.012, 0.08, 0.946 }, { 0, 1.7, 0 }, "8592A8", nil, "Metal"), -- Pokrywka brzeg
	c("Head", "kula", { 0.865, 0.2, 0.814 }, { 0, 1.74, 0 }, "D3DBE7", nil, "Metal"), -- Pokrywka
	c("Head", "blok", { 0.053, 0.1, 0.066 }, { 0.137, 1.85, 0 }, "4F596E", nil, "Metal"), -- Kablaczek slupek
	c("Head", "blok", { 0.053, 0.1, 0.066 }, { -0.137, 1.85, 0 }, "4F596E", nil, "Metal"), -- Kablaczek slupek
	c("Head", "blok", { 0.337, 0.05, 0.077 }, { 0, 1.91, 0 }, "4F596E", nil, "Metal"), -- Kablaczek
	c("Head", "blok", { 1.002, 0.13, 0.033 }, { 0, 0.805, -0.948 }, "2B2018"), -- Wizjer
	c("Head", "blok", { 1.086, 0.035, 0.033 }, { 0, 0.885, -0.952 }, "D3DBE7", nil, "Metal"), -- Ramka wizjera
	c("Head", "blok", { 1.086, 0.041, 0.033 }, { 0, 0.722, -0.952 }, "D3DBE7", nil, "Metal"), -- Ramka wizjera
	c("Head", "blok", { 0.148, 0.3, 0.044 }, { 0, 1.04, -0.941 }, "D3DBE7", nil, "Metal"), -- Listwa
	c("Head", "walec", { 0.062, 0.033 }, { 0, 0.97, -0.963 }, "4F596E", { -90, 0, 0 }, "Metal"), -- Nit
	c("Head", "walec", { 0.062, 0.033 }, { 0, 1.11, -0.963 }, "4F596E", { -90, 0, 0 }, "Metal"), -- Nit
	c("Head", "walec", { 0.062, 0.033 }, { 0.496, 0.885, -0.968 }, "4F596E", { -90, 0, 0 }, "Metal"), -- Nit
	c("Head", "walec", { 0.062, 0.033 }, { -0.496, 0.885, -0.968 }, "4F596E", { -90, 0, 0 }, "Metal"), -- Nit
	c("Head", "walec", { 0.053, 0.033, 0.05 }, { 0.501, 1, -0.8 }, "2B2018", { -90, 0, -27.04 }), -- Otwor oddechowy
	c("Head", "walec", { 0.053, 0.033, 0.05 }, { 0.617, 1.09, -0.728 }, "2B2018", { -90, 0, -34.64 }), -- Otwor oddechowy
	c("Head", "walec", { 0.051, 0.033 }, { 0.375, 1.09, -0.857 }, "2B2018", { -90, 0, -19.66 }), -- Otwor oddechowy
	c("Head", "walec", { 0.071, 0.169, 0.066 }, { -1.097, 0.692, 0 }, "D3DBE7", { 0, 0, -90 }, "Metal"), -- Uchwyt ramie
	c("Head", "walec", { 0.06, 0.169, 0.066 }, { -1.097, 0.9, 0 }, "D3DBE7", { 0, 0, -90 }, "Metal"), -- Uchwyt ramie
	c("Head", "walec", { 0.075, 0.295 }, { -1.181, 0.792, 0 }, "D3DBE7", nil, "Metal"), -- Uchwyt
	c("Head", "walec", { 0.071, 0.169, 0.066 }, { 1.097, 0.692, 0 }, "D3DBE7", { 0, 0, -90 }, "Metal"), -- Uchwyt ramie
	c("Head", "walec", { 0.06, 0.169, 0.066 }, { 1.097, 0.9, 0 }, "D3DBE7", { 0, 0, -90 }, "Metal"), -- Uchwyt ramie
	c("Head", "walec", { 0.075, 0.295 }, { 1.181, 0.792, 0 }, "D3DBE7", nil, "Metal"), -- Uchwyt
	c("Head", "walec", { 0.086, 0.022, 0.2 }, { -0.617, 1.055, -0.728 }, "D3DBE7", { -90, 0, 34.64 }, "Metal"), -- Blysk
	c("Head", "walec", { 0.086, 0.022, 0.237 }, { -0.893, 0.787, -0.811 }, "D3DBE7", { -90, 0, 45 }, "Metal"), -- Blysk
} }
P.kot_rycerz_mleczarz_zbroja = { nazwa = "Granny's Gambeson", nazwa_pl = "Przeszywanica Babci", slot = "Chest", klasa = "wojownik", zestaw = "mleczarz", zakrywa = { "LowerTorso", "UpperTorso" }, czesci = {
	c("UpperTorso", "blok", { 1.54, 0.971, 1.202 }, { 0, -0.005, -0.006 }, "F3E6CC"), -- Kamizelka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { 0.498, 0.221, -0.625 }, "E58AA8"), -- Latka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { 0.17, 0.221, -0.625 }, "F0CB55"), -- Latka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { -0.193, 0.221, -0.625 }, "7DBA6A"), -- Latka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { -0.51, 0.221, -0.625 }, "6E9BD8"), -- Latka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { 0.498, -0.073, -0.625 }, "6E9BD8"), -- Latka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { 0.17, -0.073, -0.625 }, "F3E6CC"), -- Latka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { -0.193, -0.073, -0.625 }, "B48AD0"), -- Latka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { -0.51, -0.073, -0.625 }, "D45B5B"), -- Latka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { 0.498, -0.344, -0.625 }, "D45B5B"), -- Latka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { 0.17, -0.344, -0.625 }, "E58AA8"), -- Latka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { -0.193, -0.344, -0.625 }, "F0CB55"), -- Latka
	c("UpperTorso", "blok", { 0.306, 0.271, 0.048 }, { -0.51, -0.344, -0.625 }, "7DBA6A"), -- Latka
	c("UpperTorso", "blok", { 0.34, 0.305, 0.048 }, { 0.362, 0.198, 0.613 }, "7DBA6A"), -- Latka tyl
	c("UpperTorso", "blok", { 0.34, 0.305, 0.048 }, { 0, 0.198, 0.613 }, "6E9BD8"), -- Latka tyl
	c("UpperTorso", "blok", { 0.34, 0.305, 0.048 }, { -0.362, 0.198, 0.613 }, "F3E6CC"), -- Latka tyl
	c("UpperTorso", "blok", { 0.34, 0.305, 0.048 }, { 0.362, -0.141, 0.613 }, "B48AD0"), -- Latka tyl
	c("UpperTorso", "blok", { 0.34, 0.305, 0.048 }, { 0, -0.141, 0.613 }, "D45B5B"), -- Latka tyl
	c("UpperTorso", "blok", { 0.34, 0.305, 0.048 }, { -0.362, -0.141, 0.613 }, "E58AA8"), -- Latka tyl
	c("UpperTorso", "blok", { 0.068, 0.937, 0.036 }, { -0.023, -0.028, -0.649 }, "8A5A34"), -- Lamowka
	c("UpperTorso", "blok", { 1.585, 0.056, 1.25 }, { 0, 0.441, -0.006 }, "8A5A34"), -- Lamowka gora
	c("UpperTorso", "blok", { 0.034, 0.474, 1.011 }, { -0.787, 0.108, -0.006 }, "8A5A34"), -- Lamowka pacha
	c("UpperTorso", "blok", { 0.034, 0.474, 1.011 }, { 0.787, 0.108, -0.006 }, "8A5A34"), -- Lamowka pacha
	c("UpperTorso", "walec", { 0.113, 0.036 }, { 0.079, 0.266, -0.672 }, "D45B5B", { -90, 0, 0 }), -- Guzik 0
	c("UpperTorso", "walec", { 0.113, 0.036 }, { 0.079, 0.063, -0.672 }, "E8B93A", { -90, 0, 0 }), -- Guzik 1
	c("UpperTorso", "walec", { 0.113, 0.036 }, { 0.079, -0.141, -0.672 }, "7DBA6A", { -90, 0, 0 }), -- Guzik 2
	c("UpperTorso", "walec", { 0.113, 0.036 }, { 0.079, -0.344, -0.672 }, "6E9BD8", { -90, 0, 0 }), -- Guzik 3
	c("LowerTorso", "blok", { 1.569, 0.363, 1.124 }, { 0, 0.059, -0.064 }, "F3E6CC"), -- Kamizelka dol
	c("LowerTorso", "blok", { 0.312, 0.235, 0.045 }, { 0.508, 0.059, -0.643 }, "B48AD0"), -- Latka dol
	c("LowerTorso", "blok", { 0.312, 0.235, 0.045 }, { 0.173, 0.059, -0.643 }, "D45B5B"), -- Latka dol
	c("LowerTorso", "blok", { 0.312, 0.235, 0.045 }, { -0.196, 0.059, -0.643 }, "E58AA8"), -- Latka dol
	c("LowerTorso", "blok", { 0.312, 0.235, 0.045 }, { -0.519, 0.059, -0.643 }, "F0CB55"), -- Latka dol
	c("LowerTorso", "blok", { 1.615, 0.053, 1.168 }, { 0, -0.107, -0.064 }, "8A5A34"), -- Lamowka dol
} }
P.kot_rycerz_mleczarz_pas = { nazwa = "Pan Buckle Belt", nazwa_pl = "Pas z Klamrą Patelni", slot = "Belt", klasa = "wojownik", zestaw = "mleczarz", czesci = {
	c("LowerTorso", "blok", { 1.754, 0.16, 0.089 }, { 0, 0.08, -0.704 }, "8C5631"), -- Pas przod
	c("LowerTorso", "blok", { 1.754, 0.16, 0.089 }, { 0, 0.08, 0.575 }, "8C5631"), -- Pas tyl
	c("LowerTorso", "blok", { 0.092, 0.16, 1.193 }, { -0.831, 0.08, -0.064 }, "8C5631"), -- Pas bok L
	c("LowerTorso", "blok", { 0.092, 0.16, 1.193 }, { 0.831, 0.08, -0.064 }, "8C5631"), -- Pas bok P
	c("LowerTorso", "blok", { 0.046, 0.043, 0.022 }, { 0.635, 0.08, -0.754 }, "2B2018"), -- Dziurka
	c("LowerTorso", "blok", { 0.046, 0.043, 0.022 }, { 0.519, 0.08, -0.754 }, "2B2018"), -- Dziurka
	c("LowerTorso", "blok", { 0.046, 0.043, 0.022 }, { 0.404, 0.08, -0.754 }, "2B2018"), -- Dziurka
	c("LowerTorso", "blok", { 0.081, 0.203, 0.033 }, { -0.369, 0.08, -0.76 }, "5A361D"), -- Szlufka
	c("LowerTorso", "walec", { 0.531, 0.078, 0.491 }, { 0, 0.069, -0.793 }, "4A4750", { -90, 0, 0 }, "Metal"), -- Patelenka
	c("LowerTorso", "walec", { 0.392, 0.022, 0.363 }, { 0, 0.069, -0.838 }, "77737D", { -90, 0, 0 }, "Metal"), -- Patelenka dno
	c("LowerTorso", "blok", { 0.403, 0.088, 0.067 }, { -0.381, 0.058, -0.804 }, "4A4750", { 0, 0, -40 }, "Metal"), -- Trzonek
	c("LowerTorso", "blok", { 0.078, 0.039, 0.011 }, { -0.478, 0.134, -0.84 }, "2B2018", { 0, 0, -40 }), -- Trzonek otwor
} }
P.kot_rycerz_mleczarz_rekawice = { nazwa = "Fencing Gloves", nazwa_pl = "Rękawice Szermiercze", slot = "Gloves", klasa = "wojownik", zestaw = "mleczarz", zakrywa = { "LeftHand", "RightHand" }, czesci = {
	c("LeftHand", "blok", { 0.521, 0.356, 0.518 }, { 0, -0.08, 0.006 }, "E9ECF2"), -- Rekawica
	c("LeftHand", "blok", { 0.46, 0.119, 0.241 }, { 0, -0.234, -0.163 }, "E9ECF2"), -- Palce
	c("LeftHand", "blok", { 0.03, 0.095, 0.024 }, { 0, -0.234, -0.289 }, "BFC5D0"), -- Palce szpara
	c("LeftHand", "blok", { 0.702, 0.19, 0.699 }, { 0, 0.169, 0.006 }, "E9ECF2"), -- Mankiet
	c("LeftHand", "blok", { 0.605, 0.048, 0.603 }, { 0, 0.074, 0.006 }, "BFC5D0"), -- Mankiet cien
	c("LeftHand", "blok", { 0.108, 0.108, 0.024 }, { -0.042, -0.056, -0.265 }, "D8383E", { 0, 0, -45 }), -- Serce
	c("LeftHand", "blok", { 0.108, 0.108, 0.024 }, { 0.042, -0.056, -0.265 }, "D8383E", { 0, 0, 45 }), -- Serce
	c("RightHand", "blok", { 0.521, 0.356, 0.518 }, { 0, -0.08, 0.006 }, "E9ECF2"), -- Rekawica
	c("RightHand", "blok", { 0.46, 0.119, 0.241 }, { 0, -0.234, -0.163 }, "E9ECF2"), -- Palce
	c("RightHand", "blok", { 0.03, 0.095, 0.024 }, { 0, -0.234, -0.289 }, "BFC5D0"), -- Palce szpara
	c("RightHand", "blok", { 0.702, 0.19, 0.699 }, { 0, 0.169, 0.006 }, "E9ECF2"), -- Mankiet
	c("RightHand", "blok", { 0.605, 0.048, 0.603 }, { 0, 0.074, 0.006 }, "BFC5D0"), -- Mankiet cien
} }
P.kot_rycerz_mleczarz_buty = { nazwa = "Milkman Boots", nazwa_pl = "Buty Mleczarza", slot = "Boots", klasa = "wojownik", zestaw = "mleczarz", zakrywa = { "LeftFoot", "RightFoot" }, czesci = {
	c("LeftFoot", "blok", { 0.56, 0.244, 0.929 }, { 0, 0.031, -0.137 }, "E9ECF2"), -- Gumowiec
	c("LeftFoot", "blok", { 0.58, 0.073, 0.945 }, { 0, -0.079, -0.137 }, "3D63B8"), -- Podeszwa
	c("LeftLowerLeg", "blok", { 0.629, 0.442, 0.609 }, { -0.008, 0.045, 0 }, "E9ECF2"), -- Cholewa
	c("LeftLowerLeg", "blok", { 0.677, 0.057, 0.655 }, { -0.008, 0.238, 0 }, "3D63B8"), -- Brzeg
	c("LeftLowerLeg", "blok", { 0.653, 0.034, 0.632 }, { -0.008, -0.113, 0 }, "BFC5D0"), -- Fala
	c("RightFoot", "blok", { 0.56, 0.244, 0.929 }, { 0, 0.031, -0.137 }, "E9ECF2"), -- Gumowiec
	c("RightFoot", "blok", { 0.58, 0.073, 0.945 }, { 0, -0.079, -0.137 }, "3D63B8"), -- Podeszwa
	c("RightFoot", "kula", { 0.3, 0.061, 0.199 }, { -0.05, 0.147, -0.423 }, "FBF8EE"), -- Mleko
	c("RightFoot", "kula", { 0.1, 0.049, 0.066 }, { 0.17, 0.134, -0.547 }, "FBF8EE"), -- Mleko kropla
	c("RightLowerLeg", "blok", { 0.629, 0.442, 0.609 }, { 0.008, 0.045, 0 }, "E9ECF2"), -- Cholewa
	c("RightLowerLeg", "blok", { 0.677, 0.057, 0.655 }, { 0.008, 0.238, 0 }, "3D63B8"), -- Brzeg
	c("RightLowerLeg", "blok", { 0.653, 0.034, 0.632 }, { 0.008, -0.113, 0 }, "BFC5D0"), -- Fala
} }
P.kot_rycerz_giermek_helm = { nazwa = "Squire Helmet", nazwa_pl = "Hełm Giermka", slot = "Helmet", klasa = "wojownik", zestaw = "giermek", uszy = { kolor = "A9B3C4", srodek = "878F9D" }, ukrywa = WLOSY_HELMU, czesci = {
	c("Head", "blok", { 2.088, 0.364, 0.968 }, { 0, 0.738, 0 }, "8592A8", nil, "Metal"), -- Obrecz
	c("Head", "blok", { 1.16, 0.364, 1.936 }, { 0, 0.738, 0 }, "8592A8", nil, "Metal"), -- Obrecz
	c("Head", "walec", { 0.948, 0.364 }, { -0.58, 0.738, -0.484 }, "8592A8", nil, "Metal"), -- Obrecz rog
	c("Head", "walec", { 0.948, 0.364 }, { -0.58, 0.738, 0.484 }, "8592A8", nil, "Metal"), -- Obrecz rog
	c("Head", "walec", { 0.948, 0.364 }, { 0.58, 0.738, -0.484 }, "8592A8", nil, "Metal"), -- Obrecz rog
	c("Head", "walec", { 0.948, 0.364 }, { 0.58, 0.738, 0.484 }, "8592A8", nil, "Metal"), -- Obrecz rog
	c("Head", "kula", { 2.067, 0.84, 1.914 }, { 0, 1.03, 0 }, "A9B3C4", nil, "Metal"), -- Kopula
	c("Head", "blok", { 0.169, 0.077, 0.213 }, { 0, 1.05, -0.955 }, "D3DBE7", { -84.83, 0, 0 }, "Metal"), -- Grzebien
	c("Head", "blok", { 0.169, 0.073, 0.282 }, { 0, 1.234, -0.844 }, "D3DBE7", { -42.84, 0, 0 }, "Metal"), -- Grzebien
	c("Head", "blok", { 0.169, 0.071, 0.379 }, { 0, 1.374, -0.576 }, "D3DBE7", { -20.33, 0, 0 }, "Metal"), -- Grzebien
	c("Head", "blok", { 0.169, 0.07, 0.439 }, { 0, 1.45, -0.205 }, "D3DBE7", { -6.11, 0, 0 }, "Metal"), -- Grzebien
	c("Head", "blok", { 0.169, 0.07, 0.439 }, { 0, 1.45, 0.205 }, "D3DBE7", { -173.89, 0, 180 }, "Metal"), -- Grzebien
	c("Head", "blok", { 0.169, 0.071, 0.379 }, { 0, 1.374, 0.576 }, "D3DBE7", { -159.67, 0, 180 }, "Metal"), -- Grzebien
	c("Head", "blok", { 0.169, 0.073, 0.282 }, { 0, 1.234, 0.844 }, "D3DBE7", { -137.16, 0, 180 }, "Metal"), -- Grzebien
	c("Head", "blok", { 0.169, 0.077, 0.213 }, { 0, 1.05, 0.955 }, "D3DBE7", { -95.17, 0, 180 }, "Metal"), -- Grzebien
	c("Head", "kula", { 0.084, 0.08, 0.088 }, { 0, 1.257, -0.883 }, "E8B93A", nil, "Metal"), -- Nit grzebienia
	c("Head", "kula", { 0.084, 0.08, 0.088 }, { 0, 1.405, -0.6 }, "E8B93A", nil, "Metal"), -- Nit grzebienia
	c("Head", "kula", { 0.084, 0.08, 0.088 }, { 0, 1.405, 0.6 }, "E8B93A", nil, "Metal"), -- Nit grzebienia
	c("Head", "kula", { 0.084, 0.08, 0.088 }, { 0, 1.257, 0.883 }, "E8B93A", nil, "Metal"), -- Nit grzebienia
	c("Head", "walec", { 0.084, 0.055, 0.095 }, { 0.485, 0.74, -0.968 }, "E8B93A", { -90, 0, 0 }, "Metal"), -- Nit obreczy
	c("Head", "walec", { 0.084, 0.055, 0.095 }, { 0.232, 0.74, -0.968 }, "E8B93A", { -90, 0, 0 }, "Metal"), -- Nit obreczy
	c("Head", "walec", { 0.084, 0.055, 0.095 }, { -0.232, 0.74, -0.968 }, "E8B93A", { -90, 0, 0 }, "Metal"), -- Nit obreczy
	c("Head", "walec", { 0.084, 0.055, 0.095 }, { -0.485, 0.74, -0.968 }, "E8B93A", { -90, 0, 0 }, "Metal"), -- Nit obreczy
	c("Head", "walec", { 0.086, 0.054, 0.095 }, { -0.908, 0.74, -0.826 }, "E8B93A", { -90, 0, 45 }, "Metal"), -- Nit obreczy
	c("Head", "walec", { 0.086, 0.054, 0.095 }, { -0.908, 0.74, 0.826 }, "E8B93A", { -90, 0, 135 }, "Metal"), -- Nit obreczy
	c("Head", "walec", { 0.084, 0.055, 0.095 }, { -0.316, 0.74, 0.968 }, "E8B93A", { -90, 0, 180 }, "Metal"), -- Nit obreczy tyl
	c("Head", "walec", { 0.086, 0.054, 0.095 }, { 0.908, 0.74, -0.826 }, "E8B93A", { -90, 0, -45 }, "Metal"), -- Nit obreczy
	c("Head", "walec", { 0.086, 0.054, 0.095 }, { 0.908, 0.74, 0.826 }, "E8B93A", { -90, 0, -135 }, "Metal"), -- Nit obreczy
	c("Head", "walec", { 0.084, 0.055, 0.095 }, { 0.316, 0.74, 0.968 }, "E8B93A", { -90, 0, 180 }, "Metal"), -- Nit obreczy tyl
	c("Head", "blok", { 0.106, 0.355, 0.682 }, { -1.024, 0.397, -0.22 }, "A9B3C4", { 0, 0, -6 }, "Metal"), -- Oslona policzka
	c("Head", "klin", { 0.106, 0.189, 0.682 }, { -1.049, 0.126, -0.22 }, "A9B3C4", { -180, 0, 6 }, "Metal"), -- Oslona policzka dol
	c("Head", "blok", { 0.127, 0.497, 0.055 }, { -1.03, 0.326, -0.55 }, "D3DBE7", { 0, 0, -6 }, "Metal"), -- Obszycie policzka
	c("Head", "kula", { 0.042, 0.095, 0.088 }, { -1.078, 0.439, -0.33 }, "E8B93A", { 0, 0, -6 }, "Metal"), -- Nit policzka
	c("Head", "blok", { 0.106, 0.355, 0.682 }, { 1.024, 0.397, -0.22 }, "A9B3C4", { 0, 0, 6 }, "Metal"), -- Oslona policzka
	c("Head", "klin", { 0.106, 0.189, 0.682 }, { 1.049, 0.126, -0.22 }, "A9B3C4", { -180, 0, -6 }, "Metal"), -- Oslona policzka dol
	c("Head", "blok", { 0.127, 0.497, 0.055 }, { 1.03, 0.326, -0.55 }, "D3DBE7", { 0, 0, 6 }, "Metal"), -- Obszycie policzka
	c("Head", "kula", { 0.042, 0.095, 0.088 }, { 1.078, 0.439, -0.33 }, "E8B93A", { 0, 0, 6 }, "Metal"), -- Nit policzka
	c("Head", "blok", { 1.371, 0.213, 0.11 }, { 0, 0.467, 0.968 }, "A9B3C4", { -10, 0, 0 }, "Metal"), -- Oslona karku
	c("Head", "blok", { 1.265, 0.187, 0.112 }, { 0, 0.278, 1.023 }, "A9B3C4", { -28, 0, 0 }, "Metal"), -- Oslona karku dol
	c("Head", "walec", { 0.213, 0.021, 0.105 }, { 0.484, 1.227, -0.717 }, "D3DBE7", { -45.2, -21.35, -20.13 }, "Metal"), -- Przetarcie
	c("Head", "walec", { 0.171, 0.02, 0.085 }, { -0.454, 1.3, 0.6 }, "D3DBE7", { -146.84, 27.49, 163.22 }, "Metal"), -- Przetarcie
	c("Head", "walec", { 0.149, 0.02 }, { -0.537, 1.277, -0.593 }, "8592A8", { -38.36, 30.29, 21.76 }, "Metal"), -- Wgniecenie
	c("Head", "walec", { 0.215, 0.05 }, { 0, 1.505, 0 }, "B98A22", nil, "Metal"), -- Galka podstawa
	c("Head", "kula", { 0.19, 0.14, 0.198 }, { 0, 1.55, 0 }, "E8B93A", nil, "Metal"), -- Galka
	c("Head", "kula", { 0.097, 0.789, 0.428 }, { 0.091, 1.904, 0.147 }, "4C79C9", { 27.81, 36.58, -17.45 }), -- Pioro
	c("Head", "kula", { 0.118, 0.708, 0.064 }, { 0.086, 1.885, 0.14 }, "2D4F94", { 27.81, 36.58, -17.45 }), -- Pioro dutka
	c("Head", "kula", { 0.086, 0.454, 0.26 }, { 0.275, 2.199, 0.375 }, "2D4F94", { 85.4, 3.85, -39.85 }), -- Pioro koniec
} }
P.kot_rycerz_giermek_zbroja = { nazwa = "Squire Cuirass", nazwa_pl = "Kirys Giermka", slot = "Chest", klasa = "wojownik", zestaw = "giermek", zakrywa = { "LeftUpperArm", "LowerTorso", "RightUpperArm", "UpperTorso" }, czesci = {
	c("UpperTorso", "blok", { 1.517, 0.971, 1.178 }, { 0, -0.005, -0.006 }, "3F6DB3"), -- Przeszywanica
	c("UpperTorso", "blok", { 1.563, 0.813, 1.321 }, { 0, -0.084, -0.006 }, "A9B3C4", nil, "Metal"), -- Napiersnik
	c("UpperTorso", "blok", { 0.068, 0.655, 0.036 }, { 0, -0.107, -0.681 }, "D3DBE7", nil, "Metal"), -- Grzbiet napiersnika
	c("UpperTorso", "blok", { 0.181, 0.361, 0.048 }, { -0.43, 0.294, -0.69 }, "8C5631"), -- Szelka
	c("UpperTorso", "blok", { 0.181, 0.361, 0.048 }, { -0.43, 0.294, 0.678 }, "8C5631"), -- Szelka tyl
	c("UpperTorso", "blok", { 0.068, 0.068, 0.036 }, { -0.43, 0.159, -0.72 }, "E8B93A", nil, "Metal"), -- Nit szelki
	c("UpperTorso", "blok", { 0.034, 0.079, 0.428 }, { -0.798, -0.05, 0.042 }, "5A361D"), -- Pasek boku 0
	c("UpperTorso", "blok", { 0.034, 0.079, 0.428 }, { -0.798, -0.276, 0.042 }, "5A361D"), -- Pasek boku 1
	c("UpperTorso", "blok", { 0.045, 0.113, 0.095 }, { -0.81, -0.05, -0.196 }, "E8B93A", nil, "Metal"), -- Klamra boku
	c("UpperTorso", "blok", { 0.181, 0.361, 0.048 }, { 0.43, 0.294, -0.69 }, "8C5631"), -- Szelka
	c("UpperTorso", "blok", { 0.181, 0.361, 0.048 }, { 0.43, 0.294, 0.678 }, "8C5631"), -- Szelka tyl
	c("UpperTorso", "blok", { 0.068, 0.068, 0.036 }, { 0.43, 0.159, -0.72 }, "E8B93A", nil, "Metal"), -- Nit szelki
	c("UpperTorso", "blok", { 0.034, 0.079, 0.428 }, { 0.798, -0.05, 0.042 }, "5A361D"), -- Pasek boku 0
	c("UpperTorso", "blok", { 0.034, 0.079, 0.428 }, { 0.798, -0.276, 0.042 }, "5A361D"), -- Pasek boku 1
	c("UpperTorso", "blok", { 0.045, 0.113, 0.095 }, { 0.81, -0.05, -0.196 }, "E8B93A", nil, "Metal"), -- Klamra boku
	c("LeftUpperArm", "blok", { 0.647, 0.464, 0.647 }, { 0, 0.002, 0 }, "3F6DB3"), -- Rekaw
	c("LeftUpperArm", "blok", { 0.674, 0.044, 0.674 }, { 0, 0.046, 0 }, "284A85"), -- Rekaw pikowanie
	c("LeftUpperArm", "blok", { 0.701, 0.077, 0.701 }, { 0, -0.197, 0 }, "8C5631"), -- Rekaw obszycie
	c("RightUpperArm", "blok", { 0.647, 0.464, 0.647 }, { 0, 0.002, 0 }, "3F6DB3"), -- Rekaw
	c("RightUpperArm", "blok", { 0.674, 0.044, 0.674 }, { 0, 0.046, 0 }, "284A85"), -- Rekaw pikowanie
	c("RightUpperArm", "blok", { 0.701, 0.077, 0.701 }, { 0, -0.197, 0 }, "8C5631"), -- Rekaw obszycie
	c("LowerTorso", "blok", { 1.546, 0.278, 1.101 }, { 0, 0.101, -0.064 }, "3F6DB3"), -- Przeszywanica dol
	c("LowerTorso", "blok", { 1.385, 0.321, 0.056 }, { 0, -0.168, -0.677 }, "3F6DB3", { 10, 0, 0 }), -- Spodnica
	c("LowerTorso", "blok", { 0.046, 0.321, 0.078 }, { 0.231, -0.168, -0.677 }, "284A85", { 10, 0, 0 }), -- Spodnica szew
	c("LowerTorso", "blok", { 0.046, 0.321, 0.078 }, { -0.231, -0.168, -0.677 }, "284A85", { 10, 0, 0 }), -- Spodnica szew
	c("LowerTorso", "blok", { 1.408, 0.053, 0.078 }, { 0, -0.326, -0.706 }, "8C5631", { 10, 0, 0 }), -- Spodnica obszycie
	c("LowerTorso", "blok", { 1.385, 0.321, 0.056 }, { 0, -0.168, 0.549 }, "3F6DB3", { -10, 0, 0 }), -- Spodnica tyl
	c("LowerTorso", "blok", { 0.046, 0.321, 0.078 }, { 0.231, -0.168, 0.549 }, "284A85", { -10, 0, 0 }), -- Spodnica szew tyl
	c("LowerTorso", "blok", { 0.046, 0.321, 0.078 }, { -0.231, -0.168, 0.549 }, "284A85", { -10, 0, 0 }), -- Spodnica szew tyl
	c("LowerTorso", "blok", { 1.408, 0.053, 0.078 }, { 0, -0.326, 0.578 }, "8C5631", { -10, 0, 0 }), -- Spodnica obszycie tyl
	c("LowerTorso", "blok", { 0.058, 0.278, 0.89 }, { -0.834, -0.147, -0.064 }, "3F6DB3", { 0, 0, -10 }), -- Spodnica bok
	c("LowerTorso", "blok", { 0.058, 0.278, 0.89 }, { 0.834, -0.147, -0.064 }, "3F6DB3", { 0, 0, 10 }), -- Spodnica bok
} }
P.kot_rycerz_giermek_pas = { nazwa = "Squire Belt", nazwa_pl = "Pas Giermka", slot = "Belt", klasa = "wojownik", zestaw = "giermek", czesci = {
	c("LowerTorso", "blok", { 1.731, 0.171, 0.089 }, { 0, 0.091, -0.693 }, "8C5631"), -- Pas przod
	c("LowerTorso", "blok", { 1.731, 0.171, 0.089 }, { 0, 0.091, 0.564 }, "8C5631"), -- Pas tyl
	c("LowerTorso", "blok", { 0.092, 0.171, 1.17 }, { -0.819, 0.091, -0.064 }, "8C5631"), -- Pas bok L
	c("LowerTorso", "blok", { 0.092, 0.171, 1.17 }, { 0.819, 0.091, -0.064 }, "8C5631"), -- Pas bok P
	c("LowerTorso", "blok", { 0.069, 0.064, 0.033 }, { 0.6, 0.091, -0.751 }, "E8B93A", nil, "Metal"), -- Nit pasa
	c("LowerTorso", "blok", { 0.069, 0.064, 0.033 }, { 0.415, 0.091, -0.751 }, "E8B93A", nil, "Metal"), -- Nit pasa
	c("LowerTorso", "blok", { 0.069, 0.064, 0.033 }, { -0.415, 0.091, -0.751 }, "E8B93A", nil, "Metal"), -- Nit pasa
	c("LowerTorso", "blok", { 0.323, 0.256, 0.056 }, { 0, 0.091, -0.76 }, "E8B93A", nil, "Metal"), -- Klamra
	c("LowerTorso", "blok", { 0.162, 0.128, 0.033 }, { 0, 0.091, -0.782 }, "5A361D"), -- Klamra srodek
	c("LowerTorso", "blok", { 0.231, 0.128, 0.033 }, { 0.277, 0.091, -0.765 }, "5A361D"), -- Koniec pasa
	c("LowerTorso", "blok", { 0.277, 0.278, 0.156 }, { -0.577, -0.059, -0.804 }, "9E8E6B"), -- Sakiewka
	c("LowerTorso", "blok", { 0.3, 0.107, 0.178 }, { -0.577, 0.048, -0.821 }, "75684B"), -- Sakiewka klapka
	c("LowerTorso", "blok", { 0.058, 0.053, 0.033 }, { -0.577, 0.005, -0.915 }, "E8B93A", nil, "Metal"), -- Sakiewka guzik
} }
P.kot_rycerz_giermek_rekawice = { nazwa = "Squire Gloves", nazwa_pl = "Rękawice Giermka", slot = "Gloves", klasa = "wojownik", zestaw = "giermek", zakrywa = { "LeftHand", "RightHand" }, czesci = {
	c("LeftHand", "blok", { 0.521, 0.356, 0.518 }, { 0, -0.08, 0.006 }, "8C5631"), -- Rekawica
	c("LeftHand", "blok", { 0.46, 0.119, 0.241 }, { 0, -0.234, -0.163 }, "8C5631"), -- Palce
	c("LeftHand", "blok", { 0.03, 0.095, 0.024 }, { 0.085, -0.234, -0.289 }, "5A361D"), -- Palce szpara
	c("LeftHand", "blok", { 0.03, 0.095, 0.024 }, { -0.085, -0.234, -0.289 }, "5A361D"), -- Palce szpara
	c("LeftHand", "blok", { 0.654, 0.19, 0.651 }, { 0, 0.169, 0.006 }, "8C5631"), -- Mankiet
	c("LeftHand", "blok", { 0.678, 0.048, 0.675 }, { 0, 0.252, 0.006 }, "5A361D"), -- Mankiet brzeg
	c("LeftHand", "blok", { 0.363, 0.238, 0.06 }, { 0, -0.044, -0.277 }, "A9B3C4", nil, "Metal"), -- Plytka
	c("LeftHand", "blok", { 0.061, 0.059, 0.036 }, { 0.121, -0.044, -0.313 }, "E8B93A", nil, "Metal"), -- Nit plytki
	c("LeftHand", "blok", { 0.061, 0.059, 0.036 }, { -0.121, -0.044, -0.313 }, "E8B93A", nil, "Metal"), -- Nit plytki
	c("RightHand", "blok", { 0.521, 0.356, 0.518 }, { 0, -0.08, 0.006 }, "8C5631"), -- Rekawica
	c("RightHand", "blok", { 0.46, 0.119, 0.241 }, { 0, -0.234, -0.163 }, "8C5631"), -- Palce
	c("RightHand", "blok", { 0.03, 0.095, 0.024 }, { 0.085, -0.234, -0.289 }, "5A361D"), -- Palce szpara
	c("RightHand", "blok", { 0.03, 0.095, 0.024 }, { -0.085, -0.234, -0.289 }, "5A361D"), -- Palce szpara
	c("RightHand", "blok", { 0.654, 0.19, 0.651 }, { 0, 0.169, 0.006 }, "8C5631"), -- Mankiet
	c("RightHand", "blok", { 0.678, 0.048, 0.675 }, { 0, 0.252, 0.006 }, "5A361D"), -- Mankiet brzeg
	c("RightHand", "blok", { 0.363, 0.238, 0.06 }, { 0, -0.044, -0.277 }, "A9B3C4", nil, "Metal"), -- Plytka
	c("RightHand", "blok", { 0.061, 0.059, 0.036 }, { 0.121, -0.044, -0.313 }, "E8B93A", nil, "Metal"), -- Nit plytki
	c("RightHand", "blok", { 0.061, 0.059, 0.036 }, { -0.121, -0.044, -0.313 }, "E8B93A", nil, "Metal"), -- Nit plytki
} }
P.kot_rycerz_giermek_buty = { nazwa = "Squire Boots", nazwa_pl = "Trzewiki Giermka", slot = "Boots", klasa = "wojownik", zestaw = "giermek", zakrywa = { "LeftFoot", "RightFoot" }, czesci = {
	c("LeftFoot", "blok", { 0.56, 0.232, 0.929 }, { 0, 0.024, -0.137 }, "8C5631"), -- But
	c("LeftFoot", "blok", { 0.58, 0.061, 0.945 }, { 0, -0.086, -0.137 }, "5A361D"), -- Podeszwa
	c("LeftFoot", "blok", { 0.6, 0.232, 0.249 }, { 0, 0.006, -0.498 }, "A9B3C4", nil, "Metal"), -- Czubek
	c("LeftFoot", "blok", { 0.6, 0.196, 0.083 }, { 0, 0, 0.331 }, "A9B3C4", nil, "Metal"), -- Pieta
	c("LeftFoot", "blok", { 0.6, 0.049, 0.116 }, { 0, 0.153, -0.149 }, "5A361D"), -- Pasek
	c("LeftFoot", "blok", { 0.04, 0.134, 0.091 }, { -0.31, 0.073, -0.149 }, "E8B93A", nil, "Metal"), -- Klamra
	c("LeftLowerLeg", "blok", { 0.618, 0.34, 0.598 }, { -0.008, 0, 0 }, "8C5631"), -- Cholewa
	c("LeftLowerLeg", "blok", { 0.76, 0.181, 0.736 }, { -0.008, 0.142, 0 }, "A9703F"), -- Wywiniecie
	c("LeftLowerLeg", "blok", { 0.036, 0.102, 0.127 }, { -0.405, 0.142, -0.092 }, "E8B93A", nil, "Metal"), -- Klamra cholewy
	c("RightFoot", "blok", { 0.56, 0.232, 0.929 }, { 0, 0.024, -0.137 }, "8C5631"), -- But
	c("RightFoot", "blok", { 0.58, 0.061, 0.945 }, { 0, -0.086, -0.137 }, "5A361D"), -- Podeszwa
	c("RightFoot", "blok", { 0.6, 0.232, 0.249 }, { 0, 0.006, -0.498 }, "A9B3C4", nil, "Metal"), -- Czubek
	c("RightFoot", "blok", { 0.6, 0.196, 0.083 }, { 0, 0, 0.331 }, "A9B3C4", nil, "Metal"), -- Pieta
	c("RightFoot", "blok", { 0.6, 0.049, 0.116 }, { 0, 0.153, -0.149 }, "5A361D"), -- Pasek
	c("RightFoot", "blok", { 0.04, 0.134, 0.091 }, { 0.31, 0.073, -0.149 }, "E8B93A", nil, "Metal"), -- Klamra
	c("RightLowerLeg", "blok", { 0.618, 0.34, 0.598 }, { 0.008, 0, 0 }, "8C5631"), -- Cholewa
	c("RightLowerLeg", "blok", { 0.76, 0.181, 0.736 }, { 0.008, 0.142, 0 }, "A9703F"), -- Wywiniecie
	c("RightLowerLeg", "blok", { 0.036, 0.102, 0.127 }, { 0.405, 0.142, -0.092 }, "E8B93A", nil, "Metal"), -- Klamra cholewy
} }
S.zestawyWojownika = {
	podworkowy = { "kot_rycerz_podworkowy_helm", "kot_rycerz_podworkowy_zbroja", "kot_rycerz_podworkowy_pas", "kot_rycerz_podworkowy_rekawice", "kot_rycerz_podworkowy_buty" },
	targowy = { "kot_rycerz_targowy_helm", "kot_rycerz_targowy_zbroja", "kot_rycerz_targowy_pas", "kot_rycerz_targowy_rekawice", "kot_rycerz_targowy_buty" },
	kuchenny = { "kot_rycerz_kuchenny_helm", "kot_rycerz_kuchenny_zbroja", "kot_rycerz_kuchenny_pas", "kot_rycerz_kuchenny_rekawice", "kot_rycerz_kuchenny_buty" },
	mleczarz = { "kot_rycerz_mleczarz_helm", "kot_rycerz_mleczarz_zbroja", "kot_rycerz_mleczarz_pas", "kot_rycerz_mleczarz_rekawice", "kot_rycerz_mleczarz_buty" },
	giermek = { "kot_rycerz_giermek_helm", "kot_rycerz_giermek_zbroja", "kot_rycerz_giermek_pas", "kot_rycerz_giermek_rekawice", "kot_rycerz_giermek_buty" },
}
S.nazwyZestawow = { podworkowy = "Backyard", targowy = "Market", kuchenny = "Kitchen", mleczarz = "Milkman", giermek = "Squire" }
-- @/dane-wojownika

------------------------------------------------------------ poprawki nakryć głowy (etap 4, ręcznie)
-- Sesja 30.11: „czapka Zwiadowcy („wieża”) do lekkiej poprawy”, „każde nakrycie głowy ma być kocie”. Kaptury
-- Zwiadowcy (Tropiciel i dwa zestawy Lasu mają ten sam kształt) były wysoką skrzynią do brody ze szpicem nad głową
-- — razem z osłonami uszu wyglądały jak wieża. Poprawka: cienka czapa na głowie zamiast grubej płyty, boki i tył
-- tylko do policzków, niski daszek i krótkie policzki ramy, zamiast szpica nad głową mały rożek opadający na kark;
-- osłony uszu w materiale kaptura jak dotąd (uszy). Ten sam id co w StrojeKota — klient bierze wersję stąd.
S.poprawki = {}
local function kaptur(kolor, lamowka)
	return {
		c("Head", "blok", { 1.96, 0.12, 1.72 }, { 0, 0.94, 0.04 }, kolor),
		c("Head", "blok", { 1.96, 1.24, 0.12 }, { 0, 0.32, 0.84 }, kolor),
		c("P:Head", "blok", { 0.12, 1.24, 1.6 }, { 0.93, 0.32, 0.05 }, kolor),
		c("Head", "blok", { 1.96, 0.2, 0.14 }, { 0, 0.84, -0.84 }, kolor),
		c("Head", "blok", { 1.6, 0.05, 0.12 }, { 0, 0.72, -0.84 }, lamowka),
		c("P:Head", "blok", { 0.16, 0.86, 0.14 }, { 0.91, 0.32, -0.84 }, kolor),
		c("P:Head", "blok", { 0.04, 0.8, 0.12 }, { 0.81, 0.32, -0.84 }, lamowka),
		c("Head", "blok", { 0.44, 0.36, 0.24 }, { 0, 0.78, 0.98 }, kolor, { 30, 0, 0 }),
		c("UpperTorso", "blok", { 1.8, 0.16, 1.4 }, { 0, 0.4, -0.02 }, lamowka),
	}
end
local function dolacz(lista, dodatki)
	for _, e in ipairs(dodatki) do
		table.insert(lista, e)
	end
	return lista
end
local WLOSY_KAPTURA = { "^Wlosy", "^Kucyk", "^Kok", "^Sznurek", "^Irokez", "^Grzywka", "^Kosmyk", "^Pasmo" }
S.poprawki.tropiciel_kaptur = { slot = "Helmet", klasa = "zwiadowca", zestaw = "tropiciel",
	uszy = { kolor = "4C9A3C", srodek = "2F6E2B" }, ukrywa = WLOSY_KAPTURA,
	czesci = dolacz(kaptur("4C9A3C", "2F6E2B"), {
		c("UpperTorso", "blok", { 0.22, 0.22, 0.08 }, { 0, 0.4, -0.76 }, "E0A93C", { 0, 0, 45 }),
		c("Head", "blok", { 0.1, 0.95, 0.32 }, { 1.08, 0.85, 0.1 }, "7CC84E", { -18, 0, -20 }),
		c("Head", "blok", { 0.05, 1.0, 0.07 }, { 1.14, 0.85, 0.1 }, "EFE6CF", { -18, 0, -20 }),
	}) }
S.poprawki.zwiad_kaptur_z_worka = { slot = "Helmet", klasa = "zwiadowca", zestaw = "zwiad1",
	uszy = { kolor = "C9A46B", srodek = "9C7A45" }, ukrywa = WLOSY_KAPTURA,
	czesci = dolacz(kaptur("C9A46B", "9C7A45"), {
		c("Head", "blok", { 0.5, 0.4, 0.04 }, { -0.55, 0.3, 0.92 }, "9C7A45"),
		c("P:Head", "blok", { 0.04, 0.4, 0.5 }, { 1.01, 0.5, 0.3 }, "B08C55"),
		c("UpperTorso", "blok", { 0.05, 0.4, 0.05 }, { -0.12, 0.2, -0.75 }, "E6D5A8", { 0, 0, -10 }),
		c("UpperTorso", "blok", { 0.05, 0.4, 0.05 }, { 0.12, 0.2, -0.75 }, "E6D5A8", { 0, 0, 10 }),
	}) }
S.poprawki.zwiad_kaptur_klusownika = { slot = "Helmet", klasa = "zwiadowca", zestaw = "zwiad4",
	uszy = { kolor = "2F5E3A", srodek = "B5722E" }, ukrywa = WLOSY_KAPTURA,
	czesci = dolacz(kaptur("2F5E3A", "B5722E"), {
		c("UpperTorso", "blok", { 0.26, 0.3, 0.14 }, { 0, 0.36, -0.78 }, "7A4E2C"),
		c("UpperTorso", "blok", { 0.3, 0.06, 0.16 }, { 0, 0.42, -0.78 }, "5E3A1F"),
		c("UpperTorso", "blok", { 0.3, 0.06, 0.16 }, { 0, 0.3, -0.78 }, "5E3A1F"),
		c("Head", "blok", { 0.1, 0.95, 0.32 }, { 1.08, 0.85, 0.1 }, "6F7682", { -18, 0, -20 }),
		c("Head", "blok", { 0.05, 1.0, 0.07 }, { 1.14, 0.85, 0.1 }, "D9DDE4", { -18, 0, -20 }),
	}) }
-- Opaska z Łopianu siedziała na wysokości oczu i brwi (oczy goblina sięgają 0,52, powieki mrocznego elfa 0,6):
-- węższa i wyżej (0,57–0,67 — nad oczami, a pod opadającymi uszami elfów i goblina), liście razem z nią. Uszy zostają
-- gołe nad opaską — kocie.
S.poprawki.zwiad_opaska_z_lopianu = { slot = "Helmet", klasa = "zwiadowca", zestaw = "zwiad3", czesci = {
	c("Head", "blok", { 1.8, 0.1, 1.6 }, { 0, 0.62, 0 }, "B99455"),
	c("Head", "blok", { 0.5, 0.62, 0.06 }, { -0.62, 0.96, -0.8 }, "5FA83C", { 0, 0, 24 }),
	c("Head", "blok", { 0.46, 0.56, 0.06 }, { -0.22, 1.0, -0.81 }, "4C9A3C", { 0, 0, -8 }),
	c("Head", "blok", { 0.4, 0.5, 0.06 }, { -0.95, 0.8, -0.6 }, "7CC84E", { 0, 40, 40 }),
	c("Head", "blok", { 0.04, 0.5, 0.07 }, { -0.62, 0.96, -0.81 }, "3F7F2C", { 0, 0, 24 }),
	c("Head", "kula", { 0.36, 0.36, 0.36 }, { 0.5, 0.66, -0.86 }, "8FB84A"),
	c("Head", "blok", { 0.44, 0.06, 0.06 }, { 0.5, 0.66, -0.86 }, "6E8F36", { 0, 0, 45 }),
	c("Head", "blok", { 0.44, 0.06, 0.06 }, { 0.5, 0.66, -0.86 }, "6E8F36", { 0, 0, -45 }),
} }
-- Włosy ras, których StrojeKota nie chowa pod nakryciem (pasma elfów z tyłu przez turban, grzywka mrocznego elfa
-- przez opaskę kapelusza Ucznia — kontrola przenikania 2.12): dodatkowe wzorce dla nakryć z modułu Pawła (klient
-- woła S.ukryjDodatkowo po StrojeKota.zaloz).
S.ukrywaDodatkowo = {
	mag_turban_z_recznika = { "^Wlosy", "^Grzywka", "^Kosmyk", "^Pasmo" },
	uczen_kapelusz = { "^Grzywka" },
}

-- @budowa
local FOLDER = "StrojKota"

local function bryla(spec, lewa, skala, kosc)
	local p
	if spec.ksztalt == "klin" then
		p = Instance.new("WedgePart")
	else
		p = Instance.new("Part")
	end
	local r, poz, o = spec.rozmiar, spec.poz, spec.obrot or { 0, 0, 0 }
	local znak = if lewa then -1 else 1
	local obrot = CFrame.Angles(math.rad(o[1]), math.rad(o[2] * znak), math.rad(o[3] * znak))
	if spec.ksztalt == "walec" and #r == 2 then
		p.Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(r[2], r[1], r[1]) * skala
		obrot = obrot * CFrame.Angles(0, 0, math.pi / 2) -- oś walca Robloxa (X) na lokalne Y
	elseif spec.ksztalt == "walec" then
		-- ROZSZERZENIE: walec eliptyczny { szer X, wysokość, głęb Z } — siatka walca wzdłuż X części, jak walec wyżej
		p.Size = Vector3.new(r[2], r[1], r[3]) * skala
		local m = Instance.new("SpecialMesh")
		m.MeshType = Enum.MeshType.Cylinder
		m.Parent = p
		obrot = obrot * CFrame.Angles(0, 0, math.pi / 2)
	elseif spec.ksztalt == "kula" then
		p.Size = Vector3.new(r[1], r[2], r[3]) * skala
		local m = Instance.new("SpecialMesh")
		m.MeshType = Enum.MeshType.Sphere
		m.Parent = p
	else
		p.Size = Vector3.new(r[1], r[2], r[3]) * skala
	end
	p.Color = Color3.fromHex(spec.kolor)
	-- ROZSZERZENIE: materiał z danych (stal hełmów i kirysów — Metal), domyślnie jak w StrojeKota
	p.Material = if spec.mat then Enum.Material[spec.mat] else Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = false, false, false, false, true
	p.CastShadow = false
	p.CFrame = kosc.CFrame * CFrame.new(poz[1] * znak * skala, poz[2] * skala, poz[3] * skala) * obrot
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1 = kosc, p
	w.Parent = p
	return p
end

-- widoczne bryły ciała przypięte do kości (bez brył stroju)
local function przypiete(model, kosc)
	local w = {}
	local stroj = model:FindFirstChild(FOLDER)
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("WeldConstraint") or d:IsA("Weld") then
			local inny = (d.Part0 == kosc and d.Part1) or (d.Part1 == kosc and d.Part0) or nil
			if inny and inny:IsA("BasePart") and inny.Transparency < 0.9 and not (stroj and inny:IsDescendantOf(stroj)) then
				table.insert(w, inny)
			end
		end
	end
	return w
end

local SKALA_OSLONY = 1.16

-- osłony uszu w kształcie uszu rasy (jak StrojeKota): kopie brył ucha powiększone wokół środka ucha
local function oslonyUszu(model, uszy, rodzic, nowe)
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
					k.Name = string.format("oslona_%s_%02d", nazwa, i)
					k.Size = p.Size * SKALA_OSLONY
					k.CFrame = kosc.CFrame * (CFrame.new(srodek + (rel.Position - srodek) * SKALA_OSLONY) * rel.Rotation)
					k.Color = Color3.fromHex(if string.find(p.Name, "srodek") then uszy.srodek else uszy.kolor)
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

local function schowaj(model, wzorce)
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

local function definicja(id)
	return P[id] or S.poprawki[id]
end

function S.ma(id)
	return definicja(id) ~= nil
end

function S.zestaw(nazwa)
	return S.zestawyWojownika and S.zestawyWojownika[nazwa]
end

function S.zaloz(model, id, skala)
	local def = definicja(id)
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
	-- ROZSZERZENIE: powłoka chowa bryły ciała rasy na swoich kościach (klient i tak buduje kota od nowa po zmianie stroju)
	for _, nazwa in ipairs(def.zakrywa or {}) do
		local kosc = model:FindFirstChild(nazwa, true)
		if kosc and kosc:IsA("BasePart") then
			for _, p in ipairs(przypiete(model, kosc)) do
				p.Transparency = 1
			end
		end
	end
	for i, spec in ipairs(def.czesci) do
		local nazwy = if string.sub(spec.kosc, 1, 2) == "P:"
			then { { "Right" .. string.sub(spec.kosc, 3), false }, { "Left" .. string.sub(spec.kosc, 3), true } }
			else { { spec.kosc, false } }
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

function S.ukryjDodatkowo(model, id)
	local w = S.ukrywaDodatkowo[id]
	if w then
		schowaj(model, w)
	end
end

function S.znane(napis)
	if type(napis) ~= "string" then
		return ""
	end
	local w = {}
	for id in string.gmatch(napis, "[^,%s]+") do
		if definicja(id) then
			table.insert(w, id)
		elseif S.zestaw(id) then
			for _, cz in ipairs(S.zestaw(id)) do
				table.insert(w, cz)
			end
		end
	end
	return table.concat(w, ",")
end

function S.zalozListe(model, napis, skala)
	local nowe = {}
	for id in string.gmatch(S.znane(napis), "[^,]+") do
		for _, p in ipairs(S.zaloz(model, id, skala)) do
			table.insert(nowe, p)
		end
	end
	return nowe
end

function S.zdejmij(model)
	local f = model:FindFirstChild(FOLDER)
	if f then
		f:Destroy()
	end
end

return S
