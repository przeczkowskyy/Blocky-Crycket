--[[
	KlientPotworow — kliencka połowa pakietu „potwory w ruchu” w Borze Pod Ukłonem (Script, RunContext = Client;
	działa z kontenera Workspace/LasPotwory). Kontrakt: swiat/las_potwory/PROJEKT.md, rozdz. 4, 5.1, 8.3, 8.6.

	Klient tylko POKAZUJE (D-016): niczego nie liczy za serwer i nie wysyła liczb. Prośbę o walkę wysyła przyjęty
	odtwarzacz walki v2 (Workspace/TestWalki2/Moduly/OdtwarzaczWalki2) do LasPotwory/Zdalne/RozpocznijWalke2 — ładunek
	{ klasa, przeciwnik = id potwora, poziom } to trzy napisy z list.

	Co robi, po kolei:
		• czeka do 40 s (kontrakt: 15 s; poprawka recenzji, patrz CZEKANIE_NA_SERWER) na atrybuty kontenera
		  SerwerGotowy i SzablonyGotowe albo zły StanBiomu i wybiera tryb (rozdz. 4.3):
		  „aktorzy” (modele z kopii szablonów w ReplicatedStorage/LasPotworySzablony + klipy prototypu) albo
		  „zastepczy” (jedna bryła na potwora, bez klipów). Zły las (StanBiomu) → jeden dymek i nic więcej;
		• co 0,5 s wybiera widoki (rozdz. 4.1): 12 najbliższych kamerze w promieniu 120 buduje, poza 14 albo dalej niż
		  135 niszczy; suma brył ≤ 4000; najwyżej jeden klon na 0,1 s; klipy tylko dla 12 najbliższych widoków;
		• co klatkę (RunService.PreSimulation, jak moduł Klipy): wygładzanie punktu bazowego z atrybutu Pozycja (4 Hz),
		  jeden promień w dół do gruntu BiomLas na każdy nowy cel, obrót do Kierunek 8 rad/s, klip „ruch” albo
		  „spoczynek” (rozdz. 4.2), ikona mieczy przy Stan = "zajety";
		• tabliczka: nazwa, „LV N” (czerwone, gdy poziom ≥ poziom bohatera + 3), znaczek RARE / BOSS i miecze — tło z grafik
		  (rozdz. 4.4; nazwa i ranga od 27.11.2026, grafiki od 6.12.2026, pytanie 175);
		• co 0,1 s podpowiedź E (na telefonie stuknięcie) przy najbliższym dozwolonym potworze (rozdz. 4.5);
		• panel bohatera (klasa i poziom — reguła testowa T1, rozdz. 5.2), start walki w odtwarzaczu, odczyt
		  OstatniWynik po walce, ukrycie pokonanego, baner po Strażniku (rozdz. 4.6);
		• stan gracza (17.11.2026, swiat/stan_gracza, propozycja): gdy jest kontener Stale.KONTENER_STANU, a las nie ma
		  atrybutu Stale.ATRYBUT_TESTU_BOHATERA = true, panel tylko pokazuje „Twój bohater: <klasa> · poziom N” (klasa
		  z atrybutu gracza Class, poziom z Level; tabliczki czerwienieją względem poziomu gracza), a prośba o walkę
		  niesie klasę gracza i "auto" — serwer i tak bierze bohatera z danych gracza;
		• M6 (17.11.2026, przejście gry): kotwica podpowiedzi E staje nad postacią, gdy punkt nad potworem jest poza
		  kadrem (ProximityPrompt działa tylko w kadrze), bieżący kandydat ma zapas zasięgu Stale.HISTEREZA_E (pomiar w
		  Play: chodzący slime wychodził z bramki klienta w czasie reakcji gracza), a gdy walka się nie zaczęła (blokada po
		  walce, odmowa serwera, E bez podpowiedzi tuż obok potwora) gracz dostaje dymek Stale.GUI_KOMUNIKATU zamiast ciszy.

	Odczytania kontraktu (najprostsze; opisane też w UWAGI_K.md):
		• w czasie walki (Odtwarzacz.czyTrwa()) wybór widoków i budowa stoją, a klipy nie są liczone — kamera stoi
		  wtedy przy arenie prototypu, ponad 2000 studów od lasu, więc „najbliższe kamerze” wyrzuciłoby wszystkie
		  widoki, a po walce las budowałby się od nowa; położenia widoków dalej idą za serwerem (tanie);
		• tabliczka to jeden BillboardGui 190 px szer.: baner z nazwą nad rzędem [ranga][LV][miecze] (grafiki od 6.12) — wszystko w środku
		  (nie poza jego brzegiem — nie zakładamy, że BillboardGui nie przycina potomków);
		• tryb wybrany po czekaniu na serwer już się nie zmienia (gdy szablony przyjdą później — trzeba zatrzymać i uruchomić Play);
		• po walce, gdy kamera mimo sprzątania odtwarzacza została skryptowa, klient wraca do zwykłej kamery postaci
		  (zabezpieczenie; odtwarzacz sam przywraca kamerę i sterowanie);
		• auto-walka (D-287, 16.12.2026): przy serii AUTO (atrybut gracza AutoWalka od serwera) klient sam podchodzi do
		  najbliższego potwora gatunku z AutoGatunki (bez AutoPelne, nigdy Strażnik) i prosi o walkę z flagą auto;
		• przy złym lesie KlientTryb = "brak_biomu" (poza listą "aktorzy" / "zastepczy" z rozdz. 8.3).

	Haczyk testowy (tylko Studio): Sygnaly/SterowanieKlienta (BindableFunction), Invoke(polecenie, …):
		"stan"                    → { tryb, widoki, animowane, czesciWidokow, najblizszy = id?, podpowiedz = bool,
		                              bohater = { klasa, poziom }, walka = bool, ukryte = liczba, bledy = liczba }
		"walcz", id               → zaczyna walkę z tym potworem jak po E (serwer i tak sprawdza odległość) → bool
		"walcz_auto", id          → (D-287) to samo z flagą auto (walka z serii AUTO; serwer sprawdza serię) → bool
		"bohater", klasa, poziom  → ustawia wybór z panelu → bool
		"wymus", id | nil         → (16.11, przelot lasu-pasa) ten widok zawsze budowany i przed innymi → true
		"klip", id, nazwa         → (16.11) jednorazowy klip na widoku (ryk Strażnika), potem spoczynek → bool
	Atrybuty lokalne kontenera (tylko u tego klienta, do testów): KlientGotowy, KlientTryb, KlientKlasa, KlientPoziom,
	KlientWidoki, KlientBledy, KlientOstatniaWalka ("<id>/<wynik>").
]]
if not game:GetService("RunService"):IsStudio() then
	return -- pakiet działa wyłącznie w Studio; poza Studio serwer i tak usuwa cały kontener
end

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local kontener = script.Parent
local moduly = kontener:WaitForChild("Moduly")
local Stale = require(moduly:WaitForChild("Stale"))
local folderStanu = kontener:WaitForChild("Stan")
local sygnaly = kontener:WaitForChild("Sygnaly")
local gracz = Players.LocalPlayer
local K = Stale.KOLORY
local KOMIKS = Enum.Font.Bangers
local P = Stale.PREFIKS

------------------------------------------------------------------ gatunki (z DanePotworow; zapas z rozdz. 2.2)
-- zapas tylko na wypadek braku modułu danych: wymiary = { szer, wys, dł } bryły zastępczej, promien do bramki E
local GATUNKI_ZAPASOWE = {
	lesny_slime = { nazwa = "Forest Slime", predkosc = 6, promien = 1.35, wymiary = { 2.7, 2.7, 2.7 } },
	muchomornik = { nazwa = "Shroomling", predkosc = 5, promien = 1.475, wymiary = { 2.95, 3.6, 2.7 } },
	cierniowy_wilk = { nazwa = "Thorn Wolf", predkosc = 10, promien = 3.85, wymiary = { 2.25, 4.4, 7.7 } },
	straznik_lasu = { nazwa = "Grove Guardian", predkosc = 0, promien = 4.45, wymiary = { 8.9, 14.5, 5.0 } },
}
local gatunki: { [string]: any } = GATUNKI_ZAPASOWE
-- 27.11.2026: ranga strefy z danych (strefy[i].rzadki / .straznik) → znaczek RARE / BOSS na tabliczce
local rangaStrefy: { [string]: string } = {}
-- prostokąt lasu (płyta biomu z danych + zapas) — panel bohatera widać tylko w nim (Stale.PANEL_TYLKO_W_LESIE)
local obszarLasu: { x1: number, x2: number, z1: number, z2: number }? = nil
do
	local modul = moduly:WaitForChild("DanePotworow", 15)
	local ok, dane = false, nil
	if modul then
		ok, dane = pcall(require, modul)
	end
	if ok and type(dane) == "table" and type(dane.gatunki) == "table" then
		gatunki = dane.gatunki
		if type(dane.strefy) == "table" then
			for _, st in dane.strefy do
				if type(st) == "table" and type(st.id) == "string" then
					if st.straznik == true then
						rangaStrefy[st.id] = "boss"
					elseif st.rzadki == true then
						rangaStrefy[st.id] = "rare"
					end
				end
			end
		end
		local plyta = type(dane.biom) == "table" and dane.biom.plyta
		if type(plyta) == "table" and type(plyta.pozycja) == "table" and type(plyta.rozmiar) == "table" then
			local z = Stale.PANEL_ZAPAS or 0
			local px, pz = plyta.pozycja[1], plyta.pozycja[3]
			local rx, rz = plyta.rozmiar[1] / 2 + z, plyta.rozmiar[3] / 2 + z
			obszarLasu = { x1 = px - rx, x2 = px + rx, z1 = pz - rz, z2 = pz + rz }
		elseif type(dane.strefy) == "table" then
			-- 18.12.2026 (agent Karola, zadanie: auto-walka): biom bez płyty w danych (Pustynia: plyta = false, bo mapa ma
			-- kilka części „Płyta”) dawał obszarLasu = nil, a wtedy wLesie() = true wszędzie — przycisk AUTO w mieście
			-- i ten klient kończył serię w innej krainie („brak celu” po 12 s). Prostokąt ze stref potworów + zapas.
			local x1, x2, z1, z2 = math.huge, -math.huge, math.huge, -math.huge
			for _, st in dane.strefy do
				local pole = type(st) == "table" and st.pole
				local sr = type(st) == "table" and st.srodek
				if type(pole) == "table" and type(pole.x1) == "number" and type(pole.x2) == "number"
					and type(pole.z1) == "number" and type(pole.z2) == "number" then
					x1, x2 = math.min(x1, pole.x1), math.max(x2, pole.x2)
					z1, z2 = math.min(z1, pole.z1), math.max(z2, pole.z2)
				end
				if type(sr) == "table" and type(sr[1]) == "number" and type(sr[3]) == "number" then
					local r = if type(st.r) == "number" then st.r else 0
					x1, x2 = math.min(x1, sr[1] - r), math.max(x2, sr[1] + r)
					z1, z2 = math.min(z1, sr[3] - r), math.max(z2, sr[3] + r)
				end
			end
			if x1 <= x2 and z1 <= z2 then
				local z = Stale.PANEL_ZAPAS or 0
				obszarLasu = { x1 = x1 - z, x2 = x2 + z, z1 = z1 - z, z2 = z2 + z }
			end
		end
	else
		warn(P .. "brak modułu DanePotworow albo pola gatunki — klient używa wymiarów zapasowych (" .. tostring(dane) .. ")")
	end
end

local function gatunek(klucz: any)
	return (type(klucz) == "string" and (gatunki[klucz] or GATUNKI_ZAPASOWE[klucz])) or nil
end

local function wymiary(klucz: any): { number }
	local g = gatunek(klucz)
	local w = g and g.wymiary
	if type(w) == "table" and type(w[1]) == "number" and type(w[2]) == "number" and type(w[3]) == "number" then
		return w
	end
	return { 3, 3, 3 }
end

------------------------------------------------------------------ błędy w pętlach (rozdz. 8.5)
local licznikBledow = 0
local ostatniBlad, czasOstatniegoBledu = "", -math.huge
local function zglosBlad(gdzie: string, blad: any)
	licznikBledow += 1
	pcall(function()
		kontener:SetAttribute("KlientBledy", licznikBledow)
	end)
	local tekst = tostring(blad)
	local teraz = os.clock()
	-- jeden warn na błąd; ten sam błąd co klatkę najwyżej raz na 5 s
	if tekst ~= ostatniBlad or teraz - czasOstatniegoBledu > 5 then
		ostatniBlad, czasOstatniegoBledu = tekst, teraz
		warn(P .. "błąd klienta (" .. gdzie .. "): " .. tekst)
	end
end

------------------------------------------------------------------ interfejs: pomocnicze
local function nowy(klasa: string, w: { [string]: any }, rodzic: Instance?): any
	local o = Instance.new(klasa)
	for k, v in w do
		(o :: any)[k] = v
	end
	o.Parent = rodzic
	return o
end

-- obrys tuszem: domyślnie wokół ramki (Border); naTekscie = true → wokół liter (Contextual na TextLabel / TextButton)
local function obrys(o: GuiObject, grubosc: number, naTekscie: boolean?)
	return nowy("UIStroke", { Color = K.tusz, Thickness = grubosc, LineJoinMode = Enum.LineJoinMode.Round,
		ApplyStrokeMode = if naTekscie then Enum.ApplyStrokeMode.Contextual else Enum.ApplyStrokeMode.Border }, o)
