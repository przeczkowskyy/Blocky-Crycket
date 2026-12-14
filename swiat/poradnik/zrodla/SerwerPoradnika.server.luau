--[[
	SerwerPoradnika — poradnik v2 (przebieg Karola z 14.12.2026 + jego dopisek tego dnia: ulepszanie oceny, biżuteria,
	drzewko; propozycja; Script, RunContext = Server, w kontenerze Workspace/Poradnik; budowa: swiat/poradnik/zbuduj.py).
	PROTOTYP TYLKO U KAROLA: działa tylko w Studio (poza Studio usuwa cały kontener), tylko dla konta z atrybutu kontenera
	TylkoDlaGracza (ustawia go zbuduj.py w Studio, numeru nie ma w repozytorium) i nie w próbach gry ze znacznikiem próby
	StanGracza (ZapisProbaDo), chyba że kontener ma PoradnikWProbie = true. Inni gracze w Team Create nie dostają niczego.

	JEDNA mechanika kroku (D.etapy[krok]): cel w świecie (D.cele), bon na darmowy wydatek (Sygnaly/SterowanieSerwera
	StanGracza, „bon” — opcjonalnie do ceny jednej sakwy), dar (Diamenty dokładnie na pierwszy węzeł drzewka — drzewko
	Pawła płaci z atrybutu Gems, bonu nie widzi), przygotowanie (nazwany haczyk niżej) i warunek końca:
		atrybut_gracza        — atrybut gracza = true (BramaOtwarta);
		atrybut_gracza_rosnie — liczba rośnie względem wejścia w krok (PetyLiczba);
		atrybut_gracza_zmiana — wartość inna niż przy wejściu w krok (SkillTree);
		atrybut_kontenera     — atrybut „<gracz>:…” kontenera innego pakietu (Kuznia.OstatnieWykucie / OstatnieUlepszenie /
		                        OstatnieZaklecie, Bizuteria.OstatnieOtwarcie); „ponow” (pudło koła) = bon wraca;
		walka                 — wygrana z gatunkiem D.walka.gatunek (LasPasGra/Sygnaly/WynikWalki); po niej składniki
		                        do D.kuznia.ile_skladnika haczykiem kuźni „daj_skladniki” (działa tylko w Studio);
		klient                — zgłoszenie klienta („plansza”, „pozegnanie”).
	Stan w profilu: Sygnaly/DanePakietu StanGracza, pakiet D.pakiet = { v, krok, koniec }. Atrybut kontenera
	PoradnikOdNowa = true: każde wejście od zera (brama zamknięta tylko w pamięci serwera bramy — atrybut gracza
	BramaOdNowa). Na czas poradnika atrybut gracza PoradnikTrwa = true (wskazówki celu swiat/wskazowki_gry milkną).
	Zdalne/ZdarzeniaPoradnika: serwer → klient "krok", { id, nr, razem, cel, krol } · "nagroda", { ile } · "rada", id
	· "koniec"; klient → serwer "gotowy" · "plansza" · "pozegnanie" (każde najwyżej co D.czasy.odstep_zdarzen_s).
	Haczyk testowy Sygnaly/SterowanieSerwera: ("stan", gracz?) · ("zdarzenie", gracz?, nazwa) · ("krok", gracz?, krok)
	· ("start", gracz?) — tylko w próbach.
]]
if not game:GetService("RunService"):IsStudio() then
	script.Parent:Destroy()
	return
end

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local kontener = script.Parent
local moduly = kontener:WaitForChild("Moduly")
local D = require(moduly:WaitForChild("DanePoradnika"))
local L = require(moduly:WaitForChild("LogikaPoradnika"))
local zdarzenia = kontener:WaitForChild("Zdalne"):WaitForChild("ZdarzeniaPoradnika")
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sterowanie = kontener:WaitForChild("Sygnaly"):WaitForChild("SterowanieSerwera")
-- @/proby

local A = D.atrybuty
local P = D.prefiks
local UP = Vector3.yAxis

