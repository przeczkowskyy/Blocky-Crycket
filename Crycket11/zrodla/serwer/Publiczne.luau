-- To, co widzą inni gracze: kto ma którą zagrodę i co w niej stoi oraz gdzie biega jego kotek. Klucze są tekstem: tostring(UserId).
-- Publiczne: { [userId] = { nazwa, zagroda, pety, but, skill, poziom, strefa } | false }, wysyłane tylko zmiany, najwyżej 2 razy na sekundę.
-- Poz (klient → serwer): Vector3 w układzie lobby (na pasach też), kąt, bieg 0–1, co (liczba 0–15, np. 1 = trenuje; serwer jej nie rozumie, tylko podaje dalej).
-- Poz (serwer → klient): { [userId] = { Vector3, kąt, bieg, co } }, 10 razy na sekundę, tylko inni gracze, którzy się ruszyli. Co PELNE raz idą wszyscy:
-- zdarzenie może zgubić pakiet, a wtedy kotek, który stanął, biegałby w miejscu; tak samo nowy gracz widzi tych, którzy stoją.
local Publiczne = {}
Publiczne.__index = Publiczne
local ZASIEG = 1000 -- dalej od środka lobby nikt nie stoi (ostatni pas kończy się ok. 450 studów od niego)
local PELNE = 10

local function liczba(x) return type(x) == "number" and x == x and math.abs(x) ~= math.huge end

function Publiczne.nowe(zdarzenie, poz)
	return setmetatable({ zdarzenie = zdarzenie, poz = poz, wpisy = {}, zmiany = {}, pozycje = {}, raz = 0 }, Publiczne)
end

local POLA = { but = true, skill = true, poziom = true, strefa = true, nrZagrody = true, zagroda = true }
local function opis(gracz, stan)
	local pety = {}
	for i, p in stan.zagroda do pety[i] = { uid = p.uid, id = p.id, wariant = p.wariant, rozmiar = p.rozmiar } end
	return { nazwa = gracz.DisplayName, zagroda = stan.nrZagrody, pety = pety, but = stan.but, skill = stan.skill, poziom = stan.poziom, strefa = stan.strefa }
end
-- zmiany: kawałek stanu, który właśnie idzie do gracza (nil = wszystko)
function Publiczne:stan(gracz, stan, zmiany)
	local wazne = zmiany == nil
	if zmiany then
		for pole in zmiany do wazne = wazne or POLA[pole] == true end
	end
	if not wazne then return end
	local id = tostring(gracz.UserId)
	self.wpisy[id] = opis(gracz, stan)
	self.zmiany[id] = self.wpisy[id]
end
function Publiczne:wyszedl(gracz)
	local id = tostring(gracz.UserId)
	self.pozycje[gracz] = nil
	if self.wpisy[id] then
		self.wpisy[id], self.zmiany[id] = nil, false
	end
end
function Publiczne:przywitaj(gracz) -- nowy gracz dostaje od razu wszystkich
	self.zdarzenie:FireClient(gracz, self.wpisy)
end
function Publiczne:wyslij()
	if next(self.zmiany) == nil then return end
	self.zdarzenie:FireAllClients(self.zmiany)
	self.zmiany = {}
end

function Publiczne:przyjmijPoz(gracz, p, kat, bieg, co)
	if typeof(p) ~= "Vector3" or not (liczba(p.X) and liczba(p.Y) and liczba(p.Z)) or p.Magnitude > ZASIEG or not liczba(kat) then return end
	bieg, co = if liczba(bieg) then math.clamp(bieg, 0, 1) else 0, if liczba(co) then math.clamp(math.floor(co), 0, 15) else 0
	local m = self.pozycje[gracz]
	kat %= 2 * math.pi
	if m and m[1] == p and m[2] == kat and m[3] == bieg and m[4] == co then return end
	self.pozycje[gracz] = { p, kat, bieg, co, swieze = true }
end
function Publiczne:wyslijPoz(gracze)
	local nowe = {}
	self.raz = (self.raz + 1) % PELNE
	for g, m in self.pozycje do
		if m.swieze or self.raz == 0 then
			m.swieze = nil
			nowe[g] = { m[1], m[2], m[3], m[4] }
		end
	end
	if next(nowe) == nil then return end
	for _, g in gracze do
		local w = {}
		for inny, m in nowe do
			if inny ~= g then w[tostring(inny.UserId)] = m end
		end
		if next(w) then self.poz:FireClient(g, w) end
	end
end
return Publiczne
