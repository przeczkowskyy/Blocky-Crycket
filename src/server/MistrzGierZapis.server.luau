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
]]
local Players = game:GetService("Players")

local PAKIET = "mistrz"
local POL = 37 -- = POL w src/server/MistrzGier.server.luau
local PLANSZ_MAKS = 10000
local BEZ_STANU_S = 15 -- s: tyle czekamy na kontener StanGracza (potem gra bez zapisu pionka)
local BEZ_ZAPISU_S = 2 -- s bez atrybutu StanGraczaWczytany = stan gracza bez zapisu (próba w Studio)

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
	local ok, w = pcall(function()
		return (f :: BindableFunction):Invoke("zapisz", gracz, PAKIET, { pole = pole, plansza = plansza })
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
	local f = sygnalDanych()
	if f then
		local ok, d = pcall(function()
			return (f :: BindableFunction):Invoke("czytaj", gracz, PAKIET)
		end)
		if ok and type(d) == "table" then
			local pole = calkowita(d.pole, 1, POL)
			local plansza = calkowita(d.plansza, 1, PLANSZ_MAKS)
			if pole and plansza then
				-- kolejność jak w MistrzGier (najpierw plansza, potem pole)
				gracz:SetAttribute("MistrzPlansza", plansza)
				gracz:SetAttribute("MistrzPole", pole)
			end
		end
	end
	gotowi[gracz] = true
	gracz:GetAttributeChangedSignal("MistrzPole"):Connect(function()
		zapisz(gracz)
	end)
	gracz:GetAttributeChangedSignal("MistrzPlansza"):Connect(function()
		zapisz(gracz)
	end)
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
