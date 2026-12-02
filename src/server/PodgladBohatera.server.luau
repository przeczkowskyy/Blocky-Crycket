--[[
	PodgladBohatera — wartości z walki dla kart statystyk w oknie ekwipunku (Paweł 2.12.2026: „żeby staty broni się
	dodawały do moich statystyk… żeby damage się przeliczał pod Siłą… pety też mają zwiększać”).

	Karty w EQ pokazywały dotąd tylko atrybut gracza (+ procent drzewka), a podpisy pod nimi liczyły stare wzory
	(np. „CRIT 181%”). Ten skrypt bierze opis bohatera DOKŁADNIE taki, jaki dostaje walka — StanGracza/Sygnaly/Bohater
	(pakiet Karola, swiat/stan_gracza: atrybuty + drzewko + pety + kowal + kuźnia przez Modyfikatory) — i liczy z niego
	wartości tym samym silnikiem (src/server/Walka/Statystyki.wartosciPostaci). Niczego nie zmienia w grze.

	ReplicatedStorage/PodgladBohatera (RemoteFunction): InvokeServer() →
		{ ok, statystyki = { Strength, Constitution, Intelligence, Dexterity, Luck, Armor } (efektywne, z premiami),
		  zycie, ciosOd, ciosDo (zwykły cios z rozrzutem), krytyk, mnoznikKrytyka, unik, blok, pancerz, odpornosc, moc,
		  bron (obrażenia broni), zaklecie }
		| { ok = false, powod }
	Limit: 1 zapytanie na 0,3 s na gracza (Paweł 2.12: przeliczanie ma być szybkie). Uwaga: Sygnaly/Bohater przy okazji publikuje łup poprzedniej walki
	(tak jak przed każdą walką) — podgląd nie wywołuje go częściej niż co 0,3 s.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local Walka = script.Parent:WaitForChild("Walka")
local Statystyki = require(Walka:WaitForChild("Statystyki")) :: any
local Dane = require(Walka:WaitForChild("Dane")) :: any
local STALE = Dane.stale

local zdalna = RS:FindFirstChild("PodgladBohatera")
if not (zdalna and zdalna:IsA("RemoteFunction")) then
	zdalna = Instance.new("RemoteFunction")
	zdalna.Name = "PodgladBohatera"
	zdalna.Parent = RS
end

local ostatnio: { [Player]: number } = {}
local ATRYBUT = { sila = "Strength", kondycja = "Constitution", inteligencja = "Intelligence", zrecznosc = "Dexterity",
	szczescie = "Luck", pancerz = "Armor" }

local function bohaterF(): BindableFunction?
	local k = workspace:FindFirstChild("StanGracza")
	local s = k and k:FindFirstChild("Sygnaly")
	local f = s and s:FindFirstChild("Bohater")
	return if f and f:IsA("BindableFunction") then f else nil
end

local function zaokr(v: number, miejsc: number): number
	local m = 10 ^ miejsc
	return math.floor(v * m + 0.5) / m
end

;(zdalna :: RemoteFunction).OnServerInvoke = function(gracz: Player)
	local t = os.clock()
	if t - (ostatnio[gracz] or 0) < 0.3 then
		return { ok = false, powod = "za_szybko" }
	end
	ostatnio[gracz] = t
	local f = bohaterF()
	if not f then
		return { ok = false, powod = "brak_stanu" }
	end
	local ok, opis = pcall(f.Invoke, f, gracz)
	if not ok or type(opis) ~= "table" then
		return { ok = false, powod = "brak_bohatera" }
	end
	local ok2, w = pcall(Statystyki.wartosciPostaci, opis)
	if not ok2 or type(w) ~= "table" then
		warn("[PodgladBohatera] " .. tostring(w))
		return { ok = false, powod = "blad" }
	end
	local st = {}
	for pl, en in ATRYBUT do
		st[en] = (w.efektywne and w.efektywne[pl]) or 0
	end
	-- zwykły cios: cios × mnożnik zwykłego ciosu × rozrzut (rozrzut_min .. rozrzut_min + rozrzut_zakres)
	local zwykly = w.cios * (w.cios_zwykly or 1)
	return {
		ok = true,
		statystyki = st,
		zycie = w.zycie,
		ciosOd = math.floor(zwykly * STALE.rozrzut_min + 0.5),
		ciosDo = math.floor(zwykly * (STALE.rozrzut_min + STALE.rozrzut_zakres) + 0.5),
		krytyk = zaokr(w.krytyk, 4),
		mnoznikKrytyka = zaokr(w.mnoznik_krytyka, 2),
		unik = zaokr(w.unik, 4),
		blok = zaokr(w.blok, 4),
		pancerz = zaokr(w.pancerz, 1),
		odpornosc = zaokr(w.odpornosc, 1),
		moc = zaokr(w.moc, 2),
		bron = if type(opis.bron) == "table" then opis.bron.obrazenia else nil,
		zaklecie = if w.zaklecie ~= "" then w.zaklecie else nil,
	}
end

Players.PlayerRemoving:Connect(function(g)
	ostatnio[g] = nil
end)