local okL, nL, bledyL = L.sprawdzPrzypadki(D)
kontener:SetAttribute(A.zgodnosc, if okL then string.format("OK %d/%d", nL, nL) else "BŁĄD: " .. table.concat(bledyL, ", "))
if not okL then
	warn(P .. "logika ≠ przypadki wzorcowe: " .. table.concat(bledyL, ", "))
end

------------------------------------------------------------------ pomocnicze (cudze instancje tylko czytamy)
local function sciezka(tekst)
	local o = workspace
	for _, n in string.split(tekst, "/") do
		o = o and o:FindFirstChild(n)
	end
	return o
end

local function sygnal(nazwaKontenera, nazwa)
	local k = workspace:FindFirstChild(nazwaKontenera)
	local s = k and k:FindFirstChild("Sygnaly")
	local f = s and s:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function wolaj(f, a, b, c, d, e, g)
	if not f then
		return nil
	end
	local ok, w = pcall(function()
		return f:Invoke(a, b, c, d, e, g)
	end)
	if not ok then
		warn(P .. "wywołanie " .. f:GetFullName() .. ": " .. tostring(w))
		return nil
	end
	return w
end

local function punkt(o)
	if not o then
		return nil
	end
	if o:IsA("BasePart") then
		return o.Position
	elseif o:IsA("Model") then
		return o:GetPivot().Position
	end
	return nil
end

local function poziomo(v)
	local w = Vector3.new(v.X, 0, v.Z)
	return if w.Magnitude > 1e-3 then w.Unit else Vector3.new(0, 0, 1)
end

local function parametryPromienia()
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	local postacie = {}
	for _, g in Players:GetPlayers() do
		if g.Character then
			table.insert(postacie, g.Character)
		end
	end
	par.FilterDescendantsInstances = postacie
	par.RespectCanCollide = true
	return par
end

-- miejsce króla obok celu: pierwsze z kandydatów (bok z danych, potem drugi bok, potem prosto przed celem), do którego
-- od miejsca gracza nic nie zasłania na wysokości piersi i pod którym jest ziemia na wysokości stoiska (nie dach)
local function miejsceKrola(st, kier, bok, przod)
	local par = parametryPromienia()
	local prawo = kier:Cross(UP)
	for _, k in { { bok, przod }, { -bok, przod }, { 0, przod + 3 } } do
		local m = st + prawo * k[1] + kier * k[2]
		local a, b = st + UP * 3, m + UP * 3
		local zaslona = workspace:Raycast(a, b - a, par)
		local g = workspace:Raycast(m + UP * 4, -UP * 12, par)
		if not zaslona and g and math.abs(g.Position.Y - st.Y) < 2 then
			return g.Position
		end
	end
	local g = workspace:Raycast(st + prawo * bok + kier * przod + UP * 4, -UP * 12, par)
	return if g then g.Position else st + prawo * bok + kier * przod
end

-- moduł danych innego pakietu (tylko odczyt, np. cena sakwy, koszt węzła drzewka)
local function modul(korzen, nazwa)
	local m = korzen and korzen:FindFirstChild(nazwa, true)
	if not (m and m:IsA("ModuleScript")) then
		return nil
	end
	local ok, w = pcall(require, m)
	return if ok then w else nil
end

------------------------------------------------------------------ stan graczy
local stany = {} -- [gracz] = { st = { krok, koniec }, aktywny, odNowa, przed, bonCzas, ostatnie, dary }
local SG = D.stan_gracza

local function zapiszProfil(gracz, w)
	local r = wolaj(sygnal(SG.kontener, SG.dane), "zapisz", gracz, D.pakiet, L.doProfilu(D, w.st))
	if type(r) ~= "table" or r.ok ~= true then
		warn(P .. "zapis kroku w profilu nie wyszedł: " .. tostring(type(r) == "table" and r.powod or r))
	end
end

local function czytajProfil(gracz)
	return wolaj(sygnal(SG.kontener, SG.dane), "czytaj", gracz, D.pakiet)
end

