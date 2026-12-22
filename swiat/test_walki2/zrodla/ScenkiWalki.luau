--[[
	ScenkiWalki — duże efekty umiejętności walki w stylu Candy Sky (22.12.2026, polecenie Pawła). Jedna umiejętność =
	jedna scenka z trzema fazami: „start” (zbieranie), „wypuszczenie” (strzał, rzut) i „trafienie” (szczyt i gaśnięcie).
	Odtwarzacz woła fx:scenka(nazwa, faza, k); nazwę wskazuje pole `scenka` we wpisie Choreografie.

	Zasady: same bryły (bez wgrywania grafik i bez cząsteczek), więc wszystko liczy się w CZASIE SCENY: zatrzymanie
	klatki, zwolnienie krytyka i tempo ×2 / ×4 działają na każdy kawałek. Bez kolczastych gwiazdek. Kłęby kurczą się
	do zera zamiast robić się przezroczyste (komiksowy kształt, tanie na telefonie). Bryły wracają do puli
	(fx.pulaBryl, sprząta ją fx:wyczysc). Efekt na szczycie zostawia widoczną sylwetkę celu.

	k (kontekst fazy): A, D = aktorzy (atakujący, cel); kier = poziomy kierunek A → D; punkt = miejsce trafienia na
	powierzchni celu; ziemia = punkt ziemi pod celem; s = skala celu (1 = kot); krytyk; unik; czas = sekundy sceny od tej
	fazy do trafienia („start”) albo lotu („wypuszczenie”); doskok = ile sekund przed trafieniem rusza doskok.
	Użycie: require(ScenkiWalki).zarejestruj(Efekty3D)
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
local los = Random.new()
local rad = math.rad

local function hex(h: string): Color3
	return Color3.fromHex(h)
end
local function paleta(t: { string }): { Color3 }
	local w = {}
	for i, h in t do
		w[i] = hex(h)
	end
	return w
end

local NEON = Enum.Material.Neon
local GLADKI = Enum.Material.SmoothPlastic
local OGIEN = paleta({ "#FFF6C8", "#FFD028", "#FF8A1A", "#F0402A", "#6B2A52" })
-- barwy kłębów i płomieni na materiale Neon: płaski kolor bez połysku (komiks), dlatego ciemniejsze niż OGIEN —
-- jasne barwy Neon w świetle gry wybiela, a gładki plastik błyszczy jak balon
local PLOMIEN = paleta({ "#FFB814", "#F0780F", "#DE3F17", "#9C2338", "#5A1F48" })
local ISKRY_OGNIA = paleta({ "#FFD028", "#FF8A1A", "#F0402A" })
local TRUCIZNA = paleta({ "#E6FF7A", "#8CEB22", "#3DB53A", "#9A3BD6" })
local GAZ = paleta({ "#A8E022", "#62C418", "#9A3BD6", "#6A2496" })
local STAL = paleta({ "#FFE9A8", "#F59A12", "#E5361F", "#A81C38" })
local BURSZTYN = hex("#F08A12") -- złoto na Neon: jaśniejsze wybiela się w świetle gry
local KURZ = paleta({ "#E2CB9C", "#CDB07C", "#B8965F" })
local SKALA = paleta({ "#A98C66", "#8A6E4E", "#C4A97F" })

------------------------------------------------------------------ krzywe
local function gladko(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function wybicie(x: number): number -- szybki start, długie hamowanie
	x = math.clamp(x, 0, 1)
	return 1 - (1 - x) ^ 4
end
local function sprezyscie(x: number): number -- wyrastanie z przestrzeleniem
	x = math.clamp(x, 0, 1)
	return 1 + 2.4 * (x - 1) ^ 3 + 1.4 * (x - 1) ^ 2
end
local function zPalety(p: { Color3 }, u: number): Color3
	local x = math.clamp(u, 0, 1) * (#p - 1)
	local i = math.min(math.floor(x) + 1, #p - 1)
	return p[i]:Lerp(p[i + 1], x - (i - 1))
end
local function r(a: number, b: number): number
	return los:NextNumber(a, b)
end

------------------------------------------------------------------ pula brył
-- kształt: "kula", "blok", "walec", "elipsa" (kula o trzech różnych wymiarach)
local function wez(fx, ksztalt: string, kolor: Color3, mat: Enum.Material?): BasePart
	fx.pulaBryl = fx.pulaBryl or {}
	local pula = fx.pulaBryl[ksztalt]
	if not pula then
		pula = {}
		fx.pulaBryl[ksztalt] = pula
	end
	local p = table.remove(pula)
	if not p then
		p = fx:czesc({ Name = "Scenka_" .. ksztalt, Size = Vector3.one * 0.05 })
		if ksztalt == "kula" then
			p.Shape = Enum.PartType.Ball
		elseif ksztalt == "walec" then
			p.Shape = Enum.PartType.Cylinder
		elseif ksztalt == "elipsa" then
			fx:nowa("SpecialMesh", { MeshType = Enum.MeshType.Sphere }, p)
		end
	end
	p.Color = kolor
	p.Material = mat or GLADKI
	p.Transparency = 1 -- pokazuje ją dopiero pierwszy krok efektu
	return p
end
local function oddaj(fx, ksztalt: string, p: BasePart)
	p.Transparency = 1
	p.Size = Vector3.one * 0.05
	table.insert(fx.pulaBryl[ksztalt], p)
end

-- wywołanie po t sekundach sceny
local function po(fx, t: number, f: () -> ())
	local wiek = 0
	return fx:dodaj({ krok = function(_, d)
		wiek += d
		if wiek >= t then
			f()
			return false
		end
		return true
	end })
end

------------------------------------------------------------------ cegiełki
--[[ Kłęby: komiksowe kule, które pęcznieją (pierwsze 22% życia), a potem kurczą się do zera i zmieniają kolor według
	palety. lista: { poz, v, r = promień, zycie, opoz?, paleta?, neon? = do jakiej części życia świeci }. ]]
local function kleby(fx, lista, hamowanie: number?, unoszenie: number?)
	local h, g = hamowanie or 3.5, unoszenie or 0
	for _, k in lista do
		k.p = wez(fx, "kula", k.paleta[1], if k.neon then NEON else GLADKI)
		k.wiek = -(k.opoz or 0)
	end
	return fx:dodaj({
		krok = function(_, d)
			local zyje = false
			for _, k in lista do
				if k.p then
					k.wiek += d
					local u = k.wiek / k.zycie
					if u >= 1 then
						oddaj(fx, "kula", k.p)
						k.p = nil
					else
						zyje = true
						if u >= 0 then
							k.v = k.v * math.exp(-h * d) + Vector3.new(0, g * d, 0)
							k.poz += k.v * d
							local w = if u < 0.22 then 0.35 + 0.65 * wybicie(u / 0.22) else 1 - ((u - 0.22) / 0.78) ^ 2.2
							k.p.Size = Vector3.one * math.max(k.r * 2 * w, 0.05)
							k.p.CFrame = CFrame.new(k.poz)
							k.p.Color = zPalety(k.paleta, u)
							k.p.Transparency = 0
							if k.neon and u > k.neon then
								k.neon = nil
								k.p.Material = GLADKI
							end
						end
					end
				end
			end
			return zyje
		end,
		zniszcz = function()
			for _, k in lista do
				if k.p then
					oddaj(fx, "kula", k.p)
					k.p = nil
				end
			end
		end,
	})
end

--[[ Odłamki lecą w stożku wokół `kier` (rozrzut 0…1), koziołkują, raz odbijają się od ziemi i kurczą.
	dlugie = podłużne drzazgi ustawione wzdłuż lotu. ]]
local function odlamki(fx, poz: Vector3, kier: Vector3, rozrzut: number, kolory: { Color3 }, ile: number, predkosc: number, rozmiar: number,
	czas: number, podloga: number, dlugie: boolean?, mat: Enum.Material?)
	local lista = {}
	for i = 1, ile do
		local k = kier + Vector3.new(r(-1, 1), r(-0.6, 1), r(-1, 1)) * rozrzut
		local s = rozmiar * r(0.6, 1.2)
		lista[i] = { p = wez(fx, "blok", kolory[(i - 1) % #kolory + 1], mat), poz = poz, v = k.Unit * predkosc * r(0.55, 1.15),
			w = if dlugie then Vector3.new(s * 0.3, s * 0.3, s * 1.9) else Vector3.new(s, s * 0.7, s * 0.85),
			obr = CFrame.Angles(r(0, 6), r(0, 6), 0), kr = CFrame.Angles(r(-0.3, 0.3), r(-0.3, 0.3), r(-0.2, 0.2)), z = czas * r(0.7, 1) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= czas then
				return false
			end
			for _, o in lista do
				local u = math.min(wiek / o.z, 1)
				o.v += Vector3.new(0, -42 * d, 0)
				o.poz += o.v * d
				if o.poz.Y < podloga + 0.1 and o.v.Y < 0 then
					o.poz = Vector3.new(o.poz.X, podloga + 0.1, o.poz.Z)
					o.v = Vector3.new(o.v.X * 0.5, -o.v.Y * 0.35, o.v.Z * 0.5)
				end
				o.p.Size = o.w * math.max(1 - u ^ 3, 0.04)
				if dlugie then
					o.p.CFrame = CFrame.lookAt(o.poz, o.poz + o.v)
				else
					o.obr *= o.kr
					o.p.CFrame = CFrame.new(o.poz) * o.obr
				end
				o.p.Transparency = if u >= 1 then 1 else 0
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				oddaj(fx, "blok", o.p)
			end
		end,
	})
end

--[[ Pierścień z odcinków w płaszczyźnie prostopadłej do osi Z podanego CFrame; rośnie od r0 do r1 i cienieje do zera.
	cf może być funkcją (pierścień jedzie za punktem albo patrzy w kamerę). ]]
local function pierscien(fx, cf: any, kolor: Color3, r0: number, r1: number, czas: number, opoz: number, grubosc: number, mat: Enum.Material?)
	local N = 18
	local seg = {}
	for i = 1, N do
		seg[i] = wez(fx, "blok", kolor, mat or NEON)
	end
	local wiek = -opoz
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek < 0 then
				return true
			end
			local u = wiek / czas
			if u >= 1 then
				return false
			end
			local R = r0 + (r1 - r0) * wybicie(u)
			local g = grubosc * (1 - u * u)
			local dl = 2 * math.pi * R / N * 1.08
			local baza = if type(cf) == "function" then cf() else cf
			for i, p in seg do
				p.Size = Vector3.new(dl, math.max(g, 0.05), 0.12)
				p.CFrame = baza * CFrame.Angles(0, 0, (i - 1) / N * 2 * math.pi) * CFrame.new(0, R, 0)
				p.Transparency = 0
			end
			return true
		end,
		zniszcz = function()
			for _, p in seg do
				oddaj(fx, "blok", p)
			end
		end,
	})
end
local function naZiemi(poz: Vector3): CFrame
	return CFrame.new(poz + Vector3.new(0, 0.12, 0)) * CFrame.Angles(rad(90), 0, 0)
end
-- ustawienie przodem do kamery w punkcie, wysunięte o `blizej` studów ku niej (żeby bryła celu go nie zakryła)
local function doKamery(poz: Vector3, blizej: number): CFrame
	local kam = workspace.CurrentCamera
	local v = kam.CFrame.Position - poz
	local p = poz + v.Unit * math.min(blizej, v.Magnitude * 0.4)
	return CFrame.lookAt(p, kam.CFrame.Position)
end

--[[ Sierp zamachu: trzy warstwy (ciemny brzeg, kolor, jasny rdzeń) na łuku. Głowa sierpa biegnie po łuku przez `czas`
	(trafia w chwili, gdy mija kierunek +X układu), ogon ją dogania. cf() = środek łuku: X = do celu, Y = bok zamachu,
	Z = oś obrotu. Po zamachu sierp leci `wylot` studów wzdłuż X i cienieje. ]]
local function sierp(fx, cf: () -> CFrame, R: number, szer: number, katOd: number, katDo: number, czas: number, gasnie: number, wylot: number, kolory: { Color3 })
	local WARSTWY = { { n = 18, w = 1, r = 1, gr = 0.1, k = kolory[3], m = NEON }, { n = 18, w = 0.62, r = 0.975, gr = 0.16, k = kolory[2], m = NEON },
		{ n = 14, w = 0.24, r = 0.955, gr = 0.22, k = kolory[1], m = NEON } }
	local seg = {}
	for _, w in WARSTWY do
		for i = 1, w.n do
			table.insert(seg, { p = wez(fx, "blok", w.k, w.m), w = w, x = (i - 0.5) / w.n })
		end
	end
	local wiek = 0
	local stoi = nil
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= czas + gasnie then
				return false
			end
			local u = math.min(wiek / czas, 1)
			local z = math.clamp((wiek - czas) / gasnie, 0, 1)
			local glowa = katOd + (katDo - katOd) * (1 - (1 - u) ^ 2)
			local ogon = katOd + (katDo - katOd) * (0.34 * gladko((wiek - czas * 0.35) / (czas * 0.9)) + 0.44 * z)
			local baza = stoi or cf()
			if u >= 1 and not stoi then
				stoi = baza
			end
			baza *= CFrame.new(wylot * wybicie(z * 0.8), 0, 0)
			local Rt = R * (1 + 0.22 * wybicie(z))
			local luk = math.max(glowa - ogon, 0.02)
			for _, s in seg do
				local ksztalt = math.sin(math.pi * s.x ^ 1.5) ^ 0.8 -- najszerszy bliżej głowy, ostre końce
				local g = szer * s.w.w * ksztalt * (1 - z ^ 1.6)
				local kat = ogon + luk * s.x
				local rr = Rt * s.w.r - g / 2
				s.p.Size = Vector3.new(math.max(g, 0.05), luk * Rt / s.w.n * 1.12, s.w.gr)
				s.p.CFrame = baza * CFrame.Angles(0, 0, kat) * CFrame.new(rr, 0, 0)
				s.p.Transparency = if g < 0.06 then 1 else 0
			end
			return true
		end,
		zniszcz = function()
			for _, s in seg do
				oddaj(fx, "blok", s.p)
			end
		end,
	})
end

-- ślad cięcia na celu: smukła soczewka przodem do kamery; otwiera się w 0,04 s, trzyma i zamyka
local function slad(fx, poz: Vector3, kat: number, dlug: number, szer: number, opoz: number, kolory: { Color3 })
	local w = {}
	for i, q in { { 1, kolory[3], NEON, 0 }, { 0.6, kolory[2], NEON, 0.12 }, { 0.24, kolory[1], NEON, 0.24 } } do
		w[i] = { p = wez(fx, "elipsa", q[2], q[3]), k = q[1], z = q[4] }
	end
	local wiek = -opoz
	local cf = nil
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek < 0 then
				return true
			end
			cf = cf or doKamery(poz, 2.2)
			local otw = wybicie(wiek / 0.05)
			local zam = math.clamp((wiek - 0.12) / 0.2, 0, 1)
			if zam >= 1 then
				return false
			end
			for _, q in w do
				q.p.Size = Vector3.new(math.max(szer * q.k * otw * (1 - zam * zam), 0.05), dlug * (0.6 + 0.4 * otw + 0.25 * zam) * (0.7 + 0.3 * q.k), 0.12)
				q.p.CFrame = cf * CFrame.new(0, 0, -q.z) * CFrame.Angles(0, 0, kat)
				q.p.Transparency = 0
			end
			return true
		end,
		zniszcz = function()
			for _, q in w do
				oddaj(fx, "elipsa", q.p)
			end
		end,
	})
end

-- zbieranie: krople albo iskry lecą spiralą do punktu (funkcja), coraz gęściej; ostatnie dolatują tuż przed końcem
local function zbieranie(fx, punkt: () -> Vector3, kolory: { Color3 }, ile: number, promien: number, czas: number, rozmiar: number)
	local lista = {}
	for i = 1, ile do
		local x = (i - 1) / ile
		lista[i] = { p = wez(fx, "kula", kolory[(i - 1) % #kolory + 1], NEON), start = czas * 0.62 * (1 - (1 - x) ^ 1.6), kat = i * 2.4,
			y = r(-0.7, 0.9), rr = promien * r(0.75, 1.1), s = rozmiar * r(0.7, 1.2) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= czas then
				return false
			end
			local c = punkt()
			for _, o in lista do
				local u = math.clamp((wiek - o.start) / (czas * 0.36), 0, 1)
				local R = o.rr * (1 - u * u)
				local kat = o.kat + u * 3.2
				o.p.Size = Vector3.one * math.max(o.s * (1 - 0.55 * u) * math.min(1, u * 5), 0.05)
				o.p.CFrame = CFrame.new(c + Vector3.new(math.cos(kat) * R, o.y * R, math.sin(kat) * R))
				o.p.Transparency = if u <= 0 or u >= 1 then 1 else 0
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				oddaj(fx, "kula", o.p)
			end
		end,
	})
end

-- smugi pędu: smukłe elipsy zostają za biegnącym aktorem
local function smugiPedu(fx, A, kier: Vector3, czas: number, kolory: { Color3 })
	local h = A.wpis.wysokosc
	local bok = kier:Cross(Vector3.yAxis)
	local lista = {}
	for i = 1, 6 do
		lista[i] = { p = wez(fx, "elipsa", kolory[(i - 1) % #kolory + 1], NEON), y = h * (0.12 + 0.14 * i), b = r(-0.9, 0.9), opoz = i * 0.018, dl = r(2.4, 4.2) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / (czas + 0.1)
			if u >= 1 then
				return false
			end
			local ziemia = A:cfZiemi().Position
			local g = math.sin(math.pi * math.clamp(u, 0, 1))
			for _, o in lista do
				local c = ziemia - kier * (1.3 + o.dl * 0.5 * g) + bok * o.b + Vector3.new(0, o.y, 0)
				o.p.Size = Vector3.new(0.1 + 0.07 * g, 0.1 + 0.07 * g, math.max(o.dl * g, 0.05))
				o.p.CFrame = CFrame.lookAt(c, c + kier)
				o.p.Transparency = if wiek < o.opoz then 1 else 0
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				oddaj(fx, "elipsa", o.p)
			end
		end,
	})
end

-- kurz spod stóp: niskie kłęby na boki i w tył
local function kurz(fx, ziemia: Vector3, kier: Vector3, ile: number, s: number, predkosc: number)
	local lista = {}
	for i = 1, ile do
		local kat = (i / ile) * 2 * math.pi + r(-0.3, 0.3)
		local v = Vector3.new(math.cos(kat), 0.18, math.sin(kat)) * predkosc * r(0.6, 1.1) + kier * predkosc * 0.5
		lista[i] = { poz = ziemia + Vector3.new(0, 0.3 * s, 0), v = v, r = r(0.38, 0.72) * s, zycie = r(0.38, 0.62), paleta = KURZ }
	end
	return kleby(fx, lista, 4.5, 1.5)
end

-- pęknięcia ziemi: łamane rysy biegną od punktu, świecą w środku i gasną
local function pekniecia(fx, ziemia: Vector3, kier: Vector3, ile: number, dlug: number, swiatlo: Color3, rozwarcie: number)
	local seg = {}
	for i = 1, ile do
		local kat = if ile > 1 then ((i - 1) / (ile - 1) - 0.5) * rozwarcie else 0
		local k = (CFrame.Angles(0, kat, 0) * CFrame.new(kier)).Position
		local p0 = ziemia + Vector3.new(0, 0.06, 0)
		for j = 1, 3 do
			local kk = (CFrame.Angles(0, r(-0.5, 0.5), 0) * CFrame.new(k)).Position
			local l = dlug / 3 * r(0.8, 1.2)
			local p1 = p0 + kk * l
			local sz = 0.6 * (1 - (j - 1) * 0.28)
			table.insert(seg, { p = wez(fx, "blok", hex("#4A3423"), GLADKI), q = wez(fx, "blok", swiatlo, NEON), a = p0, b = p1, sz = sz, opoz = (j - 1) * 0.035 })
			p0 = p1
		end
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= 1.3 then
				return false
			end
			for _, o in seg do
				local u = wybicie((wiek - o.opoz) / 0.09)
				local z = gladko((wiek - 0.75) / 0.5)
				local dl = math.max((o.b - o.a).Magnitude * u, 0.05)
				local cf = CFrame.lookAt(o.a, o.b) * CFrame.new(0, 0, -dl / 2)
				o.p.Size = Vector3.new(math.max(o.sz * (1 - z), 0.05), 0.06, dl)
				o.p.CFrame = cf
				o.p.Transparency = if u <= 0 or z >= 1 then 1 else 0
				local j = 1 - gladko((wiek - 0.1) / 0.4)
				o.q.Size = Vector3.new(math.max(o.sz * 0.5 * j, 0.05), 0.09, dl)
				o.q.CFrame = cf
				o.q.Transparency = if u <= 0 or j <= 0.02 then 1 else 0
			end
			return true
		end,
		zniszcz = function()
			for _, o in seg do
				oddaj(fx, "blok", o.p)
				oddaj(fx, "blok", o.q)
			end
		end,
	})