end

local function rog(o: GuiObject, ulamek: number)
	return nowy("UICorner", { CornerRadius = UDim.new(ulamek, 0) }, o)
end

-- Paweł 23.12.2026: krótkie wiadomości mają jeden wygląd w całej grze (moduł CandyKomunikaty Pawła, PlayerScripts/Client);
-- bez niego zostaje dawny napis tego pakietu
local kom: () -> any
do
	local modul: any = nil
	kom = function()
		if modul == nil then
			local ps = gracz:FindFirstChild("PlayerScripts")
			local f = ps and ps:FindFirstChild("Client")
			local m = f and f:FindFirstChild("CandyKomunikaty")
			if m then
				local ok, w = pcall(require, m)
				modul = if ok and type(w) == "table" then w else false
			end
		end
		return modul or nil
	end
end

-- baner na środku u góry ekranu (po Strażniku; także jedyny dymek przy złym lesie)
local function pokazBaner(tytul: string, podpis: string?, sekundy: number)
	local kc = kom()
	if kc then
		kc.baner(tytul, podpis, { czas = sekundy })
		return
	end
	local playerGui = gracz:FindFirstChildOfClass("PlayerGui")
	if not playerGui then
		return
	end
	local stary = playerGui:FindFirstChild(Stale.GUI_BANERA)
	if stary then
		stary:Destroy()
	end
	local gui = nowy("ScreenGui", { Name = Stale.GUI_BANERA, ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 6,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, nil)
	gui:SetAttribute("Wygenerowane", true)
	local ramka = nowy("Frame", { Name = "Ramka", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.26),
		Size = UDim2.fromScale(0.72, 0.2), BackgroundColor3 = K.krem, BorderSizePixel = 0, Rotation = -1.5 }, gui)
	nowy("UISizeConstraint", { MaxSize = Vector2.new(860, 170) }, ramka)
	rog(ramka, 0.2)
	obrys(ramka, 4)
	local t = nowy("TextLabel", { Name = "Tytul", BackgroundTransparency = 1, Position = UDim2.fromScale(0.04, if podpis then 0.07 else 0.15),
		Size = UDim2.fromScale(0.92, if podpis then 0.56 else 0.7), Font = KOMIKS, TextScaled = true, Text = tytul,
		TextColor3 = if podpis then K.czerwony else K.tusz }, ramka)
	if podpis then
		obrys(t, 2, true)
		nowy("TextLabel", { Name = "Podpis", BackgroundTransparency = 1, Position = UDim2.fromScale(0.04, 0.64),
			Size = UDim2.fromScale(0.92, 0.29), Font = KOMIKS, TextScaled = true, Text = podpis, TextColor3 = K.tusz }, ramka)
	end
	gui.Parent = playerGui
	task.delay(sekundy, function()
		if gui.Parent then
			gui:Destroy()
		end
	end)
end

-- M6 (17.11.2026): krótki dymek, gdy walka się nie zaczęła (zamiast ciszy); jeden naraz, znika po Stale.KOMUNIKAT_S
local function pokazKomunikat(tekst: string, rodzaj: string?)
	local kc = kom()
	if kc then
		kc.pokaz(tekst, { rodzaj = rodzaj or "uwaga", czas = Stale.KOMUNIKAT_S, klucz = "potwory" })
		kontener:SetAttribute("KlientOstatniKomunikat", tekst) -- lokalnie, do testów
		return
	end
	local playerGui = gracz:FindFirstChildOfClass("PlayerGui")
	if not playerGui then
		return
	end
	local stary = playerGui:FindFirstChild(Stale.GUI_KOMUNIKATU)
	if stary then
		stary:Destroy()
	end
	local gui = nowy("ScreenGui", { Name = Stale.GUI_KOMUNIKATU, ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 7,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, nil)
	gui:SetAttribute("Wygenerowane", true)
	gui:SetAttribute("Tekst", tekst)
	local dymek = nowy("TextLabel", { Name = "Dymek", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.3),
		Size = UDim2.fromScale(0.62, 0.085), BackgroundColor3 = K.krem, BorderSizePixel = 0, Rotation = -1.5, Font = KOMIKS,
		TextScaled = true, Text = tekst, TextColor3 = K.tusz }, gui)
	nowy("UISizeConstraint", { MaxSize = Vector2.new(760, 70) }, dymek)
	nowy("UIPadding", { PaddingLeft = UDim.new(0.03, 0), PaddingRight = UDim.new(0.03, 0), PaddingTop = UDim.new(0.12, 0),
		PaddingBottom = UDim.new(0.12, 0) }, dymek)
	rog(dymek, 0.25)
	obrys(dymek, 3)
	gui.Parent = playerGui
	kontener:SetAttribute("KlientOstatniKomunikat", tekst) -- lokalnie, do testów
	task.delay(Stale.KOMUNIKAT_S, function()
		if gui.Parent then
			gui:Destroy()
		end
	end)
end

------------------------------------------------------------------ czekanie na serwer i wybór trybu (rozdz. 4.3)
local ZLE_STANY_BIOMU = { brak_biomu = true, zle_polozenie = true }
-- Poprawka recenzji: kontrakt mówi 15 s, ale serwer może potrzebować do 15 s na BiomLas i do 2 × 10 s na
-- TestWalki2/Aktorzy, zanim ustawi StanBiomu i SerwerGotowy. Przy 15 s klient przy brakującym lesie nie zdążył
-- zobaczyć StanBiomu i zamiast dymka cicho przechodził w tryb zastępczy. W zwykłym przypadku pętla kończy się po
-- ok. 1 s, więc dłuższy limit niczego nie spowalnia.
local CZEKANIE_NA_SERWER = 40
do
	local t0 = os.clock()
	while os.clock() - t0 < CZEKANIE_NA_SERWER do
		if ZLE_STANY_BIOMU[kontener:GetAttribute("StanBiomu")] then
			break
		end
		-- serwer gotowy i powiedział już, czy są szablony (true albo false)
		if kontener:GetAttribute("SerwerGotowy") == true and kontener:GetAttribute("SzablonyGotowe") ~= nil then
			break
		end
		task.wait(0.2)
	end
end

local stanBiomu = kontener:GetAttribute("StanBiomu")
if ZLE_STANY_BIOMU[stanBiomu] then
	-- serwer nie wystawił potworów: jeden dymek i nic więcej (rozdz. 1.3)
	kontener:SetAttribute("KlientTryb", "brak_biomu")
	pokazBaner("The monsters are not here yet", "Please rejoin the game", 8)
	local h = sygnaly:WaitForChild("SterowanieKlienta", 5)
	if h and h:IsA("BindableFunction") then
		h.OnInvoke = function(polecenie: string)
			if polecenie == "stan" then
				return { tryb = "brak_biomu", widoki = 0, animowane = 0, czesciWidokow = 0, podpowiedz = false, walka = false }
			end
			return false
		end
	end
	kontener:SetAttribute("KlientGotowy", true)
	return
end

-- moduły prototypu (ModuleScripty nie są bryłami, więc są u klienta mimo streamingu — ryzyko z rozdz. 10)
local prototyp = workspace:WaitForChild(Stale.NAZWA_PROTOTYPU, 5)
local modulyProtot = prototyp and prototyp:WaitForChild("Moduly", 5)

-- 10.12.2026: skórka Candy Sky tabliczek nad potworami (moduł CandyWalki z prototypu walki — pigułki z zestawu Pawła,
-- makieta assets/makiety/candy-sky/28_plakietki_wrogow.jpg); brak modułu = tabliczki z grafik z 6.12 jak dotąd
local Candy: any = nil
do
	local m = modulyProtot and (modulyProtot:FindFirstChild("CandyWalki") or modulyProtot:WaitForChild("CandyWalki", 3))
	if m and m:IsA("ModuleScript") then
		local ok, c = pcall(require, m)
		if ok and type(c) == "table" and type(c.pigulka) == "function" and type(c.ustawKolor) == "function" then
			Candy = c
		else
			warn(P .. "CandyWalki się nie wczytał — tabliczki w starym wyglądzie: " .. tostring(c))
		end
	end
end

local Klipy: any, Tabela: any = nil, nil
local daneAktorow: { [string]: any } = {}
local szablonyRS: Instance? = nil
local tryb = "zastepczy"

local function przygotujAktorow(): (boolean, string?)
	if kontener:GetAttribute("SzablonyGotowe") ~= true then
		return false, "SzablonyGotowe ~= true po czekaniu na serwer"
	end
	if not modulyProtot then
		return false, "brak Workspace/" .. Stale.NAZWA_PROTOTYPU .. "/Moduly"
	end
	local folder = ReplicatedStorage:WaitForChild(Stale.NAZWA_SZABLONOW, 5)
	if not folder then
		return false, "brak ReplicatedStorage/" .. Stale.NAZWA_SZABLONOW
	end
	local mKlipy = modulyProtot:WaitForChild("Klipy", 5)
	local mTabela = modulyProtot:WaitForChild("TabelaAktorow", 5)
	local fDanych = modulyProtot:WaitForChild("DaneAktorow", 5)
	if not mKlipy or not mTabela or not fDanych then
		return false, "brak modułów Klipy / TabelaAktorow / DaneAktorow w prototypie"
	end
	local ok1, k = pcall(require, mKlipy)
	local ok2, t = pcall(require, mTabela)
	if not ok1 or not ok2 or type(k) ~= "table" or type(t) ~= "table" or type(t.aktorzy) ~= "table" then
		return false, "nie wczytały się Klipy / TabelaAktorow: " .. tostring(if ok1 then t else k)
	end
	for _, klucz in Stale.SZABLONY do
		local m = folder:WaitForChild(klucz, 5)
		if not m or not m:IsA("Model") or not m:WaitForChild("HumanoidRootPart", 2) then
			return false, "brak szablonu " .. klucz .. " w ReplicatedStorage/" .. Stale.NAZWA_SZABLONOW
		end
		if type(t.aktorzy[klucz]) ~= "table" then
			return false, "brak aktora " .. klucz .. " w TabelaAktorow"
		end
		local md = fDanych:WaitForChild(klucz, 5)
		local okd, d = false, nil
		if md then
			okd, d = pcall(require, md)
		end
		if not okd or type(d) ~= "table" then
			return false, "nie wczytały się dane klipów " .. klucz .. ": " .. tostring(d)
		end
		daneAktorow[klucz] = d
	end
	Klipy, Tabela, szablonyRS = k, t, folder
	return true, nil
end

-- 17.12.2026 (Pustynia): opcjonalny moduł kontenera Moduly/PrzygotowanieAktorow dopisuje aktorów spoza
-- TestWalki2 do tabeli odtwarzacza tego klienta (Pustynia). Las, Bagno i Dżungla go nie mają.
if kontener:GetAttribute("SzablonyGotowe") == true then
	local przyg = moduly:FindFirstChild("PrzygotowanieAktorow")
	if przyg and przyg:IsA("ModuleScript") then
		local ok, blad = pcall(require, przyg)
		if not ok then
			warn(P .. "PrzygotowanieAktorow: " .. tostring(blad))
		end
	end
end

do
	-- pcall zwraca (true, gotowe, powód) albo (false, błąd)
	local ok, gotowe, powod = pcall(przygotujAktorow)
	if ok and gotowe == true then
		tryb = "aktorzy"
	else
		tryb = "zastepczy"
		warn(P .. "klient w trybie zastępczym (bryły zamiast modeli): " .. tostring(if ok then powod else gotowe))
	end
end
kontener:SetAttribute("KlientTryb", tryb)

-- odtwarzacz walki prototypu (ten sam egzemplarz modułu co w KlientWalki2 — dwie walki naraz nie ruszą).
-- Wczytujemy go w osobnym wątku: jego zależności czekają WaitForChild bez limitu, więc przy niepełnym prototypie
-- require mógłby zawisnąć — reszta klienta (widoki, podpowiedź z „Walka niedostępna”) działa wtedy dalej.
local Odtwarzacz: any = nil
task.spawn(function()
	local m = modulyProtot and modulyProtot:WaitForChild("OdtwarzaczWalki2", 5)
	if not m then
		warn(P .. "brak Workspace/" .. Stale.NAZWA_PROTOTYPU .. "/Moduly/OdtwarzaczWalki2 — walki niedostępne")
		return
	end
	local ok, o = pcall(require, m)
	if ok and type(o) == "table" and type(o.uruchom) == "function" then
		Odtwarzacz = o
	else
		warn(P .. "nie wczytał się OdtwarzaczWalki2 — walki niedostępne: " .. tostring(o))
	end
end)
task.delay(15, function()
	if not Odtwarzacz and modulyProtot and modulyProtot:FindFirstChild("OdtwarzaczWalki2") then
		warn(P .. "OdtwarzaczWalki2 wciąż się wczytuje po 15 s (czeka na brakujący moduł prototypu?) — walki niedostępne")
	end
end)

local function walkaTrwa(): boolean
	return Odtwarzacz ~= nil and Odtwarzacz.czyTrwa() == true
end

------------------------------------------------------------------ bohater (reguła testowa T1, rozdz. 5.2)
local NAZWY_KLAS = { wojownik = "Warrior", zwiadowca = "Scout", mag = "Mage" }
local bohater = { klasa = Stale.KLASY[1], poziom = Stale.POZIOMY_BOHATERA[1] } -- wojownik, auto
local naZmianeBohatera: (() -> ())? = nil

local function naLiscie(lista: { string }, x: any): boolean
	return type(x) == "string" and table.find(lista, x) ~= nil
