--!nonstrict
--[[
	StrojeKota — przedmioty zakładane na KOTA gracza (ReplicatedStorage.Shared.StrojeKota). PROPOZYCJA, modele przykładowe.

	Paweł 29.11: „żeby [sety] były widoczne na tych kotkach… zrobić te modele przykładowo” oraz „używajmy tylko tych
	nowych [przedmiotów], które Karol generował” — wzorem są NOWE ikony zestawów (swiat/postacie/ikony_zestawow.json,
	assets/processed/ZestawyIkony/), nie stary katalog na ciało ludzika. Na start dwa zestawy wyjątkowe:
	Ucznia (Mag) i Tropiciela (Zwiadowca), po pięć części: nakrycie głowy, klata, rękawice, pas, buty.

	Każdy przedmiot to lista prostych brył przypiętych (WeldConstraint) do kości kota — tych samych nazw co w modelach
	ReplicatedStorage.KotyRasSwiat.Race_<Id> (Head, UpperTorso, LowerTorso, RightUpperArm, …), więc bryły chodzą
	z klipami kota. Pozycje w układzie kości w pozie spoczynkowej: +X = prawa strona kota, +Y = góra, −Z = przód.
	Bryła z kością „P:<Nazwa>” powstaje dwa razy — na Right<Nazwa> i lustrzanie na Left<Nazwa>.

	API:
		S.zaloz(model, id, skala?) -> { BasePart }     -- przypina przedmiot do kota, zwraca nowe bryły
		S.zalozListe(model, "id,id,…", skala?) -> { BasePart }  -- znane id z listy (nieznane pomija)
		S.zdejmij(model)                                -- usuwa wszystkie przypięte przedmioty
		S.znane(napis) -> string                        -- z listy „id,id” zostawia znane id (do porównań)
		S.przedmioty[id] = { nazwa, slot, klasa, zestaw, czesci }, S.zestawy[nazwa] = { id, … }
	Kto zakłada: src/client/KotRasySwiatClient (atrybuty gracza StrojProba_<klasa> — jak broń u kowala — oraz
	StrojKotaProba do przymiarki w Studio) i podgląd tools/studio/koty_zestawy_podglad.py.
]]

local S = {}

local K = {
	granat = "2E3F86", granat_c = "1F2B5E", srebro = "B8C4DA", krem = "F1E3BC", krem_c = "DCCB9C", gwiazda = "EEF2FF",
	biel = "F5F7FB", mankiet = "9FB0D0", braz = "8A4F2A", zloto = "E0A93C",
	zielen = "4C9A3C", zielen_c = "2F6E2B", lisc = "7CC84E", lisc_c = "5FAE3C", skora = "8C5A34", skora_c = "5E3A1F",
	szyszka = "A9713C", kosc = "EFE6CF", czerwien = "D8483A", mosiadz = "B8862D",
}

-- bryła: { kość, kształt, rozmiar, pozycja, kolor, obrót (stopnie X, Y, Z)? }
-- kształty: "blok", "kula" (elipsoida), "walec" (rozmiar = { średnica, wysokość }, oś = lokalne Y), "klin"
local function c(kosc, ksztalt, rozmiar, poz, kolor, obrot)
	return { kosc = kosc, ksztalt = ksztalt, rozmiar = rozmiar, poz = poz, kolor = K[kolor] or kolor, obrot = obrot }
end

