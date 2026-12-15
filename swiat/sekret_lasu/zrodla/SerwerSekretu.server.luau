--[[
	SerwerSekretu — sekret Lasu (playtest Pawła 13.12, #3b; pytanie 218). Status: propozycja.
	Mały kamień za Kamieniem Powrotu pasa (podpowiedź „???”, przytrzymaj E) → sekretna polanka w chmurach (kontener
	Workspace/SekretLasu, Polanka) → skrzynia raz na gracza → sztuka biżuterii D.przedmiot (Forest Spirit Totem, Rare)
	przez Workspace/Bizuteria/Sygnaly/Dar → Kamień Powrotu polanki wraca za głaz w lesie.

	Serwer rozstrzyga wszystko (logika w Moduly/LogikaSekretu): odległość postaci od kamyka / skrzyni / kamienia polanki
	(zasięg podpowiedzi + tolerancja), odstęp między prośbami, blokada w czasie przelotu kamery (atrybut BlokadaWalki,
	zakotwiczona postać), profil wczytany (StanGraczaWczytany ~= false), jedna prośba o skrzynię naraz, flaga D.flaga.
	Flaga to atrybut gracza z przedrostkiem „Sekret” — swiat/stan_gracza zapisuje go w profilu (D.zapis.atrybuty_prefiksy),
	tak jak PokonalStraznikaLasu. Ustawiamy ją PRZED wywołaniem biżuterii (dwa szybkie E nie dadzą dwóch sztuk), a gdy
	biżuteria odmówi (np. brak haczyka Dar, pełna szkatułka), zdejmujemy — skrzynię można otworzyć później.

	Workspace/Bizuteria/Sygnaly/Dar (BindableFunction biżuterii, tylko serwer):
		Invoke("sztuka", gracz, { id, kraina, zrodlo }) → { ok = true, uid, nowy, plus } | { ok = false, powod }
	Zdalne/ZdarzeniaSekretu (RemoteEvent, tylko serwer → klient):
		("komunikat", tekst) | ("przybycie", juzOtwarta) | ("powrot") | ("nagroda", { id, nazwa, rzadkosc, typ, nowy, plus })
	Atrybuty kontenera (Play): Gotowy, LicznikWejsc, LicznikNagrod, LicznikOdmow, LicznikBledowDaru, LicznikRatunkow,
	OstatniaNagroda.
]]
if not game:GetService("RunService"):IsStudio() then
	script.Parent:Destroy()
	return
end

local Players = game:GetService("Players")

local kontener = script.Parent
local moduly = kontener:WaitForChild("Moduly")
local D = require(moduly:WaitForChild("DaneSekretu"))
local L = require(moduly:WaitForChild("LogikaSekretu"))
local P = D.prefiks
local zdarzenia = kontener:WaitForChild("Zdalne"):WaitForChild("ZdarzeniaSekretu")

local function v3(t)
	return Vector3.new(t[1], t[2], t[3])
end

local KAMYK = v3(D.kamyk.punkt)
local SKRZYNIA = v3(D.skrzynia.punkt)
local KAMIEN_POLANKI = v3(D.kamienPolanki.punkt)

local stany = {} -- [gracz] = { ostatnio, trwa }
local liczniki = {}

local function dolicz(nazwa)
	liczniki[nazwa] = (liczniki[nazwa] or 0) + 1
	kontener:SetAttribute(nazwa, liczniki[nazwa])
end

local function stan(gracz)
	local s = stany[gracz]
	if not s then
		s = { ostatnio = -1e9, trwa = false }
		stany[gracz] = s
	end
	return s
end

local function postacGracza(gracz)
	local postac = gracz.Character
	local hum = postac and postac:FindFirstChildOfClass("Humanoid")
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if not postac or not hum or hum.Health <= 0 or not hrp or not hrp:IsA("BasePart") then
		return nil, nil
	end
	return postac, hrp
end

local function opisGracza(gracz, punkt)
	local _, hrp = postacGracza(gracz)
	local s = stan(gracz)
	return {
		zywy = hrp ~= nil,
		odleglosc = if hrp then (hrp.Position - punkt).Magnitude else nil,
		blokada = gracz:GetAttribute(D.atrybutBlokady) == true or (hrp ~= nil and hrp.Anchored),
		odOstatniego = os.clock() - s.ostatnio,
		wczytany = gracz:GetAttribute(D.atrybutWczytania),
		flaga = gracz:GetAttribute(D.flaga) == true,
		trwa = s.trwa,
	}
end

local function komunikat(gracz, powod)
	local klucz = L.tekstOdmowy(powod)
	if klucz and D.teksty[klucz] then
		zdarzenia:FireClient(gracz, "komunikat", D.teksty[klucz])
	end
end

-- przeniesienie postaci (okolica celu wczytana u gracza — miejsce ma włączony streaming)
local function przenies(gracz, cel)
	local postac, hrp = postacGracza(gracz)
	if not postac or not hrp then
		return false
	end
	local punkt = v3(cel.punkt)
	pcall(function()
		gracz:RequestStreamAroundAsync(punkt, 5)
	end)
	if gracz.Character ~= postac or postac.Parent == nil then
		return false
	end
	local patrz = v3(cel.patrz)
	local naWprost = Vector3.new(patrz.X, punkt.Y, patrz.Z)
	if (naWprost - punkt).Magnitude < 0.1 then
		naWprost = punkt + Vector3.new(0, 0, -1)
	end
	postac:PivotTo(CFrame.lookAt(punkt, naWprost))
	hrp.AssemblyLinearVelocity = Vector3.zero
	hrp.AssemblyAngularVelocity = Vector3.zero
	return true
end

------------------------------------------------------------------ kamyk „???” → polanka
local function naKamyku(gracz)
	local d = L.decyzjaKamyka(D, opisGracza(gracz, KAMYK))
	if d ~= "ok" then
		dolicz("LicznikOdmow")
		komunikat(gracz, d)
		return d
	end
	stan(gracz).ostatnio = os.clock()
	if not przenies(gracz, D.cel) then
		return "brak_postaci"
	end
	dolicz("LicznikWejsc")
	zdarzenia:FireClient(gracz, "przybycie", gracz:GetAttribute(D.flaga) == true)
	print(P .. gracz.Name .. " found the secret glade")
	return "ok"
end

------------------------------------------------------------------ skrzynia (raz na gracza)
local function sygnalDaru()
	local k = workspace:FindFirstChild(D.dar.kontener)
	local sy = k and k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild(D.dar.sygnal)
	if f and f:IsA("BindableFunction") then
		return f
	end
	return nil
end

local function naSkrzyni(gracz)
	local d = L.decyzjaSkrzyni(D, opisGracza(gracz, SKRZYNIA))
	if d ~= "ok" then
		dolicz("LicznikOdmow")
		komunikat(gracz, d)
		return d
	end
	local s = stan(gracz)
	s.trwa = true
	s.ostatnio = os.clock()
	-- flaga przed wywołaniem: druga prośba (także z innego skryptu) widzi już „juz”
	gracz:SetAttribute(D.flaga, true)
	local f = sygnalDaru()
	local ok, w = false, nil
	if f then
		ok, w = pcall(function()
			return f:Invoke(D.dar.polecenie, gracz,
				{ id = D.przedmiot.id, kraina = D.przedmiot.kraina, zrodlo = D.dar.zrodlo })
		end)
	end
	local udany = ok and L.flagaPoDarze(w)
	if not udany then
		local powod = if not f then "brak_haczyka" elseif not ok then "blad" elseif type(w) == "table" then tostring(w.powod) else "blad"
		if gracz.Parent == Players then
			gracz:SetAttribute(D.flaga, nil)
		end
		s.trwa = false
		dolicz("LicznikBledowDaru")
		warn(P .. "chest for " .. gracz.Name .. " not granted: " .. powod .. (if not ok and f then " (" .. tostring(w) .. ")" else ""))
		komunikat(gracz, powod)
		return powod
	end
	s.trwa = false
	dolicz("LicznikNagrod")
	kontener:SetAttribute("OstatniaNagroda", gracz.Name .. ":" .. D.przedmiot.id)
	zdarzenia:FireClient(gracz, "nagroda", { id = D.przedmiot.id, nazwa = D.przedmiot.nazwa, rzadkosc = D.przedmiot.rzadkosc,
		typ = D.przedmiot.typ, nowy = w.nowy == true, plus = tonumber(w.plus) or 0 })
	print(P .. gracz.Name .. " opened the secret chest: " .. D.przedmiot.nazwa)
	return "ok"
end

------------------------------------------------------------------ Kamień Powrotu polanki → za głaz w lesie
local function naPowrocie(gracz)
	local d = L.decyzjaPowrotu(D, opisGracza(gracz, KAMIEN_POLANKI))
	if d ~= "ok" then
		dolicz("LicznikOdmow")
		return d
	end
	stan(gracz).ostatnio = os.clock()
	if not przenies(gracz, D.powrot) then
		return "brak_postaci"
	end
	zdarzenia:FireClient(gracz, "powrot")
	return "ok"
end

------------------------------------------------------------------ podpowiedzi E (w Edit wyłączone; włącza je serwer)
local function podlacz(nazwa, fn)
	local pp = kontener:FindFirstChild(nazwa, true)
	if not pp or not pp:IsA("ProximityPrompt") then
		warn(P .. "missing prompt " .. nazwa)
		return
	end
	pp.Enabled = true
	pp.Triggered:Connect(function(gracz)
		local ok, blad = pcall(fn, gracz)
		if not ok then
			local s = stany[gracz]
			if s then
				s.trwa = false
			end
			warn(P .. nazwa .. ": " .. tostring(blad))
		end
	end)
end

podlacz(D.kamyk.podpowiedz, naKamyku)
podlacz(D.skrzynia.podpowiedz, naSkrzyni)
podlacz(D.kamienPolanki.podpowiedz, naPowrocie)

------------------------------------------------------------------ ratunek: kto spadnie z polanki, wraca na nią
task.spawn(function()
	while kontener.Parent do
		task.wait(D.polanka.co)
		for _, gracz in Players:GetPlayers() do
			local _, hrp = postacGracza(gracz)
			if hrp then
				local p = hrp.Position
				if L.ratunek(D, { p.X, p.Y, p.Z }) and przenies(gracz, D.cel) then
					dolicz("LicznikRatunkow")
				end
			end
		end
	end
end)

Players.PlayerRemoving:Connect(function(gracz)
	stany[gracz] = nil
end)

kontener:SetAttribute("Gotowy", true)

-- @proby
-- haczyk prób (Play): ("stan", gracz) | ("zapomnij", gracz) | ("kamyk" | "skrzynia" | "powrot", gracz) — ta sama
-- walidacja co prawdziwe E (odległość, odstęp, flaga); w wydaniu go nie ma (tools/publikacja_bc.json)
local sterowanie = kontener:FindFirstChild("Sygnaly") and kontener.Sygnaly:FindFirstChild("SterowanieSekretu")
if sterowanie and sterowanie:IsA("BindableFunction") then
	sterowanie.OnInvoke = function(polecenie, gracz)
		if polecenie == "zgodnosc" then
			return { ok = true, skrot = D.skrot }
		end
		if typeof(gracz) ~= "Instance" or not gracz:IsA("Player") then
			return { ok = false, powod = "zly_gracz" }
		end
		if polecenie == "stan" then
			local s = stan(gracz)
			return { ok = true, flaga = gracz:GetAttribute(D.flaga) == true, trwa = s.trwa, liczniki = liczniki }
		elseif polecenie == "zapomnij" then
			gracz:SetAttribute(D.flaga, nil)
			stan(gracz).ostatnio = -1e9
			return { ok = true }
		elseif polecenie == "kamyk" then
			return { ok = true, wynik = naKamyku(gracz) }
		elseif polecenie == "skrzynia" then
			return { ok = true, wynik = naSkrzyni(gracz) }
		elseif polecenie == "powrot" then
			return { ok = true, wynik = naPowrocie(gracz) }
		end
		return { ok = false, powod = "zla_akcja" }
	end
end
-- @/proby