end

-- stan gracza (17.11.2026, swiat/stan_gracza, propozycja): gdy jest kontener Stale.KONTENER_STANU, a las nie ma
-- atrybutu Stale.ATRYBUT_TESTU_BOHATERA = true, bohater to klasa i poziom gracza (serwer i tak bierze je z danych
-- gracza) — panel tylko je pokazuje; w trybie testowym (i bez kontenera) panel T1 działa jak dawniej
local function trybTestowyBohatera(): boolean
	if kontener:GetAttribute(Stale.ATRYBUT_TESTU_BOHATERA) == true then
		return true
	end
	local k = workspace:FindFirstChild(Stale.KONTENER_STANU)
	return k == nil or k:GetAttribute("Wygenerowane") ~= true
end

local function poziomGracza(): number
	local v = gracz:GetAttribute(Stale.ATRYBUT_POZIOMU_GRACZA)
	return if type(v) == "number" and v >= 1 then math.floor(v) else 1
end

local function poziomBohatera(): number?
	if not trybTestowyBohatera() then
		return poziomGracza() -- tabliczka czerwienieje względem prawdziwego poziomu gracza
	end
	if bohater.poziom == "auto" then
		return nil -- przy „auto” bohater ma zawsze poziom potwora: tabliczka nie czerwienieje
	end
	return tonumber(bohater.poziom)
end

local function ustawBohatera(klasa: any, poziom: any): boolean
	if not naLiscie(Stale.KLASY, klasa) or not naLiscie(Stale.POZIOMY_BOHATERA, poziom) then
		return false
	end
	bohater.klasa, bohater.poziom = klasa, poziom
	kontener:SetAttribute("KlientKlasa", klasa)
	kontener:SetAttribute("KlientPoziom", poziom)
	if naZmianeBohatera then
		naZmianeBohatera()
	end
	return true
end

-- poza trybem testowym wybór panelu = klasa gracza (z atrybutu Class) i "auto" (napisy z list, D-016)
local function zsynchronizujBohatera()
	if trybTestowyBohatera() then
		if naZmianeBohatera then
			naZmianeBohatera() -- napis panelu T1 (np. po włączeniu trybu testowego)
		end
		return
	end
	local id = gracz:GetAttribute(Stale.ATRYBUT_KLASY_GRACZA)
	local klasa = (type(id) == "string" and Stale.KLASY_GRACZA[id]) or Stale.KLASY[1]
	if bohater.klasa ~= klasa or bohater.poziom ~= Stale.POZIOMY_BOHATERA[1] then
		ustawBohatera(klasa, Stale.POZIOMY_BOHATERA[1])
	elseif naZmianeBohatera then
		naZmianeBohatera()
	end
end

------------------------------------------------------------------ widoki
local folderWidokow = Instance.new("Folder")
folderWidokow.Name = "Widoki"
folderWidokow.Parent = kontener -- lokalny: inni gracze go nie mają

local widoki: { [string]: any } = {}     -- id → widok
local ukryte: { [string]: number } = {} -- pokonani przez nas: id → os.clock(), od którego potwór może do nas wrócić
local wracajacy: { [string]: boolean } = {} -- własny potwór właśnie wraca: widok pojawia się płynnie
local ATR_POKONANY = Stale.ATRYBUT_POKONANY .. tostring(gracz.UserId)
local zepsute: { [string]: boolean } = {} -- gatunki, których model nie zbudował się — pokazujemy bryłę
local sumaCzesci = 0
local liczbaAnimowanych = 0
local kolejkaBudowy: { string } = {}
-- widok wymuszony haczykiem „wymus” (przelot kamery lasu-pasa, 16.11: Strażnik budowany zawczasu, przed innymi)
local wymuszony: string? = nil

local biom: Instance? = workspace:FindFirstChild(Stale.NAZWA_BIOMU)
local promien = RaycastParams.new()
promien.FilterType = Enum.RaycastFilterType.Include
promien.FilterDescendantsInstances = if biom then { biom } else {}

local function cfZiemi(poz: Vector3, yaw: number): CFrame
	return CFrame.new(poz) * CFrame.Angles(0, yaw, 0)
end

-- jeden promień w dół: trafienie w BiomLas w ±3 od y serwera → stoimy na nim, inaczej na y z serwera (rozdz. 4.2)
local function grunt(p: Vector3): Vector3
	if not biom or not biom.Parent then
		return p
	end
	local wynik = workspace:Raycast(p + Vector3.new(0, 6, 0), Vector3.new(0, -14, 0), promien)
	if wynik and math.abs(wynik.Position.Y - p.Y) <= 3 then
		return Vector3.new(p.X, wynik.Position.Y, p.Z)
	end
	return p
end

local function kosztWidoku(klucz: string): number
	if tryb == "aktorzy" and not zepsute[klucz] and Tabela and Tabela.aktorzy[klucz] then
		return tonumber(Tabela.aktorzy[klucz].liczbaCzesci) or 0
	end
	return 1
end

local function kolorZastepczy(klucz: string, wariant: any): Color3
	if wariant == "bursztynowy" then
		return Stale.KOLOR_BURSZTYNOWY
	elseif klucz == "lesny_slime" then
		return K.zielony
	elseif klucz == "muchomornik" then
		return K.czerwony
	elseif klucz == "cierniowy_wilk" then
		return K.fiolet
	end
	return K.szary
end

-- model z kopii szablonu, tymi samymi krokami co Aktorzy.nowy w prototypie (rozdz. 4.3)
local function budujAktora(w, cfg: Instance, cf: CFrame)
	local wpis = (Tabela :: any).aktorzy[w.gatunek]
	local szablon = (szablonyRS :: Instance):FindFirstChild(w.gatunek)
	if not szablon then
		error("brak szablonu " .. w.gatunek)
	end
	local model = szablon:Clone() :: Model
	w.model = model -- od razu: przy błędzie niżej sprzątanie zniszczy klon
	model.Name = w.id
	model:SetAttribute("Lokalny", true)
	local hrp = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not hrp then
		error("szablon " .. w.gatunek .. " nie ma HumanoidRootPart")
	end
	hrp.Anchored = true
	model:PivotTo(cf)
	if cfg:GetAttribute("Wariant") == "bursztynowy" then
		-- Bursztynowy Slime: galareta (bryły z atrybutem Skora, budowa/szablon.luau) w kolorze bursztynu
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") and d:GetAttribute("Skora") ~= nil then
				d.Color = Stale.KOLOR_BURSZTYNOWY
			end
		end
	end
	local h = wpis.hrp
	w.przes = CFrame.new(h[1], h[2], h[3])
	local glowa = Instance.new("Attachment")
	glowa.Name = "Glowa" -- punkt „Pasek” z Aktor:punkt (nad głową), w układzie korzenia
	glowa.Position = Vector3.new(-h[1], (tonumber(wpis.pasek) or 3) - h[2], -h[3])
	glowa.Parent = hrp
	w.hrp, w.glowa, w.wpis = hrp, glowa, wpis
	model.Parent = folderWidokow
	local klipy = (Klipy :: any).nowy(model, daneAktorow[w.gatunek], { reczny = true })
	w.klipy = klipy
	local spoczynek = wpis.klipy and wpis.klipy.spoczynek
	if type(spoczynek) == "string" then
		klipy:graj(spoczynek, { petla = true, przejscie = 0 })
	end
	w.akcja = "spoczynek"
	klipy:krok(0)
	klipy:zastosuj()
	w.koszt = tonumber(wpis.liczbaCzesci) or 0
end

local function budujZastepczy(w, cfg: Instance, cf: CFrame)
	local wym = wymiary(w.gatunek)
	local model = Instance.new("Model")
	model.Name = w.id
	model:SetAttribute("Lokalny", true)
	local p = Instance.new("Part")
	p.Name = "Bryla"
	p.Size = Vector3.new(wym[1], wym[2], wym[3])
	p.Color = kolorZastepczy(w.gatunek, cfg:GetAttribute("Wariant"))
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	w.przes = CFrame.new(0, wym[2] / 2, 0)
	p.CFrame = cf * w.przes
	p.Parent = model
	model.PrimaryPart = p
	local glowa = Instance.new("Attachment")
	glowa.Name = "Glowa"
	glowa.Position = Vector3.new(0, wym[2] / 2 + 0.9, 0)
	glowa.Parent = p
	w.model, w.hrp, w.glowa, w.wpis, w.klipy = model, p, glowa, nil, nil
	w.koszt = 1
	model.Parent = folderWidokow
end

-- tabliczka nad potworem (rozdz. 4.4; 27.11.2026 — nazwa, „LV N” i ranga, polecenie Karola): dwa rzędy w jednym
-- BillboardGui o stałym rozmiarze w pikselach (czytelne na telefonie 667 × 375 i 844 × 390):
--   górny — nazwa z danych (Configuration „Nazwa”), komiksowe LuckiestGuy z obrysem tuszu; rzadki złoty, Strażnik
--           pomarańczowo-złoty;
--   dolny — [RARE z gwiazdką | BOSS z koroną] [LV N — czerwone, gdy poziom ≥ poziom bohatera + CZERWONA_OD] [miecze
--           przy Stan = "zajety"]; UIListLayout pomija niewidoczne, więc rząd zawsze stoi na środku.
-- Ranga ze strefy w danych (rzadki / straznik; zapas: atrybut Straznik). Bez pracy co klatkę: tekst i kolory zmieniają
-- się tylko przy zmianie, a odległość (co Stale.WYBOR_CO w wyborze widoków) chowa nazwę zwykłych potworów dalej niż
-- Stale.TABLICZKA_NAZWA_DO — z daleka strefa pełna slime’ów to same małe „LV”, a nie las napisów.
-- 6.12.2026 (pytanie 175, wariant b — zgoda Karola 5.12, prośba Pawła): tło z 8 grafik z Higgsfield (baner nazwy
-- zwykły / rzadki / boss, pastylki LV i rangi, miecze; numery w assets/manifest.json) zamiast rysowanych ramek; napisy
-- dalej natywne; tabliczka nieco większa (przy 180 × 46 grafika miałaby ok. 20 px wysokości).
local SZER_BILLBOARDU = 190
local SZER_BANERU, WYS_BANERU = 150, 44
local WYS_KORONY = 17 -- baner bossa ma koronę nad pastylką (grafika 857 × 369 zamiast 856 × 267)
local WYS_RZEDU = 24
local NAPISY = Enum.Font.LuckiestGuy
local KOLOR_NAZWY = { zwykly = K.bialy, rare = Color3.fromHex("#FFE27A"), boss = Color3.fromHex("#FFB13D") }
local ZASIEG_RANGI = { rare = "TABLICZKA_ZASIEG_RZADKIEGO", boss = "TABLICZKA_ZASIEG_STRAZNIKA" }
local OBRAZ = {
	baner = { zwykly = "rbxassetid://122973663680159", rare = "rbxassetid://108056086536012", boss = "rbxassetid://90976586922017" },
	poziom = "rbxassetid://134850109566182", poziomGrozny = "rbxassetid://74723973590601",
	ranga = { rare = "rbxassetid://71378600642281", boss = "rbxassetid://123143265738240" },
	miecze = "rbxassetid://79673949567640",
}
-- pole na napis w grafice (ułamki): pastylka banera bez wstążek; w rzadkim gwiazdka po lewej, w bossie korona u góry
local POLE_NAZWY = { zwykly = { 0.17, 0.83, 0.15, 0.85 }, rare = { 0.23, 0.85, 0.15, 0.85 }, boss = { 0.17, 0.83, 0.42, 0.88 } }

local function rangaWidoku(cfg: Instance): string?
	local strefa = cfg:GetAttribute("Strefa")
	local r = type(strefa) == "string" and rangaStrefy[strefa] or nil
	if not r and cfg:GetAttribute("Straznik") == true then
		r = "boss"
	end
	return r
end

local function odswiezTabliczke(w)
	if not w.etykieta then
		return -- tabliczka się nie zbudowała (błąd zgłoszony w pętli budowy)
	end
	local poziom = w.cfg:GetAttribute("Poziom")
	local tekst = "LV " .. tostring(poziom or "?")
	if w.etykieta.Text ~= tekst then
		w.etykieta.Text = tekst
	end
	local nazwa = w.cfg:GetAttribute("Nazwa")
	if type(nazwa) ~= "string" or nazwa == "" then
		local g = gatunek(w.gatunek)
		nazwa = g and g.nazwa or "?"
	end
	if w.nazwaEt.Text ~= nazwa then
		w.nazwaEt.Text = nazwa
		if w.ulozNazwe then
			w.ulozNazwe() -- Candy: szerokość pigułki nazwy z tekstu
		end
	end
	local pb = poziomBohatera()
	local czerwona = pb ~= nil and type(poziom) == "number" and poziom >= pb + Stale.CZERWONA_OD
	if w.czerwona ~= czerwona then
		w.czerwona = czerwona
		if w.candy then
			-- Candy: biała pigułka z granatowym napisem; groźny poziom = czerwona pigułka, biały napis z obrysem
			Candy.ustawKolor(w.pastylkaLv, if czerwona then "Czerwona" else "Biala")
			w.etykieta.TextColor3 = if czerwona then K.bialy else Candy.GRANAT
		else
			w.pastylkaLv.Image = if czerwona then OBRAZ.poziomGrozny else OBRAZ.poziom
			w.etykieta.TextColor3 = if czerwona then K.bialy else K.tusz
		end
		w.obrysLv.Enabled = czerwona
	end
end

