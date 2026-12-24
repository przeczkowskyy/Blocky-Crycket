-- Składa pojedynek z trzech folderów: Wspolne + Ataki/<strzał> + Obrony/<obrona> (umowa: Crycket11/KONTRAKT.md).
-- Każda para to świeży klon, więc moduły nie pamiętają poprzedniego wyniku, a nazwa „…Gol” albo „…Obrona” ustala wynik (Czas.luau).
local Pojedynek = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek")
local S = {}

function S.jest(rodzaj, id) -- rodzaj: "Ataki" albo "Obrony"
	local f = Pojedynek[rodzaj]:FindFirstChild(id)
	return f ~= nil and f:FindFirstChild(if rodzaj == "Ataki" then "Strzal" else "Obrona") ~= nil
end
function S.dane(rodzaj, id) -- siatki kotka w stroju danego skilla
	return require(Pojedynek[rodzaj][id][if rodzaj == "Ataki" then "DaneKota" else "DaneBramkarza"])
end
function S.moc(id) return require(Pojedynek.Ataki[id].StylAtaku).moc end -- siła strzału, ta sama co na planszy
function S.zloz(atak, obrona, gol)
	local m = Pojedynek.Wspolne:Clone()
	m.Name = string.format("Para_%s_%s_%s", atak, obrona, if gol then "Gol" else "Obrona")
	for _, f in { Pojedynek.Ataki[atak], Pojedynek.Obrony[obrona] } do
		for _, x in f:GetChildren() do
			local stary = m:FindFirstChild(x.Name)
			if stary then stary:Destroy() end
			x:Clone().Parent = m
		end
	end
	return m
end
-- Buduje skill (trwa kilka sekund, oddaje klatki). Zwraca { modul, stan, klon }.
function S.zbuduj(atak, obrona, gol)
	local m = S.zloz(atak, obrona, gol)
	for _, pocz in { "Czas", "Klocki", "Napisy", "Dane", "Siatki" } do -- duże pliki wczytują się po jednym na klatkę
		for _, x in m:GetChildren() do
			if x.Name:sub(1, #pocz) == pocz then
				require(x)
				task.wait()
			end
		end
	end
	local modul = require(m)
	local stan = modul.nowy(nil)
	return { modul = modul, stan = stan, klon = m, atak = atak, obrona = obrona, gol = gol }
end
function S.zwolnij(para) -- po kawałku, żeby gra nie stanęła
	local dom = para.stan.dom
	-- samo dom:Destroy() oddaje pamięć siatek dopiero przy sprzątaniu; Destroy() na siatce oddaje ją od razu
	for i, x in dom:GetDescendants() do
		if x:IsA("MeshPart") then
			local siatka = x.MeshContent.Object
			if siatka then siatka:Destroy() end
		end
		if x:IsA("BasePart") then x:Destroy() end
		if i % 40 == 0 then task.wait() end
	end
	para.stan:usun()
	para.klon:Destroy()
end
return S
