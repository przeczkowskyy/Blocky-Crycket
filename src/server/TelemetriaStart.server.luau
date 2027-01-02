--[[
	TelemetriaStart — włącza telemetrię gry (D-023, Karol 13.11.2026; dodane 25.12.2026 przed premierą) i prowadzi
	LEJEK WEJŚCIA: do którego momentu pierwszej godziny dochodzą nowi gracze i gdzie odpadają.

	Gdzie to widać: Creator Hub → gra → Analytics → Funnel (lejek „Onboarding”) i Explore (LoadingSeconds). Roblox
	rozkłada kroki na telefon, tablet i komputer sam. Zdarzenia działają tylko w opublikowanej grze; w Studio moduł
	liczy w pamięci, a ten skrypt wpisuje postęp w swoje atrybuty (LejekOstatni, LejekKroki) — do prób.

	Prywatność: zapisujemy same liczby zbiorcze, bez nazw i identyfikatorów graczy (opis: src/server/Telemetria).
	Błąd telemetrii nigdy nie zatrzymuje gry: moduł łapie własne błędy, a start jest w pcall.

	Kroki liczą się raz na gracza (powtórki pomija Roblox). Gdy gracz wróci w środku samouczka, liczy się dalej;
	pominięty krok zalicza się sam. NAZW I NUMERÓW nie zmieniać bez potrzeby: zmiana psuje porównanie dni.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local W_STUDIO = RunService:IsStudio()
local LADOWANIE_MAKS_S = 600 -- dłuższy czas z klienta uznajemy za pomyłkę (np. zegar wstrzymany w tle)

-- numer kroku → nazwa w panelu Roblox (Creator Hub jest po angielsku)
local KROKI = {
	"Joined", -- 1 wejście na serwer
	"Loading done", -- 2 ekran ładowania zamknięty (mówi o tym klient)
	"Class picked", -- 3
	"Race picked", -- 4
	"Gate opened", -- 5 samouczek: Król otworzył bramę
	"First fight won", -- 6
	"First forge", -- 7
	"Second fight won", -- 8 (do poradnika v3, 2.01.2027: „First upgrade”)
	"First spell", -- 9 (od poradnika v3 bez własnego zdarzenia: Roblox zalicza go razem z następnym)
	"First jewelry bag", -- 10 (jw.)
	"First pet", -- 11
	"Pet in the Yard", -- 12
	"First tree skill", -- 13
	"First quest", -- 14 (jw.)
	"Game Master roll", -- 15 (jw.)
	"Tutorial done", -- 16
	"Level 5", -- 17
	"Level 10", -- 18
	"Level 15", -- 19
	"Level 20", -- 20
	"Level 30", -- 21
	"Level 40", -- 22
	"Level 50", -- 23
}
-- PoradnikKrok mówi, co gracz ma ZROBIĆ teraz, więc wejście w krok = ukończony krok poprzedni
-- poradnik v3 (Karol 2.01.2027): te same numery dla tych samych chwil (pierwsza walka 6, kucie 7, pet 11, koniec 16), więc
-- dni sprzed zmiany i po niej można porównać; ulepszenie, zaklęcie, sakwa, quest i mistrz gier wypadły z poradnika
local PO_SAMOUCZKU: { [string]: number } = {
	slime = 5, kowal = 6, slime2 = 7, jajko = 8, zagroda = 11, drzewko = 12, koniec = 13, gotowe = 16,
}
local POZIOMY = { { 5, 17 }, { 10, 18 }, { 15, 19 }, { 20, 20 }, { 30, 21 }, { 40, 22 }, { 50, 23 } }

local okT, Telemetria = pcall(function()
	return require(script.Parent:WaitForChild("Telemetria", 10))
end)
if not okT or type(Telemetria) ~= "table" then
	warn("[Telemetria] Brak modułu — gra działa bez pomiaru")
	return
end
local okS, bladS = pcall(Telemetria.start)
if not okS then
	warn("[Telemetria] Start nieudany — gra działa bez pomiaru: " .. tostring(bladS))
	return
end

local function krok(gracz: Player, nr: number)
	local nazwa = KROKI[nr]
	if nazwa == nil or gracz.Parent ~= Players then
		return
	end
	local nowy = Telemetria.lejek(gracz, nr, nazwa)
	if W_STUDIO and nowy then
		script:SetAttribute("LejekOstatni", nr .. " " .. nazwa)
		local dotad = script:GetAttribute("LejekKroki")
		script:SetAttribute("LejekKroki", if type(dotad) == "string" then dotad .. "," .. nr else tostring(nr))
	end
end

-- klient mówi raz, że ekran ładowania się zamknął, i ile sekund minęło od startu gry (nie ufamy liczbie: sprawdzamy)
local ev = Instance.new("RemoteEvent")
ev.Name = "TelemetriaKlienta"
ev.Parent = RS
local zgloszone: { [Player]: boolean } = {}
ev.OnServerEvent:Connect(function(gracz: Player, sekundy: unknown)
	if zgloszone[gracz] then
		return
	end
	zgloszone[gracz] = true
	krok(gracz, 2)
	if type(sekundy) == "number" and sekundy == sekundy and sekundy >= 0 and sekundy <= LADOWANIE_MAKS_S then
		Telemetria.zdarzenie("LoadingSeconds", { wartosc = math.floor(sekundy + 0.5), gracz = gracz })
		if W_STUDIO then
			script:SetAttribute("LadowanieS", math.floor(sekundy + 0.5))
		end
	end
end)

local function sledz(gracz: Player)
	krok(gracz, 1)
	local function samouczek()
		local k = gracz:GetAttribute("PoradnikKrok")
		local nr = if type(k) == "string" then PO_SAMOUCZKU[k] else nil
		if nr then
			krok(gracz, nr)
		end
	end
	local function poziom()
		local lv = gracz:GetAttribute("Level")
		if type(lv) ~= "number" then
			return
		end
		for _, p in ipairs(POZIOMY) do
			if lv >= p[1] then
				krok(gracz, p[2])
			end
		end
	end
	local function klasa()
		if gracz:GetAttribute("Class") ~= nil then
			krok(gracz, 3)
		end
	end
	local function rasa()
		if gracz:GetAttribute("Race") ~= nil then
			krok(gracz, 4)
		end
	end
	gracz:GetAttributeChangedSignal("Class"):Connect(klasa)
	gracz:GetAttributeChangedSignal("Race"):Connect(rasa)
	gracz:GetAttributeChangedSignal("PoradnikKrok"):Connect(samouczek)
	gracz:GetAttributeChangedSignal("Level"):Connect(poziom)
	klasa()
	rasa()
	samouczek()
	poziom()
end

Players.PlayerAdded:Connect(sledz)
for _, gracz in ipairs(Players:GetPlayers()) do
	task.spawn(sledz, gracz)
end
Players.PlayerRemoving:Connect(function(gracz)
	zgloszone[gracz] = nil
end)
script:SetAttribute("Dziala", true)