-- nazwa zwykłego potwora tylko z bliska; rzadki i Strażnik zawsze (wołane z wyboru widoków, nie co klatkę)
local function odlegloscTabliczki(w)
	if not w.baner then
		return
	end
	local widac = w.rangaTabliczki ~= nil or (w.odl or 0) <= Stale.TABLICZKA_NAZWA_DO
	if w.baner.Visible ~= widac then
		w.baner.Visible = widac
	end
end

-- obrazek z napisem w polu { x0, x1, y0, y1 } (ułamki grafiki); napis z obrysem tuszu albo bez
local function obrazZNapisem(nazwa: string, obraz: string, rozmiar: UDim2, pole: { number }, rodzic: Instance): (ImageLabel, TextLabel)
	local im = nowy("ImageLabel", { Name = nazwa, Size = rozmiar, BackgroundTransparency = 1, Image = obraz,
		ScaleType = Enum.ScaleType.Stretch }, rodzic)
	local napis = nowy("TextLabel", { Name = "Napis", Position = UDim2.fromScale(pole[1], pole[3]),
		Size = UDim2.fromScale(pole[2] - pole[1], pole[4] - pole[3]), BackgroundTransparency = 1, Font = NAPISY,
		TextScaled = true, Text = "", ZIndex = 2 }, im)
	return im, napis
end

--[[ Tabliczka Candy Sky (10.12.2026, makieta 28): pigułka nazwy (zwykły niebieska, rzadki żółta, Strażnik
	fioletowa; szerokość z tekstu), pod nią rząd [ranga: RARE żółta z gwiazdką | BOSS fioletowa z koroną] [LV: biała,
	czerwona przy groźnym poziomie] [miecze]. Nazwy instancji jak w tabliczce z 6.12 (Tabliczka, Baner/Nazwa, Rzad,
	Ranga/Napis, Poziom/Napis, Miecze) — czytają je próby; pola w są te same. ]]
