--[[
	SwietaModele — bryły świątecznego wydarzenia (D-335): choinka z prezentami i czapka Mikołaja. Zwykłe części Roblox
	jak postacie i domy miasta (nic nie jest wgrywane), budowane u klienta, bez dotyku i promieni.

		choinka(cf) → model, światełka      cf = punkt na ziemi; światełka = lista części Neon (miga nimi SwietaClient)
		czapka(glowa) → model               przypięta do kości głowy postaci z klocków (RigNpc, RigKowala), przód = −Z
]]
local M = {}
local rad = math.rad
local V = Vector3.new

local ZIELEN = { "2FA152", "3DB862", "278C47" }
local SNIEG, SNIEG_CIEN = "FBFDFF", "DCE9F7"
local CZERWIEN, CZERWIEN_C = "E02D35", "B71F2A"
local ZLOTO, ZLOTO_J = "FFC22E", "FFE27A"
local BOMBKI = { "E8323C", "FFC22E", "2C84E2", "FF7FB2", "9E5CE2" }
local LAMPKI = { "FFE27A", "FF5A5A", "6CC8FF", "8DFF8A" }

local function czesc(rodzic: Instance, klasa: string, nazwa: string, rozmiar: Vector3, cf: CFrame, kolor: string, neon: boolean?): BasePart
	local p = Instance.new(if klasa == "klin" then "WedgePart" else "Part") :: any
	if klasa == "kula" then
		p.Shape = Enum.PartType.Ball
	elseif klasa == "walec" then
		p.Shape = Enum.PartType.Cylinder -- oś walca = X
	end
	p.Name = nazwa
	p.Size = rozmiar
	p.CFrame = cf
	p.Color = Color3.fromHex(kolor)
	p.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
	if klasa == "elipsa" then
		local s = Instance.new("SpecialMesh")
		s.MeshType = Enum.MeshType.Sphere
		s.Parent = p
	end
	p.Parent = rodzic
	return p
end

-- stojący walec: wysokość w pionie
local function slup(rodzic, nazwa, sr: number, wys: number, cf: CFrame, kolor: string): BasePart
	return czesc(rodzic, "walec", nazwa, V(wys, sr, sr), cf * CFrame.Angles(0, 0, rad(90)), kolor)
end

-- ramię gwiazdy: dwa kliny plecami do siebie, czubek w górę, podstawa w (0, 0, 0)
local function ramie(rodzic, cf: CFrame, dl: number, pol: number, gr: number)
	for zn = -1, 1, 2 do
		czesc(rodzic, "klin", "Gwiazda", V(gr, dl, pol), cf * CFrame.new(zn * pol / 2, dl / 2, 0) * CFrame.Angles(0, rad(-90 * zn), 0), if zn < 0 then ZLOTO_J else ZLOTO)
	end
end

local function prezent(rodzic, cf: CFrame, w: Vector3, kolor: string, wstazka: string)
	local c = cf * CFrame.new(0, w.Y / 2, 0)
	czesc(rodzic, "blok", "Prezent", w, c, kolor)
	czesc(rodzic, "blok", "Prezent wieko", V(w.X + 0.18, w.Y * 0.2, w.Z + 0.18), c * CFrame.new(0, w.Y * 0.42, 0), kolor)
	czesc(rodzic, "blok", "Wstazka", V(w.X * 0.2, w.Y * 1.06, w.Z + 0.26), c * CFrame.new(0, 0.03, 0), wstazka)
	czesc(rodzic, "blok", "Wstazka", V(w.X + 0.26, w.Y * 1.06, w.Z * 0.2), c * CFrame.new(0, 0.03, 0), wstazka)
	for zn = -1, 1, 2 do
		czesc(rodzic, "elipsa", "Kokarda", V(w.X * 0.46, w.X * 0.3, w.X * 0.26), c * CFrame.new(zn * w.X * 0.2, w.Y * 0.53 + w.X * 0.13, 0) * CFrame.Angles(0, 0, rad(28 * zn)), wstazka)
	end
	czesc(rodzic, "kula", "Kokarda wezel", V(1, 1, 1) * w.X * 0.2, c * CFrame.new(0, w.Y * 0.53 + w.X * 0.08, 0), wstazka)
end

