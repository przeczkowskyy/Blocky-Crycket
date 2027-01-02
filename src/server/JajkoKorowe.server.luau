--!strict
--[[
	JajkoKorowe — stanowisko nowego jajka (Paweł 24.11: „zbuduj to jajko i oskryptuj animację jak najbliżej referencji,
	ze słupem światła”; baza u Pawła — jak trening AFK — do pokazania Karolowi, potem jego decyzja). Działa tylko
	w Studio, jak pakiety Karola, od których zależy.

	Model: Workspace/JajkoKorowePodglad/"Jajko korowe" (swiat/postacie/jajko_korowe.py, Blender, kontener budowany
	przez tools/studio/jajko_korowe_studio.py). Serwer: dokłada podpowiedź E „Jajko korowe” i wyłącza na tym modelu
	pokaz animacji z kontenera (atrybut Zajety) — klipy gra klient (src/client/OknoJajkaClient.client.luau).
	Zakup i losowanie robi serwer petów Karola (Workspace/PetyProba) — tutaj tylko wołamy jego haczyk
	Sygnaly/SterowanieSerwera("kup", gracz, "jajko_lesne") (te same szanse, cena i zapis peta w StanGracza, bez zmian
	w jego plikach); przy kilku jajkach naraz zwalniamy jego blokadę wyklucia ("zwolnij") między zakupami.
	Docelowo E inkubatora Karola może otwierać to okno zamiast kupować od razu — do ustalenia z Karolem.

	Paweł 24.11 (wieczorem): bez osobnego okna — przy jajku wisi podpowiedź z szansami (obrazek panelu petów), E kupuje
	od razu, wyklucie gra jajko w świecie (src/client/JajkoKoroweClient.client.luau).

	26.11 (Paweł: „niech zrobi agent Karola, wzorując się na animacji jaja lasu”): to samo stanowisko dla jajek Bagna
	i Dżungli (swiat/jajka_biomow) — modele z atrybutem JajkoId (jajko_bagienne, jajko_dzungli) w
	Workspace/JajkaBiomowPodglad, podpowiedź E na ich punkcie „Punkt <nazwa modelu>”, zakup tym samym haczykiem z id
	jajka z atrybutu. Bez modelu jajka biomu nic się nie dzieje (stanowisko po prostu nie powstaje).

	Zdalne: ReplicatedStorage.JajkoKorowe (RemoteFunction) — "info", idJajka? (bez id — leśne) → { ok, cena,
	        szanse = { { pet, nazwa, rzadkosc, rzadkoscNazwa, kolor, szansa, skill, krotko, rybki } }, ile (ile jajek
	        otwiera jeden zakup); skill / krotko / rybki = premia i dochód w zagrodzie jak w oknie petów (2.01.2027),
	        premie = { szczescie = %, gniazdo = { za, co }?, blizniak = % } }
	        ReplicatedStorage.JajkoKoroweZdarzenia (RemoteEvent, serwer → klienci) — "wyklucie", userId kupującego, wynik
	        { pet, nazwa, rzadkosc, rzadkoscNazwa, kolor, nowy, kopie, jajko, nr, ile } (do wszystkich: jajko w świecie pęka
	        u każdego; jajko = id jajka, które pęka); "odmowa", tekst, idJajka (tylko do kupującego).

	22.12.2026 (agent Karola — Karol: użyteczniejsze otwieranie jajek): szanse na karcie to PRAWDZIWE szanse następnego
	jajka gracza (haczyk "szanse" serwera petów: LUCKY EGGS i LUCKY NEST z drzewka), a TWIN YOLK dokłada do zakupu
	darmowego drugiego peta — najwyżej jednego na zakup i tylko, gdy jest miejsce w magazynie (wynik z blizniak = true).

	10.12.2026 (agent Karola, na polecenie Karola): zdjęty strażnik „tylko Studio” — pakiet petów jest w wydaniu od 3.12,
	a bez tego skryptu w opublikowanej grze nie da się kupić jajka.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local OpisPetow = require(script.Parent:WaitForChild("OpisPetow") :: any) :: any

local JAJKO = "jajko_lesne" -- leśne jajo Pawła (jajka biomów: id z atrybutu JajkoId modelu)
local BIOMY = "JajkaBiomowPodglad" -- kontener jajek Bagna i Dżungli (swiat/jajka_biomow)
local ZASIEG = 14
local LIMIT = 0.8

local zdalne = RS:FindFirstChild("JajkoKorowe") :: RemoteFunction?
if not zdalne then
	local f = Instance.new("RemoteFunction")
	f.Name = "JajkoKorowe"
	f.Parent = RS
	zdalne = f
end
local F = zdalne :: RemoteFunction
local Z = RS:FindFirstChild("JajkoKoroweZdarzenia") :: RemoteEvent?
if not Z then
	local e = Instance.new("RemoteEvent")
	e.Name = "JajkoKoroweZdarzenia"
	e.Parent = RS
	Z = e
end
local zdarzenia = Z :: RemoteEvent
-- stanowisko = jajko w świecie: id jajka w danych petów Karola, model, nazwa punktu E i jego wysokość nad modelem
type Stanowisko = { id: string, model: Model, punkt: string, wysokosc: number }
local stanowiska: { [string]: Stanowisko } = {} -- id jajka → stanowisko (leśne i jajka biomów, które stoją w świecie)
local kup: (Player, number, Stanowisko) -> any
local MAKS_WYNIKOW = 3 -- scenka pokazuje najwyżej trzy pety naraz (razem z darmowym z TWIN YOLK)

-- drzewko petów (D-203, D-204): ST_EggMulti = ile dodatkowych jajek otwiera jeden zakup (DOUBLE HATCH)
local function ileNaraz(gracz: Player): number
	local v = gracz:GetAttribute("ST_EggMulti")
	return math.clamp(1 + (if typeof(v) == "number" then math.floor(v) else 0), 1, MAKS_WYNIKOW)
end

local function stanowisko(): Model?
	local k = workspace:FindFirstChild("JajkoKorowePodglad")
	local m = k and k:FindFirstChild("Jajko korowe")
	return if m and m:IsA("Model") then m else nil
end

-- podpowiedź E na modelu i wyłączenie pokazu klipów z kontenera (klipy gra klient)
-- agent Pawła, 14.12 (playtest #8a: napisy przy jajku po polsku, reszta gry po angielsku): teksty widoczne dla gracza
-- po angielsku, nazwy jak na karcie jajka (JajkoKoroweClient: FOREST EGG / SWAMP EGG / JUNGLE EGG)
-- Karol 17.12 (zadanie: Pustynia — podpowiedź E przy jajku Pustyni „Desert Egg”, nazwa z danych petów)
local NAZWY_EN = { jajko_lesne = "Forest Egg", jajko_bagienne = "Swamp Egg", jajko_dzungli = "Jungle Egg", jajko_pustyni = "Desert Egg", jajko_gor = "Peak Egg" } -- Paweł 21.12: + jajko Gór

local function podepnij(st: Stanowisko)
	local m = st.model
	stanowiska[st.id] = st
	m:SetAttribute("Zajety", true)
	-- podpowiedź na osobnym, niewidzialnym punkcie obok modelu (na HumanoidRootPart modelu z animatorem Roblox
	-- jej nie pokazuje — sprawdzone 24.11)
	local k = m.Parent :: Instance
	local punkt = k:FindFirstChild(st.punkt) :: BasePart?
	if not punkt then
		local p = Instance.new("Part")
		p.Name = st.punkt
		p.Anchored, p.CanCollide, p.CanTouch = true, false, false
		p.Transparency = 1
		p.Size = Vector3.new(1, 1, 1)
		p.CFrame = CFrame.new(m:GetPivot().Position + Vector3.new(0, st.wysokosc, 0))
		p.Parent = k
		punkt = p
	end
	if not (punkt :: BasePart):FindFirstChild("PodpowiedzJajka") then
		local pp = Instance.new("ProximityPrompt")
		pp.Name = "PodpowiedzJajka"
		pp.ActionText = "Buy Egg"
		pp.ObjectText = NAZWY_EN[st.id] or "Egg"
		pp.KeyboardKeyCode = Enum.KeyCode.E
		pp.HoldDuration = 0
		pp.MaxActivationDistance = 12
		pp.RequiresLineOfSight = false
		pp.Parent = punkt
	end
	local pp = (punkt :: BasePart):FindFirstChild("PodpowiedzJajka") :: ProximityPrompt
	pp.Triggered:Connect(function(gracz)
		local w = kup(gracz, ileNaraz(gracz), st)
		if not w.ok then
			zdarzenia:FireClient(gracz, "odmowa", w.tekst or "…", st.id)
			return
		end
		for nr, wynik in ipairs(w.wyniki) do
			wynik.nr, wynik.ile = nr, #w.wyniki -- jajka Candy Sky pokazują cały zakup w jednej scence (15.12.2026)
			zdarzenia:FireAllClients("wyklucie", gracz.UserId, wynik)
		end
	end)
end

task.spawn(function()
	local m: Model? = nil
	for _ = 1, 60 do
		m = stanowisko()
		if m then
			break
		end
		task.wait(1)
	end
	if not m then
		warn("[JajkoKorowe] brak modelu Workspace/JajkoKorowePodglad/Jajko korowe")
		return
	end
	podepnij({ id = JAJKO, model = m :: Model, punkt = "PunktJajka", wysokosc = 2 })
end)

-- jajka biomów: modele z atrybutem JajkoId w Workspace/JajkaBiomowPodglad (punkt E „Punkt <nazwa modelu>” stawia
-- swiat/jajka_biomow/studio/jajko_<biom>_ustaw.luau, 3 studa nad jajem); bez modelu — nic
task.spawn(function()
	local k = workspace:WaitForChild(BIOMY, 60)
	if not k then
		return
	end
	local function sprawdz(m: Instance)
		local id = m:GetAttribute("JajkoId")
		local bylo = if type(id) == "string" then stanowiska[id] else nil
		if m:IsA("Model") and type(id) == "string" and id ~= JAJKO and not (bylo and bylo.model.Parent) then
			podepnij({ id = id, model = m, punkt = "Punkt " .. m.Name, wysokosc = 3 })
		end
	end
	for _, m in ipairs(k:GetChildren()) do
		sprawdz(m)
	end
	k.ChildAdded:Connect(function(m)
		task.wait(0.5) -- atrybuty i części dochodzą chwilę po modelu
		sprawdz(m)
	end)
end)

local function pety(): (any, any)
	local k = workspace:FindFirstChild("PetyProba")
	local mod = k and k:FindFirstChild("Moduly")
	local d = mod and mod:FindFirstChild("DanePetow")
	local s = k and k:FindFirstChild("Sygnaly")
	local h = s and s:FindFirstChild("SterowanieSerwera")
	if not (d and d:IsA("ModuleScript")) then
		return nil, nil
	end
	local ok, D = pcall(require, d)
	return if ok then D else nil, if h and h:IsA("BindableFunction") then h else nil
end

local function opisPeta(D: any, id: string): any
	local r = { pet = id, nazwa = id, rzadkosc = "", rzadkoscNazwa = "", kolor = "FFFFFF" }
	for _, p in ipairs(D.pety or {}) do
		if p.id == id then
			r.nazwa, r.rzadkosc = p.nazwa, p.rzadkosc
		end
	end
	for _, rz in ipairs(D.rzadkosci or {}) do
		if rz.id == r.rzadkosc then
			r.kolor, r.rzadkoscNazwa = rz.kolor, rz.nazwa
		end
	end
	return r
end

local function jajko(D: any, id: string): any
	for _, j in ipairs(D.jajka or {}) do
		if j.id == id then
			return j
		end
	end
	return nil
end

local function przyJajku(gracz: Player, st: Stanowisko): boolean
	local m = if st.model.Parent then st.model else nil
	local char = gracz.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not (m and hrp) then
		return false
	end
	local d = hrp.Position - m:GetPivot().Position
	return Vector3.new(d.X, 0, d.Z).Magnitude <= ZASIEG
end

local ostatnie: { [Player]: { [string]: number } } = {} -- ostatnie „info” gracza dla każdego jajka
local zajety: { [Player]: number | boolean } = {}

local MAGAZYN_BAZA = 50 -- jak SkillTreeData.PET_STORAGE_BASE

-- liczba wszystkich kopii petów gracza z serwera petów Karola (haczyk "stan"); nil = nie udało się policzyć
local function liczbaPetow(haczyk: any, gracz: Player): number?
	local ok, w = pcall(function()
		return haczyk:Invoke("stan", gracz)
	end)
	local kopie = if ok and type(w) == "table" and type(w.pety) == "table" then w.pety.kopie else nil
	if type(kopie) ~= "table" then
		return nil
	end
	local razem = 0
	for _, v in pairs(kopie) do
		if type(v) == "number" then
			razem += v
		elseif type(v) == "table" and type(v.kopie) == "number" then
			razem += v.kopie
		else
			return nil
		end
	end
	return razem
end

kup = function(gracz: Player, n: number, st: Stanowisko): any
	if zajety[gracz] then
		return { ok = false, tekst = "The egg is already hatching…" }
	end
	local D, haczyk = pety()
	if not D or not haczyk then
		return { ok = false, tekst = "Eggs are unavailable right now" }
	end
	local j = jajko(D, st.id)
	if not j then
		return { ok = false, tekst = "Egg data unavailable" }
	end
	if not przyJajku(gracz, st) then
		return { ok = false, tekst = "Walk up to the egg" }
	end
	local ile = math.clamp(math.floor(n), 1, MAKS_WYNIKOW)
	local miejsca = math.huge -- wolne miejsca w magazynie
	-- magazyn petów (D-203): baza + ulepszenia Pet Bag z drzewka (ST_PetStorage); liczymy wszystkie kopie gracza
	local razem = liczbaPetow(haczyk, gracz)
	if razem then
		local dodatek = gracz:GetAttribute("ST_PetStorage")
		local limit = MAGAZYN_BAZA + (if typeof(dodatek) == "number" then dodatek else 0)
		if razem >= limit then
			return { ok = false, tekst = string.format("Pet storage full (%d/%d). Upgrade PET BAG in Skills or sell pets", razem, limit) }
		end
		miejsca = limit - razem
		ile = math.min(ile, miejsca)
	end
	zajety[gracz] = true
	local wyniki = {}
	local kupione, blizniak = 0, nil :: any
	local tekst: string? = nil
	for _ = 1, ile do
		local ok, w = pcall(function()
			-- „bez pokazu”: inkubator Karola nie gra swojej animacji, napis „Wykluł się…” czeka na odsłonięcie w scence
			-- blizniak: serwer petów może dołożyć darmowego peta (TWIN YOLK), jeden na zakup i gdy jest na niego miejsce
			return haczyk:Invoke("kup", gracz, st.id, { bezPokazu = true, blizniak = blizniak == nil and ile < MAKS_WYNIKOW
				and ile + 1 <= miejsca })
		end)
		if not ok or type(w) ~= "table" or not w.ok then
			tekst = if ok and type(w) == "table" and type(w.tekst) == "string" then w.tekst else "Could not buy the egg"
			break
		end
		local o = opisPeta(D, w.pet)
		o.nowy, o.kopie = w.nowy == true, w.kopie
		o.jajko = st.id -- które jajko w świecie pęka (JajkoKoroweClient)
		table.insert(wyniki, o)
		kupione += 1
		if type(w.blizniak) == "table" and type(w.blizniak.pet) == "string" then
			blizniak = opisPeta(D, w.blizniak.pet)
			blizniak.nowy, blizniak.kopie = w.blizniak.nowy == true, w.blizniak.kopie
			blizniak.jajko, blizniak.blizniak = st.id, true
		end
		pcall(function()
			haczyk:Invoke("zwolnij", gracz) -- jego blokada wyklucia: animację gramy tutaj
		end)
	end
	if blizniak then
		table.insert(wyniki, blizniak) -- za kupionymi: w scenie stoi ostatni
	end
	if #wyniki == 0 then
		-- nic nie kupione (np. brak Złota): bez blokady — inaczej następne E przez 45 s dostawało „Jajko już pęka…”
		-- (znalezione w próbie 26.11: odmowa „Brakuje ci…”, dopisane Złoto, E → „pęka”)
		zajety[gracz] = nil
		return { ok = false, wyniki = wyniki, tekst = tekst }
	end
	-- questy (src/server/Questy.server.luau): każde kupione jajko liczy się do „Hatch eggs”
	local q = game:GetService("ServerStorage"):FindFirstChild("QuestPostep")
	if kupione > 0 and q and q:IsA("BindableEvent") then
		q:Fire(gracz, "jajka", kupione)
	end
	-- kupujący otwiera jajo klikaniem we własnym tempie: blokadę zdejmuje jego „koniec” (niżej), najpóźniej po 45 s
	local znacznik = os.clock()
	zajety[gracz] = znacznik
	task.delay(45, function()
		if zajety[gracz] == znacznik then
			zajety[gracz] = nil
		end
	end)
	return { ok = #wyniki > 0, wyniki = wyniki, cena = gracz:GetAttribute(j.atrybuty.cena), tekst = tekst }
end

F.OnServerInvoke = function(gracz: Player, akcja: any, idJajka: any)
	-- id jajka od klienta tylko spośród stanowisk, które stoją w świecie (bez id — leśne, jak dotąd)
	local id = if type(idJajka) == "string" and stanowiska[idJajka] then idJajka else JAJKO
	local t = os.clock()
	local o = ostatnie[gracz] or {}
	ostatnie[gracz] = o
	if o[id] and t - o[id] < LIMIT then
		return { ok = false, tekst = "Too fast" }
	end
	o[id] = t
	local D, haczyk = pety()
	if not D then
		return { ok = false, tekst = "Eggs are unavailable right now" }
	end
	local j = jajko(D, id)
	if not j then
		return { ok = false, tekst = "Egg data unavailable" }
	end
	local cena = gracz:GetAttribute(j.atrybuty.cena)
	if akcja == "info" then
		local szanse = {}
		-- Karol 2.01.2027 (zadanie: uwagi graczy): opis peta taki sam jak w oknie petów (premia z PET BOND gracza i Rybki
		-- na sekundę w zagrodzie), zamiast LogikaPetow.opisSkilla z nazwami żywiołów
		local L: any = nil
		local wiez = gracz:GetAttribute("ST_PetBond")
		wiez = if type(wiez) == "number" then wiez else 0
		local k = workspace:FindFirstChild("PetyProba")
		local mod = k and k:FindFirstChild("Moduly")
		local lm = mod and mod:FindFirstChild("LogikaPetow")
		if lm and lm:IsA("ModuleScript") then
			local okL, wynik = pcall(require, lm)
			L = if okL then wynik else nil
		end
		-- Karol 22.12: szanse następnego jajka tego gracza (z LUCKY EGGS i LUCKY NEST); bez haczyka — szanse z danych
		local moje: any = nil
		if haczyk then
			local okM, wM = pcall(function()
				return haczyk:Invoke("szanse", gracz, id)
			end)
			moje = if okM and type(wM) == "table" and type(wM.szanse) == "table" then wM else nil
		end
		for _, s in ipairs(if moje then moje.szanse else j.szanse) do
			local o = opisPeta(D, s.pet)
			o.szansa = s.szansa
			pcall(function()
				local p = L.pet(D, s.pet)
				o.skill, o.krotko = OpisPetow.premia(p, false, wiez), OpisPetow.premia(p, true, wiez)
				o.rybki = L.rybkiTekst(p.rybki_s)
			end)
			table.insert(szanse, o)
		end
		return { ok = true, cena = cena, szanse = szanse, ile = ileNaraz(gracz),
			premie = if moje then { szczescie = moje.szczescie, gniazdo = moje.gniazdo, blizniak = moje.blizniak } else nil }
	end
	return { ok = false, tekst = "?" }
end

zdarzenia.OnServerEvent:Connect(function(gracz, rodzaj)
	if rodzaj == "koniec" then
		zajety[gracz] = nil
	end
end)

Players.PlayerRemoving:Connect(function(g)
	ostatnie[g] = nil
	zajety[g] = nil
end)
