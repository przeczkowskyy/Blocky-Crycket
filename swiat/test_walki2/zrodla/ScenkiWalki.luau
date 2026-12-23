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
	fazy do trafienia („start”) albo lotu („wypuszczenie”); doskok = ile sekund przed trafieniem rusza doskok;
	konczy = cios kończący walkę (0,38 s po trafieniu kamera podjeżdża do pokonanego).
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
local KURZ = paleta({ "#CDB283", "#B89A66", "#9C7F50" })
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
-- kształt: "kula", "blok", "walec", "elipsa" (kula o trzech różnych wymiarach), "klin" (Wedge), "rog" (CornerWedge)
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
		elseif ksztalt == "klin" then
			p.Shape = Enum.PartType.Wedge
		elseif ksztalt == "rog" then
			p.Shape = Enum.PartType.CornerWedge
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

-- kurz spod stóp: niskie kłęby na boki i w tył; ruszają z obręczy o promieniu `od` (nie ze środka: tam przez chwilę
-- sklejały się w dwie jasne kule pod brzuchem potwora)
local function kurz(fx, ziemia: Vector3, kier: Vector3, ile: number, s: number, predkosc: number, od: number?)
	local lista = {}
	for i = 1, ile do
		local kat = (i / ile) * 2 * math.pi + r(-0.3, 0.3)
		local bok = Vector3.new(math.cos(kat), 0, math.sin(kat))
		local v = (bok + Vector3.new(0, 0.18, 0)) * predkosc * r(0.6, 1.1) + kier * predkosc * 0.5
		lista[i] = { poz = ziemia + bok * (od or 1.1 * s) + Vector3.new(0, 0.3 * s, 0), v = v, r = r(0.38, 0.72) * s, zycie = r(0.38, 0.62), paleta = KURZ }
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

------------------------------------------------------------------ czwarta seria (22.12.2026, polecenie Pawła)
-- „Każdy przeciwnik ma mieć unikatowe skille do jego budowy”: każda scenka niżej należy do JEDNEGO potwora i gra tym, co ma
-- jego ciało (wole żaby, komin ropuchy, paszcza kłody, język kameleona). Podpięcie: Choreografie.SCENKI_AKTORA.
local WODA = paleta({ "#BFF0E4", "#3FB8AA", "#1B8480" })
local BLOTO = paleta({ "#B08A4E", "#86653A", "#5C4426" })
local DREWNO = paleta({ "#D9A566", "#A0703E", "#6B4526" })
local DYM = paleta({ "#8E8A8C", "#5F5B60", "#3A373C" })
local OGNIK = paleta({ "#B8DC28", "#5FAE12", "#2F8A2C" })
local MYDLO = paleta({ "#F2A8DC", "#8FD8F0", "#F5E08A" })
local JEZYK = paleta({ "#FF8FB0", "#E84A78", "#B02450" })
local JAGODA = paleta({ "#E8254B", "#A3165A" })
local KOSC = hex("#F4E9CF")
local ZLOTO_PIASKU = paleta({ "#F2A50C", "#C9720A" })

-- własna animacja brył: buduj(b) bierze bryły z puli przez b(kształt, kolor, materiał?) i oddaje krok(wiek, u, d); po `czas`
-- wszystko wraca do puli
local function ruch(fx, czas: number, buduj: (any) -> (number, number, number) -> ())
	local uzyte = {}
	local krok = buduj(function(ksztalt: string, kolor: Color3, mat: Enum.Material?): BasePart
		local p = wez(fx, ksztalt, kolor, mat)
		table.insert(uzyte, { ksztalt, p })
		return p
	end)
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			if wiek >= czas then
				return false
			end
			krok(wiek, wiek / czas, d)
			return true
		end,
		zniszcz = function()
			for _, q in uzyte do
				oddaj(fx, q[1], q[2])
			end
		end,
	})
end
-- ustawienie bryły; skurczona prawie do zera jest niewidoczna
local function ust(p: BasePart, w: Vector3, cf: CFrame, prz: number?)
	p.Size = Vector3.new(math.max(w.X, 0.05), math.max(w.Y, 0.05), math.max(w.Z, 0.05))
	p.CFrame = cf
	p.Transparency = if math.max(w.X, w.Y, w.Z) < 0.09 then 1 else prz or 0
end
local function punktA(A, nazwa: string, wys: number): Vector3
	local b = A:punkt(nazwa)
	return if b then b.Position else A:cfZiemi().Position + Vector3.new(0, A.wpis.wysokosc * wys, 0)
end

-- korona chlustu: strugi wyskakują w kręgu, wyginają się na zewnątrz i opadają; na czubku kropla
local function korona(fx, ziemia: Vector3, ile: number, promien: number, wys: number, czas: number, kol: { Color3 }, grubosc: number)
	return ruch(fx, czas, function(b)
		local l = {}
		for i = 1, ile do
			local kat = i / ile * 6.283 + r(-0.12, 0.12)
			l[i] = { p = b("elipsa", kol[i % 2 + 2]), q = b("kula", kol[i % 2 + 1]), k = Vector3.new(math.cos(kat), 0, math.sin(kat)), h = wys * r(0.65, 1.2), o = r(0, 0.07) }
		end
		return function(wiek)
			for _, o in l do
				local u = math.clamp((wiek - o.o) / (czas - 0.08), 0, 1)
				local h = o.h * math.sin(math.pi * u ^ 0.6)
				local R = promien * (0.6 + 0.8 * wybicie(u))
				local dol = ziemia + o.k * R * 0.8
				local szczyt = ziemia + o.k * R * (1.05 + 0.35 * u) + Vector3.new(0, h, 0)
				local dl = (szczyt - dol).Magnitude
				local g = grubosc * (1 - u ^ 2.4) * math.min(1, u * 9)
				ust(o.p, Vector3.new(g, g, dl * 1.15) * (if g > 0.06 then 1 else 0), CFrame.lookAt(dol, szczyt) * CFrame.new(0, 0, dl * -0.5))
				ust(o.q, Vector3.one * g * 1.2, CFrame.new(szczyt + Vector3.new(0, g * 0.3, 0)))
			end
		end
	end)
end

-- przedmioty lecące na boki z koziołkowaniem i odbiciem od ziemi; zrob(i, b) buduje jeden i oddaje rysuj(cf, wielkość 0…1)
local function rzuty(fx, p: Vector3, ile: number, sila: number, gora: number, czas: number, podloga: number, zrob: (number, any) -> (CFrame, number) -> ())
	return ruch(fx, czas, function(b)
		local l = {}
		for i = 1, ile do
			local kat = i / ile * 6.283 + r(-0.3, 0.3)
			local w = r(0.75, 1.15)
			l[i] = { rys = zrob(i, b), poz = p, v = Vector3.new(math.cos(kat) * sila * w, gora * r(0.7, 1.15), math.sin(kat) * sila * w), o = r(0, 6), kr = r(4, 8) * (if i % 2 == 0 then 1 else -1) }
		end
		return function(wiek, u, d)
			for _, o in l do
				o.v += Vector3.new(0, -40 * d, 0)
				o.poz += o.v * d
				if o.poz.Y < podloga + 0.25 and o.v.Y < 0 then
					o.poz = Vector3.new(o.poz.X, podloga + 0.25, o.poz.Z)
					o.v = Vector3.new(o.v.X * 0.5, o.v.Y * -0.35, o.v.Z * 0.5)
					o.kr *= 0.5
				end
				o.o += o.kr * d
				o.rys(CFrame.new(o.poz) * CFrame.Angles(o.o, o.o * 0.6, o.o * 0.4), math.min(1, wiek * 14) * (1 - u ^ 4))
			end
		end
	end)
end

-- to samo, ale wyrasta z ziemi w kręgu i chowa się; pochyl dodatni = na zewnątrz, ujemny = do środka
local function wyrasta(fx, ziemia: Vector3, ile: number, promien: number, trwa: number, pochyl: number, zrob: (number, any) -> (CFrame, number) -> ())
	return ruch(fx, trwa + 0.32, function(b)
		local l = {}
		for i = 1, ile do
			local kat = i / ile * 6.283 + r(-0.2, 0.2)
			local k = Vector3.new(math.cos(kat), 0, math.sin(kat))
			l[i] = { rys = zrob(i, b), o = r(0, 0.1), cf = CFrame.new(ziemia + k * promien * r(0.85, 1.15)) * CFrame.fromAxisAngle(Vector3.yAxis:Cross(k), pochyl * r(0.7, 1.3)) }
		end
		return function(wiek)
			for _, o in l do
				local u = (wiek - o.o) / 0.17
				o.rys(o.cf, (if u <= 0 then 0 else sprezyscie(u)) * (1 - gladko((wiek - trwa) / 0.3)))
			end
		end
	end)
end

