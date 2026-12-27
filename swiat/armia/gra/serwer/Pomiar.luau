--!nonstrict
-- Kocia armia: pomiar do panelu twórcy Roblox. Odpowiada na trzy pytania: gdzie nowi gracze odpadają, która baza jest za trudna i na co idą rybki.
-- Zdarzenia ze Studio Roblox sam pomija. Wszystko siedzi w pcall, bo pomiar nigdy nie może zatrzymać gry.
local A = game:GetService("AnalyticsService")
local POLE1, POLE2 = Enum.AnalyticsCustomFieldKeys.CustomField01.Name, Enum.AnalyticsCustomFieldKeys.CustomField02.Name
local M = {}
-- profil gracza → co uzbierało się od ostatniego wysłania (Roblox liczy każde zdarzenie, więc wysyłamy sumy raz na minutę)
local zbior: { [any]: any } = setmetatable({}, { __mode = "k" }) :: any
local function kubel(pr, ktory: string)
	local z = zbior[pr]
	if not z then z = { zrodla = {}, wydatki = {}, pudla = {} }; zbior[pr] = z end
	return z[ktory]
end
local function dodaj(pr, ktory: string, klucz: string, ile: number)
	if ile <= 0 then return end
	local k = kubel(pr, ktory)
	k[klucz] = (k[klucz] or 0) + ile
end

-- droga nowego gracza: 1 wejście, 2 po wstępie, 3 pierwsze pudło, 4 pierwsza walka, potem 4 + numer pokonanej bazy.
-- Numerów nie zmieniać: panel trzyma historię po numerze.
M.DROGA = { "Joined", "Intro Done", "First Box", "First Fight" }
function M.krok(plr, nr: number) pcall(A.LogOnboardingFunnelStepEvent, A, plr, nr, M.DROGA[nr]) end
function M.baza(plr, n: number) pcall(A.LogOnboardingFunnelStepEvent, A, plr, #M.DROGA + n, string.format("Base %02d", n)) end
-- każda walka: ile trwała (sekundy), w której bazie i z którego życia
function M.walka(plr, wygrana: boolean, baza: number, sekundy: number, zycie: number)
	pcall(A.LogCustomEvent, A, plr, if wygrana then "FightWon" else "FightLost", math.floor(sekundy + 0.5), { [POLE1] = string.format("Base %02d", baza), [POLE2] = "Life " .. zycie })
end
function M.krol(plr, padl: boolean, pkt: number, ilu: number)
	pcall(A.LogCustomEvent, A, plr, "KingInvasion", math.floor(pkt + 0.5), { [POLE1] = if padl then "Won" else "Lost", [POLE2] = "Throwers " .. ilu })
end
-- sen bez końca: jak głęboko, ile pięter w jednym śnie i od którego się zaczął
function M.sen(plr, pietro: number, ile: number, od: number)
	pcall(A.LogCustomEvent, A, plr, "DreamEnd", pietro, { [POLE1] = "Floors " .. (if ile >= 20 then "20+" elseif ile >= 10 then "10-19" elseif ile >= 5 then "5-9" else "1-4"), [POLE2] = "Start " .. od })
end
function M.zycie(plr, ktore: number) pcall(A.LogCustomEvent, A, plr, "NewLife", ktore) end

function M.zrodlo(pr, rodzaj: string, ile: number) dodaj(pr, "zrodla", rodzaj, ile) end
function M.wydatek(pr, co: string, ile: number) dodaj(pr, "wydatki", co, ile) end
function M.pudlo(pr, id: string, ile: number) dodaj(pr, "pudla", id, ile) end
-- raz na minutę i przy wyjściu gracza
function M.wyslij(plr, pr)
	local z = zbior[pr]
	if not z then return end
	zbior[pr] = nil
	for rodzaj, ile in z.zrodla do
		pcall(A.LogEconomyEvent, A, plr, Enum.AnalyticsEconomyFlowType.Source, "Fish", ile, pr.rybki, rodzaj)
	end
	for co, ile in z.wydatki do
		pcall(A.LogEconomyEvent, A, plr, Enum.AnalyticsEconomyFlowType.Sink, "Fish", ile, pr.rybki, Enum.AnalyticsEconomyTransactionType.Shop.Name, co)
	end
	for id, ile in z.pudla do pcall(A.LogCustomEvent, A, plr, "BoxOpened", ile, { [POLE1] = id }) end
end
return M
