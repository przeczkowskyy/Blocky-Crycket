--[[
	LogikaSekretu — czysta logika sekretu Lasu (swiat/sekret_lasu): decyzje serwera bez instancji Roblox, żeby testy
	(testy/test_sekretu.py, interpreter tools/walka/luau_mini.py) sprawdzały dokładnie to, co rozstrzyga SerwerSekretu.

	s (opis gracza od serwera) = { zywy, odleglosc, blokada, odOstatniego, wczytany, flaga, trwa }
	  wczytany: atrybut StanGraczaWczytany (nil = zapis wyłączony, false = profil się wczytuje, true = wczytany).
	Wynik: "ok" albo powód odmowy (napis).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local L = {}

local function liczba(v: any): boolean
	return type(v) == "number" and v == v and v ~= math.huge and v ~= -math.huge
end

local function wZasiegu(punkt: any, s: any): boolean
	return liczba(s.odleglosc) and s.odleglosc >= 0 and s.odleglosc <= punkt.zasieg + punkt.tolerancja
end

local function zaSzybko(D: any, s: any): boolean
	return liczba(s.odOstatniego) and s.odOstatniego < D.odstepS
end

-- „???” za Kamieniem Powrotu: przeniesienie na polankę
function L.decyzjaKamyka(D: any, s: any): string
	if s.zywy ~= true then
		return "brak_postaci"
	end
	if s.blokada == true then
		return "blokada"
	end
	if not wZasiegu(D.kamyk, s) then
		return "za_daleko"
	end
	if zaSzybko(D, s) then
		return "za_szybko"
	end
	return "ok"
end

-- skrzynia: raz na gracza; profil musi być wczytany (inaczej flaga z zapisu mogłaby jeszcze nie wrócić)
function L.decyzjaSkrzyni(D: any, s: any): string
	if s.zywy ~= true then
		return "brak_postaci"
	end
	if not wZasiegu(D.skrzynia, s) then
		return "za_daleko"
	end
	if s.trwa == true then
		return "trwa"
	end
	if zaSzybko(D, s) then
		return "za_szybko"
	end
	if s.wczytany == false then
		return "wczytywanie"
	end
	if s.flaga == true then
		return "juz"
	end
	return "ok"
end

-- Kamień Powrotu polanki: z powrotem za kamień w lesie
function L.decyzjaPowrotu(D: any, s: any): string
	if s.zywy ~= true then
		return "brak_postaci"
	end
	if not wZasiegu(D.kamienPolanki, s) then
		return "za_daleko"
	end
	if zaSzybko(D, s) then
		return "za_szybko"
	end
	return "ok"
end

-- spadł z polanki: w poziomie blisko polanki (promień + margines), a nisko pod trawą
function L.ratunek(D: any, p: any): boolean
	if type(p) ~= "table" or not (liczba(p[1]) and liczba(p[2]) and liczba(p[3])) then
		return false
	end
	local c = D.polanka.srodek
	local dx, dz = p[1] - c[1], p[3] - c[3]
	local r = D.polanka.promien + D.polanka.margines
	return dx * dx + dz * dz <= r * r and p[2] < c[2] - D.polanka.ponizej
end

-- flaga po odpowiedzi biżuterii: przed wywołaniem ustawiona (brak podwójnego odbioru), po odmowie zdjęta
function L.flagaPoDarze(odpowiedz: any): boolean
	return type(odpowiedz) == "table" and odpowiedz.ok == true
end

-- komunikat dla gracza po odmowie (klucz D.teksty albo nil = bez komunikatu)
function L.tekstOdmowy(powod: string): string?
	if powod == "juz" or powod == "wczytywanie" or powod == "blokada" then
		return powod
	end
	if powod == "pelny_plecak" then
		return "pelny"
	end
	if powod == "brak_haczyka" or powod == "nieczynna" or powod == "zajety" or powod == "blad" or powod == "zle_argumenty"
		or powod == "zla_akcja" then
		return "zamknieta"
	end
	return nil
end

return L
