--!strict
--[[
	Pojedynki — wyzwania między graczami, punkty i tygodniowy ranking (Paweł 1.01.2027, D-373). Zasady i liczby:
	src/shared/PojedynkiDane.luau, ekran: src/client/PojedynkiClient.client.luau, wypłaty nagród: NagrodyWspolne.

	WALKA. Gracz A wyzywa B (E przy graczu) → B przyjmuje → serwer bierze opisy OBU postaci ze stanu gracza
	(Sygnaly/Bohater: statystyki, sprzęt, pety, umiejętności), liczy jedną walkę silnikiem krain i daje każdemu jego dziennik:
	A zwykły, B w lustrze (Dane.lustro). Klient niczego nie liczy i nie przysyła żadnych liczb. Odtwarzacz walk pyta o dziennik
	przez Workspace/Pojedynki/Zdalne/RozpocznijWalke2 — jak przy potworach. Przegrany nic nie traci poza punktami.

	PUNKTY. Liczą się od poniedziałku 00:00 UTC. Najwyżej Dane.PARA_DZIENNIE walk dziennie z tą samą osobą daje punkty i Rybki.
	Zapis w profilu, pakiet „pojedynki”: { t = tydzień, p = punkty, w = wygrane, l = przegrane, d = doba, n = walk dziś,
	pary = { [UserId] = walk dziś }, stare = { t, p }? } — stare: poprzedni tydzień, za który nagroda jeszcze czeka.

	RANKING. OrderedDataStore Dane.MAGAZYN, zakres „t<tydzień>”, klucz = UserId. W Studio tylko pamięć serwera (próby nie
	trafiają do prawdziwej tabeli). Miejsce za zamknięty tydzień = 1 + ilu graczy miało więcej punktów (remis = to samo miejsce).

	Zdalne w ReplicatedStorage.PojedynkiZdalne:
	    Zapytaj (RemoteFunction): "stan" → { ok, zaS, punkty, wygrane, przegrane, miejsce?, lista = { { n, id, p } },
	        nagroda = { miejsce, punkty, prog }? } · "odbierz" → { ok, miejsce, prog, rybki, diamenty, pety, przedmiot } | { ok = false, powod }
	    Zdarzenie (RemoteEvent): klient → "wyzwij", UserId · "odpowiedz", UserId, tak · "anuluj"
	        serwer → "zaproszenie", { id, nazwa, poziom, rasa, s } · "zamknij", UserId · "info", kod, nazwa ·
	        "start", { klasa, przeciwnik, poziom, arena }
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserService = game:GetService("UserService")

local Dane = require(RS:WaitForChild("Shared"):WaitForChild("PojedynkiDane")) :: any
local Wspolne = require(script.Parent:WaitForChild("NagrodyWspolne") :: any) :: any

local P = "[Pojedynki] "
local W_STUDIO = RunService:IsStudio()
local CO_ODSWIEZ_S = 60 -- czytanie tabeli tygodnia
local CO_ZAPIS_S = 10 -- zapis zmienionych punktów
local PO_KONCU_S = 120 -- tyle po północy w poniedziałek czekamy, aż inne serwery dopiszą ostatnie punkty

local Telemetria: any = nil
pcall(function()
	Telemetria = require(script.Parent:WaitForChild("Telemetria", 5) :: any)
end)
local los = Random.new()

------------------------------------------------------------------ obiekty
local function obiekt(rodzic: Instance, klasa: string, nazwa: string): any
	local o = rodzic:FindFirstChild(nazwa)
	if o and o:IsA(klasa) then
		return o
	end
	if o then
		o:Destroy()
	end
	local n = Instance.new(klasa)
	n.Name = nazwa
	n.Parent = rodzic
	return n
end
local zdalne = obiekt(RS, "Folder", "PojedynkiZdalne")
local zapytaj: RemoteFunction = obiekt(zdalne, "RemoteFunction", "Zapytaj")
local zdarzenie: RemoteEvent = obiekt(zdalne, "RemoteEvent", "Zdarzenie")
local kontener = obiekt(workspace, "Folder", Dane.KONTENER)
local walkaF: RemoteFunction = obiekt(obiekt(kontener, "Folder", "Zdalne"), "RemoteFunction", "RozpocznijWalke2")

------------------------------------------------------------------ stan gracza
local function sygnal(nazwa: string): BindableFunction?
	local k = workspace:FindFirstChild("StanGracza")
	if not k or k:GetAttribute("SerwerStanuGotowy") ~= true then
		return nil
	end
	local sy = k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function wolaj(nazwa: string, ...: any): any
	local f = sygnal(nazwa)
	if not f then
		return nil
	end
	local args = table.pack(...)
	local ok, w = pcall(function()
		return (f :: BindableFunction):Invoke(table.unpack(args, 1, args.n))
	end)
	if not ok then
		warn(P .. nazwa .. ": " .. tostring(w))
		return nil
	end
	return w
end

local function liczba(v: any): number
	return if type(v) == "number" and v == v and v >= 0 then math.floor(v) else 0
end

-- pakiet gracza w bieżącym tygodniu i dniu (nowy tydzień: stare punkty do pola `stare`); nil = profil się wczytuje
local function czytaj(gracz: Player): any
	local wczytany = gracz:GetAttribute("StanGraczaWczytany")
	if not sygnal("DanePakietu") or not (wczytany == true or (wczytany == nil and W_STUDIO)) then
		return nil
	end
	local z = wolaj("DanePakietu", "czytaj", gracz, Dane.PAKIET)
	local v = if type(z) == "table" then z else {}
	local teraz = os.time()
	local t, d = Dane.tydzien(teraz), teraz // 86400
	local w: any = { t = liczba(v.t), p = liczba(v.p), w = liczba(v.w), l = liczba(v.l), d = liczba(v.d), n = liczba(v.n),
		pary = if type(v.pary) == "table" then v.pary else {}, stare = if type(v.stare) == "table" then v.stare else nil }
	if w.t ~= t then
		if w.p > 0 then
			w.stare = { t = w.t, p = w.p }
		end
		w.t, w.p, w.w, w.l = t, 0, 0, 0
	end
	if w.d ~= d then
		w.d, w.n, w.pary = d, 0, {}
	end
	return w
end

local function zapisz(gracz: Player, v: any): boolean
	local w = wolaj("DanePakietu", "zapisz", gracz, Dane.PAKIET, v)
	return type(w) == "table" and w.ok == true
end

------------------------------------------------------------------ tabela tygodnia
local pamiec: { [number]: { [string]: number } } = {} -- tylko Studio
local magazyny: { [number]: any } = {}

local function magazyn(t: number): any
	if not magazyny[t] then
		magazyny[t] = game:GetService("DataStoreService"):GetOrderedDataStore(Dane.MAGAZYN, "t" .. t)
	end
	return magazyny[t]
end

-- najlepsi tygodnia: { { id, p } } malejąco, najwyżej Dane.LICZONYCH; nil = nie udało się przeczytać
local function wczytajTabele(t: number): { any }?
	local lista = {}
	if W_STUDIO then
		for id, p in pamiec[t] or {} do
			table.insert(lista, { id = tonumber(id) or 0, p = p })
		end
		table.sort(lista, function(a, b)
			return a.p > b.p
		end)
		return lista
	end
	local ok, blad = pcall(function()
		local strony = magazyn(t):GetSortedAsync(false, 100, 1)
		while true do
			for _, x in ipairs(strony:GetCurrentPage()) do
				table.insert(lista, { id = tonumber(x.key) or 0, p = x.value })
			end
			if strony.IsFinished or #lista >= Dane.LICZONYCH then
				break
			end
			strony:AdvanceToNextPageAsync()
		end
	end)
	if not ok then
		warn(P .. "tabela tygodnia " .. t .. ": " .. tostring(blad))
		return nil
	end
	return lista
end

local doZapisu: { [string]: { t: number, p: number } } = {} -- [UserId] = punkty do wpisania
local function zapiszPunkty(id: string)
	local x = doZapisu[id]
	if not x then
		return
	end
	doZapisu[id] = nil
	if W_STUDIO then
		pamiec[x.t] = pamiec[x.t] or {}
		pamiec[x.t][id] = x.p
		return
	end
	local ok, blad = pcall(function()
		magazyn(x.t):SetAsync(id, x.p)
	end)
	if not ok then
		warn(P .. "zapis punktów: " .. tostring(blad))
		doZapisu[id] = doZapisu[id] or x
	end
end

local nazwy: { [number]: string } = {}
local function dopiszNazwy(lista: { any })
	local brak = {}
	for i = 1, math.min(#lista, Dane.NA_LISCIE) do
		if not nazwy[lista[i].id] then
			table.insert(brak, lista[i].id)
		end
	end
	if #brak == 0 then
		return
	end
	local ok, info = pcall(function()
		return UserService:GetUserInfosByUserIdsAsync(brak)
	end)
	if ok then
		for _, u in ipairs(info) do
			nazwy[u.Id] = u.DisplayName
		end
	end
end

local tabela: { any } = {} -- bieżący tydzień, ostatni odczyt
local tabelaT = 0
local zamknieta: { t: number, lista: { any } }? = nil -- poprzedni tydzień (już się nie zmienia)

-- lista na teraz: odczyt z magazynu + świeże punkty graczy z tego serwera
local function listaTeraz(): { any }
	local t = Dane.tydzien(os.time())
	local jest: { [number]: number } = {}
	if tabelaT == t then
		for _, x in ipairs(tabela) do
			jest[x.id] = x.p
		end
	end
	for _, g in ipairs(Players:GetPlayers()) do
		local p = g:GetAttribute("PunktyRankingu")
		if type(p) == "number" and g:GetAttribute("TydzienRankingu") == t then
			jest[g.UserId] = if p > 0 then p else nil
			nazwy[g.UserId] = g.DisplayName
		end
	end
	local lista = {}
	for id, p in jest do
		table.insert(lista, { id = id, p = p })
	end
	table.sort(lista, function(a, b)
		return a.p > b.p or (a.p == b.p and a.id < b.id)
	end)
	return lista
end

local function miejsceZ(lista: { any }, punkty: number, pelna: boolean): number
	local n = 1
	for _, x in ipairs(lista) do
		if x.p > punkty then
			n += 1
		end
	end
	return if pelna and n > Dane.LICZONYCH then Dane.LICZONYCH + 1 else n
end

local function publikujMiejsca()
	local lista = listaTeraz()
	for _, g in ipairs(Players:GetPlayers()) do
		local p = g:GetAttribute("PunktyRankingu")
		g:SetAttribute("MiejsceRankingu", if type(p) == "number" and p > 0 then miejsceZ(lista, p, true) else nil)
	end
end

local function pokazPunkty(gracz: Player, v: any)
	gracz:SetAttribute("TydzienRankingu", v.t)
	gracz:SetAttribute("PunktyRankingu", v.p)
end

-- zamknięty tydzień t (nil = jeszcze nie policzony)
local function tabelaZamknieta(t: number): { any }?
	if zamknieta and zamknieta.t == t then
		return zamknieta.lista
	end
	local teraz = os.time()
	if t >= Dane.tydzien(teraz - PO_KONCU_S) then
		return nil
	end
	local lista = wczytajTabele(t)
	if lista and t == Dane.tydzien(teraz) - 1 then
		zamknieta = { t = t, lista = lista }
	end
	return lista
end

------------------------------------------------------------------ okno
local function nagrodaCzeka(v: any): any
	local s = v.stare
	if not s or liczba(s.p) <= 0 then
		return nil
	end
	local lista = tabelaZamknieta(liczba(s.t))
	if not lista then
		return nil
	end
	local m = miejsceZ(lista, liczba(s.p), true)
	local prog = Dane.prog(m, liczba(s.p))
	return if prog then { miejsce = m, punkty = liczba(s.p), prog = prog } else nil
end

local function stan(gracz: Player): any
	local v = czytaj(gracz)
	if not v then
		return { ok = false, powod = "wczytywanie" }
	end
	pokazPunkty(gracz, v)
	local lista = listaTeraz()
	dopiszNazwy(lista)
	local w = {}
	for i = 1, math.min(#lista, Dane.NA_LISCIE) do
		w[i] = { n = nazwy[lista[i].id] or "???", id = lista[i].id, p = lista[i].p }
	end
	return { ok = true, zaS = Dane.doKonca(os.time()), punkty = v.p, wygrane = v.w, przegrane = v.l, lista = w,
		miejsce = if v.p > 0 then miejsceZ(lista, v.p, true) else nil, nagroda = nagrodaCzeka(v) }
end

local function odbierz(gracz: Player): any
	local v = czytaj(gracz)
	if not v then
		return { ok = false, powod = "wczytywanie" }
	end
	local n = nagrodaCzeka(v)
	if not n then
		return { ok = false, powod = "brak" }
	end
	-- odczyt zamkniętej tabeli mógł trwać: pakiet czytamy jeszcze raz, a zapis i wypłata idą już bez przerwy
	v = czytaj(gracz)
	if not v or not v.stare then
		return { ok = false, powod = "brak" }
	end
	local stare = v.stare
	v.stare = nil
	if not zapisz(gracz, v) then
		return { ok = false, powod = "blad" }
	end
	local pr = Dane.PROGI[n.prog]
	local d = Wspolne.daj(gracz, { rybki = Dane.rybki(pr.walki, gracz:GetAttribute("Level")), diamenty = pr.diamenty,
		jajka = pr.jajka, przedmiot = pr.przedmiot }, Dane.ZRODLO)
	if not d.ok then
		v.stare = stare
		zapisz(gracz, v)
		return { ok = false, powod = d.powod }
	end
	task.spawn(wolaj, "ZapiszTeraz", gracz)
	if Telemetria and type(Telemetria.zdarzenie) == "function" then
		pcall(Telemetria.zdarzenie, "nagroda_rankingu_" .. n.prog)
	end
	print(string.format("%s%s: nagroda za miejsce %d (%d pkt)", P, gracz.Name, n.miejsce, n.punkty))
	d.miejsce, d.prog = n.miejsce, n.prog
	return d
end

local ostatnie: { [Player]: number } = {}
local zajety: { [Player]: boolean } = {}
zapytaj.OnServerInvoke = function(gracz: Player, akcja: any, ...: any)
	local t = os.clock()
	if t - (ostatnie[gracz] or -math.huge) < 0.4 or zajety[gracz] then
		return { ok = false, powod = "za_szybko" }
	end
	ostatnie[gracz] = t
	local f = if akcja == "stan" then stan elseif akcja == "odbierz" then odbierz else nil
	if not f then
		return { ok = false, powod = "nieznane" }
	end
	zajety[gracz] = true
	local ok, w = pcall(f, gracz)
	zajety[gracz] = nil
	if not ok then
		warn(P .. tostring(w))
		return { ok = false, powod = "blad" }
	end
	return w
end

------------------------------------------------------------------ wyzwania
type Zaproszenie = { od: Player, doKogo: Player, doCzasu: number }
local zaproszenia: { [Player]: Zaproszenie } = {} -- [wyzwany] = zaproszenie (jedno naraz)
local przerwa: { [string]: number } = {} -- "<od>:<do>" = os.clock(), od kiedy wolno zaprosić znowu
local odmowy: { [string]: number } = {}
local walczyDo: { [Player]: number } = {} -- koniec pokazu walki (najszybsze tempo gracza)
local gotowe: { [Player]: any } = {} -- odpowiedź dla odtwarzacza, czeka na RozpocznijWalke2
local wyslano: { [Player]: number } = {}

local function klucz(a: Player, b: Player): string
	return a.UserId .. ":" .. b.UserId
end

local function korzen(g: Player): BasePart?
	local p = g.Character
	local hrp = p and p:FindFirstChild("HumanoidRootPart")
	local hum = p and p:FindFirstChildOfClass("Humanoid")
	return if hrp and hrp:IsA("BasePart") and hum and hum.Health > 0 then hrp else nil
end

-- dlaczego gracz nie może teraz walczyć (nil = może)
local function zajetosc(g: Player): string?
	if g:GetAttribute("PoradnikTrwa") == true or type(g:GetAttribute("Class")) ~= "string" then
		return "poradnik"
	elseif g:GetAttribute("AutoWalka") == true or g:GetAttribute("BlokadaWalki") == true or not korzen(g)
		or (walczyDo[g] or 0) > os.clock() then
		return "zajety"
	end
	return nil
end

local function blisko(a: Player, b: Player, zasieg: number): boolean
	local x, y = korzen(a), korzen(b)
	return x ~= nil and y ~= nil and (x.Position - y.Position).Magnitude <= zasieg
end

local function zamknij(z: Zaproszenie)
	if zaproszenia[z.doKogo] == z then
		zaproszenia[z.doKogo] = nil
	end
	if z.doKogo.Parent then
		zdarzenie:FireClient(z.doKogo, "zamknij", z.od.UserId)
	end
end

local function wyzwij(od: Player, id: any)
	local t = os.clock()
	if t - (wyslano[od] or -math.huge) < 1 then
		return
	end
	wyslano[od] = t
	local b = if type(id) == "number" then Players:GetPlayerByUserId(id) else nil
	if not b or b == od or not blisko(od, b, Dane.ZASIEG + 8) then
		return
	end
	local nazwa = b.DisplayName
	if zajetosc(od) then
		return
	elseif zajetosc(b) or zaproszenia[b] then
		zdarzenie:FireClient(od, "info", if zajetosc(b) == "poradnik" then "poradnik" else "zajety", nazwa)
		return
	end
	for _, z in zaproszenia do
		if z.od == od then
			zdarzenie:FireClient(od, "info", "juz_wyslane", z.doKogo.DisplayName)
			return
		end
	end
	local k = klucz(od, b)
	if t < (przerwa[k] or 0) then
		zdarzenie:FireClient(od, "info", "poczekaj", nazwa)
		return
	end
	przerwa[k] = t + Dane.PRZERWA_PARY_S
	local z: Zaproszenie = { od = od, doKogo = b, doCzasu = t + Dane.WAZNE_S }
	zaproszenia[b] = z
	zdarzenie:FireClient(b, "zaproszenie", { id = od.UserId, nazwa = od.DisplayName, poziom = od:GetAttribute("Level"),
		rasa = od:GetAttribute("Race"), miejsce = od:GetAttribute("MiejsceRankingu"), s = Dane.WAZNE_S })
	zdarzenie:FireClient(od, "info", "wyslane", nazwa)
	task.delay(Dane.WAZNE_S + 0.5, function()
		if zaproszenia[b] == z then
			zamknij(z)
			if od.Parent then
				zdarzenie:FireClient(od, "info", "brak_odpowiedzi", nazwa)
			end
		end
	end)
end

local function silnik(): any
	local k = workspace:FindFirstChild("LasPasGra")
	local m = k and k:FindFirstChild("Moduly")
	local w = m and m:FindFirstChild("Walka")
	local s = w and w:FindFirstChild("Silnik")
	if not (s and s:IsA("ModuleScript")) then
		return nil
	end
	local ok, S = pcall(require, s)
	return if ok and type(S) == "table" and type(S.symuluj) == "function" then S else nil
end

-- wynik walki dla jednego gracza: punkty, Rybki, napis na kartę
local function rozlicz(g: Player, rywal: Player, wygrana: boolean, zysk: number): (string, number)
	local v = czytaj(g)
	if not v then
		return "", 0
	end
	local para = tostring(rywal.UserId)
	local ile = liczba(v.pary[para])
	local wolno = ile < Dane.PARA_DZIENNIE
	local rybki = 0
	local przed = v.p
	if wygrana then
		v.w += 1
	else
		v.l += 1
	end
	if wolno then
		v.p = if wygrana then v.p + zysk else math.max(0, v.p - Dane.zaPrzegrana(zysk))
		if v.n < Dane.PLATNE_DZIENNIE then
			rybki = Dane.rybki(if wygrana then Dane.WALKI_WYGRANA else Dane.WALKI_PRZEGRANA, g:GetAttribute("Level"))
		end
	end
	v.n += 1
	v.pary[para] = ile + 1
	if not zapisz(g, v) then
		return "", 0
	end
	pokazPunkty(g, v)
	if v.p ~= przed then
		doZapisu[tostring(g.UserId)] = { t = v.t, p = v.p }
	end
	if rybki > 0 then
		local d = wolaj("SterowanieSerwera", "nagroda", g,
			{ zloto = rybki, gemy = 0, doswiadczenie = 0, tokeny_krainy = 0, kraina = "" }, Dane.ZRODLO)
		if type(d) ~= "table" or d.ok ~= true then
			rybki = 0
		end
	end
	if not wolno then
		return string.format("NO POINTS: %d DUELS A DAY WITH THE SAME PLAYER", Dane.PARA_DZIENNIE), rybki
	end
	local zmiana = v.p - przed
	return string.format("%s%d RANK POINTS  (%d THIS WEEK)", if zmiana < 0 then "-" else "+", math.abs(zmiana), v.p), rybki
end

local function tempo(g: Player): number
	return math.clamp(1 + math.floor(tonumber(g:GetAttribute("ST_BattleSpeed")) or 0), 1, 4)
end

local function ciosPremia(opis: any): number
	local c = type(opis.premie) == "table" and opis.premie.cios
	return if type(c) == "number" then c else 0 -- ułamek, więc bez liczba()
end
local function zMocniejszymCiosem(opis: any, cios: number, razy: number): any
	local o = table.clone(opis)
	o.premie = if type(o.premie) == "table" then table.clone(o.premie) else {}
	o.premie.cios = math.clamp((1 + cios) * razy - 1, -0.5, 3)
	return o
end

local function rozpocznij(a: Player, b: Player): string?
	local S = silnik()
	local opisA, opisB = wolaj("Bohater", a), wolaj("Bohater", b)
	if not S or type(opisA) ~= "table" or type(opisB) ~= "table" then
		return "blad"
	end
	local ziarno = los:NextInteger(1, 2147483646)
	local ok, walka = pcall(S.symuluj, opisA, { postac = opisB }, ziarno)
	-- dwa koty w ciężkich pancerzach biłyby się kilka minut: za długa walka jest liczona jeszcze raz, a obaj biją
	-- tyle samo razy mocniej (szanse te same, krótszy pokaz)
	if ok and type(walka) == "table" and walka.czas > Dane.CZAS_MAKS_S then
		local ca, cb = ciosPremia(opisA), ciosPremia(opisB)
		local razy = math.min(walka.czas / Dane.CZAS_CEL_S, 4 / (1 + math.max(ca, cb)))
		if razy > 1 then
			opisA, opisB = zMocniejszymCiosem(opisA, ca, razy), zMocniejszymCiosem(opisB, cb, razy)
			ok, walka = pcall(S.symuluj, opisA, { postac = opisB }, ziarno)
		end
	end
	if not ok or type(walka) ~= "table" then
		warn(P .. "silnik walki: " .. tostring(walka))
		return "blad"
	end
	local arena = Dane.ARENY[los:NextInteger(1, #Dane.ARENY)]
	local lustro = Dane.lustro(walka)
	local wygralA = walka.wynik == "wygrana"
	local pa, pb = liczba(opisA.poziom), liczba(opisB.poziom)
	local zysk = if wygralA then Dane.zaWygrana(pa, pb) else Dane.zaWygrana(pb, pa)
	for _, x in ipairs({ { a, b, walka, opisA, opisB, wygralA }, { b, a, lustro, opisB, opisA, not wygralA } }) do
		local g, rywal, w, moj, jego, wygrana = x[1] :: Player, x[2] :: Player, x[3] :: any, x[4] :: any, x[5] :: any, x[6] :: boolean
		local opis, rybki = rozlicz(g, rywal, wygrana, zysk)
		w.lup = { zloto = rybki, doswiadczenie = 0, tokeny_krainy = 0, gemy = 0, shard_ewolucji = 0, kraina = "" }
		w.pojedynek = { wrogId = rywal.UserId, opis = opis }
		w.strony = table.clone(w.strony)
		w.strony.wrog = table.clone(w.strony.wrog)
		w.strony.wrog.nazwaGracza = rywal.DisplayName
		w.strony.wrog.rasa = rywal:GetAttribute("Race")
		local doKiedy = os.clock() + w.czas / tempo(g)
		walczyDo[g] = doKiedy
		local nr = { ok = true, walka = w, nastepnaOd = workspace:GetServerTimeNow(), umiejetnosciGracza = moj.umiejetnosci }
		gotowe[g] = nr
		task.delay(20, function()
			if gotowe[g] == nr then
				gotowe[g] = nil -- klient nie zaczął pokazu; wynik i tak jest policzony
			end
		end)
		zdarzenie:FireClient(g, "start", { klasa = moj.klasa, przeciwnik = jego.klasa, poziom = tostring(jego.poziom), arena = arena })
	end
	kontener:SetAttribute("LicznikPojedynkow", (kontener:GetAttribute("LicznikPojedynkow") or 0) + 1)
	if Telemetria and type(Telemetria.zdarzenie) == "function" then
		pcall(Telemetria.zdarzenie, "pojedynek")
	end
	task.defer(publikujMiejsca)
	print(string.format("%s%s (%d) kontra %s (%d): wygrywa %s, %.0f s", P, a.Name, pa, b.Name, pb, if wygralA then a.Name else b.Name, walka.czas))
	return nil
end

local function odpowiedz(b: Player, id: any, tak: any)
	local z = zaproszenia[b]
	if not z or type(id) ~= "number" or z.od.UserId ~= id then
		return
	end
	zaproszenia[b] = nil
	local od = z.od
	if not od.Parent then
		return
	end
	local k = klucz(od, b)
	if tak ~= true then
		odmowy[k] = (odmowy[k] or 0) + 1
		if tak == false and odmowy[k] >= 2 then
			odmowy[k] = 0
			przerwa[k] = os.clock() + Dane.PRZERWA_PO_ODMOWACH_S
		end
		zdarzenie:FireClient(od, "info", if tak == false then "odmowa" else "zajety", b.DisplayName)
		return
	end
	odmowy[k] = nil
	local powod = nil
	if os.clock() > z.doCzasu + 1 then
		powod = "brak_odpowiedzi"
	elseif zajetosc(od) or zajetosc(b) then
		powod = "zajety"
	elseif not blisko(od, b, Dane.ZASIEG_SERWERA) then
		powod = "za_daleko"
	else
		powod = rozpocznij(od, b)
	end
	if powod then
		zdarzenie:FireClient(od, "info", powod, b.DisplayName)
		zdarzenie:FireClient(b, "info", powod, od.DisplayName)
	end
end

local function anuluj(od: Player)
	for _, z in zaproszenia do
		if z.od == od then
			zamknij(z)
			return
		end
	end
end

zdarzenie.OnServerEvent:Connect(function(gracz: Player, co: any, id: any, tak: any)
	if co == "wyzwij" then
		wyzwij(gracz, id)
	elseif co == "odpowiedz" then
		odpowiedz(gracz, id, tak)
	elseif co == "anuluj" then
		anuluj(gracz)
	end
end)

walkaF.OnServerInvoke = function(gracz: Player)
	local w = gotowe[gracz]
	gotowe[gracz] = nil
	return w or { ok = false, powod = "zly_wybor" }
end

------------------------------------------------------------------ pętle i wyjście
local function dolaczyl(g: Player)
	while g.Parent do
		local v = czytaj(g)
		if v then
			pokazPunkty(g, v)
			publikujMiejsca()
			return
		end
		task.wait(2)
	end
end
Players.PlayerAdded:Connect(dolaczyl)
for _, g in ipairs(Players:GetPlayers()) do
	task.spawn(dolaczyl, g)
end

Players.PlayerRemoving:Connect(function(g: Player)
	anuluj(g)
	local z = zaproszenia[g]
	if z then
		zaproszenia[g] = nil
		if z.od.Parent then
			zdarzenie:FireClient(z.od, "info", "brak_odpowiedzi", g.DisplayName)
		end
	end
	ostatnie[g], zajety[g], walczyDo[g], gotowe[g], wyslano[g] = nil, nil, nil, nil, nil
	zapiszPunkty(tostring(g.UserId))
end)

game:BindToClose(function()
	for id in table.clone(doZapisu) do
		zapiszPunkty(id)
	end
end)

task.spawn(function()
	local odczyt = -math.huge
	while true do
		for id in table.clone(doZapisu) do
			zapiszPunkty(id)
		end
		if os.clock() - odczyt >= CO_ODSWIEZ_S and #Players:GetPlayers() > 0 then
			odczyt = os.clock()
			local t = Dane.tydzien(os.time())
			local l = wczytajTabele(t)
			if l then
				tabela, tabelaT = l, t
			end
			publikujMiejsca()
		end
		task.wait(CO_ZAPIS_S)
	end
end)

-- próby w Studio (agent, kolejka Play): pojedynek z podanym graczem albo z własnym odbiciem, punkty i tydzień na niby
if W_STUDIO then
	local proba: BindableFunction = obiekt(kontener, "BindableFunction", "Proba")
	proba.OnInvoke = function(co: any, gracz: Player, arg: any): any
		if co == "walka" then
			return rozpocznij(gracz, arg or gracz)
		elseif co == "pakiet" then
			return zapisz(gracz, arg)
		elseif co == "tabela" then
			pamiec = { [arg.t] = {} } -- arg = { t = tydzień, lista = { { id, p } } }
			for _, x in ipairs(arg.lista) do
				pamiec[arg.t][tostring(x.id)] = x.p
			end
			zamknieta, tabela, tabelaT = nil, wczytajTabele(arg.t) or {}, arg.t
			return true
		elseif co == "zaproszenie" then
			zdarzenie:FireClient(gracz, "zaproszenie", arg)
			return true
		end
		return nil
	end
end