end

-- błysk całej postaci w chwili ciosu (Highlight na modelu, 0,08–0,12 s sceny)
local function blysk(fx, aktor, kolor: Color3, czas: number)
	local h = fx:nowa("Highlight", { FillColor = kolor, FillTransparency = 0.4, OutlineTransparency = 1, DepthMode = Enum.HighlightDepthMode.Occluded }, aktor.model)
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			h.FillTransparency = 0.4 + 0.6 * math.clamp(wiek / czas, 0, 1) ^ 2
			return wiek < czas
		end,
		zniszcz = function()
			h:Destroy()
		end,
	})
end

local function lampka(fx, poz: Vector3, kolor: Color3, zasieg: number, jasnosc: number, czas: number)
	local p = fx:czesc({ Name = "ScenkaLampka", Size = Vector3.one * 0.05, Transparency = 1, CFrame = CFrame.new(poz) })
	local l = fx:nowa("PointLight", { Color = kolor, Range = zasieg, Brightness = jasnosc, Shadows = false }, p)
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			l.Brightness = jasnosc * math.max(1 - wiek / czas, 0) ^ 2
			return wiek < czas
		end,
		zniszcz = function()
			p:Destroy()
		end,
	})
end

-- jeden kreskówkowy płomień: pękaty czerwono-pomarańczowy spód, wygięty czubek i żółty środek wysunięty ku kamerze.
-- p = { spód, czubek, środek } (elipsy z plomienWez); h = wysokość, w = szerokość, wiatr = wychylenie czubka
local function plomienWez(fx)
	return { wez(fx, "elipsa", PLOMIEN[3], NEON), wez(fx, "elipsa", PLOMIEN[3], NEON), wez(fx, "elipsa", PLOMIEN[1], NEON) }
end
local function plomienUstaw(p, dol: Vector3, h: number, w: number, wiatr: Vector3)
	if h < 0.12 then
		for _, b in p do
			b.Transparency = 1
		end
		return
	end
	local v = (workspace.CurrentCamera.CFrame.Position - dol) * Vector3.new(1, 0, 1)
	local kuKamerze = if v.Magnitude > 0.1 then v.Unit else Vector3.zAxis
	p[1].Size = Vector3.new(w, h * 0.72, w)
	p[1].CFrame = CFrame.new(dol + Vector3.new(0, h * 0.34, 0))
	p[2].Size = Vector3.new(w * 0.5, h * 0.8, w * 0.5)
	p[2].CFrame = CFrame.new(dol + Vector3.new(0, h * 0.69, 0) + wiatr)
	p[3].Size = Vector3.new(w * 0.56, h * 0.62, w * 0.56)
	p[3].CFrame = CFrame.new(dol + Vector3.new(0, h * 0.31, 0) + wiatr * 0.2 + kuKamerze * w * 0.28)
	for _, b in p do
		b.Transparency = 0
	end
end
local function plomienOddaj(fx, p)
	for _, b in p do
		oddaj(fx, "elipsa", b)
	end
end

-- wieniec płomieni na ziemi: wyskakują falą, chwieją się i opadają
local function jezyki(fx, ziemia: Vector3, ile: number, promien: number, wys: number, czas: number)
	local lista = {}
	for i = 1, ile do
		local kat = i / ile * 2 * math.pi + r(-0.15, 0.15)
		lista[i] = { p = plomienWez(fx), k = Vector3.new(math.cos(kat), 0, math.sin(kat)), h = wys * r(0.7, 1.25), opoz = r(0, 0.1), f = i * 2.1 }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= czas + 0.1 then
				return false
			end
			for _, o in lista do
				local u = math.clamp((wiek - o.opoz) / czas, 0, 1)
				local w = if u < 0.25 then sprezyscie(u / 0.25) else 1 - ((u - 0.25) / 0.75) ^ 2
				local c = ziemia + o.k * promien * (0.4 + 0.6 * wybicie(u * 1.3))
				plomienUstaw(o.p, c, o.h * w, o.h * 0.5 * (0.5 + 0.5 * w), o.k * (0.16 * o.h * math.sin(wiek * 17 + o.f)))
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				plomienOddaj(fx, o.p)
			end
		end,
	})
end

-- płaska plama na ziemi (osmalenie, kałuża jadu): rośnie, trwa i kurczy się
local function plama(fx, ziemia: Vector3, promien: number, kolor: Color3, srodek: Color3, trwa: number)
	local a, b = wez(fx, "walec", kolor, GLADKI), wez(fx, "walec", srodek, NEON)
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= trwa + 0.35 then
				return false
			end
			local w = wybicie(wiek / 0.18) * (1 - gladko((wiek - trwa) / 0.35))
			local j = 1 - gladko((wiek - 0.15) / 0.5)
			local cf = CFrame.new(ziemia + Vector3.new(0, 0.05, 0)) * CFrame.Angles(0, 0, rad(90))
			a.Size = Vector3.new(0.06, math.max(promien * 2 * w, 0.05), math.max(promien * 2 * w, 0.05))
			a.CFrame = cf
			a.Transparency = 0.12
			b.Size = Vector3.new(0.09, math.max(promien * 1.5 * w * j, 0.05), math.max(promien * 1.5 * w * j, 0.05))
			b.CFrame = cf
			b.Transparency = if j <= 0.03 then 1 else 0.1
			return true
		end,
		zniszcz = function()
			oddaj(fx, "walec", a)
			oddaj(fx, "walec", b)
		end,
	})
end

-- układ zamachu z góry w dół (dla sierpa): X = do celu, Y = w dół; górna połowa łuku wychylona ku kamerze, a cały łuk
-- stoi 2,2 studa przed celem (inaczej chowa się w potworze i pod ziemią)
local function srodekZamachu(A, kier: Vector3): () -> CFrame
	return function()
		local a = A:cfZiemi().Position + Vector3.new(0, A.wpis.wysokosc * 0.62, 0)
		local w = (workspace.CurrentCamera.CFrame.Position - a) * Vector3.new(1, 0, 1)
		local boczny = w - kier * w:Dot(kier)
		boczny = if boczny.Magnitude > 1e-3 then boczny.Unit else kier:Cross(Vector3.yAxis)
		local bok = (Vector3.yAxis * -0.82 - boczny * 0.57).Unit
		return CFrame.fromMatrix(a + boczny * 2.2, kier, bok, kier:Cross(bok))
	end
end

------------------------------------------------------------------ scenki
local Scenki = {}
M.SCENKI = Scenki

-- Potężne cięcie (Wojownik): iskry zbierają się na ostrzu → doskok z kurzem i smugami → wielki sierp przechodzi przez
-- cel → ślad cięcia, drzazgi, pęknięta ziemia; sierp leci dalej za plecy celu. Krytyk: drugie cięcie na krzyż.
Scenki.ciecie = {
	start = function(fx, k)
		local A, D, kier = k.A, k.D, k.kier
		local zbiera = math.max(0.15, k.czas - k.doskok)
		zbieranie(fx, function()
			local b = A:punkt("Bron")
			return if b then b.Position else A:cfZiemi().Position + Vector3.new(0, 3, 0)
		end, { STAL[1], STAL[2], STAL[3] }, 14, 2.6, zbiera + 0.1, 0.34)
		po(fx, math.max(0, k.czas - k.doskok), function()
			kurz(fx, A:cfZiemi().Position, kier * -1, 7, 1, 7)
			smugiPedu(fx, A, kier, k.doskok * 0.8, { STAL[1], STAL[2] })
		end)
		local zamach = 0.13
		po(fx, math.max(0, k.czas - zamach), function()
			local dal = (D:cfZiemi().Position - A:cfZiemi().Position).Magnitude
			local R = math.clamp(dal * 0.55 + 2.4, 4.6, 7)
			sierp(fx, srodekZamachu(A, kier), R, 3.0 * (if k.krytyk then 1.25 else 1), rad(-170), rad(34), zamach + 0.03, 0.36, if k.unik then 1 else 4.5, STAL)
		end)
	end,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		blysk(fx, k.D, STAL[2], 0.07)
		slad(fx, p, rad(-38), 5.6 * s, 1.15 * s, 0, STAL)
		if k.krytyk then
			slad(fx, p, rad(40), 6.8 * s, 0.95 * s, 0.07, STAL)
		end
		odlamki(fx, p, k.kier + Vector3.new(0, 0.5, 0), 0.75, { STAL[1], STAL[2], STAL[3] }, 14, 26, 0.62 * s, 0.6, k.ziemia.Y, true, NEON)
		pekniecia(fx, k.ziemia - k.kier * 1.2 * s, k.kier, 8, 5.2 * s, STAL[2], rad(315))
		odlamki(fx, k.ziemia, Vector3.yAxis, 0.6, SKALA, 8, 15, 0.7 * s, 0.75, k.ziemia.Y)
		kurz(fx, k.ziemia, k.kier, 9, 1.15 * s, 9)
	end,
}

-- Zatruta strzała (Zwiadowca): krople jadu ściągają się na grot i puchną w bańkę → strzał z pierścieniami → strzała
-- z dwiema spiralami kropel → chlust w koronę, kłęby gazu, kałuża i bańka-czaszka, która pęka.
Scenki.zatruta_strzala = {
	start = function(fx, k)
		local A = k.A
		local function grot(): Vector3
			local g = A:punkt("Pocisk")
			return (if g then g.Position else A:cfZiemi().Position + Vector3.new(0, 3, 0)) + k.kier * 0.5
		end
		zbieranie(fx, grot, { TRUCIZNA[1], TRUCIZNA[2], TRUCIZNA[4] }, 14, 2.4, k.czas, 0.4)
		local b, o = wez(fx, "kula", TRUCIZNA[2], NEON), wez(fx, "kula", TRUCIZNA[4], GLADKI)
		local wiek = 0
		fx:dodaj({
			krok = function(_, d)
				wiek += d
				local u = wiek / k.czas
				if u >= 1 then
					return false
				end
				local w = 0.9 * gladko(u * 1.1) * (1 + 0.12 * math.sin(wiek * 30))
				local cf = CFrame.new(grot())
				b.Size = Vector3.one * math.max(w * 0.7, 0.05)
				b.CFrame = cf
				b.Transparency = 0
				o.Size = Vector3.one * math.max(w * 1.25, 0.05)
				o.CFrame = cf
				o.Transparency = 0.55
				return true
			end,
			zniszcz = function()
				oddaj(fx, "kula", b)
				oddaj(fx, "kula", o)
			end,
		})
	end,
	wypuszczenie = function(fx, k)
		local cf = CFrame.lookAt(k.od, k.punkt)
		pierscien(fx, cf * CFrame.new(0, 0, -0.6), TRUCIZNA[2], 0.3, 2.0, 0.28, 0, 0.28, GLADKI)
		pierscien(fx, cf * CFrame.new(0, 0, -1.9), TRUCIZNA[4], 0.2, 1.3, 0.26, 0.05, 0.26)
		local lista = {}
		for i = 1, 7 do
			local v = (cf * CFrame.Angles(0, 0, i / 7 * 6.28) * CFrame.new(0, 5, 4)).Position - cf.Position
			lista[i] = { poz = k.od, v = v * r(0.8, 1.2), r = r(0.25, 0.42), zycie = r(0.26, 0.4), paleta = GAZ, neon = 0.4 }
		end
		kleby(fx, lista, 5, 0)
	end,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		local przod = k.kier * -1
		blysk(fx, k.D, TRUCIZNA[2], 0.07)
		pierscien(fx, doKamery(p, 1.6), GAZ[2], 0.4 * s, 2.7 * s, 0.3, 0, 0.3 * s)
		pierscien(fx, doKamery(p, 1.2), TRUCIZNA[4], 0.3 * s, 3.5 * s, 0.4, 0.05, 0.2 * s)
		-- chlust: krople w koronę, ku kamerze i strzelcowi, opadają na ziemię
		local krople = {}
		for i = 1, 13 do
			local kat = i / 13 * 2 * math.pi
			local v = (przod * 0.55 + Vector3.yAxis * (0.75 + 0.5 * math.sin(kat)) + przod:Cross(Vector3.yAxis) * math.cos(kat)) * 11 * r(0.7, 1.15)
			krople[i] = { poz = p + przod * 0.3, v = v, r = r(0.24, 0.5) * s, zycie = r(0.5, 0.75), paleta = { TRUCIZNA[1], TRUCIZNA[2], TRUCIZNA[3] } }
		end
		kleby(fx, krople, 0.4, -36)
		-- gaz: duże kłęby po bokach trafienia, fiolet od spodu — twarz celu zostaje odsłonięta
		local gaz = {}
		for i = 1, 9 do
			local kat = i / 9 * 2 * math.pi
			local v = (przod:Cross(Vector3.yAxis) * math.cos(kat) + Vector3.yAxis * math.sin(kat) * 0.7 + przod * 0.5) * 6
			gaz[i] = { poz = p + v * 0.09 * s, v = v * r(0.8, 1.2), r = r(0.6, 1.0) * s, zycie = r(0.5, 0.85), opoz = 0.03 + i * 0.008, paleta = if i % 3 == 0 then { GAZ[3], GAZ[4] } else GAZ }
		end
		kleby(fx, gaz, 4, 3)
		plama(fx, k.ziemia - k.kier * 0.9 * s, 1.9 * s, TRUCIZNA[3], TRUCIZNA[2], 1.1)
		M.czaszka(fx, p + przod * 0.8 * s, 0.95 * s)
	end,
}

-- bańka-czaszka: wypływa z gazu, kiwa się i pęka w krople
function M.czaszka(fx, poz: Vector3, s: number)
	local BRYLY = { -- { kształt, środek, wymiar, kolor }; przód czaszki to −Z (do kamery)
		{ "elipsa", Vector3.new(0, 0.12, 0), Vector3.new(1.5, 1.35, 1.2), TRUCIZNA[1] },
		{ "blok", Vector3.new(0, -0.62, -0.08), Vector3.new(0.82, 0.42, 0.7), TRUCIZNA[1] },
		{ "elipsa", Vector3.new(-0.34, 0.05, -0.5), Vector3.new(0.46, 0.52, 0.3), GAZ[4] },
		{ "elipsa", Vector3.new(0.34, 0.05, -0.5), Vector3.new(0.46, 0.52, 0.3), GAZ[4] },
		{ "elipsa", Vector3.new(0, -0.28, -0.55), Vector3.new(0.2, 0.2, 0.2), GAZ[4] },
		{ "blok", Vector3.new(-0.14, -0.66, -0.42), Vector3.new(0.07, 0.32, 0.1), GAZ[4] },
		{ "blok", Vector3.new(0.14, -0.66, -0.42), Vector3.new(0.07, 0.32, 0.1), GAZ[4] },
	}
	local cz = {}
	for i, b in BRYLY do
		cz[i] = { p = wez(fx, b[1], b[4], GLADKI), b = b }
	end
	local wiek = -0.12
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek < 0 then
				return true
			end
			local w = sprezyscie(wiek / 0.2) * s
			local y = 1.1 * s * wybicie(wiek / 0.9)
			local cf = doKamery(poz + Vector3.new(0, y, 0), 2.6) * CFrame.Angles(0, 0, 0.22 * math.sin(wiek * 9))
			if wiek >= 0.72 then
				local lista = {}
				for i = 1, 7 do
					local v = (cf * CFrame.Angles(0, 0, i / 7 * 6.28) * CFrame.new(0, 7, 0)).Position - cf.Position
					lista[i] = { poz = cf.Position + v * 0.07, v = v, r = r(0.16, 0.3) * s, zycie = 0.32, paleta = { TRUCIZNA[2], TRUCIZNA[3] } }
				end
				kleby(fx, lista, 4, -10)
				return false
			end
			for _, c in cz do
				c.p.Size = c.b[3] * math.max(w, 0.05)
				c.p.CFrame = cf * CFrame.new(c.b[2] * w)
				c.p.Transparency = 0
			end
			return true
		end,
		zniszcz = function()
			for _, c in cz do
				oddaj(fx, c.b[1], c.p)
			end
		end,
	})
end

-- Kula ognia (Mag): żar wiruje do kostura, kula puchnie → wyrzut z pierścieniem ognia → kula z językami i dymem →
-- wybuch z kłębów (krem → żółty → czerwień → śliwkowy dym), wieniec płomieni na ziemi, osmalenie.
Scenki.kula_ognia = {
	start = function(fx, k)
		local A = k.A
		local function koniec(): Vector3
			local g = A:punkt("Pocisk")
			return if g then g.Position else A:cfZiemi().Position + Vector3.new(0, 4, 0)
		end
		zbieranie(fx, koniec, { OGIEN[2], OGIEN[3], OGIEN[4] }, 18, 3.0, k.czas, 0.42)
		pierscien(fx, naZiemi(A:cfZiemi().Position), OGIEN[3], 0.6, 3.0, 0.5, 0.05, 0.4)
		local w1, w2, w3 = wez(fx, "kula", OGIEN[1], NEON), wez(fx, "kula", OGIEN[3], NEON), wez(fx, "kula", OGIEN[4], GLADKI)
		local wiek = 0
		fx:dodaj({
			krok = function(_, d)
				wiek += d
				local u = wiek / k.czas
				if u >= 1 then
					return false
				end
				local w = 1.5 * gladko(u) * (1 + 0.1 * math.sin(wiek * 34))
				local cf = CFrame.new(koniec())
				for i, p in { w1, w2, w3 } do
					p.Size = Vector3.one * math.max(w * (0.45 + 0.27 * i), 0.05)
					p.CFrame = cf
					p.Transparency = if i == 1 then 0 elseif i == 2 then 0.35 else 0.65
				end
				return true
			end,
			zniszcz = function()
				for _, p in { w1, w2, w3 } do
					oddaj(fx, "kula", p)
				end
			end,
		})
	end,
	wypuszczenie = function(fx, k)
		local cf = CFrame.lookAt(k.od, k.punkt)
		pierscien(fx, cf * CFrame.new(0, 0, -0.5), OGIEN[3], 0.5, 2.6, 0.3, 0, 0.4, GLADKI)
		pierscien(fx, cf * CFrame.new(0, 0, -1.6), OGIEN[4], 0.3, 1.8, 0.3, 0.05, 0.3, GLADKI)
		local lista = {}
		for i = 1, 8 do
			local v = (cf * CFrame.Angles(0, 0, i / 8 * 6.28) * CFrame.new(0, 6, 3)).Position - cf.Position
			lista[i] = { poz = k.od, v = v * r(0.8, 1.2), r = r(0.3, 0.55), zycie = r(0.28, 0.42), paleta = { PLOMIEN[1], PLOMIEN[2], PLOMIEN[5] }, neon = 0.5 }
		end
		kleby(fx, lista, 5, 2)
		kurz(fx, k.A:cfZiemi().Position, k.kier * -1, 6, 0.9, 6)
	end,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		local przod = k.kier * -1
		blysk(fx, k.D, OGIEN[3], 0.08)
		lampka(fx, p + przod * 1.5, OGIEN[3], 12, 2.2, 0.35)
		-- rdzeń: krótki i jasny; z przodu żółto-pomarańczowe kłęby, dookoła i z tyłu większe, czerwone, przechodzące w
		-- śliwkowy dym. Lecą na boki, żeby sylwetka celu szybko się odsłoniła.
		local bok = przod:Cross(Vector3.yAxis)
		local kl = { { poz = p + przod * 0.5, v = Vector3.zero, r = 1.25 * s, zycie = 0.16, paleta = { OGIEN[1], OGIEN[2] }, neon = 1 } }
		for i = 1, 7 do
			local kat = i / 7 * 2 * math.pi + r(-0.2, 0.2)
			local v = (bok * math.cos(kat) + Vector3.yAxis * math.sin(kat) + przod * 0.7) * 9 * r(0.8, 1.15)
			table.insert(kl, { poz = p + v * 0.05 * s, v = v, r = r(0.55, 0.95) * s, zycie = r(0.3, 0.46), paleta = { PLOMIEN[1], PLOMIEN[1], PLOMIEN[2] }, neon = 1 })
		end
		for i = 1, 11 do
			local kat = i / 11 * 2 * math.pi + r(-0.2, 0.2)
			local v = (bok * math.cos(kat) + Vector3.yAxis * (math.sin(kat) * 0.9 + 0.2) + przod * r(-0.3, 0.3)) * 17 * r(0.75, 1.15)
			table.insert(kl, { poz = p + v * 0.04 * s, v = v, r = r(0.75, 1.45) * s, zycie = r(0.4, 0.68), opoz = r(0, 0.05), paleta = { PLOMIEN[2], PLOMIEN[3], PLOMIEN[5], PLOMIEN[5] }, neon = 0.4 })
		end
		kleby(fx, kl, 5.5, 6)
		pierscien(fx, doKamery(p, 1.5), PLOMIEN[2], 0.8 * s, 4.4 * s, 0.26, 0, 0.32 * s)
		pierscien(fx, naZiemi(k.ziemia), OGIEN[3], 1.0 * s, 5.4 * s, 0.5, 0.05, 0.6 * s, GLADKI)
		jezyki(fx, k.ziemia, 9, 3.1 * s, 2.3 * s, 0.7)
		odlamki(fx, p, Vector3.yAxis * 0.7 + przod * 0.3, 1, ISKRY_OGNIA, 12, 22, 0.42 * s, 0.8, k.ziemia.Y, true, NEON)
		plama(fx, k.ziemia, 2.7 * s, hex("#4A2A32"), OGIEN[3], 1.2)
	end,
}