-- Wymiary kota (zmierzone 29.11 na Race_Human, układ kości): głowa x ±0,85, y −0,65…+0,85, z ±0,75; uszy stoją na
-- głowie (środek kości ucha = 1,06 nad środkiem głowy, ucho sięga do 1,53); tułów ±0,75 × ±0,46 × ±0,58; ramię ±0,29;
-- dłoń ±0,21, y −0,25…+0,09; stopa z −0,59…+0,27. Bryły stroju są o 0,04–0,08 większe od ciała.
-- Nakrycia głowy (Paweł 29.11: „żeby dobrze leżały na modelu”): głowa każdej rasy to ten sam blok 1,7 × 1,5 × 1,5,
-- ale rasy mają na niej różne rzeczy — włosy elfów, kok orka, irokez goblina, długie albo szerokie uszy. Dlatego:
--   uszy = { kolor, srodek }  — osłony uszu robią się SAME z prawdziwych uszu tej rasy (kopie brył ucha, o 16% większe,
--                               w kolorze nakrycia), więc pasują do każdej rasy; prawdziwe uszy chowają się pod nimi (D-156);
--   ukrywa = { wzorce nazw }  — bryły głowy, które nakrycie zasłania (włosy pod kapturem); rogi i aureola zostają.
S.przedmioty = {
	------------------------------------------------------------ zestaw Ucznia (Mag)
	uczen_kapelusz = { nazwa = "Apprentice Hat", slot = "Helmet", klasa = "mag", zestaw = "uczen",
		uszy = { kolor = "granat", srodek = "granat_c" },
		ukrywa = { "^Wlosy kopula", "^Wlosy czapa", "^Kucyk", "^Kok", "^Sznurek", "^Irokez" },
		czesci = {
			-- rondo na wysokości czoła, opaska i denko obejmujące czubek głowy — kapelusz jest NA głowie, nie w niej
			c("Head", "walec", { 3.1, 0.12 }, { 0, 0.64, 0 }, "granat"),
			c("Head", "blok", { 1.9, 0.14, 1.7 }, { 0, 0.74, 0 }, "srebro"),
			c("Head", "blok", { 1.84, 0.36, 1.64 }, { 0, 0.95, 0 }, "granat"),
			c("Head", "walec", { 1.5, 0.4 }, { 0, 1.31, 0.03 }, "granat"),
			c("Head", "walec", { 1.16, 0.4 }, { 0, 1.67, 0.08 }, "granat", { 8, 0, 0 }),
			c("Head", "walec", { 0.84, 0.4 }, { 0.03, 2.01, 0.18 }, "granat", { 20, 0, -6 }),
			c("Head", "walec", { 0.54, 0.36 }, { 0.09, 2.29, 0.35 }, "granat", { 42, 0, -12 }),
			c("Head", "walec", { 0.32, 0.32 }, { 0.17, 2.44, 0.58 }, "granat", { 78, 0, -16 }),
			c("Head", "kula", { 0.28, 0.28, 0.28 }, { 0.22, 2.37, 0.8 }, "srebro"),
			c("Head", "blok", { 0.26, 0.26, 0.05 }, { -0.42, 0.97, -0.83 }, "gwiazda", { 0, 0, 45 }),
			c("Head", "blok", { 0.18, 0.18, 0.05 }, { 0.46, 0.99, -0.83 }, "gwiazda", { 0, 0, 45 }),
			c("Head", "blok", { 0.22, 0.22, 0.05 }, { 0.08, 1.33, -0.74 }, "gwiazda", { 0, 0, 45 }),
			c("Head", "blok", { 0.16, 0.16, 0.05 }, { -0.14, 1.68, -0.5 }, "gwiazda", { 0, 0, 45 }),
			c("Head", "blok", { 0.2, 0.05, 0.2 }, { 0.6, 0.71, -1.15 }, "gwiazda", { 0, 45, 0 }),
			c("Head", "blok", { 0.16, 0.05, 0.16 }, { -0.85, 0.71, -0.95 }, "gwiazda", { 0, 45, 0 }),
		} },
	uczen_szata = { nazwa = "Apprentice Robe", slot = "Chest", klasa = "mag", zestaw = "uczen", czesci = {
		c("UpperTorso", "blok", { 1.6, 0.98, 1.26 }, { 0, 0, 0 }, "granat"),
		c("UpperTorso", "blok", { 1.72, 0.16, 1.38 }, { 0, 0.44, 0 }, "srebro"),
		c("UpperTorso", "blok", { 0.18, 0.78, 0.05 }, { 0, -0.07, -0.64 }, "srebro"),
		c("UpperTorso", "blok", { 0.26, 0.26, 0.06 }, { 0, 0.22, -0.66 }, "gwiazda", { 0, 0, 45 }),
		c("UpperTorso", "blok", { 0.13, 0.13, 0.05 }, { -0.46, 0.44, -0.7 }, "gwiazda", { 0, 0, 45 }),
		c("UpperTorso", "blok", { 0.13, 0.13, 0.05 }, { 0.46, 0.44, -0.7 }, "gwiazda", { 0, 0, 45 }),
		c("LowerTorso", "blok", { 1.64, 0.62, 1.3 }, { 0, -0.33, 0.02 }, "granat"),
		c("LowerTorso", "blok", { 1.7, 0.1, 1.36 }, { 0, -0.63, 0.02 }, "srebro"),
		c("LowerTorso", "blok", { 0.18, 0.62, 0.05 }, { 0, -0.33, -0.64 }, "srebro"),
		c("P:UpperArm", "blok", { 0.68, 0.5, 0.68 }, { 0, 0, 0 }, "granat"),
		c("P:LowerArm", "blok", { 0.72, 0.32, 0.72 }, { 0.01, 0.02, 0 }, "granat"),
		c("P:LowerArm", "blok", { 0.78, 0.1, 0.78 }, { 0.01, -0.17, 0 }, "srebro"),
	} },
	uczen_rekawiczki = { nazwa = "Apprentice Gloves", slot = "Gloves", klasa = "mag", zestaw = "uczen", czesci = {
		c("P:Hand", "blok", { 0.52, 0.4, 0.52 }, { 0, -0.09, 0 }, "biel"),
		c("P:Hand", "blok", { 0.58, 0.12, 0.58 }, { 0, 0.1, 0 }, "mankiet"),
		c("P:Hand", "blok", { 0.05, 0.14, 0.14 }, { 0.3, 0.1, 0 }, "gwiazda", { 45, 0, 0 }),
	} },
	uczen_szarfa = { nazwa = "Spellbook Sash", slot = "Belt", klasa = "mag", zestaw = "uczen", czesci = {
		c("UpperTorso", "blok", { 1.68, 0.2, 1.34 }, { 0, -0.38, 0 }, "krem"),
		c("UpperTorso", "blok", { 0.3, 0.28, 0.12 }, { 0.32, -0.38, -0.7 }, "krem_c"),
		c("LowerTorso", "blok", { 0.18, 0.52, 0.06 }, { 0.24, -0.16, -0.69 }, "krem", { 0, 0, -8 }),
		c("LowerTorso", "blok", { 0.15, 0.42, 0.06 }, { 0.43, -0.12, -0.7 }, "krem_c", { 0, 0, 10 }),
		c("LowerTorso", "blok", { 0.4, 0.48, 0.14 }, { -0.44, -0.22, -0.72 }, "braz"),
		c("LowerTorso", "blok", { 0.34, 0.42, 0.1 }, { -0.42, -0.22, -0.69 }, "krem"),
		c("LowerTorso", "blok", { 0.18, 0.18, 0.04 }, { -0.44, -0.22, -0.8 }, "zloto", { 0, 0, 45 }),
		c("LowerTorso", "blok", { 0.08, 0.56, 0.2 }, { -0.66, 0.12, -0.7 }, "krem", { 0, 20, 18 }),
	} },
	uczen_trzewiki = { nazwa = "Star Buckle Shoes", slot = "Boots", klasa = "mag", zestaw = "uczen", czesci = {
		c("P:Foot", "blok", { 0.6, 0.28, 0.96 }, { 0, 0.03, -0.16 }, "granat"),
		c("P:Foot", "blok", { 0.32, 0.2, 0.3 }, { 0, 0.13, -0.7 }, "granat", { 35, 0, 0 }),
		c("P:Foot", "kula", { 0.2, 0.2, 0.2 }, { 0, 0.3, -0.83 }, "srebro"),
		c("P:Foot", "blok", { 0.63, 0.1, 0.26 }, { 0, 0.17, -0.02 }, "braz"),
		c("P:Foot", "blok", { 0.22, 0.05, 0.2 }, { 0, 0.23, -0.02 }, "zloto"),
		c("P:LowerLeg", "blok", { 0.54, 0.3, 0.54 }, { 0, 0, 0 }, "granat"),
		c("P:LowerLeg", "blok", { 0.05, 0.14, 0.14 }, { 0.29, 0, 0 }, "gwiazda", { 45, 0, 0 }),
	} },
	------------------------------------------------------------ zestaw Tropiciela (Zwiadowca)
	tropiciel_kaptur = { nazwa = "Tracker Hood", slot = "Helmet", klasa = "zwiadowca", zestaw = "tropiciel",
		uszy = { kolor = "zielen", srodek = "zielen_c" },
		ukrywa = { "^Wlosy", "^Kucyk", "^Kok", "^Sznurek", "^Irokez" },
		czesci = {
			-- skorupa: góra, tył, boki — cała głowa w kapturze
			c("Head", "blok", { 2.04, 0.2, 1.86 }, { 0, 0.98, 0.04 }, "zielen"),
			c("Head", "blok", { 2.04, 1.78, 0.2 }, { 0, 0.19, 0.88 }, "zielen"),
			c("P:Head", "blok", { 0.16, 1.78, 1.76 }, { 0.94, 0.19, 0 }, "zielen"),
			-- rama wokół pyszczka: daszek nad czołem i dwa „policzki”, od środka ciemna lamówka
			c("Head", "blok", { 2.04, 0.36, 0.2 }, { 0, 0.9, -0.9 }, "zielen"),
			c("Head", "blok", { 1.64, 0.07, 0.18 }, { 0, 0.7, -0.89 }, "zielen_c"),
			c("P:Head", "blok", { 0.2, 1.42, 0.2 }, { 0.92, 0.01, -0.9 }, "zielen"),
			c("P:Head", "blok", { 0.05, 1.36, 0.18 }, { 0.8, 0.01, -0.89 }, "zielen_c"),
			-- szpic kaptura z tyłu
			c("Head", "klin", { 1.1, 0.5, 1.0 }, { 0, 1.33, 0.44 }, "zielen"),
			c("Head", "blok", { 0.5, 0.3, 0.36 }, { 0, 1.42, 1.04 }, "zielen", { -30, 0, 0 }),
			-- pelerynka na ramionach ze złotą zapinką — domyka ramę od dołu
			c("UpperTorso", "blok", { 1.9, 0.26, 1.7 }, { 0, 0.38, -0.05 }, "zielen_c"),
			c("UpperTorso", "blok", { 0.22, 0.22, 0.08 }, { 0, 0.38, -0.93 }, "zloto", { 0, 0, 45 }),
			-- pióro za prawym uchem
			c("Head", "blok", { 0.1, 0.95, 0.32 }, { 1.08, 0.85, 0.1 }, "lisc", { -18, 0, -20 }),
			c("Head", "blok", { 0.05, 1.0, 0.07 }, { 1.14, 0.85, 0.1 }, "kosc", { -18, 0, -20 }),
		} },
	tropiciel_kaftan = { nazwa = "Tracker Jerkin", slot = "Chest", klasa = "zwiadowca", zestaw = "tropiciel", czesci = {
		c("UpperTorso", "blok", { 1.58, 0.96, 1.24 }, { 0, 0, 0 }, "skora"),
		c("UpperTorso", "blok", { 0.07, 0.58, 0.04 }, { 0, 0.02, -0.63 }, "skora_c"),
		c("UpperTorso", "blok", { 0.36, 0.05, 0.05 }, { 0, 0.2, -0.635 }, "krem", { 0, 0, 22 }),
		c("UpperTorso", "blok", { 0.36, 0.05, 0.05 }, { 0, 0.04, -0.635 }, "krem", { 0, 0, -22 }),
		c("UpperTorso", "blok", { 0.36, 0.05, 0.05 }, { 0, -0.12, -0.635 }, "krem", { 0, 0, 22 }),
		c("UpperTorso", "blok", { 0.18, 0.22, 0.1 }, { 0, 0.36, -0.67 }, "szyszka"),
		c("LowerTorso", "blok", { 1.62, 0.34, 1.28 }, { 0, -0.17, 0.02 }, "skora"),
		c("LowerTorso", "blok", { 1.66, 0.06, 1.32 }, { 0, -0.35, 0.02 }, "skora_c"),
		c("P:UpperArm", "blok", { 0.72, 0.1, 0.62 }, { 0.06, 0.3, 0 }, "lisc", { 0, 0, -18 }),
		c("P:UpperArm", "blok", { 0.52, 0.08, 0.44 }, { 0.2, 0.4, 0.04 }, "lisc_c", { 0, 0, -34 }),
	} },
	tropiciel_karwasze = { nazwa = "Tracker Bracers", slot = "Gloves", klasa = "zwiadowca", zestaw = "tropiciel", czesci = {
		c("P:Hand", "blok", { 0.52, 0.4, 0.52 }, { 0, -0.09, 0 }, "skora"),
		c("P:LowerArm", "blok", { 0.58, 0.38, 0.58 }, { 0.01, 0, 0 }, "skora_c"),
		c("P:LowerArm", "blok", { 0.05, 0.22, 0.22 }, { 0.31, 0, 0 }, "lisc", { 45, 0, 0 }),
	} },
	tropiciel_pas = { nazwa = "Spyglass Belt", slot = "Belt", klasa = "zwiadowca", zestaw = "tropiciel", czesci = {
		c("UpperTorso", "blok", { 1.66, 0.2, 1.32 }, { 0, -0.36, 0 }, "skora_c"),
		c("UpperTorso", "blok", { 0.34, 0.3, 0.06 }, { 0, -0.36, -0.68 }, "zloto"),
		c("UpperTorso", "blok", { 0.17, 0.13, 0.07 }, { 0, -0.36, -0.685 }, "skora_c"),
		c("LowerTorso", "walec", { 0.34, 0.07 }, { -0.44, -0.2, -0.68 }, "zloto", { 90, 0, 0 }),
		c("LowerTorso", "walec", { 0.25, 0.08 }, { -0.44, -0.2, -0.69 }, "biel", { 90, 0, 0 }),
		c("LowerTorso", "blok", { 0.04, 0.17, 0.04 }, { -0.44, -0.2, -0.74 }, "czerwien", { 0, 0, 30 }),
		c("LowerTorso", "walec", { 0.17, 0.42 }, { 0.44, -0.22, -0.7 }, "mosiadz"),
		c("LowerTorso", "walec", { 0.22, 0.08 }, { 0.44, -0.41, -0.7 }, "zloto"),
		c("LowerTorso", "blok", { 0.38, 0.32, 0.2 }, { 0.5, -0.16, 0.74 }, "skora"),
		c("LowerTorso", "blok", { 0.4, 0.12, 0.22 }, { 0.5, -0.04, 0.74 }, "skora_c"),
	} },
	tropiciel_buty = { nazwa = "Tracker Boots", slot = "Boots", klasa = "zwiadowca", zestaw = "tropiciel", czesci = {
		c("P:Foot", "blok", { 0.6, 0.28, 0.96 }, { 0, 0.03, -0.16 }, "skora"),
		c("P:Foot", "blok", { 0.63, 0.06, 0.99 }, { 0, -0.1, -0.16 }, "skora_c"),
		c("P:LowerLeg", "blok", { 0.56, 0.34, 0.56 }, { 0, 0, 0 }, "skora"),
		c("P:LowerLeg", "blok", { 0.64, 0.12, 0.64 }, { 0, 0.14, 0 }, "zielen_c"),
		c("P:LowerLeg", "blok", { 0.05, 0.2, 0.18 }, { 0.33, 0.12, 0.05 }, "lisc", { 30, 0, 0 }),
	} },
}

