--!strict
--[[
	ZasobyGracza — które modele trzeba wczytać TEMU graczowi i kiedy (Karol 25.12.2026, wielki przegląd przed premierą).

	Dlaczego: do 25.12 ekran ładowania kazał telefonowi pobrać całe ReplicatedStorage (ponad 2400 różnych siatek i
	tekstur, z tego 999 samych zbroi wszystkich klas i krain). Trwało to nawet 38 s na komputerze, zapychało łącze, gdy
	gracz już grał, a na telefonie wypychało z pamięci grafiki, które właśnie widać. Teraz:
	  1. przed wejściem — tylko pierwszy widok (ReplicatedFirst.LoadingClient): sala wyboru albo własny kot i HUD;
	  2. w tle — rzeczy własnej klasy z krainy, w której gracz jest (src/client/DoczytywanieZasobow);
	  3. reszta — wtedy, gdy się pokaże (Roblox dociąga ją sam).

	Moduł tylko czyta: zwraca listy obiektów, niczego nie wczytuje i nie zmienia. brakMiejsca() mówi, czy telefon ma już
	za mało pamięci na wczytywanie na zapas (używają: DoczytywanieZasobow i PreloadUI).
]]

local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local Stats = game:GetService("Stats")

local PAMIEC_TELEFONU_MB = 1300 -- od tylu MB zajętych przez grę telefon nie wczytuje niczego na zapas

local M = {}

-- true = nie wczytuj na zapas: lepiej pokazać coś chwilę później, niż żeby telefon wyrzucił grę z pamięci. Komputer nie ma
-- limitu. Atrybut PamiecMaksMB na tym module ustawia inny limit na każdym urządzeniu (próby i strojenie).
function M.brakMiejsca(): boolean
	local limit: any = script:GetAttribute("PamiecMaksMB")
	if type(limit) ~= "number" then
		if not UIS.TouchEnabled or UIS.KeyboardEnabled then
			return false
		end
		limit = PAMIEC_TELEFONU_MB
	end
	local ok, mb = pcall(function()
		return Stats:GetTotalMemoryUsageMb()
	end)
	return ok and type(mb) == "number" and mb > limit
end

-- klasy obiektów, które mają coś do pobrania (zwykłe klocki nie mają)
local Z_TRESCIA: { [string]: boolean } = {
	MeshPart = true, SpecialMesh = true, Decal = true, Texture = true, SurfaceAppearance = true,
	ImageLabel = true, ImageButton = true, Sound = true, Animation = true, MaterialVariant = true,
	Shirt = true, Pants = true, ShirtGraphic = true,
}
local KLASY: { [string]: string } = { Warrior = "wojownik", Scout = "zwiadowca", Mage = "mag" } -- nazwy w danych kuźni

M.KRAINY = { "las", "bagno", "dzungla", "pustynia", "gory" }

-- obiekty z treścią z podanych korzeni (razem z samymi korzeniami), bez powtórek
function M.zTrescia(korzenie: { Instance }): { Instance }
	local wynik: { Instance } = {}
	local byly: { [Instance]: boolean } = {}
	local function wez(o: Instance)
		if Z_TRESCIA[o.ClassName] and not byly[o] then
			byly[o] = true
			table.insert(wynik, o)
		end
	end
	for _, k in ipairs(korzenie) do
		wez(k)
		for _, o in ipairs(k:GetDescendants()) do
			wez(o)
		end
	end
	return wynik
end

local function modul(sciezka: { string }): any
	local w: Instance? = workspace
	for _, n in ipairs(sciezka) do
		w = w and w:FindFirstChild(n)
	end
	if not (w and w:IsA("ModuleScript")) then
		return nil
	end
	local ok, d = pcall(require, w)
	return if ok and type(d) == "table" then d else nil
end

-- przedmioty klasy z krainy (pule kuźni): wzory z ZbrojeKota i BronieKlas
function M.przedmioty(klasa: string?, kraina: string): { Instance }
	local wynik: { Instance } = {}
	local d = modul({ "Kuznia", "Moduly", "DaneKuzni" })
	local pula = d and type(d.pule) == "table" and d.pule[KLASY[klasa or ""] or ""] or nil
	if type(pula) ~= "table" then
		return wynik
	end
	local zbroje, bronie = RS:FindFirstChild("ZbrojeKota"), RS:FindFirstChild("BronieKlas")
	local byly: { [string]: boolean } = {}
	for _, krainy in pairs(pula) do
		local lista = type(krainy) == "table" and krainy[kraina] or nil
		for _, id in ipairs(if type(lista) == "table" then lista else {}) do
			if type(id) == "string" and not byly[id] then
				byly[id] = true
				local wzor = (zbroje and zbroje:FindFirstChild(id)) or (bronie and bronie:FindFirstChild(id))
				if wzor then
					table.insert(wynik, wzor)
				end
			end
		end
	end
	return wynik
end

-- zwierzaki z jajka krainy: siatki z PetySiatki
function M.pety(kraina: string): { Instance }
	local wynik: { Instance } = {}
	local d = modul({ "PetyProba", "Moduly", "DanePetow" })
	local siatki = RS:FindFirstChild("PetySiatki")
	if not (d and siatki and type(d.jajka) == "table") then
		return wynik
	end
	for _, jajko in ipairs(d.jajka) do
		if jajko.kraina == kraina and type(jajko.pula) == "table" then
			for _, id in ipairs(jajko.pula) do
				local s = siatki:FindFirstChild(id)
				if s then
					table.insert(wynik, s)
				end
			end
		end
	end
	return wynik
end

-- kot rasy do chodzenia po świecie
function M.kot(rasa: string?): { Instance }
	local koty = RS:FindFirstChild("KotyRasSwiat")
	local k = koty and type(rasa) == "string" and koty:FindFirstChild("Race_" .. rasa) or nil
	return if k then { k } else {}
end

return M