------------------------------------------------------------------ druga seria (22.12.2026, po „Mega dobre” Pawła)
local LOD = paleta({ "#EAFBFF", "#9ADFFA", "#3FA9EA", "#2C63C4" })
local LOD_JASNY = hex("#2C9BE0") -- Neon wybiela, więc ciemniejszy błękit
local ZLOTO = paleta({ "#FFE27A", "#F2A50C", "#C9720A" })
local WIATR = paleta({ "#D8FBFF", "#35C3E8", "#1C7FC2" })
local GLAZ = paleta({ "#7A828D", "#5F6873", "#8E969F" })
local METAL = paleta({ "#C3CEDC", "#8D9BB0", "#D99A4E" })

-- słupy wyrastające z ziemi w kręgu (skały, lód): pochylone na zewnątrz, z mniejszym jaśniejszym czubkiem
local function slupy(fx, ziemia: Vector3, ile: number, promien: number, wys: number, trwa: number, pochyl: number, kol: Color3, czubek: Color3, odKata: number?)
	local lista = {}
	for i = 1, ile do
		local kat = (odKata or 0) + i / ile * 2 * math.pi + r(-0.18, 0.18)
		local k = Vector3.new(math.cos(kat), 0, math.sin(kat))
		local h = wys * r(0.65, 1.25)
		lista[i] = { p = wez(fx, "blok", kol, GLADKI), q = wez(fx, "blok", czubek, GLADKI), h = h, w = h * r(0.3, 0.4), opoz = r(0, 0.07),
			cf = CFrame.new(ziemia + k * promien * r(0.85, 1.15)) * CFrame.fromAxisAngle(Vector3.yAxis:Cross(k), pochyl * r(0.7, 1.3)) * CFrame.Angles(0, r(0, 3), 0) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= trwa + 0.32 then
				return false
			end
			for _, o in lista do
				local u = (wiek - o.opoz) / 0.15
				local h = o.h * (if u <= 0 then 0 else sprezyscie(u)) * (1 - gladko((wiek - trwa) / 0.3))
				local t = if h < 0.08 then 1 else 0
				o.p.Size = Vector3.new(o.w, math.max(h, 0.05), o.w)
				o.p.CFrame = o.cf * CFrame.new(0, h / 2, 0)
				o.p.Transparency = t
				o.q.Size = Vector3.new(o.w * 0.6, math.max(h * 0.5, 0.05), o.w * 0.6)
				o.q.CFrame = o.cf * CFrame.new(0, h * 1.02, 0) * CFrame.Angles(0, 0.78, 0)
				o.q.Transparency = t
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				oddaj(fx, "blok", o.p)
				oddaj(fx, "blok", o.q)
			end
		end,
	})
end

-- snop światła: smukła elipsa od ziemi w górę, zwęża się do kreski
local function snop(fx, ziemia: Vector3, wys: number, szer: number, kol: Color3, rdzen: Color3, czas: number)
	local a, b = wez(fx, "elipsa", kol, NEON), wez(fx, "elipsa", rdzen, NEON)
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / czas
			if u >= 1 then
				return false
			end
			local w = szer * (1 - u * u) * (0.6 + 0.4 * wybicie(u * 5))
			local cf = CFrame.new(ziemia + Vector3.new(0, wys * 0.45, 0))
			a.Size = Vector3.new(math.max(w, 0.05), wys, math.max(w, 0.05))
			a.CFrame = cf
			a.Transparency = 0.45
			b.Size = Vector3.new(math.max(w * 0.4, 0.05), wys * 0.96, math.max(w * 0.4, 0.05))
			b.CFrame = cf
			b.Transparency = 0
			return true
		end,
		zniszcz = function()
			oddaj(fx, "elipsa", a)
			oddaj(fx, "elipsa", b)
		end,
	})
end

-- promienie w górę wokół postaci (moc, skupienie)
local function promienie(fx, A, ile: number, promien: number, wys: number, czas: number, kolory: { Color3 })
	local lista = {}
	for i = 1, ile do
		lista[i] = { p = wez(fx, "elipsa", kolory[(i - 1) % #kolory + 1], NEON), kat = i / ile * 6.283 + r(-0.2, 0.2), opoz = r(0, 0.35) * czas, l = wys * r(0.25, 0.45) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= czas then
				return false
			end
			local c = A:cfZiemi().Position
			for _, o in lista do
				local u = math.clamp((wiek - o.opoz) / (czas * 0.65), 0, 1)
				local g = math.sin(math.pi * u)
				o.p.Size = Vector3.new(0.05 + 0.13 * g, math.max(o.l * g, 0.05), 0.05 + 0.13 * g)
				o.p.CFrame = CFrame.new(c + Vector3.new(math.cos(o.kat) * promien, wys * wybicie(u * 0.7), math.sin(o.kat) * promien))
				o.p.Transparency = if g < 0.03 then 1 else 0
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				oddaj(fx, "elipsa", o.p)
			end
		end,
	})
end

local function promienPostaci(A): number
	return math.max(A.wpis.szerokosc, A.wpis.glebokosc) * 0.5 + 0.7
end

-- Miażdżący cios (Wojownik): złoty ciężki łuk z góry → uderzenie w ziemię: wieniec skał, fala, płyty pancerza lecą na boki
Scenki.miazdzacy_cios = {
	start = function(fx, k)
		local A = k.A
		zbieranie(fx, function()
			local b = A:punkt("Bron")
			return if b then b.Position else A:cfZiemi().Position + Vector3.new(0, 3, 0)
		end, { ZLOTO[1], ZLOTO[2], ZLOTO[3] }, 16, 3, math.max(0.2, k.czas - 0.18), 0.4)
		po(fx, math.max(0, k.czas - k.doskok), function()
			kurz(fx, A:cfZiemi().Position, k.kier * -1, 8, 1.1, 8)
		end)
		po(fx, math.max(0, k.czas - 0.14), function()
			local dal = (k.D:cfZiemi().Position - A:cfZiemi().Position).Magnitude
			sierp(fx, srodekZamachu(A, k.kier), math.clamp(dal * 0.55 + 3, 5.2, 7.6), 3.4 * (if k.krytyk then 1.2 else 1), rad(-150), rad(42), 0.17, 0.3, if k.unik then 0.5 else 2, ZLOTO)
		end)
	end,
	trafienie = function(fx, k)
		local s = k.s
		local z = k.ziemia
		blysk(fx, k.D, ZLOTO[2], 0.08)
		slupy(fx, z, if k.krytyk then 10 else 8, 3.2 * s, 2.1 * s, 0.6, 0.5, SKALA[2], SKALA[3])
		pekniecia(fx, z, k.kier, 6, 6.4 * s, ZLOTO[2], rad(320))
		pierscien(fx, naZiemi(z), ZLOTO[2], 1.2 * s, 6.2 * s, 0.42, 0, 0.7 * s, GLADKI)
		pierscien(fx, naZiemi(z), KURZ[1], 0.8 * s, 7.4 * s, 0.55, 0.07, 0.5 * s, GLADKI)
		odlamki(fx, z + Vector3.new(0, 0.6, 0), Vector3.yAxis, 0.75, SKALA, 8, 23, 0.85 * s, 0.85, z.Y)
		odlamki(fx, k.punkt, Vector3.yAxis * 0.6 - k.kier * 0.3, 1, METAL, 5, 19, 0.75 * s, 0.8, z.Y)
		kurz(fx, z, k.kier, 8, 1.6 * s, 13)
	end,
}

-- Uderzenie z góry (Zwiadowca): wir wiatru wybija w górę → błękitna kometa spada na cel → krzyż cięć i krąg wiatru
Scenki.uderzenie_z_gory = {
	start = function(fx, k)
		local A = k.A
		local z0 = A:cfZiemi().Position
		zbieranie(fx, function()
			return A:cfZiemi().Position + Vector3.new(0, 0.8, 0)
		end, { WIATR[1], WIATR[2], WIATR[3] }, 12, 2.6, math.max(0.18, k.czas - k.doskok), 0.36)
		po(fx, math.max(0, k.czas - k.doskok), function()
			pierscien(fx, naZiemi(z0), WIATR[2], 0.5, 3.4, 0.36, 0, 0.5)
			pierscien(fx, CFrame.new(0, 1.4, 0) * naZiemi(z0), WIATR[1], 0.4, 2.3, 0.32, 0.06, 0.34)
			kurz(fx, z0, k.kier * -1, 8, 1, 8)
		end)
		-- ogon komety: smukłe smugi nad spadającym kotem
		local lista = {}
		for i = 1, 7 do
			lista[i] = { p = wez(fx, "elipsa", WIATR[(i - 1) % 3 + 1], NEON), x = r(-0.8, 0.8), y = r(-0.8, 0.8), l = r(2.6, 5) }
		end
		local wiek, dl = 0, math.min(k.doskok, 0.24)
		fx:dodaj({
			krok = function(_, d)
				wiek += d
				if wiek >= k.czas + 0.06 then
					return false
				end
				local u = math.clamp((wiek - (k.czas - dl)) / dl, 0, 1)
				local c = A:cfZiemi().Position + Vector3.new(0, A.wpis.wysokosc * 0.7, 0)
				local os_ = (Vector3.yAxis - k.kier * 0.55).Unit
				for _, o in lista do
					local l = o.l * u
					local m = c + os_ * (l * 0.5 + 0.6) + Vector3.new(o.x, 0, o.y)
					o.p.Size = Vector3.new(0.05 + 0.16 * u, 0.05 + 0.16 * u, math.max(l, 0.05))
					o.p.CFrame = CFrame.lookAt(m, m + os_)
					o.p.Transparency = if u <= 0 then 1 else 0
				end
				return true
			end,
			zniszcz = function()
				for _, o in lista do
					oddaj(fx, "elipsa", o.p)
				end
			end,
		})
	end,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		local z = k.ziemia
		blysk(fx, k.D, WIATR[2], 0.07)
		snop(fx, z - k.kier * 1.2 * s, 11 * s, 2.3 * s, WIATR[2], WIATR[1], 0.32)
		slad(fx, p, rad(-42), 5.4 * s, 1.05 * s, 0, WIATR)
		slad(fx, p, rad(42), 5.4 * s, 1.05 * s, 0.05, WIATR)
		pierscien(fx, naZiemi(z), WIATR[2], 0.8 * s, 5.8 * s, 0.4, 0, 0.7 * s)
		pierscien(fx, CFrame.new(0, 1.6 * s, 0) * naZiemi(z), WIATR[1], 0.8 * s, 4.2 * s, 0.36, 0.05, 0.4 * s, GLADKI)
		pekniecia(fx, z - k.kier * 0.8 * s, k.kier, 6, 4.4 * s, WIATR[2], rad(300))
		odlamki(fx, z, Vector3.yAxis, 0.7, SKALA, 9, 18, 0.7 * s, 0.75, z.Y)
		odlamki(fx, p, Vector3.yAxis, 0.9, WIATR, 9, 20, 0.5 * s, 0.55, z.Y, true, NEON)
		kurz(fx, z, k.kier, 10, 1.2 * s, 11)
	end,
}

-- Lodowy pocisk (Mag): śnieg wiruje do kostura, rośnie kryształ → lot z mroźnym ogonem → korona lodu z ziemi, śnieżny obłok
Scenki.lodowy_pocisk = {
	start = function(fx, k)
		local A = k.A
		local function koniec(): Vector3
			local g = A:punkt("Pocisk")
			return if g then g.Position else A:cfZiemi().Position + Vector3.new(0, 4, 0)
		end
		zbieranie(fx, koniec, { LOD[1], LOD_JASNY, LOD[2] }, 16, 2.8, k.czas, 0.38)
		pierscien(fx, naZiemi(A:cfZiemi().Position), LOD_JASNY, 0.6, 2.8, 0.5, 0.05, 0.4)
		local kr = { wez(fx, "blok", LOD[3], GLADKI), wez(fx, "blok", LOD[2], GLADKI), wez(fx, "blok", LOD[1], GLADKI) }
		local wiek = 0
		fx:dodaj({
			krok = function(_, d)
				wiek += d
				local u = wiek / k.czas
				if u >= 1 then
					return false
				end
				local w = 1.25 * sprezyscie(u)
				local cf = CFrame.new(koniec()) * CFrame.Angles(0.5, wiek * 7, 0.6)
				for i, p in kr do
					p.Size = Vector3.one * math.max(w * (1.05 - 0.2 * i), 0.05)
					p.CFrame = cf * CFrame.Angles(i * 0.8, i * 0.6, 0)
					p.Transparency = 0
				end
				return true
			end,
			zniszcz = function()
				for _, p in kr do
					oddaj(fx, "blok", p)
				end
			end,
		})
	end,
	wypuszczenie = function(fx, k)
		local cf = CFrame.lookAt(k.od, k.punkt)
		pierscien(fx, cf * CFrame.new(0, 0, -0.5), LOD_JASNY, 0.4, 2.3, 0.3, 0, 0.36)
		pierscien(fx, cf * CFrame.new(0, 0, -1.6), LOD[1], 0.3, 1.6, 0.28, 0.05, 0.28, GLADKI)
		local lista = {}
		for i = 1, 8 do
			local v = (cf * CFrame.Angles(0, 0, i / 8 * 6.28) * CFrame.new(0, 5, 3)).Position - cf.Position
			lista[i] = { poz = k.od, v = v * r(0.8, 1.2), r = r(0.28, 0.5), zycie = r(0.28, 0.42), paleta = { LOD[1], LOD[2] } }
		end
		kleby(fx, lista, 5, 0)
	end,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		local przod = k.kier * -1
		local bok = przod:Cross(Vector3.yAxis)
		blysk(fx, k.D, LOD_JASNY, 0.09)
		slupy(fx, k.ziemia, 11, 2.5 * s, 3.1 * s, 0.75, 0.42, LOD[3], LOD[1])
		slupy(fx, k.ziemia, 7, 3.6 * s, 1.5 * s, 0.6, 0.7, LOD[2], LOD[1], 0.4)
		pierscien(fx, doKamery(p, 1.5), LOD_JASNY, 0.5 * s, 3.4 * s, 0.32, 0, 0.36 * s)
		pierscien(fx, naZiemi(k.ziemia), LOD[2], 1.0 * s, 5.6 * s, 0.46, 0.04, 0.6 * s, GLADKI)
		local sn = {}
		for i = 1, 12 do
			local kat = i / 12 * 2 * math.pi + r(-0.2, 0.2)
			local v = (bok * math.cos(kat) + Vector3.yAxis * (math.sin(kat) * 0.8 + 0.1) + przod * r(0.1, 0.6)) * 13 * r(0.7, 1.15)
			sn[i] = { poz = p + v * 0.05 * s, v = v, r = r(0.45, 0.95) * s, zycie = r(0.35, 0.65), opoz = r(0, 0.04), paleta = if i % 3 == 0 then { LOD[2], LOD[3] } else { LOD[1], LOD[2] } }
		end
		kleby(fx, sn, 5.5, -2)
		odlamki(fx, p, Vector3.yAxis * 0.7 + przod * 0.4, 0.9, LOD, 13, 21, 0.6 * s, 0.8, k.ziemia.Y, true)
	end,
}

-- Kamienna skóra: głazy wyrywają się z ziemi, krążą i wbijają się w ciało; złoty błysk w szczelinach
Scenki.kamienna_skora = {
	start = function(fx, k)
		local A = k.A
		local R = promienPostaci(A) + 1.4
		local h = A.wpis.wysokosc
		local s = k.s
		local z0 = A:cfZiemi().Position
		pekniecia(fx, z0, k.kier, 7, R * 1.3, ZLOTO[2], rad(310))
		kurz(fx, z0, k.kier * 0, 8, 1 * s, 7)
		local lista = {}
		for i = 1, 12 do
			lista[i] = { p = wez(fx, "blok", GLAZ[(i - 1) % 3 + 1], GLADKI), kat = i / 12 * 6.283, y = h * r(0.15, 0.95), w = Vector3.new(r(0.7, 1.2), r(0.6, 1), r(0.7, 1.1)) * s, o = r(0, 6), opoz = (i % 4) * 0.03 }
		end
		local wiek = 0
		fx:dodaj({
			krok = function(_, d)
				wiek += d
				local u = wiek / k.czas
				if u >= 1 then
					return false
				end
				local c = A:cfZiemi().Position
				local wpada = gladko((u - 0.68) / 0.32) ^ 2
				for _, o in lista do
					local w = wybicie((u - o.opoz) / 0.5)
					local kat = o.kat + u * 3.4
					local rr = R * (1 - 0.8 * wpada)
					o.p.Size = o.w * math.max(w, 0.05)
					o.p.CFrame = CFrame.new(c + Vector3.new(math.cos(kat) * rr, o.y * w, math.sin(kat) * rr)) * CFrame.Angles(o.o + u * 4, o.o, 0)
					o.p.Transparency = if w <= 0.02 then 1 else 0
				end
				return true
			end,
			zniszcz = function()
				for _, o in lista do
					oddaj(fx, "blok", o.p)
				end
			end,
		})
	end,
	aura = function(fx, k)
		local s = k.s
		local c = k.ziemia + Vector3.new(0, k.A.wpis.wysokosc * 0.5, 0)
		blysk(fx, k.A, ZLOTO[2], 0.16)
		pierscien(fx, naZiemi(k.ziemia), GLAZ[3], 1 * s, 5 * s, 0.45, 0, 0.7 * s, GLADKI)
		pierscien(fx, doKamery(c, promienPostaci(k.A) + 0.6), BURSZTYN, 0.8 * s, 3.8 * s, 0.34, 0.02, 0.4 * s)
		odlamki(fx, c, Vector3.yAxis * 0.5, 1, GLAZ, 12, 16, 0.6 * s, 0.7, k.ziemia.Y)
		kurz(fx, k.ziemia, k.kier * 0, 11, 1.3 * s, 11)
	end,
}

-- celownik: krąg z czterema kreskami zaciska się na postaci i „zatrzaskuje” (przodem do kamery)
local function celownik(fx, srodek: () -> Vector3, blizej: number, r0: number, r1: number, czas: number, trzyma: number, kol: Color3)
	local N = 20
	local seg, kreski = {}, {}
	for i = 1, N do
		seg[i] = wez(fx, "blok", kol, NEON)
	end
	for i = 1, 4 do
		kreski[i] = wez(fx, "blok", kol, NEON)
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local z = math.clamp((wiek - czas - trzyma) / 0.2, 0, 1)
			if z >= 1 then
				return false
			end
			local u = gladko(wiek / czas)
			local puk = math.max(0, 1 - math.abs(wiek - czas) / 0.07)
			local R = (r0 + (r1 - r0) * u) * (1 + 0.12 * puk + 0.35 * z)
			local g = 0.2 * (1 + 0.8 * puk) * (1 - z)
			local cf = doKamery(srodek(), blizej) * CFrame.Angles(0, 0, (1 - u) * 2.6)
			for i, p in seg do
				p.Size = Vector3.new(2 * math.pi * R / N * 0.98, math.max(g, 0.05), 0.1)
				p.CFrame = cf * CFrame.Angles(0, 0, (i - 1) / N * 6.283) * CFrame.new(0, R, 0)
				p.Transparency = 0
			end
			for i, p in kreski do
				p.Size = Vector3.new(math.max(g * 1.2, 0.05), R * 0.5, 0.12)
				p.CFrame = cf * CFrame.Angles(0, 0, (i - 1) / 4 * 6.283) * CFrame.new(0, R, 0)
				p.Transparency = 0
			end
			return true
		end,
		zniszcz = function()
			for _, p in seg do
				oddaj(fx, "blok", p)
			end
			for _, p in kreski do
				oddaj(fx, "blok", p)
			end
		end,
	})
