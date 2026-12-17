--[[
	PrzygotowanieAktorow (PUSTYNIA) — swiat/pustynia_pas_gra, 17.12.2026 (agent Karola).

	Opcjonalny moduł kontenera: wspólne SerwerPotworow i KlientPotworow (swiat/las_potwory) wczytują go, jeśli leży
	w Moduly — serwer tuż przed kopiowaniem szablonów, klient tuż przed przygotowaniem aktorów. Las, Bagno i Dżungla
	go nie mają (ich aktorzy stoją w Workspace/TestWalki2/Aktorzy od budowy pakietu test_walki2).

	Pustynia nie dokłada rigów do TestWalki2 w Edit (pakiet test_walki2 bez zmian). W Play:
	  • SERWER kopiuje rigi Pawła ReplicatedStorage/PustyniaPotwory/Aktorzy/<id> (z zaczepami Punkt_Bron / Punkt_Pocisk /
	    Punkt_Piers) do Workspace/TestWalki2/Aktorzy (pod ziemią, zakotwiczony korzeń, zawsze wczytane u klienta)
	    i klipy ReplicatedStorage/PustyniaPotwory/Dane/<id> do Workspace/TestWalki2/Moduly/DaneAktorow. Z nich
	    SerwerPotworow robi szablony potworów w świecie, a odtwarzacz walki — aktorów sceny;
	  • KLIENT dopisuje do modułów odtwarzacza TEGO klienta wiersze tabeli aktorów, nazwy w walce i wygląd umiejętności
	    (Moduly/AktorzyPustyni), rejestruje EfektyPustyni (ReplicatedStorage/PustyniaPotwory/EfektyPustyni) i odpala
	    porażkę Strażnika (rozsypuje się po łupie) i Sfinksa (zapada się w wydmę) — jak próbne walki Pawła.
	Moduł niczego nie zwraca na zewnątrz poza stanem (gotowe, powod); błędy idą do Output z prefiksem kontenera.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local moduly = script.Parent
local kontener = moduly.Parent
local P = "[" .. kontener.Name .. "] "
local D: any = require(moduly:WaitForChild("AktorzyPustyni"))

local M: any = { gotowe = false, powod = nil }

-- kolejność stała (pozycje szablonów pod ziemią, komunikaty)
local IDS = {}
for id in D.aktorzy do
	table.insert(IDS, id)
end
table.sort(IDS)

local function zrodla(): (Instance?, Instance?, Instance?)
	local rs = ReplicatedStorage:WaitForChild("PustyniaPotwory", 10)
	local rigi = rs and rs:WaitForChild("Aktorzy", 10)
	local klipy = rs and rs:WaitForChild("Dane", 10)
	return rs, rigi, klipy
end

-- kopia rigu z zaczepami Punkt_<nazwa> na zaczepach modelu (jak WalkaKlient Pawła)
local function kopiaRigu(wzor: Model, punkty: { [string]: string }, n: number): Model
	local m = wzor:Clone()
	for nazwa, zaczep in punkty do
		if not m:FindFirstChild("Punkt_" .. nazwa, true) then
			local z = m:FindFirstChild(zaczep, true)
			if z and z:IsA("Attachment") then
				local a = Instance.new("Attachment")
				a.Name = "Punkt_" .. nazwa
				a.Position = z.Position
				a.Parent = z.Parent
			else
				warn(P .. wzor.Name .. ": brak zaczepu " .. zaczep .. " (Punkt_" .. nazwa .. ")")
			end
		end
	end
	local hrp = m:FindFirstChild("HumanoidRootPart")
	if hrp and hrp:IsA("BasePart") then
		hrp.Anchored = true
	end
	m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent -- szablon zawsze u klienta (odtwarzacz go klonuje)
	m:SetAttribute("Zrodlo", "swiat/pustynia_pas_gra (kopia ReplicatedStorage/PustyniaPotwory/Aktorzy w Play)")
	m:PivotTo(CFrame.new(-120 - 16 * n, -80, 214)) -- pod ziemią przy galerii; widać dopiero klon w scenie
	return m
end

------------------------------------------------------------------ serwer
local function serwer()
	local proto = workspace:WaitForChild("TestWalki2", 10)
	local aktorzy = proto and proto:WaitForChild("Aktorzy", 10)
	local modulyProtot = proto and proto:WaitForChild("Moduly", 10)
	local dane = modulyProtot and modulyProtot:WaitForChild("DaneAktorow", 10)
	local _, rigi, klipy = zrodla()
	if not (aktorzy and dane and rigi and klipy) then
		M.powod = "brak Workspace/TestWalki2 (Aktorzy, Moduly/DaneAktorow) albo ReplicatedStorage/PustyniaPotwory (Aktorzy, Dane)"
		warn(P .. "PrzygotowanieAktorow: " .. M.powod)
		return
	end
	local braki = {}
	for n, id in IDS do
		if not aktorzy:FindFirstChild(id) then
			local wzor = rigi:FindFirstChild(id)
			if wzor and wzor:IsA("Model") then
				kopiaRigu(wzor, D.punkty[id] or {}, n).Parent = aktorzy
			else
				table.insert(braki, id)
			end
		end
		if not dane:FindFirstChild(id) then
			local k = klipy:FindFirstChild(id)
			if k then
				k:Clone().Parent = dane
			else
				table.insert(braki, id .. " (klipy)")
			end
		end
	end
	if #braki > 0 then
		M.powod = "brak rigów w ReplicatedStorage/PustyniaPotwory: " .. table.concat(braki, ", ")
		warn(P .. "PrzygotowanieAktorow: " .. M.powod)
		return
	end
	M.gotowe = true
end

------------------------------------------------------------------ klient
local function wygladUmiejetnosci(Ch: any, Efekty: any)
	for id, zmianyUm in D.wyglad do
		local wyglad = {}
		for um, zmiany in zmianyUm do
			local w = table.clone(Ch.UMIEJETNOSCI[um] or {})
			for k, v in zmiany do
				w[k] = v
			end
			wyglad[um] = w
			for pole, rejestr in { pocisk = Efekty.POCISKI, wybuch = Efekty.WYBUCHY, aura = Efekty.WYBUCHY } do
				if w[pole] and rejestr and not rejestr[w[pole]] then
					warn(P .. "brak efektu " .. pole .. " = " .. tostring(w[pole]) .. " (" .. id .. "." .. um .. ")")
				end
			end
		end
		Ch.UMIEJETNOSCI_AKTORA[id] = wyglad
	end
end

local BOSSOWIE = { "straznik_klepsydry", "kamienny_sfinks" }

-- porażka Strażnika i Sfinksa: raz na walkę, gdy w scenie tego kontenera stoi ich lokalny model
local function pilnujPorazek(Odtwarzacz: any, EfektyPustyni: any)
	local obsluzona = false
	while kontener.Parent do
		if Odtwarzacz.czyTrwa() then
			local scena = if obsluzona then nil else kontener:FindFirstChild("ScenaLokalna")
			if scena then
				for _, d in scena:GetDescendants() do
					if d:IsA("Model") and d:GetAttribute("Lokalny") then
						for _, id in BOSSOWIE do
							if string.sub(d.Name, 1, #id) == id then
								obsluzona = true
								EfektyPustyni.porazka(kontener, id, Odtwarzacz)
								break
							end
						end
					end
					if obsluzona then
						break
					end
				end
			end
		else
			obsluzona = false
		end
		task.wait(0.25)
	end
end

local function klient()
	local proto = workspace:WaitForChild("TestWalki2", 10)
	local modulyProtot = proto and proto:WaitForChild("Moduly", 10)
	local mTabela = modulyProtot and modulyProtot:WaitForChild("TabelaAktorow", 10)
	if not mTabela then
		M.powod = "brak Workspace/TestWalki2/Moduly/TabelaAktorow"
		warn(P .. "PrzygotowanieAktorow: " .. M.powod)
		return
	end
	-- tabela aktorów od razu (KlientPotworow sprawdza ją zaraz po tym module)
	local Tabela: any = require(mTabela)
	for id, wpis in D.aktorzy do
		Tabela.aktorzy[id] = wpis
	end
	M.gotowe = true
	-- reszta w osobnym wątku: moduły odtwarzacza czekają na swoje zależności bez limitu
	task.spawn(function()
		local ok, blad = pcall(function()
			local Interfejs: any = require(modulyProtot:WaitForChild("InterfejsWalki2"))
			for id, nazwa in D.nazwy do
				Interfejs.NAZWY_AKTOROW[id] = nazwa
			end
			local Ch: any = require(modulyProtot:WaitForChild("Choreografie"))
			local Efekty: any = require(modulyProtot:WaitForChild("Efekty3D"))
			local rs = ReplicatedStorage:WaitForChild("PustyniaPotwory", 10)
			local mEf = rs and rs:WaitForChild("EfektyPustyni", 10)
			local EfektyPustyni: any = if mEf then require(mEf) else nil
			if EfektyPustyni then
				EfektyPustyni.zarejestruj(Efekty)
			else
				warn(P .. "brak ReplicatedStorage/PustyniaPotwory/EfektyPustyni — umiejętności w wyglądzie domyślnym")
			end
			wygladUmiejetnosci(Ch, Efekty)
			-- szablony od serwera (Persistent); gdyby nie dotarły — kopia lokalna z ReplicatedStorage
			local aktorzy = proto:WaitForChild("Aktorzy", 10)
			local _, rigi = zrodla()
			for n, id in IDS do
				local wzor = rigi and rigi:FindFirstChild(id)
				if aktorzy and wzor and wzor:IsA("Model") and not aktorzy:WaitForChild(id, 5) then
					kopiaRigu(wzor, D.punkty[id] or {}, n).Parent = aktorzy
					warn(P .. "szablon " .. id .. " nie przyszedł z serwera — kopia lokalna")
				end
			end
			local Odtwarzacz: any = require(modulyProtot:WaitForChild("OdtwarzaczWalki2"))
			if EfektyPustyni and type(EfektyPustyni.porazka) == "function" then
				pilnujPorazek(Odtwarzacz, EfektyPustyni)
			end
		end)
		if not ok then
			warn(P .. "PrzygotowanieAktorow (klient): " .. tostring(blad))
		end
	end)
end

if RunService:IsServer() then
	serwer()
else
	klient()
end
kontener:SetAttribute(if RunService:IsServer() then "AktorzyPustyniSerwer" else "AktorzyPustyniKlient",
	if M.gotowe then "ok" else tostring(M.powod))
return M
