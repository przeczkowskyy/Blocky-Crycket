--!strict
--[[
	Questy — tablica questów (Paweł 25.11: tablica w miasteczku zamiast rankingu; gracz wybiera questy, wybrane
	trafiają do wysuwanej szuflady po prawej). Wersja bazowa u Pawła; okno: src/client/OknoQuestowClient.client.luau,
	szuflada: src/client/QuestyClient.client.luau. Status: propozycja (B&C/UI/Tablica questów (propozycja).md).

	Dwa rodzaje: DZIENNE (zerują się o północy UTC) i OSIĄGNIĘCIA (jednorazowe). Postęp liczy się zawsze, także
	bez wybrania; „śledzenie” (do MAKS_SLEDZONYCH) tylko przypina quest do szuflady. Nagrodę gracz odbiera na tablicy.

	Skąd postęp (bez zmian w plikach Karola — serwer patrzy na atrybuty gracza i jedno własne zdarzenie):
	  kostka    — zmiana atrybutu MistrzPole (src/server/MistrzGier.server.luau: każdy rzut przesuwa pionek)
	  plansza   — wzrost atrybutu MistrzPlansza
	  walki     — wygrana walka: Sygnaly/WynikWalki serwerów potworów krain (30.11.2026; wcześniej przyrost XP albo
	              Level — liczył też przegrane, bo przegrana daje 20% XP, i dwa razy wygraną z awansem)
	  rybki     — przyrost atrybutu Gold (Rybki, D-146), sumowane same przyrosty
	  drzewko   — zmiana atrybutu SkillTree (zakup węzła)
	  poziom    — atrybut Level (wartość, nie licznik)
	  jajka     — ServerStorage.QuestPostep:Fire(gracz, "jajka", n) z src/server/JajkoKorowe.server.luau
	Inne skrypty serwera mogą zgłaszać postęp tak samo: ServerStorage.QuestPostep:Fire(gracz, licznik, ile).

	15.12.2026 (D-280, Karol: więcej questów do wydania; zmiana w pliku Pawła w porozumieniu, D-275) — nowe liczniki:
	  walki_las / walki_bagno / walki_dzungla / walki_pustynia / walki_gory — wygrana w krainie (kontener serwera potworów → KRAINA_KONTENERA)
	  straznicy — wygrana ze Strażnikiem (info.straznik z Sygnaly/WynikWalki)
	  wykucia, zaklecia, ocena_<X> (udane ulepszenie do oceny X), sprzedaz — swiat/kuznia/zrodla/SerwerKuzni
	  sakwy, sprzedaz — swiat/bizuteria/zrodla/SerwerBizuterii; pet_zalozony — src/server/OknoPetow.server.luau
	Liczniki wyliczane (licznik w Def):
	  "atr:<Atrybut>"  — 1, gdy atrybut gracza == true (z zapisu postępu: PokonalStraznika<Krainy>, WidzialPrzelot<Krainy>
	                     — gracz, który już to zrobił przed questami, dostaje osiągnięcie od razu)
	  "ocena>=<X>"     — suma udanych ulepszeń do oceny X albo wyższej (kolejność OCENY jak w kuźni)
	Nagrody wszystkich questów są w jednej tabeli NAGRODY (do przeliczenia przy optymalizacji, D-280 — wstrzymana).

	Stan (liczniki, odebrane, śledzone, dzień) jest w profilu gracza: StanGracza/Sygnaly/DanePakietu, pakiet „questy”
	(30.11.2026, przegląd gry: wcześniej tylko pamięć sesji — po ponownym wejściu osiągnięcia dało się odebrać jeszcze
	raz). Wczytanie po wczytaniu profilu (StanGraczaWczytany == true), do tego czasu odbiór czeka; zapis najwyżej co
	sekundę po zmianie i od razu po odebraniu nagrody. Bez stanu gracza — jak dawniej, tylko pamięć sesji.
	Nagrody wypłaca stan gracza Karola: Workspace/StanGracza/Sygnaly/SterowanieSerwera("nagroda", gracz, lup, "Questy")
	(bez premii peta i Kowala i bez licznika walk); bez niego quest zostaje „do odebrania”, a okno mówi dlaczego.

	Zdalne: ReplicatedStorage.Questy (RemoteFunction)
	    "stan"        → { ok, dzienne = { wiersz… }, osiagniecia = { wiersz… }, sledzone = { id… }, maks, doPolnocy }
	    "sledz", id   → przypina / odpina quest (ten sam kształt odpowiedzi + tekst przy odmowie)
	    "odbierz", id → wypłaca nagrodę
	    "odbierz_wszystko" → wypłaca nagrody wszystkich gotowych questów (obie karty), każdą tą samą drogą co "odbierz";
	                     tekst = suma nagród (Karol 2.01.2027, zadanie: uwagi graczy)
	  wiersz = { id, nazwa, opis, postep, cel, nagroda, waluta = "fish" | "gems", gotowe, odebrane, sledzone }
	ReplicatedStorage.QuestyZdarzenia (RemoteEvent, serwer → klient): "stan", ta sama tabela — po zmianie postępu.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Liczby = require(RS:WaitForChild("Shared"):WaitForChild("Liczby")) -- suma nagród CLAIM ALL (D-252)

local MAKS_SLEDZONYCH = 3
local LIMIT = 0.25 -- s między zapytaniami gracza
local WYSYLKA_CO = 1 -- s: najczęściej tyle razy serwer wysyła klientowi nowy stan
local ROZBIEG = 2 -- s po wczytaniu profilu: atrybuty z zapisu (Rybki, XP) to nie postęp
local BEZ_STANU_S = 15 -- s: tyle czekamy na kontener StanGracza (potem tylko pamięć sesji)
local BEZ_ZAPISU_S = 2 -- s bez atrybutu StanGraczaWczytany = stan gracza bez zapisu (próba w Studio)
-- s: zmieniony stan idzie do profilu najwyżej tak często; DanePakietu("zapisz") pisze tylko w pamięci profilu
-- (do DataStore zapisuje stan gracza po swojemu), więc częsty zapis nic nie kosztuje, a przy wyjściu ginie najwyżej tyle
local ZAPIS_CO = 1
local PAKIET = "questy"
-- Karol 18.12 (zadanie: otwarcie Pustyni, D-302): walki Pustyni liczą się do questów (kontener PustyniaPasGra)
local KONTENERY_WALK = { "LasPasGra", "BagnoPasGra", "DzunglaPasGra", "PustyniaPasGra", "GoryPasGra", "LasPotwory" }
-- D-280: kraina kontenera walk (licznik walki_<kraina>)
local KRAINA_KONTENERA: { [string]: string } = { LasPasGra = "las", LasPotwory = "las", BagnoPasGra = "bagno", DzunglaPasGra = "dzungla", PustyniaPasGra = "pustynia", GoryPasGra = "gory" }
-- kolejność ocen jak swiat/kuznia (D.oceny.kolejnosc) — licznik „ocena>=X”
local OCENY = { "F", "D", "C", "B", "A", "S", "SS", "SSS" }

type Def = { id: string, nazwa: string, opis: string, licznik: string, cel: number, nagroda: number, waluta: string }

-- NAGRODY wszystkich questów w jednej tabeli: { ile, waluta } — do przeliczenia przy optymalizacji (D-280, wstrzymana).
-- Stare wartości bez zmian (liczby robocze); nowe (15.12.2026) w skali dzisiejszych DZIENNE i łupu walk: walka w Lesie
-- 20–70 Rybek (Strażnik 150), wykucie 100 / 250 / 450, sakwa 120 / 300 / 550 Rybek (Las / Bagno / Dżungla).
-- Karol 16.12 (D-292): „od razu z bomby wchodząc i odbierając achievementy mamy 677 rybek??” — wczesne cele (te, które
-- gracz robi w pierwszych minutach: kucie, pet, sprzedaż, zaklęcie, sakwa, ocena C) dają razem 195 Rybek zamiast 750;
-- o_walki25 300 (było 500); dzienne d_walki 120 (200), d_ulepsz 60 (150), d_jajka 200 (300). Rybki startowe ustawia
-- poradnik osobno (sejf: Tablica questów, sekcja nagród).
local NAGRODY: { [string]: { any } } = {
	-- dzienne
	d_walki = { 120, "fish" },
	d_jajka = { 200, "fish" },
	d_kostka = { 150, "fish" },
	d_rybki = { 3, "gems" },
	d_drzewko = { 2, "gems" },
	d_kuznia = { 200, "fish" }, -- nowe 15.12 (trzy)
	d_ulepsz = { 60, "fish" },
	d_straznik = { 3, "gems" },
	-- osiągnięcia
	o_kucie1 = { 25, "fish" }, -- nowe 15.12: wszystkie poza o_poziom5/10, o_walki25, o_jajka10, o_plansza, o_rybki5000
	o_pet = { 25, "fish" },
	o_sprzedaz = { 25, "fish" },
	o_zaklecie = { 50, "fish" },
	o_sakwa = { 30, "fish" },
	o_ocenaC = { 40, "fish" },
	o_poziom5 = { 10, "gems" },
	o_straznik_las = { 10, "gems" },
	o_walki25 = { 300, "fish" },
	o_jajka10 = { 15, "gems" },
	o_plansza = { 10, "gems" },
	o_bagno = { 300, "fish" },
	o_ocenaB = { 5, "gems" },
	o_kucie25 = { 5, "gems" },
	o_walki_las = { 500, "fish" },
	o_poziom10 = { 25, "gems" },
	o_straznik_bagno = { 15, "gems" },
	o_rybki5000 = { 20, "gems" },
	o_dzungla = { 500, "fish" },
	o_ocenaA = { 10, "gems" },
	o_walki_bagno = { 1000, "fish" },
	o_jajka30 = { 20, "gems" },
	o_straznik_dzungla = { 20, "gems" },
	o_walki_dzungla = { 1500, "fish" },
	-- Karol 18.12 (D-302): Pustynia — robocze, do przeliczenia przy optymalizacji (D-280)
	-- Karol 18.12 (zadanie: braki Pustyni — przelot): DESERT EXPLORER jak o_dzungla (300 → 500 → 700 rybek)
	o_pustynia = { 700, "fish" },
	o_straznik_pustynia = { 25, "gems" },
	o_walki_pustynia = { 2000, "fish" },
	-- 23.12.2026 (Góry w grze): o krok wyżej niż Pustynia, robocze
	o_gory = { 900, "fish" },
	o_straznik_gory = { 30, "gems" },
	o_walki_gory = { 2500, "fish" },
}

-- definicje (nagroda i waluta z NAGRODY); kolejność = kolejność w oknie (osiągnięcia mniej więcej po drodze gry)
local DZIENNE: { any } = { -- Def bez nagroda/waluta (dopisuje przygotuj)
	{ id = "d_walki", nazwa = "FOREST PATROL", opis = "Win fights", licznik = "walki", cel = 5 },
	{ id = "d_jajka", nazwa = "EGG HUNTER", opis = "Hatch eggs", licznik = "jajka", cel = 3 },
	{ id = "d_kostka", nazwa = "LUCKY ROLL", opis = "Roll the dice", licznik = "kostka", cel = 3 }, -- Karol 27.12.2026: rzut tylko darmowy, co 15 min (było 5)
	{ id = "d_rybki", nazwa = "FISH MARKET", opis = "Earn fish", licznik = "rybki", cel = 500 },
	{ id = "d_drzewko", nazwa = "STUDENT", opis = "Buy skill tree upgrades", licznik = "drzewko", cel = 1 },
	{ id = "d_kuznia", nazwa = "HOT IRON", opis = "Forge items at the forge", licznik = "wykucia", cel = 3 },
	{ id = "d_ulepsz", nazwa = "WHETSTONE", opis = "Upgrade item grades", licznik = "ocena>=F", cel = 3 },
	{ id = "d_straznik", nazwa = "GUARDIAN HUNT", opis = "Defeat a land guardian", licznik = "straznicy", cel = 1 },
}
local OSIAGNIECIA: { any } = {
	{ id = "o_kucie1", nazwa = "FIRST FORGE", opis = "Forge an item", licznik = "wykucia", cel = 1 },
	{ id = "o_pet", nazwa = "BEST FRIEND", opis = "Equip a pet", licznik = "pet_zalozony", cel = 1 },
	{ id = "o_sprzedaz", nazwa = "MERCHANT", opis = "Sell an item", licznik = "sprzedaz", cel = 1 },
	{ id = "o_zaklecie", nazwa = "SPELLBOUND", opis = "Enchant an item at the mage", licznik = "zaklecia", cel = 1 },
	{ id = "o_sakwa", nazwa = "TREASURE POUCH", opis = "Open a jewelry pouch", licznik = "sakwy", cel = 1 },
	{ id = "o_ocenaC", nazwa = "SHARP EDGE", opis = "Upgrade an item to grade C", licznik = "ocena>=C", cel = 1 },
	{ id = "o_poziom5", nazwa = "RISING STAR", opis = "Reach level 5", licznik = "poziom", cel = 5 },
	{ id = "o_straznik_las", nazwa = "FOREST GUARDIAN", opis = "Defeat the Forest Guardian", licznik = "atr:PokonalStraznikaLasu", cel = 1 },
	{ id = "o_walki25", nazwa = "MONSTER SLAYER", opis = "Win fights", licznik = "walki", cel = 25 },
	{ id = "o_jajka10", nazwa = "PET COLLECTOR", opis = "Hatch eggs", licznik = "jajka", cel = 10 },
	{ id = "o_plansza", nazwa = "BOARD MASTER", opis = "Finish a game master board", licznik = "plansza", cel = 1 },
	{ id = "o_bagno", nazwa = "SWAMP EXPLORER", opis = "Enter the Swamp", licznik = "atr:WidzialPrzelotBagna", cel = 1 },
	{ id = "o_ocenaB", nazwa = "FINE STEEL", opis = "Upgrade an item to grade B", licznik = "ocena>=B", cel = 1 },
	{ id = "o_kucie25", nazwa = "MASTER SMITH", opis = "Forge items", licznik = "wykucia", cel = 25 },
	{ id = "o_walki_las", nazwa = "FOREST HUNTER", opis = "Win fights in the Forest", licznik = "walki_las", cel = 50 },
	{ id = "o_poziom10", nazwa = "LOCAL HERO", opis = "Reach level 10", licznik = "poziom", cel = 10 },
	{ id = "o_straznik_bagno", nazwa = "SWAMP GUARDIAN", opis = "Defeat the Swamp Guardian", licznik = "atr:PokonalStraznikaBagna", cel = 1 },
	{ id = "o_rybki5000", nazwa = "FISH TYCOON", opis = "Earn fish", licznik = "rybki", cel = 5000 },
	{ id = "o_dzungla", nazwa = "JUNGLE EXPLORER", opis = "Enter the Jungle", licznik = "atr:WidzialPrzelotDzungli", cel = 1 },
	{ id = "o_ocenaA", nazwa = "MASTERWORK", opis = "Upgrade an item to grade A", licznik = "ocena>=A", cel = 1 },
	{ id = "o_walki_bagno", nazwa = "SWAMP HUNTER", opis = "Win fights in the Swamp", licznik = "walki_bagno", cel = 50 },
	{ id = "o_jajka30", nazwa = "PET MASTER", opis = "Hatch eggs", licznik = "jajka", cel = 30 },
	{ id = "o_straznik_dzungla", nazwa = "JUNGLE GUARDIAN", opis = "Defeat the Jungle Guardian", licznik = "atr:PokonalStraznikaDzungli", cel = 1 },
	{ id = "o_walki_dzungla", nazwa = "JUNGLE HUNTER", opis = "Win fights in the Jungle", licznik = "walki_dzungla", cel = 50 },
	-- Karol 18.12 (zadanie: braki Pustyni): przelot pierwszego wejścia w Pustyni działa (swiat/cutscenka_biomu → WidzialPrzelotPustyni)
	{ id = "o_pustynia", nazwa = "DESERT EXPLORER", opis = "Enter the Desert", licznik = "atr:WidzialPrzelotPustyni", cel = 1 },
	{ id = "o_straznik_pustynia", nazwa = "DESERT GUARDIAN", opis = "Defeat the Hourglass Guardian", licznik = "atr:PokonalStraznikaPustyni", cel = 1 },
	{ id = "o_walki_pustynia", nazwa = "DESERT HUNTER", opis = "Win fights in the Desert", licznik = "walki_pustynia", cel = 50 },
	{ id = "o_gory", nazwa = "PEAK EXPLORER", opis = "Enter the Peaks", licznik = "atr:WidzialPrzelotGor", cel = 1 },
	{ id = "o_straznik_gory", nazwa = "PEAK GUARDIAN", opis = "Defeat the Stone Shepherd", licznik = "atr:PokonalStraznikaGor", cel = 1 },
	{ id = "o_walki_gory", nazwa = "PEAK HUNTER", opis = "Win fights in the Peaks", licznik = "walki_gory", cel = 50 },
}
local DEF: { [string]: Def } = {}
local CZY_DZIENNY: { [string]: boolean } = {}
local ATRYBUTY_QUESTOW: { string } = {} -- atrybuty gracza liczników „atr:” (zmiana = odświeżenie okna)
local function przygotuj(d: Def)
	local n = NAGRODY[d.id]
	assert(n and type(n[1]) == "number" and (n[2] == "fish" or n[2] == "gems"), "[Questy] brak nagrody w NAGRODY: " .. d.id)
	d.nagroda, d.waluta = n[1], n[2]
	DEF[d.id] = d
	local atr = if string.sub(d.licznik, 1, 4) == "atr:" then string.sub(d.licznik, 5) else nil
	if atr and not table.find(ATRYBUTY_QUESTOW, atr) then
		table.insert(ATRYBUTY_QUESTOW, atr)
	end
end
for _, d in ipairs(DZIENNE) do
	przygotuj(d)
	CZY_DZIENNY[d.id] = true
end
for _, d in ipairs(OSIAGNIECIA) do
	przygotuj(d)
end

local function zdalny(klasa: string, nazwa: string): Instance
	local i = RS:FindFirstChild(nazwa)
	if not i then
		i = Instance.new(klasa)
		i.Name = nazwa
		i.Parent = RS
	end
	return i :: Instance
end
local F = zdalny("RemoteFunction", "Questy") :: RemoteFunction
local Z = zdalny("RemoteEvent", "QuestyZdarzenia") :: RemoteEvent
local postepZdarzenie = ServerStorage:FindFirstChild("QuestPostep") :: BindableEvent?
if not postepZdarzenie then
	local e = Instance.new("BindableEvent")
	e.Name = "QuestPostep"
	e.Parent = ServerStorage
	postepZdarzenie = e
end

type Stan = {
	dzien: string,
	dzienne: { [string]: number }, -- liczniki od północy
	stale: { [string]: number }, -- liczniki od początku sesji
	odebrane: { [string]: boolean },
	sledzone: { string },
	ostatnie: number,
	brudny: boolean,
	poprzednie: { [string]: any }, -- ostatnie wartości atrybutów (do liczenia przyrostów)
	wczytane: boolean, -- stan z profilu już wczytany (do tego czasu odbiór czeka)
	od: number, -- od kiedy przyrosty atrybutów to postęp (po wczytaniu profilu)
	zmiany: boolean, -- coś do zapisania w profilu
	zapisano: number,
}
local stany: { [Player]: Stan } = {}

local function dzis(): string
	return os.date("!%Y%m%d") :: string
end

local function stan(gracz: Player): Stan
	local s = stany[gracz]
	if not s then
		s = { dzien = dzis(), dzienne = {}, stale = {}, odebrane = {}, sledzone = {}, ostatnie = 0, brudny = false, poprzednie = {},
			wczytane = false, od = math.huge, zmiany = false, zapisano = 0 }
		stany[gracz] = s
	end
	if s.dzien ~= dzis() then
		-- nowy dzień: liczniki dzienne od zera, odebrane dzienne wracają, śledzone dzienne zostają przypięte
		s.dzien = dzis()
		s.dzienne = {}
		for id in pairs(s.odebrane) do
			if CZY_DZIENNY[id] then
				s.odebrane[id] = nil
			end
		end
		s.brudny = true
		s.zmiany = true
	end
	return s
end

local function licznik(gracz: Player, s: Stan, d: Def): number
	if d.licznik == "poziom" then
		local lv = gracz:GetAttribute("Level")
		return if typeof(lv) == "number" then lv else 1
	end
	if string.sub(d.licznik, 1, 4) == "atr:" then
		-- D-280: osiągnięcie z atrybutu zapisu postępu (np. PokonalStraznikaLasu)
		return if gracz:GetAttribute(string.sub(d.licznik, 5)) == true then 1 else 0
	end
	local t = if CZY_DZIENNY[d.id] then s.dzienne else s.stale
	if string.sub(d.licznik, 1, 7) == "ocena>=" then
		-- D-280: udane ulepszenia do oceny X albo wyższej
		local od = table.find(OCENY, string.sub(d.licznik, 8)) or 1
		local suma = 0
		for i = od, #OCENY do
			suma += t["ocena_" .. OCENY[i]] or 0
		end
		return suma
	end
	return t[d.licznik] or 0
end

local function wiersz(gracz: Player, s: Stan, d: Def)
	local p = math.min(licznik(gracz, s, d), d.cel)
	return {
		id = d.id, nazwa = d.nazwa, opis = d.opis, postep = p, cel = d.cel, nagroda = d.nagroda, waluta = d.waluta,
		gotowe = p >= d.cel, odebrane = s.odebrane[d.id] == true, sledzone = table.find(s.sledzone, d.id) ~= nil,
	}
end

local function widok(gracz: Player, s: Stan)
	local w = { ok = true, dzienne = {}, osiagniecia = {}, sledzone = table.clone(s.sledzone), maks = MAKS_SLEDZONYCH,
		doPolnocy = 86400 - (os.time() % 86400) }
	for _, d in ipairs(DZIENNE) do
		table.insert(w.dzienne, wiersz(gracz, s, d))
	end
	for _, d in ipairs(OSIAGNIECIA) do
		table.insert(w.osiagniecia, wiersz(gracz, s, d))
	end
	return w
end

-- Karol 23.12.2026 (zadanie: po samouczku od zera, D-330): „z zerowymi questami do odhaczenia” — w trakcie poradnika
-- (atrybut serwera poradnika) postęp się nie liczy i nagród się nie odbiera; przypiąć quest (TRACK) wolno
local function wPoradniku(gracz: Player): boolean
	return gracz:GetAttribute("PoradnikTrwa") == true
end

local function dodaj(gracz: Player, nazwa: string, ile: number)
	if ile <= 0 or not gracz.Parent or wPoradniku(gracz) then
		return
	end
	local s = stan(gracz)
	s.dzienne[nazwa] = (s.dzienne[nazwa] or 0) + ile
	s.stale[nazwa] = (s.stale[nazwa] or 0) + ile
	s.brudny = true
	s.zmiany = true
end

------------------------------------------------------------------ zapis w profilu (StanGracza/Sygnaly/DanePakietu)
local function stanGracza(): Instance?
	local k = workspace:FindFirstChild("StanGracza")
	return if k and k:GetAttribute("Wygenerowane") == true then k else nil
end

local function sygnalDanych(): BindableFunction?
	local k = stanGracza()
	if not k or k:GetAttribute("SerwerStanuGotowy") ~= true then
		return nil
	end
	local sy = k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild("DanePakietu")
	return if f and f:IsA("BindableFunction") then f else nil
end

local function doZapisu(s: Stan): any
	local odebrane = {}
	for id, v in pairs(s.odebrane) do
		if v then
			odebrane[id] = true
		end
	end
	return { dzien = s.dzien, dzienne = table.clone(s.dzienne), stale = table.clone(s.stale), odebrane = odebrane,
		sledzone = table.clone(s.sledzone) }
end

local function zapisz(gracz: Player, s: Stan)
	if not s.wczytane then
		return
	end
	local f = sygnalDanych()
	if not f then
		return
	end
	s.zmiany = false
	s.zapisano = os.clock()
	local ok, w = pcall(function()
		return (f :: BindableFunction):Invoke("zapisz", gracz, PAKIET, doZapisu(s))
	end)
	if not ok or type(w) ~= "table" or w.ok ~= true then
		s.zmiany = true -- spróbujemy przy następnej okazji
		warn("[Questy] zapis stanu questów: " .. tostring(if ok and type(w) == "table" then w.powod else w))
	end
end

local function liczby(t: any): { [string]: number }
	local w = {}
	if type(t) == "table" then
		for k, v in pairs(t) do
			if type(k) == "string" and type(v) == "number" and v == v and v >= 0 then
				w[k] = v
			end
		end
	end
	return w
end

-- po wczytaniu profilu: stan z zapisu + to, co przyszło przed wczytaniem (liczniki dodajemy, odebrane łączymy)
-- Czekamy na StanGraczaWczytany == true, bez limitu czasu (stan gracza ustawia go zawsze, także po nieudanym
-- wczytaniu). Nie wystarczy „~= false”: nasz PlayerAdded bywa przed PlayerAdded stanu gracza — atrybutu jeszcze nie
-- ma, „czytaj” oddałby pusty profil, a pierwszy zapis po wczytaniu nadpisałby questy z DataStore. Atrybut nieobecny
-- przez BEZ_ZAPISU_S = stan gracza bez zapisu (próba w Studio) — wtedy profil w pamięci jest od razu.
local function wczytaj(gracz: Player, s: Stan)
	local t0 = os.clock()
	local bezAtrybutuOd: number? = nil
	while gracz.Parent do
		local k = stanGracza()
		if not k then
			if os.clock() - t0 > BEZ_STANU_S then
				break -- gra bez stanu gracza: tylko pamięć sesji
			end
		elseif k:GetAttribute("SerwerStanuGotowy") == true then
			local w = gracz:GetAttribute("StanGraczaWczytany")
			if w == true then
				break
			elseif w == nil then
				bezAtrybutuOd = bezAtrybutuOd or os.clock()
				if os.clock() - (bezAtrybutuOd :: number) >= BEZ_ZAPISU_S then
					break
				end
			else
				bezAtrybutuOd = nil
			end
		end
		task.wait(0.5)
	end
	if not gracz.Parent then
		return
	end
	local f = sygnalDanych()
	local d: any = nil
	if f then
		local ok, w = pcall(function()
			return (f :: BindableFunction):Invoke("czytaj", gracz, PAKIET)
		end)
		if ok and type(w) == "table" then
			d = w
		end
	end
	if d then
		local tenSamDzien = d.dzien == s.dzien
		for k, v in pairs(liczby(d.stale)) do
			s.stale[k] = (s.stale[k] or 0) + v
		end
		if tenSamDzien then
			for k, v in pairs(liczby(d.dzienne)) do
				s.dzienne[k] = (s.dzienne[k] or 0) + v
			end
		end
		if type(d.odebrane) == "table" then
			for id, v in pairs(d.odebrane) do
				if v == true and type(id) == "string" and DEF[id] and (tenSamDzien or not CZY_DZIENNY[id]) then
					s.odebrane[id] = true
				end
			end
		end
		if #s.sledzone == 0 and type(d.sledzone) == "table" then
			for _, id in ipairs(d.sledzone) do
				-- D-292: zadania dzienne nie są śledzone (stare zapisy mogły je mieć)
				if type(id) == "string" and DEF[id] and not CZY_DZIENNY[id] and not s.odebrane[id] and #s.sledzone < MAKS_SLEDZONYCH then
					table.insert(s.sledzone, id)
				end
			end
		end
	end
	s.wczytane = true
	s.od = os.clock() + ROZBIEG
	s.brudny = true
	s.zmiany = true
end

(postepZdarzenie :: BindableEvent).Event:Connect(function(gracz: any, nazwa: any, ile: any)
	if typeof(gracz) == "Instance" and gracz:IsA("Player") and type(nazwa) == "string" then
		dodaj(gracz, nazwa, if type(ile) == "number" then ile else 1)
	end
end)

-- atrybuty gracza → liczniki
local function obserwuj(gracz: Player)
	local s = stan(gracz)
	task.spawn(wczytaj, gracz, s)
	local function atrybut(nazwa: string, zmiana: (stara: any, nowa: any) -> ())
		s.poprzednie[nazwa] = gracz:GetAttribute(nazwa)
		gracz:GetAttributeChangedSignal(nazwa):Connect(function()
			local nowa = gracz:GetAttribute(nazwa)
			local stara = s.poprzednie[nazwa]
			s.poprzednie[nazwa] = nowa
			if stara ~= nil and nowa ~= nil and nowa ~= stara and os.clock() >= s.od then -- wczytanie profilu to nie postęp
				zmiana(stara, nowa)
			end
		end)
	end
	atrybut("MistrzPole", function()
		dodaj(gracz, "kostka", 1)
	end)
	atrybut("MistrzPlansza", function(stara, nowa)
		if typeof(stara) == "number" and typeof(nowa) == "number" and nowa > stara then
			dodaj(gracz, "plansza", nowa - stara)
		end
	end)
	atrybut("Gold", function(stara, nowa)
		if typeof(stara) == "number" and typeof(nowa) == "number" and nowa > stara then
			dodaj(gracz, "rybki", nowa - stara)
		end
	end)
	atrybut("SkillTree", function()
		dodaj(gracz, "drzewko", 1)
	end)
	atrybut("Level", function()
		s.brudny = true -- odświeżenie osiągnięć „poziom”
	end)
	-- D-280: osiągnięcia z atrybutów zapisu postępu — także wartość z wczytania profilu (bez warunku rozbiegu)
	for _, nazwa in ipairs(ATRYBUTY_QUESTOW) do
		gracz:GetAttributeChangedSignal(nazwa):Connect(function()
			s.brudny = true
		end)
	end
end

local function wyplac(gracz: Player, d: Def): boolean
	local k = workspace:FindFirstChild("StanGracza")
	local sy = k and k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild("SterowanieSerwera")
	if not (f and f:IsA("BindableFunction")) then
		return false
	end
	local lup = { zloto = 0, gemy = 0, doswiadczenie = 0, tokeny_krainy = 0, kraina = "" }
	if d.waluta == "gems" then
		lup.gemy = d.nagroda
	else
		lup.zloto = d.nagroda
	end
	local ok, w = pcall(function()
		-- „nagroda”, nie „przyznaj”: przyznaj udaje wygraną walkę (premia peta i Kowala, licznik walk) — przegląd 30.11.2026
		return (f :: BindableFunction):Invoke("nagroda", gracz, lup, "Questy")
	end)
	return ok and type(w) == "table" and w.ok == true
end

-- Odbiór jednego questa: wszystkie sprawdzenia, rezerwacja, wypłata i zapis — wspólne dla CLAIM i CLAIM ALL
-- (Karol 2.01.2027, zadanie: uwagi graczy). Zwraca nil po wypłacie albo powód odmowy (tekst dla gracza).
local function odbierzJeden(gracz: Player, s: Stan, d: Def): string?
	if not s.wczytane then
		return "Loading your progress - try again in a moment"
	elseif wPoradniku(gracz) then
		return "Finish the tutorial first!" -- D-330: nagroda z poradnika i tak zniknęłaby na jego końcu
	elseif s.odebrane[d.id] then
		return "Already claimed"
	elseif licznik(gracz, s, d) < d.cel then
		return "Not finished yet"
	end
	-- rezerwacja przed wypłatą: drugie kliknięcie w trakcie nie wypłaci drugi raz
	s.odebrane[d.id] = true
	if not wyplac(gracz, d) then
		s.odebrane[d.id] = nil
		return "Your reward is not ready. Try again in a moment."
	end
	local i = table.find(s.sledzone, d.id)
	if i then
		table.remove(s.sledzone, i)
	end
	s.zmiany = true
	zapisz(gracz, s) -- odebrane od razu w profilu (wyjście zaraz po odbiorze nie zwróci nagrody)
	return nil
end

-- CLAIM ALL: po kolei każdy gotowy, nieodebrany quest (dzienne, potem cele); pierwsza odmowa wypłaty kończy (reszta
-- zostaje do odebrania). Zwraca jeden tekst z sumą wypłaconych nagród, np. „+645 FISH  +18 GEMS  (5 QUESTS)”.
local function odbierzWszystko(gracz: Player, s: Stan): string
	local ryby, gemy, ile = 0, 0, 0
	local powod: string? = nil
	for _, lista in ipairs({ DZIENNE, OSIAGNIECIA }) do
		for _, d in ipairs(lista) do
			if powod == nil and not s.odebrane[d.id] and licznik(gracz, s, d) >= d.cel then
				powod = odbierzJeden(gracz, s, d)
				if powod == nil then
					ile += 1
					if d.waluta == "gems" then
						gemy += d.nagroda
					else
						ryby += d.nagroda
					end
				end
			end
		end
	end
	if ile == 0 then
		return powod or "Nothing to claim yet"
	end
	local czesci = {}
	if ryby > 0 then
		table.insert(czesci, "+" .. Liczby.skrot(ryby) .. " FISH")
	end
	if gemy > 0 then
		table.insert(czesci, "+" .. Liczby.skrot(gemy) .. " GEMS")
	end
	table.insert(czesci, string.format("(%d %s)", ile, if ile == 1 then "QUEST" else "QUESTS"))
	return table.concat(czesci, "  ")
end

F.OnServerInvoke = function(gracz: Player, akcja: any, id: any)
	local s = stan(gracz)
	local t = os.clock()
	if t - s.ostatnie < LIMIT then
		return { ok = false, tekst = "Too fast" }
	end
	s.ostatnie = t
	if akcja == "stan" then
		return widok(gracz, s)
	elseif akcja == "odbierz_wszystko" then
		local suma = odbierzWszystko(gracz, s)
		local wszystko = widok(gracz, s) :: any
		wszystko.tekst = suma
		s.brudny = false
		return wszystko
	end
	local d = if type(id) == "string" and #id <= 32 then DEF[id] else nil
	if not d then
		return { ok = false, tekst = "?" }
	end
	local tekst: string? = nil
	if akcja == "sledz" then
		local i = table.find(s.sledzone, d.id)
		if i then
			table.remove(s.sledzone, i)
		elseif CZY_DZIENNY[d.id] then
			-- Karol 16.12 (D-292): „DAILY QUESTY nie powinny być trackowalne” — wystarczy wykonać i odebrać
			tekst = "Daily quests don't need tracking"
		elseif s.odebrane[d.id] then
			tekst = "Already claimed"
		elseif #s.sledzone >= MAKS_SLEDZONYCH then
			tekst = string.format("You can track %d quests", MAKS_SLEDZONYCH)
		else
			table.insert(s.sledzone, d.id)
		end
		s.zmiany = true
	elseif akcja == "odbierz" then
		tekst = odbierzJeden(gracz, s, d)
			or string.format("+%d %s", d.nagroda, if d.waluta == "gems" then "GEMS" else "FISH")
	else
		return { ok = false, tekst = "?" }
	end
	local w = widok(gracz, s) :: any
	w.tekst = tekst
	s.brudny = false
	return w
end

Players.PlayerAdded:Connect(obserwuj)
for _, g in ipairs(Players:GetPlayers()) do
	obserwuj(g)
end
-- bez zapisu przy wyjściu: gdy stan gracza obsłuży PlayerRemoving pierwszy, profil jest już zdjęty i zapis
-- założyłby pusty profil-widmo; stan idzie do profilu co ZAPIS_CO s, a odebranie nagrody od razu
Players.PlayerRemoving:Connect(function(g)
	stany[g] = nil
end)

-- wygrane walki z serwerów potworów krain (Sygnaly/WynikWalki strzela przy każdej przyjętej walce)
local podlaczone: { [Instance]: boolean } = {}
local function podlaczWalki()
	for _, nazwa in ipairs(KONTENERY_WALK) do
		local k = workspace:FindFirstChild(nazwa)
		local sy = k and k:FindFirstChild("Sygnaly")
		local e = sy and sy:FindFirstChild("WynikWalki")
		if e and e:IsA("BindableEvent") and not podlaczone[e] then
			podlaczone[e] = true
			e.Destroying:Connect(function()
				podlaczone[e] = nil
			end)
			local kraina = KRAINA_KONTENERA[nazwa]
			e.Event:Connect(function(gracz: any, info: any)
				if typeof(gracz) == "Instance" and gracz:IsA("Player") and type(info) == "table" and info.wynik == "wygrana" then
					dodaj(gracz, "walki", 1)
					-- D-280: wygrane w krainie i ze Strażnikiem
					if kraina then
						dodaj(gracz, "walki_" .. kraina, 1)
					end
					if info.straznik == true then
						dodaj(gracz, "straznicy", 1)
					end
				end
			end)
		end
	end
end

-- po zmianie postępu klient dostaje nowy stan (najwyżej raz na WYSYLKA_CO s), zmiany idą do profilu (co ZAPIS_CO s),
-- a kontenery krain (przebudowa w Studio) podpinamy na nowo
task.spawn(function()
	local licznikPetli = 0
	while true do
		task.wait(WYSYLKA_CO)
		licznikPetli += 1
		if licznikPetli % 5 == 1 then
			podlaczWalki()
		end
		for gracz, s in pairs(stany) do
			stan(gracz) -- zmiana dnia
			if s.brudny then
				s.brudny = false
				Z:FireClient(gracz, "stan", widok(gracz, s))
			end
			if s.zmiany and s.wczytane and os.clock() - s.zapisano >= ZAPIS_CO then
				task.spawn(zapisz, gracz, s)
			end
		end
	end
end)