end

-- Skupienie: złote iskry zbiegają się do oczu, celownik zaciska się na kocie i zatrzaskuje, w górę strzelają promienie
Scenki.skupienie = {
	start = function(fx, k)
		local A = k.A
		local h = A.wpis.wysokosc
		local function srodek(): Vector3
			return A:cfZiemi().Position + Vector3.new(0, h * 0.6, 0)
		end
		zbieranie(fx, srodek, { ZLOTO[1], ZLOTO[2] }, 14, 3.2 * k.s, k.czas, 0.36)
		celownik(fx, srodek, promienPostaci(A) + 0.8, 5.2 * k.s, 2.3 * k.s, k.czas, 0.22, ZLOTO[2])
	end,
	aura = function(fx, k)
		local s = k.s
		blysk(fx, k.A, ZLOTO[2], 0.16)
		pierscien(fx, naZiemi(k.ziemia), ZLOTO[2], 0.8 * s, 4.6 * s, 0.45, 0, 0.6 * s)
		promienie(fx, k.A, 14, promienPostaci(k.A) + 0.3, k.A.wpis.wysokosc * 1.3, 0.75, { ZLOTO[1], ZLOTO[2] })
		snop(fx, k.ziemia, k.A.wpis.wysokosc * 1.8, 1.5 * s, ZLOTO[2], ZLOTO[1], 0.3)
	end,
}

-- punkty równo rozłożone na kuli (płytki kopuły)
local function naKuli(i: number, n: number): Vector3
	local y = 1 - (i - 0.5) / n * 2
	local q = math.sqrt(math.max(1 - y * y, 0))
	local kat = i * 2.39996
	return Vector3.new(math.cos(kat) * q, y, math.sin(kat) * q)
end

-- Bariera: błękitne płytki wylatują z ziemi i składają się w kopułę; zatrzask, fala i błysk
Scenki.bariera = {
	start = function(fx, k)
		local A = k.A
		local h = A.wpis.wysokosc
		local R = math.max(promienPostaci(A), h * 0.5) + 0.7
		zbieranie(fx, function()
			return A:cfZiemi().Position + Vector3.new(0, h * 0.5, 0)
		end, { LOD[1], LOD_JASNY }, 10, R * 1.6, k.czas, 0.36)
		pierscien(fx, naZiemi(A:cfZiemi().Position), LOD_JASNY, 0.6, R * 1.2, 0.5, 0, 0.45)
		local N = 26
		local lista = {}
		for i = 1, N do
			lista[i] = { p = wez(fx, "blok", if i % 3 == 0 then LOD[4] else LOD_JASNY, NEON), n = naKuli(i, N), opoz = (1 - i / N) * 0.45 }
		end
		local wiek, koniec = 0, k.czas + 0.85 -- kopuła czeka na status (bańkę)
		fx:dodaj({
			krok = function(_, d)
				wiek += d
				if wiek >= koniec then
					return false
				end
				local c = A:cfZiemi().Position + Vector3.new(0, h * 0.5, 0)
				local z = gladko((wiek - k.czas - 0.62) / 0.22)
				local puk = math.max(0, 1 - math.abs(wiek - k.czas) / 0.08)
				for _, o in lista do
					local u = wybicie((wiek / k.czas - o.opoz) / 0.5)
					local rr = R * (1.7 - 0.7 * u) * (1 + 0.1 * puk)
					local m = c + o.n * rr
					m = Vector3.new(m.X, c.Y - h * 0.5 + (m.Y - c.Y + h * 0.5) * u, m.Z)
					local w = R * 0.52 * u * (1 - z)
					o.p.Size = Vector3.new(math.max(w, 0.05), math.max(w, 0.05), 0.1)
					o.p.CFrame = CFrame.lookAt(m, m + o.n) * CFrame.Angles(0, 0, 0.78 + (1 - u) * 3)
					o.p.Transparency = if w < 0.06 then 1 else 0.35
				end
				return true
			end,
			zniszcz = function()
				for _, o in lista do
					oddaj(fx, "blok", o.p)
				end
			end,
		})
	end,
	aura = function(fx, k)
		local s = k.s
		local c = k.ziemia + Vector3.new(0, k.A.wpis.wysokosc * 0.5, 0)
		blysk(fx, k.A, LOD_JASNY, 0.14)
		pierscien(fx, naZiemi(k.ziemia), LOD_JASNY, 1 * s, 5.4 * s, 0.45, 0, 0.6 * s)
		pierscien(fx, doKamery(c, promienPostaci(k.A) + 1), LOD[2], 2 * s, 4.4 * s, 0.3, 0.02, 0.36 * s)
		promienie(fx, k.A, 10, promienPostaci(k.A) + 1, k.A.wpis.wysokosc * 1.1, 0.6, { LOD[1], LOD_JASNY })
	end,
}

------------------------------------------------------------------ trzecia seria (22.12.2026): potwory Lasu, Bagna i Dżungli
local PAZUR = paleta({ "#FFD2B8", "#F0442E", "#B0142E" })
local ZARODNIK = paleta({ "#D77BEA", "#A53AC9", "#6E2496" })
local LISC = paleta({ "#7CC832", "#3F9A2C", "#B7D63A" })
local PYLEK = paleta({ "#F2C21C", "#E39A12", "#E8D26A" })
local KOKOS = paleta({ "#6B4226", "#8A5A33", "#F3EAD6" })
local TURKUS = paleta({ "#8FE3D2", "#22A79A", "#14766F" })

local function bryzg(fx, p: Vector3, kier: Vector3, kolory: { Color3 }, ile: number, sila: number, s: number, opad: number)
	local bok = kier:Cross(Vector3.yAxis)
	local lista = {}
	for i = 1, ile do
		local kat = i / ile * 2 * math.pi + r(-0.2, 0.2)
		local v = (bok * math.cos(kat) + Vector3.yAxis * (math.sin(kat) * 0.8 + 0.4) + kier * r(-0.2, 0.5)) * sila * r(0.6, 1.15)
		lista[i] = { poz = p + v * 0.04, v = v, r = r(0.24, 0.52) * s, zycie = r(0.4, 0.7), paleta = kolory }
	end
	return kleby(fx, lista, 1.2, opad)
end

local function obloki(fx, p: Vector3, kier: Vector3, kolory: { Color3 }, ile: number, sila: number, rozmiar: number, zycie: number, swieci: boolean?)
	local bok = kier:Cross(Vector3.yAxis)
	local lista = {}
	for i = 1, ile do
		local kat = i / ile * 2 * math.pi + r(-0.25, 0.25)
		local v = (bok * math.cos(kat) + Vector3.yAxis * (math.sin(kat) * 0.75 + 0.15) + kier * r(-0.4, 0.4)) * sila * r(0.7, 1.15)
		lista[i] = { poz = p + v * 0.05, v = v, r = rozmiar * r(0.65, 1.2), zycie = zycie * r(0.7, 1.15), opoz = r(0, 0.05), paleta = kolory, neon = if swieci then 1 else nil }
	end
	return kleby(fx, lista, 4.5, 2)
end

-- liście: płaskie elipsy wirują wokół osi, rozlatują się i opadają
local function liscie(fx, p: Vector3, ile: number, sila: number, s: number, czas: number)
	local lista = {}
	for i = 1, ile do
		local kat = i / ile * 6.283
		lista[i] = { p = wez(fx, "elipsa", LISC[(i - 1) % 3 + 1], GLADKI), poz = p, v = Vector3.new(math.cos(kat), r(0.1, 1), math.sin(kat)) * sila * r(0.6, 1.1), o = r(0, 6), w = Vector3.new(0.42, 0.08, 0.8) * s * r(0.7, 1.2) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / czas
			if u >= 1 then
				return false
			end
			for _, o in lista do
				o.v = o.v * math.exp(-2.6 * d) + Vector3.new(0, -7 * d, 0)
				o.poz += o.v * d
				o.p.Size = o.w * math.max(1 - u ^ 3, 0.1)
				o.p.CFrame = CFrame.new(o.poz) * CFrame.Angles(math.sin(wiek * 7 + o.o) * 0.8, o.o + wiek * 5, math.cos(wiek * 6 + o.o) * 0.8)
				o.p.Transparency = 0
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				oddaj(fx, "elipsa", o.p)
			end
		end,
	})
end

-- grzybki albo kwiaty wyskakują z ziemi w kręgu: trzon i kapelusz z kropkami
local function grzybki(fx, ziemia: Vector3, ile: number, promien: number, wys: number, trwa: number, kapelusz: Color3, kropka: Color3)
	local lista = {}
	for i = 1, ile do
		local kat = i / ile * 6.283 + r(-0.2, 0.2)
		lista[i] = { t = wez(fx, "elipsa", hex("#E9DCC4"), GLADKI), k = wez(fx, "elipsa", kapelusz, GLADKI), a = wez(fx, "kula", kropka, GLADKI), b = wez(fx, "kula", kropka, GLADKI),
			c = ziemia + Vector3.new(math.cos(kat), 0, math.sin(kat)) * promien * r(0.85, 1.15), h = wys * r(0.6, 1.2), opoz = r(0, 0.14) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= trwa + 0.4 then
				return false
			end
			for _, o in lista do
				local u = (wiek - o.opoz) / 0.2
				local h = o.h * (if u <= 0 then 0 else sprezyscie(u)) * (1 - gladko((wiek - trwa) / 0.3))
				local t = if h < 0.08 then 1 else 0
				local g = math.max(h, 0.05)
				local x = doKamery(o.c + Vector3.new(0, g * 0.85, 0), 0)
				o.t.Size, o.t.CFrame = Vector3.new(g * 0.4, g * 1.1, g * 0.4), CFrame.new(o.c + Vector3.new(0, g * 0.4, 0))
				o.k.Size, o.k.CFrame = Vector3.new(g * 1.25, g * 0.72, g * 1.25), CFrame.new(o.c + Vector3.new(0, g * 0.92, 0))
				o.a.Size, o.a.CFrame = Vector3.one * g * 0.24, x * CFrame.new(g * 0.22, g * 0.16, g * -0.5)
				o.b.Size, o.b.CFrame = Vector3.one * g * 0.18, x * CFrame.new(g * -0.26, g * 0.02, g * -0.52)
				o.t.Transparency, o.k.Transparency, o.a.Transparency, o.b.Transparency = t, t, t, t
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				oddaj(fx, "elipsa", o.t)
				oddaj(fx, "elipsa", o.k)
				oddaj(fx, "kula", o.a)
				oddaj(fx, "kula", o.b)
			end
		end,
	})
end

-- ślady pazurów: cztery równoległe grube cięcia, jedno po drugim
local function pazury(fx, p: Vector3, kat: number, s: number, opoz: number)
	for i = 1, 4 do
		local x = (i - 2.5) * 0.95 * s
		local cf = doKamery(p, 0.3)
		slad(fx, (cf * CFrame.new(math.cos(kat) * x, math.sin(kat) * x, 0)).Position, kat, (if i == 1 or i == 4 then 3.6 else 4.7) * s, 0.72 * s, opoz + i * 0.022, PAZUR)
	end
end

-- Rozszarpanie: ziemia pryska spod łap, cztery wielkie pazury, malinowy chlust; wariant „krzyz” = obie łapy
Scenki.rozszarpanie = {
	start = function(fx, k)
		po(fx, math.max(0, k.czas - k.doskok), function()
			kurz(fx, k.A:cfZiemi().Position, k.kier * -1, 8, 1, 9)
			smugiPedu(fx, k.A, k.kier, k.doskok * 0.8, { PAZUR[2], PAZUR[3] })
		end)
	end,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		blysk(fx, k.D, PAZUR[2], 0.07)
		pazury(fx, p, rad(-32), s, 0)
		if k.wariant == "krzyz" then
			pazury(fx, p, rad(34), s, 0.09)
			liscie(fx, p, 14, 13, s, 1)
		end
		pierscien(fx, doKamery(p, 1), PAZUR[2], 0.6 * s, 3.4 * s, 0.3, 0.03, 0.34 * s, GLADKI)
		bryzg(fx, p, k.kier, { hex("#E8254B"), hex("#B5143A") }, 10, 13, s, -34)
		odlamki(fx, p, k.kier + Vector3.new(0, 0.6, 0), 0.8, { PAZUR[1], PAZUR[2] }, 8, 22, 0.45 * s, 0.5, k.ziemia.Y, true, NEON)
	end,
}

-- Ukąszenie: cztery kły zatrzaskują się na celu, potem zielony jad
Scenki.ukaszenie = {
	start = Scenki.rozszarpanie.start,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		local kly = {}
		for i = 1, 4 do
			kly[i] = { wez(fx, "elipsa", hex("#F4E9CF"), GLADKI), wez(fx, "elipsa", hex("#D9C39A"), GLADKI) }
		end
		local wiek = 0
		fx:dodaj({
			krok = function(_, d)
				wiek += d
				if wiek >= 0.5 then
					return false
				end
				local cf = doKamery(p, 2)
				local zam = wybicie(wiek / 0.07)
				local z = 1 - gladko((wiek - 0.28) / 0.2)
				for i, b in kly do
					local gora = if i <= 2 then 1 else -1
					local x = if i % 2 == 0 then 0.75 else -0.75
					local y = gora * (2.6 - 1.75 * zam)
					b[1].Size = Vector3.new(0.62, 2.3, 0.5) * s * math.max(z, 0.05)
					b[1].CFrame = cf * CFrame.new(x * s, y * s, 0) * CFrame.Angles(0, 0, x * gora * -0.16)
					b[2].Size = Vector3.new(0.95, 0.7, 0.6) * s * math.max(z, 0.05)
					b[2].CFrame = cf * CFrame.new(x * s * 1.08, (y + gora * 0.95) * s, 0)
					b[1].Transparency, b[2].Transparency = 0, 0
				end
				return true
			end,
			zniszcz = function()
				for _, b in kly do
					oddaj(fx, "elipsa", b[1])
					oddaj(fx, "elipsa", b[2])
				end
			end,
		})
		blysk(fx, k.D, TRUCIZNA[2], 0.07)
		pierscien(fx, doKamery(p, 1), GAZ[2], 0.5 * s, 3.2 * s, 0.32, 0.05, 0.34 * s)
		bryzg(fx, p, k.kier, { TRUCIZNA[1], TRUCIZNA[2], TRUCIZNA[3] }, 12, 13, s, -32)
	end,
}

-- Ogłuszające uderzenie: maczuga wbija falę w ziemię, trzy kręgi, kłęby pyłu, drzazgi i żółty wstrząs
Scenki.ogluszajace_uderzenie = {
	start = function(fx, k)
		local A = k.A
		zbieranie(fx, function()
			local b = A:punkt("Bron")
			return if b then b.Position else A:cfZiemi().Position + Vector3.new(0, A.wpis.wysokosc * 0.8, 0)
		end, { ZLOTO[1], ZLOTO[2] }, 12, 3.4, math.max(0.2, k.czas - 0.15), 0.44)
	end,
	trafienie = function(fx, k)
		local s, p, z = k.s, k.punkt, k.ziemia
		blysk(fx, k.D, ZLOTO[2], 0.08)
		pierscien(fx, naZiemi(z), ZLOTO[2], 1 * s, 5.4 * s, 0.4, 0, 0.7 * s, GLADKI)
		pierscien(fx, naZiemi(z), KURZ[1], 1 * s, 7.2 * s, 0.5, 0.08, 0.55 * s, GLADKI)
		pierscien(fx, doKamery(p, 1.4), BURSZTYN, 0.6 * s, 3.8 * s, 0.32, 0, 0.42 * s)
		pekniecia(fx, z, k.kier, 6, 6 * s, ZLOTO[2], rad(320))
		slupy(fx, z, 6, 3 * s, 1.4 * s, 0.5, 0.6, SKALA[2], SKALA[3])
		odlamki(fx, z, Vector3.yAxis, 0.75, SKALA, 8, 20, 0.8 * s, 0.8, z.Y)
		obloki(fx, z + Vector3.new(0, 0.6, 0), k.kier, KURZ, 9, 12, 0.95 * s, 0.6)
	end,
}

-- Chmura zarodników: fioletowy pył zbiera się w kapeluszu, chlust, w celu obłok i wyskakujące grzybki
Scenki.chmura_zarodnikow = {
	start = function(fx, k)
		local A = k.A
		zbieranie(fx, function()
			local g = A:punkt("Pocisk")
			return if g then g.Position else A:cfZiemi().Position + Vector3.new(0, A.wpis.wysokosc * 0.8, 0)
		end, { ZARODNIK[1], ZARODNIK[2], TRUCIZNA[2] }, 16, 3, k.czas, 0.42)
	end,
	wypuszczenie = function(fx, k)
		local cf = CFrame.lookAt(k.od, k.punkt)
		pierscien(fx, cf * CFrame.new(0, 0, -0.6), ZARODNIK[2], 0.4, 2.6, 0.32, 0, 0.42)
		obloki(fx, k.od, k.kier, ZARODNIK, 8, 7, 0.6, 0.5)
	end,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		blysk(fx, k.D, ZARODNIK[2], 0.08)
		obloki(fx, p, k.kier, { ZARODNIK[2], ZARODNIK[3] }, 16, 15, 0.66 * s, 0.75, true)
		obloki(fx, p, k.kier, { TRUCIZNA[2], TRUCIZNA[3] }, 6, 9, 0.55 * s, 0.6)
		pierscien(fx, doKamery(p, 1.2), ZARODNIK[2], 0.6 * s, 3.9 * s, 0.38, 0.02, 0.34 * s)
		grzybki(fx, k.ziemia, 7, 2.4 * s, 1.25 * s, 1, ZARODNIK[2], hex("#F3DDF7"))
	end,
}

