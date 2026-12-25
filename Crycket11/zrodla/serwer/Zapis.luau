-- Zapis postępu w DataStore. Jeden klucz na gracza ("User_<UserId>", żeby Roblox mógł sam usunąć dane na żądanie), a w nim:
--   { wersja, dane = Stan.doZapisu, ostatnio = os.time() ostatniego zapisu (przyda się do zarobku offline), sesja = { id, czas } }
-- `sesja` to zamek: póki jakiś serwer go odnawia, inny nie wczyta ani nie nadpisze tych danych. Porzucony (serwer padł) wygasa po WAZNA sekundach.
-- Bez sklepu (prototyp z pliku na dysku) wszystko działa w pamięci i znika po wyjściu.
local Zapis = {}
Zapis.__index = Zapis
Zapis.WERSJA = 1
Zapis.WAZNA = 360 -- ważność zamka; autozapis co OKRES go odnawia
Zapis.OKRES = 120
local PROBY = 4 -- ile razy ponowić po błędzie
local CZEKANIE = 6 -- ile razy zapytać o zajęty zamek, co ok. 5 s

-- MIGRACJE[n](dane): z wersji n na n + 1. Przy zmianie kształtu zapisu podnieś WERSJA i dopisz krok, starych nie ruszaj.
Zapis.MIGRACJE = {}

-- o: { sklep = DataStore | nil, id = nazwa tej sesji serwera, teraz = os.time, czekaj = task.wait, blad = warn }
function Zapis.nowy(o)
	return setmetatable({ sklep = o.sklep, id = o.id, teraz = o.teraz or os.time, czekaj = o.czekaj or task.wait, blad = o.blad or warn, zajety = {} }, Zapis)
end
local function klucz(userId) return "User_" .. userId end

function Zapis:_kolejka(userId, f) -- operacje na jednym graczu po kolei, żeby szybki powrót nie wczytał danych sprzed zapisu
	while self.zajety[userId] do self.czekaj(0.1) end
	self.zajety[userId] = true
	local ok, a, b, c = pcall(f)
	self.zajety[userId] = nil
	if not ok then error(a, 0) end
	return a, b, c
end
-- zmiana(stary) → nowy | nil, wynik. Zwraca wynik ostatniej próby albo nil, gdy sklep nie odpowiada
function Zapis:_zmien(userId, zmiana)
	local przerwa = 1
	for proba = 1, PROBY do
		local wynik
		local ok, blad = pcall(function()
			self.sklep:UpdateAsync(klucz(userId), function(stary)
				local nowy
				nowy, wynik = zmiana(stary) -- sklep może zawołać to kilka razy; liczy się ostatni
				if nowy == nil then return nil end
				return nowy, { userId }
			end)
		end)
		if ok then return wynik end
		self.blad("Zapis gracza " .. userId .. ", próba " .. proba .. ": " .. tostring(blad))
		if proba < PROBY then
			self.czekaj(przerwa + math.random() * 0.3)
			przerwa *= 2
		end
	end
	return nil
end
local function mojZamek(self) return { id = self.id, czas = self.teraz() } end

-- → "ok", dane | nil (nowy gracz), ostatnio | nil      → "zajete" | "nowsza" | "blad": nie wolno wpuścić gracza z pustym stanem
-- jest(): czy gracz dalej jest w grze (przestajemy czekać, gdy wyszedł)
function Zapis:wczytaj(userId, jest)
	if not self.sklep then return "ok", nil, nil end
	return self:_kolejka(userId, function()
		local w
		for _ = 1, CZEKANIE do
			w = self:_zmien(userId, function(stary)
				if stary == nil then
					return { wersja = Zapis.WERSJA, sesja = mojZamek(self) }, { co = "ok" }
				end
				if type(stary) ~= "table" or type(stary.wersja) ~= "number" then return nil, { co = "blad" } end
				if stary.wersja > Zapis.WERSJA then return nil, { co = "nowsza" } end
				local z = stary.sesja
				if type(z) == "table" and z.id ~= self.id and self.teraz() - (tonumber(z.czas) or 0) < Zapis.WAZNA then return nil, { co = "zajete" } end
				stary.sesja = mojZamek(self) -- samo założenie zamka: danych jeszcze nie przerabiamy
				return stary, { co = "ok", dane = stary.dane, wersja = stary.wersja, ostatnio = stary.ostatnio }
			end)
			if not w then return "blad" end
			if w.co ~= "zajete" then break end
			if jest and not jest() then break end
			self.czekaj(5)
		end
		if w.co ~= "ok" then return w.co end
		if w.dane then
			for n = w.wersja, Zapis.WERSJA - 1 do Zapis.MIGRACJE[n](w.dane) end
		end
		return "ok", w.dane, w.ostatnio
	end)
end

-- koniec = true: oddaje zamek (gracz wychodzi). → "ok" | "stracona" (inny serwer przejął gracza) | "blad"
-- daneF() woła się dopiero, gdy przyjdzie kolej, więc zapisuje się najnowszy stan
function Zapis:zapisz(userId, daneF, koniec)
	if not self.sklep then return "ok" end
	return self:_kolejka(userId, function()
		local dane = daneF()
		return self:_zmien(userId, function(stary)
			local z = type(stary) == "table" and stary.sesja
			if not z or z.id ~= self.id then return nil, "stracona" end
			return { wersja = Zapis.WERSJA, dane = dane, ostatnio = self.teraz(), sesja = if koniec then nil else mojZamek(self) }, "ok"
		end) or "blad"
	end)
end
-- gracz wyszedł, zanim stan się wczytał: tylko oddaje zamek
function Zapis:oddaj(userId)
	if not self.sklep then return end
	self:_kolejka(userId, function()
		self:_zmien(userId, function(stary)
			if type(stary) ~= "table" or not stary.sesja or stary.sesja.id ~= self.id then return nil end
			stary.sesja = nil
			return stary
		end)
	end)
end
return Zapis