local function czekajNaProfil(gracz)
	local t0 = os.clock()
	while gracz.Parent == Players and os.clock() - t0 < SG.maks_s do
		local v = gracz:GetAttribute(SG.wczytany)
		if v == true or (v == nil and os.clock() - t0 >= SG.czekaj_s) then
			return true
		end
		task.wait(0.25)
	end
	return gracz.Parent == Players
end

local function kuznia(a, b, c, d, e, g)
	return wolaj(sygnal(D.kuznia.kontener, D.kuznia.sterowanie), a, b, c, d, e, g)
end

-- bon na darmową akcję kroku (stan gracza); maks_sakwa = cena jednej sakwy krainy z danych biżuterii
local function ustawBon(gracz, krok)
	local f = sygnal(SG.kontener, SG.sterowanie)
	wolaj(f, "bon", gracz, nil)
	local e = D.etapy[krok]
	local b = e and e.bon
	if b then
		local info = { zrodlo = b.zrodlo, cel = b.cel, s = D.bon_s }
		if b.maks_sakwa then
			local DB = modul(workspace:FindFirstChild(D.bizuteria.kontener), D.bizuteria.dane)
			local k = DB and DB.krainy and DB.krainy[b.maks_sakwa]
			info.maks = if k and type(k.cena) == "number" then k.cena else nil
		end
		local r = wolaj(f, "bon", gracz, info)
		if type(r) ~= "table" or r.ok ~= true then
			warn(P .. "bon na " .. b.cel .. " nie wszedł: " .. tostring(type(r) == "table" and r.powod or r))
		end
	end
	local w = stany[gracz]
	if w then
		w.bonCzas = os.clock()
	end
end

-- cel kroku (położenie z instancji) i miejsce króla obok celu (znacznik miasteczka: stoisko i front budynku)
local function cel(klucz)
	local C = klucz and D.cele[klucz]
	if not C then
		return nil, nil
	end
	local p = punkt(sciezka(C.sciezka))
	local krolCf = nil
	if C.stoisko and C.kier then
		local st = Vector3.new(C.stoisko[1], C.stoisko[2], C.stoisko[3])
		local kier = poziomo(Vector3.new(C.kier[1], 0, C.kier[3]))
		local baza = if C.baza then Vector3.new(C.baza[1], C.baza[2], C.baza[3]) else st
		local g = miejsceKrola(baza, kier, C.krol_bok, C.krol_przod)
		krolCf = CFrame.lookAt(g, g + kier)
		p = p or st
	elseif C.od and p then
		local q = punkt(sciezka(C.od))
		local kier = if q then poziomo(q - p) else Vector3.xAxis
		local podstawa = Vector3.new(p.X, p.Y, p.Z)
		local g = miejsceKrola(podstawa, kier, C.krol_bok, C.krol_odl)
		krolCf = CFrame.lookAt(g, g + kier)
	end
	return p, krolCf
end

local function wyslij(gracz, w)
	local e = D.etapy[w.st.krok] or {}
	local p, krolCf = cel(e.cel)
	if e.swiat == false then
		p = nil
	end
	zdarzenia:FireClient(gracz, "krok", { id = w.st.krok, nr = L.numer(D, w.st.krok), razem = D.widoczne, cel = p, krol = krolCf })
end

local zdarzenie -- (gracz, nazwa) — niżej

------------------------------------------------------------------ przygotowania kroków (nazwane w D.etapy[krok].przygotuj)
local PRZYGOTUJ = {}

-- kowal: żeton krainy, gdy go brak (kucie go wymaga), i składniki do D.kuznia.ile_skladnika
function PRZYGOTUJ.skladniki_i_zeton(gracz)
	local K = D.kuznia
	local s = kuznia("stan", gracz)
	if type(s) ~= "table" then
		return
	end
	local tok = type(s.tokeny) == "table" and s.tokeny[K.kraina] or 0
	if type(tok) ~= "number" or tok < K.tokenow then
		kuznia("daj_tokeny", gracz, K.kraina, K.tokenow)
	end
	local ma = type(s.dane) == "table" and type(s.dane.skladniki) == "table" and s.dane.skladniki[K.skladnik] or 0
	local dolozyc = L.ileDolozyc(D, ma)
	if dolozyc > 0 then
		kuznia("daj_skladniki", gracz, { [K.skladnik] = dolozyc })
	end