-- Uścisk korzeni: szczelina biegnie do celu, zielone pędy owijają go spiralą i zaciskają, liście pryskają
Scenki.uscisk_korzeni = {
	start = function(fx, k)
		po(fx, k.czas * 0.35, function()
			local a = k.A:cfZiemi().Position
			local dl = (k.ziemia - a).Magnitude
			pekniecia(fx, a + k.kier * 1.2, k.kier, 3, dl, LISC[1], rad(14))
			kurz(fx, k.ziemia, k.kier, 8, 1, 6)
		end)
	end,
	trafienie = function(fx, k)
		local s = k.s
		local D = k.D
		blysk(fx, D, LISC[1], 0.08)
		local N = 22
		local lista = {}
		for i = 1, 2 * N do
			lista[i] = wez(fx, "blok", if i <= N then hex("#6A4A2A") else LISC[2], GLADKI)
		end
		local wiek = 0
		local R0 = promienPostaci(D)
		fx:dodaj({
			krok = function(_, d)
				wiek += d
				if wiek >= 1.15 then
					return false
				end
				local ros = wybicie(wiek / 0.28)
				local z = gladko((wiek - 0.85) / 0.28)
				local sciska = 1 - 0.18 * gladko((wiek - 0.2) / 0.15)
				local c = D:cfZiemi().Position
				local h = D.wpis.wysokosc * 0.72
				local function punkt(j: number, faza: number): Vector3
					local u = j / N
					local kat = faza + u * 8.4
					local rr = (R0 + 0.35 - 0.3 * u) * sciska
					return c + Vector3.new(math.cos(kat) * rr, h * u, math.sin(kat) * rr)
				end
				for i, p in lista do
					local j = (i - 1) % N
					local faza = if i <= N then 0 else math.pi
					local a, b = punkt(j, faza), punkt(j + 1, faza)
					local widac = j / N <= ros
					local g = 0.5 * s * (1 - 0.6 * j / N) * (1 - z)
					p.Size = Vector3.new(math.max(g, 0.05), math.max(g, 0.05), (b - a).Magnitude * 1.2)
					p.CFrame = CFrame.lookAt(a, b) * CFrame.new(0, 0, (b - a).Magnitude * -0.5)
					p.Transparency = if widac and g > 0.05 then 0 else 1
				end
				return true
			end,
			zniszcz = function()
				for _, p in lista do
					oddaj(fx, "blok", p)
				end
			end,
		})
		pierscien(fx, naZiemi(k.ziemia), LISC[1], 0.8 * s, 4.8 * s, 0.42, 0, 0.6 * s, GLADKI)
		liscie(fx, k.punkt, 14, 13, s, 1.1)
		odlamki(fx, k.ziemia, Vector3.yAxis, 0.7, SKALA, 7, 17, 0.7 * s, 0.7, k.ziemia.Y)
	end,
}

-- Kwaśny plusk: bańka pęka, korona kwasu, bąble i kałuża
Scenki.kwasny_plusk = {
	start = function(fx, k)
		local A = k.A
		zbieranie(fx, function()
			return A:cfZiemi().Position + Vector3.new(0, A.wpis.wysokosc * 0.9, 0)
		end, { TRUCIZNA[1], TRUCIZNA[2] }, 12, 2.4, math.max(0.2, k.czas - 0.5), 0.36)
	end,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		blysk(fx, k.D, TRUCIZNA[2], 0.08)
		bryzg(fx, p, k.kier, { TRUCIZNA[1], TRUCIZNA[2], TRUCIZNA[3] }, 16, 15, 1.2 * s, -32)
		obloki(fx, p, k.kier, { TRUCIZNA[2], TRUCIZNA[3] }, 8, 10, 0.8 * s, 0.5)
		pierscien(fx, doKamery(p, 1.2), GAZ[2], 0.6 * s, 3.5 * s, 0.32, 0, 0.4 * s)
		pierscien(fx, naZiemi(k.ziemia), TRUCIZNA[2], 0.8 * s, 4.6 * s, 0.42, 0.05, 0.5 * s, GLADKI)
		plama(fx, k.ziemia, 2.2 * s, TRUCIZNA[3], TRUCIZNA[2], 1)
	end,
}

-- Usypiający pyłek (Gębokwiat): złoty obłok, kwiatki dookoła celu
Scenki.pylek = {
	start = function(fx, k)
		local A = k.A
		zbieranie(fx, function()
			local g = A:punkt("Pocisk")
			return if g then g.Position else A:cfZiemi().Position + Vector3.new(0, A.wpis.wysokosc * 0.7, 0)
		end, { PYLEK[1], PYLEK[2], LISC[1] }, 16, 3, k.czas, 0.4)
	end,
	wypuszczenie = function(fx, k)
		pierscien(fx, CFrame.lookAt(k.od, k.punkt) * CFrame.new(0, 0, -0.6), PYLEK[1], 0.4, 2.4, 0.32, 0, 0.4, GLADKI)
		obloki(fx, k.od, k.kier, { hex("#F0A80C"), hex("#E08A10") }, 7, 7, 0.4, 0.45, true)
	end,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		blysk(fx, k.D, PYLEK[1], 0.08)
		obloki(fx, p, k.kier, { hex("#F0A80C"), hex("#E08A10"), hex("#C8780E") }, 18, 15, 0.52 * s, 0.75, true)
		pierscien(fx, doKamery(p, 1.2), PYLEK[2], 0.6 * s, 3.8 * s, 0.36, 0, 0.36 * s)
		grzybki(fx, k.ziemia, 7, 2.4 * s, 1.1 * s, 1, hex("#E0508C"), PYLEK[1])
		liscie(fx, p, 8, 11, 0.9 * s, 1)
	end,
}

-- Kokosy z góry (Kokosowy Siłacz): brązowy łuk, łupiny i mleczny bryzg
Scenki.kokosy = {
	start = function(fx, k)
		po(fx, math.max(0, k.czas - 0.14), function()
			local dal = (k.D:cfZiemi().Position - k.A:cfZiemi().Position).Magnitude
			sierp(fx, srodekZamachu(k.A, k.kier), math.clamp(dal * 0.55 + 2.4, 4.6, 7), 2.6, rad(-150), rad(38), 0.16, 0.3, if k.unik then 0.5 else 2, { hex("#F3D9A4"), hex("#C98A3C"), hex("#7A4A24") })
		end)
	end,
	trafienie = function(fx, k)
		local s, p, z = k.s, k.punkt, k.ziemia
		blysk(fx, k.D, hex("#F3D9A4"), 0.07)
		odlamki(fx, p, Vector3.yAxis * 0.7, 1, { KOKOS[1], KOKOS[2] }, 12, 20, 0.85 * s, 0.85, z.Y)
		bryzg(fx, p, k.kier, { KOKOS[3], hex("#DCCBAA") }, 12, 13, s, -32)
		pierscien(fx, naZiemi(z), KURZ[1], 1 * s, 5.8 * s, 0.45, 0, 0.7 * s, GLADKI)
		pekniecia(fx, z, k.kier, 6, 4.8 * s, hex("#C98A3C"), rad(310))
		kurz(fx, z, k.kier, 9, 1.2 * s, 11)
	end,
}

-- Kamuflaż (Zwijogon): wir liści zbiega się na postaci i wybucha
Scenki.kamuflaz = {
	start = function(fx, k)
		local A = k.A
		zbieranie(fx, function()
			return A:cfZiemi().Position + Vector3.new(0, A.wpis.wysokosc * 0.5, 0)
		end, LISC, 18, 3.6 * k.s, k.czas, 0.5)
	end,
	aura = function(fx, k)
		local s = k.s
		blysk(fx, k.A, LISC[1], 0.14)
		liscie(fx, k.ziemia + Vector3.new(0, k.A.wpis.wysokosc * 0.5, 0), 22, 14, 1.1 * s, 1.1)
		pierscien(fx, naZiemi(k.ziemia), LISC[1], 0.8 * s, 4.8 * s, 0.45, 0, 0.6 * s, GLADKI)
		promienie(fx, k.A, 8, promienPostaci(k.A) + 0.3, k.A.wpis.wysokosc, 0.6, { LISC[1], LISC[3] })
	end,
}

-- Skóra ruin (Pancernik): ta sama scena co Kamienna skóra, z turkusową falą
Scenki.ruiny = {
	start = Scenki.kamienna_skora.start,
	aura = function(fx, k)
		Scenki.kamienna_skora.aura(fx, k)
		pierscien(fx, naZiemi(k.ziemia), TURKUS[2], 0.8 * k.s, 6 * k.s, 0.5, 0.06, 0.6 * k.s)
		promienie(fx, k.A, 8, promienPostaci(k.A) + 0.4, k.A.wpis.wysokosc, 0.6, { TURKUS[1], TURKUS[2] })
	end,
}

------------------------------------------------------------------ scenki składane z opisu (Pustynia i Góry, 22.12.2026)
-- Te krainy mają własne duże wybuchy (EfektyPustyni, EfektyGor); scenka dokłada zbieranie, błysk, kręgi, kłęby i pył.
-- Opis: zbiera {kolory} (+ punkt „Bron” / „Pocisk”, bez punktu = środek), ped {2 kolory}, sierp {3 kolory}, wylot {kolory},
-- blysk, krag (kolor), fala, fala2 (kolor na ziemi), obloki / bryzg / odlamki {kolory}, neon (odłamki świecą),
-- pekniecia (kolor), slupy {2 kolory}, pazury (+ krzyz), sila (mnożnik wielkości), promienie {2 kolory} (aura).
local function zloz(o): { [string]: (any, any) -> () }
	local sila = o.sila or 1
	local sc: any = {}
	sc.start = function(fx, k)
		local A = k.A
		if o.zbiera then
			zbieranie(fx, function()
				local b = if o.punkt then A:punkt(o.punkt) else nil
				return if b then b.Position else A:cfZiemi().Position + Vector3.new(0, A.wpis.wysokosc * 0.55, 0)
			end, o.zbiera, 15, math.clamp(promienPostaci(A) + 1.6, 3, 5), math.max(0.2, k.czas - 0.1), 0.48)
		end
		if o.ped then
			po(fx, math.max(0, k.czas - k.doskok), function()
				smugiPedu(fx, A, k.kier, k.doskok * 0.8, o.ped)
				kurz(fx, A:cfZiemi().Position, k.kier * -1, 9, 1.2, 10)
			end)
		end
		if o.sierp then
			po(fx, math.max(0, k.czas - 0.14), function()
				local dal = (k.D:cfZiemi().Position - A:cfZiemi().Position).Magnitude
				sierp(fx, srodekZamachu(A, k.kier), math.clamp(dal * 0.55 + 2.4, 4.6, 7.5), 2.6, rad(-150), rad(38), 0.16, 0.3, if k.unik then 0.5 else 2, o.sierp)
			end)
		end
	end
	if o.wylot then
		sc.wypuszczenie = function(fx, k)
			pierscien(fx, CFrame.lookAt(k.od, k.punkt) * CFrame.new(0, 0, -0.6), o.wylot[1], 0.5, 3, 0.32, 0, 0.45, GLADKI)
			obloki(fx, k.od, k.kier, o.wylot, 7, 8, 0.6, 0.45)
		end
	end
	local function rozblysk(fx, k, kto, p: Vector3)
		local s, z = k.s * sila, k.ziemia
		if o.blysk then
			blysk(fx, kto, o.blysk, 0.08)
		end
		if o.pazury then
			pazury(fx, p, rad(-32), k.s, 0)
			if o.krzyz then
				pazury(fx, p, rad(34), k.s, 0.09)
			end
		end
		if o.krag then
			pierscien(fx, doKamery(p, 1.4), o.krag, 0.6 * s, 3.8 * s, 0.32, 0, 0.42 * s)
		end
		if o.fala then
			pierscien(fx, naZiemi(z), o.fala, 1 * s, 5.4 * s, 0.42, 0, 0.7 * s, GLADKI)
		end
		if o.fala2 then
			pierscien(fx, naZiemi(z), o.fala2, 1 * s, 7 * s, 0.52, 0.08, 0.5 * s, GLADKI)
		end
		if o.obloki then
			obloki(fx, if o.fala then z + Vector3.new(0, 0.8, 0) else p, k.kier, o.obloki, 15, 15, 0.62 * s, 0.6, o.swieci)
		end
		if o.bryzg then
			bryzg(fx, p, k.kier, o.bryzg, 13, 14, s, -32)
		end
		if o.odlamki then
			odlamki(fx, p, Vector3.yAxis * 0.6, 1, o.odlamki, 11, 22, 0.65 * s, 0.75, z.Y, nil, if o.neon then NEON else GLADKI)
		end
		if o.pekniecia then
			pekniecia(fx, z, k.kier, 6, 5.4 * s, o.pekniecia, rad(320))
		end
		if o.slupy then
			slupy(fx, z, 6, 2.8 * s, 1.3 * s, 0.5, 0.6, o.slupy[1], o.slupy[2])
		end
	end
	if o.promienie then
		sc.aura = function(fx, k)
			rozblysk(fx, k, k.A, k.ziemia + Vector3.new(0, k.A.wpis.wysokosc * 0.5, 0))
			promienie(fx, k.A, 8, promienPostaci(k.A) + 0.5, k.A.wpis.wysokosc, 0.65, o.promienie)
		end
	else
		sc.trafienie = function(fx, k)
			rozblysk(fx, k, k.D, k.punkt)
		end
	end
	return sc
end
M.zloz = zloz

-- piasek ciemniejszy niż ziemia: na jasnej arenie Pustyni blade kłęby i kręgi ginęły w tle
local PIASEK = paleta({ "#D08A3C", "#A8622A", "#E0A458" })
local PIASKOWIEC = paleta({ "#8E4F24", "#C07A38" })
local SLONCE = paleta({ "#FFB414", "#F0700F", "#D8421A" })
local KRYSZTAL = paleta({ "#3FD0C8", "#1F9AA0", "#8FE8E0" })
local KAKTUS = paleta({ "#6CB83C", "#3F8A2C", "#E0508C" })
local SNIEG = paleta({ "#EAF4FF", "#BFDCF2", "#9CC8EA" })
local LODGOR = paleta({ "#5CC8F0", "#2F8FD0", "#8AD8F8" })
local GRANIT = paleta({ "#6E7388", "#8C92A8", "#565B70" })
local DZWON = paleta({ "#D9962E", "#B8741C", "#F0C060" })
local WELNA = paleta({ "#F0EAE0", "#D8D0C4", "#C4BCB4" })

-- Pustynia
Scenki.p_glaz = zloz({ ped = { PIASEK[1], PIASEK[2] }, blysk = SLONCE[1], krag = SLONCE[2], fala = PIASEK[2], fala2 = PIASEK[1], obloki = PIASEK, odlamki = PIASKOWIEC, pekniecia = SLONCE[2], sila = 1.1 })
Scenki.p_skora = zloz({ zbiera = PIASKOWIEC, blysk = PIASEK[1], fala = PIASKOWIEC[2], fala2 = PIASEK[1], obloki = PIASEK, promienie = { SLONCE[1], SLONCE[2] } })
Scenki.p_szklo = zloz({ zbiera = SLONCE, punkt = "Pocisk", wylot = { SLONCE[2], SLONCE[1], SLONCE[3] }, blysk = SLONCE[2], krag = SLONCE[2], bryzg = SLONCE, obloki = { SLONCE[2], SLONCE[3], hex("#5A1F48") }, swieci = true, odlamki = { SLONCE[1], KRYSZTAL[3] }, neon = true })
Scenki.p_wir = zloz({ zbiera = PIASEK, blysk = PIASEK[1], fala = PIASEK[2], fala2 = PIASEK[1], obloki = PIASEK, promienie = { PIASEK[1], PIASEK[2] } })
Scenki.p_kolec = zloz({ zbiera = { KAKTUS[1], KAKTUS[2] }, punkt = "Pocisk", wylot = { KAKTUS[1], KAKTUS[2] }, blysk = KAKTUS[1], krag = KAKTUS[1], bryzg = { KAKTUS[1], KAKTUS[2] }, obloki = { KAKTUS[1], KAKTUS[2] }, odlamki = { KAKTUS[2], KAKTUS[3] } })
Scenki.p_szczypce = zloz({ ped = { SLONCE[2], PIASEK[1] }, pazury = true, krzyz = true, blysk = SLONCE[2], krag = SLONCE[2], fala = PIASEK[2], obloki = PIASEK, odlamki = PIASKOWIEC })
Scenki.p_skok = zloz({ zbiera = { KRYSZTAL[1], KRYSZTAL[2] }, punkt = "Bron", blysk = KRYSZTAL[1], krag = KRYSZTAL[1], fala = KRYSZTAL[2], fala2 = PIASEK[1], obloki = PIASEK, odlamki = PIASKOWIEC, pekniecia = KRYSZTAL[1], slupy = { PIASKOWIEC[1], PIASKOWIEC[2] }, sila = 1.15 })
Scenki.p_oko = zloz({ zbiera = KRYSZTAL, punkt = "Pocisk", blysk = KRYSZTAL[1], krag = KRYSZTAL[1], fala = KRYSZTAL[2], promienie = { KRYSZTAL[1], KRYSZTAL[3] } })
Scenki.p_trzesienie = zloz({ zbiera = { SLONCE[1], PIASEK[2] }, punkt = "Bron", blysk = SLONCE[1], krag = SLONCE[2], fala = SLONCE[2], fala2 = PIASEK[1], obloki = PIASEK, odlamki = PIASKOWIEC, pekniecia = SLONCE[2], sila = 1.2 })
Scenki.p_slonce = zloz({ zbiera = SLONCE, punkt = "Pocisk", wylot = { SLONCE[1], SLONCE[2] }, blysk = SLONCE[1], krag = SLONCE[2], obloki = { SLONCE[2], SLONCE[3], hex("#B8321A") }, swieci = true, odlamki = { SLONCE[1], SLONCE[2] }, neon = true, fala = SLONCE[2], sila = 1.1 })
-- Góry
Scenki.g_szarza = zloz({ ped = { LODGOR[1], SNIEG[3] }, blysk = SNIEG[1], krag = LODGOR[2], fala = LODGOR[1], fala2 = SNIEG[2], obloki = SNIEG, odlamki = GRANIT, pekniecia = LODGOR[1] })
Scenki.g_dzwon = zloz({ zbiera = DZWON, punkt = "Bron", blysk = DZWON[3], krag = DZWON[1], fala = DZWON[1], fala2 = LODGOR[1], obloki = SNIEG, odlamki = GRANIT, pekniecia = DZWON[1] })
Scenki.g_kilof = zloz({ ped = { LODGOR[1], LODGOR[2] }, pazury = true, krzyz = true, blysk = LODGOR[1], krag = LODGOR[2], bryzg = { hex("#E8254B"), hex("#B5143A") }, odlamki = LODGOR, neon = true })
Scenki.g_gwizd = zloz({ zbiera = { LODGOR[1], SNIEG[2] }, blysk = LODGOR[3], krag = LODGOR[1], fala = LODGOR[2], obloki = SNIEG, promienie = { LODGOR[1], LODGOR[2] } })
Scenki.g_piora = zloz({ zbiera = LODGOR, punkt = "Pocisk", wylot = { LODGOR[1], SNIEG[1], SNIEG[2] }, blysk = LODGOR[1], krag = LODGOR[2], obloki = SNIEG, odlamki = LODGOR, neon = true })
Scenki.g_klatka = zloz({ zbiera = { LODGOR[1], SNIEG[2] }, punkt = "Pocisk", wylot = { LODGOR[1], SNIEG[1] }, blysk = LODGOR[1], fala = LODGOR[2], fala2 = SNIEG[2], obloki = SNIEG })
Scenki.g_oddech = zloz({ zbiera = { LODGOR[1], SNIEG[1], SNIEG[2] }, punkt = "Pocisk", wylot = { LODGOR[1], SNIEG[1], SNIEG[2] }, blysk = LODGOR[1], krag = LODGOR[2], fala = LODGOR[1], obloki = SNIEG, odlamki = LODGOR, neon = true, sila = 1.1 })
Scenki.g_sniezka = zloz({ zbiera = SNIEG, punkt = "Bron", blysk = SNIEG[1], krag = LODGOR[1], fala = LODGOR[1], fala2 = SNIEG[2], obloki = SNIEG, odlamki = SNIEG, pekniecia = LODGOR[1], sila = 1.2 })
Scenki.g_dzwon_wielki = zloz({ zbiera = DZWON, punkt = "Bron", blysk = DZWON[3], krag = DZWON[1], fala = DZWON[1], fala2 = DZWON[2], obloki = SNIEG, pekniecia = DZWON[1], sila = 1.2 })
Scenki.g_owca = zloz({ zbiera = { WELNA[1], LODGOR[1] }, punkt = "Bron", blysk = SNIEG[1], krag = LODGOR[2], fala = GRANIT[2], obloki = WELNA, odlamki = GRANIT })
Scenki.g_wiatr = zloz({ zbiera = { LODGOR[1], SNIEG[1] }, punkt = "Pocisk", wylot = { LODGOR[1], SNIEG[1], SNIEG[2] }, blysk = LODGOR[1], krag = LODGOR[2], obloki = SNIEG, odlamki = LODGOR, neon = true })

------------------------------------------------------------------ zwykła walka: cios, krytyk, blok, unik, tarcza, powrót do życia
local function przodKamery(p: Vector3): Vector3
	local v = (workspace.CurrentCamera.CFrame.Position - p) * Vector3.new(1, 0, 1)
	return if v.Magnitude > 0.1 then v.Unit else Vector3.zAxis
