--!nonstrict
--[[
	ScenaJajkaPremium — wyklucie jednego jajka STARCANDY EGG ze sklepu (D-332; Paweł 24.12.2026 zgodził się wgrać model).
	Jajko kupuje się w oknie, nie na mapie, więc scenka stoi na własnej cukierkowej wyspie wysoko nad graczem: nic nie wchodzi
	przed kamerę i nic nie jest ruszane na mapie. Przebieg (kliknięcia, pęknięcia, BOOM, odsłona, popis, karta) gra WyklucieCandy
	— ta sama scenka, co przy jajkach krain. Wszystko lokalnie, u kupującego, i znika po scence.

		S.przygotuj()  wczytuje modele jajka i petów z wyprzedzeniem (raz; woła WynikiJajkaPremiumClient przy otwarciu sklepu)
		S.graj(wynik, N, WC, szanse, ile?) → true, gdy scenka zagrała (false: brak wzoru jajka — wołający pokazuje samą kartę)
			wynik  = wynik serwera { pet, nazwa, rzadkosc, rzadkoscNazwa, kolor, nowy, kopie } albo lista do trzech takich
			         wyników (Karol 26.12.2026: paczki 5 i 10 jajek); ile = liczba jajek w paczce, do napisu „x10 HATCH!”
			N      = narzędzia scenki z JajkoKoroweClient, WC = moduł WyklucieCandy
			szanse = { [pet] = { szansa = 0..1, skill = napis premii, dokladnie = true } }
	Cofnięcie: usunąć ReplicatedStorage/JajkoPremiumWzor albo haczyk WyklucieJajkaPremium w JajkoKoroweClient.
]]
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")

local S = {}

local WYSOKO = 520 -- tyle studów nad graczem stoi wyspa
local GRUNT = -0.84 -- wierzch wyspy względem spodu jajka [m pliku], jak grunt przy podestach krain (WyklucieCandy.gruntPrzed)
local CZEKAJ_NA_MODEL = 3 -- najdłużej tyle zasłona czeka na tekstury (zwykle są gotowe od otwarcia sklepu)
local MGLA_S = 0.25 -- przejście mapa ↔ wyspa: krótka jasna zasłona

local hex = Color3.fromHex
local BARWY = { "FF7FC4", "FFD257", "7EDBFF", "9BE86B", "B78CFF" }

