--!nonstrict
--[[
	FilmWstepu — film otwarcia po wyborze postaci (ModuleScript). Wersja 2, Karol 2.01.2027: „Intro musi być bardziej
	kinowe. I nawiązywać do filmu komiksowego, którego mamy na insta. Jednak w tej cutscence nie pokazuj walk i innych
	mechanik, bo to będzie w tutorialu”. Historia z filmu „Zero to Hero”: strona komiksu ożywa (porwanie kotki, król,
	zamek), czwarty kadr otwiera się na żywą scenę 3D, a na końcu kamera siada za plecami kota gracza.

		F.graj(opcje?) → "koniec" | "pominiety" | "blad"   (czeka do końca filmu)
		F.pomin()                                          przerwij (przycisk SKIP, klawisz, próba)
		F.wczytaj()                                        przygotuj obrazy wcześniej (podczas wyboru postaci)
		F.zwolnij()                                        obrazy na zapas znikają (film sam to robi na końcu)
		F.gotowy() → bool, czego brakuje
	opcje: bezPominiecia, tempo (1 = normalnie), stop (próby: zatrzymaj zegar w tej sekundzie; F.ruszaj(t) puszcza dalej),
	       tylko ({ [id ujęcia] = true })

	Ujęcia (F.PLAN): komiks — strona z modułu FilmKomiks; bohater, tron, pulapka — sala czarnoksiężnika (FilmSala);
	wir — spadanie i utrata zbroi; krol — miasteczko, król prosi o pomoc; final — żywy kot gracza i kamera gry.

	Zasady: każda klatka zależy tylko od czasu filmu; nic nie zapisuje i niczego nie wysyła na serwer; aktorzy i scena to
	lokalne kopie w folderze FilmWstepu; światło miejsca zmienia się tylko u tego gracza i wraca. Sprzątanie działa przy
	końcu, pominięciu, błędzie i śmierci postaci. Pasy kinowe, blokada E i dotyku: Kot.kino() z pakietu bramy (poradnik
	czeka, póki wisi „BramaKino”).
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")
local CAS = game:GetService("ContextActionService")
local ContentProvider = game:GetService("ContentProvider")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local A = require(script.Parent:WaitForChild("FilmAktorzy")) :: any
local S = require(script.Parent:WaitForChild("FilmSala")) :: any
local K = require(script.Parent:WaitForChild("FilmKomiks")) :: any

local F = {}
local gracz = Players.LocalPlayer

local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local rgb, V = Color3.fromRGB, Vector3.new
local TUSZ = rgb(20, 12, 18)
local BIEL = Color3.new(1, 1, 1)
local ZLOTO = rgb(255, 214, 60)
local ZIELEN = rgb(110, 255, 120)
local ISKRY = "rbxasset://textures/particles/sparkles_main.dds"
local DYM = "rbxasset://textures/particles/smoke_main.dds"
local UP = Vector3.yAxis

F.SCIEZKA = 0 -- id ścieżki dźwiękowej filmu (lektor, muzyka i efekty w jednym pliku); 0 = bez dźwięku
F.GLOSNOSC = 0.9
F.PLAN = {
	{ id = "komiks", s = K.S },
	{ id = "bohater", s = 2.6, napisy = { { od = 0.3, tekst = "THE KINGDOM'S BEST HERO", kolor = ZLOTO } } },
	{ id = "tron", s = 3.7, napisy = { { od = 1.75, tekst = "THE DARK SORCERER", kolor = ZIELEN } } },
	{ id = "pulapka", s = 3.3, napisy = { { od = 2.3, tekst = "IT DID NOT GO WELL.", kolor = BIEL } } },
	{ id = "wir", s = 2.1 },
	{ id = "krol", s = 5.0, napisy = { { od = 1.0, do_ = 2.6, tekst = "BACK TO LEVEL 1", kolor = ZLOTO },
		{ od = 3.0, tekst = "PLEASE... SAVE MY CAT!", kolor = BIEL } } },
	{ id = "final", s = 4.6, napisy = { { od = 0.35, do_ = 4.2, tekst = "SAVE THE KING'S CAT!", kolor = ZLOTO } } },
}
F.SKIP_OD = 2
-- plac przed Bramą Leśną: kuźnia po lewej, brama z łańcuchami po prawej. Stałe miejsce, bo gracz może stać gdziekolwiek
F.SCENA = { V(1036.86, 0.3, -707.12), V(1052.27, 0.3, -710.42) }
F.PRZED_STARTEM = 9 -- na polu startowym leży ozdobny klocek, więc w finale kot stoi kilka kroków przed nim
F.WYS_SALI = 1400 -- sala wisi wysoko nad miasteczkiem
F.WYS_WIRU = 170

------------------------------------------------------------------ pomocnicze
local function znajdz(od: Instance?, ...: string): any
	local x: Instance? = od
	for _, n in { ... } do
		x = x and x:FindFirstChild(n)
	end
	return x
end
local function odc(t: number, a: number, b: number): number
	return math.clamp((t - a) / (b - a), 0, 1)
end
local function gladko(u: number): number
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function wyhamuj(u: number): number -- szybko, potem łagodnie do końca
	u = 1 - math.clamp(u, 0, 1)
	return 1 - u * u * u
end
local function sprezyna(u: number): number -- przestrzelenie i powrót
	u = math.clamp(u, 0, 1)
	local c = 1.70158
	return 1 + (c + 1) * (u - 1) ^ 3 + c * (u - 1) ^ 2
end
local function nk(t: number, v: number): NumberSequenceKeypoint
	return NumberSequenceKeypoint.new(t, v)
end

-- gładka krzywa przez klucze { t, v1, v2… }: ruch zaczyna się i kończy w biegu, żeby cięcie nie miało „rozpędzania”
local function krzywa(kl: { { number } }, t: number): { number }
	local n = #kl
	if t <= kl[1][1] then
		return kl[1]
	elseif t >= kl[n][1] then
		return kl[n]
	end
	local i = 1
	while t >= kl[i + 1][1] do
		i += 1
	end
	local a, b, p, q = kl[i], kl[i + 1], kl[i - 1], kl[i + 2]
	local h = b[1] - a[1]
	local u = (t - a[1]) / h
	local u2, u3 = u * u, u * u * u
	local w = { t }
	for k = 2, #a do
		local siecz = (b[k] - a[k]) / h
		local ma = if p then (b[k] - p[k]) / (b[1] - p[1]) else siecz
		local mb = if q then (q[k] - a[k]) / (q[1] - a[1]) else siecz
		-- bez przestrzeleń: nachylenie zgodne z odcinkiem i najwyżej trzykrotne
		ma = if ma * siecz <= 0 then 0 else math.sign(siecz) * math.min(math.abs(ma), 3 * math.abs(siecz))
		mb = if mb * siecz <= 0 then 0 else math.sign(siecz) * math.min(math.abs(mb), 3 * math.abs(siecz))
		w[k] = (2 * u3 - 3 * u2 + 1) * a[k] + (u3 - 2 * u2 + u) * h * ma + (3 * u2 - 2 * u3) * b[k] + (u3 - u2) * h * mb
	end
	return w
end

-- tor kamery w układzie R: klucz { t, oko x y z, cel x y z, kąt, przechył }
local function tor(R: CFrame, kl: { { number } }, t: number): (CFrame, number, number)
	local w = krzywa(kl, t)
	local oko, cel = R * V(w[2], w[3], w[4]), R * V(w[5], w[6], w[7])
	return CFrame.lookAt(oko, cel) * CFrame.Angles(0, 0, math.rad(w[9] or 0)), w[8], (cel - oko).Magnitude
end

local function moduly(): any
	local w = {}
	local function wez(nazwa: string, m: Instance?)
		if m and m:IsA("ModuleScript") then
			local ok, x = pcall(require, m)
			if ok then
				w[nazwa] = x
			else
				warn("[FilmWstepu] moduł " .. nazwa .. ": " .. tostring(x))
			end
		end
	end
	for _, c in workspace:GetChildren() do
		local m = c:FindFirstChild("Moduly")
		if m and m:FindFirstChild("KotScenki") and m:FindFirstChild("RigKrola") then
			for _, n in { { "Kot", "KotScenki" }, { "RigNpc", "RigNpc" }, { "RigKrola", "RigKrola" }, { "DaneBramy", "DaneBramy" } } do
				wez(n[1], m:FindFirstChild(n[2]))
			end
			break
		end
	end
	return w
end

local function grunt(p: Vector3, pomin: { Instance }): Vector3
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	par.FilterDescendantsInstances = pomin
	par.RespectCanCollide = true
	local r = workspace:Raycast(p + UP * 6, -UP * 40, par)
	return if r then r.Position else p
end

-- jednorazowy rozprysk cząstek w miejscu świata
local function rozprysk(s: any, poz: Vector3, ile: number, w: { [string]: any })
	local p = A.czesc(s.folder, "Rozprysk", w.plyta or V(0.2, 0.2, 0.2), BIEL)
	p.Transparency = 1
	p.CFrame = CFrame.new(poz)
	w.plyta = nil
	w.Rate = 0
	w.LightInfluence = w.LightInfluence or 0
	S.emiter(p, w):Emit(s.m.Kot.ileCzastek(ile))
	task.delay(4, function()
		p:Destroy()
	end)
end
local function kurz(s: any, poz: Vector3, ile: number, rozm: number, pred: number, kolor: Color3?)
	rozprysk(s, poz, ile, { plyta = V(1.6, 0.2, 1.6), Texture = DYM, Lifetime = NumberRange.new(0.5, 1.1), Speed = NumberRange.new(pred * 0.4, pred), SpreadAngle = Vector2.new(88, 88),
		Size = NumberSequence.new({ nk(0, rozm * 0.5), nk(0.3, rozm), nk(1, rozm * 1.5) }), Transparency = NumberSequence.new({ nk(0, 0.25), nk(0.5, 0.55), nk(1, 1) }),
		Color = ColorSequence.new(kolor or rgb(236, 224, 204)), Drag = 4.5, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60), LightInfluence = 0.8, LightEmission = 0.1 })
end
local function iskry(s: any, poz: Vector3, ile: number, rozm: number, pred: number, k1: Color3, k2: Color3?)
	rozprysk(s, poz, ile, { Texture = ISKRY, Lifetime = NumberRange.new(0.4, 0.9), Speed = NumberRange.new(pred * 0.35, pred), SpreadAngle = Vector2.new(180, 180),
		Size = NumberSequence.new({ nk(0, rozm), nk(1, 0) }), Color = ColorSequence.new(k1, k2 or k1), LightEmission = 1, Drag = 3 })
end

-- obrazek z atlasu twarzy, zawsze przodem do kamery
local function plakietka(s: any, pole: string, rozmiar: number): any
	local p = A.czesc(s.folder, "Plakietka", V(0.05, 0.05, 0.05), BIEL)
	p.Transparency = 1
	local g = Instance.new("BillboardGui")
	g.Size, g.LightInfluence, g.Brightness = UDim2.fromScale(rozmiar, rozmiar), 0, 1.6
	g.Adornee = p
	g.Parent = p
	local i = Instance.new("ImageLabel")
	i.BackgroundTransparency, i.AnchorPoint, i.Position, i.Size = 1, Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	local w = A.POLA[pole]
	i.Image, i.ImageRectOffset, i.ImageRectSize = A.TWARZE, Vector2.new(w[1], w[2]), Vector2.new(w[3], w[4])
	i.Parent = g
	return { p = p, g = g, i = i }
end

------------------------------------------------------------------ pozy wspólne
local STOI = {
	UpperTorso = { 2, 0, 0 }, Head = { 3, 0, 0 }, LeftUpperLeg = { 0, 0, -8 }, RightUpperLeg = { 0, 0, 8 }, LeftFoot = { 0, 0, 8 }, RightFoot = { 0, 0, -8 },
	LeftUpperArm = { -10, 0, -30 }, LeftLowerArm = { 26, 0, 0 }, RightUpperArm = { 14, 0, 34 }, RightLowerArm = { 18, 0, 0 },
}
local MIECZ_DOL = V(0.66, 0.60, -0.34) -- ostrze po skosie w górę, na prawo od bohatera (jak w komiksie)

local function oddech(p: any, t: number): any
	local o = math.sin(t * 2.6)
	return A.dodaj(p, { UpperTorso = { o * 1.1, 0, 0 }, Head = { -o * 0.9, 0, 0 }, Tail = { 0, math.sin(t * 2.1) * 14, 0 }, TailTip = { 0, 0, math.sin(t * 2.1 - 0.9) * 18 } })
end

-- bohater idzie nawą; tau = 0, gdy czwarty kadr wjeżdża na ekran, po IDZIE sekundach staje na znaku
local IDZIE = 2.75
local function idzie(s: any, tau: number)
	local z = S.ZNAK + math.max(0, IDZIE - tau) * 3.3
	local p = A.miesz(A.klatka("chod", math.max(0, tau) * 1.3, true), { RightUpperArm = { 12 + 5 * math.sin(tau * 12), 0, 34 }, RightLowerArm = { 18, 0, 0 } }, 1)
	p = A.miesz(p, STOI, gladko(odc(tau, IDZIE - 0.12, IDZIE + 0.12)))
	A.ostrze(p, MIECZ_DOL)
	s.boh.ustaw(s.O * CFrame.new(0, 0.1, z))
	s.boh.poza(p)
	return z
end

-- czarnoksiężnik na tronie; w: smiech, zlosc, kij (uniesienie kostura) 0–1, glowa (obrót w stopniach), pochyl 0–1
local SK_MAG = 1.6
local function magSiedzi(s: any, t: number, w: any)
	local sm, kij, poch = w.smiech or 0, w.kij or 0, w.pochyl or 0
	local drg = math.sin(t * 25) * sm
	local p = {
		UpperTorso = { 5 - 16 * poch + drg * 1.6, 0, 0 }, Head = { -7 + 12 * poch + 9 * sm + drg * 3, w.glowa or 0, 6 * (1 - sm) },
		LeftUpperLeg = { 84, 14, 0 }, RightUpperLeg = { 84, -14, 0 }, LeftLowerLeg = { -74, 0, 0 }, RightLowerLeg = { -74, 0, 0 },
		RightUpperArm = { 44 + 34 * kij, 0, 36 }, RightLowerArm = { 46, 0, 0 }, RightHand = { -50, 0, 0 },
		LeftUpperArm = { 50, 0, -16 + drg * 2 }, LeftLowerArm = { 46 + drg * 4, 0, 0 },
		LeftEar = { 0, 0, 8 + math.sin(t * 2.2) * 4 }, RightEar = { 0, 0, -8 - math.sin(t * 2.2 + 0.7) * 4 },
		Tail = { 0, math.sin(t * 1.9) * 20, 0 }, TailTip = { 0, 0, math.sin(t * 1.9 - 0.8) * 20 },
	}
	s.mag.poza(p)
	s.mag.ustaw(s.O * CFrame.new(0, 9.1 - 0.5 * SK_MAG, -21.0) * CFrame.Angles(0, math.pi, 0))
	s.mag.mina(w.zlosc or 0.5, sm, w.mrug or 0)
	local h = s.mag.kosc("RightHand")
	s.kostur.ustaw(CFrame.new(h.Position) * s.O.Rotation * CFrame.new(0, 0, 0.16) * CFrame.Angles(0, 0, math.rad(5)))
	s.kostur.swiatlo.Brightness = 1.5 + 0.5 * math.sin(t * 6) + 5 * (w.blask or 0)
end

local SK_KOTKA = 0.85
local function kotkaSiedzi(s: any, t: number, krzyk: number, lza: number)
	local p = A.pozaSiedzi(t)
	p = A.dodaj(p, { Head = { 10 * krzyk - 4, 0, math.sin(t * 1.3) * 3 } })
	s.kotka.poza(p)
	s.kotka.ustaw(s.sala.siedziKotka * CFrame.new(0, -0.5 * SK_KOTKA, 0))
	local mrug = if (t % 2.3) > 2.18 then 1 else 0
	s.kotka.mina(krzyk, lza, mrug)
end

------------------------------------------------------------------ budowa sceny w tle (podczas komiksu)
local function odetchnij()
	RunService.Heartbeat:Wait()
end
local function buduj(s: any, co: { [string]: boolean })
	task.spawn(function()
		local ok, e = pcall(function()
			local rasa = gracz:GetAttribute("Race")
			s.boh = A.bohater(s.folder, rasa)
			odetchnij()
			if co.sala then
				s.O = CFrame.new(s.P.X, s.P.Y + F.WYS_SALI, s.P.Z)
				s.sala = S.sala(s.folder, s.O)
				odetchnij()
				s.mag = A.czarodziej(s.folder, SK_MAG)
				odetchnij()
				s.kotka = A.kotka(s.folder, SK_KOTKA)
				s.kostur = A.kostur(s.folder, 1.45)
				s.oczy = A.oczyNaWierzch(s.boh, "szok")
				s.konturB, s.konturM = A.kontur(s.boh, 0), A.kontur(s.mag, 0)
				s.blik = plakietka(s, "gwiazdka", 1)
				-- biały, czteroramienny błysk stali (nie żółta gwiazdka z zawrotów głowy)
				s.blik.i.Image = "rbxasset://textures/particles/sparkles_main.dds"
				s.blik.i.ImageRectOffset, s.blik.i.ImageRectSize = Vector2.zero, Vector2.zero
				s.blik.i.ImageColor3, s.blik.g.Brightness = Color3.fromRGB(226, 250, 255), 3
				odetchnij()
				s.sala.krok(0)
				magSiedzi(s, 0, {})
				kotkaSiedzi(s, 0, 0, 0)
				idzie(s, 0)
				s.gotowe.sala = true
				task.spawn(function() -- siatki i tekstury sali wczytują się, póki na ekranie jest komiks
					pcall(function()
						ContentProvider:PreloadAsync({ s.folder })
					end)
				end)
			end
			if co.wir or co.krol then
				s.zwykly = A.zwykly(s.folder, rasa)
				s.spirale = A.oczyNaWierzch(s.zwykly, "spirala")
				s.boh.poza({})
				if not co.sala then
					s.boh.ustaw(CFrame.new(s.P + UP * F.WYS_WIRU))
				end
				odetchnij()
				s.ramaRysunku = s.boh.hrp.CFrame
				s.kawalki = A.kawalki(s.folder, s.boh)
				if co.sala then
					idzie(s, 0)
				end
				for _, k in s.kawalki do
					k.ustaw(CFrame.new(s.P + UP * 900))
				end
				s.zwykly.ustaw(CFrame.new(s.P + UP * 900))
				odetchnij()
				s.W = CFrame.new(s.P + UP * F.WYS_WIRU)
				s.wir = S.tunel(s.folder, s.W, 100)
				s.gotowe.wir = true
				odetchnij()
			end
			if co.krol then
				s.portal = S.portal(s.folder)
				s.gwiazdy = {}
				for i = 1, 4 do
					s.gwiazdy[i] = plakietka(s, "gwiazdka", 0.62)
					s.gwiazdy[i].g.Enabled = false
				end
				local RigNpc = s.m.RigNpc
				local model, u = RigNpc.zbuduj(s.m.RigKrola, s.m.DaneBramy.krol.skala, "KrolFilm")
				model.Parent = s.folder
				RigNpc.ustaw(u, CFrame.new(s.P + UP * 900))
				RigNpc.graj(u, "spoczynek")
				RigNpc.krok(u, 0)
				s.krol, s.krolModel = u, model
				-- smutne brwi i łzy, tylko na tej kopii
				s.lzyKrola = {}
				for _, d in model:GetDescendants() do
					local w = d:IsA("BasePart") and d:FindFirstChildOfClass("Weld")
					if w and d.Name:find("^Brew krzak") then
						local m = w.C0.Position
						w.C0 = CFrame.new(m + V(0, 0.06, 0)) * CFrame.Angles(0, 0, math.rad(-22) * math.sign(m.X)) * w.C0.Rotation
					elseif d.Name:find("^Berlo") then
						(d :: any).Transparency = 1 -- ręce wolne: łapie się za głowę i prosi
					elseif w and d.Name:find("^Oko [LP]$") then
						local l = plakietka(s, "lza", 1)
						l.g.Brightness, l.oko = 1.1, w.C0.Position
						table.insert(s.lzyKrola, l)
					end
				end
				s.gotowe.krol = true
			end
		end)
		if not ok then
			s.bladBudowy = tostring(e)
			warn("[FilmWstepu] budowa sceny: " .. s.bladBudowy)
		end
	end)
end
local function czekaj(s: any, co: string)
	local t0 = os.clock()
	while not s.gotowe[co] do
		if s.bladBudowy then
			error("scena " .. co .. ": " .. s.bladBudowy)
		elseif os.clock() - t0 > 15 then
			error("scena " .. co .. ": za długo")
		elseif s.pomin then
			error("FilmPominiety", 0)
		end
		RunService.RenderStepped:Wait()
	end
end

------------------------------------------------------------------ ujęcia
local U: { [string]: any } = {}

local OD_SALI = 9.9 -- od tej chwili komiksu w czwartym kadrze widać salę

-- sala widziana zza pleców bohatera (czwarty kadr komiksu, potem cały ekran)
local function zzaPlecow(s: any, tau: number, z: number): (CFrame, number)
	local u = odc(tau, 0, IDZIE)
	return CFrame.lookAt(s.O * V(3.1 - 0.7 * u, 2.7 + 0.5 * u, z + 8.6 - 1.2 * u), s.O * V(0.9, 6.4 + 0.6 * u, -14)), 50 - 3 * u
end
local function tusz(s: any, u: number) -- 1 = obraz jak narysowany tuszem, 0 = zwykłe kolory
	local b = s.ef.barwa
	b.Saturation, b.Contrast, b.Brightness = 0.05 + 0.05 * u, 0.08 + 0.30 * u, 0.02 + 0.03 * u
	b.TintColor = BIEL:Lerp(rgb(240, 222, 255), u)
	for _, h in { s.konturB, s.konturM } do -- bez sali konturów nie ma
		h.OutlineTransparency = 0.25 + 0.75 * (1 - u)
		h.Enabled = u > 0.02
	end
end

-- efekty obrazu dla miejsca akcji: "sala", "wir" albo "miasto"; swiatlo = inny nastrój niż domyślny dla miejsca
local function obrazU(s: any, gdzie: string, swiatlo: string?)
	S.nastroj(if gdzie == "miasto" then nil else swiatlo or gdzie)
	local ef = s.ef
	tusz(s, 0)
	if gdzie ~= "sala" then
		ef.barwa.Saturation, ef.barwa.Contrast, ef.barwa.Brightness = if gdzie == "wir" then 0.1 else 0.06, if gdzie == "wir" then 0.1 else 0.05, 0
	end
	ef.glebia.Enabled = gdzie == "sala"
	ef.blask.Enabled, ef.blask.Intensity = gdzie ~= "miasto", if gdzie == "wir" then 0.14 else 0.32
end

U.komiks = {
	potrzeby = { "sala" },
	start = function(s)
		s.komiks = K.zbuduj(s.kartka)
		-- zegar rusza dopiero z gotową stroną (do tej chwili czarna zasłona)
		local t0 = os.clock()
		repeat
			s.dziura = s.komiks.krok(0)
			RunService.RenderStepped:Wait()
		until s.komiks.gotowy() or os.clock() - t0 > 1.5 or s.pomin
	end,
	krok = function(s, t)
		s.dziura = s.komiks.krok(t)
		if t > 0.2 and s.gotowe.sala and not s.nastrojSali then
			s.nastrojSali = true
			S.nastroj("sala")
		end
		if t >= OD_SALI then
			czekaj(s, "sala")
			local tau = t - OD_SALI
			s.zBoh = idzie(s, tau)
			s.sala.krok(t)
			magSiedzi(s, t, { zlosc = 0.6, glowa = -4 })
			kotkaSiedzi(s, t, 0, (t * 0.5) % 1)
			tusz(s, 1 - gladko(odc(t, K.ZOOM + 0.1, K.S)))
		end
	end,
	kamera = function(s, t)
		if not s.gotowe.sala then
			return CFrame.new(s.P + UP * 60) * CFrame.Angles(-1.2, 0, 0), 60, true
		end
		local cf, fov = zzaPlecow(s, math.max(0, t - OD_SALI), s.zBoh or (S.ZNAK + IDZIE * 3.3))
		local d, H = s.dziura, workspace.CurrentCamera.ViewportSize.Y
		local fi = math.min(math.rad(110), 2 * math.atan(math.tan(math.rad(fov) / 2) * H / d.wys))
		local k = H / (2 * math.tan(fi / 2))
		return cf * CFrame.Angles(0, math.atan(d.dx / k), 0) * CFrame.Angles(math.atan(d.dy / k), 0, 0) * CFrame.Angles(0, 0, math.rad(d.obr)), math.deg(fi), true
	end,
	koniec = function(s)
		s.komiks.koniec()
		s.komiks = nil
	end,
}

local KAM_BOHATER = {
	{ 0.0, 1.5, 0.45, -3.5, 0.1, 0.55, 0, 56, -3 },
	{ 0.9, 1.15, 0.9, -3.7, 0.15, 1.5, 0, 52, -2 },
	{ 1.7, 0.55, 1.7, -4.0, 0.25, 2.45, 0, 47, 0 },
	{ 2.6, 0.25, 1.95, -3.7, 0.25, 2.6, 0, 44, 1 },
}
U.bohater = {
	potrzeby = { "sala" },
	start = function(s)
		obrazU(s, "sala", "salaTyl")
	end,
	krok = function(s, t)
		local p = table.clone(STOI) :: any
		-- miecz: z opuszczonego po skosie w górę, przed siebie, z błyskiem na ostrzu
		local u = gladko(odc(t, 0.55, 1.05))
		p = A.miesz(p, { RightUpperArm = { 62, 0, 30 }, RightLowerArm = { 34, 0, 0 }, LeftUpperArm = { -16, 0, -40 }, UpperTorso = { 4, 10, 0 }, Head = { 2, -10, 0 } }, u)
		A.ostrze(p, MIECZ_DOL:Lerp(V(0.30, 0.94, -0.16), u).Unit, V(-0.3, 0, 1))
		p = oddech(p, t)
		s.boh.ustaw(s.O * CFrame.new(0, 0.1, S.ZNAK))
		s.boh.poza(p)
		s.oczy.skala(0)
		s.oczy.brwi(sprezyna(odc(t, 0.72, 0.98)))
		s.sala.krok(t + 20)
		magSiedzi(s, t, {})
		kotkaSiedzi(s, t, 0, 0)
		-- błysk sunie po ostrzu od jelca w górę, tylko po części widocznej w kadrze
		local b = odc(t, 1.0, 1.55)
		local h = s.boh.kosc("RightHand")
		s.blik.p.CFrame = CFrame.new(h * V(0, 0, -(0.4 + 0.8 * b)) + s.O.LookVector * 0.45)
		local r = math.sin(math.pi * b) * 2.3
		s.blik.g.Enabled = r > 0.05
		s.blik.g.Size, s.blik.i.Rotation = UDim2.fromScale(r, r), 20 + b * 50
	end,
	kamera = function(s, t)
		local cf, fov, d = tor(s.O * CFrame.new(0, 0.1, S.ZNAK), KAM_BOHATER, t)
		local g = s.ef.glebia
		g.FocusDistance, g.InFocusRadius, g.FarIntensity, g.NearIntensity = d, 3.5, 0.32, 0
		return cf, fov
	end,
	koniec = function(s)
		s.blik.g.Enabled = false
	end,
}

local KAM_TRON = {
	{ 0.0, 4.35, 8.75, -11.2, 6.1, 8.35, -16.6, 37, 0 },
	{ 1.25, 4.7, 8.6, -11.9, 6.05, 8.4, -16.6, 35, 0 },
	{ 1.8, 1.2, 8.2, -8.9, 0.0, 12.0, -21, 47, -4 },
	{ 2.7, 0.3, 8.0, -9.7, 0.0, 12.3, -21, 45, -5 },
	{ 3.7, -0.7, 7.9, -10.9, 0.0, 12.5, -21, 42, -6 },
}
U.tron = {
	potrzeby = { "sala" },
	start = function(s)
		obrazU(s, "sala")
	end,
	krok = function(s, t)
		s.sala.krok(t + 30)
		kotkaSiedzi(s, t, if t > 0.35 and t < 0.95 then 1 else 0, odc(t, 0.1, 1.5))
		local sm = gladko(odc(t, 1.95, 2.1)) * (1 - gladko(odc(t, 2.75, 2.9)))
		local kij = gladko(odc(t, 2.8, 3.12)) * (1 - odc(t, 3.25, 3.33) ^ 2)
		magSiedzi(s, t, { smiech = sm, zlosc = 0.45 + 0.55 * odc(t, 2.7, 3.0), kij = kij, pochyl = gladko(odc(t, 2.75, 3.3)), glowa = 3 * math.sin(t), blask = math.max(0, 1 - math.abs(t - 3.34) * 3) })
		s.raz("stuk", t >= 3.33, function()
			s.wstrzas(0.30, 0.45)
			s.blysk(ZIELEN, 0.45, 0.35)
			iskry(s, s.kostur.cf * s.kostur.czubek.Position, 40, 0.7, 16, rgb(230, 255, 220), ZIELEN)
		end)
		s.boh.ustaw(s.O * CFrame.new(0, 0.1, S.ZNAK))
		local p = table.clone(STOI) :: any
		A.ostrze(p, MIECZ_DOL)
		s.boh.poza(p)
	end,
	kamera = function(s, t)
		local cf, fov, d = tor(s.O, KAM_TRON, t)
		local g = s.ef.glebia
		g.FocusDistance, g.InFocusRadius, g.FarIntensity, g.NearIntensity = d, 4, 0.22, 0.15
		return cf, fov
	end,
	koniec = function() end,
}

local SPADA = 2.15 -- chwila, w której bohater przestaje wisieć nad portalem
local KAM_PULAPKA = {
	{ 0.0, -2.5, 1.5, -8.6, 0.2, 2.35, 0, 49, 2 },
	{ 1.0, -2.0, 1.7, -8.3, 0.1, 2.7, 0, 48, 1 },
	{ SPADA, -1.5, 1.9, -7.7, 0, 2.9, 0, 46, 0 },
	{ SPADA + 0.42, -0.9, 7.2, -4.6, 0, 0.2, 0, 50, 0 },
	{ 3.3, -0.3, 8.6, -2.4, 0, 0, 0, 52, 8 },
}
U.pulapka = {
	potrzeby = { "sala" },
	start = function(s)
		obrazU(s, "sala", "salaTyl")
	end,
	krok = function(s, t)
		local sala, znak = s.sala, s.O * CFrame.new(0, 0.1, S.ZNAK)
		sala.krok(t + 40)
		magSiedzi(s, t + 4, { smiech = 1, zlosc = 0.7 })
		kotkaSiedzi(s, t, 1, 0)
		-- krąg rysuje się pod łapami, potem podłoga otwiera się w wir, na końcu zamyka
		local otw = sprezyna(odc(t, 0.72, 1.02)) * (1 - gladko(odc(t, 2.85, 3.15)))
		sala.krag(sprezyna(odc(t, 0.05, 0.5)) * (1 - gladko(odc(t, 2.9, 3.2))), t * 70)
		sala.dziura(math.max(0, otw), -t * 320)
		sala.iskryKregu.Rate = if t > 0.1 and t < 2.9 then 46 * s.m.Kot.skalaCzastek() else 0
		-- bohater: zerka w dół, wielkie oczy w kamerę, biegnie w powietrzu, pomacha i spada
		local p = table.clone(STOI) :: any
		p = A.miesz(p, { Head = { -26, 0, 0 }, UpperTorso = { -6, 0, 0 } }, gladko(odc(t, 0.12, 0.34)) * (1 - gladko(odc(t, 0.56, 0.68))))
		local bieg = gladko(odc(t, 0.78, 0.9)) * (1 - gladko(odc(t, 1.55, 1.66)))
		if bieg > 0 then
			local r = A.klatka("bieg", t * 2.5, true)
			p = A.miesz(p, r, bieg)
			p = A.miesz(p, { LeftUpperArm = { 60 + 70 * math.sin(t * 30), 0, -50 }, RightUpperArm = { 60 - 70 * math.sin(t * 30), 0, 50 }, Head = { 4, math.sin(t * 15) * 8, 0 } }, bieg)
		end
		local mach = gladko(odc(t, 1.62, 1.78)) * (1 - gladko(odc(t, SPADA, SPADA + 0.08)))
		p = A.miesz(p, { LeftUpperArm = { 20, 0, -128 + 22 * math.sin(t * 22) }, LeftLowerArm = { 20, 0, -18 }, Head = { 2, 0, 6 }, LeftUpperLeg = { 0, 0, -3 }, RightUpperLeg = { 0, 0, 3 } }, mach)
		local sp = math.max(0, t - SPADA)
		p = A.miesz(p, { LeftUpperArm = { 172, 0, -14 }, RightUpperArm = { 172, 0, 14 }, LeftLowerArm = { 4, 0, 0 }, RightLowerArm = { 4, 0, 0 }, Head = { 16, 0, 0 }, LeftEar = { 0, 0, 34 }, RightEar = { 0, 0, -34 } }, gladko(sp / 0.1))
		A.ostrze(p, (MIECZ_DOL + V(0, 0.35 * math.sin(t * 30), 0) * bieg):Lerp(V(0.2, 1, 0), gladko(sp / 0.1)).Unit)
		s.boh.poza(p)
		local wis = 0.45 * sprezyna(odc(t, 0.74, 0.95)) + 0.06 * math.sin(t * 34) * bieg
		local y = wis + 0.35 * math.sin(math.pi * odc(sp, 0, 0.14)) - 62 * math.max(0, sp - 0.08) ^ 2
		s.boh.ustaw(znak * CFrame.new(0, y, 0) * CFrame.Angles(math.rad(-7) * bieg, 0, 0))
		s.boh.pokaz(y > -4.4)
		s.oczy.brwi(1 - odc(t, 0.5, 0.58))
		s.oczy.skala(sprezyna(odc(t, 0.58, 0.72)) * (if t > 1.66 and t < 1.74 then 0.3 else 1))
		s.raz("otwarcie", t >= 0.74, function()
			s.wstrzas(0.16, 0.35)
			iskry(s, (znak * CFrame.new(0, 0.5, 0)).Position, 36, 0.8, 18, rgb(230, 255, 220), ZIELEN)
		end)
		s.raz("wpadl", t >= SPADA + 0.3, function()
			s.wstrzas(0.22, 0.4)
			iskry(s, (znak * CFrame.new(0, 0.6, 0)).Position, 60, 1.0, 24, rgb(230, 255, 220), ZIELEN)
		end)
	end,
	kamera = function(s, t)
		local cf, fov, d = tor(s.O * CFrame.new(0, 0.1, S.ZNAK), KAM_PULAPKA, t)
		local g = s.ef.glebia
		g.FocusDistance, g.InFocusRadius, g.FarIntensity, g.NearIntensity = d, 5, 0.25, 0
		return cf, fov
	end,
	koniec = function(s)
		s.boh.pokaz(true)
		s.oczy.skala(0)
		s.sala.iskryKregu.Rate = 0
	end,
}

-- wir: kamera nad bohaterem, zbroja odpada i leci w stronę widza, licznik poziomu spada do 1
local PEKA = 0.62
U.wir = {
	potrzeby = { "wir" },
	start = function(s)
		obrazU(s, "wir")
		if s.oczy then
			s.oczy.brwi(0)
			s.oczy.skala(1)
		end
		s.blysk(rgb(190, 255, 236), 1, 0.3)
		local l = Instance.new("TextLabel")
		l.Name, l.AutoLocalize = "Poziom", false
		l.BackgroundTransparency, l.AnchorPoint, l.Position, l.Size = 1, Vector2.new(0.5, 1), UDim2.fromScale(0.5, 1 - s.m.Kot.PASEK - 0.03), UDim2.fromScale(0.7, 0.17)
		l.FontFace, l.TextScaled, l.TextColor3, l.ZIndex = FONT, true, ZLOTO, 5
		local o = Instance.new("UIStroke")
		o.Color, o.Thickness, o.LineJoinMode = TUSZ, math.clamp(s.gui.AbsoluteSize.Y * 0.0075, 2, 8), Enum.LineJoinMode.Round
		o.Parent = l
		l.Parent = s.gui
		s.poziom = l
	end,
	krok = function(s, t)
		s.wir.krok(t)
		-- leci plecami w dół, twarzą do kamery, i powoli się obraca
		local dal = 30 * odc(t, 1.5, 2.1) ^ 2.4
		local srodek = s.W * CFrame.new(math.sin(t * 3) * 0.5, -dal + math.sin(t * 5) * 0.25, math.cos(t * 2.4) * 0.4) * CFrame.Angles(0, t * 1.5 - 0.6, 0)
			* CFrame.Angles(math.rad(90 + 8 * math.sin(t * 4)), 0, 0) * CFrame.Angles(0, 0, math.rad(10 * math.sin(t * 3.1)))
		local p = A.miesz(A.klatka("spadanie", t * 1.3, true), { LeftUpperArm = { 40 + 45 * math.sin(t * 17), 0, -96 }, RightUpperArm = { 40 - 45 * math.sin(t * 17), 0, 96 },
			LeftUpperLeg = { 30 + 34 * math.sin(t * 15 + 1), 0, -14 }, RightUpperLeg = { 30 - 34 * math.sin(t * 15 + 1), 0, 14 }, Head = { 10, math.sin(t * 9) * 8, 0 } }, 1)
		local pekla = t >= PEKA
		s.boh.pokaz(not pekla)
		s.zwykly.pokaz(pekla)
		local a = if pekla then s.zwykly else s.boh
		a.ustaw(srodek * CFrame.new(0, -1.9, 0))
		a.poza(p)
		s.spirale.skala(if pekla then 1 else 0)
		s.raz("pekla", pekla, function()
			s.ramaPekniecia = srodek * CFrame.new(0, -1.9 + 0.75, 0)
			s.blysk(rgb(214, 255, 250), 0.7, 0.22)
			s.wstrzas(0.35, 0.5)
			iskry(s, srodek.Position, 60, 1.0, 26, BIEL, rgb(72, 232, 220))
		end)
		for i, k in s.kawalki do
			local tau = t - PEKA
			if tau < 0 then
				k.ustaw(CFrame.new(s.P + UP * 900))
			else
				-- z miejsca na ciele na boki i w górę, obok kamery; kamera jest nad bohaterem
				k.rel = k.rel or CFrame.new(s.ramaRysunku:PointToObjectSpace(k.srodek.Position))
				local r = Random.new(i * 7 + 3)
				local kat = i * 2.4 + r:NextNumber(0, 0.6)
				local bok = V(math.cos(kat), 0, math.sin(kat))
				local start = (s.ramaPekniecia * k.rel).Position
				local poz = start + bok * (1.4 + 5.2 * tau ^ 0.8 * (1 + 0.25 * (i % 3))) + UP * ((7 + 3 * (i % 4)) * tau)
				k.ustaw(CFrame.new(poz) * CFrame.Angles(tau * r:NextNumber(-7, 7) + i, tau * r:NextNumber(-7, 7), tau * r:NextNumber(-5, 5)))
			end
		end
		local u = gladko(odc(t, PEKA - 0.1, 1.5))
		s.poziom.Text = "LEVEL " .. tostring(math.max(1, math.floor(100 - 99 * u + 0.5)))
		s.poziom.TextColor3 = ZLOTO:Lerp(rgb(255, 84, 70), u)
		s.poziom.Rotation = math.sin(t * 50) * 1.6 * (if u > 0 and u < 1 then 1 else 0)
		s.raz("bialo", t >= 1.95, function()
			s.blysk(BIEL, 1, 0.5, 0.14)
		end)
	end,
	kamera = function(s, t)
		local w = krzywa({ { 0, 6.4, -18 }, { PEKA, 7.6, 10 }, { 2.1, 9.4, 46 } }, t)
		local kat = math.rad(w[3])
		return CFrame.lookAt((s.W * CFrame.new(0.4, w[2], 0.3)).Position, s.W.Position, s.W:VectorToWorldSpace(V(math.sin(kat), 0, math.cos(kat)))), 64
	end,
	koniec = function(s)
		s.poziom:Destroy()
		s.boh.pokaz(false)
	end,
}

-- miasteczko: kot wypada z portalu na niebie przed królem, części zbroi sypią się dookoła, król prosi o pomoc
local KRACH = 0.66
local KROL_KRZYK = {
	UpperTorso = { -4, 0, 0 }, Head = { 8, 0, 0 }, RightUpperArm = { 138, 0, 16 }, RightLowerArm = { 34, 0, 0 }, LeftUpperArm = { 138, 0, -16 }, LeftLowerArm = { 34, 0, 0 },
}
local KROL_PROSI = {
	UpperTorso = { -18, 0, 0 }, Head = { -4, 0, 5 }, RightUpperArm = { 40, 0, -14 }, RightLowerArm = { 58, 0, 0 }, LeftUpperArm = { 40, 0, 14 }, LeftLowerArm = { 58, 0, 0 },
}
local function pozaKrola(u: any, poza: any, w: number)
	if w <= 0 then
		return
	end
	for i, k in u.dane.kosci do
		local p = poza[k[1]]
		if p then
			local m = u.motory[i]
			m.Transform = m.Transform:Lerp(CFrame.fromOrientation(math.rad(p[1]), math.rad(p[2]), math.rad(p[3])), w)
		end
	end
end
-- gdzie lądują części (układ Q: kot w zerze, król w stronę −Z): x, z, obrót, chwila upadku, czy się wbija, miejsce w zbliżeniu (b)
F.LADUJE = {
	helm = { x = -3.0, z = 1.7, obr = { 0, -160, 10 }, t = 0.98 },
	klata = { x = -4.6, z = -1.4, obr = { -10, -150, 6 }, t = 1.12 },
	miecz = { x = 3.3, z = -0.5, obr = { -90, 20, 14 }, t = 1.3, wbija = true, b = { -2.3, 2.5 } },
	rekawiceL = { x = -1.3, z = 3.3, obr = { 80, 30, 0 }, t = 1.2 }, rekawiceP = { x = 1.9, z = 2.7, obr = { 84, -60, 0 }, t = 1.4 },
	butyL = { x = 3.6, z = 1.9, obr = { 0, 40, 90 }, t = 1.26, b = { -3.5, -2.4 } }, butyP = { x = -4.9, z = 3.0, obr = { 0, 200, 0 }, t = 1.46 },
	pas = { x = 0.8, z = 4.1, obr = { -4, 10, 0 }, t = 1.52 },
}
-- wysokość środka rekwizytu, gdy po obrocie dotyka ziemi najniższym rogiem
local function naZiemi(k: any, obr: CFrame): number
	local dol = 0
	for _, w in k.czesci do
		local cf, h = obr * w[2], w[1].Size / 2
		dol = math.min(dol, cf.Position.Y - math.abs(cf.RightVector.Y) * h.X - math.abs(cf.UpVector.Y) * h.Y - math.abs(cf.LookVector.Y) * h.Z)
	end
	return -dol
end
-- spadek z odbiciami: wysokość nad ziemią, 0–1 ile już leży
local function spadek(t: number, t0: number, wbija: boolean?): (number, number)
	local tau = t - t0
	if tau < 0 then
		return 80 * tau * tau - 20 * tau, 0 -- leci z góry, w t0 dotyka ziemi
	elseif wbija then
		return 0, 1
	end
	local h, c = 1.5, 0.36
	for _ = 1, 3 do
		if tau < c then
			local u = tau / c
			return 4 * h * u * (1 - u), math.min(1, (t - t0) / 0.7)
		end
		tau -= c
		h *= 0.24
		c *= 0.5
	end
	return 0, 1
end

local CIECIE = 2.65 -- od tej chwili zbliżenie: król klęczy przed kotem
local KLEKA = 1.45 -- o tyle niżej; rąbek szaty leży wtedy na ziemi
local KAM_KROL_A = { -- układ Q
	{ 0.0, 3.2, 2.1, 9.2, 0, 27, -2, 62, 0 },
	{ 0.34, 3.2, 2.1, 9.2, 0, 21, -2, 62, 0 },
	{ KRACH, 3.3, 2.3, 9.4, 0.2, 2.3, -0.8, 53, 0 },
	{ 1.5, 2.9, 2.5, 8.9, 0.2, 2.2, -1.0, 50, 0 },
	{ CIECIE, 2.5, 2.6, 8.4, 0.2, 2.3, -1.2, 48, 0 },
}
local KAM_KROL_B = { -- z boku: kot po lewej, król po prawej (jak w filmie)
	{ CIECIE, 8.3, 2.2, -0.7, 0, 2.75, -1.6, 45, 0 },
	{ 5.0, 7.4, 2.4, -0.9, 0, 2.8, -1.7, 41, 0 },
}
U.krol = {
	potrzeby = { "wir", "krol" },
	start = function(s)
		obrazU(s, "miasto")
		s.wir.model.Parent = nil -- wisi nad miasteczkiem: z dołu dno wygląda jak drugi portal
		s.blysk(BIEL, 1, 0.35)
		-- prawdziwy król i żywy kot gracza są schowani, póki grają ich kopie
		s.schowaj(workspace:FindFirstChild("BramaKrol"))
		s.schowaj(znajdz(workspace, "PoradnikLokalne", "PoradnikKrol"))
		s.schowaj(s.m.Kot.kotGracza())
		s.zwykly.pokaz(true)
	end,
	krok = function(s, t, dt)
		local Q = s.Q
		local RigNpc = s.m.RigNpc
		-- portal na niebie: otwarty na starcie, gaśnie po upadku
		s.portal.ustaw(Q * CFrame.new(0, 27, -2), 9 * (1 - gladko(odc(t, 0.95, 1.3))), t)
		-- kot
		local zblizenie = t >= CIECIE
		local twarz = math.rad(if zblizenie then -54 else -128) -- siedzi trzy czwarte do kamery
		s.ef.glebia.Enabled = zblizenie
		s.ef.glebia.FocusDistance, s.ef.glebia.InFocusRadius, s.ef.glebia.FarIntensity = 8, 5, 0.3
		if t < KRACH then
			local u = odc(t, 0.05, KRACH)
			s.zwykly.ustaw(Q * CFrame.new(0, 25 * (1 - u * u), -2 * (1 - u)) * CFrame.Angles(0, twarz, 0) * CFrame.Angles(t * 11, 0, 0) * CFrame.new(0, -1.6, 0))
			s.zwykly.poza(A.klatka("spadanie", t * 1.4, true))
		else
			local tau = t - KRACH
			local odb = 0.9 * math.max(0, math.sin(math.pi * odc(tau, 0, 0.3))) -- podskok po uderzeniu
			local kol = 1 - gladko(odc(t, 2.5, 2.75)) -- kręci mu się w głowie
			local p = A.pozaSiedzi(t)
			p = A.dodaj(p, { UpperTorso = { math.sin(tau * 5) * 7 * kol, 0, math.cos(tau * 5) * 7 * kol }, Head = { math.sin(tau * 5 - 0.6) * 9 * kol, 0, math.cos(tau * 5 - 0.6) * 11 * kol } })
			p = A.miesz(p, { Head = { 15, 8, 5 }, UpperTorso = { 4, 6, 0 } }, gladko(odc(t, CIECIE + 0.15, CIECIE + 0.6)))
			s.zwykly.poza(p)
			s.zwykly.ustaw(Q * CFrame.new(0, -0.5 + odb, 0) * CFrame.Angles(0, twarz, 0))
		end
		s.spirale.skala(if t < 2.5 then 1 else 1 - odc(t, 2.5, 2.62))
		s.spirale.el.L.Rotation, s.spirale.el.P.Rotation = t * 260, t * 260
		for i, g in s.gwiazdy do
			g.g.Enabled = t > KRACH + 0.25 and t < 2.6
			local kat = t * 4.2 + i * math.pi / 2
			local h = s.zwykly.kosc("Head")
			g.p.CFrame = CFrame.new(h.Position + V(math.cos(kat) * 1.5, 1.35 + 0.18 * math.sin(kat * 2), math.sin(kat) * 1.5))
			g.i.Rotation = t * 160 + i * 40
		end
		s.raz("krach", t >= KRACH, function()
			s.wstrzas(0.55, 0.6)
			kurz(s, (Q * CFrame.new(0, 0.3, 0)).Position, 40, 3.2, 26)
			iskry(s, (Q * CFrame.new(0, 0.8, 0)).Position, 30, 0.7, 20, BIEL, ZLOTO)
		end)
		-- części zbroi
		for _, k in s.kawalki do
			local w = F.LADUJE[k.nazwa]
			if w then
				local y, lezy = spadek(t, w.t, w.wbija)
				local r = Random.new(#k.nazwa * 13)
				local obr = (1 - gladko(lezy)) * 5
				local wb = if zblizenie then w.b else nil
				local wx, wz = if wb then wb[1] else w.x, if wb then wb[2] else w.z
				k.dno = k.dno or (if w.wbija then 1.05 else naZiemi(k, CFrame.fromOrientation(math.rad(w.obr[1]), math.rad(w.obr[2]), math.rad(w.obr[3]))))
				local dno = k.dno
				local drz = if w.wbija and t > w.t then math.sin((t - w.t) * 46) * 7 * math.exp(-(t - w.t) * 6) else 0
				k.ustaw(Q * CFrame.new(wx, dno + y, wz) * CFrame.fromOrientation(math.rad(w.obr[1]) + obr * r:NextNumber(0.5, 1), math.rad(w.obr[2]) + obr * r:NextNumber(-1, 1), math.rad(w.obr[3] + drz)))
				s.raz("upada " .. k.nazwa, t >= w.t, function()
					s.wstrzas(0.07, 0.2)
					kurz(s, (Q * CFrame.new(w.x, 0.2, w.z)).Position, 7, 1.3, 9)
				end)
			else
				k.ustaw(CFrame.new(s.P + UP * 900))
			end
		end
		-- król: łapie się za głowę, potem podchodzi i prosi
		RigNpc.krok(s.krol, dt)
		local blisko = gladko(odc(t, 1.9, 2.7))
		pozaKrola(s.krol, KROL_KRZYK, gladko(odc(t, KRACH - 0.1, KRACH + 0.12)) * (1 - gladko(odc(t, 1.9, 2.3))))
		pozaKrola(s.krol, KROL_PROSI, gladko(odc(t, 2.2, 2.75)))
		local podskok = 0.10 * math.abs(math.sin(t * 9)) * (if blisko > 0 and not zblizenie then 1 else 0)
		RigNpc.ustaw(s.krol, Q * CFrame.new(0.2, podskok - (if zblizenie then KLEKA else 0), -6.6 + 3.3 * blisko) * CFrame.Angles(0, math.pi + (if zblizenie then math.rad(28) else 0), 0))
		local glowa = s.krolModel:FindFirstChild("Head")
		for i, l in s.lzyKrola do
			local u = (t * 0.9 + i * 0.5) % 1
			l.g.Enabled = t > 1.0
			-- w zbliżeniu większe i przed wąsem, bo kamera patrzy z boku
			l.g.Size = if zblizenie then UDim2.fromScale(0.34, 0.6) else UDim2.fromScale(0.2, 0.4)
			l.p.CFrame = glowa.CFrame * CFrame.new(l.oko.X * 1.12, l.oko.Y - 0.3 - 0.55 * u * u, l.oko.Z - (if zblizenie then 0.5 else 0.14))
			l.i.ImageTransparency = math.clamp(odc(u, 0.7, 1) + odc(u, 0.15, 0), 0, 1)
		end
	end,
	kamera = function(s, t)
		local cf, fov = tor(s.Q, if t < CIECIE then KAM_KROL_A else KAM_KROL_B, t)
		return cf, fov
	end,
	koniec = function(s)
		s.pokazWszystko()
		s.krolModel.Parent = nil
		s.zwykly.pokaz(false)
		for _, k in s.kawalki do
			k.model.Parent = nil
		end
		for _, l in { s.gwiazdy, s.lzyKrola } do
			for _, g in l do
				g.g.Enabled = false
			end
		end
		s.portal.model.Parent = nil
		s.ef.glebia.Enabled = false
	end,
}

-- żywy kot na placu: bierze zamach, tupie i wskazuje łapą przed siebie; kamera objeżdża go i pokazuje, że wskazał bramę,
-- a na końcu siada tam, gdzie kamera gry
local OBJAZD = 1.85 -- od tej chwili kamera rusza dookoła
local ZAMIANA = 3.9 -- kamera jest już z tyłu: kopia ustępuje żywemu kotu
local ZAMACH = { UpperTorso = { -9, -20, 0, -0.10 }, Head = { -4, 14, 0 }, RightUpperArm = { -42, 0, 16 }, RightLowerArm = { 100, 0, 0 }, LeftUpperArm = { 30, 0, -14 } }
local WSKAZUJE = {
	UpperTorso = { -4, 18, 0, -0.04 }, Head = { 7, -15, 0 }, RightUpperArm = { 97, 0, 17 }, RightLowerArm = { 2, 0, 0 }, LeftUpperArm = { -34, 0, -26 }, LeftLowerArm = { 74, 0, 0 },
	LeftUpperLeg = { 16, 0, -5 }, LeftLowerLeg = { -14, 0, 0 }, RightUpperLeg = { -12, 0, 7 }, RightFoot = { 12, 0, 0 },
}
U.final = {
	potrzeby = { "wir" },
	start = function(s)
		obrazU(s, "miasto")
		local hrp = znajdz(gracz.Character, "HumanoidRootPart")
		if not hrp then
			error("brak postaci")
		end
		s.wir.model.Parent = nil
		local h = gracz.Character:FindFirstChildOfClass("Humanoid")
		local dol = (h and h.HipHeight or 2) + hrp.Size.Y / 2
		local zywy = s.m.Kot.kotGracza()
		local kh = zywy and zywy:FindFirstChild("HumanoidRootPart")
		local par = RaycastParams.new()
		par.FilterType, par.RespectCanCollide = Enum.RaycastFilterType.Exclude, true
		par.FilterDescendantsInstances = { gracz.Character, zywy, s.folder }
		s.final = { par = par, skok = 0, dl = F.PLAN[#F.PLAN].s, stopy = hrp.CFrame * CFrame.new(0, -dol, 0), glowa = dol + 1.5 }
		-- do zamiany gra kopia (z groźnymi brwiami), żywy kot stoi schowany w tym samym miejscu
		s.final.kot = if kh then kh.CFrame * CFrame.new(0, -s.zwykly.wys, 0) else s.final.stopy
		s.schowaj(zywy)
		s.zwykly.pokaz(true)
		s.spirale.skala(0)
		-- słońce miasteczka świeci mu w plecy: ciepłe światło od kamery rozjaśnia pysk
		local lampa = Instance.new("Part")
		lampa.Name, lampa.Size, lampa.Transparency, lampa.Anchored = "LampaFinalu", V(0.2, 0.2, 0.2), 1, true
		lampa.CanCollide, lampa.CanQuery, lampa.CanTouch = false, false, false
		lampa.CFrame = s.final.stopy * CFrame.new(-1.2, 3.6, -4.6)
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness = rgb(255, 236, 214), 9, 0
		l.Parent = lampa
		lampa.Parent = s.folder
		s.final.lampa = l
		s.ef.glebia.Enabled = true
		s.blysk(BIEL, 0.35, 0.25)
	end,
	krok = function(s, t)
		local p = oddech(A.klatka("idle", t, true), t)
		p = A.miesz(p, ZAMACH, gladko(odc(t, 0.25, 0.58)) * (1 - gladko(odc(t, 0.68, 0.78))))
		p = A.miesz(p, WSKAZUJE, sprezyna(odc(t, 0.68, 0.98)) * (1 - gladko(odc(t, 2.9, 3.6))))
		s.zwykly.poza(p)
		s.final.skok = math.sin(math.pi * odc(t, 0.60, 0.84))
		s.zwykly.ustaw(s.final.kot * CFrame.new(0, 0.5 * s.final.skok, 0))
		s.spirale.brwi(sprezyna(odc(t, 0.52, 0.76)) * (1 - odc(t, 3.0, 3.2)), 0.74)
		s.raz("tupie", t >= 0.84, function()
			s.wstrzas(0.16, 0.35)
			kurz(s, (s.final.kot * CFrame.new(0, 0.2, 0)).Position, 12, 1.5, 12)
			iskry(s, (s.zwykly.kosc("RightHand") * CFrame.new(0, -0.3, 0)).Position, 22, 0.55, 11, BIEL, ZLOTO)
		end)
		local e = gladko(odc(t, OBJAZD, s.final.dl))
		s.final.lampa.Brightness = 0.55 * (1 - gladko(odc(t, OBJAZD, OBJAZD + 1)))
		s.ef.glebia.FocusDistance, s.ef.glebia.InFocusRadius, s.ef.glebia.FarIntensity = 7, 5, 0.42 * (1 - math.min(1, e * 2.2))
		s.raz("zamiana", t >= ZAMIANA, function()
			s.zwykly.pokaz(false)
			s.pokazWszystko()
		end)
	end,
	kamera = function(s, t, dl)
		local p = s.final
		local e = gladko(odc(t, OBJAZD, dl))
		local kat = math.rad(180 + 26) * (1 - e) -- 180 = z przodu, 0 = za plecami
		local cios = sprezyna(odc(t, 0.66, 0.98)) - gladko(odc(t, 0.98, 1.9)) -- odskok kamery razem z tupnięciem
		local odl = (6.9 - 0.9 * gladko(odc(t, 0, 0.66)) + 0.7 * cios) * (1 - e) + 12.5 * e
		local wys = 1.15 * (1 - e) + (p.glowa + 4.6) * e
		local oko = p.stopy * CFrame.Angles(0, kat, 0) * CFrame.new(0, wys, odl)
		local cel = (p.stopy * CFrame.new(0, (2.95 + 0.25 * p.skok) * (1 - e) + p.glowa * e, 0)).Position
		-- ściana na drodze: kamera podjeżdża bliżej, tak jak kamera gry
		local r = workspace:Raycast(cel, oko.Position - cel, p.par)
		return CFrame.lookAt(if r then cel + (r.Position - cel) * 0.92 else oko.Position, cel), 50 + (s.fov0 - 50) * e
	end,
	koniec = function(s)
		s.zwykly.pokaz(false)
		s.pokazWszystko()
		s.ef.glebia.Enabled = false
	end,
}

------------------------------------------------------------------ ekran: kartka komiksu, napisy, błyski, SKIP
local function ekran(nazwa: string, kolejnosc: number, caly: boolean): ScreenGui
	local g = Instance.new("ScreenGui")
	g.Name = nazwa -- „Brama…”: schowajGui scenek bram go nie chowa
	g.IgnoreGuiInset, g.ResetOnSpawn, g.DisplayOrder = true, false, kolejnosc
	g.ZIndexBehavior = Enum.ZIndexBehavior.Global
	if caly then
		pcall(function()
			g.ScreenInsets = Enum.ScreenInsets.None
		end)
	end
	g.Parent = gracz:WaitForChild("PlayerGui")
	return g
end

local function zbudujEkran(s: any)
	s.kino = s.m.Kot.kino()
	s.gui = ekran("BramaFilmWstepu", 48, false)
	s.kartka = ekran("BramaFilmKomiks", 42, true)
	s.zaslona = ekran("BramaFilmZaslona", 44, true)
	local f = Instance.new("Frame")
	f.Size, f.BorderSizePixel, f.BackgroundColor3 = UDim2.fromScale(1, 1), 0, Color3.new(0, 0, 0)
	f.Parent = s.zaslona
	s.biel = f
	-- błysk: pełna moc w tej chwili filmu (albo po `narasta` sekundach), potem gaśnie
	function s.blysk(kolor: Color3, moc: number, czas: number, narasta: number?)
		s.bl = { t0 = s.t, kolor = kolor, moc = moc, czas = czas, narasta = narasta or 0 }
	end
	function s.wstrzas(sila: number, czas: number)
		table.insert(s.drg, { t0 = s.t, sila = sila, czas = czas })
	end
end

local function rysujBlysk(s: any)
	local b = s.bl
	local w = 0
	if b then
		local u = s.t - b.t0
		w = if u < b.narasta then u / b.narasta else (1 - math.min(1, (u - b.narasta) / b.czas)) ^ 1.6
		s.biel.BackgroundColor3 = b.kolor
		w *= b.moc
	end
	s.biel.BackgroundTransparency = 1 - w
end

local function drganie(s: any): CFrame
	local r = CFrame.identity
	for _, d in s.drg do
		local w = 1 - (s.t - d.t0) / d.czas
		if w > 0 and w <= 1 then
			local m = d.sila * w * w
			r *= CFrame.new(math.noise(s.t * 24, 3, d.t0) * m, math.noise(s.t * 24, 11, d.t0) * m, 0) * CFrame.Angles(0, 0, math.noise(s.t * 20, 5, d.t0) * m * 0.06)
		end
	end
	return r
end

local function zrobNapisy(s: any, u: any): ((number?) -> ())
	local lista = {}
	for _, w in u.napisy or {} do
		local l = Instance.new("TextLabel")
		l.Name = "NapisFilmu"
		l.BackgroundTransparency, l.AnchorPoint = 1, Vector2.new(0.5, 1)
		l.Position, l.Size = UDim2.fromScale(0.5, 1 - s.m.Kot.PASEK - 0.03), UDim2.fromScale(0.82, 0.135)
		l.FontFace, l.Text, l.TextScaled, l.TextColor3, l.ZIndex, l.Visible = FONT, w.tekst, true, w.kolor, 5, false
		local g = Instance.new("UITextSizeConstraint")
		g.MinTextSize, g.MaxTextSize = 20, 92
		g.Parent = l
		local o = Instance.new("UIStroke")
		o.Color, o.LineJoinMode = TUSZ, Enum.LineJoinMode.Round
		o.Thickness = math.clamp(s.gui.AbsoluteSize.Y * 0.0068, 2, 7)
		o.Parent = l
		local sk = Instance.new("UIScale")
		sk.Parent = l
		l.Parent = s.gui
		table.insert(lista, { w = w, l = l, o = o, sk = sk })
	end
	return function(t: number?)
		for _, n in lista do
			if not t then
				n.l:Destroy()
				continue
			end
			local a, b = t - n.w.od, (n.w.do_ or u.s) - t
			n.l.Visible = a >= 0 and b > 0
			if n.l.Visible then
				local z = math.min(1, b / 0.12)
				n.sk.Scale = (0.45 + 0.55 * sprezyna(a / 0.28)) * (0.85 + 0.15 * z)
				local p = math.max(1 - math.min(1, a / 0.1), 1 - z)
				n.l.TextTransparency, n.o.Transparency = p, p
			end
		end
	end
end

local function przyciskSkip(s: any)
	if s.skip or s.opcje.bezPominiecia then
		return
	end
	local b = Instance.new("TextButton")
	b.Name = "Skip"
	b.AnchorPoint = Vector2.new(1, 0)
	b.Position = UDim2.new(1, -14, s.m.Kot.PASEK, 10)
	local w = math.max(44, math.floor(s.gui.AbsoluteSize.Y * 0.075))
	b.Size = UDim2.fromOffset(math.floor(w * 2.5), w)
	b.BackgroundColor3 = rgb(255, 205, 64)
	b.AutoButtonColor = true
	b.FontFace, b.Text, b.TextColor3 = FONT, "SKIP", TUSZ
	b.TextSize = math.floor(w * 0.52)
	b.ZIndex = 6
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = b
	local o = Instance.new("UIStroke")
	o.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	o.Color, o.Thickness = TUSZ, 3
	o.Parent = b
	b.Activated:Connect(F.pomin)
	b.Parent = s.gui
	s.skip = b
	CAS:BindActionAtPriority("FilmWstepuPomin", function(_, stan)
		if stan == Enum.UserInputState.Begin then
			F.pomin()
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.ContextActionPriority.High.Value + 200, Enum.KeyCode.Space, Enum.KeyCode.Return, Enum.KeyCode.ButtonB)
end

------------------------------------------------------------------ obrazy i dźwięk
local obrazki: any = nil -- { folder, komiks = etykiety kartek komiksu }
-- ścieżka dźwiękowa we własnej grupie: okno opcji dopisuje dźwięki bez grupy do „efektów”, a te milkną na czas filmu
local function sciezka(): Sound?
	if F.SCIEZKA == 0 then
		return nil
	end
	local g = SoundService:FindFirstChild("FilmWstepu")
	if not g then
		g = Instance.new("SoundGroup")
		g.Name, (g :: any).Volume = "FilmWstepu", 1
		local d = Instance.new("Sound")
		d.Name, d.SoundId, d.SoundGroup = "SciezkaFilmu", "rbxassetid://" .. tostring(F.SCIEZKA), g :: any
		d.Parent = g
		g.Parent = SoundService
	end
	return (g :: any):FindFirstChild("SciezkaFilmu")
end
-- Każdy obraz jest od początku narysowany jako prawie przezroczysty piksel: dopiero wtedy Roblox przygotowuje teksturę,
-- a PreloadAsync z samymi adresami nie wczytuje w Studio nic (pomiary: PreloadUI 24.11.2026, tutaj 2.01.2027). Ekran leży
-- w folderze, bo sala wyboru postaci i scenki wyłączają wszystkie ScreenGui leżące wprost w PlayerGui.
function F.wczytaj()
	if obrazki then
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "FilmObrazy"
	obrazki = { folder = folder, komiks = {} }
	local g = Instance.new("ScreenGui")
	g.Name, g.ResetOnSpawn, g.IgnoreGuiInset, g.DisplayOrder = "FilmObrazy", false, true, -1000
	g.Parent = folder
	local wszystkie: { Instance } = { sciezka() :: any }
	local function dodaj(id: string, komiks: boolean)
		local i = Instance.new("ImageLabel")
		i.Size, i.BackgroundTransparency, i.ImageTransparency, i.Image = UDim2.fromOffset(1, 1), 1, 0.99, id
		i.Parent = g
		table.insert(wszystkie, i)
		if komiks then
			table.insert(obrazki.komiks, i)
		end
	end
	for _, id in K.OBRAZY do
		dodaj(id, true)
	end
	for _, id in S.OBRAZY do
		dodaj(id, false)
	end
	dodaj(A.TWARZE, false)
	folder.Parent = gracz:WaitForChild("PlayerGui")
	task.spawn(function() -- tylko pierwszeństwo w kolejce; o gotowości mówi IsLoaded
		pcall(function()
			ContentProvider:PreloadAsync(wszystkie)
		end)
	end)
end
function F.zwolnij() -- obrazy na zapas znikają: po filmie albo gdy film się nie odbył
	if obrazki then
		obrazki.folder:Destroy()
		obrazki = nil
	end
end
local function komiksGotowy(): boolean
	for _, i in obrazki.komiks do
		if not i.IsLoaded then
			return false
		end
	end
	return true
end

------------------------------------------------------------------ przebieg
local biezacy: any = nil

function F.pomin(): boolean
	if biezacy and not biezacy.pomin then
		biezacy.pomin = true
		return true
	end
	return false
end
function F.trwa(): boolean
	return biezacy ~= nil
end
function F.ruszaj(do_: number?) -- próby: następny postój zegara (nil = do końca)
	if biezacy then
		biezacy.opcje.stop = do_
	end
end
function F.czas(): number
	return if biezacy then biezacy.t else -1
end
function F.stan(): any -- próby: wnętrze trwającego filmu
	return biezacy
end

function F.gotowy(): (boolean, string?)
	local m = moduly()
	for _, n in { "Kot", "RigNpc", "RigKrola", "DaneBramy" } do
		if type(m[n]) ~= "table" or next(m[n]) == nil then
			return false, n
		end
	end
	if not m.Kot.kotGracza() then
		return false, "kot gracza"
	elseif not A.wzorRasy(gracz:GetAttribute("Race")) then
		return false, "model rasy"
	end
	return true, nil
end

-- plan w miasteczku: s.P = punkt na ziemi, na który spada kot, s.Q = ten punkt z −Z w stronę króla
-- film kończy się na żywym kocie, więc kot czeka na placu startowym, a nie tam, gdzie ktoś akurat stanął
local function naStart()
	local hrp = znajdz(gracz.Character, "HumanoidRootPart")
	local h = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid")
	local sp = workspace:FindFirstChildWhichIsA("SpawnLocation", true)
	if hrp and h and sp then
		local przod = sp.CFrame.LookVector
		local p = grunt(sp.Position + przod * F.PRZED_STARTEM, { gracz.Character }) + UP * (h.HipHeight + hrp.Size.Y / 2)
		hrp.AssemblyLinearVelocity = Vector3.zero
		hrp.CFrame = CFrame.lookAt(p, p + V(przod.X, 0, przod.Z))
	end
end

local function miejsca(s: any)
	local cel = F.SCENA[2]
	s.P = grunt(F.SCENA[1], { gracz.Character })
	s.Q = CFrame.lookAt(s.P, V(cel.X, s.P.Y, cel.Z))
end

function F.graj(opcje: any?): string
	if biezacy then
		return "blad"
	end
	local s: any = { opcje = opcje or {}, t = 0, pomin = false, schowane = {}, m = moduly(), braki = {}, zrobione = {}, drg = {}, gotowe = {} }
	biezacy = s
	local kam = workspace.CurrentCamera
	s.fov0 = kam.FieldOfView
	s.folder = Instance.new("Folder")
	s.folder.Name = "FilmWstepu"
	function s.raz(klucz: string, kiedy: boolean, f: () -> ())
		if kiedy and not s.zrobione[klucz] then
			s.zrobione[klucz] = true
			f()
		end
	end
	function s.schowaj(m: Instance?)
		for _, d in (if m then m:GetDescendants() else {}) do
			if d:IsA("BasePart") or d:IsA("Decal") then
				table.insert(s.schowane, { d, "LocalTransparencyModifier", (d :: any).LocalTransparencyModifier });
				(d :: any).LocalTransparencyModifier = 1
			elseif (d:IsA("BillboardGui") or d:IsA("SurfaceGui") or d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") or d:IsA("Highlight"))
				and (d :: any).Enabled then
				table.insert(s.schowane, { d, "Enabled", true });
				(d :: any).Enabled = false
			end
		end
	end
	function s.pokazWszystko()
		for _, w in s.schowane do
			if w[1].Parent then
				(w[1] :: any)[w[2]] = w[3]
			end
		end
		table.clear(s.schowane)
	end
	local wynik = "koniec"
	local gui = nil
	local otwarte: any = nil -- ujęcie, które trwa (do sprzątania przy pominięciu)
	local ok, blad = xpcall(function()
		if not s.m.Kot then
			error("brak modułu KotScenki")
		end
		miejsca(s)
		zbudujEkran(s)
		naStart()
		gui = s.m.Kot.schowajGui()
		-- okna, które gra włącza dopiero w trakcie (HUD pół sekundy po wyborze postaci, cel poradnika), też czekają do końca
		s.straz = RunService.RenderStepped:Connect(function()
			for _, g in s.m.Kot.schowajGui() do
				table.insert(gui :: any, g)
			end
		end)
		-- śnieg świąteczny leci za kamerą: z bliska płatki to wielkie białe kule na obrazie
		s.snieg = {}
		for _, d in (znajdz(workspace, "Swieta", "ChmuraSniegu") or s.folder):GetChildren() do
			if d:IsA("ParticleEmitter") and d.Enabled then
				table.insert(s.snieg, d)
				d.Enabled = false
				d:Clear()
			end
		end
		-- tabliczki nad miastem i postaciami znikają; zasięg zamiast Enabled, bo to pole przełączają skrypty gry
		s.tabliczki = {}
		for _, kor in { workspace, gracz:WaitForChild("PlayerGui") } do
			for _, d in kor:GetDescendants() do
				if d:IsA("BillboardGui") then
					table.insert(s.tabliczki, { d, d.MaxDistance })
					d.MaxDistance = 0.01
				end
			end
		end
		s.m.Kot.sterowanie(false)
		s.folder.Parent = workspace
		s.ef = S.efekty(kam)
		local plan, potrzeby = {}, {}
		for _, u in F.PLAN do
			if not s.opcje.tylko or s.opcje.tylko[u.id] then
				table.insert(plan, u)
				for _, n in U[u.id].potrzeby do
					potrzeby[n] = true
				end
			end
		end
		-- obrazy komiksu: krótkie czekanie pod czarną zasłoną; bez nich film zaczyna się od sali
		F.wczytaj()
		if plan[1].id == "komiks" then
			local t0 = os.clock()
			while not komiksGotowy() and os.clock() - t0 < 4 and not s.pomin do
				RunService.RenderStepped:Wait()
			end
			if not komiksGotowy() and plan[2] then
				table.insert(s.braki, "obrazy komiksu")
				table.remove(plan, 1)
			end
		end
		buduj(s, potrzeby)
		s.sciezka = sciezka()
		if s.sciezka then
			s.sciezka.Volume = F.GLOSNOSC
			-- muzyka i odgłosy miasteczka milkną na czas filmu: ich grupy wchodzą do wspólnej, ściszanej
			local g = Instance.new("SoundGroup")
			g.Name, g.Volume, g.Parent = "FilmTlo", 1, SoundService
			s.tlo = { g = g, kto = {} }
			for _, n in { "OpcjeMuzyka", "OpcjeEfekty" } do
				local x = SoundService:FindFirstChild(n)
				if x then
					x.Parent = g
					table.insert(s.tlo.kto, x)
				end
			end
			TweenService:Create(g, TweenInfo.new(0.5), { Volume = 0 }):Play()
		end
		kam.CameraType, s.oddanaKamera = Enum.CameraType.Scriptable, 0
		local pocz = 0
		local reszta = 0 -- ile film wybiegł poza koniec poprzedniego ujęcia; bez tego obraz zostaje w tyle za dźwiękiem
		for nr, u in plan do
			local uj = U[u.id]
			if u.id ~= "komiks" then
				for _, n in uj.potrzeby do
					czekaj(s, n)
				end
			end
			s.ujecie = u.id
			s.t = pocz
			otwarte = uj
			uj.start(s)
			local napisy = zrobNapisy(s, u)
			if nr == 1 then
				if u.id ~= "komiks" then
					s.blysk(Color3.new(0, 0, 0), 1, 0.35)
				end
				if s.sciezka then
					s.sciezka:Play()
				end
			end
			local t = reszta
			local pierwsza = true
			while t < u.s do
				if s.pomin then
					error("FilmPominiety", 0)
				elseif not gracz.Character or not gracz.Character.Parent then
					error("postać zniknęła")
				end
				-- pierwsza klatka ujęcia bez czekania: inaczej mignęłaby stara kamera z pustym już planem
				local d = if pierwsza then 0 else RunService.RenderStepped:Wait()
				pierwsza = false
				d = (if s.sciezka then math.min(d, 1) else math.min(d, 0.1)) * (s.opcje.tempo or 1)
				if s.opcje.stop and s.t + d > s.opcje.stop then
					d = math.max(0, s.opcje.stop - s.t)
				end
				t += d
				s.t = pocz + t
				if s.sciezka and s.sciezka.IsPlaying and not s.opcje.stop and math.abs(s.sciezka.TimePosition - s.t) > 0.15 then
					s.sciezka.TimePosition = s.t
				end
				uj.krok(s, t, d)
				local cf, fov, surowy = uj.kamera(s, math.min(t, u.s), u.s)
				-- lekki oddech kamery z ręki; ostatnia klatka ma trafić dokładnie w kamerę gry
				local r = if surowy then 0 elseif u.id == "final" then 1 - gladko(t / u.s) else 1
				cf = cf * CFrame.Angles(math.noise(s.t * 0.6, 1.5) * 0.012 * r, math.noise(s.t * 0.55, 7.5) * 0.012 * r, math.noise(s.t * 0.4, 4.5) * 0.006 * r)
				if not surowy then
					cf = cf * drganie(s)
				end
				-- zdarza się, że typ kamery zaraz po ustawieniu wraca na poprzedni (ta sama zagadka co w straży kamery
				-- w swiat/teleport_chmury); kamera gracza i szyldy miasteczka działałyby wtedy w tle przez cały film
				if kam.CameraType ~= Enum.CameraType.Scriptable then
					kam.CameraType = Enum.CameraType.Scriptable
					s.oddanaKamera += 1
				end
				kam.CFrame = cf
				kam.Focus = cf * CFrame.new(0, 0, -10)
				kam.FieldOfView = if surowy then fov else s.m.Kot.katUjecia(fov, s.kino)
				rysujBlysk(s)
				napisy(t)
				if s.t >= F.SKIP_OD then
					przyciskSkip(s)
				end
			end
			reszta = math.clamp(t - u.s, 0, 0.1)
			pocz += u.s
			napisy(nil)
			uj.koniec(s)
			otwarte = nil
		end
	end, function(e)
		if e == "FilmPominiety" then
			return e
		end
		return debug.traceback(tostring(e))
	end)
	if not ok then
		if blad == "FilmPominiety" then
			wynik = "pominiety"
		else
			wynik = "blad"
			warn("[FilmWstepu] " .. tostring(blad))
		end
	end
	-- sprzątanie: każde osobno, żeby błąd jednego nie zostawił gracza bez kamery
	local function bezpiecznie(f: () -> ())
		local o, e = pcall(f)
		if not o then
			warn("[FilmWstepu] sprzątanie: " .. tostring(e))
		end
	end
	bezpiecznie(function()
		CAS:UnbindAction("FilmWstepuPomin")
	end)
	if otwarte then
		bezpiecznie(function()
			otwarte.koniec(s)
		end)
	end
	bezpiecznie(s.pokazWszystko)
	bezpiecznie(function()
		S.nastroj(nil)
	end)
	bezpiecznie(function()
		if s.ef then
			s.ef.koniec()
		end
	end)
	bezpiecznie(function()
		for _, d in s.snieg or {} do
			d.Enabled = true
		end
		for _, w in s.tabliczki or {} do
			w[1].MaxDistance = w[2]
		end
	end)
	bezpiecznie(function()
		kam.FieldOfView = s.fov0
		kam.CameraType = Enum.CameraType.Custom
		local h = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid")
		if h then
			kam.CameraSubject = h
		end
	end)
	bezpiecznie(function()
		if s.straz then
			s.straz:Disconnect()
		end
		if s.m.Kot then
			s.m.Kot.sterowanie(true)
			s.m.Kot.pokazGui(gui)
			s.m.Kot.kinoKoniec(s.kino)
		end
	end)
	-- przerwany film: krótkie wyjście z czerni zamiast skoku obrazu
	if s.biel then
		s.biel.BackgroundColor3 = Color3.new(0, 0, 0)
		s.biel.BackgroundTransparency = if wynik == "koniec" then 1 else 0
		if wynik ~= "koniec" then
			TweenService:Create(s.biel, TweenInfo.new(0.4), { BackgroundTransparency = 1 }):Play()
		end
	end
	-- po filmie ścieżka wybrzmiewa (po SKIP szybko cichnie), a muzyka miasteczka wraca
	if s.sciezka then
		local dl = if wynik == "koniec" then 1.6 else 0.4
		TweenService:Create(s.sciezka, TweenInfo.new(dl), { Volume = 0 }):Play()
		TweenService:Create(s.tlo.g, TweenInfo.new(dl + 0.8), { Volume = 1 }):Play()
		task.delay(dl + 0.9, function()
			for _, x in s.tlo.kto do
				x.Parent = SoundService
			end
			s.tlo.g:Destroy()
			s.sciezka:Stop()
		end)
	end
	for _, x in { s.kartka, s.folder } do
		x:Destroy()
	end
	F.zwolnij()
	task.delay(0.5, function()
		for _, x in { s.gui, s.zaslona } do
			if x then
				x:Destroy()
			end
		end
	end)
	biezacy = nil
	F.ostatnie = { wynik = wynik, braki = s.braki, oddanaKamera = s.oddanaKamera, blad = if ok then nil else blad }
	return wynik
end

return F