end

-- iskry: zaokrąglone smugi rozchodzą się promieniście przodem do kamery (nie gwiazda: każda leci i maleje osobno)
local function iskry(fx, p: Vector3, kolory: { Color3 }, ile: number, r0: number, r1: number, dl: number, szer: number, czas: number)
	local lista = {}
	local f = r(0, 6)
	for i = 1, ile do
		lista[i] = { p = wez(fx, "elipsa", kolory[(i - 1) % #kolory + 1], NEON), kat = f + (i + r(-0.25, 0.25)) / ile * 6.283, m = r(0.65, 1.15) }
	end
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / czas
			if u >= 1 then
				return false
			end
			local cf = doKamery(p, 1.5)
			for _, o in lista do
				local x = r0 + (r1 * o.m - r0) * wybicie(u)
				local g = 1 - u ^ 1.6
				o.p.Size = Vector3.new(math.max(szer * g, 0.05), math.max(dl * o.m * g, 0.05), 0.12)
				o.p.CFrame = cf * CFrame.Angles(0, 0, o.kat) * CFrame.new(0, x, 0)
				o.p.Transparency = 0
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				oddaj(fx, "elipsa", o.p)
			end
		end,
	})
end

-- rdzeń uderzenia: krótki okrągły błysk w dwóch barwach
local function rdzen(fx, p: Vector3, brzeg: Color3, srodek: Color3, promien: number, czas: number)
	local a, b = wez(fx, "elipsa", brzeg, NEON), wez(fx, "elipsa", srodek, NEON)
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			local u = wiek / czas
			if u >= 1 then
				return false
			end
			local g = 2 * promien * (if u < 0.3 then 0.4 + 0.6 * wybicie(u / 0.3) else 1 - gladko((u - 0.3) / 0.7))
			local cf = doKamery(p, 1.6)
			a.Size, a.CFrame, a.Transparency = Vector3.new(math.max(g, 0.05), math.max(g, 0.05), 0.12), cf, 0
			b.Size, b.CFrame, b.Transparency = Vector3.new(math.max(g * 0.6, 0.05), math.max(g * 0.6, 0.05), 0.12), cf * CFrame.new(0, 0, -0.1), 0
			return true
		end,
		zniszcz = function()
			oddaj(fx, "elipsa", a)
			oddaj(fx, "elipsa", b)
		end,
	})
end

local function wybuchCios(fx, p: Vector3, s: number)
	rdzen(fx, p, BURSZTYN, ZLOTO[1], 0.8 * s, 0.16)
	iskry(fx, p, { BURSZTYN, ZLOTO[2], STAL[3] }, 8, 1.5 * s, 3.3 * s, 1.15 * s, 0.34 * s, 0.3)
	obloki(fx, p, przodKamery(p), KURZ, 5, 10, 0.36 * s, 0.38)
end

local function wybuchKrytyk(fx, p: Vector3, s: number)
	rdzen(fx, p, STAL[3], ZLOTO[2], 1.5 * s, 0.24)
	iskry(fx, p, { BURSZTYN, STAL[3], ZLOTO[2] }, 13, 2.6 * s, 6 * s, 2.2 * s, 0.56 * s, 0.46)
	pierscien(fx, doKamery(p, 1.3), STAL[3], 0.6 * s, 4.6 * s, 0.36, 0.03, 0.42 * s)
	obloki(fx, p, przodKamery(p), { PLOMIEN[2], PLOMIEN[3], PLOMIEN[4] }, 9, 15, 0.62 * s, 0.45, true)
	odlamki(fx, p, Vector3.yAxis * 0.4, 1, { BURSZTYN, STAL[3] }, 10, 26, 0.5 * s, 0.6, p.Y - 8, true, NEON)
end

-- blok: okrągła tarcza ze światła błyska przodem do kamery
local function wybuchBlok(fx, p: Vector3, s: number)
	local a, b = wez(fx, "elipsa", LOD_JASNY, NEON), wez(fx, "elipsa", LOD[1], GLADKI)
	local wiek = 0
	fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= 0.34 then
				return false
			end
			local g = 2.7 * s * sprezyscie(wiek / 0.09) * (1 - gladko((wiek - 0.16) / 0.18))
			local cf = doKamery(p, 1.2)
			a.Size, a.CFrame, a.Transparency = Vector3.new(math.max(g, 0.05), math.max(g * 1.12, 0.05), 0.12), cf, 0.3
			b.Size, b.CFrame, b.Transparency = Vector3.new(math.max(g * 0.62, 0.05), math.max(g * 0.7, 0.05), 0.14), cf * CFrame.new(0, 0, -0.08), 0.35
			return true
		end,
		zniszcz = function()
			oddaj(fx, "elipsa", a)
			oddaj(fx, "elipsa", b)
		end,
	})
	pierscien(fx, doKamery(p, 1.5), LOD_JASNY, 1.2 * s, 2.9 * s, 0.3, 0.02, 0.3 * s)
	odlamki(fx, p, Vector3.yAxis * 0.3, 1, { LOD[1], LOD[2], ZLOTO[1] }, 9, 20, 0.42 * s, 0.42, p.Y - 8, true, NEON)
end

-- unik: podmuch spod nóg w miejscu, z którego postać uskoczyła (p = ziemia)
local function wybuchUnik(fx, p: Vector3, s: number)
	pierscien(fx, naZiemi(p), WIATR[2], 0.5 * s, 3.2 * s, 0.34, 0, 0.42 * s)
	obloki(fx, p + Vector3.new(0, 0.5, 0), przodKamery(p), { KURZ[1], KURZ[2] }, 7, 8, 0.5 * s, 0.4)
end

local function wybuchTarcza(fx, p: Vector3, s: number)
	pierscien(fx, doKamery(p, 1.8), LOD_JASNY, 1.2 * s, 3.2 * s, 0.34, 0, 0.36 * s)
	odlamki(fx, p, Vector3.yAxis * 0.3, 1, { LOD_JASNY, LOD[2] }, 8, 16, 0.55 * s, 0.5, p.Y - 8, false, NEON)
end

-- iskra Maga: różowo-fioletowa kulka
local MAGIA = paleta({ "#F0B8FF", "#C04BE8", "#7A2BC4" })
local function wybuchIskra(fx, p: Vector3, s: number)
	rdzen(fx, p, MAGIA[2], MAGIA[1], 0.8 * s, 0.18)
	iskry(fx, p, { MAGIA[2], MAGIA[3] }, 7, 1.6 * s, 3.3 * s, 1.1 * s, 0.34 * s, 0.32)
	pierscien(fx, doKamery(p, 1.4), MAGIA[2], 0.4 * s, 2.3 * s, 0.26, 0.02, 0.24 * s)
	obloki(fx, p, przodKamery(p), { MAGIA[2], MAGIA[3], hex("#4A1F8C") }, 6, 11, 0.36 * s, 0.36, true)
end

-- wskrzeszenie (k.czas = trwanie zdarzenia): wieniec złotych promieni wokół leżącego kota, a gdy wstaje, za plecami
-- rozkładają się skrzydła ze światła. Kot jest widoczny cały czas (dawny biały walec zasłaniał go na sekundę).
Scenki.powrot = {
	start = function(fx, k)
		local A = k.A
		local z = A:cfZiemi().Position
		local h, R = A.wpis.wysokosc, promienPostaci(A) + 0.9
		pierscien(fx, naZiemi(z), ZLOTO[2], 0.8, R * 2.1, 0.6, 0, 0.6, GLADKI)
		pierscien(fx, naZiemi(z), ZLOTO[1], 0.6, R * 1.6, 0.6, 0.2, 0.4, GLADKI)
		zbieranie(fx, function()
			return A:cfZiemi().Position + Vector3.new(0, h * 0.4, 0)
		end, { ZLOTO[1], ZLOTO[2], BURSZTYN }, 16, R + 1.6, k.czas * 0.5, 0.44)
		po(fx, k.czas * 0.12, function()
			promienie(fx, A, 12, R, h * 1.3, k.czas * 0.6, { BURSZTYN, ZLOTO[2], ZLOTO[1] })
		end)
		po(fx, k.czas * 0.5, function()
			pierscien(fx, naZiemi(z), BURSZTYN, 1, R * 2.6, 0.5, 0, 0.7, GLADKI)
		end)
		-- skrzydła: po pięć smukłych piór na stronę, wachlarz od barku w górę i w bok
		local piora = {}
		for i = 1, 10 do
			local n = (i - 1) % 5
			piora[i] = { p = wez(fx, "elipsa", if n % 2 == 0 then BURSZTYN else ZLOTO[2], NEON), str = if i <= 5 then -1 else 1,
				kat = rad(24 + n * 21), l = h * (0.86 - n * 0.09) }
		end
		local wiek, od, trwa = 0, k.czas * 0.55, k.czas * 0.45 + 0.35
		fx:dodaj({
			krok = function(_, d)
				wiek += d
				local t = wiek - od
				if t >= trwa then
					return false
				end
				local g = if t <= 0 then 0 else sprezyscie(t / 0.24) * (1 - gladko((t - trwa + 0.25) / 0.25))
				local machniecie = 0.16 * math.sin(t * 9)
				local plecy = A:cfZiemi() * CFrame.new(0, h * 0.42, promienPostaci(A) * 0.55)
				for _, o in piora do
					local kat = o.kat * (0.35 + 0.65 * math.clamp(g, 0, 1)) + machniecie
					local l = math.max(o.l * g, 0.05)
					o.p.Size = Vector3.new(math.max(h * 0.13 * g, 0.05), l, 0.14)
					o.p.CFrame = plecy * CFrame.new(o.str * 0.35, 0, 0) * CFrame.Angles(0, 0, -o.str * kat) * CFrame.new(0, l * 0.5 + 0.3, 0)
					o.p.Transparency = if g < 0.03 then 1 else 0
				end
				return true
			end,
			zniszcz = function()
				for _, o in piora do
					oddaj(fx, "elipsa", o.p)
				end
			end,
		})
	end,
}

-- leczenie: duże zielone plusy płyną w górę wokół postaci i dwa zielone kręgi (p = ziemia pod postacią)
local function wybuchLeczenie(fx, p: Vector3, s: number)
	local ZIELEN = { hex("#12A83E"), hex("#35CC55") }
	local lista = {}
	for i = 1, 9 do
		local kol = ZIELEN[i % 2 + 1]
		lista[i] = { a = wez(fx, "blok", kol, NEON), b = wez(fx, "blok", kol, NEON), kat = i / 9 * 6.283, opoz = (i * 4 % 9) * 0.045, g = r(1, 1.5) * s }
	end
	local wiek = 0
	fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= 1.2 then
				return false
			end
			for _, o in lista do
				local u = math.clamp((wiek - o.opoz) / 0.8, 0, 1)
				local g = math.max(o.g * math.max(math.sin(math.pi * u), 0) ^ 0.6, 0.05)
				local cf = doKamery(p + Vector3.new(math.cos(o.kat) * 2.2 * s, (0.4 + u * 5.2) * s, math.sin(o.kat) * 2.2 * s), 0.2)
				o.a.Size, o.a.CFrame = Vector3.new(g, g * 0.36, 0.16), cf
				o.b.Size, o.b.CFrame = Vector3.new(g * 0.36, g, 0.16), cf
				local t = if u <= 0 or u >= 1 then 1 else 0
				o.a.Transparency, o.b.Transparency = t, t
			end
			return true
		end,
		zniszcz = function()
			for _, o in lista do
				oddaj(fx, "blok", o.a)
				oddaj(fx, "blok", o.b)
			end
		end,
	})
	pierscien(fx, naZiemi(p), ZIELEN[1], 0.8 * s, 4.4 * s, 0.5, 0, 0.6 * s)
	pierscien(fx, naZiemi(p), ZIELEN[2], 0.6 * s, 3.4 * s, 0.5, 0.2, 0.4 * s)
end