local KOLOR_PIGULKI_NAZWY = { zwykly = "Niebieska", rare = "Zolta", boss = "Fioletowa" }
local WYS_NAZWY_CANDY, WYS_RZEDU_CANDY = 30, 24
local TextService = game:GetService("TextService")
local function dodajTabliczkeCandy(w, r: string?)
	local rr = r or "zwykly"
	local wysBillboardu = WYS_NAZWY_CANDY + 3 + WYS_RZEDU_CANDY
	local bb = Instance.new("BillboardGui")
	bb.Name = "Tabliczka"
	bb.Adornee = w.glowa
	bb.Size = UDim2.fromOffset(SZER_BILLBOARDU, wysBillboardu)
	bb.SizeOffset = Vector2.new(0, (wysBillboardu / 2 - WYS_RZEDU_CANDY / 2) / wysBillboardu)
	bb.MaxDistance = if r then (Stale :: any)[ZASIEG_RANGI[r]] or Stale.TABLICZKA_ZASIEG else Stale.TABLICZKA_ZASIEG
	bb.AlwaysOnTop = false
	bb.LightInfluence = 0
	bb:SetAttribute("Ranga", rr)
	bb:SetAttribute("Candy", true)
	-- pigułka nazwy (ImageLabel „Baner” jak dotąd, napis „Nazwa”)
	local baner = Candy.pigulka(bb, KOLOR_PIGULKI_NAZWY[rr], { Name = "Baner", AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0), Size = UDim2.fromOffset(120, WYS_NAZWY_CANDY) })
	local nazwaEt = nowy("TextLabel", { Name = "Nazwa", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(1, -20, 0.72, 0), BackgroundTransparency = 1, Font = NAPISY, TextScaled = true, Text = "",
		TextColor3 = K.bialy, ZIndex = 3 }, baner)
	nowy("UITextSizeConstraint", { MaxTextSize = 19, MinTextSize = 9 }, nazwaEt)
	obrys(nazwaEt, 2, true)
	w.ulozNazwe = function()
		local ok, v = pcall(function()
			return TextService:GetTextSize(nazwaEt.Text, 19, NAPISY, Vector2.new(1000, 100))
		end)
		local szer = if ok and v then v.X else 8 * #nazwaEt.Text
		baner.Size = UDim2.fromOffset(math.clamp(math.ceil(szer) + 30, 64, SZER_BILLBOARDU), WYS_NAZWY_CANDY)
	end
	local rzad = nowy("Frame", { Name = "Rzad", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1),
		Size = UDim2.new(1, 0, 0, WYS_RZEDU_CANDY), BackgroundTransparency = 1 }, bb)
	nowy("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 4) }, rzad)
	if r then
		-- ranga: pigułka z napisem i znaczkiem na lewym końcu (gwiazdka zestawu / korona z dawnej pastylki BOSS)
		local chip = Candy.pigulka(rzad, if r == "boss" then "Fioletowa" else "Zolta", { Name = "Ranga",
			Size = UDim2.fromOffset(74, WYS_RZEDU_CANDY), LayoutOrder = 1 })
		local znak = Candy.ikona(chip, if r == "boss" then "korona" else "gwiazda", { Name = "Znak", AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.new(0, 12, 0.5, 0), Size = UDim2.fromOffset(26, 26), ZIndex = 3 })
		if znak and r == "boss" then
			obrys(znak, 1.5) -- korona w kółku z obrysem tuszu, jak pigułki
		end
		local napis = nowy("TextLabel", { Name = "Napis", Position = UDim2.fromScale(0.36, 0.16), Size = UDim2.fromScale(0.56, 0.68),
			BackgroundTransparency = 1, Font = NAPISY, TextScaled = true, Text = if r == "boss" then "BOSS" else "RARE",
			TextColor3 = K.bialy, ZIndex = 3 }, chip)
		obrys(napis, 1.5, true)
	end
	local pastylka = Candy.pigulka(rzad, "Biala", { Name = "Poziom", Size = UDim2.fromOffset(64, WYS_RZEDU_CANDY), LayoutOrder = 2 })
	local etykieta = nowy("TextLabel", { Name = "Napis", Position = UDim2.fromScale(0.13, 0.17), Size = UDim2.fromScale(0.74, 0.66),
		BackgroundTransparency = 1, Font = NAPISY, TextScaled = true, Text = "LV ?", TextColor3 = Candy.GRANAT, ZIndex = 3 }, pastylka)
	local obrysLv = obrys(etykieta, 1.5, true)
	obrysLv.Enabled = false -- tylko na czerwonej pigułce (biały napis)
	-- miecze (walka trwa)
	local miecze = nowy("ImageLabel", { Name = "Miecze", Size = UDim2.fromOffset(24, 24), LayoutOrder = 3,
		BackgroundTransparency = 1, Image = OBRAZ.miecze, ScaleType = Enum.ScaleType.Fit, Visible = false }, rzad)
	bb.Parent = w.model
	w.candy = true
	w.etykieta, w.nazwaEt, w.miecze, w.czerwona, w.rangaTabliczki = etykieta, nazwaEt, miecze, nil, r
	w.baner, w.pastylkaLv, w.obrysLv = baner, pastylka, obrysLv
	w.tabliczka = bb
	odswiezTabliczke(w)
	w.ulozNazwe()
	odlegloscTabliczki(w)
end

local function dodajTabliczke(w)
	local r = rangaWidoku(w.cfg)
	if Candy then
		dodajTabliczkeCandy(w, r)
		return
	end
	local rr = r or "zwykly"
	local wysBaneru = WYS_BANERU + (if r == "boss" then WYS_KORONY else 0)
	local wysBillboardu = wysBaneru + 2 + WYS_RZEDU
	local bb = Instance.new("BillboardGui")
	bb.Name = "Tabliczka"
	bb.Adornee = w.glowa
	bb.Size = UDim2.fromOffset(SZER_BILLBOARDU, wysBillboardu)
	-- dolny rząd (LV) stoi tam, gdzie dawna tabliczka (punkt nad głową), baner z nazwą rośnie nad nim
	bb.SizeOffset = Vector2.new(0, (wysBillboardu / 2 - WYS_RZEDU / 2) / wysBillboardu)
	bb.MaxDistance = if r then (Stale :: any)[ZASIEG_RANGI[r]] or Stale.TABLICZKA_ZASIEG else Stale.TABLICZKA_ZASIEG
	bb.AlwaysOnTop = false
	bb.LightInfluence = 0
	bb:SetAttribute("Ranga", rr)
	local baner, nazwaEt = obrazZNapisem("Baner", OBRAZ.baner[rr], UDim2.fromOffset(SZER_BANERU, wysBaneru), POLE_NAZWY[rr], bb)
	baner.AnchorPoint = Vector2.new(0.5, 0)
	baner.Position = UDim2.fromScale(0.5, 0)
	nazwaEt.Name = "Nazwa"
	nazwaEt.TextColor3 = KOLOR_NAZWY[rr]
	nowy("UITextSizeConstraint", { MaxTextSize = 19, MinTextSize = 9 }, nazwaEt)
	obrys(nazwaEt, 2, true)
	local rzad = nowy("Frame", { Name = "Rzad", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1),
		Size = UDim2.new(1, 0, 0, WYS_RZEDU), BackgroundTransparency = 1 }, bb)
	nowy("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder, Padding = UDim.new(0, 3) }, rzad)
	if r then
		-- znaczek rangi z grafiki: koło z gwiazdką / koroną po lewej, napis w pastylce
		local chip, napis = obrazZNapisem("Ranga", OBRAZ.ranga[r], UDim2.fromOffset(64, 23), { 0.36, 0.9, 0.2, 0.78 }, rzad)
		chip.LayoutOrder = 1
		napis.Text = if r == "boss" then "BOSS" else "RARE"
		napis.TextColor3 = if r == "boss" then K.bialy else K.tusz
		if r == "boss" then
			obrys(napis, 1.5, true)
		end
	end
	local pastylka, etykieta = obrazZNapisem("Poziom", OBRAZ.poziom, UDim2.fromOffset(64, 23), { 0.13, 0.87, 0.2, 0.78 }, rzad)
	pastylka.LayoutOrder = 2
	etykieta.TextColor3 = K.tusz
	etykieta.Text = "LV ?"
	local obrysLv = obrys(etykieta, 1.5, true)
	obrysLv.Enabled = false -- tylko na czerwonej pastylce (biały napis)
	-- miecze (walka trwa)
	local miecze = nowy("ImageLabel", { Name = "Miecze", Size = UDim2.fromOffset(24, 24), LayoutOrder = 3,
		BackgroundTransparency = 1, Image = OBRAZ.miecze, ScaleType = Enum.ScaleType.Fit, Visible = false }, rzad)
	bb.Parent = w.model
	w.etykieta, w.nazwaEt, w.miecze, w.czerwona, w.rangaTabliczki = etykieta, nazwaEt, miecze, nil, r
	w.baner, w.pastylkaLv, w.obrysLv = baner, pastylka, obrysLv
	w.tabliczka = bb
	odswiezTabliczke(w)
	odlegloscTabliczki(w)
end

local function zniszczWidok(id: string)
	local w = widoki[id]
	if not w then
		return
	end
	widoki[id] = nil
	sumaCzesci -= w.koszt or 0
	if w.klipy then
		pcall(function()
			w.klipy:zniszcz()
		end)
	end
	if w.model then
		w.model:Destroy()
	end
end

-- własny potwór wraca po wygranej: płynnie, bez pstryknięcia w polu widzenia
local function pojawSie(w)
	local czesci = {}
	for _, d in w.model:GetDescendants() do
		if d:IsA("BasePart") then
			d.LocalTransparencyModifier = 1
			table.insert(czesci, d)
		end
	end
	task.spawn(function()
		local t0 = os.clock()
		repeat
			task.wait()
			local a = math.min((os.clock() - t0) / Stale.POJAWIENIE_S, 1)
			for _, d in czesci do
				d.LocalTransparencyModifier = 1 - a
			end
		until a >= 1 or not w.model.Parent
	end)
end

local function zbudujWidok(cfg: Instance)
	local id = cfg.Name
	local klucz = cfg:GetAttribute("Gatunek")
	local pozA = cfg:GetAttribute("Pozycja")
	if type(klucz) ~= "string" or typeof(pozA) ~= "Vector3" then
		return
	end
	local yaw = cfg:GetAttribute("Kierunek")
	yaw = if type(yaw) == "number" then yaw else 0
	local poz = grunt(pozA)
	local cf = cfZiemi(poz, yaw)
	local w = { id = id, cfg = cfg, gatunek = klucz, poz = poz, cel = poz, predkosc = Vector3.zero, zostalo = 0,
		ostatniaPozycja = pozA, yaw = yaw, akcja = nil, stan = nil, animowany = false, koszt = 0,
		-- rozłożenie rzadszych klipów dalekich widoków na różne klatki (patrz krokWidoku)
		odl = (poz - workspace.CurrentCamera.CFrame.Position).Magnitude, dtKlipow = 0, klatkiKlipow = math.random(0, 2) }
	local gotowe = false
	if tryb == "aktorzy" and not zepsute[klucz] and Tabela and Tabela.aktorzy[klucz] and daneAktorow[klucz] then
		local ok, blad = pcall(budujAktora, w, cfg, cf)
		if ok then
			gotowe = true
		else
			zepsute[klucz] = true
			warn(P .. "nie zbudował się model " .. klucz .. " — ten gatunek pokazuję jako bryłę: " .. tostring(blad))
			if w.klipy then
				pcall(function()
					w.klipy:zniszcz()
				end)
			end
			if w.model then
				w.model:Destroy()
			end
			w.model, w.klipy, w.wpis = nil, nil, nil
		end
	end
	if not gotowe then
		budujZastepczy(w, cfg, cf)
	end
	-- poprawka recenzji: widok rejestrujemy PRZED tabliczką — gdyby tabliczka rzuciła błąd, model byłby już w
	-- Widoki, ale poza rejestrem, a pętla budowy klonowałaby go co 0,1 s od nowa (wyciek brył)
	widoki[id] = w
	sumaCzesci += w.koszt
	dodajTabliczke(w)
	if wracajacy[id] then
		wracajacy[id] = nil
		pojawSie(w)
	end
end

-- Własne potwory (Stale.WLASNE_POTWORY, 25.12.2026): pokonanego potwora serwer zostawia innym graczom, a nam podaje w
-- atrybucie czas powrotu. Wraca, gdy ten czas minął, od walki upłynęło WLASNE_UKRYCIE_S i odeszliśmy kawałek dalej.
-- Bez atrybutu (nikogo innego w pobliżu) serwer usuwa potwora z mapy i sprząta ChildRemoved niżej.
local function odkryjWlasne()
	local teraz, serwer = os.clock(), workspace:GetServerTimeNow()
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	for id, od in ukryte do
		local cfg = folderStanu:FindFirstChild(id)
		local wraca = cfg and cfg:GetAttribute(ATR_POKONANY)
		if cfg and type(wraca) == "number" and wraca <= serwer and teraz >= od then
			local poz = cfg:GetAttribute("Pozycja")
			local blisko = hrp and hrp:IsA("BasePart") and typeof(poz) == "Vector3"
				and Vector2.new(poz.X - hrp.Position.X, poz.Z - hrp.Position.Z).Magnitude < Stale.WLASNE_DALEKO
			if not blisko or teraz >= od + Stale.WLASNE_NAJDLUZEJ_S - Stale.WLASNE_UKRYCIE_S then
				ukryte[id] = nil
				wracajacy[id] = true
			end
		end
	end
end

------------------------------------------------------------------ wybór widoków (co 0,5 s) i budowa (co 0,1 s)
local function wybierzWidoki()
	if walkaTrwa() then
		return -- kamera stoi przy arenie prototypu: wybór „najbliższych kamerze” poczeka do końca walki
	end
	odkryjWlasne()
	if not biom or not biom.Parent then
		biom = workspace:FindFirstChild(Stale.NAZWA_BIOMU)
		promien.FilterDescendantsInstances = if biom then { biom } else {}
	end
	local oko = workspace.CurrentCamera.CFrame.Position
	local lista = {}
	for _, cfg in folderStanu:GetChildren() do
		if cfg:IsA("Configuration") and not ukryte[cfg.Name] then
			local poz = cfg:GetAttribute("Pozycja")
			if typeof(poz) == "Vector3" then
				table.insert(lista, { cfg = cfg, d = (poz - oko).Magnitude })
			end
		end
	end
	table.sort(lista, function(a, b)
		return a.d < b.d
	end)
	if wymuszony then
		for i, e in lista do
			if e.cfg.Name == wymuszony then
				table.remove(lista, i)
				table.insert(lista, 1, e)
				break
			end
		end
	end
	local ranga: { [string]: number } = {}
	local odleglosc: { [string]: number } = {}
	for i, e in lista do
		ranga[e.cfg.Name] = i
		odleglosc[e.cfg.Name] = e.d
	end
	-- niszczenie: poza 14 najbliższymi, dalej niż 135, ukryty albo zniknął
	for id in widoki do
		local r = ranga[id]
		if not r or r > Stale.MAKS_WIDOKOW_TWARDO or (odleglosc[id] > Stale.PROMIEN_USUNIECIA and id ~= wymuszony) then
			zniszczWidok(id)
		end
	end
	-- budowa: pierwsza dwunastka w promieniu 120 (kolejka w kolejności odległości)
	table.clear(kolejkaBudowy)
	for i = 1, math.min(#lista, Stale.MAKS_WIDOKOW) do
		local e = lista[i]
		if (e.d <= Stale.PROMIEN_WIDOKU or e.cfg.Name == wymuszony) and not widoki[e.cfg.Name] then
			table.insert(kolejkaBudowy, e.cfg.Name)
		end
	end
	-- klipy tylko dla 12 najbliższych istniejących widoków; dalsze stoją w ostatniej pozie
	local n = 0
	for _, e in lista do
		local w = widoki[e.cfg.Name]
		if w then
			n += 1
			w.animowany = n <= Stale.MAKS_WIDOKOW
			w.odl, w.ranga = e.d, n
			odlegloscTabliczki(w)
		end
	end
	liczbaAnimowanych = math.min(n, Stale.MAKS_WIDOKOW)
	kontener:SetAttribute("KlientWidoki", n)
end

local function zbudujKolejny()
	if walkaTrwa() then
		return
	end
	while #kolejkaBudowy > 0 do
		local id = table.remove(kolejkaBudowy, 1) :: string
		local cfg = folderStanu:FindFirstChild(id)
		if cfg and not widoki[id] and not ukryte[id] then
			local klucz = cfg:GetAttribute("Gatunek")
			if type(klucz) == "string" then
				local koszt = kosztWidoku(klucz)
				if sumaCzesci + koszt > Stale.BUDZET_CZESCI and koszt <= Stale.BUDZET_CZESCI then
					-- D-107 (19.11.2026, więcej potworów): budżet brył zajmowały dalsze widoki zbudowane wcześniej, a potwór
					-- tuż przy graczu zostawał bez widoku (próba w Play: 8 wilków, 2 niewidoczne). Najbliższy ma pierwszeństwo:
					-- zwalniamy najdalsze widoki — tylko dalsze od kandydata, więc nic nie miga; budżet zostaje ten sam
					local poz = cfg:GetAttribute("Pozycja")
					local d = if typeof(poz) == "Vector3" then (poz - workspace.CurrentCamera.CFrame.Position).Magnitude else math.huge
					while sumaCzesci + koszt > Stale.BUDZET_CZESCI do
						local najdalszy, dNaj = nil, d
						for idW, w in widoki do
							if idW ~= wymuszony and (w.odl or 0) > dNaj then
								najdalszy, dNaj = idW, w.odl
							end
						end
						if not najdalszy then
							break
						end
						zniszczWidok(najdalszy)
					end
				end
				if sumaCzesci + koszt <= Stale.BUDZET_CZESCI then
					zbudujWidok(cfg)
					return -- najwyżej jeden klon na BUDOWA_CO
				end
			end
			-- przekroczyłby budżet brył i nie ma dalszych widoków do zwolnienia: nie budujemy (następny wybór spróbuje znowu)
		end
	end
end

folderStanu.ChildRemoved:Connect(function(cfg)
	zniszczWidok(cfg.Name)
	ukryte[cfg.Name] = nil
	wracajacy[cfg.Name] = nil
end)

------------------------------------------------------------------ podpowiedź E (rozdz. 4.5)
local kotwica = Instance.new("Part")
kotwica.Name = "KotwicaE"
kotwica.Size = Vector3.new(0.5, 0.5, 0.5)
kotwica.Transparency = 1
kotwica.Anchored = true
kotwica.CanCollide = false
kotwica.CanQuery = false
kotwica.CanTouch = false
kotwica.CastShadow = false
kotwica.CFrame = CFrame.new(0, 100, 0) -- byle gdzie (podpowiedź wyłączona); nie poniżej FallenPartsDestroyHeight
kotwica.Parent = folderWidokow

local podpowiedz = Instance.new("ProximityPrompt")
podpowiedz.Name = "PodpowiedzLasu"
podpowiedz.KeyboardKeyCode = Enum.KeyCode.E
podpowiedz.GamepadKeyCode = Enum.KeyCode.ButtonX
podpowiedz.HoldDuration = 0
podpowiedz.RequiresLineOfSight = false
podpowiedz.ClickablePrompt = true -- na telefonie podpowiedź jest przyciskiem do stuknięcia
podpowiedz.MaxActivationDistance = 40 -- bramkę (8 + promień, wysokość ≤ 6) robimy sami
podpowiedz.ActionText = "Fight"
podpowiedz.ObjectText = ""
podpowiedz.Enabled = false
podpowiedz.Parent = kotwica

local kandydat: string? = nil
local mojaWalka: { id: string, gatunek: string, straznik: boolean, auto: boolean }? = nil

local function wybierzKandydata(): string?
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if not hrp or not hrp:IsA("BasePart") then
		return nil
	end
	local p = hrp.Position
	local najlepszy, najblizej = nil, math.huge
	for _, cfg in folderStanu:GetChildren() do
		-- 25.12.2026 (Stale.WSPOLNY_POTWOR): potwora, z którym walczy inny gracz, też można zaatakować; najpierw wolne
		local zajety = cfg:GetAttribute("Stan") == "zajety"
		if not cfg:IsA("Configuration") or ukryte[cfg.Name] or (zajety and not Stale.WSPOLNY_POTWOR)
			or (mojaWalka and mojaWalka.id == cfg.Name) then -- wynik mojej walki z nim jeszcze nieodczytany (poWalce)
			continue
		end
		local poz = cfg:GetAttribute("Pozycja")
		if typeof(poz) ~= "Vector3" or math.abs(poz.Y - p.Y) > Stale.MAKS_ROZNICA_WYSOKOSCI then
			continue
		end
		local g = gatunek(cfg:GetAttribute("Gatunek"))
		local zasieg = Stale.ZASIEG_E + (if g and type(g.promien) == "number" then g.promien else 0)
		-- M6: bieżący kandydat ma zapas (podpowiedź nie miga przy chodzącym potworze; serwer ma większy zapas)
		if cfg.Name == kandydat and kontener:GetAttribute(Stale.ATRYBUT_KOTWICY_STAREJ) ~= true then
			zasieg += Stale.HISTEREZA_E
		end
		local d = Vector2.new(poz.X - p.X, poz.Z - p.Z).Magnitude
		local dd = if zajety then d + Stale.KARA_ZAJETEGO else d
		if d <= zasieg and dd < najblizej then
			najlepszy, najblizej = cfg.Name, dd
		end
	end
	return najlepszy
end

-- punkt nad głową kandydata: głowa widoku albo Pozycja + pół wysokości.
-- Poprawka wdrożenia (15.11, Studio): ProximityPrompt działa tylko wtedy, gdy jego kotwica jest na ekranie. Punkt
-- „Pasek” Strażnika jest ok. 15,6 studa nad posadzką, więc gracz stojący przy nim miał kotwicę nad górną krawędzią
-- kadru — podpowiedź była włączona, ale niewidoczna, i E nic nie robiło. Kotwica stoi więc najwyżej
-- KOTWICA_MAKS_WYS nad ziemią (slime, muchomornik i wilk są niżsi, więc u nich nic się nie zmienia).
local KOTWICA_MAKS_WYS = 5.5
local function punktKotwicy(id: string): Vector3?
	local w = widoki[id]
	if w and w.glowa and w.glowa.Parent then
		local p = w.glowa.WorldPosition
		local sufit = w.poz.Y + KOTWICA_MAKS_WYS
		return if p.Y > sufit then Vector3.new(p.X, sufit, p.Z) else p
	end
	local cfg = folderStanu:FindFirstChild(id)
	local poz = cfg and cfg:GetAttribute("Pozycja")
	if typeof(poz) == "Vector3" then
		return poz + Vector3.new(0, math.min(wymiary(cfg:GetAttribute("Gatunek"))[2] / 2, KOTWICA_MAKS_WYS), 0)
	end
	return nil
end

-- M6 (17.11.2026, przejście gry: E przy chodzących potworach zaczęło walkę w 6 z 15 prób, z kamerą za plecami postaci
-- — od razu): ProximityPrompt pokazuje się i przyjmuje E tylko wtedy, gdy jego kotwica jest w kadrze (linii widzenia
-- nie wymaga — RequiresLineOfSight = false). Gdy kamera patrzy na postać z przodu albo z boku, potwór obok niej bywa
-- za kamerą albo poza kadrem: podpowiedź znikała, a E nic nie robiło. Teraz, gdy punkt nad potworem jest poza kadrem,
-- kotwica staje nad głową postaci (lekko w stronę potwora) — w kamerze trzeciej osoby postać jest zawsze w kadrze.
local function naEkranie(p: Vector3): boolean
	local kamera = workspace.CurrentCamera
	if not kamera then
		return true
	end
	local v, widac = kamera:WorldToViewportPoint(p)
	local r = kamera.ViewportSize
	local m = Stale.MARGINES_EKRANU_E
	return widac and v.Z > 0 and v.X >= r.X * m and v.X <= r.X * (1 - m) and v.Y >= r.Y * m and v.Y <= r.Y * (1 - m)
end

local function punktPodpowiedzi(id: string): Vector3?
	local p = punktKotwicy(id)
	if not p or kontener:GetAttribute(Stale.ATRYBUT_KOTWICY_STAREJ) == true or naEkranie(p) then
		return p
	end
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if not hrp or not hrp:IsA("BasePart") then
		return p
	end
	local ku = Vector3.new(p.X - hrp.Position.X, 0, p.Z - hrp.Position.Z)
	local krok = if ku.Magnitude > 0.1 then ku.Unit * Stale.KOTWICA_KU_POTWOROWI else Vector3.zero
	local nadGlowa = hrp.Position + krok + Vector3.new(0, Stale.KOTWICA_NAD_POSTACIA, 0)
	if naEkranie(nadGlowa) then
		return nadGlowa
	end
	-- kamera tuż przy postaci (np. między nią a potworem): kotwica przed kamerą, pod środkiem kadru — zawsze widać
	local kamera = workspace.CurrentCamera
	if kamera then
		local przed = kamera.CFrame.Position + kamera.CFrame.LookVector * Stale.KOTWICA_PRZED_KAMERA
			- kamera.CFrame.UpVector * (Stale.KOTWICA_PRZED_KAMERA * 0.25)
		if (przed - hrp.Position).Magnitude < podpowiedz.MaxActivationDistance - 2 then
			return przed
		end
	end
	return nadGlowa
end

-- Paweł 6.12: okienko „E · Fight” stoi nad głową potwora, w miejscu jego tabliczki, i ma już nazwę i poziom — na czas
-- podpowiedzi tabliczka tego jednego potwora jest schowana (napisy nie nakładają się na siebie)
local schowanaTabliczka: BillboardGui? = nil
local function schowajTabliczke(id: string?)
	local w = id and widoki[id]
	local bb = w and w.tabliczka
	if bb == schowanaTabliczka then
		return
	end
	if schowanaTabliczka and schowanaTabliczka.Parent then
		schowanaTabliczka.Enabled = true
	end
	schowanaTabliczka = bb
	if bb then
		bb.Enabled = false
	end
end

local function odswiezPodpowiedz()
	kandydat = if walkaTrwa() then nil else wybierzKandydata()
	schowajTabliczke(if kandydat and folderStanu:FindFirstChild(kandydat) then kandydat else nil)
	local cfg = kandydat and folderStanu:FindFirstChild(kandydat)
	if not cfg then
		kandydat = nil
		if podpowiedz.Enabled then
			podpowiedz.Enabled = false
		end
		return
	end
	local nazwa = cfg:GetAttribute("Nazwa")
	local obiekt = string.format("%s · LV %s", tostring(nazwa or "?"), tostring(cfg:GetAttribute("Poziom") or "?"))
	local akcja
	if not Odtwarzacz then
		akcja = "Fight unavailable"
	else
		local zostalo = Odtwarzacz.wolnaZa()
		akcja = if zostalo > 0 then string.format("Fight (in %d s)", math.ceil(zostalo)) else "Fight"
	end
	local prog = if cfg:GetAttribute("Straznik") == true then Stale.brakPoziomu(gracz) else nil -- D-321
	if prog then
		akcja = string.format(Stale.PROG_PODPOWIEDZ, prog)
	end
	if podpowiedz.ObjectText ~= obiekt then
		podpowiedz.ObjectText = obiekt
	end
	if podpowiedz.ActionText ~= akcja then
		podpowiedz.ActionText = akcja
	end
	local punkt = punktPodpowiedzi(kandydat :: string)
	if punkt then
		kotwica.CFrame = CFrame.new(punkt)
	end
	if not podpowiedz.Enabled then
		podpowiedz.Enabled = true
	end
end

------------------------------------------------------------------ walka (rozdz. 4.6, 5.1)
-- Poprawka P2 w odtwarzaczu (rozdz. 6) jest wgrana: panel wyniku bez JESZCZE RAZ (rewanż po przegranej = ponowne E).
local OPCJE_WALKI = { bezPowtorki = true }
-- D-287 (auto-walka): walka z serii AUTO gra się normalnie (tempo gracza), bez pomijania; okno wyniku zamyka się samo
local OPCJE_AUTO = { bezPowtorki = true, zamknijPo = Stale.AUTO_ZAMKNIJ_WYNIK_S }
local poWalce: () -> () -- niżej

local prosbaWalkiOd = -math.huge -- M6: kiedy ten las ostatnio poprosił o walkę (odmowa po tym czasie → dymek)

local function zacznijWalke(id: string, auto: boolean?): boolean
	-- M6: odmowa po stronie klienta nie jest już cicha (np. blokada po przewiniętej walce: serwer liczy pełny czas ×1)
	-- auto = true: walka z serii AUTO (D-287) — serwer sprawdza serię gracza (krok 6b SerwerPotworow)
	if not Odtwarzacz then
		pokazKomunikat(Stale.KOMUNIKATY_ODMOWY.brak_odtwarzacza)
		return false
	end
	if Odtwarzacz.czyTrwa() then
		return false
	end
	-- D-321: za niski poziom na Strażnika — napis z liczbami zamiast prośby do serwera (serwer i tak odmówi)
	local celu = folderStanu:FindFirstChild(id)
	local prog = if celu and celu:GetAttribute("Straznik") == true then Stale.brakPoziomu(gracz) else nil
	if prog then
		pokazKomunikat(string.format(Stale.PROG_KOMUNIKAT, prog, gracz:GetAttribute("Level") or 1), "klodka")
		return false
	end
	local zostalo = Odtwarzacz.wolnaZa()
	if zostalo > 0 then
		pokazKomunikat(string.format(Stale.KOMUNIKATY_ODMOWY.odpoczynek, math.max(1, math.ceil(zostalo))))
		return false
	end
	if mojaWalka then
		poWalce() -- wynik poprzedniej walki jeszcze nieodczytany (pętla co 0,25 s) — najpierw on
	end
	local cfg = folderStanu:FindFirstChild(id)
	local klucz = cfg and cfg:GetAttribute("Gatunek")
	mojaWalka = {
		id = id,
		gatunek = if type(klucz) == "string" then klucz else "",
		straznik = cfg ~= nil and (cfg:GetAttribute("Straznik") == true or klucz == "straznik_lasu"),
		auto = auto == true,
	}
	kontener:SetAttribute("OstatniWynik", nil) -- lokalnie; odtwarzacz ustawi go w Sesja:pokazWynik
	kontener:SetAttribute("OstatniaOdmowa", nil) -- M6: odtwarzacz wpisze tu powód odmowy serwera → dymek (niżej)
	prosbaWalkiOd = os.clock()
	zsynchronizujBohatera() -- poza trybem testowym: klasa gracza (stan gracza)
	-- odtwarzacz sam wysyła prośbę do kontener.Zdalne.RozpocznijWalke2: trzy napisy z list (D-016); D-287: czwarte
	-- pole auto = true tylko w serii AUTO
	local wybor = { klasa = bohater.klasa, przeciwnik = id, poziom = bohater.poziom, auto = if auto then true else nil }
	task.spawn(Odtwarzacz.uruchom, kontener, wybor, if auto then OPCJE_AUTO else OPCJE_WALKI)
	return true
end

podpowiedz.Triggered:Connect(function(kto: Player)
	if kto ~= gracz then
		return
	end
	local id = kandydat
	if id then
		zacznijWalke(id)
	end
end)

-- M6: E bez podpowiedzi (potwór właśnie odszedł z zasięgu) — zamiast ciszy dymek „Podejdź bliżej”, gdy jakiś wolny
-- potwór jest niedaleko (do Stale.ZASIEG_E + promień + Stale.ZASIEG_DYMKU_E); daleko od potworów E nic nie mówi
game:GetService("UserInputService").InputBegan:Connect(function(wejscie: InputObject, przetworzone: boolean)
	if przetworzone or wejscie.KeyCode ~= Enum.KeyCode.E or podpowiedz.Enabled or walkaTrwa() then
		return
	end
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if not hrp or not hrp:IsA("BasePart") then
		return
	end
	local p = hrp.Position
	local zajetyObok = false -- Paweł 23.12.2026: potwór walczący z innym graczem — dawniej E milczało
	for _, cfg in folderStanu:GetChildren() do
		local poz = cfg:GetAttribute("Pozycja")
		local niedostepny = cfg:GetAttribute("Stan") == "zajety" and not Stale.WSPOLNY_POTWOR
		if typeof(poz) == "Vector3" and niedostepny and Vector2.new(poz.X - p.X, poz.Z - p.Z).Magnitude <= Stale.ZASIEG_E + 6 then
			zajetyObok = true
		end
		if typeof(poz) == "Vector3" and not niedostepny and not ukryte[cfg.Name]
			and math.abs(poz.Y - p.Y) <= Stale.MAKS_ROZNICA_WYSOKOSCI then
			local g = gatunek(cfg:GetAttribute("Gatunek"))
			local zasieg = Stale.ZASIEG_E + (if g and type(g.promien) == "number" then g.promien else 0) + Stale.ZASIEG_DYMKU_E
			if Vector2.new(poz.X - p.X, poz.Z - p.Z).Magnitude <= zasieg then
				pokazKomunikat(Stale.KOMUNIKATY_ODMOWY.za_daleko)
				return
			end
		end
	end
	if zajetyObok then
		pokazKomunikat(Stale.KOMUNIKATY_ODMOWY.zly_wybor)
	end
end)

function poWalce()
	local walka = mojaWalka
	if not walka then
		return
	end
	mojaWalka = nil
	local wynik = kontener:GetAttribute("OstatniWynik")
	kontener:SetAttribute("KlientOstatniaWalka", walka.id .. "/" .. tostring(wynik))
	if wynik == "wygrana" then
		-- widok znika od razu; serwer usunie potwora po zajetyDo, a gdy widzi go ktoś inny — zostawi go innym i poda nam
		-- czas powrotu (własne potwory, odkryjWlasne).
		-- Poprawka wdrożenia: odtwarzanie trwa dłużej niż walka.czas (wejście i okno wyniku), więc serwer zwykle usunął
		-- już Configuration — wtedy nie wpisujemy id na listę ukrytych (ChildRemoved już przeszło i nie wyczyściłoby go).
		if folderStanu:FindFirstChild(walka.id) then
			ukryte[walka.id] = os.clock() + Stale.WLASNE_UKRYCIE_S
		end
		zniszczWidok(walka.id)
		if walka.straznik then
			-- jeden baner (17.11.2026): podpis może podmienić inny skrypt kontenera (las-pas: brama do Bagna otwarta);
			-- atrybut jest lokalny i zużywany tutaj — skrypt, który go ustawił, nie pokazuje już własnego banera
			local podpis = kontener:GetAttribute("PodpisBaneraStraznika")
			if type(podpis) == "string" and podpis ~= "" then
				kontener:SetAttribute("PodpisBaneraStraznika", nil)
				kontener:SetAttribute("BanerStraznikaZPodpisem", podpis)
			else
				podpis = Stale.PODPIS_STRAZNIKA
			end
			pokazBaner(Stale.TYTUL_BANERA_STRAZNIKA, podpis, Stale.BANER_S)
		end
	end
	-- zabezpieczenie: odtwarzacz przywraca kamerę sam; gdyby jednak została skryptowa — zwykła kamera postaci
	task.delay(0.5, function()
		local kamera = workspace.CurrentCamera
		if not walkaTrwa() and kamera.CameraType == Enum.CameraType.Scriptable then
			local postac = gracz.Character
			local hum = postac and postac:FindFirstChildOfClass("Humanoid")
			kamera.CameraType = Enum.CameraType.Custom
			if hum then
				kamera.CameraSubject = hum
			end
		end
	end)
end

------------------------------------------------------------------ panel bohatera (rozdz. 4.6)
local panelPrzycisk: GuiObject? = nil
local panelOkno: GuiObject? = nil
local panelWidoczny: boolean? = nil

-- czy postać stoi w lesie tego kontenera (płyta biomu z zapasem); bez danych o płycie — zawsze (jak dawniej)
local function wLesie(): boolean
	if not Stale.PANEL_TYLKO_W_LESIE or not obszarLasu then
		return true
	end
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if not hrp or not hrp:IsA("BasePart") then
		return false
	end
	local p = hrp.Position
	local o = obszarLasu :: any
	return p.X >= o.x1 and p.X <= o.x2 and p.Z >= o.z1 and p.Z <= o.z2
end

-- jeden panel na ekranie (17.11.2026): przycisk i okno tylko w lesie tego kontenera; ScreenGui zostaje włączony
-- (Enabled przełącza odtwarzacz walki, gdy chowa GUI na czas walki — tu go nie ruszamy)
local function odswiezWidocznoscPanelu()
	-- 3.12.2026: panel bohatera to próba („YOUR HERO (TEST)”, „Your hero: … · LV …”) — w wydaniu gracze go nie widzą
	local ukryty = true
	-- @proby: w Studio panel widać; tryb nagrania (prośba okna marketingu): Workspace.NagranieMarketingu = true chowa
	-- go na żywo (pętla co 0,5 s), false przywraca
	ukryty = workspace:GetAttribute("NagranieMarketingu") == true
	-- @/proby
	local widac = wLesie() and not ukryty
	if panelPrzycisk and panelPrzycisk.Visible ~= widac then
		panelPrzycisk.Visible = widac
	end
	if not widac and panelOkno and panelOkno.Visible then
		panelOkno.Visible = false
	end
	if panelWidoczny ~= widac then
		panelWidoczny = widac
		kontener:SetAttribute("KlientPanelWidoczny", widac) -- lokalnie, do testów
	end
end

local function zbudujPanel()
	local playerGui = gracz:WaitForChild("PlayerGui")
	local stary = playerGui:FindFirstChild(Stale.GUI_BOHATERA)
	if stary then
		stary:Destroy()
	end
	local gui = nowy("ScreenGui", { Name = Stale.GUI_BOHATERA, ResetOnSpawn = false, IgnoreGuiInset = false, DisplayOrder = 5,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, nil)
	gui:SetAttribute("Wygenerowane", true)
	-- wdrożenie 15.11: kontrakt mówi „lewy górny róg”, ale tam stoi HUD gry (portret gracza) i przycisk na niego
	-- nachodził — przycisk stoi więc u góry na środku, gdzie ekran jest wolny (także w emulatorze telefonu)
	local przycisk = nowy("TextButton", { Name = "Przycisk", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, Stale.PANEL_Y),
		Size = UDim2.fromOffset(250, 34),
		BackgroundColor3 = K.krem, TextColor3 = K.tusz, Font = KOMIKS, TextScaled = true, AutoButtonColor = false,
		BorderSizePixel = 0, Text = "" }, gui)
	rog(przycisk, 0.3)
	obrys(przycisk, 3)
	nowy("UIPadding", { PaddingLeft = UDim.new(0, 8), PaddingRight = UDim.new(0, 8), PaddingTop = UDim.new(0, 4),
		PaddingBottom = UDim.new(0, 4) }, przycisk)

	local okno = nowy("Frame", { Name = "Okno", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(360, 220), BackgroundColor3 = K.krem, BorderSizePixel = 0, Visible = false, ZIndex = 2 }, gui)
	rog(okno, 0.08)
	obrys(okno, 4)
	nowy("TextLabel", { Name = "Tytul", BackgroundTransparency = 1, Position = UDim2.fromOffset(12, 6), Size = UDim2.new(1, -24, 0, 28),
		Font = KOMIKS, TextScaled = true, Text = "YOUR HERO (TEST)", TextColor3 = K.tusz, ZIndex = 3 }, okno)
	-- Poprawka kontroli (15.11, wycinek ekranu telefonu): szare nagłówki na kremowym tle były ledwo widoczne,
	-- więc nagłówki mają kolor tuszu jak tytuł; od tytułu różnią się wielkością.
	local function naglowek(tekst: string, y: number)
		nowy("TextLabel", { Name = "Naglowek", BackgroundTransparency = 1, Position = UDim2.fromOffset(12, y), Size = UDim2.new(1, -24, 0, 16),
			Font = KOMIKS, TextScaled = true, Text = tekst, TextColor3 = K.tusz, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 3 }, okno)
	end
	local function opcja(nazwa: string, tekst: string, x: number, y: number, szer: number)
		local b = nowy("TextButton", { Name = nazwa, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(szer, 40),
			BackgroundColor3 = K.bialy, TextColor3 = K.tusz, Font = KOMIKS, TextScaled = true, AutoButtonColor = false,
			BorderSizePixel = 0, Text = tekst, ZIndex = 3 }, okno)
		rog(b, 0.2)
		obrys(b, 3)
		nowy("UIPadding", { PaddingTop = UDim.new(0, 6), PaddingBottom = UDim.new(0, 6), PaddingLeft = UDim.new(0, 4),
			PaddingRight = UDim.new(0, 4) }, b)
		return b
	end

	naglowek("CLASS", 38)
	local przyciskiKlas: { [string]: TextButton } = {}
	for i, klasa in Stale.KLASY do
		local b = opcja("Klasa_" .. klasa, string.upper(NAZWY_KLAS[klasa] or klasa), 12 + (i - 1) * 114, 56, 108)
		przyciskiKlas[klasa] = b
		b.Activated:Connect(function()
			ustawBohatera(klasa, bohater.poziom)
		end)
	end
	naglowek("HERO LEVEL (AUTO = MONSTER LEVEL)", 102)
	local przyciskiPoziomow: { [string]: TextButton } = {}
	for i, poziom in Stale.POZIOMY_BOHATERA do
		local b = opcja("Poziom_" .. poziom, if poziom == "auto" then "AUTO" else poziom, 12 + (i - 1) * 85, 120, 79)
		przyciskiPoziomow[poziom] = b
		b.Activated:Connect(function()
			ustawBohatera(bohater.klasa, poziom)
		end)
	end
	local gotowe = nowy("TextButton", { Name = "Gotowe", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 170),
		Size = UDim2.fromOffset(170, 40), BackgroundColor3 = K.zielony, TextColor3 = K.bialy, Font = KOMIKS, TextScaled = true,
		AutoButtonColor = false, BorderSizePixel = 0, Text = "DONE", ZIndex = 3 }, okno)
	rog(gotowe, 0.25)
	obrys(gotowe, 3)
	obrys(gotowe, 2, true) -- białe litery z obrysem tuszu
	nowy("UIPadding", { PaddingTop = UDim.new(0, 6), PaddingBottom = UDim.new(0, 6) }, gotowe)

	local function odswiez()
		if trybTestowyBohatera() then
			przycisk.Text = Stale.PANEL_PREFIKS .. string.format("Hero: %s · LV %s", NAZWY_KLAS[bohater.klasa] or bohater.klasa, bohater.poziom)
		else
			-- stan gracza: tylko napis (klasa ze startu, poziom gracza); okna wyboru T1 nie ma
			przycisk.Text = Stale.PANEL_PREFIKS .. string.format("Your hero: %s · LV %d", NAZWY_KLAS[bohater.klasa] or bohater.klasa, poziomGracza())
			okno.Visible = false
		end
		for klasa, b in przyciskiKlas do
			b.BackgroundColor3 = if klasa == bohater.klasa then K.zolty else K.bialy
			b:SetAttribute("Wybrany", klasa == bohater.klasa)
		end
		for poziom, b in przyciskiPoziomow do
			b.BackgroundColor3 = if poziom == bohater.poziom then K.zolty else K.bialy
			b:SetAttribute("Wybrany", poziom == bohater.poziom)
		end
	end
	przycisk.Activated:Connect(function()
		okno.Visible = trybTestowyBohatera() and not okno.Visible
	end)
	gotowe.Activated:Connect(function()
		okno.Visible = false
	end)
	naZmianeBohatera = function()
		odswiez()
		for _, w in widoki do
			odswiezTabliczke(w)
		end
	end
	odswiez()
	panelPrzycisk, panelOkno = przycisk, okno
	odswiezWidocznoscPanelu()
	gui.Parent = playerGui
	return gui
end

-- pomiar kosztu (wdrożenie 15.11; tylko do testów): koszt[nazwa] = { suma, n, maks } w sekundach
local koszt: { [string]: { number } } = {}
local kosztOd = os.clock()
local function zmierz(nazwa: string, s: number)
	local k = koszt[nazwa]
	if not k then
		k = { 0, 0, 0 }
		koszt[nazwa] = k
	end
	k[1] += s
	k[2] += 1
	if s > k[3] then
		k[3] = s
	end
end

local function opisKosztu(zeruj: any)
	local okno = os.clock() - kosztOd
	local wynik = { okno = okno }
	for nazwa, k in koszt do
		-- sr i maks w ms na wywołanie; naSekunde = ms pracy na sekundę gry
		wynik[nazwa] = { sr = if k[2] > 0 then k[1] / k[2] * 1000 else 0, maks = k[3] * 1000, n = k[2],
			naSekunde = if okno > 0 then k[1] * 1000 / okno else 0 }
	end
	if zeruj == true then
		table.clear(koszt)
		kosztOd = os.clock()
	end
	return wynik
end

------------------------------------------------------------------ klatka (wygładzanie, grunt, obrót, klipy — rozdz. 4.2)
-- Poprawka wdrożenia (15.11, pomiar w Studio): 7 wilków w Ostępach kosztowało 2,2 ms na klatkę (cel: < 1 ms). Prawie
-- cały koszt to przestawienie korzenia (hrp.CFrame) modelu z 544 bryłami na spawach — ok. 0,31 ms na wilka na klatkę;
-- klipy (Klipy:krok + zastosuj) to tylko ok. 0,02 ms. Dlatego (1) widok spoza KLATKA_PELNA_RANGA najbliższych i dalej
-- niż KLATKA_PELNA_DO od kamery przestawiamy i animujemy co KLATKA_CO_DALEJ klatek (dalej niż KLATKA_POLOWA_DO — co
-- KLATKA_CO_DALEKO), z sumą dt, więc tempo ruchu i klipów się nie zmienia (rozdz. 10, łagodniejsza wersja cięcia 3);
-- (2) korzenia nie przestawiamy, gdy położenie i obrót się nie zmieniły (stojący potwór).
local lodKlipow = true -- haczyk „lod”, false → każdy widok co klatkę (do porównań)
local function krokWidoku(w, dt: number, liczKlipy: boolean)
	local cfg = w.cfg
	local pa = cfg:GetAttribute("Pozycja")
	if typeof(pa) == "Vector3" and pa ~= w.ostatniaPozycja then
		w.ostatniaPozycja = pa
		local cel = grunt(pa)
		if (cel - w.poz).Magnitude > Stale.SKOK_WYGLADZANIA then
			w.poz, w.cel, w.zostalo = cel, cel, 0 -- duży skok: przestawienie bez wygładzania
		else
			-- dojdzie do celu dokładnie wtedy, gdy przyjdzie następny (4 Hz)
			w.cel = cel
			w.predkosc = (cel - w.poz) / Stale.OKRES_RUCHU
			w.zostalo = Stale.OKRES_RUCHU
		end
	end
	if w.zostalo > 0 then
		local k = math.min(dt, w.zostalo)
		w.poz += w.predkosc * k
		w.zostalo -= k
		if w.zostalo <= 0 then
			w.poz = w.cel
		end
	end
	local kier = cfg:GetAttribute("Kierunek")
	if type(kier) == "number" then
		local roznica = (kier - w.yaw + math.pi) % (2 * math.pi) - math.pi -- najkrótsza droga
		local maks = Stale.OBROT_NA_S * dt
		w.yaw = (w.yaw + math.clamp(roznica, -maks, maks)) % (2 * math.pi)
	end
	local stan = cfg:GetAttribute("Stan")
	if stan ~= w.stan and w.miecze then
		w.stan = stan
		w.miecze.Visible = stan == "zajety"
	end
	-- co ile klatek przestawiamy model i liczymy klipy (położenie w pamięci i tak idzie co klatkę)
	w.dtKlipow += dt
	w.klatkiKlipow += 1
	local co = 1
	if lodKlipow then
		local odl, ranga = w.odl or 0, w.ranga or 1
		if ranga > Stale.KLATKA_PELNA_RANGA and odl > Stale.KLATKA_PELNA_DO then
			co = if odl <= Stale.KLATKA_POLOWA_DO then Stale.KLATKA_CO_DALEJ else Stale.KLATKA_CO_DALEKO
		end
	end
	if w.klatkiKlipow < co then
		return
	end
	local dtk = w.dtKlipow
	w.dtKlipow, w.klatkiKlipow = 0, 0
	if w.poz ~= w.zapisanaPoz or w.yaw ~= w.zapisanyYaw then
		w.zapisanaPoz, w.zapisanyYaw = w.poz, w.yaw
		local t0 = os.clock()
		w.hrp.CFrame = cfZiemi(w.poz, w.yaw) * w.przes
		zmierz("korzen", os.clock() - t0)
	end
	if w.klipy and w.animowany and liczKlipy then
		local akcja = if stan == "idzie" then "ruch" else "spoczynek"
		if akcja ~= w.akcja then
			w.akcja = akcja
			local nazwa = w.wpis and w.wpis.klipy and w.wpis.klipy[akcja]
			if type(nazwa) == "string" then
				w.klipy:graj(nazwa, { petla = true, przejscie = 0.2 })
			end
		end
		local t0 = os.clock()
		w.klipy:krok(dtk)
		w.klipy:zastosuj()
		zmierz("klipy", os.clock() - t0)
	end
end

local polaczenieKlatki: RBXScriptConnection? = nil
polaczenieKlatki = RunService.PreSimulation:Connect(function(dt: number)
	if not kontener.Parent then
		if polaczenieKlatki then
			polaczenieKlatki:Disconnect()
		end
		return
	end
	local t0 = os.clock()
	local ok, blad = xpcall(function()
		local liczKlipy = not walkaTrwa()
		for _, w in widoki do
			if w.cfg.Parent then
				krokWidoku(w, dt, liczKlipy)
			end
		end
		if kandydat and podpowiedz.Enabled then
			local punkt = punktPodpowiedzi(kandydat)
			if punkt then
				kotwica.CFrame = CFrame.new(punkt)
			end
		end
	end, debug.traceback)
	zmierz("klatka", os.clock() - t0)
	if not ok then
		zglosBlad("klatka", blad)
	end
end)

------------------------------------------------------------------ pętle
local function petla(nazwa: string, okres: number, f: () -> ())
	task.spawn(function()
		while kontener.Parent do
			local t0 = os.clock()
			local ok, blad = xpcall(f, debug.traceback)
			zmierz(nazwa, os.clock() - t0)
			if not ok then
				zglosBlad(nazwa, blad)
			end
			task.wait(okres)
		end
	end)
end

------------------------------------------------------------------ auto-walka (D-287, agent Karola 16.12.2026)
-- Serię prowadzi serwer (src/server/AutoWalka.server.luau): atrybuty gracza AutoWalka (seria trwa), AutoGatunki (gatunki
-- z 5 własnymi wygranymi, po przecinku), AutoPelne (gatunki z pełnym składnikiem). Ten klient tylko prowadzi postać do
-- najbliższego takiego potwora w swojej krainie i prosi o walkę z flagą auto — serwer sprawdza ją jeszcze raz (krok 6b).
-- Strażnika nie wybiera nigdy. Lokalny atrybut gracza AutoKraina_<kontener> = postać stoi w tej krainie (przycisk AUTO,
-- src/client/AutoWalkaClient). Brak celu przez Stale.AUTO_BEZ_CELU_S → prośba o koniec serii z powodem — przez lokalny
-- atrybut gracza Stale.ATRYBUT_AUTO_KONIEC, który czyta i wysyła przycisk AUTO (ten klient nic nie wysyła — test_styku).
local autoCel: string? = nil
local autoCelOd = 0
local autoBezCeluOd: number? = nil
local autoPominiete: { [string]: number } = {} -- id potwora → do kiedy (os.clock) go nie wybierać
local autoOstatniaPoz: Vector3? = nil
local autoRuchOd = 0
local autoSzedl = false
local autoKraina: boolean? = nil -- ostatnio ustawiony AutoKraina_<kontener>

local function zbiorZListy(a: any): { [string]: boolean }
	local z = {}
	if type(a) == "string" then
		for s in string.gmatch(a, "[^,]+") do
			z[s] = true
		end
	end
	return z
end

local function autoKoniec(powod: string)
	-- wartość z czasem: ten sam powód drugi raz też zmienia atrybut (przycisk AUTO bierze część przed „#”)
	gracz:SetAttribute(Stale.ATRYBUT_AUTO_KONIEC, powod .. "#" .. string.format("%.2f", os.clock()))
end

local function autoZatrzymajRuch(hum: Humanoid?, hrp: BasePart?)
	if autoSzedl and hum and hrp then
		hum:MoveTo(hrp.Position)
	end
	autoSzedl = false
	autoCel = nil
end

local function autoKrok()
	local wKrainie = wLesie() or mojaWalka ~= nil -- walka tej krainy trwa (scena bywa na arenie biomu)
	if autoKraina ~= wKrainie then
		autoKraina = wKrainie
		gracz:SetAttribute("AutoKraina_" .. kontener.Name, wKrainie) -- lokalnie (atrybut klienta nie idzie na serwer)
	end
	local postac = gracz.Character
	local hum = postac and postac:FindFirstChildOfClass("Humanoid")
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if gracz:GetAttribute(Stale.ATRYBUT_AUTO) ~= true or not wKrainie or not hum or not hrp or not hrp:IsA("BasePart") then
		autoZatrzymajRuch(hum, if hrp and hrp:IsA("BasePart") then hrp else nil)
		autoBezCeluOd = nil
		return
	end
	if not Odtwarzacz or walkaTrwa() or Odtwarzacz.czyTrwa() or mojaWalka or Odtwarzacz.wolnaZa() > 0 or hum.Health <= 0 then
		autoSzedl = false
		autoCel = nil
		autoBezCeluOd = nil
		return -- walka trwa albo odpoczynek po niej; następny cel po
	end
	local teraz = os.clock()
	local p = hrp.Position
	local gatunki = zbiorZListy(gracz:GetAttribute(Stale.ATRYBUT_AUTO_GATUNKI))
	local wymagane = gracz:GetAttribute(Stale.ATRYBUT_AUTO_WYMAGANE)
	local bezWarunku = type(wymagane) == "number" and wymagane <= 0
	local pelne = zbiorZListy(gracz:GetAttribute(Stale.ATRYBUT_AUTO_PELNE))
	-- cel: najbliższy potwór gatunku z ≥ 5 wygranymi (najpierw wolny), bez pełnego składnika, nie Strażnik, w zasięgu
	local najlepszy, najblizej, poz = nil, math.huge, nil
	local nowe, zapelnione = false, false
	for _, cfg in folderStanu:GetChildren() do
		local zajety = cfg:GetAttribute("Stan") == "zajety"
		if not cfg:IsA("Configuration") or ukryte[cfg.Name] or (zajety and not Stale.WSPOLNY_POTWOR) then
			continue
		end
		local klucz = cfg:GetAttribute("Gatunek")
		if cfg:GetAttribute("Straznik") == true or klucz == "straznik_lasu" or type(klucz) ~= "string" then
			continue
		end
		local pc = cfg:GetAttribute("Pozycja")
		if typeof(pc) ~= "Vector3" or math.abs(pc.Y - p.Y) > Stale.MAKS_ROZNICA_WYSOKOSCI then
			continue
		end
		local d = Vector2.new(pc.X - p.X, pc.Z - p.Z).Magnitude
		if d > Stale.AUTO_ZASIEG then
			continue
		end
		-- 19.12.2026 (D-303): serwer publikuje AutoWymagane = 0 — bez warunku własnych wygranych każdy gatunek jest celem
		if not gatunki[klucz] and not bezWarunku then
			nowe = true
			continue
		end
		if pelne[klucz] then
			zapelnione = true
			continue
		end
		if (autoPominiete[cfg.Name] or 0) > teraz then
			continue
		end
		-- bieżący cel ma zapas (nie przeskakujemy między dwoma potworami w podobnej odległości)
		local dd = if cfg.Name == autoCel then d - 6 else d
		if zajety then
			dd += Stale.KARA_ZAJETEGO -- najpierw wolne potwory, dopiero potem ten, którego bije inny gracz
		end
		if dd < najblizej then
			najlepszy, najblizej, poz = cfg, dd, pc
		end
	end
	if not najlepszy then
		autoZatrzymajRuch(hum, hrp)
		autoBezCeluOd = autoBezCeluOd or teraz
		if teraz - (autoBezCeluOd :: number) >= Stale.AUTO_BEZ_CELU_S then
			autoBezCeluOd = nil
			autoKoniec(if zapelnione then "pelny_plecak" elseif nowe then "nowe_gatunki" else "brak_celu")
		end
		return
	end
	autoBezCeluOd = nil
	local id = najlepszy.Name
	if id ~= autoCel then
		autoCel, autoCelOd = id, teraz
	end
	local g = gatunek(najlepszy:GetAttribute("Gatunek"))
	local zasieg = Stale.ZASIEG_E + (if g and type(g.promien) == "number" then g.promien else 0)
	local d = Vector2.new(poz.X - p.X, poz.Z - p.Z).Magnitude
	if d <= zasieg then
		autoZatrzymajRuch(hum, hrp)
		-- po odmowie serwera (np. inny gracz był pierwszy) ten cel czeka; po walce i tak znika albo seria staje
		autoPominiete[id] = teraz + Stale.AUTO_POMIN_S
		zacznijWalke(id, true)
		return
	end
	if teraz - autoCelOd > Stale.AUTO_DOJSCIE_S then
		autoPominiete[id] = teraz + Stale.AUTO_POMIN_S -- nie dało się dojść (przeszkoda): inny cel
		autoZatrzymajRuch(hum, hrp)
		return
	end
	-- idziemy do potwora (do brzegu jego zasięgu); utknięcie w miejscu → skok
	local cel = Vector3.new(poz.X, p.Y, poz.Z)
	hum:MoveTo(cel + (p - cel).Unit * math.max(zasieg - 2, 1))
	autoSzedl = true
	if autoOstatniaPoz and (p - autoOstatniaPoz).Magnitude < 0.3 and teraz - autoRuchOd > 1 then
		hum.Jump = true
		autoRuchOd = teraz
	elseif not autoOstatniaPoz or (p - autoOstatniaPoz).Magnitude >= 0.3 then
		autoRuchOd = teraz
	end
	autoOstatniaPoz = p
end

petla("wybór widoków", Stale.WYBOR_CO, wybierzWidoki)
petla("budowa widoków", Stale.BUDOWA_CO, zbudujKolejny)
petla("podpowiedź", Stale.PODPOWIEDZ_CO, odswiezPodpowiedz)
petla("koniec walki", 0.25, function()
	if mojaWalka and not walkaTrwa() then
		poWalce()
	end
end)
petla("panel bohatera", 0.5, odswiezWidocznoscPanelu)
petla("auto-walka", Stale.AUTO_CO, autoKrok) -- D-287

local guiBohatera: Instance? = nil
do
	local ok, wynik = pcall(zbudujPanel)
	if ok then
		guiBohatera = wynik
	else
		zglosBlad("panel bohatera", wynik)
	end
end
kontener:SetAttribute("KlientKlasa", bohater.klasa)
kontener:SetAttribute("KlientPoziom", bohater.poziom)

-- stan gracza: panel idzie za klasą i poziomem gracza, za trybem testowym i za kontenerem stanu (pojawia się / znika)
local function poZmianieStanuGracza()
	local udalo, blad = pcall(zsynchronizujBohatera)
	if not udalo then
		zglosBlad("stan gracza", blad)
	end
end
gracz:GetAttributeChangedSignal(Stale.ATRYBUT_KLASY_GRACZA):Connect(poZmianieStanuGracza)
gracz:GetAttributeChangedSignal(Stale.ATRYBUT_POZIOMU_GRACZA):Connect(poZmianieStanuGracza)
kontener:GetAttributeChangedSignal(Stale.ATRYBUT_TESTU_BOHATERA):Connect(poZmianieStanuGracza)
workspace.ChildAdded:Connect(function(d: Instance)
	if d.Name == Stale.KONTENER_STANU then
		task.delay(1, poZmianieStanuGracza)
	end
end)
workspace.ChildRemoved:Connect(function(d: Instance)
	if d.Name == Stale.KONTENER_STANU then
		poZmianieStanuGracza()
	end
end)
poZmianieStanuGracza()

-- M6: odmowa serwera po E (odtwarzacz wpisuje powód do OstatniaOdmowa tego kontenera) → dymek lasu z powodem. Ogólny
-- dymek prototypu (KlientWalki2, „Serwer nie przyjął tego wyboru…”) w lesie mylił, więc zastępujemy go naszym.
kontener:GetAttributeChangedSignal("OstatniaOdmowa"):Connect(function()
	local powod = kontener:GetAttribute("OstatniaOdmowa")
	if type(powod) ~= "string" or os.clock() - prosbaWalkiOd > 20 then
		return
	end
	task.delay(0.1, function()
		local playerGui = gracz:FindFirstChildOfClass("PlayerGui")
		local ogolny = playerGui and playerGui:FindFirstChild(Stale.GUI_KOMUNIKATU_PROTOTYPU)
		if ogolny then
			ogolny:Destroy()
		end
		pokazKomunikat(Stale.KOMUNIKATY_ODMOWY[powod] or Stale.KOMUNIKATY_ODMOWY.blad_silnika)
	end)
end)

-- sprzątanie własnych ScreenGui, gdy kontener zniknie (np. koniec testu)
kontener.AncestryChanged:Connect(function()
	if not kontener:IsDescendantOf(game) then
		if guiBohatera then
			guiBohatera:Destroy()
		end
		local playerGui = gracz:FindFirstChildOfClass("PlayerGui")
		local baner = playerGui and playerGui:FindFirstChild(Stale.GUI_BANERA)
		if baner then
			baner:Destroy()
		end
	end
end)

------------------------------------------------------------------ haczyk testowy (rozdz. 8.6)
local sterowanie = sygnaly:WaitForChild("SterowanieKlienta", 5)
if sterowanie and sterowanie:IsA("BindableFunction") then
	sterowanie.OnInvoke = function(polecenie: string, a: any, b: any)
		if polecenie == "stan" then
			local n, nUkrytych = 0, 0
			for _ in widoki do
				n += 1
			end
			for _ in ukryte do
				nUkrytych += 1
			end
			return {
				tryb = tryb, widoki = n, animowane = liczbaAnimowanych, czesciWidokow = sumaCzesci, najblizszy = kandydat,
				podpowiedz = podpowiedz.Enabled, bohater = { klasa = bohater.klasa, poziom = bohater.poziom },
				walka = walkaTrwa(), ukryte = nUkrytych, bledy = licznikBledow,
				autoCel = autoCel, autoKraina = wLesie(), -- D-287
			}
		elseif polecenie == "walcz" then
			if type(a) ~= "string" then
				return false
			end
			return zacznijWalke(a)
		elseif polecenie == "walcz_auto" then
			-- D-287: walka z flagą auto (próba odmów serwera: Strażnik, nowy gatunek, pełny składnik)
			if type(a) ~= "string" then
				return false
			end
			return zacznijWalke(a, true)
		elseif polecenie == "bohater" then
			return ustawBohatera(a, b)
		elseif polecenie == "koszt" then
			return opisKosztu(a)
		elseif polecenie == "lod" then
			lodKlipow = a ~= false
			return lodKlipow
		elseif polecenie == "wymus" then
			-- (16.11, przelot kamery lasu-pasa) ten widok budujemy zawsze i przed innymi; nil = koniec wymuszenia
			wymuszony = if type(a) == "string" then a else nil
			return true
		elseif polecenie == "klip" then
			-- (16.11) jednorazowy klip b na widoku a (np. ryk Strażnika w przelocie), potem spoczynek → bool
			local w = if type(a) == "string" then widoki[a] else nil
			if not w or not w.klipy or type(b) ~= "string" or not w.klipy:maKlip(b) then
				return false
			end
			local spoczynek = w.wpis and w.wpis.klipy and w.wpis.klipy.spoczynek
			w.klipy:graj(b, { petla = false, przejscie = 0.15, potem = if type(spoczynek) == "string" then spoczynek else nil })
			-- bieżąca akcja zostaje „ta sama”, więc krokWidoku nie przerwie klipu własnym spoczynkiem / ruchem
			w.akcja = if w.cfg:GetAttribute("Stan") == "idzie" then "ruch" else "spoczynek"
			return true
		end
		return false
	end
else
	warn(P .. "brak Sygnaly/SterowanieKlienta (BindableFunction) — haczyk testowy klienta wyłączony")
end

kontener:SetAttribute("KlientGotowy", true)
print(P .. "klient gotowy: tryb " .. tryb .. ", potworów w Stan: " .. #folderStanu:GetChildren())