S.zestawy = {
	uczen = { "uczen_kapelusz", "uczen_szata", "uczen_rekawiczki", "uczen_szarfa", "uczen_trzewiki" },
	tropiciel = { "tropiciel_kaptur", "tropiciel_kaftan", "tropiciel_karwasze", "tropiciel_pas", "tropiciel_buty" },
}

local FOLDER = "StrojKota"

local function bryla(spec, lewa: boolean, skala: number, kosc: BasePart): BasePart
	local p: BasePart
	if spec.ksztalt == "klin" then
		p = Instance.new("WedgePart")
	else
		p = Instance.new("Part")
	end
	local r, poz, o = spec.rozmiar, spec.poz, spec.obrot or { 0, 0, 0 }
	local znak = if lewa then -1 else 1
	local obrot = CFrame.Angles(math.rad(o[1]), math.rad(o[2] * znak), math.rad(o[3] * znak))
	if spec.ksztalt == "walec" then
		(p :: Part).Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(r[2], r[1], r[1]) * skala
		obrot = obrot * CFrame.Angles(0, 0, math.pi / 2) -- oś walca Robloxa (X) na lokalne Y
	elseif spec.ksztalt == "kula" then
		p.Size = Vector3.new(r[1], r[2], r[3]) * skala
		local m = Instance.new("SpecialMesh")
		m.MeshType = Enum.MeshType.Sphere
		m.Parent = p
	else
		p.Size = Vector3.new(r[1], r[2], r[3]) * skala
	end
	p.Color = Color3.fromHex(spec.kolor)
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = false, false, false, false, true
	p.CFrame = kosc.CFrame * CFrame.new(poz[1] * znak * skala, poz[2] * skala, poz[3] * skala) * obrot
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1 = kosc, p
	w.Parent = p
	return p