end

-- ulepszenie: bez wykutego przedmiotu nie ma czego ulepszać — krok przechodzi sam
function PRZYGOTUJ.przedmiot_kuzni(gracz)
	local s = kuznia("stan", gracz)
	if type(s) == "table" and type(s.dane) == "table" and type(s.dane.egzemplarze) == "table" and #s.dane.egzemplarze == 0 then
		task.defer(zdarzenie, gracz, "pominiety")
	end
	-- koło ocen kuźni sprawdza Rybki na rolkę PRZED bonem (plik kuźni, nie zmieniamy) — zapisujemy, gdy gracz ich nie ma
	local DK = modul(workspace:FindFirstChild(D.kuznia.kontener), "DaneKuzni")
	local rolka = DK and DK.oceny and DK.oceny.kosztRolki and DK.oceny.kosztRolki[D.kuznia.kraina]
	local zloto = gracz:GetAttribute(SG.zloto)
	if type(zloto) == "number" and type(rolka) == "number" and zloto < rolka then
		kontener:SetAttribute("UwagaUlepszenia", string.format("za mało Rybek na sprawdzenie koła: %d < %d", zloto, rolka))
	end
end

-- mag: bez broni do zaklęcia krok przechodzi sam
-- (egzemplarze z profilu kuźni i sloty z jej danych — widok enchantera przez BindableFunction gubił listę)
local function maBronDoZaklecia(gracz, DK)
	local s = kuznia("stan", gracz)
	local lista = type(s) == "table" and type(s.dane) == "table" and s.dane.egzemplarze
	if type(lista) ~= "table" then
		return nil
	end
	for _, e in lista do
		local p = type(e) == "table" and DK.przedmioty[e.id]
		if p and table.find(DK.enchanter.sloty, p.slot) then
			return true
		end
	end
	return false
end

-- okno kuźni (plik Pawła) losuje przy rodzaju WEAPON slot broni albo drugiej ręki — co drugi gracz wykuwa tarczę,
-- której mag nie zaklnie. Wtedy król daje broń: darmowe wykucie broni haczykiem kuźni „wykuj_ziarno” (tylko Studio,
-- jak „daj_skladniki”; do wydania potrzebny zwykły sygnał kuźni albo wymuszenie broni w pierwszym wykuciu)
function PRZYGOTUJ.bron_maga(gracz)
	local DK = modul(workspace:FindFirstChild(D.kuznia.kontener), "DaneKuzni")
	if not (DK and DK.przedmioty and DK.enchanter and DK.enchanter.sloty) then
		return -- nie wiadomo — krok zostaje (lepiej czekać niż pominąć)
	end
	local ma = maBronDoZaklecia(gracz, DK)
	if ma ~= false then
		return
	end
	local K = D.kuznia
	PRZYGOTUJ.skladniki_i_zeton(gracz)
	local f = sygnal(SG.kontener, SG.sterowanie)
	local b = D.etapy.kowal.bon
	wolaj(f, "bon", gracz, { zrodlo = b.zrodlo, cel = b.cel, s = D.bon_s }) -- dokłada bon (bon maga zostaje)
	local w = kuznia("wykuj_ziarno", gracz, math.random(1, 999), K.kraina, DK.enchanter.sloty[1],
		{ [K.skladnik] = D.okna.minimum_kuzni })
	if type(w) == "table" and w.ok == true then
		kontener:SetAttribute("DarBroni", (kontener:GetAttribute("DarBroni") or 0) + 1)
		zdarzenia:FireClient(gracz, "rada", "bron")
		return
	end
	warn(P .. "dar broni nie wyszedł: " .. tostring(type(w) == "table" and (w.powod or w.tekst) or w))
	task.defer(zdarzenie, gracz, "pominiety")
end

