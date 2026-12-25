--!strict
--[[
	MistrzGierZapis (serwer; agent Karola 17.12.2026) — pozycja pionka u Mistrza Gier między sesjami.

	MistrzGier.server.luau (Paweł) trzyma pozycję w atrybutach gracza MistrzPole (1..POL) i MistrzPlansza (≥ 1)
	i wpisuje 1, gdy atrybut jest pusty; do 17.12 po ponownym wejściu pionek wracał na start („zapis profilu dojdzie
	razem z pakietem Karola”). Ten skrypt:
	  - po wczytaniu profilu (atrybut StanGraczaWczytany == true; jak w Questy.server.luau) czyta pakiet „mistrz”
	    ze stanu gracza (Workspace/StanGracza/Sygnaly/DanePakietu) i przywraca oba atrybuty — zapis wygrywa
	    z wartością startową, którą MistrzGier mógł już wpisać;
	  - każdą zmianę MistrzPole / MistrzPlansza zapisuje w pakiecie (profil w pamięci; do DataStore idzie
	    ze zwykłym zapisem stanu gracza).
	Pakiet zamiast nowego przedrostka atrybutów zapisu (D.zapis.atrybuty_prefiksy): starszy serwer uznałby profil
	z nieznanym atrybutem za zepsuty (LogikaStanu.czystyProfil → „zle_atrybuty”), a nieznany pakiet przenosi dalej.
	Zły typ albo wartość spoza zakresu w zapisie → pomijamy (pionek na starcie), zapisu nie psujemy.
	Pliku Pawła nie zmienia; POL musi być równe POL w MistrzGier.server.luau.

	Paweł 24.12.2026 („koledze zresetował się z 4 planszy na 1”): dwa bezpieczniki. (1) Gdy odczyt pakietu się nie uda,
	ponawiamy go i do skutku nic nie zapisujemy — dawniej nieudany odczyt wyglądał jak „nowy gracz” i pionek ze startu
	mógł nadpisać zapis. (2) Plansza w zapisie nigdy nie maleje: gra nie ma ruchu wstecz, więc niższa liczba to błąd —
	zostawiamy zapis, przywracamy atrybuty i piszemy ostrzeżenie. Pilnujemy samej planszy, nie pola: przy przejściu na
	nową planszę MistrzGier zmienia najpierw planszę, potem pole (na 1).

	Karol 25.12.2026 (poprawki przed premierą): pakiet niesie też licznik rzutów (LICZNIKI: następny darmowy rzut, ile
	płatnych, kiedy ostatni płatny; czas = os.time()), żeby wyjście i wejście nie dawało nowego darmowego rzutu. Zapis
	sprzed zmiany nie ma tych pól → licznik 0, czyli darmowy rzut od razu. Po przywróceniu gracz dostaje atrybut
	MistrzGotowy = true; do tej chwili MistrzGier nie przyjmuje rzutów.
]]
local Players = game:GetService("Players")

local PAKIET = "mistrz"
local POL = 37 -- = POL w src/server/MistrzGier.server.luau
local PLANSZ_MAKS = 10000
local BEZ_STANU_S = 15 -- s: tyle czekamy na kontener StanGracza (potem gra bez zapisu pionka)
local BEZ_ZAPISU_S = 2 -- s bez atrybutu StanGraczaWczytany = stan gracza bez zapisu (próba w Studio)
local CZAS_MAKS = 1e11 -- zakres czasu i licznika w zapisie (reszta = zepsuta wartość, pomijamy)
-- pole pakietu → atrybut gracza (MistrzGier.server.luau)
local LICZNIKI = { darmowy = "MistrzDarmowy", platnych = "MistrzPlatnych", platny_czas = "MistrzPlatnyCzas" }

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

local function calkowita(v: any, od: number, do_: number): number?
	if type(v) ~= "number" or v ~= v then
		return nil
	end
	local n = math.floor(v)
	if n < od or n > do_ then
		return nil
	end
	return n
end

local gotowi: { [Player]: boolean } = {}