end

-- widoczne bryły ciała przypięte do kości (bez brył stroju)
local function przypiete(model: Model, kosc: BasePart): { BasePart }
	local w = {}
	local stroj = model:FindFirstChild(FOLDER)
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("WeldConstraint") or d:IsA("Weld") then
			local inny: any = (d.Part0 == kosc and d.Part1) or (d.Part1 == kosc and d.Part0) or nil
			if inny and inny:IsA("BasePart") and inny.Transparency < 0.9 and not (stroj and inny:IsDescendantOf(stroj)) then
				table.insert(w, inny)
			end
		end
	end
	return w
end

local SKALA_OSLONY = 1.16

-- osłony uszu w kształcie uszu rasy: kopie brył ucha powiększone wokół środka ucha, w kolorze nakrycia głowy
local function oslonyUszu(model: Model, uszy, rodzic: Instance, nowe: { BasePart })
	for _, nazwa in ipairs({ "RightEar", "LeftEar" }) do
		local kosc = model:FindFirstChild(nazwa, true)
		if kosc and kosc:IsA("BasePart") then
			local czesci = przypiete(model, kosc)
			local lo, hi = Vector3.one * math.huge, Vector3.one * -math.huge
			for _, p in ipairs(czesci) do
				local rel, pol = kosc.CFrame:ToObjectSpace(p.CFrame), p.Size / 2
				for _, sx in ipairs({ -1, 1 }) do
					for _, sy in ipairs({ -1, 1 }) do
						for _, sz in ipairs({ -1, 1 }) do
							local r = rel:PointToWorldSpace(Vector3.new(pol.X * sx, pol.Y * sy, pol.Z * sz))
							lo, hi = lo:Min(r), hi:Max(r)
						end
					end
				end
			end
			local srodek = (lo + hi) / 2
			for i, p in ipairs(czesci) do
				if not string.find(p.Name, "kepka") then
					local k = p:Clone()
					for _, dz in ipairs(k:GetChildren()) do
						if not dz:IsA("DataModelMesh") then
							dz:Destroy()
						end
					end
					local rel = kosc.CFrame:ToObjectSpace(p.CFrame)
					k.Name = string.format("oslona_%s_%02d", nazwa, i)
					k.Size = p.Size * SKALA_OSLONY
					k.CFrame = kosc.CFrame * (CFrame.new(srodek + (rel.Position - srodek) * SKALA_OSLONY) * rel.Rotation)
					k.Color = Color3.fromHex(K[if string.find(p.Name, "srodek") then uszy.srodek else uszy.kolor])
					k.Material = Enum.Material.SmoothPlastic
					k.Transparency = 0
					k.Anchored, k.CanCollide, k.CanQuery, k.CanTouch, k.Massless = false, false, false, false, true
					local w = Instance.new("WeldConstraint")
					w.Part0, w.Part1 = kosc, k
					w.Parent = k
					k.Parent = rodzic
					table.insert(nowe, k)
				end
			end
			for _, p in ipairs(czesci) do
				p.Transparency = 1 -- prawdziwe ucho siedzi pod osłoną
			end
		end
	end