-- dar Diamentów dokładnie na pierwszy węzeł drzewka (raz na przebieg poradnika): nagroda stanu gracza ze źródła Poradnik
local function darGemow(gracz, w)
	if w.dary.gemy then
		return
	end
	local DT = modul(RS:FindFirstChild("Shared"), D.drzewko.dane)
	local koszt = DT and DT[D.drzewko.koszt]
	if type(koszt) ~= "number" or koszt < 1 then
		return
	end
	w.dary.gemy = true
	local lup = { zloto = 0, doswiadczenie = 0, tokeny_krainy = 0, gemy = math.floor(koszt), shard_ewolucji = 0, kraina = "" }
	local r = wolaj(sygnal(SG.kontener, SG.sterowanie), "nagroda", gracz, lup, SG.zrodlo_daru)
	if type(r) ~= "table" or r.ok ~= true then
		warn(P .. "dar Diamentów nie wszedł: " .. tostring(type(r) == "table" and r.powod or r))
	end
end

-- wejście w krok: bon, dar, przygotowanie, wartość „przed” dla warunków rosnie / zmiana
local function wejscie(gracz, w)
	local krok = w.st.krok
	local e = D.etapy[krok] or {}
	ustawBon(gracz, krok)
	if e.dar == "gemy_wezla" then
		darGemow(gracz, w)
	end
	if e.przygotuj and PRZYGOTUJ[e.przygotuj] then
		local ok, blad = pcall(PRZYGOTUJ[e.przygotuj], gracz, w)
		if not ok then
			warn(P .. "przygotowanie " .. e.przygotuj .. ": " .. tostring(blad))
		end
	end
	local k = e.koniec
	if k and (k.rodzaj == "atrybut_gracza_rosnie" or k.rodzaj == "atrybut_gracza_zmiana") then
		w.przed = gracz:GetAttribute(k.atrybut)
	end
end

