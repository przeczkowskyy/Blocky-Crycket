if not game:GetService("RunService"):IsStudio() then
	return
end
--[[
	SerwerPanelu — panel admina (Script, RunContext = Server, Workspace/PanelAdmina; pakiet swiat/panel_admina,
	Karol 5.12.2026: „panel adminowski, lekki … przymierzalnia — każda broń do ręki, każdy element zbroi … i opcja,
	żeby zresetować cały zapis albo stworzyć nowy save”). Status: propozycja (narzędzie twórców, nie część gry).

	Uprawnienia decyduje TYLKO ten serwer (klient niczego nie decyduje): admin = UserId z atrybutu kontenera Admini
	(„id,id,…”; zbuduj.py dokłada listę z ustawienia.json i konto, które buduje pakiet w Studio), właściciel miejsca
	(game.CreatorId; miejsce grupy: ranga ≥ RangaGrupyMin) albo — tylko w Studio i przy WszyscyWStudio = true —
	każdy (w Studio grają wyłącznie twórcy miejsca). Każde wywołanie sprawdza uprawnienia od nowa (pamięć na gracza).

	Zdalne/PanelAdmina (RemoteFunction; limit LimitZapytanS na gracza, operacje zapisu najwyżej co LimitZapisuS):
		"stan"            → { ok, admin, przymiarka = { id }, aktywna } | { ok = false, powod }
		"katalog"         → { ok, przedmioty = { { id, nazwa, klasa, kraina, slot, rzadkosc, ikona, zrodlo } } }
		"przymierz", id   → { ok, przymiarka } — przedmiot na kocie gracza (jeden na slot; ten sam = zdjęty)
		"zdejmij"         → { ok, przymiarka = {} } — kot bez niczego (także bez broni startowej)
		"wroc"            → { ok } — koniec przymiarki: wygląd z ekwipunku
		"zapis"           → { ok, stan, kopie } — stan zapisu i kopie zapasowe (StanGracza/Sygnaly/ZapisAdmina "kopie")
		"nowa_gra", slowo → { ok, przeniesienie } — slowo = SlowoPotwierdzenia („TAK”); kopia obecnego profilu, zapis
		                    od zera, potem gracz wchodzi na nowo (teleport do tej gry; w Studio — wyjście z komunikatem)
		"przywroc"        → { ok, przeniesienie } — najnowsza kopia wraca (obecny zapis idzie do kopii)
		"tester_gor"      → { ok, sprzet } — 23.12.2026, skrót dla testerów: kopia obecnego zapisu, potem poziom, Rybki
		                    i pokonani Strażnicy z atrybutów Tester… oraz sprzęt Pustyni (Kuznia/Sygnaly/Sklep
		                    "zestaw_testera"); gracz zostaje w grze, Szczyty ma od razu w teleporcie
	Przymiarka to TYLKO wygląd: atrybut gracza PrzymiarkaAdmina („id,id,…”), który czyta klient kotów
	(src/client/KotRasySwiatClient) zamiast ekwipunku. Zapis, ekwipunek, kuźnia i statystyki walki bez zmian; atrybut
	nie trafia do zapisu (przedrostki zapisu: swiat/stan_gracza, D.zapis.atrybuty_prefiksy).
		"test_…"          → narzędzia testowe (24.12.2026, Paweł): walki, dane, sceny — Moduly/SerwerTestow, tylko w Studio
		                    („stan” podaje wtedy testy = true i klient dokłada zakładki testowe)
	Atrybut kontenera BezPrzeniesienia = true (tylko Studio, próba w Play): po nowej grze gracz zostaje w grze.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TeleportService = game:GetService("TeleportService")

local kontener = script.Parent
local L = require(kontener:WaitForChild("Moduly"):WaitForChild("LogikaPanelu"))
local zdalne: RemoteFunction = kontener:WaitForChild("Zdalne"):WaitForChild("PanelAdmina")

local ATR = kontener:GetAttribute("AtrybutPrzymiarki") or "PrzymiarkaAdmina"
local LIMIT = kontener:GetAttribute("LimitZapytanS") or 0.15
local LIMIT_ZAPISU = kontener:GetAttribute("LimitZapisuS") or 3
local MAKS = kontener:GetAttribute("MaksPrzymiarki") or 12
local SLOWO = kontener:GetAttribute("SlowoPotwierdzenia") or "TAK"
local P = "[PanelAdmina] "
local W_STUDIO = RunService:IsStudio()

-- narzędzia testowe: tylko w Studio (w opublikowanej grze akcje „test_…” są odrzucane, a moduł się nie wczytuje)
local testy: any = nil
if W_STUDIO then
	local ok, w = pcall(function()
		return require(kontener.Moduly:WaitForChild("SerwerTestow", 10))
	end)
	if ok and type(w) == "table" and w.obsluz then
		testy = w
	else
		warn(P .. "narzędzia testowe niedostępne: " .. tostring(w))
	end
end

local admin: { [Player]: boolean } = {}
local ostatnie: { [Player]: number } = {}
local ostatniZapis: { [Player]: number } = {}
local zajety: { [Player]: boolean } = {}

local function jestAdminem(gracz: Player): boolean
	local w = admin[gracz]
	if w ~= nil then
		return w
	end
	local tworca = if game.CreatorType == Enum.CreatorType.User then game.CreatorId else 0
	local wStudio = W_STUDIO and kontener:GetAttribute("WszyscyWStudio") ~= false
	w = L.czyAdmin(gracz.UserId, kontener:GetAttribute("Admini"), tworca, wStudio)
	if not w and game.CreatorType == Enum.CreatorType.Group then
		local ok, ranga = pcall(function()
			return gracz:GetRankInGroup(game.CreatorId)
		end)
		w = ok and type(ranga) == "number" and ranga >= (kontener:GetAttribute("RangaGrupyMin") or 254)
	end
	admin[gracz] = w
	return w
end

------------------------------------------------------------------ katalog (raz na serwer, przy pierwszym otwarciu)
local katalog, poId = nil, nil

local function wymagaj(m: Instance?): any
	if m and m:IsA("ModuleScript") then
		local ok, w = pcall(require, m)
		if ok and type(w) == "table" then
			return w
		end
	end
	return nil
end

local function zbudujKatalog()
	local z = { bronie = {}, zbroje = {}, indeks = {}, ikony = {}, wojownik = {}, stroje = {} }
	local bk = RS:FindFirstChild("BronieKlas")
	if bk then
		for _, a in bk:GetChildren() do
			if a:IsA("Accessory") then
				table.insert(z.bronie, { id = a.Name, a = a:GetAttributes() })
			end
		end
	end
	local zk = RS:FindFirstChild("ZbrojeKota")
	if zk then
		for _, m in zk:GetChildren() do
			if m:IsA("Model") then
				table.insert(z.zbroje, { id = m.Name, a = m:GetAttributes() })
			end
		end
	end
	local sh = RS:FindFirstChild("Shared")
	local indeks = wymagaj(sh and sh:FindFirstChild("IndeksPrzedmioty"))
	if indeks and type(indeks.przedmioty) == "table" then
		z.indeks = indeks.przedmioty
	end
	z.ikony = wymagaj(sh and sh:FindFirstChild("IkonyPrzedmiotow")) or {}
	local stroje = wymagaj(sh and sh:FindFirstChild("StrojeKota"))
	if stroje and type(stroje.przedmioty) == "table" then
		z.stroje = stroje.przedmioty
	end
	local sp = workspace:FindFirstChild("StrojeProba")
	local moduly = sp and sp:FindFirstChild("Moduly")
	local woj = wymagaj(moduly and moduly:FindFirstChild("StrojeKotaWojownika"))
	if woj and type(woj.przedmioty) == "table" then
		z.wojownik = woj.przedmioty
	end
	katalog = L.katalog(z)
	poId = {}
	for _, w in katalog do
		poId[w.id] = w
	end
	kontener:SetAttribute("KatalogPrzedmiotow", #katalog)
end

local function dajKatalog()
	if katalog == nil then
		zbudujKatalog()
	end
	return katalog, poId
end

------------------------------------------------------------------ przymiarka (sam wygląd)
local function przymiarka(gracz: Player): { string }
	return L.lista(gracz:GetAttribute(ATR))
end

local function ustawPrzymiarke(gracz: Player, lista: { string }?)
	if lista == nil then
		gracz:SetAttribute(ATR, nil)
	else
		gracz:SetAttribute(ATR, L.napis(lista))
	end
end

------------------------------------------------------------------ zapis (swiat/stan_gracza, Sygnaly/ZapisAdmina)
local function sygnalZapisu(): BindableFunction?
	local s = workspace:FindFirstChild("StanGracza")
	local sy = s and s:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild("ZapisAdmina")
	return if f and f:IsA("BindableFunction") then f else nil
end

local function zapisAdmina(polecenie: string, gracz: Player, wsad: any?)
	local f = sygnalZapisu()
	if not f then
		return { ok = false, powod = "brak_stanu_gracza" }
	end
	local ok, w = pcall(function()
		return f:Invoke(polecenie, gracz, wsad)
	end)
	if not ok or type(w) ~= "table" then
		warn(P .. "ZapisAdmina " .. polecenie .. ": " .. tostring(w))
		return { ok = false, powod = "blad" }
	end
	return w
end

-- skrót testera: sprzęt daje kuźnia (egzemplarze jak wykute); bez kuźni gracz ma Rybki i wykuwa sam
local function sprzetTestera(gracz: Player): (number, string?)
	local k = workspace:FindFirstChild("Kuznia")
	local sy = k and k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild("Sklep")
	if not (f and f:IsA("BindableFunction")) then
		return 0, "brak_kuzni"
	end
	local ok, w = pcall(function()
		return f:Invoke("zestaw_testera", gracz, kontener:GetAttribute("TesterKraina"))
	end)
	if not ok or type(w) ~= "table" or w.ok ~= true then
		return 0, if ok and type(w) == "table" then tostring(w.powod) else "blad"
	end
	return w.ile or 0, nil
end

local function testerGor(gracz: Player)
	local w = zapisAdmina("tester", gracz, {
		poziom = kontener:GetAttribute("TesterPoziom"), zloto = kontener:GetAttribute("TesterRybki"),
		straznicy = L.lista(kontener:GetAttribute("TesterStraznicy")),
	})
	if w.ok then
		w.sprzet, w.powodSprzetu = sprzetTestera(gracz)
	end
	return w
end

-- po nowej grze / przywróceniu: rekord czeka na ponowne wejście — gracz wchodzi na nowo (start jak nowy gracz)
local function przenies(gracz: Player): string
	if W_STUDIO and kontener:GetAttribute("BezPrzeniesienia") == true then
		return "bez_przeniesienia"
	end
	local tekst = kontener:GetAttribute(if W_STUDIO then "TekstWyjsciaStudio" else "TekstWyjscia")
		or "Your save was changed. Please rejoin."
	task.delay(1.5, function()
		if not gracz.Parent then
			return
		end
		if W_STUDIO == false then
			local ok, blad = pcall(function()
				TeleportService:TeleportAsync(game.PlaceId, { gracz })
			end)
			if ok then
				-- teleport nie doszedł do skutku: po chwili zwykłe wyjście z komunikatem
				task.delay(20, function()
					if gracz.Parent then
						gracz:Kick(tekst)
					end
				end)
				return
			end
			warn(P .. "teleport: " .. tostring(blad))
		end
		gracz:Kick(tekst)
	end)
	return if W_STUDIO then "wyjscie" else "teleport"
end

------------------------------------------------------------------ zdalne
local AKCJE = { stan = true, katalog = true, przymierz = true, zdejmij = true, wroc = true, zapis = true,
	nowa_gra = true, przywroc = true, tester_gor = true }
local ZAPISOWE = { nowa_gra = true, przywroc = true, tester_gor = true } -- zmiana zapisu: najwyżej co LimitZapisuS
local ostatniOdczyt: { [Player]: number } = {}

local function obsluz(gracz: Player, akcja: string, arg: any)
	if akcja == "stan" then
		return { ok = true, admin = true, przymiarka = przymiarka(gracz), aktywna = gracz:GetAttribute(ATR) ~= nil,
			slowo = SLOWO, testy = testy ~= nil }
	elseif akcja == "katalog" then
		local k = dajKatalog()
		return { ok = true, przedmioty = k }
	elseif akcja == "przymierz" then
		if not L.idOk(arg) then
			return { ok = false, powod = "zly_przedmiot" }
		end
		local _, mapa = dajKatalog()
		if mapa[arg] == nil then
			return { ok = false, powod = "nieznany_przedmiot" }
		end
		local nowa = L.przymierz(przymiarka(gracz), mapa, arg, MAKS)
		ustawPrzymiarke(gracz, nowa)
		return { ok = true, przymiarka = nowa }
	elseif akcja == "zdejmij" then
		ustawPrzymiarke(gracz, {})
		return { ok = true, przymiarka = {} }
	elseif akcja == "wroc" then
		ustawPrzymiarke(gracz, nil)
		return { ok = true, przymiarka = {} }
	elseif akcja == "zapis" then
		return zapisAdmina("kopie", gracz)
	elseif akcja == "tester_gor" then
		return testerGor(gracz)
	elseif akcja == "nowa_gra" or akcja == "przywroc" then
		if akcja == "nowa_gra" and (type(arg) ~= "string" or #arg > 16 or string.upper(arg) ~= SLOWO) then
			return { ok = false, powod = "potwierdzenie" }
		end
		local w = zapisAdmina(akcja, gracz)
		if w.ok then
			ustawPrzymiarke(gracz, nil)
			w.przeniesienie = przenies(gracz)
			print(P .. string.format("%s: gracz %d — %s", akcja, gracz.UserId, w.przeniesienie))
		end
		return w
	end
	if testy and testy.AKCJE[akcja] then
		return testy.obsluz(gracz, akcja, arg)
	end
	return { ok = false, powod = "nieznana_akcja" }
end

zdalne.OnServerInvoke = function(gracz: Player, akcja: any, arg: any)
	if typeof(gracz) ~= "Instance" or not gracz:IsA("Player") or type(akcja) ~= "string"
		or not (AKCJE[akcja] or (testy and testy.AKCJE[akcja])) then
		return { ok = false, powod = "zle_zapytanie" }
	end
	local t = os.clock()
	if t - (ostatnie[gracz] or 0) < LIMIT then
		return { ok = false, powod = "za_szybko" }
	end
	ostatnie[gracz] = t
	if not jestAdminem(gracz) then
		return { ok = false, powod = "brak_uprawnien" }
	end
	if akcja == "zapis" then
		-- odczyt kopii (DataStore): najwyżej co pół limitu zapisu
		if t - (ostatniOdczyt[gracz] or -1e9) < LIMIT_ZAPISU / 2 then
			return { ok = false, powod = "za_szybko" }
		end
		ostatniOdczyt[gracz] = t
	end
	if ZAPISOWE[akcja] then
		if zajety[gracz] or t - (ostatniZapis[gracz] or -1e9) < LIMIT_ZAPISU then
			return { ok = false, powod = "za_szybko" }
		end
		ostatniZapis[gracz] = t
		zajety[gracz] = true
	end
	local ok, w = pcall(obsluz, gracz, akcja, arg)
	zajety[gracz] = nil
	if ok then
		return w
	end
	warn(P .. akcja .. ": " .. tostring(w))
	return { ok = false, powod = "blad" }
end

Players.PlayerRemoving:Connect(function(gracz: Player)
	admin[gracz] = nil
	ostatnie[gracz] = nil
	ostatniZapis[gracz] = nil
	ostatniOdczyt[gracz] = nil
	zajety[gracz] = nil
	if testy then
		testy.wyszedl(gracz)
	end
end)

kontener:SetAttribute("SerwerPaneluGotowy", true)