-- bąble wypływają z ziemi, rosną i pękają
local function babelki(fx, srodek: () -> Vector3, ile: number, promien: number, wys: number, czas: number, kolory: { Color3 }, rozmiar: number, prz: number)
	return ruch(fx, czas, function(b)
		local l = {}
		for i = 1, ile do
			l[i] = { p = b("kula", kolory[(i - 1) % #kolory + 1]), kat = i * 2.4, R = promien * r(0.45, 1.1), o = r(0, 0.45) * czas, w = rozmiar * r(0.6, 1.25), h = wys * r(0.55, 1.1) }
		end
		return function(wiek)
			local c = srodek()
			for _, o in l do
				local u = math.clamp((wiek - o.o) / (czas * 0.55), 0, 1)
				local g = if u <= 0 or u >= 1 then 0 else o.w * math.min(1, u * 5) * (1 + 0.35 * u) * (if u > 0.9 then (1 - u) * 10 else 1)
				local kat = o.kat + u * 1.5
				ust(o.p, Vector3.one * g, CFrame.new(c + Vector3.new(math.cos(kat) * o.R, o.h * u + 0.2, math.sin(kat) * o.R)), prz)
			end
		end
	end)
end

-- cień spadającego olbrzyma: ciemny krąg pod celem rośnie do chwili trafienia
local function cien(fx, k, promien: number)
	po(fx, math.max(0, k.czas - 0.42), function()
		ruch(fx, 0.42, function(b)
			local p = b("walec", hex("#2B2436"))
			return function(_, u)
				local g = promien * 2 * (0.25 + 0.75 * gladko(u))
				ust(p, Vector3.new(0.05, g, g), CFrame.new(k.ziemia + Vector3.new(0, 0.05, 0)) * CFrame.Angles(0, 0, rad(90)), 0.45)
			end
		end)
	end)
end

-- Rechotek „Belly Flop”: nadyma wole i rechocze, skacze i plaska brzuchem — korona bagiennej wody, liście lilii w górę
Scenki.plask = {
	start = function(fx, k)
		local A, s = k.A, k.s
		local czeka = math.max(0.24, k.czas - k.doskok)
		local h = A.wpis.wysokosc
		ruch(fx, czeka, function(b)
			local w, j = b("elipsa", hex("#F0D68A")), b("elipsa", hex("#FFF4CF"))
			return function(_, u)
				local g = h * (0.16 + 0.3 * math.abs(math.sin(u * math.pi * 2))) * math.min(1, u * 8, (1 - u) * 8)
				local c = punktA(A, "Bron", 0.5) + k.kier * (0.15 * h) + Vector3.new(0, h * -0.12, 0)
				ust(w, Vector3.new(g * 1.25, g, g * 1.1), CFrame.lookAt(c, c + k.kier))
				ust(j, Vector3.new(g * 0.4, g * 0.24, g * 0.2), doKamery(c + Vector3.new(0, g * 0.22, 0), g * 0.5))
			end
		end)
		for i = 0, 1 do
			po(fx, czeka * (0.2 + 0.48 * i), function()
				local c = punktA(A, "Bron", 0.5)
				pierscien(fx, CFrame.lookAt(c, c + k.kier) * CFrame.new(0, 0, -0.5), OGNIK[2], 0.5, 3, 0.36, 0, 0.42)
				pierscien(fx, CFrame.lookAt(c, c + k.kier) * CFrame.new(0, 0, -1.1), OGNIK[3], 0.4, 2, 0.32, 0.06, 0.3)
			end)
		end
		po(fx, czeka, function()
			korona(fx, A:cfZiemi().Position, 8, 1.1, 1.7, 0.42, WODA, 0.42)
		end)
		cien(fx, k, 2.4 * s)
	end,
	trafienie = function(fx, k)
		local s, z = k.s, k.ziemia
		blysk(fx, k.D, WODA[2], 0.08)
		korona(fx, z, 14, 2.9 * s, 3.3 * s, 0.75, WODA, 0.74 * s)
		plama(fx, z, 3.4 * s, WODA[3], WODA[2], 0.95)
		pierscien(fx, naZiemi(z), WODA[2], 1 * s, 6 * s, 0.5, 0, 0.7 * s, GLADKI)
		pierscien(fx, naZiemi(z), WODA[1], 1 * s, 7.4 * s, 0.6, 0.1, 0.4 * s, GLADKI)
		bryzg(fx, k.punkt, k.kier, { WODA[1], WODA[2], WODA[3] }, 12, 15, 1.1 * s, -34)
		rzuty(fx, z + Vector3.new(0, 1, 0), 6, 9 * s, 20, 1.15, z.Y, function(i, b)
			local l, kw, sr = b("elipsa", LISC[i % 2 + 1]), b("elipsa", hex("#F07CB8")), b("kula", hex("#FFD84A"))
			local w = s * r(0.85, 1.25)
			return function(cf, g)
				local x = w * g
				ust(l, Vector3.new(1.7, 0.18, 1.7) * x, cf)
				ust(kw, Vector3.new(0.85, 0.5, 0.85) * x, cf * CFrame.new(0, 0.28 * x, 0))
				ust(sr, Vector3.one * 0.36 * x, cf * CFrame.new(0, 0.55 * x, 0))
			end
		end)
	end,
}

-- Bulgotnik „Bubble Shield”: kij nadmuchuje wielką mydlaną bańkę; ozdoba statusu = ta sama bańka (banka_candy)
Scenki.banka = {
	start = function(fx, k)
		local A = k.A
		local h = A.wpis.wysokosc
		local R = math.max(promienPostaci(A), h * 0.5) + 0.7
		babelki(fx, function()
			return A:cfZiemi().Position
		end, 16, R * 1.3, h * 1.2, k.czas + 0.3, MYDLO, 0.62, 0.15)
		ruch(fx, k.czas + 0.82, function(b) -- bańka czeka na ozdobę statusu
			local p, q = b("elipsa", hex("#A9E8F5")), b("elipsa", hex("#FFFFFF"))
			return function(wiek)
				local u = math.clamp(wiek / k.czas, 0, 1)
				local g = 2 * R * gladko(u) * (1 + 0.06 * math.sin(wiek * 26))
				local c = punktA(A, "Pocisk", 0.9):Lerp(A:cfZiemi().Position + Vector3.new(0, h * 0.5, 0), gladko(u * 1.15))
				ust(p, Vector3.new(g, g * (1 + 0.08 * math.sin(wiek * 19)), g), CFrame.new(c), 0.72)
				ust(q, Vector3.new(0.05, 0.2, 0.03) * g, doKamery(c, g * 0.47) * CFrame.new(g * 0.27, g * 0.24, 0) * CFrame.Angles(0, 0, 0.75), 0.25)
			end
		end)
	end,
	aura = function(fx, k)
		local s = k.s
		local A = k.A
		local c = k.ziemia + Vector3.new(0, A.wpis.wysokosc * 0.5, 0)
		blysk(fx, A, MYDLO[2], 0.12)
		pierscien(fx, doKamery(c, promienPostaci(A) + 1), MYDLO[1], 1.6 * s, 4.6 * s, 0.4, 0, 0.36 * s, GLADKI)
		pierscien(fx, doKamery(c, promienPostaci(A) + 1), MYDLO[2], 1.4 * s, 3.9 * s, 0.4, 0.07, 0.3 * s, GLADKI)
		obloki(fx, c, k.kier, { MYDLO[1], MYDLO[2] }, 12, 13, 0.36 * s, 0.6)
		babelki(fx, function()
			return A:cfZiemi().Position
		end, 12, promienPostaci(A) + 1.6, A.wpis.wysokosc * 1.3, 0.95, MYDLO, 0.7, 0.15)
	end,
}

-- błędny ognik: świecący duszek z ciemnymi oczami, patrzy w kamerę
local function ognik(b): (Vector3, number, number) -> ()
	local c, o, j = b("elipsa", OGNIK[2], NEON), b("elipsa", OGNIK[2], NEON), b("elipsa", OGNIK[1], NEON)
	local e1, e2 = b("elipsa", hex("#173A14")), b("elipsa", hex("#173A14"))
	return function(p: Vector3, g: number, faza: number)
		local x = doKamery(p, 0)
		local f = 0.16 * math.sin(faza)
		ust(c, Vector3.new(1, 1.15, 1) * g, CFrame.new(p))
		ust(o, Vector3.new(0.5, 1.15, 0.5) * g, x * CFrame.new(f * g, 0.68 * g, 0) * CFrame.Angles(0, 0, f * -1.6))
		ust(j, Vector3.new(0.6, 0.6, 0.4) * g, x * CFrame.new(0, -0.14 * g, -0.34 * g))
		ust(e1, Vector3.new(0.24, 0.42, 0.16) * g, x * CFrame.new(0.23 * g, 0.02 * g, -0.6 * g))
		ust(e2, Vector3.new(0.24, 0.42, 0.16) * g, x * CFrame.new(-0.23 * g, 0.02 * g, -0.6 * g))
	end
end

-- Bulgotnik „Will-o'-Wisps”: z ognika na kiju wylatują trzy duszki, wężykiem do celu, i tańczą wokół niego w bagiennym gazie
Scenki.ogniki = {
	start = function(fx, k)
		local A = k.A
		local function kij()
			return punktA(A, "Pocisk", 0.9)
		end
		zbieranie(fx, kij, { OGNIK[1], OGNIK[2] }, 12, 3, k.czas, 0.4)
		ruch(fx, k.czas, function(b)
			local w = { ognik(b), ognik(b), ognik(b) }
			return function(wiek, u)
				for i, f in w do
					local kat = i / 3 * 6.283 + wiek * 7
					f(kij() + Vector3.new(math.cos(kat) * 1.3, 0.3 * math.sin(kat * 2), math.sin(kat) * 1.3) * (0.4 + 0.6 * u), 0.95 * gladko((u - 0.12 * i) / 0.4), wiek * 14 + i)
				end
			end
		end)
	end,
	wypuszczenie = function(fx, k)
		local v = k.punkt - k.od
		local bok = k.kier:Cross(Vector3.yAxis)
		pierscien(fx, CFrame.lookAt(k.od, k.punkt), OGNIK[2], 0.4, 2.6, 0.32, 0, 0.42)
		ruch(fx, k.czas, function(b)
			local l = {}
			for i = 1, 3 do
				l[i] = { f = ognik(b), s = {}, o = (i - 1) * 0.09 }
				for j = 1, 5 do
					l[i].s[j] = b("kula", OGNIK[if j < 3 then 2 else 3], NEON)
				end
			end
			return function(wiek, u)
				for i, o in l do
					local function gdzie(x: number): Vector3
						x = math.clamp(x, 0, 1)
						local kat = i / 3 * 6.283 + x * 7
						local R = 1.7 * math.sin(math.pi * x)
						return k.od + v * x + bok * (math.cos(kat) * R) + Vector3.new(0, math.sin(kat) * R * 0.8 + 0.8 * math.sin(math.pi * x), 0)
					end
					local x = gladko(math.clamp(u * 1.19 - o.o, 0, 1))
					o.f(gdzie(x), 1.15, wiek * 16 + i)
					for j, p in o.s do
						ust(p, Vector3.one * (if x > j * 0.05 then 0.55 - 0.09 * j else 0), CFrame.new(gdzie(x - j * 0.05)))
					end
				end
			end
		end)
	end,
	trafienie = function(fx, k)
		local s, D = k.s, k.D
		local h = D.wpis.wysokosc
		blysk(fx, D, OGNIK[2], 0.08)
		obloki(fx, k.punkt, k.kier, { hex("#8FA83A"), hex("#5E7A2C"), hex("#3F5A2A") }, 12, 13, 0.62 * s, 0.7)
		babelki(fx, function()
			return D:cfZiemi().Position
		end, 12, 2.6 * s, h * 0.9, 1.1, { OGNIK[2], hex("#6E8A34"), OGNIK[1] }, 0.62 * s, 0)
		plama(fx, k.ziemia, 2.5 * s, hex("#4E6A2A"), OGNIK[2], 0.8)
		pierscien(fx, doKamery(k.punkt, 1.2), OGNIK[2], 0.6 * s, 3.8 * s, 0.36, 0, 0.36 * s)
		ruch(fx, 1.05, function(b)
			local w = { ognik(b), ognik(b), ognik(b) }
			return function(wiek, u)
				for i, f in w do
					local kat = i / 3 * 6.283 + wiek * 8.5
					local R = promienPostaci(D) + 0.7 + 0.6 * u
					f(D:cfZiemi().Position + Vector3.new(math.cos(kat) * R, h * (0.25 + 0.85 * u) + 0.3 * math.sin(kat * 2), math.sin(kat) * R), 1.15 * s * (1 - u ^ 3) * math.min(1, u * 12), wiek * 15 + i)
				end
			end
		end)
	end,
}

-- Kłodokłap „Log Chomp”: nad celem otwiera się ogromna kłodowa paszcza i zatrzaskuje się dokładnie w chwili trafienia
Scenki.klapa = {
	start = function(fx, k)
		local z, s = k.ziemia, k.s
		po(fx, math.max(0, k.czas - k.doskok), function()
			kurz(fx, k.A:cfZiemi().Position, k.kier * -1, 8, 1.1, 9)
		end)
		local wyprz = math.min(0.44, k.czas)
		po(fx, k.czas - wyprz, function()
			ruch(fx, wyprz + 0.5, function(b)
				local W, H, L = 3.6 * s, 1.15 * s, 5.6 * s
				local szcz = {}
				for i = 1, 2 do
					local q = { c = b("blok", DREWNO[3]), k1 = b("blok", hex("#7E5531")), k2 = b("blok", hex("#7E5531")), cz = b("blok", DREWNO[1]), dz = b("blok", hex("#8E2A3C")), z = {} }
					for j = 1, 10 do
						q.z[j] = b("elipsa", KOSC)
					end
					szcz[i] = q
				end
				local m1, m2 = b("elipsa", LISC[2]), b("elipsa", LISC[1])
				local tr, ka = b("elipsa", KOSC), b("elipsa", hex("#E8352C"))
				local o1, o2 = b("kula", BURSZTYN, NEON), b("kula", BURSZTYN, NEON)
				local baza = CFrame.lookAt(z, z + k.kier)
				local hd = k.D.wpis.wysokosc
				return function(wiek)
					local t = wiek - wyprz
					local ros = sprezyscie(wiek / 0.16) * (1 - gladko((t - 0.3) / 0.18))
					local otw = if t < 0 then gladko((wiek + 0.06) / (wyprz * 0.6)) * (1 - math.clamp((t + 0.11) / 0.11, 0, 1) ^ 2) else 0.06 * math.max(0, math.sin(t * 34)) * math.max(0, 1 - t * 5)
					for i, q in szcz do
						local g = if i == 1 then 1 else -1
						local y = if i == 1 then hd * 0.86 + 0.6 * s else -0.1 * s
						local x = baza * CFrame.new(0, y, 2.7 * s) * CFrame.Angles((if i == 1 then rad(64) else rad(-10)) * otw, 0, 0) * CFrame.new(0, 0, L * -0.5 * ros)
						ust(q.c, Vector3.new(W, H, L) * ros, x)
						ust(q.k1, Vector3.new(W * 0.2, H * 1.18, L * 0.97) * ros, x * CFrame.new(W * 0.27 * ros, 0, 0))
						ust(q.k2, Vector3.new(W * 0.2, H * 1.18, L * 0.97) * ros, x * CFrame.new(W * -0.27 * ros, 0, 0))
						ust(q.cz, Vector3.new(W * 0.86, H * 0.8, 0.2 * s) * ros, x * CFrame.new(0, 0, L * -0.5 * ros))
						ust(q.dz, Vector3.new(W * 0.8, 0.2 * s, L * 0.92) * ros, x * CFrame.new(0, H * -0.5 * g * ros, 0))
						for j, p in q.z do
							local str = if j <= 4 then -1 elseif j <= 8 then 1 else 0
							local n = (j - 1) % 4
							local px = if str == 0 then (j - 9.5) * W * 0.36 else str * W * 0.44
							local pz = if str == 0 then L * -0.47 else L * (-0.42 + 0.24 * n)
							ust(p, Vector3.new(0.72, if j > 8 or n == 0 then 2.5 else 1.75, 0.72) * s * ros, x * CFrame.new(px * ros, H * -0.85 * g * ros, pz * ros))
						end
						if i == 1 then
							ust(m1, Vector3.new(W * 0.8, 0.7 * s, L * 0.5) * ros, x * CFrame.new(0, H * 0.5 * ros, L * 0.14 * ros))
							ust(m2, Vector3.new(W * 0.55, 0.6 * s, L * 0.26) * ros, x * CFrame.new(W * 0.1 * ros, H * 0.52 * ros, L * -0.22 * ros))
							ust(tr, Vector3.new(0.45, 1.1, 0.45) * s * ros, x * CFrame.new(W * -0.12 * ros, H * 1.1 * ros, L * 0.2 * ros))
							ust(ka, Vector3.new(1.5, 0.8, 1.5) * s * ros, x * CFrame.new(W * -0.12 * ros, H * 1.6 * ros, L * 0.2 * ros))
							ust(o1, Vector3.one * 0.7 * s * ros, x * CFrame.new(W * 0.5 * ros, H * 0.28 * ros, L * -0.2 * ros))
							ust(o2, Vector3.one * 0.7 * s * ros, x * CFrame.new(W * -0.5 * ros, H * 0.28 * ros, L * -0.2 * ros))
						end
					end
				end
			end)
		end)
	end,
	trafienie = function(fx, k)
		local s, p, z = k.s, k.punkt, k.ziemia
		blysk(fx, k.D, BURSZTYN, 0.08)
		odlamki(fx, p, Vector3.yAxis * 0.5, 1, DREWNO, 14, 21, 0.75 * s, 0.85, z.Y, true)
		odlamki(fx, p, Vector3.yAxis * 0.7, 0.9, METAL, 6, 18, 0.75 * s, 0.85, z.Y)
		pierscien(fx, doKamery(p, 1.6), BURSZTYN, 1.6 * s, 4.6 * s, 0.3, 0, 0.42 * s)
		pierscien(fx, naZiemi(z), DREWNO[1], 1.4 * s, 6 * s, 0.45, 0.02, 0.6 * s, GLADKI)
		kurz(fx, z, k.kier, 9, 1.3 * s, 11)
		liscie(fx, p + Vector3.new(0, 2 * s, 0), 8, 10, 0.9 * s, 1)
	end,
}

-- Ropucha z Chatką „Chimney Smoke”: komin pyka, potem wypluwa węża gęstej sadzy z żarzącymi się oczami
Scenki.dym = {
	start = function(fx, k)
		local A = k.A
		local n = math.max(3, math.floor(k.czas / 0.11))
		for i = 0, n - 1 do
			po(fx, i * k.czas / n, function()
				local c = punktA(A, "Pocisk", 0.95)
				local w = 0.5 + 0.5 * i / n
				kleby(fx, { { poz = c, v = Vector3.new(r(-1, 1), 7, r(-1, 1)), r = 1.25 * w, zycie = 0.7, paleta = DYM }, { poz = c, v = Vector3.new(r(-2, 2), 4.5, r(-2, 2)), r = 0.9 * w, zycie = 0.6, paleta = DYM } }, 2, 3)
				odlamki(fx, c, Vector3.yAxis, 0.5, { PLOMIEN[1], PLOMIEN[2] }, 2, 11, 0.24, 0.5, c.Y - 6, nil, NEON)
			end)
		end
	end,
	wypuszczenie = function(fx, k)
		local v = k.punkt - k.od
		obloki(fx, k.od, k.kier, DYM, 7, 8, 0.65, 0.5)
		ruch(fx, k.czas + 0.2, function(b)
			local l = {}
			for i = 1, 12 do
				l[i] = b("kula", DYM[(i - 1) % 3 + 1])
			end
			local o1, o2 = b("elipsa", PLOMIEN[1], NEON), b("elipsa", PLOMIEN[1], NEON)
			return function(wiek)
				for i, p in l do
					local u = (wiek - (i - 1) * 0.03) / k.czas
					local x = gladko(math.clamp(u, 0, 1))
					local c = k.od + v * x + Vector3.new(0, 2.6 * math.sin(math.pi * x) + 0.4 * math.sin(wiek * 13 - i * 0.9), 0)
					local g = if u <= 0 or u >= 1.12 then 0 else (2.3 - 0.1 * i) * (0.55 + 0.45 * x) * math.min(1, u * 6)
					ust(p, Vector3.one * g, CFrame.new(c))
					if i == 1 then
						local kam = doKamery(c, 0)
						ust(o1, Vector3.new(0.34, 0.24, 0.2) * g, kam * CFrame.new(0.22 * g, 0.1 * g, -0.44 * g) * CFrame.Angles(0, 0, -0.5))
						ust(o2, Vector3.new(0.34, 0.24, 0.2) * g, kam * CFrame.new(-0.22 * g, 0.1 * g, -0.44 * g) * CFrame.Angles(0, 0, 0.5))
					end
				end
			end
		end)
	end,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		blysk(fx, k.D, DYM[2], 0.1)
		obloki(fx, p, k.kier, DYM, 16, 19, 0.72 * s, 0.9)
		obloki(fx, k.ziemia + Vector3.new(0, 0.6, 0), k.kier, { DYM[1], DYM[2] }, 9, 12, 0.8 * s, 0.8)
		odlamki(fx, p, Vector3.yAxis, 0.9, { PLOMIEN[1], PLOMIEN[2], PLOMIEN[3] }, 14, 17, 0.34 * s, 0.9, k.ziemia.Y, nil, NEON)
		pierscien(fx, doKamery(p, 1.2), PLOMIEN[2], 0.6 * s, 3.6 * s, 0.34, 0, 0.34 * s)
		plama(fx, k.ziemia, 2.7 * s, DYM[3], PLOMIEN[3], 0.9)
	end,
}

-- Ropucha z Chatką „House Drop”: skacze razem z chatką — przy lądowaniu lecą deski, dachówki z mchem i świecące okienka
Scenki.chatka = {
	start = function(fx, k)
		local A = k.A
		local czeka = math.max(0.2, k.czas - k.doskok)
		po(fx, czeka * 0.4, function()
			obloki(fx, punktA(A, "Pocisk", 0.95), k.kier, DYM, 7, 7, 0.6, 0.55)
		end)
		po(fx, czeka, function()
			local z0 = A:cfZiemi().Position
			kurz(fx, z0, k.kier * -1, 10, 1.5, 11)
			pierscien(fx, naZiemi(z0), KURZ[1], 1, 5, 0.4, 0, 0.6, GLADKI)
		end)
		cien(fx, k, 3.3 * k.s)
	end,
	trafienie = function(fx, k)
		local s, z = k.s, k.ziemia
		blysk(fx, k.D, DREWNO[1], 0.08)
		pierscien(fx, naZiemi(z), DREWNO[1], 1.2 * s, 7 * s, 0.5, 0, 0.8 * s, GLADKI)
		pekniecia(fx, z, k.kier, 4, 5.5 * s, BURSZTYN, rad(300))
		kurz(fx, z, k.kier, 9, 1.6 * s, 13)
		wyrasta(fx, z, 8, 3.2 * s, 0.75, 0.42, function(i, b)
			local d, g2 = b("blok", DREWNO[i % 3 + 1]), b("blok", DREWNO[i % 3 + 1])
			local w = 2.5 * s * r(0.7, 1.2)
			return function(cf, g)
				local h = w * g
				ust(d, Vector3.new(0.95 * s, h, 0.24 * s) * (if g > 0.05 then 1 else 0), cf * CFrame.new(0, h * 0.5, 0))
				ust(g2, Vector3.new(0.67 * s, 0.67 * s, 0.23 * s) * (if g > 0.05 then 1 else 0), cf * CFrame.new(0, h, 0) * CFrame.Angles(0, 0, 0.785))
			end
		end)
		rzuty(fx, z + Vector3.new(0, 1.4 * s, 0), 9, 11 * s, 19, 1.2, z.Y, function(i, b)
			local d, n1, n2 = b("blok", DREWNO[i % 3 + 1]), b("kula", hex("#4B4F5C")), b("kula", hex("#4B4F5C"))
			local dl = s * r(2.2, 3.4)
			return function(cf, g)
				ust(d, Vector3.new(0.75 * s, 0.22 * s, dl) * g, cf)
				ust(n1, Vector3.one * 0.26 * s * g, cf * CFrame.new(0, 0.14 * s, dl * 0.4 * g))
				ust(n2, Vector3.one * 0.26 * s * g, cf * CFrame.new(0, 0.14 * s, dl * -0.4 * g))
			end
		end)
		rzuty(fx, z + Vector3.new(0, 2.2 * s, 0), 5, 8 * s, 23, 1.2, z.Y, function(i, b)
			if i <= 2 then -- okienko: świecąca szyba z krzyżakiem
				local sz, a, c = b("blok", hex("#FFB828"), NEON), b("blok", DREWNO[3]), b("blok", DREWNO[3])
				return function(cf, g)
					ust(sz, Vector3.new(1.2, 1.2, 0.14) * s * g, cf)
					ust(a, Vector3.new(1.5, 0.2, 0.24) * s * g, cf)
					ust(c, Vector3.new(0.2, 1.5, 0.24) * s * g, cf)
				end
			end
			local d, m = b("blok", hex("#8A4B34")), b("elipsa", LISC[2])
			return function(cf, g)
				ust(d, Vector3.new(1.5, 0.26, 1.2) * s * g, cf)
				ust(m, Vector3.new(1.1, 0.4, 0.9) * s * g, cf * CFrame.new(0.1 * s, 0.16 * s * g, 0))
			end
		end)
	end,
}

-- Strażnik Topieli „Mud Wave”: pięści w taflę — grzbiety błota biegną do celu, pod nim gejzer mułu i wyrastające pałki wodne
Scenki.topiel = {
	start = function(fx, k)
		local A = k.A
		zbieranie(fx, function()
			return punktA(A, "Pocisk", 0.6)
		end, { OGNIK[1], OGNIK[2] }, 14, 4, math.max(0.2, k.czas - 0.12), 0.5)
		babelki(fx, function()
			return A:cfZiemi().Position
		end, 14, promienPostaci(A) + 1.2, 1.5, k.czas, BLOTO, 0.95, 0)
	end,
	trafienie = function(fx, k)
		local s, z = k.s, k.ziemia
		local a = k.A:cfZiemi().Position
		blysk(fx, k.D, OGNIK[2], 0.08)
		ruch(fx, 0.75, function(b)
			local l = {}
			for i = 1, 7 do
				l[i] = { p = b("elipsa", BLOTO[2]), q = b("elipsa", BLOTO[1]), c = a:Lerp(z, 0.25 + 0.24 * i), o = (i - 1) * 0.04, w = if i < 5 then 0.6 + 0.12 * i else 1.5 - 0.16 * i }
			end
			return function(wiek)
				for _, o in l do
					local u = math.clamp((wiek - o.o) / 0.5, 0, 1)
					local g = o.w * s * math.sin(math.pi * u ^ 0.55)
					local cf = CFrame.lookAt(o.c, o.c + k.kier)
					ust(o.p, Vector3.new(5.4, 3.4, 1.9) * g, cf)
					ust(o.q, Vector3.new(4, 0.8, 1.2) * g, cf * CFrame.new(0, 1.45 * g, -0.35 * g))
				end
			end
		end)
		korona(fx, z, 12, 3.3 * s, 3.9 * s, 0.85, BLOTO, 1.05 * s)
		plama(fx, z, 4 * s, BLOTO[3], BLOTO[2], 1.1)
		pierscien(fx, naZiemi(z), OGNIK[2], 1.2 * s, 6.6 * s, 0.48, 0, 0.55 * s)
		bryzg(fx, k.punkt, k.kier, BLOTO, 9, 16, 1.4 * s, -34)
		wyrasta(fx, z, 8, 3.4 * s, 0.95, 0.22, function(i, b)
			local t, p, c = b("blok", LISC[i % 2 + 1]), b("elipsa", hex("#6B3F22")), b("blok", LISC[2])
			local w = 3.2 * s * r(0.7, 1.15)
			return function(cf, g)
				local h = w * g
				local j = if g > 0.05 then s else 0
				ust(t, Vector3.new(0.2 * j, h, 0.2 * j), cf * CFrame.new(0, h * 0.5, 0))
				ust(p, Vector3.new(0.6, 1.45, 0.6) * j * math.min(g, 1), cf * CFrame.new(0, h, 0))
				ust(c, Vector3.new(0.34 * j, h * 0.75, 0.08 * j), cf * CFrame.new(0.3 * s, h * 0.36, 0) * CFrame.Angles(0, 0, -0.3))
			end
		end)
	end,
}

-- ślady pazurów w innych barwach niż wilcze
local function pazuryKol(fx, p: Vector3, kat: number, s: number, opoz: number, kolory: { Color3 })
	for i = 1, 4 do
		local x = (i - 2.5) * 0.95 * s
		local cf = doKamery(p, 0.3)
		slad(fx, (cf * CFrame.new(math.cos(kat) * x, math.sin(kat) * x, 0)).Position, kat, (if i == 1 or i == 4 then 3.4 else 4.4) * s, 0.66 * s, opoz + i * 0.022, kolory)
	end
end

-- Zwijogon „Tongue Lash”: różowy język strzela przez arenę, przykleja się i przyciąga kameleona do celu; potem pazury na krzyż
Scenki.jezyk = {
	start = function(fx, k)
		local A = k.A
		local t0 = math.max(0, k.czas - k.doskok - 0.2)
		po(fx, t0, function()
			local koniec = k.czas - t0
			po(fx, 0.09, function()
				pierscien(fx, doKamery(k.punkt, 1.2), JEZYK[2], 0.3, 2, 0.28, 0, 0.4, GLADKI)
				bryzg(fx, k.punkt, k.kier, { JEZYK[1], hex("#FFD3E0") }, 6, 8, 0.7, -30)
			end)
			po(fx, math.max(0, koniec - k.doskok), function()
				kurz(fx, A:cfZiemi().Position, k.kier * -1, 7, 1, 9)
			end)
			ruch(fx, koniec + 0.14, function(b)
				local N = 8
				local l = {}
				for i = 1, N do
					l[i] = b("walec", JEZYK[if i % 2 == 0 then 1 else 2])
				end
				local cz, od = b("kula", JEZYK[2]), b("kula", JEZYK[1])
				return function(wiek)
					local a = punktA(A, "Pocisk", 0.5)
					local x = wybicie(wiek / 0.1) * (1 - gladko((wiek - koniec) / 0.12))
					local e = a:Lerp(k.punkt, x)
					local dlug = (e - a).Magnitude
					local luz = 0.5 * math.max(0, 1 - wiek / 0.25)
					local function pkt(j: number): Vector3
						return a:Lerp(e, j / N) + Vector3.new(0, math.sin(j / N * math.pi) * luz * math.sin(wiek * 40 + j), 0)
					end
					local g = if dlug > 0.4 then 0.62 else 0
					for j, p in l do
						local q1, q2 = pkt(j - 1), pkt(j)
						local d = (q2 - q1).Magnitude
						-- walec leży wzdłuż osi X
						ust(p, Vector3.new(d * 1.12, g, g) * (if g > 0 then 1 else 0), CFrame.lookAt(q1, q2 + k.kier * 0.01) * CFrame.new(0, 0, d * -0.5) * CFrame.Angles(0, rad(90), 0))
					end
					ust(cz, Vector3.one * g * 2.2, CFrame.new(e))
					ust(od, Vector3.one * g * 0.8, doKamery(e + Vector3.new(0, g * 0.4, 0), g * 0.9))
				end
			end)
		end)
	end,
	trafienie = function(fx, k)
		local s, p = k.s, k.punkt
		local kol = { hex("#E8FF9A"), LISC[1], LISC[2] }
		blysk(fx, k.D, JEZYK[1], 0.07)
		pazuryKol(fx, p, rad(-32), s, 0, kol)
		pazuryKol(fx, p, rad(34), s, 0.08, kol)
		pierscien(fx, doKamery(p, 1), JEZYK[2], 0.6 * s, 3.8 * s, 0.34, 0, 0.42 * s, GLADKI)
		bryzg(fx, p, k.kier, { JEZYK[1], JEZYK[2], JEZYK[3] }, 13, 14, 1.05 * s, -34)
		liscie(fx, p, 12, 12, s, 1)
	end,
}

-- Leśny Troll „Trunk Slam”: pień wbija w ziemię stempel ze słojami, lecą drzazgi, wokół wyskakują jego czerwone grzyby
Scenki.pien = {
	start = function(fx, k)
		local A = k.A
		zbieranie(fx, function()
			return punktA(A, "Bron", 0.8)
		end, { LISC[1], DREWNO[1], LISC[2] }, 13, 3.6, math.max(0.2, k.czas - 0.15), 0.46)
		po(fx, math.max(0, k.czas - 0.14), function()
			local dal = (k.D:cfZiemi().Position - A:cfZiemi().Position).Magnitude
			sierp(fx, srodekZamachu(A, k.kier), math.clamp(dal * 0.55 + 2.6, 5, 7.6), 3, rad(-150), rad(38), 0.16, 0.3, if k.unik then 0.5 else 2, { hex("#F0B85A"), DREWNO[2], hex("#5E3722") })
		end)
	end,
	trafienie = function(fx, k)
		local s, p, z = k.s, k.punkt, k.ziemia
		blysk(fx, k.D, hex("#F0B85A"), 0.08)
		ruch(fx, 1.15, function(b)
			local l = {}
			for i, q in { { 3.7, DREWNO[3] }, { 3.25, DREWNO[1] }, { 2.45, DREWNO[2] }, { 2.15, DREWNO[1] }, { 1.35, DREWNO[2] }, { 1.05, DREWNO[1] }, { 0.4, DREWNO[3] } } do
				l[i] = { p = b("walec", q[2]), R = q[1] * s, o = i * 0.012 }
			end
			return function(wiek)
				for i, o in l do
					local g = 2 * o.R * math.max(sprezyscie((wiek - o.o) / 0.16), 0) * (1 - gladko((wiek - 0.85) / 0.28))
					ust(o.p, Vector3.new(0.06 + i * 0.05, g, g) * (if g > 0.1 then 1 else 0), CFrame.new(z + Vector3.new(0, 0.05, 0)) * CFrame.Angles(0, 0, rad(90)))
				end
			end
		end)
		odlamki(fx, z + Vector3.new(0, 0.8, 0), Vector3.yAxis, 0.8, DREWNO, 14, 22, 0.9 * s, 0.95, z.Y, true)
		grzybki(fx, z, 7, 4.3 * s, 1.5 * s, 0.95, hex("#E8302A"), hex("#FFF6E6"))
		liscie(fx, p, 12, 14, 1.05 * s, 1.1)
		pierscien(fx, naZiemi(z), DREWNO[1], 3 * s, 7.4 * s, 0.46, 0, 0.7 * s, GLADKI)
		kurz(fx, z, k.kier, 9, 1.4 * s, 12)
	end,
}

-- Wąż Stu Lian „Venom Spit”: płatki jego kwiatu wirują przy pysku, jad chlusta, pieni się w kałuży i dymi
local PLATEK = paleta({ "#E5402F", "#F2B442" })
local function platki(fx, p: Vector3, ile: number, sila: number, s: number, podloga: number)
	rzuty(fx, p, ile, sila, sila * 1.1, 1, podloga, function(i, b)
		local l = b("elipsa", PLATEK[if i % 3 == 0 then 2 else 1])
		return function(cf, g)
			ust(l, Vector3.new(0.7, 0.12, 1.3) * s * g, cf)
		end
	end)
end
Scenki.jad = {
	start = function(fx, k)
		local A = k.A
		local function pysk()
			return punktA(A, "Pocisk", 0.7)
		end
		zbieranie(fx, pysk, { TRUCIZNA[1], TRUCIZNA[2] }, 12, 3.2, k.czas, 0.5)
		ruch(fx, k.czas, function(b)
			local l = {}
			for i = 1, 9 do
				l[i] = b("elipsa", PLATEK[if i % 3 == 0 then 2 else 1])
			end
			return function(wiek, u)
				local x = CFrame.lookAt(pysk(), pysk() + k.kier)
				for i, p in l do
					ust(p, Vector3.new(1.1, 2.3, 0.2) * k.s * math.min(1, u * 5), x * CFrame.Angles(0, 0, i / 9 * 6.283 + wiek * 7) * CFrame.new(0, 3.6 - 1.6 * gladko(u), 0))
				end
			end
		end)
	end,
	wypuszczenie = function(fx, k)
		pierscien(fx, CFrame.lookAt(k.od, k.punkt) * CFrame.new(0, 0, -0.6), TRUCIZNA[2], 0.5, 3, 0.32, 0, 0.48)
		platki(fx, k.od, 10, 11, 1.7, k.ziemia.Y)
	end,
	trafienie = function(fx, k)
		local s, p, z = k.s, k.punkt, k.ziemia
		blysk(fx, k.D, TRUCIZNA[2], 0.08)
		bryzg(fx, p, k.kier, { TRUCIZNA[1], TRUCIZNA[2], TRUCIZNA[3] }, 14, 19, 1.2 * s, -34)
		korona(fx, z, 12, 3 * s, 3 * s, 0.7, { TRUCIZNA[1], TRUCIZNA[2], TRUCIZNA[3] }, 0.75 * s)
		plama(fx, z, 3.6 * s, TRUCIZNA[3], TRUCIZNA[2], 0.95)
		babelki(fx, function()
			return z
		end, 12, 3.2 * s, 1.6 * s, 0.95, { TRUCIZNA[2], TRUCIZNA[1], hex("#6A2496") }, 0.5 * s, 0)
		pierscien(fx, doKamery(p, 1.2), GAZ[2], 0.6 * s, 3.8 * s, 0.34, 0, 0.42 * s)
		platki(fx, p, 10, 11, 1.35 * s, z.Y)
	end,
}

-- tarcza zegara na ziemi: 12 kresek i dwie wskazówki (kat = obrót dużej)
local function tarczaZegara(b, kol: Color3): (CFrame, number, number) -> ()
	local kr = {}
	for i = 1, 12 do
		kr[i] = b("blok", if i % 3 == 0 then kol else hex("#5A3230"), GLADKI)
	end
	local w1, w2 = b("blok", hex("#0F7A76"), GLADKI), b("blok", hex("#0F7A76"), GLADKI)
	return function(c: CFrame, R: number, kat: number)
		for i, p in kr do
			local duza = i % 3 == 0
			ust(p, Vector3.new(if duza then 0.75 else 0.42, 0.3, if duza then 1.8 else 1) * (if R > 0.3 then 1 else 0), c * CFrame.Angles(0, i / 12 * 6.283, 0) * CFrame.new(0, 0, R))
		end
		ust(w1, Vector3.new(0.42, 0.24, R * 0.84), c * CFrame.Angles(0, kat, 0) * CFrame.new(0, 0, R * 0.42))
		ust(w2, Vector3.new(0.6, 0.28, R * 0.55), c * CFrame.Angles(0, kat / 12 + 1, 0) * CFrame.new(0, 0, R * 0.27))
	end
end

-- Strażnik Klepsydry „Sands of Time”: zegar na ziemi pędzi, piasek wspina się dwiema spiralami, nad głową obraca się klepsydra
Scenki.klepsydra = {
	start = function(fx, k)
		local A = k.A
		local R = promienPostaci(A) + 1
		local h = A.wpis.wysokosc
		ruch(fx, k.czas + 0.1, function(b)
			local zegar = tarczaZegara(b, ZLOTO_PIASKU[1])
			local l = {}
			for i = 1, 26 do
				l[i] = b("kula", PIASEK[(i - 1) % 3 + 1])
			end
			return function(wiek)
				local u = math.clamp(wiek / k.czas, 0, 1)
				local z = A:cfZiemi().Position
				zegar(CFrame.new(z + Vector3.new(0, 0.12, 0)), (R + 0.6) * sprezyscie(u * 3), 14 * u * u)
				for i, p in l do
					local x = (i - 1) / 26
					local faza = if i % 2 == 0 then 0 else math.pi
					local kat = faza + x * 9 + wiek * 6
					local jest = x <= u * 1.1
					ust(p, Vector3.one * (if jest then (1.25 - 0.6 * x) * k.s else 0), CFrame.new(z + Vector3.new(math.cos(kat) * R * (1 - 0.35 * x), h * 1.05 * x, math.sin(kat) * R * (1 - 0.35 * x))))
				end
			end
		end)
	end,
	aura = function(fx, k)
		local s, A, z = k.s, k.A, k.ziemia
		local h = A.wpis.wysokosc
		blysk(fx, A, SLONCE[1], 0.14)
		pierscien(fx, naZiemi(z), ZLOTO_PIASKU[1], 1.4 * s, 6.8 * s, 0.5, 0, 0.6 * s)
		pierscien(fx, naZiemi(z), PIASEK[1], 1.2 * s, 8 * s, 0.6, 0.09, 0.5 * s, GLADKI)
		obloki(fx, z + Vector3.new(0, 0.8, 0), k.kier, PIASEK, 12, 15, 0.7 * s, 0.7)
		odlamki(fx, z + Vector3.new(0, h * 0.5, 0), Vector3.yAxis * 0.5, 1, ZLOTO_PIASKU, 8, 18, 0.5 * s, 0.8, z.Y, true, NEON)
		ruch(fx, 1.25, function(b)
			local gl = { b("elipsa", hex("#7CCBC0")), b("elipsa", hex("#7CCBC0")) }
			local pi_ = { b("elipsa", SLONCE[1], NEON), b("elipsa", SLONCE[1], NEON), b("blok", SLONCE[1], NEON) }
			local ob = { b("blok", ZLOTO_PIASKU[2]), b("blok", ZLOTO_PIASKU[2]), b("blok", ZLOTO_PIASKU[1]), b("blok", ZLOTO_PIASKU[1]) }
			return function(wiek)
				local g = 1.3 * s * sprezyscie(wiek / 0.16) * (1 - gladko((wiek - 0.95) / 0.28))
				local przes = gladko((wiek - 0.5) / 0.45) -- piasek przesypuje się na dół
				local x = doKamery(A:cfZiemi().Position + Vector3.new(0, h * 0.5, 0), promienPostaci(A) + 2.4) * CFrame.Angles(0, 0, math.pi * gladko((wiek - 0.12) / 0.34))
				ust(gl[1], Vector3.new(1.5, 1.6, 1) * g, x * CFrame.new(0, 0.72 * g, 0), 0.35)
				ust(gl[2], Vector3.new(1.5, 1.6, 1) * g, x * CFrame.new(0, -0.72 * g, 0), 0.35)
				ust(pi_[1], Vector3.new(1.1, 1, 0.8) * g * (0.35 + 0.65 * przes), x * CFrame.new(0, (0.72 + 0.25 * (1 - przes)) * g, -0.1 * g))
				ust(pi_[2], Vector3.new(1.1, 1, 0.8) * g * (1 - 0.65 * przes), x * CFrame.new(0, (-0.72 - 0.25 * przes) * g, -0.1 * g))
				ust(pi_[3], Vector3.new(0.14, 1.1, 0.14) * g, x * CFrame.new(0, 0, -0.1 * g))
				ust(ob[1], Vector3.new(2.1, 0.32, 1.1) * g, x * CFrame.new(0, 1.6 * g, 0))
				ust(ob[2], Vector3.new(2.1, 0.32, 1.1) * g, x * CFrame.new(0, -1.6 * g, 0))
				ust(ob[3], Vector3.new(0.2, 3, 0.2) * g, x * CFrame.new(0.9 * g, 0, 0))
				ust(ob[4], Vector3.new(0.2, 3, 0.2) * g, x * CFrame.new(-0.9 * g, 0, 0))
			end
		end)
	end,
}

-- Skarabeusz „Beetle Shell”: za plecami rozkładają się dwie wielkie pokrywy skrzydeł i zatrzaskują się z brzękiem
Scenki.pokrywy = {
	start = function(fx, k)
		local A = k.A
		local h = A.wpis.wysokosc
		local w = math.max(A.wpis.szerokosc, 2.5)
		zbieranie(fx, function()
			return A:cfZiemi().Position + Vector3.new(0, h * 0.6, 0)
		end, { PIASKOWIEC[2], SLONCE[1] }, 10, w * 0.5 + 2, k.czas, 0.44)
		ruch(fx, k.czas + 0.55, function(b)
			local sk = {}
			for i = 1, 2 do
				sk[i] = { b("elipsa", hex("#5E3318")), b("elipsa", PIASKOWIEC[1]), b("elipsa", PIASKOWIEC[2]), b("elipsa", SLONCE[1], NEON), b("elipsa", SLONCE[1], NEON), b("blok", hex("#5E3318")) }
			end
			return function(wiek)
				local t = wiek - k.czas
				local ros = sprezyscie(wiek / 0.22) * (1 - gladko((t - 0.28) / 0.24))
				local otw = gladko(wiek / (k.czas * 0.55)) * (1 - math.clamp((t + 0.12) / 0.12, 0, 1) ^ 2) + 0.09 * math.max(0, math.sin(t * 30)) * math.max(0, 1 - math.abs(t) * 5)
				local cf = A:cfZiemi()
				for i, q in sk do
					local str = if i == 1 then 1 else -1
					local H, W = h * 0.95 * ros, w * 0.62 * ros
					local x = cf * CFrame.new(str * 0.15, h * 0.5, A.wpis.glebokosc * 0.42) * CFrame.Angles(rad(-46 + 64 * otw), 0, str * rad(-6 - 40 * otw)) * CFrame.new(str * W * 0.46, H * 0.5, 0)
					ust(q[1], Vector3.new(W * 1.12, H * 1.06, 0.7), x * CFrame.new(0, 0, 0.12))
					ust(q[2], Vector3.new(W, H * 0.96, 0.9), x)
					ust(q[3], Vector3.new(W * 0.66, H * 0.7, 0.95), x * CFrame.new(0, H * 0.04, -0.12))
					ust(q[4], Vector3.new(W * 0.3, H * 0.2, 0.95), x * CFrame.new(0, H * 0.2, -0.2))
					ust(q[5], Vector3.new(W * 0.24, H * 0.15, 0.95), x * CFrame.new(0, H * -0.12, -0.2))
					ust(q[6], Vector3.new(0.16, H * 0.8, 0.96), x * CFrame.new(str * W * -0.34, 0, -0.06))
				end
			end
		end)
	end,
	aura = function(fx, k)
		local s, A, z = k.s, k.A, k.ziemia
		local c = z + Vector3.new(0, A.wpis.wysokosc * 0.6, 0)
		blysk(fx, A, SLONCE[1], 0.12)
		pierscien(fx, doKamery(c, promienPostaci(A) + 1), SLONCE[2], 1.2 * s, 4.8 * s, 0.34, 0, 0.42 * s)
		pierscien(fx, naZiemi(z), PIASKOWIEC[2], 1.2 * s, 6 * s, 0.46, 0.02, 0.65 * s, GLADKI)
		odlamki(fx, c, Vector3.yAxis * 0.8, 1, { SLONCE[1], SLONCE[2] }, 14, 20, 0.42 * s, 0.6, z.Y, true, NEON)
		obloki(fx, z + Vector3.new(0, 0.7, 0), k.kier, PIASEK, 10, 13, 0.65 * s, 0.6)
	end,
}

-- Pancernik Ruin „Ancient Shell”: pasy pancerza z ruin zasuwają się nad grzbietem jeden po drugim i zamykają turkusowym rytem
Scenki.ruiny = {
	start = function(fx, k)
		local A = k.A
		local h = A.wpis.wysokosc
		local R = A.wpis.szerokosc * 0.5 + 0.8
		pekniecia(fx, A:cfZiemi().Position, k.kier, 5, R * 1.8, TURKUS[2], rad(300))
		kurz(fx, A:cfZiemi().Position, k.kier * 0, 8, 1.1, 8)
		ruch(fx, k.czas + 0.4, function(b)
			local pasy = {}
			for j = 1, 3 do
				local q = {}
				for i = 1, 11 do
					q[i] = { b("blok", GLAZ[j]), if i % 2 == 0 then b("blok", TURKUS[2], NEON) else nil }
				end
				pasy[j] = q
			end
			return function(wiek)
				local t = wiek - k.czas
				local cf = A:cfZiemi()
				local gl = A.wpis.glebokosc
				local puk = math.max(0, 1 - math.abs(t) / 0.09)
				for j, q in pasy do
					local u = wybicie((wiek / k.czas - (j - 1) * 0.24) / 0.42)
					local g = u * (1 - gladko((t - 0.14) / 0.24))
					for i, p in q do
						local kat = math.pi * (0.02 + 0.96 * (i - 1) / 10) * u
						local rr = 1.35 - 0.35 * u + 0.08 * puk
						local x = cf * CFrame.new(math.cos(kat) * R * rr, math.sin(kat) * h * 1.02 * rr, gl * (0.36 - 0.36 * (j - 1)) + 2.4 * (1 - u)) * CFrame.Angles(0, 0, kat - math.pi / 2)
						ust(p[1], Vector3.new(R * 0.36, 0.5 * k.s, gl * 0.15) * g, x)
						if p[2] then
							ust(p[2], Vector3.new(R * 0.16, 0.6 * k.s, gl * 0.07) * g, x)
						end
					end
				end
			end
		end)
	end,
	aura = function(fx, k)
		local s, z = k.s, k.ziemia
		local c = z + Vector3.new(0, k.A.wpis.wysokosc * 0.5, 0)
		blysk(fx, k.A, TURKUS[2], 0.16)
		pierscien(fx, naZiemi(z), TURKUS[2], 1 * s, 6.4 * s, 0.5, 0, 0.6 * s)
		pierscien(fx, doKamery(c, promienPostaci(k.A) + 0.6), TURKUS[2], 1 * s, 4.2 * s, 0.34, 0.02, 0.4 * s)
		odlamki(fx, c, Vector3.yAxis * 0.6, 1, GLAZ, 10, 17, 0.6 * s, 0.75, z.Y)
		promienie(fx, k.A, 9, promienPostaci(k.A) + 0.5, k.A.wpis.wysokosc * 1.1, 0.65, { TURKUS[1], TURKUS[2] })
		kurz(fx, z, k.kier * 0, 10, 1.3 * s, 11)
	end,
}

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

-- bańka Bulgotnika (bariera): mydlana kula z tęczowymi plamami i połyskiem, wokół małe bąbelki; przy trafieniu się ugina
local function wygladBanka(fx, aktor)
	local o = nowyStatus(fx, aktor, 0.5)
	local h = aktor.wpis.wysokosc
	local R = math.max(promienPostaci(aktor), h * 0.5) + 0.7
	local b = o:bryla("elipsa", hex("#A9E8F5"), GLADKI)
	local pl, ma = {}, {}
	for i = 1, 9 do
		pl[i] = { p = o:bryla("elipsa", MYDLO[(i - 1) % 3 + 1], GLADKI), n = naKuli(i, 9), w = r(0.4, 0.75) * R }
	end
	local po1, po2 = o:bryla("elipsa", hex("#FFFFFF"), GLADKI), o:bryla("elipsa", hex("#FFFFFF"), GLADKI)
	for i = 1, 8 do
		ma[i] = { p = o:bryla("kula", MYDLO[i % 3 + 1], GLADKI), f = i / 8, kat = i * 2.4, w = r(0.25, 0.55) }
	end
	function o:rysuj(cf)
		local c = cf.Position + Vector3.new(0, h * 0.5, 0)
		local rr = R * math.max(sprezyscie(self.wiek / 0.25), 0.1)
		local g = 0.05 * math.sin(self.wiek * 3.4) + 0.2 * self.pulsy * math.sin(self.pulsy * 26)
		local x, y = rr * (1 + g), rr * (1 - g)
		ust(b, Vector3.new(x, y, x) * 2, CFrame.new(c), 0.78)
		for i, k in pl do
			local n = (CFrame.Angles(0, self.wiek * 0.5 + i, 0) * CFrame.new(k.n)).Position
			local m = c + Vector3.new(n.X * x, n.Y * y, n.Z * x)
			ust(k.p, Vector3.new(k.w, k.w * 0.55, 0.1), CFrame.lookAt(m, m + n + Vector3.new(0.01, 0, 0)) * CFrame.Angles(0, 0, i), 0.68)
		end
		local kam = doKamery(c, rr * 0.96)
		ust(po1, Vector3.new(0.1, 0.42, 0.05) * rr, kam * CFrame.new(rr * 0.54, rr * 0.5, 0) * CFrame.Angles(0, 0, 0.75), 0.25)
		ust(po2, Vector3.new(0.08, 0.13, 0.05) * rr, kam * CFrame.new(rr * 0.72, rr * 0.18, 0) * CFrame.Angles(0, 0, 0.25), 0.25)
		for _, k in ma do
			local u = (self.wiek * 0.4 + k.f) % 1
			local kat = k.kat + u * 2
			ust(k.p, Vector3.one * k.w * math.min(1, u * 6, (1 - u) * 12), CFrame.new(cf.Position + Vector3.new(math.cos(kat) * (R + 0.5), h * 1.25 * u, math.sin(kat) * (R + 0.5))), 0.15)
		end
	end
	return o
end

-- zegar Strażnika Klepsydry (kamienna skóra): złota tarcza z chodzącymi wskazówkami na ziemi i piasek krążący wokół ciała
local function wygladZegar(fx, aktor)
	local o = nowyStatus(fx, aktor, 0.5)
	local R = promienPostaci(aktor) + 1.2
	local zegar = tarczaZegara(function(ksztalt, kolor, mat)
		return o:bryla(ksztalt, kolor, mat)
	end, ZLOTO_PIASKU[1])
	local pi_ = {}
	for i = 1, 12 do
		pi_[i] = { p = o:bryla("kula", PIASEK[(i - 1) % 3 + 1], GLADKI), f = i / 12, w = r(0.4, 0.75) * o.s }
	end
	local kat = 0
	function o:rysuj(cf, d)
		kat += d * (1.6 + 16 * self.pulsy)
		zegar(CFrame.new(cf.Position + Vector3.new(0, 0.12, 0)), R * math.max(sprezyscie(self.wiek / 0.25), 0) * (1 + 0.25 * self.pulsy), kat)
		for i, k in pi_ do
			local a = k.f * 6.283 + self.wiek * 1.8
			local rr = R * (0.86 - 0.3 * self.pulsy)
			ust(k.p, Vector3.one * k.w * math.min(1, self.wiek * 4), CFrame.new(cf.Position + Vector3.new(math.cos(a) * rr, self.w.wysokosc * (0.45 + 0.25 * math.sin(a * 2 + i)), math.sin(a) * rr)))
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
M.WYGLADY = { banka_candy = wygladBanka, zegar_candy = wygladZegar, sen_candy = wygladSen, kamuflaz_candy = wygladKamuflaz, pnacza_candy = wygladPnacza, kurczaczki = wygladKurczaczki, szron = wygladSzron, kropelki = wygladKropelki, pekniety = wygladPekniety, glazy = wygladGlazy, kopula = wygladKopula, celownik = wygladCelownik, plomyki = wygladPlomyki, bable = wygladBable }

-- Karol 22.12 (zadanie: 13 nowych heksów, D-325): cegiełki scenek dla ScenkiDrzewka.luau (nowe umiejętności ze ścieżek klas)
M.narzedzia = {
	paleta = paleta, r = r, gladko = gladko, wybicie = wybicie, sprezyscie = sprezyscie,
	wez = wez, oddaj = oddaj, po = po, kleby = kleby, odlamki = odlamki, pierscien = pierscien, naZiemi = naZiemi, doKamery = doKamery,
	slad = slad, zbieranie = zbieranie, smugiPedu = smugiPedu, kurz = kurz, pekniecia = pekniecia, blysk = blysk, plama = plama,
	slupy = slupy, snop = snop, promienie = promienie, promienPostaci = promienPostaci, bryzg = bryzg, obloki = obloki, pazury = pazury,
	iskry = iskry, rdzen = rdzen, przodKamery = przodKamery, nowyStatus = nowyStatus,
	ruch = ruch, ust = ust, -- ScenkaSlime (22.12.2026)
	-- arkusze D-326 (23.12.2026)
	hex = hex, zPalety = zPalety, punktA = punktA, sierp = sierp, srodekZamachu = srodekZamachu, rzuty = rzuty, wyrasta = wyrasta,
	korona = korona, babelki = babelki, cien = cien, lampka = lampka, liscie = liscie, jezyki = jezyki,
}

--[[ KLOCKI DO ARKUSZY (23.12.2026, D-326) — wspólne dla plików Scenka<Nazwa>.luau, żeby efekt był opisem kształtów, a nie kodem.
	Układ przedmiotu: środek w (0, 0, 0), +X w prawo na ekranie, +Y w górę, +Z ku widzowi; wymiary w studach (kot ma ok. 4).
	Bryła = { kształt,  wymiar X, Y, Z,  miejsce X, Y, Z,  "#barwa",  obrót X, Y, Z w stopniach }, do tego pola: neon = true (barwa
	taka, jaka ma być NA EKRANIE: przelicza ją naNeon), prz = przezroczystość, rot = CFrame zamiast stopni.
	Kształty: blok, kula, elipsa, walec (oś wzdłuż X), klin (stok opada ku −Z), rog (kolec z czubkiem nad rogiem podstawy).
	Podgląd obok arkusza: python -B swiat/test_walki2/testy/podglad_przedmiotow.py Scenka<Nazwa> ]]
M.PRZEDMIOTY = {}
local function dodajKlocki(N)
	local V = Vector3.new

	-- barwa na ekranie → barwa części z materiału Neon (pomiar z nagrań: średnie barwy świecą dużo jaśniej)
	local NA_EKRANIE, W_CZESCI = { 0, 17, 38, 68, 165, 205, 226, 242, 255 }, { 0, 20, 42, 62, 98, 112, 140, 154, 180 }
	local function kanal(x: number): number
		local v = x * 255
		for i = 2, #NA_EKRANIE do
			if v <= NA_EKRANIE[i] then
				local u = (v - NA_EKRANIE[i - 1]) / (NA_EKRANIE[i] - NA_EKRANIE[i - 1])
				return (W_CZESCI[i - 1] + (W_CZESCI[i] - W_CZESCI[i - 1]) * u) / 255
			end
		end
		return W_CZESCI[#W_CZESCI] / 255
	end
	function N.naNeon(kolor: string): Color3
		local c = hex(kolor)
		return Color3.new(kanal(c.R), kanal(c.G), kanal(c.B))
	end

	------------------------------------------------------------------ listy brył
	local function obrotBryly(q): CFrame?
		if q.rot then
			return q.rot
		elseif q[9] or q[10] or q[11] then
			return CFrame.Angles(rad(q[9] or 0), rad(q[10] or 0), rad(q[11] or 0))
		end
		return nil
	end

	-- lista brył → gotowy przedmiot; nazwa służy podglądowi obok arkusza
	function N.przedmiot(nazwa: string, lista)
		local t = {}
		for i, q in lista do
			t[i] = { ks = if q[1] == "kula" and (q[2] ~= q[3] or q[3] ~= q[4]) then "elipsa" else q[1], wym = V(q[2], q[3], q[4]), poz = V(q[5], q[6], q[7]), rot = obrotBryly(q),
				kolor = if q.neon then N.naNeon(q[8]) else hex(q[8]), mat = if q.neon then NEON else GLADKI, prz = q.prz }
		end
		M.PRZEDMIOTY[nazwa] = t
		return t
	end

	-- łączy listy w jedną: razem({ lista, x, y, z, obrót X, Y, Z w stopniach, wielkość }, …)
	function N.razem(...)
		local w = {}
		for _, c in { ... } do
			local cf = CFrame.new(c[2] or 0, c[3] or 0, c[4] or 0) * CFrame.Angles(rad(c[5] or 0), rad(c[6] or 0), rad(c[7] or 0))
			local sk = c[8] or 1
			for _, q in c[1] do
				local x = cf * CFrame.new(q[5] * sk, q[6] * sk, q[7] * sk)
				local rot = obrotBryly(q)
				if rot then
					x *= rot
				end
				local p = x.Position
				table.insert(w, { q[1], q[2] * sk, q[3] * sk, q[4] * sk, p.X, p.Y, p.Z, q[8], rot = CFrame.new(p * -1) * x, neon = q.neon, prz = q.prz })
			end
		end
		return w
	end

	-- odbicie lewo–prawo (druga szczęka, drugie skrzydło); nie dla kształtu „rog”
	function N.lustro(lista)
		local w = {}
		for i, q in lista do
			local rot = obrotBryly(q)
			if rot then
				local a, c = rot.RightVector, rot.UpVector
				local e = a:Cross(c)
				rot = CFrame.fromMatrix(Vector3.zero, V(a.X, a.Y * -1, a.Z * -1), V(c.X * -1, c.Y, c.Z), V(e.X * -1, e.Y, e.Z))
			end
			w[i] = { q[1], q[2], q[3], q[4], q[5] * -1, q[6], q[7], q[8], rot = rot, neon = q.neon, prz = q.prz }
		end
		return w
	end

	--[[ Pierścień albo łuk z klocków w płaszczyźnie ekranu. o: R, szer (paska), gr = 0.4, n = 12, od = 0, do_ = 360 w stopniach
		(0 = prawo, 90 = góra), barwy = { "#…" } po kolei, neon, ostro = true: końce zwężają się (sierp; brzeg zewnętrzny na R), z. ]]
	function N.luk(o)
		local l, od, n = {}, o.od or 0, o.n or 12
		local krok = ((o.do_ or 360) - od) / n
		for i = 1, n do
			local kat = od + krok * (i - 0.5)
			local w = o.szer * (if o.ostro then math.sin(math.pi * (i - 0.5) / n) ^ 0.7 else 1)
			local R = o.R - (if o.ostro then w / 2 else 0)
			l[i] = { "blok", w, 2 * (R + w / 2) * math.tan(rad(math.abs(krok) / 2)) * 1.03, o.gr or 0.4, math.cos(rad(kat)) * R, math.sin(rad(kat)) * R, o.z or 0,
				o.barwy[(i - 1) % #o.barwy + 1], 0, 0, kat, neon = o.neon }
		end
		return l
	end

	-- krążki jeden na drugim, przodem do widza (słoje, moneta, tarcza): kregi = { { promień, "#barwa", neon? }, … } od największego;
	-- krok = o ile każdy następny jest grubszy (wystaje z obu stron)
	function N.krazki(kregi, gr: number, krok: number?)
		local l = {}
		for i, q in kregi do
			l[i] = { "walec", gr + (krok or 0.06) * (i - 1), q[1] * 2, q[1] * 2, 0, 0, 0, q[2], 0, 90, 0, neon = q[3] }
		end
		return l
	end

	-- sześciokąt przodem do widza (R = do rogu)
	function N.heks(R: number, gr: number, barwa: string, neon: boolean?)
		local l = {}
		for i = 1, 3 do
			l[i] = { "blok", R, R * 1.732, gr, 0, 0, 0, barwa, 0, 0, i * 60, neon = neon }
		end
		return l
	end

	-- trójkąt czubkiem w górę, podstawa w y = 0: ząb, kolec, płomień, drzazga (lewa połowa w pierwszej barwie, prawa w drugiej)
	function N.zab(wys: number, szer: number, gr: number, lewa: string, prawa: string?, neon: boolean?)
		return {
			{ "klin", gr, wys, szer / 2, szer / -4, wys / 2, 0, lewa, 0, 90, 0, neon = neon },
			{ "klin", gr, wys, szer / 2, szer / 4, wys / 2, 0, prawa or lewa, 0, -90, 0, neon = neon },
		}
	end

	-- romb pionowy, środek w (0, 0, 0): kryształ, liść, diament; gorny = jaka część wysokości jest nad środkiem (0,5 = równy)
	function N.romb(wys: number, szer: number, gr: number, lewa: string, prawa: string?, gorny: number?, neon: boolean?)
		local g = wys * (gorny or 0.5)
		return N.razem({ N.zab(g, szer, gr, lewa, prawa, neon) }, { N.zab(wys - g, szer, gr, prawa or lewa, lewa, neon), 0, 0, 0, 0, 0, 180 })
	end

	-- wydłużony ślad (szrama, iskra): płaski dół, wybrzuszona góra, dwa ostre końce; 2 bryły
	function N.szrama(dl: number, szer: number, gr: number, barwa: string, neon: boolean?)
		return {
			{ "klin", gr, szer, dl / 2, dl / -4, 0, 0, barwa, 0, 90, 0, neon = neon },
			{ "klin", gr, szer, dl / 2, dl / 4, 0, 0, barwa, 0, -90, 0, neon = neon },
		}
	end

	-- sznur: zachodzące na siebie elipsy wzdłuż punktów { x, y, grubość } — woda, błoto, dym, macka, ogon (z klocków wychodzi
	-- drewno); gl, gl2 = głębokość na początku i na końcu, dl = jak mocno elipsy na siebie zachodzą (2.3)
	function N.sznur(p, gl: number, gl2: number, z: number, barwy, dl: number?, neon: boolean?)
		local l, n = {}, #p
		for i, q in p do
			local a, c = p[math.max(i - 1, 1)], p[math.min(i + 1, n)]
			local dx, dy = c[1] - a[1], c[2] - a[2]
			local d = math.sqrt(dx * dx + dy * dy) / (if i == 1 or i == n then 1 else 2)
			l[i] = { "elipsa", d * (dl or 2.3), q[3], gl + (gl2 - gl) * (i - 1) / (n - 1), q[1], q[2], z, barwy[(i - 1) % #barwy + 1], 0, 0, math.deg(math.atan2(dy, dx)), neon = neon }
		end
		return l
	end

	-- punkty na spirali w równych odstępach (klocki nie rozjeżdżają się na zewnątrz): lista { x, y, kąt, u = 0…1 } i krok
	function N.spirala(n: number, R0: number, R1: number, zwoje: number, od: number)
		local dl, probki, DROBNO = 0, { { 0, 0 } }, 240
		local function pkt(u: number): (number, number)
			local a, R = rad(od + 360 * zwoje * u), R0 + (R1 - R0) * u
			return math.cos(a) * R, math.sin(a) * R
		end
		for i = 1, DROBNO do
			local x0, y0 = pkt((i - 1) / DROBNO)
			local x1, y1 = pkt(i / DROBNO)
			dl += math.sqrt((x1 - x0) ^ 2 + (y1 - y0) ^ 2)
			probki[i + 1] = { dl, i / DROBNO }
		end
		local l, j = {}, 1
		for i = 1, n do
			local cel = dl * (i - 0.5) / n
			while j < DROBNO and probki[j + 1][1] < cel do
				j += 1
			end
			local u = probki[j][2]
			local x, y = pkt(u)
			local xa, ya = pkt(math.max(0, u - 0.01))
			local xb, yb = pkt(math.min(1, u + 0.01))
			l[i] = { x, y, math.deg(math.atan2(yb - ya, xb - xa)), u }
		end
		return l, dl / n
	end

	------------------------------------------------------------------ rysowanie
	-- pionowy układ w punkcie: +X w prawo na ekranie, +Y w górę, +Z ku widzowi
	local function kuKamerze(p: Vector3): CFrame
		return CFrame.lookAt(p, p - przodKamery(p))
	end
	N.kuKamerze = kuKamerze

	--[[ Bryły przedmiotu z puli i funkcja, która je ustawia: rysuj(cf, w, sy, maska). w = wielkość (0 chowa), sy = rozciągnięcie
		w pionie (1 = zwykłe, 0,6 = rozpłaszczony), maska(i) = mnożnik wielkości bryły i (pojawianie się po kawałku).
		b = funkcja, którą daje K.ruch. ]]
	function N.bryly(b, przedmiot)
		local cz = {}
		for i, q in przedmiot do
			cz[i] = b(q.ks, q.kolor, q.mat)
		end
		return function(cf: CFrame, w: number, sy: number?, maska)
			local y = sy or 1
			local x = 1 / math.sqrt(math.max(y, 0.05))
			for i, q in przedmiot do
				local wym, poz = q.wym * (if maska then w * maska(i) else w), q.poz * w
				if y ~= 1 then
					poz = V(poz.X * x, poz.Y * y, poz.Z * x)
					if q.ks == "kula" then
						wym *= 1
					elseif q.rot then
						local a, c, e = q.rot.RightVector, q.rot.UpVector, q.rot.LookVector
						wym = V(wym.X * V(a.X * x, a.Y * y, a.Z * x).Magnitude, wym.Y * V(c.X * x, c.Y * y, c.Z * x).Magnitude, wym.Z * V(e.X * x, e.Y * y, e.Z * x).Magnitude)
					else
						wym = V(wym.X * x, wym.Y * y, wym.Z * x)
					end
				end
				local c = cf * CFrame.new(poz)
				ust(cz[i], wym, if q.rot then c * q.rot else c, q.prz)
			end
		end
	end

	--[[ Jeden przedmiot na scenie: wyrasta, stoi, kurczy się. o: czas; cf = gdzie stoi albo ruch(wiek, u) → CFrame, mnożnik wielkości?,
		rozciągnięcie?, maska?; w = 1; rosnie = 0.16; znika = 0.2 ]]
	function N.pokaz(fx, przedmiot, o)
		return ruch(fx, o.czas, function(b)
			local rys = N.bryly(b, przedmiot)
			local rosnie, znika = o.rosnie or 0.16, o.znika or 0.2
			return function(wiek, u)
				local cf, m, sy, maska = o.cf, 1, nil, nil
				if o.ruch then
					cf, m, sy, maska = o.ruch(wiek, u)
				end
				local g = (if rosnie > 0 then sprezyscie(wiek / rosnie) else 1) * (if znika > 0 then 1 - gladko((wiek - (o.czas - znika)) / znika) else 1)
				rys(cf, (o.w or 1) * g * (m or 1), sy, maska)
			end
		end)
	end

	--[[ Przedmioty w kręgu wokół `srodek` (punkt na ziemi). przedmiot = jeden albo { kilka } branych po kolei. o: ile, R, czas, w = 1;
		od = 0, do_ = 360: kąty w stopniach, 0 = w prawo na ekranie, 90 = za środkiem, 270 = przed nim (przerwa z przodu: od = -60,
		do_ = 240); pochyl = stopnie na zewnątrz (ujemne: do środka); wys = nad ziemią; kolejno = ile sekund zajmuje pojawienie się
		wszystkich; rosnie = 0.17; znika = 0.25; losowo = rozrzut wielkości (0.15); doWidza = przodem do kamery zamiast na zewnątrz;
		ruch = funkcja(wiek, i, u, kat) → mnożnik promienia, podniesienie, obrót przedmiotu (CFrame albo nil), mnożnik wielkości;
		przed = mnożnik wielkości tych najbliżej widza (1), żeby nie zasłoniły nóg ]]
	function N.krag(fx, srodek: Vector3, przedmiot, o)
		local rozne = if przedmiot[1].ks then { przedmiot } else przedmiot
		return ruch(fx, o.czas, function(b)
			local l, od, zakres = {}, o.od or 0, (o.do_ or 360) - (o.od or 0)
			for i = 1, o.ile do
				local s = if zakres >= 360 then (i - 1) / o.ile elseif o.ile > 1 then (i - 1) / (o.ile - 1) else 0.5
				l[i] = { rys = N.bryly(b, rozne[(i - 1) % #rozne + 1]), kat = rad(od + zakres * s), o = (o.kolejno or 0) * (i - 1) / o.ile, w = (o.w or 1) * (1 + r(-1, 1) * (o.losowo or 0)) }
			end
			local uklad, rosnie, znika = kuKamerze(srodek), o.rosnie or 0.17, o.znika or 0.25
			return function(wiek, u)
				for i, q in l do
					local t = wiek - q.o
					local g = (if t <= 0 then 0 elseif rosnie > 0 then sprezyscie(t / rosnie) else 1) * (if znika > 0 then 1 - gladko((wiek - (o.czas - znika)) / znika) else 1)
					local mR, h, obr, mw = 1, 0, nil, 1
					if o.ruch then
						mR, h, obr, mw = o.ruch(math.max(t, 0), i, u, q.kat)
					end
					if o.przed then
						mw = (mw or 1) * (1 - (1 - o.przed) * math.max(0, math.sin(q.kat) * -1))
					end
					local R = o.R * (mR or 1)
					local c = uklad * CFrame.new(math.cos(q.kat) * R, (o.wys or 0) + (h or 0), math.sin(q.kat) * R * -1)
					if not o.doWidza then
						c *= CFrame.Angles(0, q.kat + math.pi / 2, 0)
					end
					if o.pochyl then
						c *= CFrame.Angles(rad(o.pochyl), 0, 0)
					end
					q.rys(if obr then c * obr else c, q.w * g * (mw or 1))
				end
			end
		end)
	end

	--[[ Drobiazgi: lecą, koziołkują i odbijają się od ziemi. przedmioty = { kilka } branych po kolei. o: p = skąd; ile; sila = 14 (na boki);
		gora = 14; czas = 1; podloga = Y ziemi; w = 1; kier = dokąd głównie lecą (bez tego dookoła). Ku kamerze lecą słabiej, żeby
		nie zasłoniły postaci. ]]
	function N.rozrzut(fx, przedmioty, o)
		return ruch(fx, o.czas or 1, function(b)
			local l, przod, podloga = {}, przodKamery(o.p), o.podloga or o.p.Y - 3
			for i = 1, o.ile do
				local kat = (i + r(-0.3, 0.3)) / o.ile * 6.283
				local v = V(math.cos(kat), 0, math.sin(kat)) * r(0.7, 1.15)
				if o.kier then
					v = v * 0.55 + o.kier * r(0.5, 1.1)
				end
				v -= przod * math.max(v:Dot(przod), 0) * 0.6
				l[i] = { rys = N.bryly(b, przedmioty[(i - 1) % #przedmioty + 1]), poz = o.p, v = v * (o.sila or 14) + V(0, (o.gora or 14) * r(0.7, 1.15), 0), o = r(0, 6),
					kr = r(4, 8) * (if i % 2 == 0 then 1 else -1), w = (o.w or 1) * r(0.85, 1.15) }
			end
			return function(wiek, u, d)
				for _, q in l do
					q.v += V(0, -40 * d, 0)
					q.poz += q.v * d
					if q.poz.Y < podloga + 0.25 and q.v.Y < 0 then
						q.poz = V(q.poz.X, podloga + 0.25, q.poz.Z)
						q.v = V(q.v.X * 0.5, q.v.Y * -0.35, q.v.Z * 0.5)
						q.kr *= 0.5
					end
					q.o += q.kr * d
					q.rys(CFrame.new(q.poz) * CFrame.Angles(q.o, q.o * 0.6, q.o * 0.4), q.w * math.min(1, wiek * 14) * (1 - u ^ 4))
				end
			end
		end)
	end

	--[[ Wielki przedmiot spada na cel i uderza dokładnie w chwili trafienia. Wołaj w fazie „start” z przed = k.czas. o: cel = gdzie staje
		jego środek; wys = skąd spada (8); lot = 0.26; stoi = ile stoi po uderzeniu (0.3); znika = 0.2; w = 1; obrot = CFrame przedmiotu
		(układ ku widzowi), wlot = CFrame na początku lotu; bokiem = o ile w bok zaczyna (+ w prawo); zgniot = 0.35;
		odskok = true: po uderzeniu nie kurczy się, tylko odlatuje w górę jak stempel ]]
	function N.spada(fx, przedmiot, o)
		local lot, stoi, znika = o.lot or 0.26, o.stoi or 0.3, o.znika or 0.2
		return po(fx, math.max(0, o.przed - lot), function()
			ruch(fx, lot + stoi + znika, function(b)
				local rys, baza = N.bryly(b, przedmiot), kuKamerze(o.cel)
				local obrot = o.obrot or CFrame.new()
				return function(wiek)
					local u, t = math.clamp(wiek / lot, 0, 1), math.max(wiek - lot, 0)
					local sy = if wiek < lot then 1 + 0.16 * u else 1 - (o.zgniot or 0.35) * math.exp(t * -9) * math.cos(t * 24)
					local z = math.clamp((t - stoi) / znika, 0, 1)
					local h = (o.wys or 8) * (1 - u * u) + (if o.odskok then 11 * z * z else 0)
					local cf = baza * CFrame.new((o.bokiem or 0) * (1 - u), h, 0) * (if o.wlot then o.wlot:Lerp(obrot, u * u) else obrot)
					rys(cf, (o.w or 1) * math.min(1, wiek / 0.07) * (if o.odskok then 1 - math.max(0, z - 0.8) * 5 else 1 - gladko(z)), if o.odskok then sy + 0.25 * z else sy)
				end
			end)
		end)
	end

	--[[ Wstęga z odcinków wzdłuż krzywej: język, wąż dymu, pnącze, wiatr, szarfa. o: czas; n = 10; tor(s, wiek, u) → punkt, s = 0…1;
		szer(s, wiek, u) → szerokość (0 chowa odcinek); gr = grubość w studach (bez tego przekrój jest równy szerokości);
		barwy = { Color3 } po kolei, co = ile odcinków ma jedną barwę (1); neon; ksztalt = "blok" albo "elipsa" ]]
	function N.wstega(fx, o)
		return ruch(fx, o.czas, function(b)
			local n, l = o.n or 10, {}
			for i = 1, n do
				l[i] = b(o.ksztalt or "blok", o.barwy[math.floor((i - 1) / (o.co or 1)) % #o.barwy + 1], if o.neon then NEON else GLADKI)
			end
			return function(wiek, u)
				local a = o.tor(0, wiek, u)
				for i, p in l do
					local e = o.tor(i / n, wiek, u)
					local w, dl = o.szer((i - 0.5) / n, wiek, u), (e - a).Magnitude
					if w < 0.05 or dl < 0.01 then
						ust(p, Vector3.zero, CFrame.new(a))
					else
						local sr, os = (a + e) / 2, (e - a) / dl
						local bok = (workspace.CurrentCamera.CFrame.Position - sr):Cross(os)
						bok = if bok.Magnitude > 0.01 then bok.Unit else Vector3.yAxis
						ust(p, V(dl * 1.12 + w * 0.15, w, o.gr or w), CFrame.fromMatrix(sr, os, bok, os:Cross(bok)))
					end
					a = e
				end
			end
		end)
	end

	-- układ ku widzowi z +X w stronę ciosu (na lustrzanym ringu też): układ, znak (1 = cios leci w prawo)
	function N.ukladCiosu(p: Vector3, kier: Vector3): (CFrame, number)
		local c = kuKamerze(p)
		return c, if math.sign(kier:Dot(c.RightVector)) < 0 then -1 else 1
	end

	--[[ Odłamki w płaszczyźnie ekranu: rozlatują się od środka czubkiem (+Y) na zewnątrz. o: p, ile, R0, R1, czas, w = 1,
		katy = { stopnie } albo od, do_ (0 = prawo, 90 = góra); blizej = o ile ku widzowi (1.5); obrot = ile stopni się obracają;
		losowo = rozrzut długości lotu (0.2); promien(kat) = mnożnik drogi dla kąta w radianach ]]
	function N.wachlarz(fx, przedmiot, o)
		local rozne = if przedmiot[1].ks then { przedmiot } else przedmiot
		return ruch(fx, o.czas, function(b)
			local ile = if o.katy then #o.katy else o.ile
			local l, od, zakres = {}, o.od or 0, (o.do_ or 360) - (o.od or 0)
			for i = 1, ile do
				local kat = if o.katy then rad(o.katy[i]) else rad(od + zakres * (if zakres >= 360 then (i - 1) / ile else (i - 0.5) / ile))
				l[i] = { rys = N.bryly(b, rozne[(i - 1) % #rozne + 1]), kat = kat, m = (1 + r(-1, 1) * (o.losowo or 0.2)) * (if o.promien then o.promien(kat) else 1), w = (o.w or 1) * r(0.85, 1.15), kr = r(-1, 1) }
			end
			local c = kuKamerze(o.p) * CFrame.new(0, 0, o.blizej or 1.5)
			return function(_, u)
				local x = wybicie(u * 1.15)
				local g = math.min(1, u * 9) * (1 - gladko((u - 0.6) / 0.4))
				for _, q in l do
					local R = (o.R0 + (o.R1 - o.R0) * x) * q.m
					q.rys(c * CFrame.new(math.cos(q.kat) * R, math.sin(q.kat) * R, 0) * CFrame.Angles(0, 0, q.kat - math.pi / 2 + q.kr * rad(o.obrot or 0) * x), q.w * g)
				end
			end
		end)
	end

	-- przedmioty zlatujące się do punktu (faza zbierania): p = funkcja → punkt; o: ile, R, czas, w = 1, z = ku widzowi
	function N.zlatuja(fx, przedmioty, p: () -> Vector3, o)
		return ruch(fx, o.czas, function(b)
			local l = {}
			for i = 1, o.ile do
				l[i] = { rys = N.bryly(b, przedmioty[(i - 1) % #przedmioty + 1]), a = i / o.ile * 6.283 + r(-0.25, 0.25), R = o.R * r(0.8, 1.15), kr = r(3, 6) * (if i % 2 == 0 then 1 else -1) }
			end
			return function(wiek, u)
				local c = kuKamerze(p()) * CFrame.new(0, 0, o.z or 0.5)
				local gasnie = 1 - gladko((u - 0.86) / 0.14)
				for i, q in l do
					local s = (u * 1.6 + i / o.ile) % 1
					local R, a = q.R * (1 - s ^ 1.5), q.a + s * 1.2
					q.rys(c * CFrame.new(math.cos(a) * R, math.sin(a) * R, 0) * CFrame.Angles(0, 0, a + wiek * q.kr), (o.w or 1) * math.min(1, s * 6) * (1 - 0.55 * s) * math.min(1, u * 8) * gasnie)
				end
			end
		end)
	end

	--[[ Łuk za bronią: przedmiot z `warstwy` × `ile` odcinków (kąty od −150° za głową do 32° z przodu, promień 6) odsłania się za
		ostrzem i gaśnie od ogona. Uderza w chwili k.czas. ]]
	function N.zamachBronia(fx, k, przedmiot, ile: number, trwa: number, gasnie: number)
		po(fx, math.max(0, k.czas - trwa), function()
			local cf = srodekZamachu(k.A, k.kier)
			local dal = (k.D:cfZiemi().Position - k.A:cfZiemi().Position).Magnitude
			local w = math.clamp(dal * 0.55 + 2.6, 5, 7.4) / 6
			local stoi: CFrame? = nil
			N.pokaz(fx, przedmiot, { czas = trwa + gasnie, rosnie = 0, znika = 0, ruch = function(wiek)
				local glowa = 1.05 * (1 - (1 - math.min(wiek / trwa, 1)) ^ 2)
				local ogon = 1.15 * gladko((wiek - trwa * 0.55) / (gasnie + trwa * 0.45))
				if wiek >= trwa and not stoi then
					stoi = cf()
				end
				return stoi or cf(), w, nil, function(i)
					local x = ((i - 1) % ile + 0.5) / ile
					return math.clamp((glowa - x) * 8, 0, 1) * math.clamp((x - ogon) * 6 + 0.2, 0, 1)
				end
			end })
		end)
	end

	------------------------------------------------------------------ cel i stan na głowie
	-- czubek uszu kota nad ziemią: wpis.wysokosc Maga liczy też kostur; u potworów po prostu wysokość
	function N.wzrostCelu(D): number
		local kosc = D.model and D.model:FindFirstChild("Head")
		if kosc and kosc:IsA("BasePart") then
			return math.min(D.wpis.wysokosc, kosc.CFrame.Position.Y - D:cfZiemi().Position.Y + 1.5)
		end
		return D.wpis.wysokosc
	end

	--[[ Ozdoba stanu z przedmiotu (siódmy element arkusza): Efekty.WYGLADY.<nazwa> = K.stan(PRZEDMIOT, o). Siedzi na głowie, zawsze
		przodem do widza, przechyla się z głową, kołysze się i podskakuje przy tyknięciu. o: w = 1; gora = 0.62, tyl = 0.2 od środka
		głowy; x, y, z = przesunięcie na ekranie; plecy = o tyle w bok, zawsze po stronie pleców (nad głową chowa się pod paskiem
		życia, z przodu zasłania pyszczek); pochyl = stopnie w bok; kiwa = 0.06; puls = 0.5 s; prosto = nie przechyla się z głową;
		ruch = funkcja(wiek, puls, d) → CFrame dodatkowy, mnożnik wielkości, rozciągnięcie, maska;
		dodatki = funkcja(b, q) → funkcja(baza, wiek, puls, d, wielkość) na własne bryły, b jak w K.bryly;
		trafiony = funkcja(fx, stan, punkt, kier): postać z tą ozdobą dostała cios (kier = dokąd leciał), np. łuki odbicia od skorupy;
		szczyt = jak wysoko sięga nad podstawą (bez tego liczy się z przedmiotu): kamera w zbliżeniu zostawia na to miejsce;
		odpryski = { przedmioty }, ile = 5: lecą przy nałożeniu i każdym tyknięciu ]]
	function N.stan(przedmiot, o)
		return function(fx, aktor)
			local czas = o.puls or 0.5
			local s = nowyStatus(fx, aktor, czas)
			local q = math.clamp(N.wzrostCelu(aktor) / 4.4, 1, 1.9)
			local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
				return s:bryla(ks, kolor, mat)
			end
			local rys = N.bryly(b, przedmiot)
			local wlasne = if o.dodatki then o.dodatki(b, q) else nil
			local kosc = aktor.model and aktor.model:FindFirstChild("Head")
			local srodek: Vector3? = nil
			local szczyt = o.szczyt or 0
			if not o.szczyt then
				for _, p in przedmiot do
					szczyt = math.max(szczyt, p.poz.Y + math.min(p.wym.Y, p.wym.X) * 0.5)
				end
			end
			function s:rysuj(cf, d)
				local jest = kosc and kosc:IsA("BasePart")
				local stopa = if jest then kosc.CFrame * CFrame.new(0, o.gora or 0.62, o.tyl or 0.2) else cf * CFrame.new(0, self.w.wysokosc * 0.84, 0)
				local pion = kuKamerze(stopa.Position)
				local przechyl = 0
				if jest and not o.prosto then
					local g = kosc.CFrame.UpVector
					przechyl = math.clamp(math.atan2(g:Dot(pion.RightVector) * -1, math.max(g.Y, 0.2)), -0.6, 0.6)
				end
				local puls = self.pulsy / czas
				local baza = pion * CFrame.Angles(0, 0, przechyl + rad(o.pochyl or 0) + math.sin(self.wiek * 2.6) * (o.kiwa or 0.06))
					* CFrame.new((o.x or 0) * q, (o.y or 0) * q + math.abs(math.sin(puls * 6.283)) * 0.3 * puls * q, (o.z or 0) * q)
				local dod, m, sy, maska = nil, 1, nil, nil
				if o.ruch then
					dod, m, sy, maska = o.ruch(self.wiek, puls, d)
				end
				if o.plecy then
					local bok = if kosc and kosc:IsA("BasePart") then kosc.CFrame.LookVector:Dot(pion.RightVector) else 0
					if math.abs(bok) > 0.2 then
						s.strona = -math.sign(bok)
					end
					baza *= CFrame.new(o.plecy * (s.strona or -1) * q, 0, 0)
				end
				if dod then
					baza *= dod
				end
				srodek = baza.Position
				s.czubek = stopa.Position.Y - cf.Position.Y + ((o.y or 0) + szczyt * (o.w or 1)) * q
				local g = q * (o.w or 1) * sprezyscie(self.wiek / 0.3)
				rys(baza, g * (m or 1), sy or 1 - 0.22 * math.sin(puls * 9.4) * puls, maska)
				if wlasne then
					wlasne(baza, self.wiek, puls, d, g)
				end
			end
			if o.trafiony then
				function s:trafiony(p: Vector3, kier: Vector3)
					o.trafiony(fx, self, p, kier)
				end
			end
			function s:buch(cf)
				if o.odpryski then
					N.rozrzut(fx, o.odpryski, { p = srodek or cf.Position + V(0, N.wzrostCelu(aktor), 0), ile = o.ile or 5, sila = 5, gora = 8, czas = 0.7, podloga = cf.Position.Y, w = q })
				end
			end
			return s
		end
	end

	-- promień samego ciała (bez maczugi i długiego ogona), najwyżej 3,5: olbrzym nie dostaje efektu na pół areny
	function N.cialo(D): number
		return math.min(math.min(D.wpis.szerokosc, D.wpis.glebokosc) * 0.5 + 0.4, 3.5)
	end

	--[[ Pocisk z przedmiotów: Efekty.POCISKI.<nazwa> = K.pocisk(function(b) local rys = K.bryly(b, PRZEDMIOT); return function(cf,
		wiek, u) … end end). Układ cf: +X do przodu, +Y w górę. Po locie wszystko wraca do puli; co zostaje w celu, rysuje scenka. ]]
	function N.pocisk(przygotuj)
		return function(fx, od: Vector3, do_: Vector3, czas: number, opcje)
			local wziete = {}
			local rys = przygotuj(function(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
				local p = wez(fx, ks, kolor, mat)
				table.insert(wziete, { ks, p })
				return p
			end)
			local wiek = 0
			opcje.wLocie = function(cf: CFrame, u: number, d: number)
				wiek += d
				rys(cf * CFrame.Angles(0, math.pi / 2, 0), wiek, u) -- z układu lotu (przód −Z) na układ przedmiotu (przód +X)
			end
			opcje.poLocie = function()
				for _, q in wziete do
					oddaj(fx, q[1], q[2])
				end
				table.clear(wziete)
			end
			return fx.lotPocisku(fx, {}, od, do_, czas, opcje)
		end
	end

	--[[ Ozdoba stanu z miejscem zależnym od wzrostu: niski nosi ją na głowie, wysoki (ponad 5,6 studa) na piersi, bo tuż nad jego
		głową zaczynają się paski życia. o = jak w K.stan; piers = { w = wielkość, x = w bok }; zawsze = true: na piersi u każdego. ]]
	function N.naGlowieAlboPiersi(przedmiot, o, piers)
		return function(fx, aktor)
			local h = N.wzrostCelu(aktor)
			if h <= 5.6 and not piers.zawsze then
				return N.stan(przedmiot, o)(fx, aktor)
			end
			local q = math.clamp(h / 4.4, 1, 1.9)
			local t = table.clone(o)
			t.w, t.x, t.prosto = piers.w or o.w, piers.x or 0, true
			t.gora, t.tyl = 0, 0
			t.y = (if aktor.model and aktor.model:FindFirstChild("Head") then -0.24 else -0.34) * h / q
			t.z = math.min(aktor.wpis.szerokosc, aktor.wpis.glebokosc, h * 0.6) * 0.5 / q + 0.35
			return N.stan(przedmiot, t)(fx, aktor)
		end
	end
end
dodajKlocki(M.narzedzia)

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