end

local function schowaj(model: Model, wzorce: { string })
	local glowa = model:FindFirstChild("Head", true)
	if not (glowa and glowa:IsA("BasePart")) then
		return
	end
	for _, p in ipairs(przypiete(model, glowa)) do
		for _, wzor in ipairs(wzorce) do
			if string.find(p.Name, wzor) then
				p.Transparency = 1
				break
			end
		end
	end
end

function S.zaloz(model: Model, id: string, skala: number?): { BasePart }
	local def = S.przedmioty[id]
	local nowe = {}
	if not def then
		return nowe
	end
	local f = model:FindFirstChild(FOLDER)
	if not f then
		f = Instance.new("Folder")
		f.Name = FOLDER
		f.Parent = model
	end
	local stary = f:FindFirstChild(id)
	if stary then
		stary:Destroy()
	end
	local m = Instance.new("Model")
	m.Name = id
	m:SetAttribute("Slot", def.slot)
	for i, spec in ipairs(def.czesci) do
		local nazwy = if string.sub(spec.kosc, 1, 2) == "P:"
			then { { "Right" .. string.sub(spec.kosc, 3), false }, { "Left" .. string.sub(spec.kosc, 3), true } }
			else { { spec.kosc, false } }
		-- „P:Head” = ta sama bryła po obu stronach jednej kości (np. boki kaptura)
		if spec.kosc == "P:Head" then
			nazwy = { { "Head", false }, { "Head", true } }
		end
		for _, para in ipairs(nazwy) do
			local kosc = model:FindFirstChild(para[1], true)
			if kosc and kosc:IsA("BasePart") then
				local p = bryla(spec, para[2], skala or 1, kosc)
				p.Name = string.format("%s_%02d%s", id, i, if para[2] then "L" else "")
				p.Parent = m
				table.insert(nowe, p)
			end
		end
	end
	if def.uszy then
		oslonyUszu(model, def.uszy, m, nowe)
	end
	if def.ukrywa then
		schowaj(model, def.ukrywa)
	end
	m.Parent = f
	return nowe
end

function S.znane(napis: any): string
	if type(napis) ~= "string" then
		return ""
	end
	local w = {}
	for id in string.gmatch(napis, "[^,%s]+") do
		if S.przedmioty[id] then
			table.insert(w, id)
		elseif S.zestawy[id] then
			for _, cz in ipairs(S.zestawy[id]) do
				table.insert(w, cz)
			end
		end
	end
	return table.concat(w, ",")
end

function S.zalozListe(model: Model, napis: any, skala: number?): { BasePart }
	local nowe = {}
	for id in string.gmatch(S.znane(napis), "[^,]+") do
		for _, p in ipairs(S.zaloz(model, id, skala)) do
			table.insert(nowe, p)
		end
	end
	return nowe
end

function S.zdejmij(model: Model)
	local f = model:FindFirstChild(FOLDER)
	if f then
		f:Destroy()
	end
end

return S