-- odczyt pakietu: ok = false → nie wiadomo, co jest w zapisie (nie wolno nadpisywać); ok = true i nil → zapisu nie ma
local function odczytaj(gracz: Player): (boolean, number?, number?, { [string]: number }?)
	local f = sygnalDanych()
	if not f or gracz:GetAttribute("StanGraczaWczytany") == false then
		return false, nil, nil, nil
	end
	local ok, d = pcall(function()
		return (f :: BindableFunction):Invoke("czytaj", gracz, PAKIET)
	end)
	if not ok then
		warn("[MistrzGierZapis] odczyt pionka: " .. tostring(d))
		return false, nil, nil, nil
	end
	if type(d) ~= "table" then
		return true, nil, nil, nil
	end
	local liczniki: { [string]: number } = {}
	for pole in LICZNIKI do
		local v = calkowita(d[pole], 0, CZAS_MAKS)
		if v then
			liczniki[pole] = v
		end
	end
	return true, calkowita(d.plansza, 1, PLANSZ_MAKS), calkowita(d.pole, 1, POL), liczniki
end

-- kolejność jak w MistrzGier (najpierw plansza, potem pole)
local function przywroc(gracz: Player, plansza: number, pole: number)
	gracz:SetAttribute("MistrzPlansza", plansza)
	gracz:SetAttribute("MistrzPole", pole)
end

local function zapisz(gracz: Player)
	if not gotowi[gracz] then
		return
	end
	local pole = calkowita(gracz:GetAttribute("MistrzPole"), 1, POL)
	local plansza = calkowita(gracz:GetAttribute("MistrzPlansza"), 1, PLANSZ_MAKS)
	local f = sygnalDanych()
	if not f or not pole or not plansza then
		return
	end
	local znane, zPlansza, zPole = odczytaj(gracz)
	if not znane then
		return
	end
	if zPlansza and zPlansza > plansza then
		warn(string.format("[MistrzGierZapis] plansza %d niższa niż w zapisie (%d) — zostaje zapis", plansza, zPlansza))
		przywroc(gracz, zPlansza, zPole or 1)
		return
	end
	local dane: { [string]: number } = { pole = pole, plansza = plansza }
	for nazwa, atrybut in LICZNIKI do
		dane[nazwa] = calkowita(gracz:GetAttribute(atrybut), 0, CZAS_MAKS) or 0
	end
	local ok, w = pcall(function()
		return (f :: BindableFunction):Invoke("zapisz", gracz, PAKIET, dane)
	end)
	if not ok or type(w) ~= "table" or w.ok ~= true then
		warn("[MistrzGierZapis] zapis pionka: " .. tostring(if ok and type(w) == "table" then w.powod else w))
	end
end

local function obsluz(gracz: Player)
	local t0 = os.clock()
	local bezAtrybutuOd: number? = nil
	while gracz.Parent do
		local k = stanGracza()
		if not k then
			if os.clock() - t0 > BEZ_STANU_S then
				return -- gra bez stanu gracza: pionek tylko w pamięci sesji (jak dawniej)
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
	local znane, plansza, pole, liczniki = odczytaj(gracz)
	while not znane do
		task.wait(1)
		if not gracz.Parent then
			return
		end
		znane, plansza, pole, liczniki = odczytaj(gracz)
	end
	for nazwa, atrybut in LICZNIKI do
		local v = liczniki and liczniki[nazwa]
		if v then
			gracz:SetAttribute(atrybut, v)
		end
	end
	if plansza and pole then
		przywroc(gracz, plansza, pole)
	end
	gotowi[gracz] = true
	gracz:SetAttribute("MistrzGotowy", true)
	for _, atrybut in { "MistrzDarmowy", "MistrzPlatnych", "MistrzPlatnyCzas", "MistrzPole", "MistrzPlansza" } do
		gracz:GetAttributeChangedSignal(atrybut):Connect(function()
			zapisz(gracz)
		end)
	end
	zapisz(gracz) -- pionek ruszony przed wczytaniem (albo pierwszy start) też trafia do pakietu
end

Players.PlayerAdded:Connect(function(gracz)
	task.spawn(obsluz, gracz)
end)
for _, gracz in Players:GetPlayers() do
	task.spawn(obsluz, gracz)
end
Players.PlayerRemoving:Connect(function(gracz)
	gotowi[gracz] = nil
end)