local function ustawKrok(gracz, w, nowy)
	local stary = w.st.krok
	w.st.krok = nowy
	if nowy == D.kroki[#D.kroki] then
		w.st.koniec = true
	end
	gracz:SetAttribute(A.krok, nowy)
	zapiszProfil(gracz, w)
	local stare = D.etapy[stary]
	if stare and stare.rada then
		zdarzenia:FireClient(gracz, "rada", stare.rada)
	end
	if w.st.koniec then
		w.aktywny = false
		wolaj(sygnal(SG.kontener, SG.sterowanie), "bon", gracz, nil)
		gracz:SetAttribute(A.trwa, false)
		zdarzenia:FireClient(gracz, "koniec")
		kontener:SetAttribute("Ukonczonych", (kontener:GetAttribute("Ukonczonych") or 0) + 1)
		return
	end
	wejscie(gracz, w)
	wyslij(gracz, w)
end

zdarzenie = function(gracz, nazwa)
	local w = stany[gracz]
	if not w or not w.aktywny then
		return
	end
	local n = L.nastepny(D, w.st.krok, nazwa)
	if n ~= w.st.krok then
		kontener:SetAttribute("OstatnieZdarzenie", w.st.krok .. " → " .. n .. " (" .. tostring(nazwa) .. ")")
		ustawKrok(gracz, w, n)
	end
end

------------------------------------------------------------------ warunki końca: jedno podłączenie na źródło
local function warunek(gracz)
	local w = stany[gracz]
	local e = w and w.aktywny and D.etapy[w.st.krok]
	return w, e and e.koniec
end

-- atrybuty gracza (wszystkie rodzaje „atrybut_gracza*” z danych) — podłączane raz na gracza
local function sluchajGracza(gracz)
	local atrybuty = {}
	for _, e in D.etapy do
		local k = e.koniec
		if k and k.atrybut and string.sub(k.rodzaj, 1, 14) == "atrybut_gracza" then
			atrybuty[k.atrybut] = true
		end
	end
	for atr in atrybuty do
		gracz:GetAttributeChangedSignal(atr):Connect(function()
			local w, k = warunek(gracz)
			if not (k and k.atrybut == atr) then
				return
			end
			local v = gracz:GetAttribute(atr)
			if (k.rodzaj == "atrybut_gracza" and v == true)
				or (k.rodzaj == "atrybut_gracza_rosnie" and type(v) == "number" and v > (tonumber(w.przed) or 0))
				or (k.rodzaj == "atrybut_gracza_zmiana" and v ~= w.przed) then
				zdarzenie(gracz, k.zdarzenie)
			end
		end)
	end
end

local podlaczone = {}
local function podlaczKontenery()
	for _, e in D.etapy do
		local k = e.koniec
		if k and k.rodzaj == "atrybut_kontenera" then
			local c = workspace:FindFirstChild(k.kontener)
			local klucz = k.kontener .. "/" .. k.atrybut
			if c and podlaczone[klucz] ~= c then
				podlaczone[klucz] = c
				c:GetAttributeChangedSignal(k.atrybut):Connect(function()
					local v = c:GetAttribute(k.atrybut)
					for g in stany do
						local _, kw = warunek(g)
						if kw and kw.rodzaj == "atrybut_kontenera" and kw.kontener == k.kontener and kw.atrybut == k.atrybut then
							local r = L.koniecZAtrybutu(kw, v, g.Name)
							if r == "koniec" then
								zdarzenie(g, kw.zdarzenie)
							elseif r == "ponow" then
								ustawBon(g, stany[g].st.krok) -- pudło koła: następna próba też darmowa
							end
						end
					end
				end)
			end
		end
	end
	-- walka: wygrana z gatunkiem kroku „walka”
	local k = workspace:FindFirstChild(D.walka.kontener)
	local s = k and k:FindFirstChild("Sygnaly")
	local ev = s and s:FindFirstChild(D.walka.sygnal)
	if ev and ev:IsA("BindableEvent") and podlaczone.walka ~= ev then
		podlaczone.walka = ev
		ev.Event:Connect(function(gracz, info)
			local w, kw = warunek(gracz)
			if kw and kw.rodzaj == "walka" and L.wygranaSlime(D, info) then
				local e = D.etapy[w.st.krok]
				if e.po == "skladniki" then
					task.spawn(function()
						task.wait(D.kuznia.dolozenie_po_s) -- najpierw zwykły łup kuźni z tej walki
						PRZYGOTUJ.skladniki_i_zeton(gracz)
						if gracz.Parent == Players then
							zdarzenia:FireClient(gracz, "nagroda", { ile = D.kuznia.ile_skladnika })
						end
					end)
				end
				zdarzenie(gracz, kw.zdarzenie)
			end
		end)
	end
end

------------------------------------------------------------------ start poradnika dla gracza
local function aktywuj(gracz, wymus)
	local kSG = workspace:FindFirstChild(SG.kontener)
	local odNowa = kontener:GetAttribute(A.od_nowa) == true
	local info = {
		studio = game:GetService("RunService"):IsStudio(), user_id = gracz.UserId, dla = kontener:GetAttribute(A.konto),
		proba_do = kSG and kSG:GetAttribute(SG.proba_do), teraz = os.time(),
		w_probie = kontener:GetAttribute(A.w_probie) == true, koniec = false, od_nowa = odNowa,
	}
	if wymus then
		info.dla, info.proba_do = gracz.UserId, nil
	end
	local r = L.czyUruchomic(D, info)
	if not r[1] then
		kontener:SetAttribute("OstatniaOdmowa", r[2])
		return
	end
	if odNowa then
		gracz:SetAttribute(A.brama_od_nowa, true) -- przed wczytaniem profilu: serwer bramy zacznie od zamkniętej bramy
	end
	if not czekajNaProfil(gracz) then
		return
	end
	local st = if odNowa then L.zProfilu(D, nil) else L.zProfilu(D, czytajProfil(gracz))
	info.koniec = st.koniec
	r = L.czyUruchomic(D, info)
	if not r[1] then
		kontener:SetAttribute("OstatniaOdmowa", r[2])
		return
	end
	local w = { st = st, aktywny = true, odNowa = odNowa, ostatnie = 0, dary = {} }
	stany[gracz] = w
	gracz:SetAttribute(A.trwa, true)
	gracz:SetAttribute(A.krok, st.krok)
	-- stan bramy musi być znany, zanim krok „krol” sprawdzi, czy brama jest już otwarta
	local t0 = os.clock()
	while gracz.Parent == Players and gracz:GetAttribute(D.brama.gotowa) ~= true and os.clock() - t0 < 20 do
		task.wait(0.2)
	end
	sluchajGracza(gracz)
	zapiszProfil(gracz, w)
	wejscie(gracz, w)
	wyslij(gracz, w)
	local k = (D.etapy[st.krok] or {}).koniec
	if k and k.rodzaj == "atrybut_gracza" and gracz:GetAttribute(k.atrybut) == true then
		zdarzenie(gracz, k.zdarzenie)
	end
	kontener:SetAttribute("Aktywnych", (kontener:GetAttribute("Aktywnych") or 0) + 1)
end

Players.PlayerAdded:Connect(function(g)
	task.spawn(aktywuj, g)
end)
for _, g in Players:GetPlayers() do
	task.spawn(aktywuj, g)
end
Players.PlayerRemoving:Connect(function(g)
	stany[g] = nil
end)

zdarzenia.OnServerEvent:Connect(function(gracz, rodzaj)
	local w = stany[gracz]
	if not w or not w.aktywny then
		return
	end
	local t = os.clock()
	if t - w.ostatnie < D.czasy.odstep_zdarzen_s then
		return
	end
	w.ostatnie = t
	local k = (D.etapy[w.st.krok] or {}).koniec
	if rodzaj == "gotowy" then
		wyslij(gracz, w)
	elseif k and k.rodzaj == "klient" and rodzaj == k.zdarzenie then
		zdarzenie(gracz, rodzaj)
	end
end)

-- pętla: podłączenia (kontenery mogą dojść później) i odnowienie bonu przed wygaśnięciem
task.spawn(function()
	while kontener.Parent do
		podlaczKontenery()
		for g, w in stany do
			local k = (D.etapy[w.st.krok] or {}).koniec
			-- krok z „ponow” (koło ocen): bon odnawiany co chwilę — pudło niczego nie kosztuje, także gdy dwa pudła z rzędu
			-- dają ten sam napis atrybutu (wtedy atrybut się nie zmienia i słuchacz nie dostaje zdarzenia)
			local odnow = if k and k.ponow then 1.5 else D.bon_s / 2
			if w.aktywny and g.Parent == Players and L.bon(D, w.st.krok) and os.clock() - (w.bonCzas or 0) > odnow then
				ustawBon(g, w.st.krok)
			end
		end
		task.wait(D.czasy.petla_serwera_s)
	end
end)

------------------------------------------------------------------ haczyk testowy
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
sterowanie.OnInvoke = function(polecenie, g, a)
	local gracz = if typeof(g) == "Instance" and g:IsA("Player") then g else Players:GetPlayers()[1]
	if not gracz then
		return { ok = false, powod = "brak_gracza" }
	end
	local w = stany[gracz]
	if polecenie == "stan" then
		return { ok = true, aktywny = w ~= nil and w.aktywny, krok = w and w.st.krok, koniec = w and w.st.koniec,
			odNowa = w and w.odNowa, odmowa = kontener:GetAttribute("OstatniaOdmowa"), profil = czytajProfil(gracz) }
	elseif polecenie == "zdarzenie" then
		zdarzenie(gracz, a)
		return { ok = true, krok = w and w.st.krok }
	elseif polecenie == "krok" then
		if not w or type(a) ~= "string" or not table.find(D.kroki, a) then
			return { ok = false, powod = "zly_krok" }
		end
		w.aktywny = true
		w.st.koniec = false
		ustawKrok(gracz, w, a)
		return { ok = true, krok = w.st.krok }
	elseif polecenie == "start" then
		task.spawn(aktywuj, gracz, true)
		return { ok = true }
	end
	return { ok = false, powod = "nieznane" }
end
-- @/proby

kontener:SetAttribute(A.gotowy, true)