local function czesc(rodzic: Instance, nazwa: string, rozmiar: Vector3, cf: CFrame, kolor: string, ksztalt: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Shape = ksztalt or Enum.PartType.Block
	p.Size, p.CFrame, p.Color = rozmiar, cf, hex(kolor)
	p.Material = Enum.Material.SmoothPlastic
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = rodzic
	return p
end

-- wyspa: krążek z lukrem i posypką, dwupiętrowy tort pod jajkiem, chmurki dookoła
-- ile > 1: szersza wyspa i tort pod każdym jajkiem (boki co ODSTEP_JAJEK, jak ODSTEP w WyklucieCandy)
local ODSTEP_JAJEK = 4.6
local function wyspa(m: Model, korzen: BasePart, s: number, ile: number)
	local f = Instance.new("Folder")
	f.Name = "Wyspa"
	f.Archivable = false -- WyklucieCandy kopiuje model jajka dla sąsiadów; wyspa ma zostać jedna
	local szerzej = if ile > 1 then 3.4 else 0
	local torty = if ile > 1 then { 0, -ODSTEP_JAJEK, ODSTEP_JAJEK } else { 0 }
	local baza = korzen.CFrame
	-- krążek o promieniu r, od wysokości y0 do y1 [m pliku]
	local function krazek(nazwa: string, r: number, y0: number, y1: number, kolor: string, x: number?): Part
		return czesc(f, nazwa, Vector3.new((y1 - y0) * s, 2 * r * s, 2 * r * s),
			baza * CFrame.new((x or 0) * s, (y0 + y1) / 2 * s, 0) * CFrame.Angles(0, 0, math.pi / 2), kolor, Enum.PartType.Cylinder)
	end
	local cien = krazek("Lukier", 6.2 + szerzej, GRUNT - 0.3, GRUNT, "FFEFF8")
	cien.CastShadow = false
	krazek("Rant", 6.45 + szerzej, GRUNT - 0.75, GRUNT - 0.22, "FF8FCB")
	krazek("Zloto", 6.5 + szerzej, GRUNT - 0.9, GRUNT - 0.7, "FFCB47")
	krazek("Spod", 5.6 + szerzej, GRUNT - 1.9, GRUNT - 0.85, "9A6BE8")
	krazek("Spod", 4.2 + szerzej, GRUNT - 2.8, GRUNT - 1.8, "7F52D6")
	for _, x in torty do
		krazek("Pietro", 2.3, GRUNT - 0.05, GRUNT + 0.42, "B78CFF", x)
		krazek("PietroZloto", 2.36, GRUNT + 0.24, GRUNT + 0.33, "FFCB47", x) -- pasek pod krawędzią; wierzch pięter zostaje jasny
		krazek("Pietro", 1.7, GRUNT + 0.38, 0.06, "FF9CD2", x)
		krazek("PietroZloto", 1.76, -0.14, -0.05, "FFCB47", x)
	end
	if ile > 1 then
		krazek("Spod", 4.6, GRUNT - 5.6, GRUNT - 2.7, "6A41C4") -- sąsiednie jajka czekają schowane w grubszym spodzie
	end
	local los = Random.new(332)
	for i = 1, 26 do -- posypka: poza miejscem, gdzie ląduje pet (przód), i poza tortem
		local a = i / 26 * math.pi * 2 + los:NextNumber(-0.1, 0.1)
		local r = los:NextNumber(3.0, 5.8 + szerzej)
		local x, z = math.sin(a) * r, math.cos(a) * r
		local wolne = not (math.abs(x) < (if ile > 1 then ODSTEP_JAJEK + 1.9 else 1.9) and z < 0)
		for _, tx in torty do
			wolne = wolne and math.sqrt((x - tx) ^ 2 + z ^ 2) > 2.6
		end
		if wolne then
			czesc(f, "Posypka", Vector3.new(0.42, 0.13, 0.13) * s, baza * CFrame.new(x * s, (GRUNT + 0.04) * s, z * s)
				* CFrame.Angles(0, los:NextNumber(0, math.pi), 0), BARWY[i % #BARWY + 1], Enum.PartType.Cylinder).CastShadow = false
		end
	end
	for i = 1, 9 do -- chmurki: po trzy kule, za wyspą i po bokach
		local a = math.rad(-120 + 240 * (i - 1) / 8)
		local r = 8.2 + szerzej + los:NextNumber(0, 1.6)
		local sr = baza * CFrame.new(math.sin(a) * r * s, (GRUNT - 1.2 + los:NextNumber(-0.5, 0.5)) * s, math.cos(a) * r * s)
		for k = -1, 1 do
			local d = (if k == 0 then 3.2 else 2.3) * los:NextNumber(0.9, 1.15) * s
			local c = czesc(f, "Chmurka", Vector3.one * d, sr * CFrame.new(k * 1.5 * s * math.cos(a), if k == 0 then 0.35 * s else 0, -k * 1.5 * s * math.sin(a)),
				"FFFFFF", Enum.PartType.Ball)
			c.CastShadow = false
		end
	end
	f.Parent = m
end

-- bez tego jajko stało pierwsze sekundy białe, bez tekstury (próba w Play 24.12). Samo pobranie nie wystarcza: materiał
-- skorupy (SurfaceAppearance) silnik składa dopiero dla części stojącej w świecie, więc od pierwszego otwarcia sklepu
-- jedna kopia jajka stoi wysoko w chmurach, za plecami kamery scenki
local gotowe = false
local laduje = false
function S.przygotuj()
	if gotowe or laduje then
		return
	end
	laduje = true
	local lista = { RS:FindFirstChild("JajkoPremiumWzor"), RS:FindFirstChild("PetySiatki") }
	pcall(function()
		ContentProvider:PreloadAsync(lista)
	end)
	local hrp = Players.LocalPlayer.Character and Players.LocalPlayer.Character:FindFirstChild("HumanoidRootPart")
	if lista[1] and hrp and hrp:IsA("BasePart") then
		local kopia = lista[1]:Clone()
		kopia.Name = "JajkoPremiumWczytane"
		kopia:PivotTo(CFrame.new(hrp.Position + Vector3.new(0, WYSOKO, -150)))
		kopia.Parent = workspace
	end
	gotowe, laduje = true, false
end

function S.graj(wynik: any, N: any, WC: any, szanse: any, ile: number?): boolean
	local wyniki: { any } = if wynik.pet then { wynik } else wynik
	if #wyniki == 0 then
		return false
	end
	local gracz = Players.LocalPlayer
	local pg = gracz:FindFirstChildOfClass("PlayerGui")
	local hrp = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart")
	local wzor = RS:FindFirstChild("JajkoPremiumWzor")
	if not (pg and wzor and wzor:IsA("Model") and hrp and hrp:IsA("BasePart")) then
		return false
	end
	local m = wzor:Clone()
	m.Name = "JajkoPremiumScena"
	m:PivotTo(CFrame.new(hrp.Position + Vector3.new(0, WYSOKO, 0)))
	local j = WC.nowe(m)
	if not j then
		m:Destroy()
		return false
	end
	wyspa(m, j.korzen, j.skala, #wyniki)

	local zaslona = Instance.new("ScreenGui")
	zaslona.Name = "ZaslonaJajkaPremium"
	zaslona.IgnoreGuiInset = true
	zaslona.ScreenInsets = Enum.ScreenInsets.None
	zaslona.ResetOnSpawn = false
	zaslona.DisplayOrder = 60
	local tlo = Instance.new("Frame")
	tlo.Size = UDim2.fromScale(1, 1)
	tlo.BorderSizePixel = 0
	tlo.BackgroundColor3 = hex("DDF1FF")
	tlo.BackgroundTransparency = 1
	tlo.Parent = zaslona
	zaslona.Parent = pg
	local function zaslon(cel: number): Tween
		local t = TS:Create(tlo, TweenInfo.new(MGLA_S, Enum.EasingStyle.Quad), { BackgroundTransparency = cel })
		t:Play()
		return t
	end

	local n = table.clone(N)
	if #wyniki > 1 then
		n.tytulWielu = "x" .. tostring(ile or #wyniki) .. " HATCH!"
	end
	n.kinoStart = function(c: any): any
		zaslon(0).Completed:Wait()
		m.Parent = workspace
		task.spawn(S.przygotuj)
		local t0 = os.clock()
		while not gotowe and os.clock() - t0 < CZEKAJ_NA_MODEL do
			task.wait()
		end
		local k = N.kinoStart(c)
		zaslona.Enabled = true -- kino gasi wszystkie okna gracza, tę zasłonę też
		local cam = workspace.CurrentCamera
		if k and cam then -- kamera od razu przy wyspie, bez przelotu z mapy
			local cel = j.korzen.Position + Vector3.new(0, 2.2 * j.skala, 0)
			cam.CFrame = CFrame.lookAt(cel + (j.korzen.CFrame.LookVector * 13 + Vector3.new(0, 3, 0)) * j.skala, cel)
		end
		zaslon(1)
		return k
	end
	n.kinoKoniec = function(k: any)
		for _, c in m:GetChildren() do -- scenka zwraca jajko do stanu sprzed kliknięć (na mapie ma stać dalej), tu ma zniknąć
			if c:IsA("MeshPart") then
				c.Transparency = 1
			end
		end
		zaslon(0).Completed:Wait()
		local cam = workspace.CurrentCamera
		if cam then
			cam.CFrame, cam.FieldOfView = k.cf, k.fov
		end
		m.Parent = nil
		zaslon(1)
		N.kinoKoniec(k)
	end
	n.sygnal = function() end -- sygnały petów (wstrzymanie karty i peta przy graczu) należą do jajek z mapy
	n.szansa = function(_jajko: any, pet: string): any
		return szanse[pet]
	end
	n.cel = function(): Vector3?
		-- pet odlatuje w górę, w bok kadru (gracz stoi pół tysiąca studów niżej, a prosto przed siebie pet wpadał w kamerę)
		return j.korzen.Position + (-j.korzen.CFrame.RightVector * 12 + Vector3.new(0, 7, 0)) * j.skala
	end
	local ok, blad = pcall(WC.graj, j, wyniki, n, true)
	if not ok then
		warn("[ScenaJajkaPremium] " .. tostring(blad))
	end
	m:Destroy()
	zaslona:Destroy()
	return true -- także po błędzie w środku: WyklucieCandy sprząta po sobie, a zakup jest już w magazynie
end

return S