function M.choinka(cf: CFrame): (Model, { BasePart })
	local m = Instance.new("Model")
	m.Name = "Choinka"
	local los = Random.new(24)

	-- zaspa, donica z czerwoną obwódką i pień
	czesc(m, "elipsa", "Zaspa", V(14, 1.5, 13), cf * CFrame.new(0, 0.05, 0), SNIEG)
	for i, q in { { 5.4, 3.2, 4.4 }, { -5.8, 2.2, 3.8 }, { -3.4, -5, 4.6 }, { 4.6, -4.4, 3.6 } } do
		czesc(m, "elipsa", "Zaspa", V(q[3], 1.1, q[3] * 0.86), cf * CFrame.new(q[1], 0.05, q[2]), if i % 2 == 0 then SNIEG else SNIEG_CIEN)
	end
	slup(m, "Donica", 3.4, 1.9, cf * CFrame.new(0, 1.2, 0), CZERWIEN)
	slup(m, "Donica obrecz", 3.8, 0.45, cf * CFrame.new(0, 2.15, 0), ZLOTO)
	slup(m, "Pien", 1.5, 3, cf * CFrame.new(0, 3, 0), "8A5530")

	-- pięć pięter: gruby środek i wieniec miękkich gałęzi opadających na zewnątrz, na końcach śnieg i bombki
	local PIETRA = { { 3.9, 5.7, 12 }, { 6.7, 4.75, 11 }, { 9.3, 3.8, 9 }, { 11.7, 2.85, 8 }, { 13.8, 1.85, 6 } }
	local nr = 0
	for i, q in PIETRA do
		local y, R, ile = q[1], q[2], q[3]
		local rdzen = czesc(m, "elipsa", "Rdzen", V(R * 1.75, 3.9, R * 1.75), cf * CFrame.new(0, y + 0.85, 0), ZIELEN[3])
		rdzen.CastShadow = true
		local szer = 2 * math.pi * R / ile * 1.12
		for j = 1, ile do
			local a = (j + i * 0.5) / ile * 2 * math.pi
			local k = cf * CFrame.new(0, y, 0) * CFrame.Angles(0, a, 0)
			local gal = k * CFrame.new(0, 0, -R * 0.6) * CFrame.Angles(rad(-24), 0, 0)
			czesc(m, "elipsa", "Galaz", V(szer, 1.5, R * 0.98), gal, ZIELEN[(i + j) % 3 + 1])
			if j % 2 == 0 then
				czesc(m, "elipsa", "Snieg", V(szer * 0.8, 0.62, R * 0.44), gal * CFrame.new(0, 0.55, -R * 0.2) * CFrame.Angles(rad(-8), 0, 0), if j % 4 == 0 then SNIEG_CIEN else SNIEG)
			else
				nr += 1
				local sr = (1.05 - 0.09 * i) * los:NextNumber(0.94, 1.1)
				local b = gal * CFrame.new(0, -0.3, -R * 0.47)
				czesc(m, "kula", "Bombka", V(1, 1, 1) * sr, b, BOMBKI[nr % #BOMBKI + 1])
				slup(m, "Bombka kapsel", sr * 0.34, sr * 0.2, CFrame.new(b.Position + V(0, sr * 0.52, 0)), ZLOTO_J)
			end
		end
	end
	czesc(m, "elipsa", "Czubek", V(1.7, 3.4, 1.7), cf * CFrame.new(0, 15.7, 0), ZIELEN[2])

	-- światełka spiralą od dołu do góry, co kawałek jedno
	local swiatelka = {}
	local ILE = 44
	for i = 1, ILE do
		local u = (i - 0.5) / ILE
		local y = 4 + 10.6 * u
		local a = u * 2 * math.pi * 5.2
		-- promień idzie za obrysem piętra: najszerzej przy dolnym brzegu gałęzi
		local R = 5.75 * (1 - u) + 1.25 * u
		local p = czesc(m, "kula", "Swiatelko", V(0.5, 0.5, 0.5), cf * CFrame.new(math.cos(a) * R, y, math.sin(a) * R), LAMPKI[i % #LAMPKI + 1], true)
		p:SetAttribute("Grupa", i % 3)
		table.insert(swiatelka, p)
	end

	-- gwiazda na czubku: pięć ramion z klinów, przodem do placu
	local g = cf * CFrame.new(0, 17.9, 0)
	for i = 0, 4 do
		ramie(m, g * CFrame.Angles(0, 0, rad(i * 72)) * CFrame.new(0, 0.42, 0), 1.25, 0.56, 0.5)
	end
	czesc(m, "walec", "Gwiazda srodek", V(0.62, 1.2, 1.2), g * CFrame.Angles(0, rad(90), 0), ZLOTO)

	prezent(m, cf * CFrame.new(-4.2, 0.45, -4.6) * CFrame.Angles(0, rad(18), 0), V(2.2, 1.7, 2.2), CZERWIEN, ZLOTO)
	prezent(m, cf * CFrame.new(-1.3, 0.55, -5.4) * CFrame.Angles(0, rad(-12), 0), V(1.6, 1.3, 1.5), "2C84E2", SNIEG)
	prezent(m, cf * CFrame.new(3.6, 0.45, -5) * CFrame.Angles(0, rad(-24), 0), V(1.9, 2.3, 1.9), "9E5CE2", ZLOTO_J)
	prezent(m, cf * CFrame.new(5.4, 0.35, -2.4) * CFrame.Angles(0, rad(30), 0), V(1.5, 1.1, 1.5), "3DB862", CZERWIEN)

	-- jedyna część, w którą można wejść: niewidzialny słup, żeby nikt nie stał w środku choinki
	local mur = slup(m, "Mur", 7.4, 16, cf * CFrame.new(0, 8, 0), SNIEG)
	mur.Transparency = 1
	mur.CanCollide = true
	m.PrimaryPart = mur
	return m, swiatelka
end

--[[ Czapka w układzie kości głowy z klocków (środek głowy, przód −Z): białe futro na skraju, czerwony stożek z pięciu
	krążków opadający na prawy bok i biały pompon. Wielkość z rozmiaru głowy. ]]
function M.czapka(glowa: BasePart): Model
	local m = Instance.new("Model")
	m.Name = "CzapkaMikolaja"
	local w, h, d = glowa.Size.X, glowa.Size.Y, glowa.Size.Z
	local u = w / 1.6
	local o = glowa.CFrame * CFrame.new(0, h / 2, 0)
	local lista = {
		czesc(m, "blok", "Futro", V(w + 0.46 * u, 0.44 * u, d + 0.5 * u), o * CFrame.new(0, 0.04 * u, 0.02 * u), SNIEG),
	}
	-- miękki brzeg: kulki futra na rogach i środkach boków
	for i = 0, 7 do
		local a = i * 45
		local x, z = math.clamp(math.cos(rad(a)) * 1.42, -1, 1), math.clamp(math.sin(rad(a)) * 1.42, -1, 1)
		table.insert(lista, czesc(m, "elipsa", "Futro kulka", V(1.02, 0.66, 1.02) * u, o * CFrame.new(x * (w / 2 + 0.02 * u), 0.05 * u, z * (d / 2 + 0.04 * u)), SNIEG))
	end
	local x = o * CFrame.new(0, 0.36 * u, 0.02 * u)
	for i, q in { { 1.72, 0.44, 0 }, { 1.46, 0.42, -9 }, { 1.16, 0.42, -20 }, { 0.84, 0.44, -34 }, { 0.54, 0.46, -44 } } do
		x *= CFrame.Angles(0, 0, rad(q[3]))
		table.insert(lista, slup(m, "Czapka", q[1] * u, q[2] * u, x * CFrame.new(0, q[2] * u / 2, 0), if i % 2 == 0 then CZERWIEN_C else CZERWIEN))
		x *= CFrame.new(0, q[2] * u * 0.86, 0)
	end
	table.insert(lista, czesc(m, "kula", "Pompon", V(0.62, 0.62, 0.62) * u, x * CFrame.new(0, 0.16 * u, 0), SNIEG))
	for _, p in lista do
		local spoina = Instance.new("Weld")
		spoina.Part0 = glowa
		spoina.Part1 = p
		spoina.C0 = glowa.CFrame:ToObjectSpace(p.CFrame)
		spoina.Parent = p
		p.Massless = true
		p.Anchored = false
	end
	return m
end

return M