local function iskraMaga(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local g = fx:czesc({ Name = "IskraMaga", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.62, Color = MAGIA[1] })
	local o = fx:czesc({ Name = "IskraMagaPlaszcz", Shape = Enum.PartType.Ball, Size = Vector3.one * 1, Color = MAGIA[2], Transparency = 0.4 })
	fx:trail(g, Vector3.new(0, 0.28, 0), Vector3.new(0, -0.28, 0), MAGIA[2], 0.26, 1)
	local krazy = { wez(fx, "kula", MAGIA[2], NEON), wez(fx, "kula", MAGIA[3], NEON), wez(fx, "kula", MAGIA[1], NEON) }
	local wiek = 0
	opcje.wLocie = function(cf: CFrame, _u: number, d: number)
		wiek += d
		for i, p in krazy do
			local kat = wiek * 20 + i * 2.094
			p.Size = Vector3.one * 0.28
			p.CFrame = cf * CFrame.new(math.cos(kat) * 0.7, math.sin(kat) * 0.7, 0.35)
			p.Transparency = 0
		end
	end
	opcje.poLocie = function()
		for _, p in krazy do
			oddaj(fx, "kula", p)
		end
		table.clear(krazy)
	end
	return fx.lotPocisku(fx, { { g, CFrame.identity }, { o, CFrame.identity } }, od, do_, czas, opcje)
end

------------------------------------------------------------------ pociski
local function strzalaTrujaca(fx, od: Vector3, do_: Vector3, czas: number, opcje, bezStrzaly: boolean?)
	local drzewce = fx:czesc({ Name = "Strzala", Size = Vector3.new(0.13, 0.13, 1.7), Color = hex("#E0B07A"), Material = GLADKI })
	local grot = fx:czesc({ Name = "StrzalaGrot", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.62, Color = TRUCIZNA[1] })
	local otoczka = fx:czesc({ Name = "StrzalaJad", Shape = Enum.PartType.Ball, Size = Vector3.one * 1.05, Color = TRUCIZNA[2], Transparency = 0.45 })
	local l1 = fx:czesc({ Name = "StrzalaLotka", Size = Vector3.new(0.4, 0.04, 0.4), Color = TRUCIZNA[4], Material = GLADKI })
	local l2 = fx:czesc({ Name = "StrzalaLotka", Size = Vector3.new(0.04, 0.4, 0.4), Color = TRUCIZNA[4], Material = GLADKI })
	fx:trail(drzewce, Vector3.new(0, 0.3, 0.5), Vector3.new(0, -0.3, 0.5), TRUCIZNA[2], 0.3, 1)
	fx:trail(drzewce, Vector3.new(0.3, 0, 0.6), Vector3.new(-0.3, 0, 0.6), TRUCIZNA[4], 0.42, 1)
	if opcje.luk == nil then
		opcje.luk = 0.7
	end
	local spirala = {}
	for i = 1, 10 do
		spirala[i] = wez(fx, "kula", if i % 2 == 0 then TRUCIZNA[4] else TRUCIZNA[1], NEON)
	end
	local wiek, nast = 0, 0
	opcje.wLocie = function(cf: CFrame, _u: number, d: number)
		wiek += d
		for i, p in spirala do
			local j = math.ceil(i / 2)
			local kat = wiek * 22 - j * 0.75 + (if i % 2 == 0 then math.pi else 0)
			local R = 0.32 + 0.13 * j
			p.Size = Vector3.one * (0.42 - 0.055 * j)
			p.CFrame = cf * CFrame.new(math.cos(kat) * R, math.sin(kat) * R, -0.5 + 0.5 * j)
			p.Transparency = 0
		end
		nast -= d
		if nast <= 0 then
			nast = 0.045
			kleby(fx, { { poz = cf.Position + Vector3.new(r(-0.2, 0.2), -0.1, r(-0.2, 0.2)), v = Vector3.new(0, -1, 0), r = r(0.16, 0.28), zycie = 0.45, paleta = GAZ, neon = 0.5 } }, 0.5, -12)
		end
	end
	opcje.poLocie = function()
		for _, p in spirala do
			oddaj(fx, "kula", p)
		end
		table.clear(spirala)
		grot.Transparency, otoczka.Transparency = 1, 1 -- bańka jadu pękła, w celu zostaje sama strzała
	end
	if bezStrzaly then -- proca: leci sam kamyk w bańce jadu
		drzewce.Transparency, l1.Transparency, l2.Transparency = 1, 1, 1
		grot.Size, otoczka.Size = Vector3.one * 0.8, Vector3.one * 1.3
	end
	return fx.lotPocisku(fx, { { drzewce, CFrame.identity }, { grot, CFrame.new(0, 0, -0.9) }, { otoczka, CFrame.new(0, 0, -0.85) },
		{ l1, CFrame.new(0, 0, 0.66) }, { l2, CFrame.new(0, 0, 0.66) } }, od, do_, czas, opcje)
end

local function kulaOgnia(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local g = fx:czesc({ Name = "KulaOgnia", Shape = Enum.PartType.Ball, Size = Vector3.one * 1.15, Color = OGIEN[1] })
	local o = fx:czesc({ Name = "KulaOgniaPlaszcz", Shape = Enum.PartType.Ball, Size = Vector3.one * 1.65, Color = OGIEN[3], Material = GLADKI, Transparency = 0.45 })
	-- jedna słaba lampka: dawna (zasięg 14, jasność 3) barwiła całego potwora na pomarańczowo
	opcje.swiatlo = fx:nowa("PointLight", { Color = OGIEN[3], Range = 8, Brightness = 1, Shadows = false }, g)
	local ogony = {}
	for i = 1, 4 do
		for j = 1, 4 do
			table.insert(ogony, { p = wez(fx, "kula", PLOMIEN[math.min(j, 2)], NEON), i = i, j = j })
		end
	end
	local wiek, nast = 0, 0
	opcje.wLocie = function(cf: CFrame, u: number, d: number)
		wiek += d
		local puls = 1 + 0.09 * math.sin(wiek * 40)
		g.Size = Vector3.one * 1.15 * puls
		o.Size = Vector3.one * 1.65 * (2 - puls)
		for _, t in ogony do
			local kat = t.i / 4 * 6.28 + wiek * 9
			local R = (0.5 + 0.12 * math.sin(wiek * 26 + t.i * 2 + t.j)) * (1 - 0.14 * t.j)
			local w = (1.0 - 0.19 * t.j) * math.min(1, wiek * 12)
			t.p.Size = Vector3.one * math.max(w, 0.05)
			t.p.CFrame = cf * CFrame.new(math.cos(kat) * R, math.sin(kat) * R, 0.1 + 0.52 * t.j)
			t.p.Transparency = 0
		end
		nast -= d
		if nast <= 0 and u < 0.97 then
			nast = 0.03
			kleby(fx, { { poz = (cf * CFrame.new(r(-0.4, 0.4), r(-0.4, 0.4), 1.6)).Position, v = Vector3.new(r(-1, 1), r(0.5, 2), r(-1, 1)), r = r(0.3, 0.55), zycie = r(0.32, 0.5),
				paleta = { PLOMIEN[2], PLOMIEN[5], PLOMIEN[5] }, neon = 0.25 } }, 2, 3)
		end
	end
	opcje.poLocie = function()
		for _, t in ogony do
			oddaj(fx, "kula", t.p)
		end
		table.clear(ogony)
	end
	return fx.lotPocisku(fx, { { g, CFrame.identity }, { o, CFrame.identity } }, od, do_, czas, opcje)
end

-- lodowy kryształ: podłużny, wiruje wokół osi lotu, trzy odłamki krążą, z tyłu śnieżny ogon
local function krysztalLodu(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local a = fx:czesc({ Name = "Sopel", Size = Vector3.new(0.75, 0.75, 1.9), Color = LOD[3], Material = GLADKI })
	local b = fx:czesc({ Name = "SopelRdzen", Size = Vector3.new(0.5, 0.5, 2.5), Color = LOD[1], Material = GLADKI })
	opcje.obrot = 9
	fx:trail(a, Vector3.new(0, 0.35, 0.6), Vector3.new(0, -0.35, 0.6), LOD_JASNY, 0.32, 1)
	local krazy = {}
	for i = 1, 6 do
		krazy[i] = wez(fx, "blok", if i % 2 == 0 then LOD[2] else LOD[1], GLADKI)
	end
	local wiek, nast = 0, 0
	opcje.wLocie = function(cf: CFrame, u: number, d: number)
		wiek += d
		for i, p in krazy do
			local kat = wiek * 15 + i * 1.05
			p.Size = Vector3.new(0.24, 0.24, 0.6)
			p.CFrame = cf * CFrame.new(math.cos(kat) * 0.95, math.sin(kat) * 0.95, 0.2 + 0.14 * i)
			p.Transparency = 0
		end
		nast -= d
		if nast <= 0 and u < 0.97 then
			nast = 0.028
			kleby(fx, { { poz = (cf * CFrame.new(r(-0.4, 0.4), r(-0.4, 0.4), 1.3)).Position, v = Vector3.new(r(-1, 1), r(-1, 1), r(-1, 1)), r = r(0.24, 0.48), zycie = r(0.3, 0.48), paleta = { LOD[1], LOD[2] } } }, 2, -3)
		end
	end
	opcje.poLocie = function()
		for _, p in krazy do
			oddaj(fx, "blok", p)
		end
		table.clear(krazy)
	end
	return fx.lotPocisku(fx, { { a, CFrame.identity }, { b, CFrame.Angles(0, 0, 0.78) } }, od, do_, czas, opcje)
end

------------------------------------------------------------------ statusy na postaci
-- podpalenie: kreskówkowe płomienie na ciele, przy tyknięciu buchają
local function wygladPlomyki(fx, aktor)
	local w = aktor.wpis
	local h = w.wysokosc
	local s = math.clamp(h / 6, 0.8, 1.7)
	local o = { aktor = aktor, zniszczona = false, wiek = 0, pulsy = 0, jez = {} }
	local MIEJSCA = { { -0.4, 0.74, 0.1, 1 }, { 0.42, 0.66, 0.15, 1.15 }, { -0.14, 0.4, 0.46, 0.85 }, { 0.28, 0.2, 0.42, 0.7 }, { 0.04, 0.9, -0.15, 1.2 } }
	for i, m in MIEJSCA do
		o.jez[i] = { m = m, f = i * 1.7, p = plomienWez(fx) }
	end
	function o:krok(d)
		self.wiek += d
		self.pulsy = math.max(0, self.pulsy - d)
		local moc = 1 + 1.6 * self.pulsy
		local cf = self.aktor:cfZiemi()
		for _, j in self.jez do
			local dol = (cf * CFrame.new(j.m[1] * w.szerokosc, j.m[2] * h, -j.m[3] * w.glebokosc)).Position
			local wys = 1.55 * s * j.m[4] * moc * (1 + 0.16 * math.sin(self.wiek * 13 + j.f))
			plomienUstaw(j.p, dol, wys, 0.72 * s * j.m[4] * moc, cf.RightVector * (0.16 * wys * math.sin(self.wiek * 9 + j.f)))
		end
	end
	o.scenkowa = true -- puls także w chwili nałożenia
	function o:puls() -- tyknięcie: ogień bucha, pierścień płomieni u stóp, kłęby dymu nad głową
		self.pulsy = 0.4
		local cf = self.aktor:cfZiemi()
		jezyki(fx, cf.Position, 7, promienPostaci(self.aktor), 1.5 * s, 0.45)
		local lista = {}
		for i = 1, 6 do
			local kat = i / 6 * 6.283
			lista[i] = { poz = cf.Position + Vector3.new(math.cos(kat) * w.szerokosc * 0.4, h * r(0.6, 0.95), math.sin(kat) * w.glebokosc * 0.4), v = Vector3.new(math.cos(kat) * 2, r(4, 8), math.sin(kat) * 2),
				r = r(0.28, 0.5) * s, zycie = r(0.45, 0.7), paleta = { PLOMIEN[2], PLOMIEN[5], PLOMIEN[5] }, neon = 0.3 }
		end
		kleby(fx, lista, 1.5, 4)
	end
	function o:zniszcz()
		if not self.zniszczona then
			self.zniszczona = true
			for _, j in self.jez do
				plomienOddaj(fx, j.p)
			end
		end
	end
	table.insert(fx.ozdoby, o)
	return o
end

-- trucizna: bańki wypływają z ciała i pękają przy głowie; przy tyknięciu tryska ich więcej
local function wygladBable(fx, aktor)
	local w = aktor.wpis
	local h = w.wysokosc
	local s = math.clamp(h / 6, 0.8, 1.7)
	local o = { aktor = aktor, zniszczona = false, wiek = 0, pulsy = 0, b = {} }
	for i = 1, 7 do
		o.b[i] = { p = wez(fx, "kula", TRUCIZNA[(i - 1) % 3 + 2], GLADKI), f = i / 7, kat = i * 2.4, r = r(0.4, 0.75) }
	end
	function o:krok(d)
		self.pulsy = math.max(0, self.pulsy - d)
		self.wiek += d * (if self.pulsy > 0 then 3 else 1)
		local cf = self.aktor:cfZiemi()
		for _, b in self.b do
			local u = (self.wiek * 0.55 + b.f) % 1
			local wielk = b.r * s * math.min(1, u * 4) * (if u > 0.88 then 1 + (u - 0.88) * 5 else 1) * (if self.pulsy > 0 then 1.4 else 1)
			local kat = b.kat + self.wiek * 0.9
			b.p.Size = Vector3.one * math.max(wielk, 0.05)
			b.p.CFrame = cf * CFrame.new(math.cos(kat) * w.szerokosc * 0.52, h * (0.18 + 0.85 * u), math.sin(kat) * w.glebokosc * 0.52)
			b.p.Transparency = if u > 0.97 then 1 elseif u > 0.88 then 0.5 else 0.1
		end
	end
	o.scenkowa = true
	function o:puls()
		self.pulsy = 0.45
		local cf = self.aktor:cfZiemi()
		local lista = {}
		for i = 1, 8 do
			local kat = i / 8 * 6.28
			lista[i] = { poz = cf.Position + Vector3.new(math.cos(kat) * w.szerokosc * 0.4, h * 0.6, math.sin(kat) * w.glebokosc * 0.4),
				v = Vector3.new(math.cos(kat) * 4, r(3, 7), math.sin(kat) * 4), r = r(0.22, 0.42) * s, zycie = r(0.4, 0.6), paleta = { TRUCIZNA[2], TRUCIZNA[3] } }
		end
		kleby(fx, lista, 1.5, -16)
	end
	function o:zniszcz()
		if not self.zniszczona then
			self.zniszczona = true
			for _, b in self.b do
				oddaj(fx, "kula", b.p)
			end
		end
	end
	table.insert(fx.ozdoby, o)
	return o
end

--[[ Wspólna podstawa ozdób statusów: bryły z puli, wiek i puls (nałożenie i każde tyknięcie). rysuj(o, cf, d) ustawia
	bryły; cf = ziemia pod postacią, o.s = skala, o.w = wymiary aktora. gaśnie(o) = krótki efekt przy końcu statusu. ]]
local function nowyStatus(fx, aktor, pulsTrwa: number)
	local w = aktor.wpis
	local o = { aktor = aktor, zniszczona = false, wiek = 0, pulsy = 0, bryly = {}, w = w, s = math.clamp(w.wysokosc / 6, 0.75, 1.7), scenkowa = true }
	function o:bryla(ksztalt: string, kolor: Color3, mat: Enum.Material?): BasePart
		local p = wez(fx, ksztalt, kolor, mat)
		table.insert(self.bryly, { ksztalt, p })
		return p
	end
	function o:krok(d)
		self.wiek += d
		self.pulsy = math.max(0, self.pulsy - d)
		self:rysuj(self.aktor:cfZiemi(), d)
	end
	function o:puls()
		self.pulsy = pulsTrwa
		if self.buch then
			self:buch(self.aktor:cfZiemi())
		end
	end
	function o:zniszcz()
		if not self.zniszczona then
			self.zniszczona = true
			for _, b in self.bryly do
				oddaj(fx, b[1], b[2])
			end
		end
	end
	table.insert(fx.ozdoby, o)
	return o
end

-- ogłuszenie: trzy żółte kurczaczki biegają w kółko nad głową (bez gwiazdek — Paweł)
local function wygladKurczaczki(fx, aktor)
	local o = nowyStatus(fx, aktor, 0.6)
	local s = o.s
	local k = {}
	for i = 1, 3 do
		k[i] = { o:bryla("elipsa", hex("#F4B80A"), GLADKI), o:bryla("kula", hex("#F7C52A"), GLADKI), o:bryla("blok", hex("#EE6A12"), GLADKI),
			o:bryla("elipsa", hex("#DB9A05"), GLADKI), o:bryla("elipsa", hex("#DB9A05"), GLADKI), o:bryla("kula", hex("#2A1A20"), GLADKI), o:bryla("kula", hex("#2A1A20"), GLADKI) }
	end
	local smugi = {}
	for i = 1, 9 do
		smugi[i] = o:bryla("kula", hex("#F0D79A"), GLADKI)
	end
	-- u kota nad głową, u dużych potworów na wysokości głowy (wyżej zasłania je pasek VS)
	function o:nadGlowa(): number
		return math.min(self.w.wysokosc + 0.6 * s, math.max(self.w.wysokosc * 0.84, 6.2))
	end
	function o:rysuj(cf, d)
		local szybko = if self.pulsy > 0 then 1.5 else 1
		self.kat = (self.kat or 0) + d * (if self.pulsy > 0 then 8 else 4.4)
		local c = cf * CFrame.new(0, self:nadGlowa(), 0) * CFrame.Angles(0.16 * math.sin(self.wiek * 2.2), 0, 0.14)
		local R = math.max(1.15 * s, self.w.szerokosc * 0.5)
		for i, b in k do
			local kat = self.kat + i * 2.094
			local skok = math.abs(math.sin(self.wiek * 11 * szybko + i)) * 0.24 * s
			local x = c * CFrame.Angles(0, kat, 0) * CFrame.new(0, skok, R) * CFrame.Angles(0, rad(-90), 0)
			b[1].Size, b[1].CFrame = Vector3.new(0.52, 0.48, 0.66) * s, x
			b[2].Size, b[2].CFrame = Vector3.one * 0.44 * s, x * CFrame.new(0, 0.34 * s, -0.24 * s)
			b[3].Size, b[3].CFrame = Vector3.new(0.17, 0.12, 0.24) * s, x * CFrame.new(0, 0.32 * s, -0.52 * s)
			local mach = 0.5 + 0.7 * math.sin(self.wiek * 26 + i)
			b[4].Size, b[4].CFrame = Vector3.new(0.12, 0.3, 0.42) * s, x * CFrame.new(0.27 * s, 0.04 * s, 0.03) * CFrame.Angles(0, 0, mach)
			b[5].Size, b[5].CFrame = Vector3.new(0.12, 0.3, 0.42) * s, x * CFrame.new(-0.27 * s, 0.04 * s, 0.03) * CFrame.Angles(0, 0, mach * -1)
			b[6].Size, b[6].CFrame = Vector3.one * 0.1 * s, x * CFrame.new(0.15 * s, 0.4 * s, -0.4 * s)
			b[7].Size, b[7].CFrame = Vector3.one * 0.1 * s, x * CFrame.new(-0.15 * s, 0.4 * s, -0.4 * s)
			for _, p in b do
				p.Transparency = 0
			end
			for j = 1, 3 do
				local p = smugi[(i - 1) * 3 + j]
				p.Size = Vector3.one * (0.2 - 0.045 * j) * s
				p.CFrame = c * CFrame.Angles(0, kat - 0.32 - 0.2 * j, 0) * CFrame.new(0, 0, R)
				p.Transparency = 0
			end
		end
	end
	function o:buch(cf)
		pierscien(fx, CFrame.new(0, self:nadGlowa(), 0) * naZiemi(cf.Position), hex("#F4B80A"), 0.5 * s, 2.8 * s, 0.4, 0, 0.4 * s, GLADKI)
	end
	return o
end

-- spowolnienie: lód narasta wokół nóg, śnieżki leniwie krążą, z ciała spada mróz
local function wygladSzron(fx, aktor)
	local o = nowyStatus(fx, aktor, 0.5)
	local s = o.s
	local R = promienPostaci(aktor) - 0.1
	local kr = {}
	for i = 1, 8 do
		kr[i] = { p = o:bryla("blok", if i % 2 == 0 then LOD[2] else LOD[3], GLADKI), q = o:bryla("blok", LOD[1], GLADKI), kat = i / 8 * 6.283 + r(-0.2, 0.2), h = r(0.9, 1.8) * s, po = r(0.2, 0.5), ob = r(0, 3) }
	end
	local tafla = o:bryla("walec", LOD[2], GLADKI)
	local sn = {}
	for i = 1, 8 do
		sn[i] = { p = o:bryla("kula", LOD[1], GLADKI), f = i / 8, kat = i * 2.4, r = r(0.2, 0.34) * s }
	end
	function o:rysuj(cf)
		local ros = sprezyscie(self.wiek / 0.3) * (1 + 0.35 * self.pulsy)
		local c = cf.Position
		for _, k in kr do
			local v = Vector3.new(math.cos(k.kat), 0, math.sin(k.kat))
			local h = k.h * math.max(ros, 0.05)
			local x = CFrame.new(c + v * R) * CFrame.fromAxisAngle(Vector3.yAxis:Cross(v), k.po) * CFrame.Angles(0, k.ob, 0)
			k.p.Size, k.p.CFrame, k.p.Transparency = Vector3.new(h * 0.4, h, h * 0.4), x * CFrame.new(0, h * 0.42, 0), 0
			k.q.Size, k.q.CFrame, k.q.Transparency = Vector3.new(h * 0.24, h * 0.5, h * 0.24), x * CFrame.new(0, h * 0.95, 0) * CFrame.Angles(0, 0.78, 0), 0
		end
		local d = R * 2.3 * math.clamp(ros, 0.05, 1.1)
		tafla.Size, tafla.CFrame, tafla.Transparency = Vector3.new(0.1, d, d), CFrame.new(c + Vector3.new(0, 0.07, 0)) * CFrame.Angles(0, 0, rad(90)), 0.15
		for _, k in sn do
			local u = (self.wiek * 0.28 + k.f) % 1
			local kat = k.kat + self.wiek * 0.7
			k.p.Size = Vector3.one * math.max(k.r * math.min(1, u * 6, (1 - u) * 6), 0.05)
			k.p.CFrame = CFrame.new(c + Vector3.new(math.cos(kat) * R * 1.15, self.w.wysokosc * (0.95 - 0.85 * u), math.sin(kat) * R * 1.15))
			k.p.Transparency = 0
		end
	end
	function o:buch(cf)
		pierscien(fx, naZiemi(cf.Position), LOD_JASNY, 0.6 * s, 3.4 * s, 0.4, 0, 0.45 * s)
	end
	return o
end

-- krwawienie: malinowe krople skapują z ciała; przy tyknięciu chlust na boki (kreskówkowo, bez plam)
local function wygladKropelki(fx, aktor)
	local o = nowyStatus(fx, aktor, 0.4)
	local s = o.s
	local JASNY, CIEMNY = hex("#E8254B"), hex("#B5143A")
	local kr = {}
	for i = 1, 9 do
		kr[i] = { p = o:bryla("elipsa", if i % 3 == 0 then CIEMNY else JASNY, GLADKI), q = o:bryla("kula", if i % 3 == 0 then CIEMNY else JASNY, GLADKI), f = i / 9, kat = i * 2.4, y = r(0.4, 0.8), r = r(0.24, 0.4) * s }
	end
	function o:rysuj(cf)
		local w = self.w
		for _, k in kr do
			local u = (self.wiek * 0.85 + k.f) % 1
			local wisi = math.min(u / 0.35, 1) -- rośnie i wisi, potem spada
			local spada = math.max(0, (u - 0.35) / 0.65)
			local y = w.wysokosc * k.y * (1 - spada * spada)
			local m = cf * CFrame.new(math.cos(k.kat) * w.szerokosc * 0.5, y, math.sin(k.kat) * w.glebokosc * 0.5)
			local g = k.r * wisi * (if self.pulsy > 0 then 1.5 else 1)
			k.q.Size, k.q.CFrame = Vector3.one * math.max(g, 0.05), m
			k.p.Size, k.p.CFrame = Vector3.new(math.max(g * 0.5, 0.05), math.max(g * 1.7, 0.05), math.max(g * 0.5, 0.05)), m * CFrame.new(0, g * 0.6, 0)
			local t = if u > 0.97 then 1 else 0
			k.p.Transparency, k.q.Transparency = t, t
		end
	end
	function o:buch(cf)
		local w = self.w
		local lista = {}
		for i = 1, 10 do
			local kat = i / 10 * 6.283
			local v = Vector3.new(math.cos(kat), 0, math.sin(kat))
			lista[i] = { poz = cf.Position + v * w.szerokosc * 0.4 + Vector3.new(0, w.wysokosc * 0.55, 0), v = v * r(5, 8) + Vector3.new(0, r(3, 8), 0), r = r(0.18, 0.36) * s, zycie = r(0.4, 0.6), paleta = { JASNY, CIEMNY } }
		end
		kleby(fx, lista, 1, -34)
	end
	return o
end

-- zdarty pancerz: pęknięta tarcza rozchodzi się na dwie połowy (przy nałożeniu), potem płytki ciągle odpadają
local function wygladPekniety(fx, aktor)
	local o = nowyStatus(fx, aktor, 1)
	local s = o.s
	local pl = {}
	for i = 1, 6 do
		pl[i] = { p = o:bryla("blok", METAL[(i - 1) % 3 + 1], GLADKI), f = i / 6, kat = i * 2.4, y = r(0.55, 0.85), w = Vector3.new(r(0.55, 0.8), r(0.45, 0.65), 0.14) * s, o = r(0, 6) }
	end
	local pol = {}
	for i = 1, 2 do -- połowa: ciemny brzeg, płyta i dół zwężony obróconym klockiem
		pol[i] = { o:bryla("blok", hex("#5B3A2E"), GLADKI), o:bryla("blok", METAL[1], GLADKI), o:bryla("blok", hex("#5B3A2E"), GLADKI), o:bryla("blok", METAL[2], GLADKI) }
	end
	function o:rysuj(cf)
		local w = self.w
		for _, k in pl do
			local u = (self.wiek * 0.6 + k.f) % 1
			local wisi = math.min(u / 0.2, 1)
			local sp = math.max(0, (u - 0.3) / 0.7)
			local R = 0.5 + 0.22 * sp
			local y = math.max(w.wysokosc * (k.y - 0.95 * sp * sp), 0.1)
			k.p.Size = k.w * math.max(wisi * (1 - sp ^ 6), 0.05)
			k.p.CFrame = cf * CFrame.new(math.cos(k.kat) * w.szerokosc * R * 1.1, y, math.sin(k.kat) * w.glebokosc * R * 1.1) * CFrame.Angles(k.o + sp * 7, k.o, sp * 4)
			k.p.Transparency = 0
		end
		local u = 1 - self.pulsy
		local widac = self.pulsy > 0
		local rozst = gladko((u - 0.22) / 0.35)
		local g = sprezyscie(u / 0.16) * (1 - gladko((u - 0.75) / 0.25)) * 1.15 * s
		local x = doKamery(cf.Position + Vector3.new(0, w.wysokosc * 0.62, 0), promienPostaci(self.aktor) + 0.6)
		for i, b in pol do
			local str = if i == 1 then -1 else 1
			local q = x * CFrame.new(str * (0.36 + 0.5 * rozst) * g, 0.5 * rozst * (1 - rozst) * g - 0.5 * rozst * rozst * g, 0) * CFrame.Angles(0, 0, str * -0.45 * rozst)
			local t = if widac and g > 0.06 then 0 else 1
			local gg = math.max(g, 0.05)
			b[1].Size, b[1].CFrame = Vector3.new(0.82, 1.12, 0.12) * gg, q * CFrame.new(0, 0.2 * gg, 0)
			b[2].Size, b[2].CFrame = Vector3.new(0.62, 0.92, 0.16) * gg, q * CFrame.new(0, 0.2 * gg, -0.04 * gg)
			b[3].Size, b[3].CFrame = Vector3.new(0.72, 0.72, 0.12) * gg, q * CFrame.new(str * -0.08 * gg, -0.42 * gg, 0.01) * CFrame.Angles(0, 0, 0.78)
			b[4].Size, b[4].CFrame = Vector3.new(0.52, 0.52, 0.16) * gg, q * CFrame.new(str * -0.08 * gg, -0.42 * gg, -0.03 * gg) * CFrame.Angles(0, 0, 0.78)
			for _, p in b do
				p.Transparency = t
			end
		end
	end
	return o
end

-- kamienna skóra: głazy ze złotą żyłą krążą wokół ciała jak tarcza
local function wygladGlazy(fx, aktor)
	local o = nowyStatus(fx, aktor, 0.45)
	local s = o.s
	local gl = {}
	for i = 1, 7 do
		gl[i] = { p = o:bryla("blok", GLAZ[(i - 1) % 3 + 1], GLADKI), z = o:bryla("blok", ZLOTO[2], NEON), kat = i / 7 * 6.283, y = 0.3 + 0.5 * ((i * 3) % 7) / 7, w = Vector3.new(r(0.7, 1), r(0.8, 1.15), r(0.4, 0.55)) * s, o = r(-0.3, 0.3) }
	end
	function o:rysuj(cf)
		local R = (promienPostaci(self.aktor) + 0.35) * (1 - 0.35 * self.pulsy)
		local ros = math.max(sprezyscie(self.wiek / 0.3), 0.05)
		for i, k in gl do
			local kat = k.kat + self.wiek * 0.9
			local x = CFrame.new(cf.Position) * CFrame.Angles(0, kat, 0) * CFrame.new(0, self.w.wysokosc * k.y + 0.14 * math.sin(self.wiek * 2.4 + i), R) * CFrame.Angles(0, 0, k.o)
			k.p.Size, k.p.CFrame, k.p.Transparency = k.w * ros, x, 0
			k.z.Size, k.z.CFrame, k.z.Transparency = Vector3.new(k.w.X * 0.14, k.w.Y * 0.8, k.w.Z * 1.06) * ros, x * CFrame.Angles(0, 0, 0.5), 0
		end
	end
	return o
end

-- bariera: bańka i sześć świetlnych płytek krążących po jej powierzchni
local function wygladKopula(fx, aktor)
	local o = nowyStatus(fx, aktor, 0.45)
	local h = aktor.wpis.wysokosc
	local R = math.max(promienPostaci(aktor), h * 0.5) + 0.6
	local b = o:bryla("kula", hex("#6FE3FF"), Enum.Material.ForceField)
	local pl = {}
	for i = 1, 8 do
		pl[i] = { p = o:bryla("blok", if i % 2 == 0 then LOD[4] else LOD_JASNY, NEON), kat = i / 8 * 6.283, y = if i % 2 == 0 then 0.28 else -0.22 }
	end
	function o:rysuj(cf)
		local c = cf.Position + Vector3.new(0, h * 0.5, 0)
		local rr = R * math.max(sprezyscie(self.wiek / 0.25), 0.1) * (1 + 0.25 * self.pulsy)
		b.Size, b.CFrame, b.Transparency = Vector3.one * rr * 2, CFrame.new(c), 0
		for i, k in pl do
			local kat = k.kat + self.wiek * (if i % 2 == 0 then 0.8 else -0.8)
			local n = Vector3.new(math.cos(kat), k.y, math.sin(kat)).Unit
			local m = c + n * rr
			local g = R * 0.36 * (1 + 0.8 * self.pulsy)
			k.p.Size, k.p.CFrame, k.p.Transparency = Vector3.new(g, g, 0.08), CFrame.lookAt(m, m + n) * CFrame.Angles(0, 0, 0.78), 0.4
		end
	end
	return o
end

-- skupienie: złoty krąg z kreskami pod nogami i promienie sunące w górę
local function wygladCelownik(fx, aktor)
	local o = nowyStatus(fx, aktor, 0.5)
	local R = promienPostaci(aktor) + 0.2
	local N = 14
	local seg, kr, pr = {}, {}, {}
	for i = 1, N do
		seg[i] = o:bryla("blok", ZLOTO[2], NEON)
	end
	for i = 1, 4 do
		kr[i] = o:bryla("blok", ZLOTO[2], NEON)
	end
	for i = 1, 8 do
		pr[i] = { p = o:bryla("elipsa", ZLOTO[(i - 1) % 2 + 1], NEON), f = i / 8, kat = i * 2.4 }
	end
	function o:rysuj(cf)
		local c = CFrame.new(cf.Position + Vector3.new(0, 0.12, 0)) * CFrame.Angles(0, self.wiek * 1.1, 0)
		local rr = R * (1 + 0.06 * math.sin(self.wiek * 5) + 0.5 * self.pulsy)
		for i, p in seg do
			p.Size, p.CFrame, p.Transparency = Vector3.new(2 * math.pi * rr / N * 0.8, 0.08, 0.2), c * CFrame.Angles(0, i / N * 6.283, 0) * CFrame.new(0, 0, rr), 0
		end
		for i, p in kr do
			p.Size, p.CFrame, p.Transparency = Vector3.new(0.22, 0.09, 0.9), c * CFrame.Angles(0, i / 4 * 6.283, 0) * CFrame.new(0, 0, rr), 0
		end
		for _, k in pr do
			local u = (self.wiek * 0.7 + k.f) % 1
			local g = math.sin(math.pi * u)
			k.p.Size = Vector3.new(0.05 + 0.08 * g, math.max(1.1 * o.s * g, 0.05), 0.05 + 0.08 * g)
			k.p.CFrame = CFrame.new(cf.Position + Vector3.new(math.cos(k.kat) * R, self.w.wysokosc * 0.95 * u, math.sin(k.kat) * R))
			k.p.Transparency = if g < 0.05 then 1 else 0
		end
	end
	return o
end

-- sen (spowolnienie pyłkiem Gębokwiatu): duże „Z” z ciemnym brzegiem odpływają znad głowy, wokół opada złoty pyłek
local function wygladSen(fx, aktor)
	local o = nowyStatus(fx, aktor, 0.8)
	local s = o.s
	local R = promienPostaci(aktor) + 0.3
	local lit, py = {}, {}
	for i = 1, 3 do
		local b = {}
		for j = 1, 6 do
			b[j] = o:bryla("blok", if j <= 3 then hex("#3A2F96") else hex("#B9C6FF"), GLADKI)
		end
		lit[i] = { b = b, f = i / 3 }
	end
	for i = 1, 8 do
		py[i] = { p = o:bryla("kula", PYLEK[i % 2 + 1], NEON), f = i / 8, kat = i * 2.4, r = r(0.2, 0.34) * s }
	end
	local bieg = 0
	function o:rysuj(cf, d)
		bieg += d * (0.5 + 1.1 * math.min(self.pulsy, 1))
		local glowa = cf.Position + Vector3.new(0, self.w.wysokosc * 0.95, 0)
		for _, l in lit do
			local u = (bieg + l.f) % 1
			local g = math.max((0.8 + 0.8 * u) * s * math.min(1, u * 7, (1 - u) * 5), 0.05)
			local x = doKamery(glowa + Vector3.new(0, (0.4 + 2.6 * u) * s, 0), 0.6) * CFrame.new((-0.4 - 1.3 * u) * s, 0, 0) * CFrame.Angles(0, 0, rad(-10) + 0.2 * math.sin(self.wiek * 3 + l.f * 6))
			for j, p in l.b do
				local k = (j - 1) % 3
				local brzeg = if j <= 3 then 0.2 else 0
				local dl = (if k == 2 then 0.98 else 0.85) + brzeg
				p.Size = Vector3.new(dl, 0.22 + brzeg, 0.1) * g
				p.CFrame = x * CFrame.new(0, (if k == 0 then 0.38 elseif k == 1 then -0.38 else 0) * g, if j <= 3 then 0 else -0.08 * g)
					* CFrame.Angles(0, 0, if k == 2 then rad(-47) else 0)
				p.Transparency = 0
			end
		end
		for _, k in py do
			local u = (self.wiek * 0.35 + k.f) % 1
			local kat = k.kat + self.wiek * 0.9
			k.p.Size = Vector3.one * math.max(k.r * math.min(1, u * 6, (1 - u) * 6), 0.05)
			k.p.CFrame = CFrame.new(cf.Position + Vector3.new(math.cos(kat) * R, self.w.wysokosc * (1 - 0.9 * u), math.sin(kat) * R))
			k.p.Transparency = 0
		end
	end
	return o
end

-- kamuflaż Zwijogona: dwa kręgi liści krążą wokół ciała, trzeci leży na ziemi
local function wygladKamuflaz(fx, aktor)
	local o = nowyStatus(fx, aktor, 0.7)
	local s = o.s
	local R = promienPostaci(aktor) + 0.7
	local li = {}
	for i = 1, 22 do
		li[i] = o:bryla("elipsa", LISC[(i - 1) % 3 + 1], GLADKI)
	end
	local obieg = 0
	function o:rysuj(cf, d)
		obieg += d * (1.5 + 5 * self.pulsy)
		local c = CFrame.new(cf.Position)
		for i, p in li do
			if i <= 12 then
				local gora = i % 2 == 0
				local kat = (i / 12) * 6.283 + obieg * (if gora then 1 else -1)
				p.Size = Vector3.new(0.44, 0.1, 0.95) * s
				p.CFrame = c * CFrame.Angles(0, kat, 0) * CFrame.new(R, self.w.wysokosc * (if gora then 0.78 else 0.36) + 0.25 * math.sin(self.wiek * 3 + i), 0)
					* CFrame.Angles(rad(35) * math.sin(self.wiek * 4 + i), 0, rad(50))
			else
				p.Size = Vector3.new(0.5, 0.1, 1) * s
				p.CFrame = c * CFrame.Angles(0, i / 10 * 6.283 - obieg * 0.4, 0) * CFrame.new(R * 1.1, 0.1, 0) * CFrame.Angles(0, rad(25), 0)
			end
			p.Transparency = 0
		end
	end
	function o:buch(cf)
		liscie(fx, cf.Position + Vector3.new(0, self.w.wysokosc * 0.5, 0), 10, 11, s, 0.9)
	end
	return o
end

-- pnącza (ogłuszenie korzeniami): dwa sploty wokół ciała z liśćmi; przy pulsie zaciskają się
local function wygladPnacza(fx, aktor)
	local o = nowyStatus(fx, aktor, 0.4)
	local s = o.s
	local R = promienPostaci(aktor) + 0.15
	local N = 12
	local se, li = {}, {}
	for i = 1, 2 * N do
		se[i] = o:bryla("blok", if i <= N then hex("#6A4A2A") else LISC[2], GLADKI)
	end
	for i = 1, 6 do
		li[i] = o:bryla("elipsa", LISC[i % 2 * 2 + 1], GLADKI)
	end
	function o:rysuj(cf)
		local c = cf.Position
		local rr = R * (2 - sprezyscie(self.wiek / 0.25)) * (1 - 0.35 * self.pulsy)
		local function pkt(j: number, pas: number): Vector3
			local kat = j / N * 6.283 + pas * 0.6
			local fala = 0.14 * self.w.wysokosc * math.sin(kat + pas * 2.2 + self.wiek * 1.5)
			return c + Vector3.new(math.cos(kat) * rr, self.w.wysokosc * (0.2 + 0.24 * pas) + fala, math.sin(kat) * rr)
		end
		for i, p in se do
			local pas = if i <= N then 0 else 1
			local a, b = pkt(i, pas), pkt(i + 1, pas)
			p.Size = Vector3.new(0.4 * s, 0.4 * s, (b - a).Magnitude * 1.2)
			p.CFrame = CFrame.lookAt(a, b) * CFrame.new(0, 0, (b - a).Magnitude * -0.5)
			p.Transparency = 0
		end
		for i, p in li do
			local a = pkt(i * 2, i % 2)
			local v = (a - c) * Vector3.new(1, 0, 1)
			p.Size = Vector3.new(0.4, 0.1, 0.85) * s
			p.CFrame = CFrame.lookAt(a + v * 0.12, a + v) * CFrame.Angles(rad(30) + 0.2 * math.sin(self.wiek * 4 + i), 0, 0)
			p.Transparency = 0
		end
	end
	return o
end

local function kamykTrujacy(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	return strzalaTrujaca(fx, od, do_, czas, opcje, true)
end

--[[ PASYWKI (22.12.2026, Paweł: „jak są jeszcze jakieś skille bez animacji zróbmy takie”): pasywka działa cały czas, więc
	pokazuje się raz, krótko (ok. 0,7 s), zanim padnie pierwszy cios. Nazwa scenki = "pasywka_" .. id z danych silnika. ]]
local function piers(A): Vector3
	return A:cfZiemi().Position + Vector3.new(0, A.wpis.wysokosc * 0.5, 0)
end
local function lapa(A): Vector3
	local b = A:punkt("Bron")
	return if b then b.Position else piers(A)
end
local PASYWKI = {
	-- Wojownik
	kolos = function(fx, k) -- kamienny wieniec wyrasta wokół stóp
		local z = k.A:cfZiemi().Position
		slupy(fx, z, 8, promienPostaci(k.A) + 0.9, 1.5, 0.5, 0.45, GLAZ[1], GLAZ[3])
		pierscien(fx, naZiemi(z), ZLOTO[2], 0.8, 4.2, 0.45, 0.06, 0.5, GLADKI)
		kurz(fx, z, k.kier, 8, 1.1, 9)
	end,
	mur_tarczy = function(fx, k) -- tarcza ze światła rozkłada się przed kotem
		wybuchBlok(fx, piers(k.A) + k.kier * 1.2, 1.15)
		pierscien(fx, naZiemi(k.A:cfZiemi().Position), METAL[2], 0.8, 3.6, 0.42, 0.05, 0.45, GLADKI)
	end,
	rozdzieracz = function(fx, k) -- pancerz wroga pęka jeszcze przed walką
		local p = k.punkt
		pazury(fx, p, rad(-32), k.s * 0.8, 0)
		odlamki(fx, p, Vector3.yAxis * 0.5 - k.kier * 0.3, 1, METAL, 9, 17, 0.6 * k.s, 0.75, k.ziemia.Y)
		blysk(fx, k.D, METAL[1], 0.08)
	end,
	furia = function(fx, k) -- płomienie gniewu wokół stóp
		jezyki(fx, k.A:cfZiemi().Position, 8, promienPostaci(k.A) + 0.5, 2, 0.75)
		promienie(fx, k.A, 7, promienPostaci(k.A) + 0.2, k.A.wpis.wysokosc, 0.7, { PLOMIEN[1], PLOMIEN[2], PLOMIEN[3] })
	end,
	bitewny_rytm = function(fx, k) -- dwa uderzenia bębna
		local z = naZiemi(k.A:cfZiemi().Position)
		for i = 0, 1 do
			pierscien(fx, z, if i == 0 then ZLOTO[2] else STAL[3], 0.8, 4.4, 0.4, i * 0.24, 0.6, GLADKI)
		end
		promienie(fx, k.A, 8, promienPostaci(k.A) + 0.4, k.A.wpis.wysokosc, 0.7, ZLOTO)
	end,
	-- Zwiadowca
	zwinnosc = function(fx, k) -- wiatr owija nogi
		local z = k.A:cfZiemi().Position
		for i = 0, 2 do
			pierscien(fx, CFrame.new(0, i * 1.1, 0) * naZiemi(z), WIATR[i + 1], 2.8 - i * 0.4, 1.3, 0.42, i * 0.1, 0.34)
		end
		kurz(fx, z, k.kier * -1, 7, 0.9, 9)
	end,
	oko_lowcy = function(fx, k) -- celownik zatrzaskuje się na wrogu
		local D = k.D
		celownik(fx, function()
			return D:cfZiemi().Position + Vector3.new(0, D.wpis.wysokosc * 0.5, 0)
		end, promienPostaci(D) + 0.6, 4.4 * k.s, 2.3 * k.s, 0.3, 0.3, BURSZTYN)
	end,
	przyplyw_adrenaliny = function(fx, k)
		zbieranie(fx, function()
			return piers(k.A)
		end, WIATR, 14, 3.4, 0.45, 0.4)
		promienie(fx, k.A, 8, promienPostaci(k.A) + 0.3, k.A.wpis.wysokosc * 1.1, 0.75, WIATR)
	end,
	seria = function(fx, k) -- trzy szybkie błyski na broni
		for i = 0, 2 do
			po(fx, i * 0.15, function()
				local p = lapa(k.A)
				rdzen(fx, p, BURSZTYN, ZLOTO[1], 0.5 + 0.12 * i, 0.16)
				iskry(fx, p, { BURSZTYN, ZLOTO[2] }, 6, 0.9, 2.1 + 0.3 * i, 0.8, 0.24, 0.26)
			end)
		end
	end,
	-- Mag
	przeplyw_many = function(fx, k)
		zbieranie(fx, function()
			return piers(k.A)
		end, { LOD_JASNY, LOD[3], LOD[4] }, 16, 3.6, 0.5, 0.46)
		pierscien(fx, naZiemi(k.A:cfZiemi().Position), LOD_JASNY, 3.8, 1, 0.5, 0, 0.45)
	end,
	kumulowanie_trucizny = function(fx, k) -- trucizna bulgocze na broni
		local p = lapa(k.A)
		obloki(fx, p, przodKamery(p), GAZ, 8, 10, 0.34, 0.6, true)
		bryzg(fx, p, Vector3.yAxis, TRUCIZNA, 9, 10, 0.75, -28)
	end,
	skupiona_magia = function(fx, k)
		zbieranie(fx, function()
			return lapa(k.A)
		end, MAGIA, 14, 2.8, 0.45, 0.38)
		po(fx, 0.42, function()
			rdzen(fx, lapa(k.A), MAGIA[2], MAGIA[1], 0.95, 0.26)
		end)
	end,
	magiczny_pocisk = function(fx, k) -- trzy iskry magii obiegają broń i pękają
		local p = lapa(k.A)
		rdzen(fx, p, MAGIA[2], MAGIA[1], 0.6, 0.2)
		iskry(fx, p, { MAGIA[2], MAGIA[3] }, 8, 1.1, 2.9, 1, 0.3, 0.42)
		pierscien(fx, doKamery(p, 1.2), MAGIA[2], 0.4, 2, 0.36, 0.05, 0.24)
	end,
	-- legendarna (D-094): złoty znak, że kot wróci raz do walki
	wskrzeszenie = function(fx, k)
		local z = k.A:cfZiemi().Position
		snop(fx, z, 9, 1.5, ZLOTO[2], ZLOTO[1], 0.65)
		pierscien(fx, naZiemi(z), ZLOTO[2], 0.8, 4, 0.5, 0, 0.5, GLADKI)
	end,
}
for id, f in PASYWKI do
	Scenki["pasywka_" .. id] = { start = f }
end

M.POCISKI = { iskra_candy = iskraMaga, krysztal_lodu = krysztalLodu, strzala_trujaca = strzalaTrujaca, kamyk_trujacy_candy = kamykTrujacy, kula_ognia_candy = kulaOgnia }
M.WYBUCHY = { cios_candy = wybuchCios, krytyk_candy = wybuchKrytyk, blok_candy = wybuchBlok, unik_candy = wybuchUnik, tarcza_candy = wybuchTarcza, iskra_candy = wybuchIskra, leczenie_candy = wybuchLeczenie }
M.WYGLADY = { sen_candy = wygladSen, kamuflaz_candy = wygladKamuflaz, pnacza_candy = wygladPnacza, kurczaczki = wygladKurczaczki, szron = wygladSzron, kropelki = wygladKropelki, pekniety = wygladPekniety, glazy = wygladGlazy, kopula = wygladKopula, celownik = wygladCelownik, plomyki = wygladPlomyki, bable = wygladBable }

function M.zarejestruj(Efekty)
	for n, f in M.POCISKI do
		Efekty.POCISKI[n] = f
	end
	for n, f in M.WYBUCHY do
		Efekty.WYBUCHY[n] = f
	end
	for n, f in M.WYGLADY do
		Efekty.WYGLADY[n] = f
	end
	-- faza scenki; false = ta umiejętność nie ma scenki albo fazy (odtwarzacz gra wtedy dawny efekt)
	function Efekty:scenka(nazwa: string, faza: string, k: any): boolean
		local sc = Scenki[nazwa]
		local f = sc and sc[faza]
		if not f then
			return false
		end
		local przed = self.utworzono
		f(self, k)
		self:zmierz("scenka", nazwa .. "_" .. faza, przed)
		return true
	end
end

return M
