--!strict
-- Ujecia: 14 ujęć zapowiedzi „In this town” (scenariusz w sejfie: B&C/Marketing/Zapowiedź gry — In this town).
-- Każde ujęcie buduje swoich aktorów od zera na scenie klienta i zwraca tabelę dla Film.graj.
-- Czasy w ujęciu liczone od jego początku; w komentarzach czas w gotowym filmie (ścieżka dźwiękowa A).
-- Pozy w stopniach: {rx, ry, rz, dy}; nazwy stawów R15 (kot i NPC), pet: Tulow, Glowa, Ogon…
local RS = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")

local F = RS:WaitForChild("FilmZapowiedz")
local Film = require(F:WaitForChild("Film")) :: any
local A = require(F:WaitForChild("Aktorzy")) :: any
local Plany = require(F:WaitForChild("Plany")) :: any
local P = Plany.P

local U = {}
U.czasy = { 3.5, 1.2, 1.2, 1.1, 3.0, 3.5, 2.0, 2.0, 2.0, 2.0, 2.0, 3.5, 2.5, 4.0 }
-- klucz Lasu z gry (KluczeBram/klucz_las, 0,9 × 2,8 studa przy skali 1; trzon wzdłuż Y, pióro na dole)
U.skalaKlucza = 0.7
U.wsunKlucza = 0.3      -- ile pióra chowa się w dziurce
U.chwytOdGlowki = 0.1   -- łapa od końca główki (żołędzia): klucz trzymany za główkę, nie wystaje ku pyszczkowi
-- wersja 2 — kamery i czasy ujęć 1–6 (do strojenia stopklatkami, nagraj.py --przed)
U.kam1 = { Vector3.new(47.0, 400.9, 4801.4), Vector3.new(64.2, 405.9, 4798.8), Vector3.new(49.0, 401.1, 4801.2),
	Vector3.new(64.2, 405.7, 4798.8), 40, 38 }
U.kot1 = { Vector3.new(60.6, 400, 4797.6), Vector3.new(63.0, 400, 4800) } -- kot bokiem do kamery, pyskiem ku kłódce
U.kam2 = { 1.8, -7.0, 1.5, -0.8, 36 }
U.kam3 = { Vector3.new(-1.4, 4.4, 5.6), Vector3.new(1.0, 3.3, 0), 36 } -- od rogu kowadła: twarz kowala (policzek na blacie) nie chowa się za jego ramieniem
U.kam4 = { 2.8, 1.1, 6.5, 1.5, 0.9, 38 } -- z boku: twarz maga na księdze, kapelusz, pulpit do ziemi
-- ujęcie 5: poza wiszenia {ramię w górę-przód, łokieć}, tempo kopania nogami, czasy
-- { przysiad, wybicie, wbicie klucza, zerknięcie do kamery, szarpnięcie, klik }, kamera względem dziurki
U.wisiRx = 104
U.wisiLokiec = 4
U.tempoWisi = 0.7
U.wysun5 = 0.5 -- o ile klucz (i kot) jest cofnięty przed wbiciem
U.t5 = { 0.5, 0.8, 1.1, 1.7, 2.25, 2.55 }
-- kamera 5: { A: kot na ziemi, B: po skoku (kamera idzie w górę za kotem), C: koniec }, pary poz/cel względem dziurki
U.kam5 = { Vector3.new(-0.9, -3.5, 5.8), Vector3.new(-1.95, -2.45, 0), Vector3.new(-0.9, -3.45, 5.5),
	Vector3.new(-1.0, -1.5, 0), Vector3.new(-1.0, -3.3, 4.9), Vector3.new(-0.9, -1.3, 0), 46 }
-- ujęcie 6: { kłódka puszcza, wrota od, wrota do, wstaje od, wstaje do, rzut klucza, marsz, biel }
U.t6 = { 0.18, 1.05, 2.65, 1.95, 2.5, 2.35, 2.5, 3.1 }
-- siad kota po upadku: o ile opuścić korzeń (z zapasem — podparcie nóg zatrzymuje kota na bruku)
U.siadDy = -1.3
-- gdzie pada kłódka: { przesunięcie X, Z względem miejsca zawieszenia, obrót w poziomie } — obok kota, nie w nim
U.klodka6 = { 0, -3.25, -8 }
-- klucz leżący na bruku w ujęciu 14 { X, Z } — tam, dokąd leci w ujęciu 6
U.klucz14 = { 57.3, 4799.3 }
-- o ile przed kłódką (ku widzowi) siada kot po upadku — środek koła, w którym nie kładą się ogniwa
U.kotPodKluczem = 2.55
U.marsz6 = 4.4
U.kam6 = { Vector3.new(51.0, 401.0, 4800.8), Vector3.new(66, 404.6, 4800), Vector3.new(52.5, 401.1, 4800.65),
	Vector3.new(68, 404.6, 4800), Vector3.new(54.0, 401.2, 4800.5), Vector3.new(70, 404.4, 4800), 46, 48 }
-- światło ujęcia 6 przy otwartych wrotach: { lampa za bramą, dodatek promieni, zmiana ekspozycji }
U.swiatlo6 = { 0.8, 0.12, -0.2 }
-- ujęcie 13: kamera {poz, cel na początku; poz, cel po najeździe; fov, fov} względem głowy kota; kropla i dymek
U.kam13 = { Vector3.new(6.4, 6.4, -3.2), Vector3.new(-0.6, -1.2, 0), Vector3.new(5.0, 3.7, -1.3), Vector3.new(0, -0.2, 0), 46, 36 }
U.kropla13 = { 1.0, 0.4, -0.78 }
U.mew13 = { -0.45, 2.1 }
-- miecz po upadku: {x, z względem kota, obrót w poziomie}
U.miecz13 = { 1.9, 1.3, 35 }
-- ujęcie 14: kamera {poz, cel; poz, cel; fov}, bieg uciekinierów {od, do}
U.kam14 = { Vector3.new(49.5, 401.1, 4800.7), Vector3.new(66, 405.9, 4800), Vector3.new(51.0, 401.2, 4800.6),
	Vector3.new(66, 405.9, 4800), 50 }
U.t14 = { 0.7, 2.3 }
-- światło ujęcia 14: { lampa za bramą, promienie słońca, zmiana ekspozycji, poświata, próg poświaty } — przy słońcu
-- w prześwicie bramy mocniejsze promienie i poświata zalewają kadr żółcią (widać to dopiero po kilku sekundach)
U.swiatlo14 = { 0.25, 0.04, -0.2, 0.35, 1.8 }
-- ujęcie 7: kamera {poz, cel} × 3 (start, cios, koniec) względem miejsca walki, fov × 2; dokąd patrzy kot (z)
U.kam7 = { Vector3.new(-5.9, 2.7, 8.2), Vector3.new(-0.7, 2.2, 0), Vector3.new(-5.7, 2.65, 7.9), Vector3.new(-0.6, 2.2, 0),
	Vector3.new(-5.65, 2.65, 7.8), Vector3.new(-0.55, 2.2, 0), 46, 45 }
-- ujęcie 11: kamera po skosie zza kota {wzdłuż osi walki, w bok, cel wzdłuż osi} dla trzech cięć; skręt kota ku kamerze
U.kam11 = { { -3.3, 8.2, 1.9 }, { -3.3, 8.2, 1.8 }, { -2.6, 10.2, 2.4 } }
U.pet11 = 2.2 -- ujęcie 11: pet stoi tyle w bok od kota, od strony kamery
-- ujęcie 11, na każde cięcie: gdzie ląduje czubek broni {wzdłuż osi ku potworowi, w bok ku kamerze} licząc od środka
-- polany, i skręt kota ku kamerze (jak w wersji 2: pyszczek widać przy zamachu i po ciosie)
U.cios11 = { { 2.36, 2.46, 2.6 }, { 3.37, 0.52, 2.6 }, { 2.36, 3.46, 2.6 } }
U.kot7 = { -0.53, 3.73, 38 } -- ujęcie 7: gdzie ląduje czubek miecza {x, z} względem miejsca walki; skręt kota ku kamerze (stopnie)
U.schowaj7 = { Vector3.new(-6.5, 8, 6.5), Vector3.new(7, 16, 7) }
U.schowaj7a = { Vector3.new(-6.5, 8, 6.5), Vector3.new(7, 16, 7) } -- ujęcie 7: co znika sprzed kamery
U.slime7 = { Vector3.new(1.4, 0, 0), Vector3.new(-5, 0, 4.0) } -- ujęcie 7: gdzie stoi slime i dokąd patrzy
U.liczba7 = Vector3.new(-0.9, 0, -0.6) -- ujęcie 7: skąd wyskakuje liczba obrażeń, względem miejsca trafienia
-- ujęcie 8: kamera po wykluciu {poz, cel, fov} × 2 względem gniazda; wysokość łuku skoku peta
U.kam8 = { Vector3.new(0.3, 2.2, -4.6), Vector3.new(0, 2.6, 1.6), 43, Vector3.new(0.33, 2.5, -4.0), Vector3.new(0, 2.95, 2.4), 43 }
U.luk8 = 2.0
-- jajko leśne z gry: przy skali 1 ma ok. 5,2 × 4,5 studa razem z gniazdem
U.skalaJajka = 0.55
U.obrotJajka = 0
-- ujęcie 10: zgięcie dłoni z mieczem przy uniesieniu (stopnie; chwyt broni z gry)
U.reka10 = -180
U.reka10y = 0
U.ramie10 = { 166, 24 } -- ramię w górę i na zewnątrz: ostrze obok głowy, pyszczek odsłonięty
-- kamery {przesunięcie kamery, przesunięcie celu, fov}: ujęcie 9 względem blatu kowadła, 10 względem kota
U.kam9 = { Vector3.new(-2.4, 2.0, 6.0), Vector3.new(-0.45, 1.0, -0.6), 48 }
-- ujęcie 9: kot na skrzynce {x, z, wysokość skrzynki, obrót ku kowalowi w stopniach} względem kowadła — stoi przy rogu,
-- obrócony wokół miejsca uderzenia tak, żeby jego głowa i hełm mijały głowę kowala śpiącego na blacie; pozy prawej ręki {ramię X, ramię Z, łokieć, dłoń}
-- (dobrane przeszukaniem w Luau: przy ciosie kamień ląduje na ostrzu ok. (−1,4; blat+0,4; 0,2) względem kowadła)
U.kot9 = { -1.75, -2.155, 1.625, 40.6 }
U.poza9 = { spocz = { 110, 0, 80, 75 }, zamach = { 180, 0, 10, -150 }, cios = { 110, 0, 80, 75 } }
U.kam10 = { Vector3.new(-4.0, 1.1, -3.1), Vector3.new(0, 3.8, -0.45), 52 }

local sin, cos, rad, abs, clamp = math.sin, math.cos, math.rad, math.abs, math.clamp
local V = Vector3.new
local CF = CFrame.new
local ANG = CFrame.Angles

local function plany(): Folder
	return workspace.FilmZapowiedz.Plany
end

local function g(u: number): number -- wygładzenie 0..1
	return Film.wygladz(u)
end

local function przedz(t: number, a: number, b: number): number
	return clamp((t - a) / (b - a), 0, 1)
end

-- ===== wygładzenia i ruch (wersja 2) =====
local function wyj(u: number): number -- szybki start, łagodny koniec
	u = clamp(u, 0, 1)
	return 1 - (1 - u) ^ 3
end
local function wej(u: number): number -- łagodny start, szybki koniec
	u = clamp(u, 0, 1)
	return u ^ 3
end
local function back(u: number, sila: number?): number -- dojście z lekkim przestrzeleniem
	u = clamp(u, 0, 1)
	local c1 = sila or 1.70158
	local c3 = c1 + 1
	return 1 + c3 * (u - 1) ^ 3 + c1 * (u - 1) ^ 2
end
local function imp(t: number, t0: number, dl: number): number -- impuls 0→1→0 w [t0, t0 + dl]
	local u = (t - t0) / dl
	return if u > 0 and u < 1 then sin(u * math.pi) else 0
end
local function drg(t: number, t0: number, czest: number, tlum: number): number -- gasnące drganie od chwili t0
	local u = t - t0
	return if u > 0 then math.exp(-tlum * u) * sin(u * czest) else 0
end
-- wysokość nad ziemią przy spadku z `h` (grawitacja `gr`) z odbiciami o współczynniku `e`
local function odbij(tau: number, h: number, gr: number, e: number): number
	if tau <= 0 then
		return h
	end
	local t0 = math.sqrt(2 * math.max(h, 0) / gr)
	if tau < t0 then
		return h - 0.5 * gr * tau * tau
	end
	local v = gr * t0 * e
	local tt = tau - t0
	for _ = 1, 3 do
		local dl = 2 * v / gr
		if tt < dl then
			return v * tt - 0.5 * gr * tt * tt
		end
		tt -= dl
		v *= e
	end
	return 0
end
-- zatrzymanie w kadrze przy trafieniu: czas stoi przez `dl` od chwili `tc`, potem płynie dalej
local function stopT(t: number, tc: number, dl: number): number
	return if t < tc then t elseif t < tc + dl then tc else t - dl
end

-- ===== światło planów (zestawy; miejsce filmowe jest lokalne, więc wolno zmieniać Lighting) =====
local function rgb(r: number, gg: number, b: number): Color3
	return Color3.fromRGB(r, gg, b)
end
local SWIATLA: { [string]: any } = {
	-- świt na placu: słońce nisko dokładnie za bramą (wschód = +X), mur w chłodnym cieniu, ciepłe niebo
	swit = {
		L = { ClockTime = 6.95, GeographicLatitude = 23, Brightness = 2.7, EnvironmentDiffuseScale = 0.62,
			EnvironmentSpecularScale = 0.45, Ambient = rgb(96, 88, 118), OutdoorAmbient = rgb(170, 158, 188),
			ColorShift_Top = rgb(255, 186, 120), ColorShift_Bottom = rgb(92, 80, 132), ShadowSoftness = 0.3,
			ExposureCompensation = 0.12 },
		atm = { Density = 0.26, Offset = 0.12, Color = rgb(255, 210, 168), Decay = rgb(255, 160, 110), Glare = 0.6, Haze = 1.1 },
		bloom = { 0.55, 28, 1.45 },
		kolor = { Saturation = 0.16, Contrast = 0.1, Brightness = 0.02, TintColor = rgb(255, 243, 230) },
		promienie = { 0.16, 0.75 },
	},
	-- las w dzień (ustawienia wersji 1 — te kadry były w porządku)
	las = {
		L = { ClockTime = 17.3, GeographicLatitude = 23, Brightness = 2.6, EnvironmentDiffuseScale = 0.55,
			EnvironmentSpecularScale = 0.4, Ambient = rgb(70, 62, 78), OutdoorAmbient = rgb(150, 128, 150),
			ColorShift_Top = rgb(255, 196, 140), ColorShift_Bottom = rgb(70, 60, 110), ShadowSoftness = 0.25,
			ExposureCompensation = 0 },
		atm = { Density = 0.2, Offset = 0.05, Color = rgb(255, 214, 180), Decay = rgb(140, 110, 150), Glare = 0, Haze = 0.4 },
		bloom = { 0.3, 20, 2.2 },
		kolor = { Saturation = 0.08, Contrast = 0.06, Brightness = 0.02, TintColor = rgb(255, 244, 236) },
		promienie = { 0, 0.6 },
	},
	-- plac w dzień (kuźnia, ulepszenie): słońce wyżej i z boku, bez przepalonych murów
	plac = {
		L = { ClockTime = 9.6, GeographicLatitude = 38, Brightness = 2.3, EnvironmentDiffuseScale = 0.6,
			EnvironmentSpecularScale = 0.4, Ambient = rgb(84, 78, 98), OutdoorAmbient = rgb(160, 150, 172),
			ColorShift_Top = rgb(255, 226, 190), ColorShift_Bottom = rgb(80, 72, 120), ShadowSoftness = 0.25,
			ExposureCompensation = -0.18 },
		atm = { Density = 0.2, Offset = 0.05, Color = rgb(255, 226, 200), Decay = rgb(150, 120, 160), Glare = 0, Haze = 0.5 },
		bloom = { 0.35, 22, 2.0 },
		kolor = { Saturation = 0.12, Contrast = 0.1, Brightness = 0, TintColor = rgb(255, 246, 238) },
		promienie = { 0.04, 0.6 },
	},
}
local function efektL(klasa: string, nazwa: string): any
	local e = Lighting:FindFirstChild(nazwa)
	if not e then
		e = Instance.new(klasa)
		e.Name = nazwa
		e.Parent = Lighting
	end
	return e
end
local function swiatlo(nazwa: string)
	local z = SWIATLA[nazwa]
	for k, v in z.L do
		(Lighting :: any)[k] = v
	end
	local a = efektL("Atmosphere", "FilmAtmosfera")
	for k, v in z.atm do
		a[k] = v
	end
	local b = efektL("BloomEffect", "FilmBloom")
	b.Intensity, b.Size, b.Threshold = z.bloom[1], z.bloom[2], z.bloom[3]
	local c = efektL("ColorCorrectionEffect", "FilmKolor")
	for k, v in z.kolor do
		c[k] = v
	end
	local s = efektL("SunRaysEffect", "FilmPromienie")
	s.Intensity, s.Spread = z.promienie[1], z.promienie[2]
	U._swiatlo = nazwa
end
U.swiatlo = swiatlo
U.SWIATLA = SWIATLA

-- ===== rekwizyty z klocków (scena klienta) =====
local function blok(rodzic: Instance, nazwa: string, rozmiar: Vector3, cf: CFrame, kolor: string, mat: Enum.Material?,
	ksztalt: Enum.PartType?): Part
	local p = Plany.blok(rodzic, nazwa, rozmiar, cf, kolor, mat, ksztalt)
	p.CanQuery = false
	return p
end

local function model(nazwa: string): Model
	local m = Instance.new("Model")
	m.Name = nazwa
	m.Parent = A.scena()
	return m
end

-- ===== przedmioty z gry (modele przeniesione z miejsca gry narzędziem tools/marketing/modele_z_gry.py) =====
local S = require(F:WaitForChild("StrojeKotaSiatki")) :: any
local Klipy = require(F:WaitForChild("Klipy")) :: any

-- chwyt broni w łapie kota jak w grze (swiat/test_walki2/zrodla/Aktorzy.luau, bronKowalaKota): zaczep łapy
-- KosturAttachment, poprawka pos/rot z danych przedmiotu (swiat/stroje_proba/zrodla/DaneStrojow.luau)
local CHWYTY = {
	kot_rycerz_kamien_na_kijku = { pos = { -0.08, 0.08, 0.03 }, rot = { -80, -90, 105 } },
	kot_rycerz_podworkowy_miecz = { pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	las_legenda_straznik = { pos = { -0.08, 0.08, 0.03 }, rot = { -75, -90, 90 } },
}
local function bron(k: any, id: string): BasePart
	local wzor = RS.FilmRekwizyty:FindFirstChild(id) :: Instance
	local uchwyt = wzor:FindFirstChild("Handle") :: BasePart
	local zaczepBroni = uchwyt:FindFirstChild("RightGripAttachment") :: Attachment
	local cel = (k.model:FindFirstChild("KosturAttachment", true) or k.model:FindFirstChild("RightGripAttachment", true)) :: Attachment
	local ch = CHWYTY[id]
	local p, r = ch.pos, ch.rot
	local korekta = CF(-p[1], p[2], -p[3]) * CFrame.fromOrientation(rad(-r[1]), rad(r[2]), rad(-r[3]))
	local h = uchwyt:Clone()
	h.Name = id
	for _, x in h:GetChildren() do
		if x:IsA("JointInstance") or x:IsA("WeldConstraint") or x:IsA("LuaSourceContainer") then
			x:Destroy()
		end
	end
	for _, d in h:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch, d.Massless = false, false, false, false, true
		end
	end
	h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.Massless = false, false, false, false, true
	local kosc = cel.Parent :: BasePart
	local c0 = cel.CFrame * korekta * zaczepBroni.CFrame:Inverse()
	h.CFrame = kosc.CFrame * c0
	local w = Instance.new("Weld")
	w.Part0, w.Part1, w.C0 = kosc, h, c0
	w.Parent = h
	h.Parent = k.model
	return h
end

-- zestawy zbroi z gry: Backyard Knight (start) i Grove Guardian (Legendary, po ulepszeniu)
local ZESTAWY = {
	podworkowy = { "kot_rycerz_podworkowy_helm", "kot_rycerz_podworkowy_zbroja", "kot_rycerz_podworkowy_rekawice",
		"kot_rycerz_podworkowy_pas", "kot_rycerz_podworkowy_buty" },
	legenda = { "las_legenda_straznik_helm", "las_legenda_straznik_klata", "las_legenda_straznik_rekawice",
		"las_legenda_straznik_pas", "las_legenda_straznik_buty" },
}

-- iskry (ParticleEmitter w niewidocznym punkcie); zwraca emiter, który odpalamy przez :Emit(n)
local function iskry(poz: Vector3, kolor: Color3?, predkosc: number?): ParticleEmitter
	local p = blok(A.scena(), "Iskry", V(0.2, 0.2, 0.2), CF(poz), "FFFFFF")
	p.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Rate = 0
	e.Color = ColorSequence.new(kolor or Color3.fromRGB(255, 190, 80), Color3.fromRGB(255, 90, 20))
	e.LightEmission = 1
	e.Brightness = 3
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.22), NumberSequenceKeypoint.new(1, 0) })
	e.Lifetime = NumberRange.new(0.35, 0.8)
	e.Speed = NumberRange.new(predkosc or 14, (predkosc or 14) * 1.8)
	e.SpreadAngle = Vector2.new(70, 70)
	e.Acceleration = V(0, -30, 0)
	e.Drag = 1.5
	e.Squash = NumberSequence.new(-1.5)
	e.Parent = p
	return e
end

-- błysk trafienia: biała kula + światło, rośnie i gaśnie w `czas` (zegar filmu)
local function blysk(poz: Vector3, rozmiar: number, kolor: string?): (number) -> ()
	local b = blok(A.scena(), "Blysk", V(1, 1, 1), CF(poz), kolor or "FFFFFF", Enum.Material.Neon, Enum.PartType.Ball)
	b.Transparency = 1
	local l = Instance.new("PointLight")
	l.Range = rozmiar * 4
	l.Brightness = 0
	l.Color = Color3.fromHex(kolor or "FFF4D0")
	l.Parent = b
	return function(u: number) -- u = 0..1 przebieg błysku; poza zakresem niewidoczny
		if u <= 0 or u >= 1 then
			b.Transparency = 1
			l.Brightness = 0
			return
		end
		local s = rozmiar * (0.4 + 0.9 * Film.wygladzWyjscie(u))
		b.Size = V(s, s, s)
		b.Transparency = 0.15 + 0.85 * u
		l.Brightness = 2.2 * (1 - u)
	end
end

-- tabliczka nad głową: napis ekranowy (ScreenGui), co klatkę rzutowany z punktu nad częścią postaci i obrócony
-- o −90°, żeby po obróceniu nagrania do pionu stał prosto (SurfaceGui w tym trybie się nie rysuje).
-- `r` = szerokość napisu w studach (jak tabliczka w świecie), więc maleje z odległością.
local tabliczki: { { lab: GuiObject, czesc: BasePart, wys: number, off: Vector3?, r: number, aspekt: number?,
	obrysy: { UIStroke }? } } = {}
local function warstwaNapisow(): ScreenGui
	local gracz = game:GetService("Players").LocalPlayer
	local pg = gracz:WaitForChild("PlayerGui")
	local sg = pg:FindFirstChild("FilmNapisy") :: ScreenGui?
	if not sg then
		local n = Instance.new("ScreenGui")
		n.Name = "FilmNapisy"
		n.IgnoreGuiInset = true
		n.ResetOnSpawn = false
		n.DisplayOrder = 500
		n.Parent = pg
		sg = n
	end
	return sg :: ScreenGui
end

local function tabliczka(czesc: BasePart, tekst: string, kolor: Color3?, wys: number?, rozmiar: number?): TextLabel
	local t = Instance.new("TextLabel")
	t.Name = "Tabliczka"
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.BackgroundTransparency = 1
	t.Rotation = -90
	t.Text = tekst
	t.TextScaled = true
	t.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	t.TextColor3 = kolor or Color3.fromRGB(255, 255, 255)
	t.Visible = false
	local o = Instance.new("UIStroke")
	o.Thickness = 4
	o.Color = Color3.fromRGB(30, 20, 40)
	o.Parent = t
	t.Parent = warstwaNapisow()
	table.insert(tabliczki, { lab = t, czesc = czesc, wys = wys or 2.2, r = rozmiar or 3.2 })
	return t
end

-- Tabliczka potwora jak w grze (swiat/las_potwory/zrodla/KlientPotworow.client.luau, dodajTabliczkeCandy): pigułka
-- nazwy (zwykły niebieska, rzadki żółta, Strażnik fioletowa), pod nią [RARE | BOSS] i biała pigułka „LV N”
-- (czerwona z białym napisem, gdy poziom groźny). Czcionka gry LuckiestGuy, obrys tuszem. Pigułki z grafik gry
-- (CandyKit) tu odtworzone ramkami: kolor, zaokrąglenie, obrys i połysk.
local TUSZ, GRANAT = Color3.fromHex("17121F"), Color3.fromHex("1A2C58")
local KOLOR_PIGULKI = {
	zwykly = Color3.fromHex("3E9BF0"), rare = Color3.fromHex("FFC43A"), boss = Color3.fromHex("9E5CE2"),
	biala = Color3.fromHex("FFFFFF"), czerwona = Color3.fromHex("EE3B4A"),
}
local CZCIONKA = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local function obrysUI(o: GuiObject, baza: number, naTekscie: boolean?): UIStroke
	local s = Instance.new("UIStroke")
	s.Color = TUSZ
	s.Thickness = baza
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.ApplyStrokeMode = if naTekscie then Enum.ApplyStrokeMode.Contextual else Enum.ApplyStrokeMode.Border
	s:SetAttribute("Baza", baza)
	s.Parent = o
	return s
end
local function pigulka(rodzic: Instance, kolor: Color3, srodek: UDim2, rozmiar: UDim2, tekst: string, kolorTekstu: Color3,
	obrysTekstu: boolean): Frame
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position, f.Size = srodek, rozmiar
	f.BackgroundColor3 = kolor
	f.BorderSizePixel = 0
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0.5, 0)
	r.Parent = f
	local gr = Instance.new("UIGradient")
	gr.Rotation = 90
	gr.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, kolor:Lerp(Color3.new(1, 1, 1), 0.28)),
		ColorSequenceKeypoint.new(0.55, kolor), ColorSequenceKeypoint.new(1, kolor:Lerp(Color3.new(0, 0, 0), 0.12)) })
	gr.Parent = f
	obrysUI(f, 3)
	local t = Instance.new("TextLabel")
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position, t.Size = UDim2.fromScale(0.5, 0.53), UDim2.fromScale(0.84, 0.72)
	t.BackgroundTransparency = 1
	t.FontFace = CZCIONKA
	t.TextScaled = true
	t.Text = tekst
	t.TextColor3 = kolorTekstu
	if obrysTekstu then
		obrysUI(t, 2.4, true)
	end
	t.Parent = f
	f.Parent = rodzic
	return f
end
local function dopiszTabliczke(lab: GuiObject, czesc: BasePart, wys: number, r: number, aspekt: number)
	local obrysy = {}
	for _, d in lab:GetDescendants() do
		if d:IsA("UIStroke") then
			table.insert(obrysy, d)
		end
	end
	table.insert(tabliczki, { lab = lab, czesc = czesc, wys = wys, r = r, aspekt = aspekt, obrysy = obrysy })
end
-- zanikanie całej tabliczki (ramki obracane razem z zawartością; CanvasGroup w tym trybie się nie rysuje)
local function przezr(o: GuiObject, a: number)
	for _, d in o:GetDescendants() do
		if d:IsA("Frame") then
			d.BackgroundTransparency = a
		elseif d:IsA("TextLabel") then
			d.TextTransparency = a
		elseif d:IsA("UIStroke") then
			d.Transparency = a
		end
	end
end
-- ranga: nil (zwykły) | "rare" | "boss"; czerwona = poziom groźny (≥ poziom bohatera + 3)
local function plakietka(czesc: BasePart, nazwa: string, poziom: number, ranga: string?, wys: number, szer: number,
	czerwona: boolean?): Frame
	local cg = Instance.new("Frame")
	cg.Name = "Plakietka"
	cg.AnchorPoint = Vector2.new(0.5, 0.5)
	cg.BackgroundTransparency = 1
	cg.Rotation = -90
	cg.Visible = false
	local szerNazwy = clamp(0.2 + 0.058 * #nazwa, 0.45, 0.98)
	pigulka(cg, KOLOR_PIGULKI[ranga or "zwykly"], UDim2.fromScale(0.5, 0.29), UDim2.fromScale(szerNazwy, 0.5), nazwa,
		Color3.new(1, 1, 1), true)
	local lv = "LV " .. tostring(poziom)
	local kolLv = if czerwona then KOLOR_PIGULKI.czerwona else KOLOR_PIGULKI.biala
	local napisLv = if czerwona then Color3.new(1, 1, 1) else GRANAT
	if ranga then
		pigulka(cg, if ranga == "boss" then KOLOR_PIGULKI.boss else KOLOR_PIGULKI.rare, UDim2.fromScale(0.33, 0.79),
			UDim2.fromScale(0.3, 0.38), if ranga == "boss" then "BOSS" else "RARE", Color3.new(1, 1, 1), true)
		pigulka(cg, kolLv, UDim2.fromScale(0.66, 0.79), UDim2.fromScale(0.28, 0.38), lv, napisLv, czerwona == true)
	else
		pigulka(cg, kolLv, UDim2.fromScale(0.5, 0.79), UDim2.fromScale(0.3, 0.38), lv, napisLv, czerwona == true)
	end
	cg.Parent = warstwaNapisow()
	dopiszTabliczke(cg, czesc, wys, szer, 0.62)
	return cg
end
-- poziom bohatera nad kotem: sama biała pigułka „LV N”
local function lvKota(czesc: BasePart, poziom: number, wys: number?): Frame
	local cg = Instance.new("Frame")
	cg.Name = "PoziomKota"
	cg.AnchorPoint = Vector2.new(0.5, 0.5)
	cg.BackgroundTransparency = 1
	cg.Rotation = -90
	cg.Visible = false
	pigulka(cg, KOLOR_PIGULKI.biala, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.94, 0.86), "LV " .. tostring(poziom), GRANAT, false)
	cg.Parent = warstwaNapisow()
	dopiszTabliczke(cg, czesc, wys or 1.9, 1.25, 0.38)
	return cg
end
-- niewidoczna kotwica w świecie (miejsce trafienia) dla liczb obrażeń
local function punkt(poz: Vector3): BasePart
	local p = Instance.new("Part")
	p.Name = "Punkt"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(0.1, 0.1, 0.1)
	p.CFrame = CFrame.new(poz)
	p.Parent = A.scena()
	return p
end
-- liczba obrażeń jak w walce gry (InterfejsWalki2: zadane białe, krytyk żółty #FFE14A i większy); wylatuje w górę
-- i gaśnie; zwraca funkcję czasu ujęcia
local function liczba(czesc: BasePart, tekst: string, t0: number, krytyk: boolean?, wys: number?): (number) -> ()
	local t = Instance.new("TextLabel")
	t.Name = "Liczba"
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.BackgroundTransparency = 1
	t.Rotation = -90
	t.FontFace = CZCIONKA
	t.TextScaled = true
	t.Text = tekst
	t.TextColor3 = if krytyk then Color3.fromHex("FFE14A") else Color3.new(1, 1, 1)
	t.Visible = false
	local st = obrysUI(t, 3, true)
	t.Parent = warstwaNapisow()
	local w0 = wys or 1.5
	local r0 = if krytyk then 2.6 else 1.7
	dopiszTabliczke(t, czesc, w0, r0, 0.42)
	local tb = tabliczki[#tabliczki]
	t.TextTransparency = 1
	local zycie = if krytyk then 1.25 else 0.95
	return function(tt: number)
		local u = (tt - t0) / zycie
		if u < 0 or u > 1 then
			t.TextTransparency = 1
			st.Transparency = 1
			return
		end
		local wej = Film.wygladzWyjscie(clamp(u / 0.18, 0, 1))
		tb.wys = w0 + 1.1 * Film.wygladzWyjscie(u)
		tb.r = r0 * (0.5 + 0.7 * wej - 0.15 * clamp((u - 0.2) / 0.8, 0, 1))
		local zgas = clamp((u - 0.65) / 0.35, 0, 1)
		t.TextTransparency = zgas
		st.Transparency = zgas
	end
end

local function ustawTabliczki()
	local kam = workspace.CurrentCamera
	local vp = kam.ViewportSize
	local tg = math.tan(math.rad(kam.FieldOfView) / 2)
	for _, tb in tabliczki do
		local poz = tb.czesc.Position + V(0, tb.wys, 0) + (tb.off or Vector3.zero)
		local ekr, przed = kam:WorldToViewportPoint(poz)
		local glab = (poz - kam.CFrame.Position):Dot(kam.CFrame.LookVector)
		if not przed or glab < 0.3 then
			tb.lab.Visible = false
		else
			local px = tb.r * vp.Y / (2 * glab * tg)
			tb.lab.Visible = true
			tb.lab.Position = UDim2.fromOffset(ekr.X, ekr.Y)
			tb.lab.Size = UDim2.fromOffset(px, px * (tb.aspekt or 0.38))
			if tb.obrysy then
				for _, s in tb.obrysy do
					s.Thickness = math.max(1, (s:GetAttribute("Baza") :: number) * px / 150)
				end
			else
				local stroke = tb.lab:FindFirstChildOfClass("UIStroke")
				if stroke then
					stroke.Thickness = math.clamp(px / 40, 1.5, 6)
				end
			end
		end
	end
end

-- ===== podłoże i przenikanie brył (wersja 2, po uwadze o kolizjach) =====
-- prawdziwy wierzch podłoża pod punktem (bruk placu, niższe płyty przy bramie, droga, ścieżka): promień w dół
-- tuż znad ziemi, z pominięciem planu filmu i aktorów; gdy nic nie trafi, zostaje podana wysokość
local parGruntu = RaycastParams.new()
parGruntu.FilterType = Enum.RaycastFilterType.Exclude
local parProgu = RaycastParams.new()
parProgu.FilterType = Enum.RaycastFilterType.Include
local progBramy: BasePart? = nil
local function grunt(poz: Vector3): Vector3
	local film = workspace:FindFirstChild("FilmZapowiedz") :: Instance
	parGruntu.FilterDescendantsInstances = { film }
	local r = workspace:Raycast(V(poz.X, poz.Y + 1.5, poz.Z), V(0, -5, 0), parGruntu)
	local y = if r then r.Position.Y else poz.Y
	-- próg bramy należy do planu filmu (pomijanego wyżej razem z aktorami), a kot po nim chodzi i biegnie
	if not (progBramy and progBramy.Parent) then
		progBramy = film:FindFirstChild("Prog", true) :: BasePart?
	end
	if progBramy then
		parProgu.FilterDescendantsInstances = { progBramy }
		local rp = workspace:Raycast(V(poz.X, poz.Y + 1.5, poz.Z), V(0, -5, 0), parProgu)
		if rp then
			y = math.max(y, rp.Position.Y)
		end
	end
	return V(poz.X, y, poz.Z)
end
-- podłoże pod stopami stojącego przodem wzdłuż X (stopy po bokach osi; sam środek trafia czasem w wyższą spoinę)
local function gruntStop(poz: Vector3): Vector3
	return V(poz.X, math.max(grunt(poz + V(0, 0, 0.42)).Y, grunt(poz - V(0, 0, 0.42)).Y), poz.Z)
end
-- podłoże pod idącym wzdłuż X: wierzch bruku pod stopami z łagodnym podejściem przed wyższą płytą
local function gruntRuchu(x: number, z: number, y0: number): number
	local naj = -math.huge
	for _, d in { -0.9, -0.5, -0.25, 0, 0.25, 0.5, 0.9 } do
		for _, b in { -0.55, 0, 0.55 } do
			naj = math.max(naj, grunt(V(x + d, y0, z + b)).Y - 0.3 * math.max(0, abs(d) - 0.5))
		end
	end
	return naj
end
-- najniższy punkt bryły o środku `cf` i połowach wymiarów `r`
local function dolBryly(cf: CFrame, r: Vector3): number
	return cf.Position.Y - (abs(cf.RightVector.Y) * r.X + abs(cf.UpVector.Y) * r.Y + abs(cf.LookVector.Y) * r.Z)
end
-- kładzie bryłę na podłożu `y`: to samo `cf`, przesunięte w pionie tak, żeby najniższy punkt był tuż nad `y`
local function polozNa(cf: CFrame, r: Vector3, y: number): CFrame
	return cf + V(0, y + 0.02 - dolBryly(cf, r), 0)
end
-- najwyższy punkt podłoża pod leżącą bryłą (środek i rogi) — płyty bruku przy bramie mają różną wysokość
local function gruntPodBryla(cf: CFrame, rozmiar: Vector3, y0: number): number
	local naj = grunt(V(cf.Position.X, y0, cf.Position.Z)).Y
	for _, sx in { -0.5, 0.5 } do
		for _, sy in { -0.5, 0.5 } do
			for _, sz in { -0.5, 0.5 } do
				local p = cf * V(sx * rozmiar.X, sy * rozmiar.Y, sz * rozmiar.Z)
				naj = math.max(naj, grunt(V(p.X, y0, p.Z)).Y)
			end
		end
	end
	return naj
end

-- grupa brył przyspawanych do kości (nazwy od prefiksów): spawy z położeniem wyjściowym — korona, kapelusz, berło,
-- kostur, młot. Przesuwana zawsze cała naraz w układzie kości (osobno obracane części rozjeżdżały się)
local function grupa(m: Model, prefiksy: { string }): any
	local function pasuje(p: Instance?): boolean
		if p then
			for _, pre in prefiksy do
				if string.sub(p.Name, 1, #pre) == pre then
					return true
				end
			end
		end
		return false
	end
	local lista = {}
	for _, d in m:GetDescendants() do
		if d:IsA("JointInstance") and not d:IsA("Motor6D") then
			if pasuje(d.Part1) and not pasuje(d.Part0) then
				table.insert(lista, { w = d, c0 = d.C0, c1 = d.C1, bryla = d.Part1, odwr = false })
			elseif pasuje(d.Part0) and not pasuje(d.Part1) then
				table.insert(lista, { w = d, c0 = d.C0, c1 = d.C1, bryla = d.Part0, odwr = true })
			end
		end
	end
	return lista
end
local function przesunGrupe(lista: any, cf: CFrame)
	for _, s in lista do
		if s.odwr then
			s.w.C1 = cf * s.c1
		else
			s.w.C0 = cf * s.c0
		end
	end
end
-- najniższy punkt grupy, gdy jej kość stoi w `cfKosci`, a grupa jest przesunięta o `cf`
local function dolGrupy(lista: any, cfKosci: CFrame, cf: CFrame): number
	local dol = math.huge
	for _, s in lista do
		local b = s.bryla :: BasePart
		if b.Transparency < 1 then
			local rel = if s.odwr then s.c1 * s.c0:Inverse() else s.c0 * s.c1:Inverse()
			dol = math.min(dol, dolBryly(cfKosci * cf * rel, b.Size / 2))
		end
	end
	return dol
end
-- opiera grupę trzymaną w łapie o podłoże `y`: zsuwa ją wzdłuż tej osi kości, która stoi najbardziej pionowo
-- (kostur staje okuciem na bruku, młot i szczypce dotykają ziemi zamiast w nią wchodzić)
local function oprzyjGrupe(lista: any, cfKosci: CFrame, y: number)
	local osie = { cfKosci.XVector, cfKosci.YVector, cfKosci.ZVector }
	local naj = 1
	for i = 2, 3 do
		if abs(osie[i].Y) > abs(osie[naj].Y) then
			naj = i
		end
	end
	local s = (y - dolGrupy(lista, cfKosci, CF())) / osie[naj].Y
	przesunGrupe(lista, CF(if naj == 1 then V(s, 0, 0) elseif naj == 2 then V(0, s, 0) else V(0, 0, s)))
end

-- bryły sztywno związane z podanymi kośćmi: sama kość i (gdy `dodatki`) wszystko, co do niej przyspawane — buty,
-- nagolenniki, rękawice. Zwraca listę { kosc, rel, r }; wołać w pozie spoczynkowej
local function brylyKosci(k: any, kosci: { string }, dodatki: boolean): any
	local stawy: { [Instance]: boolean } = {}
	local jestKoscia: { [Instance]: boolean } = { [k.korzen] = true }
	for _, s in k.stawy do
		stawy[s] = true
		if s.Part0 then
			jestKoscia[s.Part0] = true
		end
		if s.Part1 then
			jestKoscia[s.Part1] = true
		end
	end
	local sasiedzi: { [Instance]: { BasePart } } = {}
	local function lacz(a: BasePart?, b: BasePart?)
		if a and b then
			sasiedzi[a] = sasiedzi[a] or {}
			sasiedzi[b] = sasiedzi[b] or {}
			table.insert(sasiedzi[a], b)
			table.insert(sasiedzi[b], a)
		end
	end
	for _, d in k.model:GetDescendants() do
		if (d:IsA("JointInstance") and not stawy[d]) or d:IsA("WeldConstraint") then
			lacz((d :: any).Part0, (d :: any).Part1)
		end
	end
	local wynik = {}
	for _, nazwa in kosci do
		local staw = k.stawy[nazwa] :: Motor6D?
		if staw and staw.Part1 then
			local kosc = staw.Part1 :: BasePart
			local widziane: { [Instance]: boolean } = { [kosc] = true }
			local stos = { kosc }
			while #stos > 0 do
				local x = table.remove(stos) :: BasePart
				if x.Transparency < 1 then
					table.insert(wynik, { kosc = kosc, rel = kosc.CFrame:ToObjectSpace(x.CFrame), r = x.Size / 2 })
				end
				if dodatki then
					for _, y in sasiedzi[x] or {} do
						if not widziane[y] and not jestKoscia[y] then
							widziane[y] = true
							table.insert(stos, y)
						end
					end
				end
			end
		end
	end
	return wynik
end
-- najniższy punkt brył z `brylyKosci` w bieżącej pozie; łańcuch stawów liczony od korzenia stojącego w `cfKorzenia`
-- (Motor6D.Transform przesuwa bryły dopiero w kroku fizyki, więc nie da się tego odczytać z samych brył)
local function dolKosci(k: any, bryly: any, cfKorzenia: CFrame): number
	local pam: { [Instance]: CFrame } = {}
	local function cfKosci(part: BasePart): CFrame
		if part == k.korzen then
			return cfKorzenia
		end
		local znane = pam[part]
		if znane then
			return znane
		end
		local j = k.stawy[part.Name] :: Motor6D
		local c = cfKosci(j.Part0 :: BasePart) * j.C0 * j.Transform * j.C1:Inverse()
		pam[part] = c
		return c
	end
	local dol = math.huge
	for _, b in bryly do
		dol = math.min(dol, dolBryly(cfKosci(b.kosc) * b.rel, b.r))
	end
	return dol
end
-- podparcie: żadna poza nie wciska nóg ani tułowia kota w podłoże — gdy najniższa bryła schodzi poniżej `k.grunt`,
-- korzeń idzie w górę o brakującą wysokość (w dół nigdy: skoki i podbicia biegu zostają)
local function podeprzyj(k: any)
	local cf = k.zadany :: CFrame?
	if not cf or not k.podpora then
		return
	end
	local brak = k.grunt - dolKosci(k, k.bryly, cf)
	k.korzen.CFrame = if brak > 0 then cf + V(0, brak, 0) else cf
	-- ogon: gdy przy przysiadzie albo siadzie schodzi pod podłoże, unosi się u nasady, aż przestanie
	local o = k.ogon
	if o and dolKosci(k, o.bryly, k.korzen.CFrame) < k.grunt + 0.01 then
		-- unoszona nasada, a końcówka odgina się z powrotem ku pionowi (ogon nie kładzie się na plecy); gdy nasada
		-- leży tuż przy bruku i nic nie wystarcza, zostaje kąt, przy którym ogon jest najwyżej
		local s, sk = k.stawy.Tail :: Motor6D, k.stawy.TailTip :: Motor6D?
		local t0, tk0 = s.Transform, if sk then sk.Transform else CF()
		local najI, najD = 0, -math.huge
		local function kat(i: number): number
			s.Transform = ANG(rad(8 * i * o.znak), 0, 0) * t0
			if sk then
				sk.Transform = ANG(rad(-7 * i * o.znak), 0, 0) * tk0
			end
			return dolKosci(k, o.bryly, k.korzen.CFrame)
		end
		for i = 1, 12 do
			local d = kat(i)
			if d > najD then
				najI, najD = i, d
			end
			if d >= k.grunt + 0.01 then
				break
			end
		end
		kat(najI)
	end
end
-- ugięcie kolan o kąt `a` (stopy zostają płasko) — przysiad pod ciężarem, kulenie się
local function ugiecie(a: number): any
	return { LeftUpperLeg = { a, 0, 0 }, RightUpperLeg = { a, 0, 0 }, LeftLowerLeg = { -2 * a, 0, 0 },
		RightLowerLeg = { -2 * a, 0, 0 }, LeftFoot = { a, 0, 0 }, RightFoot = { a, 0, 0 } }
end

-- ===== kot =====
-- kot w zestawie zbroi z gry (moduł zakładania gry StrojeKotaSiatki); k.gora = szczyt głowy z hełmem nad środkiem głowy.
-- Stoi podeszwami butów na `poz` (przelicz po założeniu zbroi), a ustaw / przesun / poza pilnują podparcia nóg
local NOGI_KOTA = { "LeftFoot", "RightFoot", "LeftLowerLeg", "RightLowerLeg", "LeftUpperLeg", "RightUpperLeg" }
local function kot(poz: Vector3, patrz: Vector3, zestaw: string?): any
	local k = A.nowy("Kot")
	k:ustaw(poz, patrz)
	local glowa = k:czesc("Head") :: BasePart
	k.gora = glowa.Size.Y / 2
	if zestaw ~= "brak" then
		for _, id in ZESTAWY[zestaw or "podworkowy"] do
			for _, p in S.zaloz(k.model, id, k.model:GetScale()) do
				p.CanQuery = false
				if string.find(id, "helm", 1, true) then
					k.gora = math.max(k.gora, p.Position.Y + p.Size.Y / 2 - glowa.Position.Y)
				end
			end
		end
	end
	k:przelicz()
	k.bryly = brylyKosci(k, NOGI_KOTA, true)
	for _, b in brylyKosci(k, { "LowerTorso" }, true) do -- z nasadą ogona i pasem
		table.insert(k.bryly, b)
	end
	for _, b in brylyKosci(k, { "UpperTorso" }, false) do
		table.insert(k.bryly, b)
	end
	local ogon = brylyKosci(k, { "Tail", "TailTip" }, true)
	if k.stawy.Tail and #ogon > 0 then
		-- w którą stronę obrót nasady unosi ogon
		local s = k.stawy.Tail :: Motor6D
		s.Transform = ANG(rad(25), 0, 0)
		local wGore = dolKosci(k, ogon, k.korzen.CFrame)
		s.Transform = ANG(rad(-25), 0, 0)
		local wDol = dolKosci(k, ogon, k.korzen.CFrame)
		s.Transform = CF()
		k.ogon = { bryly = ogon, znak = if wGore >= wDol then 1 else -1 }
	end
	k.podpora = true
	local ustaw0, przesun0, poza0 = k.ustaw, k.przesun, k.poza
	k.ustaw = function(self: any, p: Vector3, cel: Vector3?, dy: number?)
		ustaw0(self, p, cel, dy)
		self.grunt = p.Y
		self.zadany = self.korzen.CFrame
		podeprzyj(self)
	end
	k.przesun = function(self: any, cf: CFrame)
		przesun0(self, cf)
		self.zadany = self.korzen.CFrame
		podeprzyj(self)
	end
	k.poza = function(self: any, p: any, zostaw: boolean?)
		poza0(self, p, zostaw)
		podeprzyj(self)
	end
	k:ustaw(poz, patrz)
	return k
end

-- położenie części aktora policzone z bieżącej pozy (Motor6D.Transform zmienia bryły dopiero w kroku fizyki,
-- więc do przypięć w tej samej klatce liczymy łańcuch stawów sami)
local function fk(k: any, nazwa: string): CFrame
	local function cf(part: BasePart): CFrame
		if part == k.korzen then
			return k.korzen.CFrame
		end
		local j = k.stawy[part.Name] :: Motor6D
		return cf(j.Part0 :: BasePart) * j.C0 * j.Transform * j.C1:Inverse()
	end
	return cf(k:czesc(nazwa))
end

-- oczy kota: mruganie (zamk 0..1) i rozszerzenie (skala > 1 = strach albo zachwyt)
local function oczyKota(k: any): (number, number?) -> ()
	local lista = {}
	for _, d in k.model:GetDescendants() do
		if d:IsA("BasePart") and (string.sub(d.Name, 1, 9) == "Oko obrys" or string.sub(d.Name, 1, 5) == "Blysk") then
			table.insert(lista, { d, d.Size })
		end
	end
	return function(zamk: number, skala: number?)
		local sk = skala or 1
		for _, o in lista do
			local s = o[2]
			o[1].Size = V(s.X, s.Y * sk * (1 - 0.88 * clamp(zamk, 0, 1)), s.Z * sk)
		end
	end
end
-- przebieg mrugnięć w podanych chwilach (każde 0,14 s)
local function mruganie(t: number, chwile: { number }): number
	local z = 0
	for _, c in chwile do
		z = math.max(z, imp(t, c, 0.14))
	end
	return z
end

-- oddech, ogon i uszy (warstwa na wierzch każdej pozy kota); uszy drgają co jakiś czas, każde w innej chwili
local function zycieKota(t: number, ogon: number?): any
	local o = ogon or 1
	local uL = imp((t + 0.35) % 1.9, 0.2, 0.16)
	local uP = imp((t + 1.1) % 2.3, 0.3, 0.16)
	return {
		UpperTorso = { sin(t * 2.4) * 1.5, 0, 0 },
		Head = { sin(t * 2.4 - 0.7) * 0.9, 0, 0 },
		Tail = { 6 * o, sin(t * 2.6) * 22 * o, sin(t * 1.3) * 6 * o },
		TailTip = { 0, sin(t * 2.6 - 0.9) * 30 * o, 0 },
		LeftEar = { 0, 0, -14 * uL },
		RightEar = { 0, 0, 14 * uP },
	}
end

-- cykl biegu kota; f = faza (cykle), sila 0..1
local function biegKota(f: number, sila: number?): any
	local s = sila or 1
	local w = f * math.pi * 2
	return {
		LowerTorso = { 0, sin(w) * 8 * s, 0, abs(sin(w)) * 0.28 * s },
		UpperTorso = { -16 * s, -sin(w) * 10 * s, 0 },
		Head = { 12 * s, sin(w) * 6 * s, 0 },
		LeftUpperLeg = { sin(w) * 52 * s, 0, 0 },
		RightUpperLeg = { -sin(w) * 52 * s, 0, 0 },
		LeftLowerLeg = { (-38 - 32 * sin(w + 1.2)) * s, 0, 0 },
		RightLowerLeg = { (-38 + 32 * sin(w + 1.2)) * s, 0, 0 },
		LeftUpperArm = { -sin(w) * 48 * s, 0, -8 * s },
		RightUpperArm = { sin(w) * 48 * s, 0, 8 * s },
		LeftLowerArm = { 42 * s, 0, 0 },
		RightLowerArm = { 42 * s, 0, 0 },
		Tail = { 28 * s, sin(w) * 15 * s, 0 },
		LeftEar = { -14 * s, 0, 0 },
		RightEar = { -14 * s, 0, 0 },
	}
end

-- cykl marszu kota (pewny krok): f = faza (cykle), sila 0..1
local function chodKota(f: number, sila: number?): any
	local s = sila or 1
	local w = f * math.pi * 2
	return {
		LowerTorso = { 0, sin(w) * 5 * s, 0, abs(sin(w)) * 0.1 * s },
		UpperTorso = { -5 * s, -sin(w) * 7 * s, sin(w) * 2 * s },
		Head = { 6 * s, sin(w) * 3 * s, 0 },
		LeftUpperLeg = { sin(w) * 30 * s, 0, 0 },
		RightUpperLeg = { -sin(w) * 30 * s, 0, 0 },
		LeftLowerLeg = { (-14 - 16 * sin(w + 1.1)) * s, 0, 0 },
		RightLowerLeg = { (-14 + 16 * sin(w + 1.1)) * s, 0, 0 },
		LeftUpperArm = { -sin(w) * 26 * s, 0, -8 * s },
		RightUpperArm = { sin(w) * 26 * s, 0, 8 * s },
		LeftLowerArm = { 18 * s, 0, 0 },
		RightLowerArm = { 18 * s, 0, 0 },
	}
end

-- ===== NPC =====
-- śpiący: chowa oczy i blaski, w ich miejscu ciemna kreska (zamknięta powieka) przyspawana do głowy
local function zamknijOczy(a: any)
	local glowa = a:czesc("Head")
	for _, d in a.model:GetDescendants() do
		if d:IsA("BasePart") and (string.sub(d.Name, 1, 3) == "Oko" or string.sub(d.Name, 1, 5) == "Blysk"
			or string.sub(d.Name, 1, 7) == "Zrenica" or string.sub(d.Name, 1, 4) == "Teczowka") then
			d.Transparency = 1
			if d.Name == "Oko L" or d.Name == "Oko P" then
				local k = Instance.new("Part")
				k.Name = "Powieka"
				k.Anchored = false
				k.Massless = true
				k.CanCollide = false
				k.CanQuery = false
				k.CanTouch = false
				k.Color = Color3.fromHex("2B1B14")
				k.Material = Enum.Material.SmoothPlastic
				k.Size = V(d.Size.X * 1.15, math.min(d.Size.Y, 0.09), d.Size.Z + 0.02)
				k.CFrame = d.CFrame * CF(0, -d.Size.Y * 0.12, 0)
				local w = Instance.new("WeldConstraint")
				w.Part0 = glowa
				w.Part1 = k
				w.Parent = k
				k.Parent = a.model
			end
		end
	end
end

-- trzy litery „Z” unoszą się znad głowy po kolei; zwraca funkcję klatki (t)
local function zetki(glowa: BasePart, wys: number, bok: Vector3, rozmiar: number?)
	local r = rozmiar or 1.0
	local litery = {}
	for i = 1, 3 do
		local t = tabliczka(glowa, "Z", Color3.fromRGB(235, 240, 255), wys, r)
		t.TextTransparency = 1
		litery[i] = { t = t, tb = tabliczki[#tabliczki] }
	end
	return function(czas: number)
		for i, l in litery do
			local u = ((czas / 1.4) + (i - 1) / 3) % 1
			l.tb.wys = wys + u * 2.2 * r
			l.tb.off = bok * (0.3 + u * 1.2) * r + V(0, 0, 0)
			l.tb.r = r * (0.55 + 0.6 * u)
			l.t.TextTransparency = if u < 0.15 then 1 - u / 0.15 elseif u > 0.75 then (u - 0.75) / 0.25 else 0
		end
	end
end

-- wysokość stawu (staw = motor z Part1 `czesc`) nad ziemią, w pozie spoczynkowej, po ustawieniu aktora
local function stawY(a: any, czesc: string): number
	local s = a.stawy[czesc] :: Motor6D
	local cfStawu = s.Part0.CFrame * s.C0
	return cfStawu.Position.Y - (a.korzen.Position.Y - a.wys)
end

-- sadza NPC: biodra na wysokości kolan (+ `wyzej`), `poz` = punkt pod biodrami; zwraca długość uda
local function posadz(a: any, poz: Vector3, patrz: Vector3, wyzej: number?)
	a:ustaw(poz, patrz)
	local biodro = stawY(a, "LeftUpperLeg")
	local kolano = stawY(a, "LeftLowerLeg")
	a:ustaw(poz, patrz, kolano - biodro + (wyzej or 0))
	return biodro - kolano
end

local function chrapanie(t: number, okres: number): number -- 0..1, wdech powoli, wydech szybciej
	local u = (t / okres) % 1
	return if u < 0.65 then g(u / 0.65) else 1 - g((u - 0.65) / 0.35)
end

-- Pozy trzech śpiących są policzone bryła po bryle tak, żeby nic nie wchodziło w meble ani w ziemię.
-- Król śpi na tronie: siedzisko jest dla niego za głębokie, więc siedzi na poduszce z nogami wyciągniętymi przed siebie
-- (zgięte w kolanach wchodziły w blok siedziska), plecy i głowa przy oparciu, pięści na poręczach, berło stoi stopką
-- na poręczy, korona zsunięta na oczy; peleryna schowana (nie mieści się między plecami a oparciem)
local function krolNaTronie(): (any, (number) -> ())
	local cfT = CFrame.lookAt(P.tron, P.tron + V(-1, 0, 0.55))
	local k = A.nowy("Krol")
	posadz(k, cfT.Position, (cfT * CF(0, 0, -5)).Position, 0.34)
	przesunGrupe(grupa(k.model, { "Korona" }), CF(0, 0.76, -0.74) * ANG(rad(-35), 0, 0) * CF(0, -0.70, 0.25))
	przesunGrupe(grupa(k.model, { "Berlo" }), CF(0, 0, -0.28))
	for _, d in k.model:GetDescendants() do
		if d:IsA("BasePart") and (string.sub(d.Name, 1, 8) == "Peleryna" or string.sub(d.Name, 1, 15) == "Plamka peleryny") then
			d.Transparency = 1
		end
	end
	zamknijOczy(k)
	local z = zetki(k:czesc("Head"), 0.4, (cfT * CF(-1, 0, 0)).Position - cfT.Position, 0.9)
	return k, function(t: number)
		z(t)
		local c = chrapanie(t, 1.6)
		k:poza({
			LeftUpperLeg = { 90, 0, -4 },
			RightUpperLeg = { 90, 0, 4 },
			UpperTorso = { 4 - c * 2, 0, 0 },
			Head = { 1 + c * 2, 8, 14 },
			LeftUpperArm = { 10, 0, -3 },
			RightUpperArm = { 10, 0, 3 },
			LeftLowerArm = { 62.5 + c * 2.2, 0, 0 },
			RightLowerArm = { 62.5 + c * 2.2, 0, 0 },
		})
	end
end

-- Kowal śpi na stojąco, zgięty w pasie, z policzkiem na blacie kowadła (twarzą w bok); ręce z młotem i szczypcami
-- zwisają, narzędzia dotykają bruku
local function kowalPrzyKowadle(): (any, (number, number?) -> ())
	local kp = P.kowadlo
	local k = A.nowy("Kowal")
	k:ustaw(kp + V(2.95, 0, 0), kp)
	local mlot = grupa(k.model, { "Trzonek", "Obuch" })
	local szczypce = grupa(k.model, { "Szczypce", "Zar" })
	zamknijOczy(k)
	local z = zetki(k:czesc("Head"), 1.0, V(0.3, 0, 1), 0.9)
	return k, function(t: number, podskok: number?)
		z(t + 0.5)
		local c = chrapanie(t, 1.25)
		local a = 41.9 - c * 2
		k:poza({
			UpperTorso = { -a, 0, 0 },
			Head = { -(90 - a), 90, 0, (podskok or 0) * 0.35 },
			LeftUpperArm = { a, 0, 0 },
			RightUpperArm = { a, 0, 0 },
			LeftLowerArm = { 28, 0, 0 },
			RightLowerArm = { 16, 0, 0 },
		})
		oprzyjGrupe(mlot, fk(k, "RightHand"), kp.Y)
		oprzyjGrupe(szczypce, fk(k, "LeftHand"), kp.Y)
	end
end

-- Mag śpi na stojąco, pochylony nad niskim pulpitem, z twarzą w księdze (nos na stronach); kapelusz zsunięty na tył
-- głowy unosi się z oddechem jak wieko, kostur stoi okuciem na bruku obok pulpitu
local function magNadKsiega(): (any, (number) -> ())
	local pp = P.pulpit
	local kier = (CFrame.lookAt(pp, pp + V(1, 0, -0.35))).LookVector
	local m = A.nowy("Mag")
	m:ustaw(pp + kier * 2.55, pp)
	local kapelusz = grupa(m.model, { "Kapelusz", "Gwiazdka" })
	local kostur = grupa(m.model, { "Kostur", "Krysztal" })
	zamknijOczy(m)
	local z = zetki(m:czesc("Head"), 1.3, V(0.2, 0, -1), 1.0)
	local zawias = CF(0, 0.76, -1.25) -- przednia dolna krawędź ronda w układzie głowy
	return m, function(t: number)
		z(t + 0.9)
		local c = chrapanie(t, 1.5)
		local a = 45 - c * 2
		przesunGrupe(kapelusz, CF(0, 0, 0.3) * zawias * ANG(rad(-c * 10), 0, 0) * zawias:Inverse())
		m:poza({
			UpperTorso = { -a, 0, 0 },
			Head = { -(72 - a), 0, 0 },
			LeftUpperArm = { a, 0, -18 },
			RightUpperArm = { 100 - c * 2, 0, 16 },
			RightLowerArm = { 35, 0, 0 },
		})
		oprzyjGrupe(kostur, fk(m, "RightHand"), pp.Y)
	end
end

-- ===== brama A (plany): wrota, łańcuchy, kłódka =====
local function bramaA()
	return plany().A.Brama
end

-- stan zamknięty bramy czytany raz (pierwsze wywołanie w sesji Play — brama stoi wtedy tak, jak zbudowały ją plany):
-- zawiasy skrzydeł ze znakiem obrotu „ku Lasowi”, kłódka, każde ogniwo łańcucha osobno
local function zapamietaj(brama: Folder): any
	local s: any = { ogniwa = {}, znak = {} }
	for _, n in { "SkrzydloL", "SkrzydloP" } do
		s[n] = ((brama :: any)[n] :: Model):GetPivot()
	end
	local k = brama:FindFirstChild("Klodka") :: BasePart
	s.Klodka = k.CFrame
	local srodek = (s.SkrzydloL.Position + s.SkrzydloP.Position) / 2
	local wglab = srodek - k.Position -- od widza ku wrotom (kłódka wisi po stronie widza)
	s.wglab = V(wglab.X, 0, wglab.Z).Unit
	s.srodek = srodek
	for _, n in { "SkrzydloL", "SkrzydloP" } do
		local m = (brama :: any)[n] :: Model
		local zaw = s[n] :: CFrame
		local lok = zaw:ToObjectSpace((m:FindFirstChild("Wrota") :: BasePart).CFrame)
		local function test(kat: number): number
			return ((zaw * ANG(0, kat, 0) * lok).Position - srodek):Dot(s.wglab)
		end
		s.znak[n] = if test(0.5) > test(-0.5) then 1 else -1
	end
	for _, n in { "LancuchA", "LancuchB" } do
		for _, o in ((brama :: any)[n] :: Model):GetChildren() do
			if o:IsA("BasePart") then
				table.insert(s.ogniwa, { o, o.CFrame })
			end
		end
	end
	-- krzyż łańcuchów: szczyt kabłąka kłódki; dziurka i miejsce zawieszenia
	local dzA = k:FindFirstChild("Dziurka") :: Attachment?
	s.dziurka = (s.Klodka * CF(if dzA then dzA.Position else V(0, -0.38, -0.62))).Position
	s.zawieszenie = (s.Klodka * CF(0, k.Size.Y / 2 - 0.2, 0)).Position
	return s
end

local stanBram: { [Instance]: any } = {}
local function stan(brama: Folder): any
	local s = stanBram[brama]
	if not s then
		s = zapamietaj(brama)
		stanBram[brama] = s
	end
	return s
end

local function przywroc(brama: Folder): any
	local s = stan(brama)
	for _, n in { "SkrzydloL", "SkrzydloP" } do
		((brama :: any)[n] :: Model):PivotTo(s[n])
	end
	for _, og in s.ogniwa do
		og[1].CFrame = og[2]
		og[1].Transparency = 0
	end
	local k = brama:FindFirstChild("Klodka") :: BasePart
	k.CFrame = s.Klodka
	k.Transparency = 0
	return s
end

-- otwarcie: uL, uP = 0..1 dla każdego skrzydła (do środka, ku Lasowi, 86°); `dodatek` = drgnięcie w stopniach
local KAT_WROT = 86
local function otworz(brama: Folder, uL: number, uP: number?, dodatek: number?)
	local s = stan(brama)
	local u = { SkrzydloL = uL, SkrzydloP = uP or uL }
	for n, x in u do
		local m = (brama :: any)[n] :: Model
		m:PivotTo(s[n] * ANG(0, s.znak[n] * rad(KAT_WROT * x + (dodatek or 0)), 0))
	end
end

-- czy nad brukiem w tym miejscu nic nie stoi (kamienie i wieże bramy gry, donice) — ogniwo nie może w tym leżeć
local function wolneMiejsce(c: Vector3, bok: number): boolean
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = { workspace:FindFirstChild("FilmZapowiedz") :: Instance }
	for _, b in workspace:GetPartBoundsInBox(CF(c.X, c.Y + 0.8, c.Z), V(bok, 0.9, bok), op) do
		if b.Transparency < 0.95 then
			return false
		end
	end
	return true
end

-- miejsca spoczynku ogniw po opadnięciu łańcuchów, liczone raz na położenie leżącej kłódki `klL`: poza pasem, którym
-- kot spada i wchodzi w bramę, poza kamieniami bramy, na prawdziwym bruku (płyty przy bramie są nierówne); ogniwa
-- trafiające w kłódkę kładą się na niej (chwilę później, gdy już leży)
local function celeOgniw(brama: Folder, s: any, klL: CFrame?): any
	if s.cele and s.celeDla == klL then
		return s.cele
	end
	local rng = Random.new(11)
	local krzyz = s.zawieszenie
	local rozm = (brama:FindFirstChild("Klodka") :: BasePart).Size
	local osZ = s.Klodka.Position.Z
	local kotX = s.Klodka.Position.X - U.kotPodKluczem
	local cele = {}
	for i, og in s.ogniwa do
		local o, cf0 = og[1] :: BasePart, og[2] :: CFrame
		local r1, r2, r3 = rng:NextNumber(), rng:NextNumber(), rng:NextNumber()
		local p0 = cf0.Position
		local wBok = if p0.Z > krzyz.Z then 1 else -1
		local plasko = ANG(0, r3 * math.pi * 2, 0) * ANG(rad(90), 0, 0)
		local c = V(p0.X, P.bruk, p0.Z) - s.wglab * (0.35 + 0.9 * r2) + V(0, 0, wBok * (0.2 + 0.7 * r3))
		for _ = 1, 10 do
			if abs(c.Z - osZ) < 1.6 then
				c = V(c.X, c.Y, osZ + wBok * (1.6 + 0.5 * r3))
			end
			-- kot po upadku siedzi pod kluczem i podpiera się łapą: wokół niego wolne koło
			local odKota = V(c.X - kotX, 0, c.Z - osZ)
			if odKota.Magnitude < 2.5 then
				local kier = if odKota.Magnitude > 0.05 then odKota.Unit else V(1, 0, 0)
				c = V(kotX + kier.X * 2.5, c.Y, osZ + kier.Z * 2.5)
			end
			if wolneMiejsce(c, 1.8) then
				break
			end
			c = c - s.wglab * 0.45 - V(0, 0, wBok * 0.3)
		end
		local spod = gruntPodBryla(CF(c) * plasko, o.Size, P.bruk)
		local zwloka = 0
		if klL then
			local l = klL:PointToObjectSpace(V(c.X, klL.Position.Y, c.Z))
			local hx, hy = rozm.X / 2, rozm.Y / 2
			if abs(l.X) < hx + 0.75 and abs(l.Y) < hy + 0.75 then
				local na = klL:PointToWorldSpace(V(clamp(l.X, -hx + 0.3, hx - 0.3), clamp(l.Y, -hy + 0.3, hy - 0.3), 0))
				c = V(na.X, c.Y, if abs(na.Z - osZ) < 2.15 then osZ + wBok * 2.15 else na.Z)
				spod = klL.Position.Y + rozm.Z / 2
				zwloka = 0.25
			end
		end
		cele[i] = { c = c, spod = spod, zwloka = zwloka, plasko = plasko, r1 = r1, r2 = r2, r3 = r3 }
	end
	s.cele, s.celeDla = cele, klL
	return cele
end

-- łańcuchy puszczają od krzyża na boki i opadają ogniwo po ogniwie; `dt` = czas od puszczenia w s. Każde ogniwo
-- spada z własnej wysokości, koziołkuje, odbija się raz i kładzie płasko w swoim miejscu spoczynku (celeOgniw)
local function zrzucLancuchy(brama: Folder, dt: number, klL: CFrame?)
	local s = stan(brama)
	local krzyz = s.zawieszenie
	local cele = celeOgniw(brama, s, klL)
	for i, og in s.ogniwa do
		local o, cf0 = og[1] :: BasePart, og[2] :: CFrame
		local cel = cele[i]
		local r1, r2, r3 = cel.r1, cel.r2, cel.r3
		local p0 = cf0.Position
		local lezy = o.Size.Z / 2 + 0.03
		local odl = (V(0, p0.Y, p0.Z) - V(0, krzyz.Y, krzyz.Z)).Magnitude
		local tau = dt - (0.03 + 0.055 * odl + 0.07 * r1) - cel.zwloka
		if tau <= 0 then
			o.CFrame = cf0
		else
			local h0 = math.max(0.05, p0.Y - cel.spod - lezy)
			local tl = math.sqrt(2 * h0 / 55)
			local ul = clamp(tau / tl, 0, 1)
			local h = odbij(tau, h0, 55, 0.3)
			local koziol = cf0.Rotation * ANG(tau * 7 * (r1 - 0.5), tau * 5 * (r2 - 0.5), tau * 8 * (r3 - 0.5))
			local poz = V(p0.X, 0, p0.Z):Lerp(V(cel.c.X, 0, cel.c.Z), ul)
			local cf = CF(poz.X, cel.spod + lezy + h, poz.Z) * koziol:Lerp(cel.plasko, wej(ul))
			local d = dolBryly(cf, o.Size / 2) -- koziołkujące ogniwo nie wchodzi rogiem w podłoże
			o.CFrame = if d < cel.spod then cf + V(0, cel.spod - d, 0) else cf
		end
	end
end

-- ===== potwory z gry (klockowe, D-296) grające klipami gry =====
-- Szablony: ReplicatedStorage.FilmAktorzy.<klucz> (Workspace/TestWalki2/Aktorzy z miejsca gry), klipy: moduły
-- FilmZapowiedz.DaneAktorow.<klucz> z swiat/test_walki2/zbuduj.py. Odtwarzacz gry Klipy w trybie ręcznym:
-- p.klipy:poza(klip, czas) ustawia pozę klipu na daną chwilę (zegar filmu, także w zwolnieniu).
local POTWORY = {
	lesny_slime = { nazwa = "Forest Slime" },
	muchomornik = { nazwa = "Shroomling" },
	cierniowy_wilk = { nazwa = "Thorn Wolf" },
	lesny_troll = { nazwa = "Forest Troll" },
	straznik_lasu = { nazwa = "Grove Guardian", ranga = "boss" },
}
local function potwor(klucz: string, poz: Vector3, patrz: Vector3): any
	local wzor = RS.FilmAktorzy:FindFirstChild(klucz) :: Model
	local hrpW = wzor:FindFirstChild("HumanoidRootPart") :: BasePart
	-- spód i czubek z widocznych brył szablonu (poza spoczynkowa) względem korzenia
	local dol, gora = math.huge, -math.huge
	for _, d in wzor:GetDescendants() do
		if d:IsA("BasePart") and d ~= hrpW and d.Transparency < 1 then
			local h = (math.abs(d.CFrame.UpVector.Y) * d.Size.Y + math.abs(d.CFrame.RightVector.Y) * d.Size.X
				+ math.abs(d.CFrame.LookVector.Y) * d.Size.Z) / 2
			dol = math.min(dol, d.Position.Y - h - hrpW.Position.Y)
			gora = math.max(gora, d.Position.Y + h - hrpW.Position.Y)
		end
	end
	local m = wzor:Clone()
	A.odmigotaj(m) -- zęby, pazury i inne drobne bryły potworów nie migają (zob. Aktorzy.odmigotaj)
	local hrp = m:FindFirstChild("HumanoidRootPart") :: BasePart
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = d == hrp
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
			if d ~= hrp then
				d.Massless = true
			end
		elseif d:IsA("LuaSourceContainer") or d:IsA("Humanoid") or d:IsA("AnimationController") then
			d:Destroy()
		end
	end
	local off = -dol
	local cf = CFrame.lookAt(poz + V(0, off, 0), V(patrz.X, poz.Y + off, patrz.Z))
	hrp.CFrame = cf
	m.Parent = A.scena()
	local kl = Klipy.nowy(m, require(F.DaneAktorow:FindFirstChild(klucz) :: ModuleScript), { reczny = true })
	kl:poza("idle", 0)
	return { model = m, hrp = hrp, klipy = kl, cf0 = cf, wys = gora - dol, nadKorzeniem = gora, klucz = klucz,
		dl = function(n: string): number
			return kl:dlugoscKlipu(n) or 1
		end }
end

-- tabliczka nad potworem (nazwa z gry, poziom, ranga); czerwona = poziom groźny dla bohatera
local function tabliczkaPotwora(p: any, poziom: number, czerwona: boolean?, szer: number?): Frame
	local d = POTWORY[p.klucz]
	return plakietka(p.hrp, d.nazwa, poziom, d.ranga, p.nadKorzeniem + 0.9, szer or 3.4, czerwona)
end

-- klip w pętli od chwili t
local function petla(p: any, klip: string, t: number, tempo: number?)
	local dl = p.dl(klip)
	p.klipy:poza(klip, (t * (tempo or 1)) % dl)
end

-- trafienie: klip „trafienie” gry (u = czas od ciosu w s) i odrzut korzenia wzdłuż kier; po upadek = klip „upadek”
local function trafiony(p: any, u: number, kier: Vector3, upadek: boolean?, sila: number?)
	if u <= 0 then
		p.hrp.CFrame = p.cf0
		petla(p, "idle", 0.5 + u)
		return
	end
	local s = sila or 1
	local o = Film.wygladzWyjscie(clamp(u / 0.35, 0, 1))
	local skok = sin(clamp(u / 0.35, 0, 1) * math.pi) * 0.6 * s
	p.hrp.CFrame = CF(kier * o * 2.2 * s + V(0, skok, 0)) * p.cf0
	if upadek then
		p.klipy:poza("upadek", math.min(u * 1.4, p.dl("upadek")))
	else
		p.klipy:poza("trafienie", math.min(u, p.dl("trafienie")))
	end
end

-- błysk trafienia w kolorach ciosu gry (Efekty3D: #FFE14A, #FF7A1F, iskry #FFD23F/#FF8A1F/#E8364F)
local KOLOR_CIOSU = { Color3.fromHex("FFD23F"), Color3.fromHex("FF8A1F"), Color3.fromHex("E8364F") }

-- ===== ujęcia =====
local zrob: { [number]: () -> any } = {}
-- zestaw światła każdego ujęcia (SWIATLA)
local SWIATLO_UJEC = { "swit", "swit", "swit", "swit", "swit", "swit", "las", "las", "plac", "plac", "las", "las", "las", "swit" }

-- klip kota z gry (swiat/brama_klodka/zrodla/KotScenki.luau, KLIPY_KOTA.wisi): wisi na kluczu, nogi kopią na zmianę
local KLIP_WISI: any = {
	petla = 0.44,
	{ 0, { Head = { 16, 0, 0 }, UpperTorso = { 4, 0, 0 }, RightUpperLeg = { 24, 0, 6 }, LeftUpperLeg = { -14, 0, -6 },
		RightLowerLeg = { -30, 0, 0 }, LeftLowerLeg = { -10, 0, 0 } } },
	{ 0.22, { Head = { 16, 8, 0 }, UpperTorso = { 4, 10, 0 }, RightUpperLeg = { -14, 0, 6 }, LeftUpperLeg = { 26, 0, -6 },
		RightLowerLeg = { -10, 0, 0 }, LeftLowerLeg = { -34, 0, 0 } } },
	{ 0.44, { Head = { 16, 0, 0 }, UpperTorso = { 4, 0, 0 }, RightUpperLeg = { 24, 0, 6 }, LeftUpperLeg = { -14, 0, -6 },
		RightLowerLeg = { -30, 0, 0 }, LeftLowerLeg = { -10, 0, 0 } } },
}

-- gwiazdka błysku: dwa skrzyżowane neonowe pręty zwrócone do kamery; u = 0..1 przebieg, poza zakresem niewidoczna
local function gwiazdka(rozmiar: number, kolor: string?): (number, Vector3) -> ()
	local a = blok(A.scena(), "Gwiazdka", V(0.05, 1, 0.05), CF(0, -50, 0), kolor or "FFF6C8", Enum.Material.Neon)
	local b = blok(A.scena(), "Gwiazdka", V(0.05, 1, 0.05), CF(0, -50, 0), kolor or "FFF6C8", Enum.Material.Neon)
	local c = blok(A.scena(), "Gwiazdka", V(0.3, 0.3, 0.3), CF(0, -50, 0), "FFFFFF", Enum.Material.Neon, Enum.PartType.Ball)
	local l = Instance.new("PointLight")
	l.Color = Color3.fromHex(kolor or "FFF6C8")
	l.Range = rozmiar * 5
	l.Brightness = 0
	l.Parent = c
	a.Transparency, b.Transparency, c.Transparency = 1, 1, 1
	return function(u: number, poz: Vector3)
		if u <= 0 or u >= 1 then
			a.Transparency, b.Transparency, c.Transparency = 1, 1, 1
			l.Brightness = 0
			return
		end
		local s = sin(u * math.pi)
		local kam = workspace.CurrentCamera.CFrame
		local baza = CFrame.lookAt(poz, poz - kam.LookVector, kam.UpVector) * ANG(0, 0, rad(40 * u))
		a.Size = V(0.07 * rozmiar, 2.4 * rozmiar * s, 0.07 * rozmiar)
		b.Size = V(0.07 * rozmiar, 1.5 * rozmiar * s, 0.07 * rozmiar)
		c.Size = V(1, 1, 1) * 0.34 * rozmiar * s
		a.CFrame = baza
		b.CFrame = baza * ANG(0, 0, rad(90))
		c.CFrame = CF(poz)
		a.Transparency, b.Transparency, c.Transparency = 0.05, 0.05, 0.1
		l.Brightness = 2.5 * s
	end
end

-- klucz Lasu z gry jako zakotwiczony rekwizyt ustawiany co klatkę: zwraca model, funkcję „ustaw siatkę w cf” długość i rozmiar siatki.
-- Siatka: +Y = główka (żołądź), −Y = pióro
local function nowyKlucz(): (Model, (CFrame) -> (), number, Vector3)
	local m = A.rekwizyt("klucz_las", U.skalaKlucza)
	local siatka = (m.PrimaryPart or m:FindFirstChildWhichIsA("BasePart", true)) :: BasePart
	local rel = siatka.CFrame:ToObjectSpace(m:GetPivot())
	local h = Instance.new("Highlight") -- delikatna złota poświata, żeby ciemny klucz czytał się na tle kłódki
	h.FillColor = Color3.fromHex("FFD060")
	h.FillTransparency = 0.72
	h.OutlineColor = Color3.fromHex("FFE9A8")
	h.OutlineTransparency = 0.35
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Parent = m
	return m, function(cf: CFrame)
		m:PivotTo(cf * rel)
	end, siatka.Size.Y, siatka.Size
end

-- kłódka wychylona wokół zawieszenia (bok = kołysanie wzdłuż muru, przod = ku widzowi; stopnie) i opuszczona o dy
local function klodkaCF(s: any, bok: number?, przod: number?, dy: number?): CFrame
	return CF(s.zawieszenie) * ANG(rad(bok or 0), 0, rad(przod or 0)) * CF(-s.zawieszenie) * CF(0, dy or 0, 0) * s.Klodka
end
-- kłódka po upadku: leży płasko obok pasa, którym kot spada i wchodzi w bramę (U.klodka6 = przesunięcie i obrót),
-- na prawdziwym bruku — to samo miejsce w ujęciach 6 i 14
local function klodkaLezy(s: any, rozm: Vector3): CFrame
	local kl = klodkaCF(s, 0, 3, -0.22)
	local D = U.klodka6
	local cf = CF(kl.Position.X + D[1], P.bruk, kl.Position.Z + D[2]) * ANG(0, rad(D[3]), 0) * ANG(rad(-90), 0, 0)
	return polozNa(cf, rozm / 2, gruntPodBryla(cf, rozm, P.bruk))
end
-- dziurka w układzie kłódki (przód kłódki = lokalne −Z)
local function dziurkaL(brama: Folder): Vector3
	local dz = (brama :: any).Klodka:FindFirstChild("Dziurka") :: Attachment?
	return if dz then dz.Position else V(0, -0.38, -0.62)
end
-- klucz w dziurce: pióro w głąb kłódki, główka ku widzowi; wysun = ile wysunięty, obrot = obrót wokół trzonu (stopnie)
local function kluczWDziurce(kl: CFrame, dzL: Vector3, dl: number, wysun: number, obrot: number): CFrame
	return kl * CFrame.fromMatrix(dzL + V(0, 0, -(dl / 2 - U.wsunKlucza + wysun)), V(0, -1, 0), V(0, 0, -1))
		* ANG(0, rad(obrot), 0)
end

-- łańcuchy drżą (każde ogniwo po swojemu); sila 0..1
local function drzenieLancuchow(s: any, t: number, sila: number)
	for i, og in s.ogniwa do
		if sila <= 0 then
			og[1].CFrame = og[2]
		else
			local f = sin(t * 47 + i * 1.7) * sila
			local h = sin(t * 31 + i * 2.9) * sila
			og[1].CFrame = og[2] * CF(0, h * 0.04, f * 0.05) * ANG(rad(f * 6), rad(h * 3), rad(h * 5))
		end
	end
end

-- chmurka kurzu (ParticleEmitter w punkcie); odpalamy :Emit(n)
local function kurz(poz: Vector3, kolor: Color3?, rozm: number?): ParticleEmitter
	local p = blok(A.scena(), "Kurz", V(0.2, 0.2, 0.2), CF(poz), "FFFFFF")
	p.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Rate = 0
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color = ColorSequence.new(kolor or Color3.fromRGB(226, 214, 196))
	e.LightEmission = 0.15
	e.LightInfluence = 1
	local r = rozm or 1
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5 * r), NumberSequenceKeypoint.new(1, 2.2 * r) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 1) })
	e.Lifetime = NumberRange.new(0.7, 1.3)
	e.Speed = NumberRange.new(1.5, 4)
	e.SpreadAngle = Vector2.new(180, 60)
	e.EmissionDirection = Enum.NormalId.Top
	e.Acceleration = V(0, 1.2, 0)
	e.Drag = 2.5
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-40, 40)
	e.Parent = p
	return e
end

-- chwyt klucza w prawej łapie: główka-żołądź w pięści, trzon z piórem na przedłużeniu łapy (jak różdżka)
local function kluczWLapie(k: any, dl: number): CFrame
	return fk(k, "RightHand") * CF(0, -(dl / 2 - U.chwytOdGlowki) - 0.05, 0)
end

-- dekoracje miasteczka zasłaniające kadr: chowane na czas ujęcia (U.zrob przywraca przed następnym)
local schowane: { { any } } = {}
local function schowaj(srodek: Vector3, rozmiar: Vector3, las: boolean?)
	-- las = true: chowa latarnie, drzewa i krzaki pasa leśnego sprzed obiektywu (ziemia, ścieżka i trawa zostają),
	-- inaczej elementy miasteczka
	local miasto = workspace:FindFirstChild(if las then "LasPasJasnyPodglad" else "MiasteczkoJasnePodglad")
	for _, cz in workspace:GetPartBoundsInBox(CF(srodek), rozmiar) do
		local wysoki = cz.Position.Y + cz.Size.Y / 2 > srodek.Y - rozmiar.Y / 2 + 1.2
		local latarnia = cz.Parent ~= nil and cz.Parent.Name == "Latarnie"
		if miasto and cz:IsDescendantOf(miasto) and (not las or (math.max(cz.Size.X, cz.Size.Z) <= 6 and (wysoki or latarnia))) then
			table.insert(schowane, { cz, cz.Transparency })
			cz.Transparency = 1
		end
	end
end
local function odkryj()
	for _, x in schowane do
		x[1].Transparency = x[2]
	end
	table.clear(schowane)
end

-- 1 · 0,0–3,5 · HAK: cała brama w łańcuchach z kłódką, mały kot 3/4 od tyłu; łańcuchy drgają, kot podnosi klucz,
-- ogląda go (błysk) i znów patrzy na kłódkę
zrob[1] = function()
	local brama = bramaA()
	local s = przywroc(brama)
	local k = kot(gruntStop(U.kot1[1]), U.kot1[2])
	local oczy = oczyKota(k)
	local _, ustawKlucz, dl = nowyKlucz()
	local gw = gwiazdka(1.0)
	lvKota(k:czesc("Head"), 1, k.gora + 0.75)
	local _, kow = kowalPrzyKowadle()
	local _, krol = krolNaTronie()
	local _, mag = magNadKsiega()
	local K = U.kam1
	return {
		czas = 3.5,
		kamera = {
			{ t = 0, poz = K[1], cel = K[2], fov = K[5] },
			{ t = 3.5, poz = K[3], cel = K[4], fov = K[6] },
		},
		klatka = function(t: number)
			local unies = back(przedz(t, 1.55, 2.15), 1.4) - 0.1 * imp(t, 1.4, 0.2) -- zamach w dół, potem w górę
			local naKlucz = g(przedz(t, 1.9, 2.25)) * (1 - g(przedz(t, 2.65, 2.85))) -- wzrok na klucz
			local doKamery = g(przedz(t, 2.7, 2.95)) * (1 - g(przedz(t, 3.25, 3.5))) -- zerknięcie do widza
			local zryw = imp(t, 0.95, 0.5) -- drgnięcie na szczęk łańcuchów
			k:przesun(CF(0, -0.05 * zryw, 0))
			k:poza(A.dodaj(zycieKota(t), {
				RightUpperArm = { 20 + 122 * unies, 0, 6 + 20 * unies },
				RightLowerArm = { 66 - 56 * unies, 0, 0 },
				LeftUpperArm = { 4 + 10 * zryw, 0, -6 - 8 * zryw },
				UpperTorso = { -2 + 4 * naKlucz, -8 * naKlucz - 18 * doKamery, 0 },
				Head = { 22 + 12 * naKlucz - 24 * doKamery + sin(t * 1.1) * 1.5, -14 * naKlucz - 52 * doKamery, 0 },
				LeftEar = { -18 * zryw, 0, 0 },
				RightEar = { -18 * zryw, 0, 0 },
				Tail = { 10 * naKlucz, 0, 0 },
			}))
			oczy(mruganie(t, { 0.55, 2.4, 3.05 }), 1 + 0.12 * zryw)
			local cfK = kluczWLapie(k, dl)
			ustawKlucz(cfK)
			gw(przedz(t, 2.25, 2.8), (cfK * CF(0, -dl / 2 + 0.1, 0)).Position)
			kow(t)
			krol(t)
			mag(t)
			-- łańcuchy szczękają 0,9–1,7 s, kłódka się kołysze
			drzenieLancuchow(s, t, imp(t, 0.9, 0.8))
			brama.Klodka.CFrame = klodkaCF(s, 5 * drg(t, 0.95, 9, 2.2), 2.5 * drg(t, 0.95, 7, 2.5))
		end,
	}
end

-- 2 · 3,5–4,7 · król śpi na tronie (korona na oczach)
zrob[2] = function()
	local k, krol = krolNaTronie()
	local cfT = CFrame.lookAt(P.tron, P.tron + V(-1, 0, 0.55))
	local glowa = k:czesc("Head").Position
	local przod = (cfT * CF(U.kam2[1], 0, U.kam2[2])).Position
	local p0 = V(przod.X, glowa.Y + U.kam2[3], przod.Z)
	local cel = glowa + V(0, U.kam2[4], 0)
	return {
		czas = 1.2,
		kamera = {
			{ t = 0, poz = p0, cel = cel, fov = U.kam2[5] },
			{ t = 1.2, poz = p0 + (cel - p0).Unit * 0.45, cel = cel, fov = U.kam2[5] - 1 },
		},
		klatka = function(t: number)
			krol(t + 0.25)
		end,
	}
end

-- 3 · 4,7–5,9 · kowal chrapie z policzkiem na kowadle
zrob[3] = function()
	local _, kow = kowalPrzyKowadle()
	local kp = P.kowadlo
	local K = U.kam3
	return {
		czas = 1.2,
		kamera = {
			{ t = 0, poz = kp + K[1], cel = kp + K[2], fov = K[3] },
			{ t = 1.2, poz = kp + K[1] + (K[2] - K[1]).Unit * 0.4, cel = kp + K[2], fov = K[3] - 1 },
		},
		klatka = function(t: number)
			kow(t + 0.1)
		end,
	}
end

-- 4 · 5,9–7,0 · mag śpi z twarzą w księdze, kapelusz unosi się z oddechem
zrob[4] = function()
	local _, mag = magNadKsiega()
	local pp = P.pulpit
	local kier = (CFrame.lookAt(pp, pp + V(1, 0, -0.35))).LookVector
	local bok = kier:Cross(V(0, 1, 0))
	local K = U.kam4
	local cel = pp + V(0, K[1], 0) + kier * K[2]
	local poz = cel + bok * K[3] - kier * K[4] + V(0, K[5], 0)
	return {
		czas = 1.1,
		kamera = {
			{ t = 0, poz = poz, cel = cel, fov = K[6] },
			{ t = 1.1, poz = poz + (cel - poz).Unit * 0.4, cel = cel, fov = K[6] - 1 },
		},
		klatka = function(t: number)
			mag(t + 0.35)
		end,
	}
end

-- wspólne dla 5 i 6: kot wiszący na kluczu wbitym w kłódkę. Zwraca stan z funkcją `wis(t, kl, extra)`, która
-- ustawia pozę wiszenia, przykleja łapy do chwytu klucza i zwraca punkt chwytu
local function kotNaKluczu(brama: Folder, s: any): any
	local dzL = dziurkaL(brama)
	local klucz, ustawKlucz, dl, rozmKlucza = nowyKlucz()
	local chwytL = dzL + V(0, 0, -(dl - U.wsunKlucza - U.chwytOdGlowki)) -- punkt chwytu w układzie kłódki
	local gp0 = s.Klodka * chwytL
	local stoi = gruntStop(V(gp0.X - 1.2, P.bruk, gp0.Z))
	local k = kot(stoi, stoi + V(10, 0, 0))
	k.podpora = false -- pomiary wiszenia bez podpierania nóg
	local w: any = { k = k, klucz = klucz, ustawKlucz = ustawKlucz, dl = dl, dzL = dzL, chwytL = chwytL, gp0 = gp0, rozmKlucza = rozmKlucza }
	local function rece(rz: number): any
		return {
			RightUpperArm = { U.wisiRx, 0, -rz },
			LeftUpperArm = { U.wisiRx, 0, rz },
			RightLowerArm = { U.wisiLokiec, 0, 0 },
			LeftLowerArm = { U.wisiLokiec, 0, 0 },
		}
	end
	local function srodekLap(): Vector3
		return (fk(k, "RightHand").Position + fk(k, "LeftHand").Position) / 2
	end
	-- kąt zbieżności ramion, przy którym łapy stykają się na trzonie klucza
	local rz = 0
	for a = 0, 70, 2 do
		k:poza(rece(a))
		rz = a
		if abs((fk(k, "RightHand").Position - fk(k, "LeftHand").Position):Dot(k.baza.RightVector)) < 0.62 then
			break
		end
	end
	w.rz = rz
	-- baza kota tak, żeby przy wiszeniu w spoczynku łapy trafiały w chwyt; H = o ile kot wisi nad ziemią
	for _ = 1, 2 do -- dwa przejścia: płyty bruku pod bramą mają różną wysokość
		k:przesun(CF())
		k:poza(A.dodaj(KLIP_WISI[1][2], rece(rz)))
		local d = gp0 - srodekLap()
		local pod = gruntStop(V(k.baza.Position.X + d.X, P.bruk, k.baza.Position.Z + d.Z))
		k:ustaw(pod, pod + V(10, 0, 0))
	end
	k:przesun(CF())
	k:poza(A.dodaj(KLIP_WISI[1][2], rece(rz)))
	w.H = (gp0 - srodekLap()).Y
	k.podpora = true
	function w.poza(t: number, extra: any?): any
		return A.dodaj(A.klip(KLIP_WISI, t * U.tempoWisi), rece(rz), extra or {})
	end
	-- kot wisi: `gp` = chwyt (świat), `wahZ` = wahnięcie przód–tył, `wahX` = wahnięcie na boki (stopnie)
	function w.przyklej(gp: Vector3, wahZ: number, wahX: number)
		k:przesun(CF(0, w.H, 0))
		local m = srodekLap()
		local cf = k.korzen.CFrame + (gp - m)
		k.korzen.CFrame = CF(gp) * ANG(rad(wahX), 0, rad(wahZ)) * CF(-gp) * cf
	end
	return w
end

-- 5 · 7,0–10,0 · KLUCZ: przysiad, skok, klucz wbija się w dziurkę, kot wisi i macha nogami, zerka do kamery,
-- szarpie — klucz się obraca, klik
zrob[5] = function()
	local brama = bramaA()
	local s = przywroc(brama)
	local w = kotNaKluczu(brama, s)
	local k, dl, dzL = w.k, w.dl, w.dzL
	local oczy = oczyKota(k)
	lvKota(k:czesc("Head"), 1, k.gora + 0.75)
	local _, krol = krolNaTronie()
	local dz0 = s.dziurka :: Vector3
	schowaj(V(dz0.X - 0.4, P.ziemiaMiasta + 2.6, dz0.Z + 6.4), V(5, 4.6, 4.4))
	local isk = iskry(dz0 - s.wglab * 0.15, Color3.fromRGB(255, 226, 140), 9)
	local gw = gwiazdka(1.3)
	local STOI = { RightUpperArm = { 64, 0, 4 }, RightLowerArm = { 44, 0, 0 }, LeftUpperArm = { 10, 0, -8 },
		Head = { 24, 0, 0 } }
	local PRZYSIAD = { LowerTorso = { 0, 0, 0, -0.3 }, UpperTorso = { -20, 0, 0 }, RightUpperLeg = { 46, 0, 0 },
		LeftUpperLeg = { 46, 0, 0 }, RightLowerLeg = { -70, 0, 0 }, LeftLowerLeg = { -70, 0, 0 }, RightFoot = { 24, 0, 0 },
		LeftFoot = { 24, 0, 0 }, RightUpperArm = { 38, 0, 6 }, LeftUpperArm = { -34, 0, -10 }, RightLowerArm = { 64, 0, 0 },
		LeftLowerArm = { 16, 0, 0 }, Head = { 30, 0, 0 }, LeftEar = { -22, 0, 0 }, RightEar = { -22, 0, 0 } }
	local WYSKOK = { RightUpperArm = { U.wisiRx + 20, 0, -w.rz * 0.5 }, LeftUpperArm = { U.wisiRx + 10, 0, w.rz * 0.5 },
		UpperTorso = { 8, 0, 0 }, RightUpperLeg = { -16, 0, 0 }, LeftUpperLeg = { -16, 0, 0 }, RightFoot = { -24, 0, 0 },
		LeftFoot = { -24, 0, 0 }, Head = { 22, 0, 0 }, Tail = { -20, 0, 0 } }
	local T = U.t5 -- { przysiad, wybicie, wbicie, zerknięcie, szarpnięcie, klik }
	local K = U.kam5
	return {
		czas = 3.0,
		kamera = {
			{ t = 0, poz = dz0 + K[1], cel = dz0 + K[2], fov = K[7] },
			{ t = T[2], poz = dz0 + K[1], cel = dz0 + K[2], fov = K[7] },
			{ t = T[3] + 0.2, poz = dz0 + K[3], cel = dz0 + K[4], fov = K[7] },
			{ t = 3.0, poz = dz0 + K[5], cel = dz0 + K[6], fov = K[7] },
		},
		klatka = function(t: number)
			krol(t + 1.1)
			-- kłódka: szarpnięcie przy wbiciu klucza, kołysanie pod ciężarem kota, po kliku opada na kabłąku
			local klik = t - T[6]
			local opad = if klik > 0 then 0.22 * wyj(klik / 0.12) + 0.05 * drg(t, T[6], 30, 9) else 0
			local kl = klodkaCF(s, 3 * drg(t, T[5], 16, 5), 4 * drg(t, T[3], 8.5, 2.4) + (if klik > 0 then 3 else 0), -opad)
			brama.Klodka.CFrame = kl
			local obrot = 90 * back(przedz(t, T[5] + 0.05, T[6]), 2.2)
			local wysun = U.wysun5 * (1 - wej(przedz(t, T[3] - 0.2, T[3])))
			local cfSocket = kluczWDziurce(kl, dzL, dl, wysun, obrot)
			local gp = kl * w.chwytL
			if t < T[3] then
				-- ziemia → skok
				local uP = g(przedz(t, T[1], T[2]))
				local uW = przedz(t, T[2], T[3])
				local poza = A.miesz(STOI, PRZYSIAD, uP)
				if uW > 0 then
					poza = A.miesz(A.miesz(PRZYSIAD, WYSKOK, wyj(clamp(uW / 0.55, 0, 1))), w.poza(t - T[3]), g(przedz(uW, 0.55, 1)))
				end
				k:poza(A.dodaj(zycieKota(t, 0.7), poza))
				-- kot stoi i skacze o `wysun` dalej od kłódki: klucz trzyma za główkę do końca, a wbija go pchnięciem ciała
				k:przesun(CF(0, w.H * (1 - (1 - uW) ^ 2), wysun))
				local wLapie = kluczWLapie(k, dl)
				w.ustawKlucz(wLapie:Lerp(cfSocket, g(przedz(uW, 0.62, 1))))
				oczy(mruganie(t, { T[1] - 0.05 }), 1)
			else
				local tt = t - T[3]
				local zerk = g(przedz(t, T[4], T[4] + 0.22)) * (1 - g(przedz(t, T[5] - 0.2, T[5])))
				local szarp = przedz(t, T[5], T[6])
				local poKliku = g(przedz(t, T[6], T[6] + 0.15))
				-- nogi do góry na zamach szarpnięcia, potem wracają do kopania
				local zamach = imp(t, T[5] - 0.08, 0.3)
				k:poza(A.dodaj(zycieKota(t, 0.7), w.poza(tt, {
					Head = { -32 * zerk + 12 * poKliku, -48 * zerk, 0 },
					UpperTorso = { 0, -14 * zerk + 22 * sin(szarp * math.pi), 0 },
					LeftEar = { -20 * zerk + 10 * poKliku, 0, -16 * zerk },
					RightEar = { -20 * zerk + 10 * poKliku, 0, 16 * zerk },
					RightUpperLeg = { 46 * zamach, 0, 0 },
					LeftUpperLeg = { 46 * zamach, 0, 0 },
				})))
				-- wahadło po wbiciu (przód–tył) i skręt ciała przy szarpnięciu (na boki)
				local wahZ = -15 * drg(t, T[3], 8.5, 2.0)
				local wahX = -12 * imp(t, T[5] - 0.12, 0.2) + 30 * back(szarp, 2.0) * (1 - poKliku * 0.6)
					+ 8 * drg(t, T[6], 10, 3)
				w.przyklej(gp, wahZ, wahX)
				w.ustawKlucz(cfSocket)
				oczy(mruganie(t, { T[4] + 0.3, T[4] + 0.5 }), 1 + 0.25 * poKliku)
			end
			gw(przedz(t, T[6], T[6] + 0.4), (kl * (dzL + V(0, 0, -0.2))))
			-- łańcuchy: szczęk przy wbiciu, po kliku narastające drżenie
			drzenieLancuchow(s, t, 0.7 * imp(t, T[3], 0.5) + 0.9 * przedz(t, T[6] + 0.05, 3.0))
		end,
		zdarzenia = {
			{ t = T[3], fn = function()
				isk:Emit(14)
			end },
			{ t = T[6], fn = function()
				isk:Emit(26)
			end },
		},
		wstrzasy = { { T[3], 0.06, 0.2 }, { T[6], 0.09, 0.25 } },
	}
end

-- 6 · 10,0–13,5 · BRAMA: kłódka puszcza, kot spada na ziemię, łańcuchy opadają ogniwo po ogniwie, wrota rozchodzą
-- się powoli do środka, światło wschodu zalewa plac; kot wstaje, rzuca klucz przez ramię i wchodzi w światło
zrob[6] = function()
	local brama = bramaA()
	local s = przywroc(brama)
	local w = kotNaKluczu(brama, s)
	local k, dl, dzL = w.k, w.dl, w.dzL
	local oczy = oczyKota(k)
	lvKota(k:czesc("Head"), 1, k.gora + 0.75)
	local ziemia = k.grunt :: number
	local kl0 = klodkaCF(s, 0, 3, -0.22) -- stan po kliku z ujęcia 5
	local rozm = brama.Klodka.Size
	local klL = klodkaLezy(s, rozm) -- gdzie kłódka legnie po upadku
	-- kurz: pod kotem, pod kłódką, pod łańcuchami po obu stronach, w progu
	local kurzKot = kurz(V(w.gp0.X, ziemia + 0.2, 4800), nil, 1.0)
	local kurzKl = kurz(klL.Position, nil, 0.9)
	local kurzL = kurz(V(63.4, ziemia + 0.2, 4803.2), nil, 1.2)
	local kurzP = kurz(V(63.4, ziemia + 0.2, 4796.8), nil, 1.2)
	-- pyłki w świetle bramy
	local pylki = blok(A.scena(), "Pylki", V(1, 7, 9), CF(63.2, ziemia + 3.8, 4800), "FFFFFF")
	pylki.Transparency = 1
	local ep = Instance.new("ParticleEmitter")
	ep.Rate = 0
	ep.Color = ColorSequence.new(Color3.fromRGB(255, 236, 190))
	ep.LightEmission = 1
	ep.Size = NumberSequence.new(0.09)
	ep.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.2),
		NumberSequenceKeypoint.new(1, 1) })
	ep.Lifetime = NumberRange.new(1.5, 2.6)
	ep.Speed = NumberRange.new(0.6, 1.8)
	ep.SpreadAngle = Vector2.new(35, 35)
	ep.EmissionDirection = Enum.NormalId.Left
	ep.Acceleration = V(0, 0.3, 0)
	ep.Parent = pylki
	-- ciepłe światło zza bramy (rośnie z otwarciem)
	local lampa = blok(A.scena(), "SwiatloZaBrama", V(1, 1, 1), CF(70, ziemia + 5, 4800), "FFFFFF")
	lampa.Transparency = 1
	local l = Instance.new("PointLight")
	l.Color = Color3.fromRGB(255, 208, 140)
	l.Range = 46
	l.Brightness = 0
	l.Parent = lampa
	local promienie = Lighting:FindFirstChild("FilmPromienie") :: SunRaysEffect?
	local kolor = Lighting:FindFirstChild("FilmKolor") :: ColorCorrectionEffect?
	local baza = U.SWIATLA.swit
	local SIAD6 = { LeftUpperLeg = { 84, 0, -14 }, RightUpperLeg = { 84, 0, 14 }, LeftLowerLeg = { -6, 0, 0 },
		RightLowerLeg = { -6, 0, 0 }, LeftFoot = { 10, 0, 0 }, RightFoot = { 10, 0, 0 }, UpperTorso = { 6, 0, 0 },
		LeftUpperArm = { -34, 0, -14 }, RightUpperArm = { -10, 0, 20 }, LeftLowerArm = { 8, 0, 0 }, RightLowerArm = { 115, 0, 0 },
		Head = { 26, 0, 0 } }
	local RZUT = { RightUpperArm = { 160, 0, 46 }, RightLowerArm = { 20, 0, 0 }, UpperTorso = { 6, 14, 0 }, Head = { 8, 0, 0 } }
	local T = U.t6 -- { kłódka puszcza, wrota od, wrota do, wstaje od, wstaje do, rzut, marsz, biel }
	local t0 = T[1]
	local xKot = k.baza.Position.X
	-- siad: korzeń tak nisko, żeby uda i buty leżały na bruku (podparcie liczy to z brył kota); lewa łapa odchylona
	-- do tyłu tyle, żeby dłoń oparła się o bruk zamiast w niego wejść
	k:przesun(CF(0, U.siadDy, 0))
	k:poza(SIAD6)
	local siadDy = k.korzen.Position.Y - k.baza.Position.Y
	local lapaL = brylyKosci(k, { "LeftHand", "LeftLowerArm" }, true)
	local tylL = 20
	for a = 20, 88, 2 do
		tylL = a
		SIAD6.LeftUpperArm = { -a, 0, -14 }
		k:poza(SIAD6)
		if dolKosci(k, lapaL, k.korzen.CFrame) >= ziemia + 0.01 then
			break
		end
	end
	local H6 = w.H - 0.22 - siadDy -- wysokość spadku do siadu
	local tLad = t0 + math.sqrt(2 * H6 / 55)
	local K = U.kam6
	local rzutStart: CFrame? = nil -- klucz po wyrzuceniu: lot łukiem ku kamerze
	return {
		czas = 3.5,
		gladko = true,
		kamera = {
			{ t = 0, poz = K[1], cel = K[2], fov = K[7] },
			{ t = 1.8, poz = K[3], cel = K[4], fov = K[7] },
			{ t = 3.5, poz = K[5], cel = K[6], fov = K[8] },
		},
		klatka = function(t: number)
			-- kłódka: otwarta spada spod krzyża, odbija się i przewraca na bok
			local tk = t - t0 - 0.01
			if tk > 0 then
				local h0 = kl0.Position.Y - klL.Position.Y
				local tl = math.sqrt(2 * h0 / 55)
				local ul = clamp(tk / tl, 0, 1)
				local p = kl0.Position:Lerp(klL.Position, ul)
				local cfK = CF(p.X, klL.Position.Y + odbij(tk, h0, 55, 0.28), p.Z) * kl0.Rotation:Lerp(klL.Rotation, wej(ul))
				-- przewracająca się kłódka nie wchodzi rogiem w bruk
				local dK = dolBryly(cfK, rozm / 2)
				local spodK = klL.Position.Y - rozm.Z / 2
				brama.Klodka.CFrame = if dK < spodK then cfK + V(0, spodK - dK, 0) else cfK
			else
				brama.Klodka.CFrame = kl0
			end
			if t < t0 + 0.05 then
				drzenieLancuchow(s, t, 0.9)
			else
				zrzucLancuchy(brama, t - t0 - 0.05, klL)
			end
			-- wrota: drgnięcie po puszczeniu łańcuchów, potem ciężko, powoli do środka; na końcu dobicie
			local uL = g(przedz(t, T[2], T[3] - 0.1))
			local uP = g(przedz(t, T[2] + 0.12, T[3]))
			local drgn = 1.6 * imp(t, t0 + 0.4, 0.4) + 1.2 * drg(t, T[3], 13, 5)
			otworz(brama, uL, uP, drgn)
			local otw = (uL + uP) / 2
			-- światło: lampa, promienie, pyłki; na końcu wejście w biel
			local biel = wej(przedz(t, T[8], 3.5))
			l.Brightness = U.swiatlo6[1] * otw
			ep.Rate = 90 * otw
			if promienie then
				promienie.Intensity = baza.promienie[1] + U.swiatlo6[2] * otw
			end
			Lighting.ExposureCompensation = baza.L.ExposureCompensation + U.swiatlo6[3] * otw + 2.4 * biel
			if kolor then
				kolor.Brightness = baza.kolor.Brightness + 0.85 * biel
			end
			-- kot: spada, siada z odbiciem, patrzy w górę, wstaje, rzuca klucz, wchodzi
			local wstaje = back(przedz(t, T[4], T[5]), 1.3)
			local marsz = przedz(t, T[7], 3.5)
			local hs = odbij(t - t0, H6, 55, 0.22)
			if t < tLad then
				k:przesun(CF(0, siadDy + hs, 0))
				k:poza(A.dodaj(zycieKota(t, 1.2), A.miesz(w.poza(t), SIAD6, g(przedz(t, t0, tLad)))))
			elseif marsz <= 0 then
				local zgn = 0.2 * imp(t, tLad, 0.22) -- zgniecenie przy lądowaniu
				k:przesun(CF(0, siadDy * (1 - wstaje) + hs - zgn, 0))
				local wzrok = 10 * g(przedz(t, T[2], T[2] + 0.6)) -- śledzi wrota i światło
				-- lewa łapa osłania oczy przed światłem, gdy wrota się rozchodzą
				local oslona = g(przedz(t, T[2] + 0.25, T[2] + 0.6)) * (1 - g(przedz(t, T[4] - 0.1, T[4] + 0.2)))
				-- rozgląda się za spadającymi łańcuchami
				local rozgl = 26 * sin(przedz(t, tLad + 0.1, T[2]) * math.pi * 2)
				local siad = A.dodaj(SIAD6, { Head = { wzrok, rozgl, 0 }, UpperTorso = { -14 * imp(t, tLad, 0.3), rozgl * 0.3, 0 },
					LeftUpperArm = { (128 + tylL) * oslona, 0, -16 * oslona }, LeftLowerArm = { 62 * oslona, 0, 0 } })
				local stoi = { Head = { 16, 0, 0 }, RightUpperArm = { 30, 0, 22 }, RightLowerArm = { 40, 0, 0 } }
				local poza = A.miesz(siad, stoi, clamp(wstaje, 0, 1))
				-- wstawanie: pochylenie do przodu w połowie ruchu
				local pochyl = sin(przedz(t, T[4], T[5]) * math.pi)
				poza = A.dodaj(poza, { UpperTorso = { -22 * pochyl, 0, 0 } })
				-- rzut klucza przez ramię: łapa szybko w górę i do tyłu, potem opada
				local wr = wyj(przedz(t, T[6] - 0.22, T[6] + 0.05)) * (1 - g(przedz(t, T[6] + 0.15, T[6] + 0.5)))
				if wr > 0 then
					poza = A.miesz(poza, A.dodaj(stoi, RZUT), wr)
				end
				k:poza(A.dodaj(zycieKota(t, 1.2), poza))
			else
				local x = xKot + U.marsz6 * (marsz ^ 1.25)
				local gx = gruntRuchu(x, 4800, ziemia)
				k:ustaw(V(x, gx, 4800), V(x + 10, gx, 4800))
				k:poza(A.dodaj(zycieKota(t, 1.3), chodKota((t - T[7]) * 2.0, g(przedz(t, T[7], T[7] + 0.25))),
					{ Head = { 10, 0, 0 } }))
			end
			oczy(mruganie(t, { tLad + 0.25, T[4] - 0.2 }), 1 + 0.22 * g(przedz(t, T[2], T[2] + 0.5)) * (1 - marsz))
			-- klucz: z dziurki do łapy, potem lot przez ramię i leży na bruku
			if t < T[6] then
				local zLapy = kluczWLapie(k, dl)
				w.ustawKlucz(kluczWDziurce(kl0, dzL, dl, 0, 90):Lerp(zLapy, g(przedz(t, t0, t0 + 0.2))))
				rzutStart = zLapy
			elseif rzutStart then
				-- lot łukiem przez ramię; po upadku klucz zostaje płasko tam, gdzie spadł
				local p0 = rzutStart.Position
				local function lot(x: number): Vector3
					return V(p0.X - 5.2 * x, p0.Y + 8.5 * x - 0.5 * 34 * x * x, p0.Z - 2.0 * x)
				end
				local tUp = (8.5 + math.sqrt(8.5 ^ 2 + 68 * math.max(p0.Y - ziemia - 0.1, 0))) / 34
				local tau = t - T[6]
				if tau < tUp then
					w.ustawKlucz(CF(lot(tau)) * ANG(rad(tau * 620), rad(tau * 140), 0))
				else
					local pk = lot(tUp)
					w.ustawKlucz(polozNa(CF(pk.X, 0, pk.Z) * ANG(0, rad(40), 0) * ANG(rad(90), 0, 0), w.rozmKlucza / 2,
						grunt(V(pk.X, ziemia, pk.Z)).Y))
				end
			end
		end,
		zdarzenia = {
			{ t = tLad, fn = function()
				kurzKot:Emit(10)
			end },
			{ t = t0 + 0.35, fn = function()
				kurzKl:Emit(7)
			end },
			{ t = t0 + 0.57, fn = function()
				kurzL:Emit(9)
				kurzP:Emit(9)
			end },
		},
		wstrzasy = { { tLad, 0.07, 0.2 }, { t0 + 0.37, 0.05, 0.18 }, { t0 + 0.57, 0.06, 0.3 }, { T[3], 0.04, 0.25 } },
	}
end

-- Cios kota = klip ataku z gry (src/shared/KlipyKota/atak.luau, wdrażany bez zmian jako moduł KlipAtakKota):
-- miecz w prawej łapie idzie zza głowy do przodu i w klatce 9 kładzie się poziomo przed kotem, potem wraca do
-- gardy. Własny zamach z wersji 2 kończył się mieczem pionowo przed piersią, a ku potworowi wysuwała się pusta
-- lewa łapa (Karol 21.12: „kotek uderza moby złą ręką”).
local ATAK = require(F:WaitForChild("KlipAtakKota")) :: any
local atakKl: { { [string]: CFrame } } = {}
for f, wiersz in ATAK.klatki do
	local poza: { [string]: CFrame } = {}
	local i = 1
	for j, tryb in ATAK.tryb do
		if tryb == 0 then
			poza[ATAK.kosci[j]] = CF()
		else
			local p = V(0, 0, 0)
			if tryb == 2 then
				p = V(wiersz[i], wiersz[i + 1], wiersz[i + 2])
				i += 3
			end
			local r = V(wiersz[i], wiersz[i + 1], wiersz[i + 2])
			i += 3
			local kat = r.Magnitude
			poza[ATAK.kosci[j]] = CF(p) * (if kat > 1e-6 then CFrame.fromAxisAngle(r / kat, kat) else CF())
		end
	end
	atakKl[f] = poza
end
local KLATKA_TRAFIENIA = 9
-- poza klipu ataku w klatce `f` (0..26, ułamkowa)
local function atakGry(f: number): any
	f = clamp(f, 0, #atakKl - 1)
	local a = math.floor(f)
	local b = math.min(a + 1, #atakKl - 1)
	local w = {}
	for nazwa, ca in atakKl[a + 1] do
		w[nazwa] = ca:Lerp(atakKl[b + 1][nazwa], f - a)
	end
	return w
end
-- klatka klipu dla chwili `t` wokół trafienia `tc`: zamach wolniej niż w grze (wersja 2 — bez pośpiechu),
-- samo cięcie tak szybkie jak w grze, potem miecz zostaje w dole i spokojnie wraca do gardy
U.cios = { 0.52, 0.13, 0.3, 0.95 } -- start zamachu przed trafieniem, start cięcia, koniec dociągnięcia, koniec powrotu
local function klatkaAtaku(t: number, tc: number): number
	local d, C = t - tc, U.cios
	if d < -C[2] then
		return 5 * g(przedz(d, -C[1], -C[2]))
	elseif d < 0 then
		return 5 + (KLATKA_TRAFIENIA - 5) * przedz(d, -C[2], 0) ^ 1.6
	elseif d < C[3] then
		return KLATKA_TRAFIENIA + 4 * przedz(d, 0, C[3])
	end
	return 13 + 13 * g(przedz(d, C[3], C[4]))
end
local function pozaCiosu(t: number, tc: number): any
	return A.zlozCF(atakGry(klatkaAtaku(t, tc)), {
		Tail = { 0, sin(t * 2.6) * 10, 0 },
		TailTip = { 0, sin(t * 2.6 - 0.9) * 14, 0 },
	})
end
local function ciosKota(k: any, t: number, tc: number): ()
	k:poza(pozaCiosu(t, tc))
end
-- Gdzie w klatce trafienia jest czubek broni względem korzenia kota: V(w prawo, w górę od ziemi, w przód).
-- Liczone z łańcucha stawów, żeby kot stawał tak, by ostrze spadało na potwora, a nie obok niego.
local function zasiegCiosu(k: any, h: BasePart): Vector3
	local spaw = h:FindFirstChildOfClass("Weld") :: Weld
	local chwyt = (h:FindFirstChild("RightGripAttachment") :: Attachment).Position
	local r = h.Size
	local os = if r.Y >= r.X and r.Y >= r.Z then V(0, r.Y / 2, 0) elseif r.X >= r.Z then V(r.X / 2, 0, 0) else V(0, 0, r.Z / 2)
	local czub = if (os - chwyt).Magnitude >= (-os - chwyt).Magnitude then os else -os
	k:poza(atakGry(KLATKA_TRAFIENIA))
	local swiat = fk(k, (spaw.Part0 :: BasePart).Name) * spaw.C0 * czub
	local lok = (k.korzen.CFrame :: CFrame):PointToObjectSpace(swiat)
	k:poza({})
	return V(lok.X, swiat.Y - k.grunt, -lok.Z)
end
-- miejsce, w którym kot staje do ciosu: czubek broni ląduje nad punktem `cel`, kot patrzy w kierunku `kier`
local function stanowiskoCiosu(cel: Vector3, kier: Vector3, zas: Vector3): Vector3
	local prawo = V(-kier.Z, 0, kier.X)
	return cel - kier * zas.Z - prawo * zas.X
end

-- napis nad głową (tabliczka) razem z obrysem: przezroczystość a
local function napisPrzezr(lab: TextLabel, a: number)
	lab.TextTransparency = a
	local o = lab:FindFirstChildOfClass("UIStroke")
	if o then
		o.Transparency = a
	end
end

-- poziom kota rośnie w chwili `tz`: tabliczka LV a → LV b podskakuje, nad nią zielone „LEVEL UP!”
local function lvSkok(czesc: BasePart, a: number, b: number, tz: number, wys: number): (number) -> ()
	local pa = lvKota(czesc, a, wys)
	local pb = lvKota(czesc, b, wys)
	local tbB = tabliczki[#tabliczki]
	local nap = tabliczka(czesc, "LEVEL UP!", Color3.fromHex("7CFF8A"), wys + 0.8, 2.9)
	local tbN = tabliczki[#tabliczki]
	napisPrzezr(nap, 1)
	return function(t: number)
		local po = t >= tz
		przezr(pa, if po then 1 else 0)
		przezr(pb, if po then 0 else 1)
		tbB.r = 1.25 * (1 + 0.7 * (1 - wyj(przedz(t, tz, tz + 0.28))))
		local un = przedz(t, tz, tz + 1.0)
		napisPrzezr(nap, if not po then 1 elseif un > 0.75 then (un - 0.75) / 0.25 else 0)
		tbN.wys = wys + 0.75 + 0.7 * wyj(un)
		tbN.r = 2.9 * (0.6 + 0.4 * back(przedz(t, tz, tz + 0.22)))
	end
end

-- biały dymek z napisem przy postaci (jak tabliczka poziomu); zwraca ramkę i wpis tabliczki (wys, off, r)
local function dymek(czesc: BasePart, tekst: string, wys: number, r: number): (Frame, any)
	local cg = Instance.new("Frame")
	cg.Name = "Dymek"
	cg.AnchorPoint = Vector2.new(0.5, 0.5)
	cg.BackgroundTransparency = 1
	cg.Rotation = -90
	cg.Visible = false
	pigulka(cg, KOLOR_PIGULKI.biala, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.94, 0.86), tekst, GRANAT, false)
	cg.Parent = warstwaNapisow()
	dopiszTabliczke(cg, czesc, wys, r, 0.38)
	return cg, tabliczki[#tabliczki]
end

-- 7 · 13,5–15,5 · FIGHT: dobieg, zamach, cios w 1,0 s (zatrzymanie kadru), slime odlatuje, LV 1 → 2
zrob[7] = function()
	local w = P.walka
	local k = kot(w + V(-2.6, 0, 0), w + V(5, 0, 0))
	local zas = zasiegCiosu(k, bron(k, "kot_rycerz_podworkowy_miecz"))
	-- kot staje tak, żeby ostrze spadło na slime'a (U.kot7: czubek {x, z} względem miejsca walki, skręt ku kamerze)
	local fi = rad(U.kot7[3])
	local kier = V(cos(fi), 0, sin(fi))
	local trafienie = w + V(U.kot7[1], 0, U.kot7[2])
	local stoi = stanowiskoCiosu(trafienie, kier, zas)
	local patrz = stoi + kier * 5
	k:ustaw(stoi, patrz)
	local oczy = oczyKota(k)
	local lv = lvSkok(k:czesc("Head"), 1, 2, 1.45, k.gora + 0.75)
	local K7 = U.kam7
	schowaj(w + U.schowaj7a[1], U.schowaj7a[2], true)
	local slime = potwor("lesny_slime", w + U.slime7[1], w + U.slime7[2])
	tabliczkaPotwora(slime, 1)
	local TC = 1.0
	local dmg = liczba(punkt(trafienie + U.liczba7), "12", TC, false, 2.2)
	local bl = blysk(trafienie - kier * 0.35 + V(0, zas.Y, 0), 1.8, "FFF0A0")
	local isk = iskry(trafienie - kier * 0.35 + V(0, zas.Y, 0), KOLOR_CIOSU[1], 18)
	return {
		czas = 2.0,
		kamera = {
			{ t = 0, poz = w + K7[1], cel = w + K7[2], fov = K7[7] },
			{ t = 1.0, poz = w + K7[3], cel = w + K7[4], fov = K7[8] },
			{ t = 2.0, poz = w + K7[5], cel = w + K7[6], fov = K7[8] },
		},
		klatka = function(tr: number)
			local t = stopT(tr, TC, 0.07) -- zatrzymanie kadru przy trafieniu
			local bieg = przedz(t, 0, 0.5)
			local x = -4.8 * (1 - wyj(bieg))
			k:ustaw(stoi + kier * x, patrz + kier * x)
			k:poza(A.mieszCF(biegKota(t * 3.4, 1), pozaCiosu(t, TC), g(przedz(t, 0.32, 0.5))))
			oczy(mruganie(tr, { 1.55 }), 1)
			trafiony(slime, t - TC, kier, false, 0.45)
			dmg(t)
			bl((t - TC) / 0.2)
			lv(tr)
		end,
		zdarzenia = { { t = TC, fn = function() isk:Emit(40) end } },
		wstrzasy = { { TC, 0.22, 0.25 } },
	}
end

-- 8 · 15,5–17,5 · HATCH: jajko kołysze się coraz mocniej, pęka w 1,0 s, pet wyskakuje i ląduje kotu na głowie (1,5 s)
zrob[8] = function()
	local gz = P.gniazdo
	local k = kot(gz + V(0, 0, 3.1), gz)
	local oczy = oczyKota(k)
	lvKota(k:czesc("Head"), 4, k.gora + 0.75)
	-- jajko leśne z gry (Workspace/JajkoKorowePodglad): gniazdo, liście, całe jajko „Egg” i skorupki do pęknięcia
	-- (ShellBottom, ShellTopLeft, ShellTopRight) — pękanie jak w scenie wyklucia gry (src/client/WyklucieCandy.luau)
	local jm = A.rekwizyt("jajko_las", U.skalaJajka)
	do
		local cfb, rb = jm:GetBoundingBox()
		local piv = jm:GetPivot()
		jm:PivotTo(CF(gz.X, gz.Y + (piv.Y - (cfb.Y - rb.Y / 2)), gz.Z) * piv.Rotation * ANG(0, rad(U.obrotJajka), 0))
	end
	local jajko = jm:FindFirstChild("Egg") :: BasePart
	local skorupy = {} :: { [string]: { c: BasePart, cf: CFrame } }
	for _, n in { "ShellBottom", "ShellTopLeft", "ShellTopRight" } do
		local c = jm:FindFirstChild(n) :: BasePart
		skorupy[n] = { c = c, cf = c.CFrame }
		c.Transparency = 1
	end
	local cfJaja = jajko.CFrame
	local dnoJaja = cfJaja.Position - V(0, jajko.Size.Y / 2, 0)
	local srodekJaja = cfJaja.Position
	local pet = A.nowy("Pet")
	pet.model:ScaleTo(0.55)
	pet.wys *= 0.55
	pet:ustaw(gz, gz + V(0, 0, 3))
	local bl = blysk(srodekJaja, 1.5, "BFFBF2")
	local isk = iskry(srodekJaja, Color3.fromHex("7FF5E6"), 10)
	local glowa = k:czesc("Head")
	local TP, TS, TL = 1.0, 1.04, 1.5 -- pęknięcie, wyskok peta, lądowanie na głowie
	return {
		czas = 2.0,
		kamera = {
			{ t = 0, poz = gz + V(0.4, 1.7, -6.0), cel = gz + V(0, 1.3, 0), fov = 40 },
			{ t = 0.97, poz = gz + V(0.3, 1.6, -4.7), cel = gz + V(0, 1.4, 0), fov = 38 },
			{ t = 1.3, poz = gz + U.kam8[1], cel = gz + U.kam8[2], fov = U.kam8[3] },
			{ t = 2.0, poz = gz + U.kam8[4], cel = gz + U.kam8[5], fov = U.kam8[6] },
		},
		klatka = function(t: number)
			-- kołysanie jajka narasta, tuż przed pęknięciem zamiera na ułamek sekundy
			local kol = przedz(t, 0.1, 0.9)
			local amp = (3 + 15 * kol * kol) * (1 - przedz(t, 0.9, 0.98))
			local pek = t >= TP
			local przechyl = CF(dnoJaja) * ANG(rad(sin(t * 27 + 1) * amp * 0.8), 0, rad(sin(t * 27) * amp)) * CF(-dnoJaja)
			if not pek then
				jajko.Transparency = 0
				jajko.CFrame = przechyl * cfJaja
			else
				-- pęknięcie: całe jajko znika, dół skorupy zostaje (odrzut), górne połówki odlatują na boki i spadają
				jajko.Transparency = 1
				local u = t - TP
				local sb = skorupy.ShellBottom
				sb.c.Transparency = 0
				sb.c.CFrame = sb.cf * CF(0, -0.12 * math.exp(-u * 9) * cos(u * 26), 0)
				for _, n in { "ShellTopLeft", "ShellTopRight" } do
					local sk = skorupy[n]
					local st = if n == "ShellTopLeft" then -1 else 1
					local lot = cfJaja.RightVector * st * math.min(4.2 * u, 2.3) + V(0, 5.5 * u - 0.5 * 26 * u * u, 0)
					sk.c.Transparency = 0
					-- połówka spada na prawdziwe podłoże (ścieżka albo trawa obok) i tam zostaje
					local cfS = CF(lot) * CF(sk.cf.Position) * ANG(0, 0, -st * math.min(u, 0.55) * 7) * sk.cf.Rotation
					local spodS = grunt(V(cfS.X, gz.Y, cfS.Z)).Y + 0.02
					local dS = dolBryly(cfS, sk.c.Size / 2)
					sk.c.CFrame = if dS < spodS then cfS + V(0, spodS - dS, 0) else cfS
				end
			end
			bl((t - TP) / 0.25)
			-- pet: wyskok z jajka → głowa kota (na hełmie), zgniecenie przy lądowaniu, potem merda i strzyże uszami
			local ps = przedz(t, TS, TL)
			local cel = glowa.Position + V(0, k.gora + pet.wys - 0.12, 0)
			local poLad = przedz(t, TL, TL + 0.4)
			if t < TS then
				pet.korzen.CFrame = CF(0, -500, 0)
			else
				local start = gz + V(0, pet.wys, 0)
				local pp = start:Lerp(cel, ps) + V(0, sin(ps * math.pi) * U.luk8, 0)
				local obrot = CFrame.lookAt(pp, pp + V(0, 0, -1)) * ANG(rad(-360 * (1 - wyj(ps))), 0, 0)
				local sq = if ps >= 1 then 1 - 0.22 * math.max(0, 1 - (t - TL) / 0.14) else 1
				pet.korzen.CFrame = obrot * CF(0, pet.wys * (sq - 1), 0)
				pet:poza({
					UchoL = { 0, 0, 30 * sin(t * 18) * (1 - 0.6 * poLad) },
					UchoP = { 0, 0, -30 * sin(t * 18) * (1 - 0.6 * poLad) },
					LapaPrzodL = { -40 * (1 - ps), 0, 0 },
					LapaPrzodP = { -40 * (1 - ps), 0, 0 },
					Ogon = { 0, sin(t * 16) * 34, 0 },
				})
			end
			-- kot: patrzy na jajko, odskakuje przy pęknięciu, śledzi peta, ugina się pod nim i zerka w górę
			local zask = przedz(t, TP, TP + 0.14) * (1 - g(przedz(t, TP + 0.35, TP + 0.7)))
			local ciezar = imp(t, TL, 0.24)
			k:przesun(CF(0, -0.16 * ciezar, 0.25 * zask))
			k:poza(A.dodaj(zycieKota(t), {
				Head = { -18 + 30 * ps - 10 * ciezar + 16 * poLad, 0, 5 * sin(t * 9) * poLad },
				LeftUpperArm = { 30 * zask, 0, -40 * zask },
				RightUpperArm = { 30 * zask, 0, 40 * zask },
				UpperTorso = { -8 + 10 * przedz(t, TP, TP + 0.2) - 6 * ciezar, 0, 0 },
				LeftEar = { -20 * zask, 0, 0 },
				RightEar = { -20 * zask, 0, 0 },
			}, ugiecie(24 * ciezar)))
			oczy(mruganie(t, { 0.45, TL + 0.3 }), 1 + 0.25 * zask + 0.15 * poLad)
		end,
		zdarzenia = { { t = TP, fn = function() isk:Emit(30) end } },
		wstrzasy = { { TP, 0.06, 0.2 }, { TL, 0.04, 0.15 } },
	}
end

-- 9 · 17,5–19,5 · FORGE: kot sam kuje rozżarzone ostrze, trzy uderzenia w rytm (0,5 / 1,0 / 1,5 s); głowa kowala podskakuje
zrob[9] = function()
	local kp = P.kowadlo
	local blat = kp.Y + 2.53
	local kk, kow = kowalPrzyKowadle()
	local _ = kk
	-- kot jest niższy od kowadła: stoi na skrzynce, żeby kuć na wysokości piersi (skrzynka odsunięta od pnia kowadła)
	local kx, kz, skrz = U.kot9[1], U.kot9[2], U.kot9[3]
	local przodK = V(sin(rad(U.kot9[4])), 0, cos(rad(U.kot9[4])))
	local stopK = kp + V(kx, 0, kz)
	-- skrzynka pod stopami kota (stopy wystają przed korzeń), obrócona razem z nim
	local cfS = CFrame.lookAt(stopK + V(0, skrz / 2, 0) + przodK * 0.2, stopK + V(0, skrz / 2, 0) + przodK * 5)
	do
		local s = Instance.new("Part")
		s.Name = "Skrzynka"
		s.Anchored, s.CanCollide, s.CanQuery = true, false, false
		s.Material = Enum.Material.WoodPlanks
		s.Color = Color3.fromRGB(176, 118, 66)
		s.Size = V(1.7, skrz, 1.5)
		s.CFrame = cfS
		s.Parent = A.scena()
		for _, o in { 1, -1 } do
			local l = s:Clone()
			l.Name = "Listwa"
			l.Material = Enum.Material.Wood
			l.Color = Color3.fromRGB(122, 76, 40)
			l.Size = V(1.74, 0.16, 1.54)
			l.CFrame = cfS * CF(0, o * (skrz / 2 - 0.1), 0)
			l.Parent = A.scena()
		end
	end
	local k = kot(stopK + V(0, skrz, 0), stopK + V(0, skrz, 0) + przodK * 5)
	lvKota(k:czesc("Head"), 6, k.gora + 0.75)
	-- kuje swoją pierwszą bronią z gry (Rock on a Stick, rodzaj „młot”) — na kowadle rozżarzone Heartwood Blade
	local kamien = bron(k, "kot_rycerz_kamien_na_kijku")
	U._k9, U._kamien9 = k, kamien
	local ostrze = Instance.new("Model")
	ostrze.Name = "Ostrze"
	do
		local h = ((RS.FilmRekwizyty:FindFirstChild("las_legenda_straznik") :: Instance):FindFirstChild("Handle") :: BasePart):Clone()
		for _, x in h:GetDescendants() do
			if x:IsA("JointInstance") or x:IsA("WeldConstraint") or x:IsA("Attachment") then
				x:Destroy()
			end
		end
		h.Parent = ostrze
		ostrze.PrimaryPart = h
		for _, d in ostrze:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored, d.CanCollide, d.CanQuery = true, false, false
			end
		end
		-- leży płasko na blacie, ostrzem w stronę rogu kowadła (−X)
		local _, r = ostrze:GetBoundingBox()
		ostrze:PivotTo(CFrame.fromMatrix(V(kp.X - 1.4, blat + 0.12, kp.Z - 0.05), V(0, 0, -1), V(-1, 0, 0), V(0, 1, 0)))
		local _ = r
		local zar = Instance.new("Highlight")
		zar.FillColor = Color3.fromRGB(255, 140, 40)
		zar.FillTransparency = 0.15
		zar.OutlineTransparency = 1
		zar.DepthMode = Enum.HighlightDepthMode.Occluded
		zar.Parent = ostrze
		ostrze.Parent = A.scena()
	end
	local l = Instance.new("PointLight")
	l.Color = Color3.fromRGB(255, 140, 50)
	l.Range = 10
	l.Brightness = 2.5
	l.Parent = ostrze.PrimaryPart
	-- miejsce uderzenia kamienia (zob. U.poza9)
	local isk = iskry(V(kp.X - 1.75, blat + 0.3, kp.Z + 0.15), nil, 16)
	local bl = blysk(V(kp.X - 1.75, blat + 0.3, kp.Z + 0.15), 0.7, "FFC070")
	local ciosy = { 0.5, 1.0, 1.5 }
	-- kamera 3/4 z przodu: kot na skrzynce, kamień spada na rozżarzone ostrze
	local b0 = V(kp.X, blat, kp.Z)
	local kpoz, kcel, kfov = U.kam9[1], U.kam9[2], U.kam9[3]
	return {
		czas = 2.0,
		kamera = {
			{ t = 0, poz = b0 + kpoz, cel = b0 + kcel, fov = kfov },
			{ t = 2.0, poz = b0 + kcel + (kpoz - kcel) * 0.93 + V(0, 0.1, 0), cel = b0 + kcel + V(0, 0.22, 0), fov = kfov },
		},
		klatka = function(t: number)
			local ostatni = 0
			for _, c in ciosy do
				if t >= c - 0.36 then
					ostatni = c
				end
			end
			local c = if ostatni == 0 then ciosy[1] else ostatni
			local zam = back(przedz(t, c - 0.36, c - 0.09), 1.2) -- wyraźny zamach z lekkim przeciągnięciem
			local uderz = g(przedz(t, c - 0.07, c))
			local odbicie = g(przedz(t, c, c + 0.07)) * (1 - g(przedz(t, c + 0.07, c + 0.14)))
			local S0, Z0, C0 = U.poza9.spocz, U.poza9.zamach, U.poza9.cios
			local function mx(i: number): number
				local a = S0[i] + (Z0[i] - S0[i]) * zam
				return a + (C0[i] - a) * uderz
			end
			k:poza(A.dodaj(zycieKota(t, 0.4), {
				RightUpperArm = { mx(1) + 15 * odbicie, 0, mx(2) },
				RightLowerArm = { mx(3), 0, 0 },
				RightHand = { mx(4), 0, 0 },
				UpperTorso = { -10 - 16 * uderz, -6, 0 },
				Head = { -14, 0, 0 },
				LeftUpperArm = { 30, 0, 10 },
				LeftLowerArm = { 50, 0, 0 },
			}))
			-- podskok głowy kowala po każdym uderzeniu
			local pod = 0
			for _, cc in ciosy do
				local u = (t - cc) / 0.22
				if u > 0 and u < 1 then
					pod = math.max(pod, sin(u * math.pi))
				end
			end
			kow(t + 0.3, pod)
			l.Brightness = 2.5 + 2.5 * odbicie
			local u1 = -1
			for _, cc in ciosy do
				if t >= cc then
					u1 = (t - cc) / 0.18
				end
			end
			bl(u1)
		end,
		zdarzenia = {
			{ t = 0.5, fn = function() isk:Emit(40) end },
			{ t = 1.0, fn = function() isk:Emit(50) end },
			{ t = 1.5, fn = function() isk:Emit(75) end },
		},
		wstrzasy = { { 0.5, 0.06, 0.18 }, { 1.0, 0.07, 0.18 }, { 1.5, 0.09, 0.22 } },
	}
end

-- 10 · 19,5–21,5 · UPGRADE: kot w pierwszej zbroi unosi miecz, rozbłysk w 1,0 s zamienia zestaw na legendarny, „+1”
zrob[10] = function()
	local kp = P.kowadlo
	local poz = kp + V(-4.5, 0, -4.2)
	local patrz = poz + V(-6, 0, -1.5)
	local stary = kot(poz, patrz) -- zbroja podwórkowa i pierwszy miecz
	local mS = bron(stary, "kot_rycerz_podworkowy_miecz")
	local k = kot(poz, patrz, "legenda") -- po rozbłysku: zestaw legendarny z Heartwood Blade
	local m = bron(k, "las_legenda_straznik")
	local oczyS, oczyN = oczyKota(stary), oczyKota(k)
	local kotwica = punkt(k:czesc("Head").Position)
	lvKota(kotwica, 8, k.gora + 0.75)
	local bl = blysk(Vector3.zero, 2.4, "FFD58A")
	local isk = iskry(poz + V(0, 7, 0), Color3.fromHex("FFD58A"), 9)
	local gw = gwiazdka(1.6, "FFE9A8")
	local plus = tabliczka(kotwica, "+1", Color3.fromRGB(120, 255, 140), 4.6, 2.6)
	napisPrzezr(plus, 1)
	local plusT = tabliczki[#tabliczki]
	local kolor = Lighting:FindFirstChild("FilmKolor") :: ColorCorrectionEffect?
	local jasnosc0 = if kolor then kolor.Brightness else 0
	local kpoz, kcel, kfov = U.kam10[1], U.kam10[2], U.kam10[3]
	local TF = 1.0
	local UKRYJ = CF(0, -500, 0)
	return {
		czas = 2.0,
		kamera = {
			{ t = 0, poz = poz + kpoz, cel = poz + kcel + V(0, -0.6, 0), fov = kfov },
			{ t = 2.0, poz = poz + kpoz * 0.9 + V(0, -0.1, 0), cel = poz + kcel + V(0, 0.3, 0), fov = kfov + 2 },
		},
		klatka = function(t: number)
			local po = t >= TF
			local u = back(przedz(t, 0.42, 0.92), 1.3) - 0.14 * imp(t, 0.28, 0.22) -- zamach w dół, potem miecz w górę
			local duma = g(przedz(t, TF + 0.1, TF + 0.5))
			local poza = A.dodaj(zycieKota(t, 0.6), {
				RightUpperArm = { 30 + (U.ramie10[1] - 30) * u, 0, 10 + (U.ramie10[2] - 10) * u },
				RightLowerArm = { 40 - 40 * u, 0, 0 },
				RightHand = { -10 + (U.reka10 + 10) * u, U.reka10y * u, 0 },
				Head = { 8 + 22 * u, 0, 0 },
				UpperTorso = { 4 * u + 5 * duma, 0, 0 },
				LeftUpperArm = { 0, 0, -10 - 20 * u - 30 * duma },
				LeftLowerArm = { 50 * duma, 0, 0 },
			})
			-- przed rozbłyskiem widać kota w pierwszej zbroi, po nim — w legendarnej (ta sama poza)
			stary:poza(poza)
			k:poza(poza)
			if po then
				stary.korzen.CFrame = UKRYJ
				k:przesun(CF())
			else
				stary:przesun(CF())
				k.korzen.CFrame = UKRYJ
			end
			oczyS(mruganie(t, { 0.2 }), 1)
			oczyN(mruganie(t, { 1.6 }), 1 + 0.15 * duma)
			local czubek = if po then m else mS
			local koniec = (czubek.CFrame * CF(0, czubek.Size.Y * 0.42, 0)).Position
			local bb = A.scena():FindFirstChild("Blysk") :: BasePart?
			if bb then
				bb.CFrame = CF(koniec)
			end
			bl((t - TF + 0.04) / 0.36)
			gw(przedz(t, TF + 0.25, TF + 0.85), koniec)
			if kolor then
				kolor.Brightness = jasnosc0 + 0.55 * imp(t, TF - 0.06, 0.2)
			end
			local pu = przedz(t, TF + 0.06, TF + 0.26)
			napisPrzezr(plus, 1 - pu)
			plusT.wys = 4.2 + 0.8 * Film.wygladzWyjscie(przedz(t, TF + 0.06, 2.0))
			plusT.r = 2.6 * (0.6 + 0.4 * back(pu))
		end,
		zdarzenia = { { t = TF, fn = function() isk:Emit(40) end } },
		wstrzasy = { { TF, 0.05, 0.2 } },
	}
end

-- 11 · 21,5–23,5 · REPEAT: trzy ciosy w rytm (0,5 / 1,0 / 1,5 s) w trzy potwory, pet kibicuje; LV 8 → 9
zrob[11] = function()
	local w = P.walka
	local k = kot(w, w + V(5, 0, 0), "legenda")
	local zas = zasiegCiosu(k, bron(k, "las_legenda_straznik"))
	local lv = lvSkok(k:czesc("Head"), 8, 9, 1.72, k.gora + 0.75)
	-- trzy potwory z gry (poziomy z DanePotworowPasa Lasu); obrażenia jak w grze na 9. poziomie z legendą:
	-- z poziomu 8 + 2 × 9 = 26 plus broń (Balans v5), krytyk żółty jak w walce gry — bez tysięcy, których gra nie da
	local cele = {
		{ "lesny_slime", V(3.6, 0, 0), 2, "46", false },
		{ "muchomornik", V(0, 0, -3.9), 4, "52", false },
		{ "cierniowy_wilk", V(-3.66, 0, 5.17), 6, "118", true },
	}
	local tc = { 0.5, 1.0, 1.5 }
	-- kamera każdego cięcia stoi po skosie za kotem (kot z przodu kadru, potwór w głębi z pyskiem do widza);
	-- strona zmienia się co cięcie: kot z lewej, z prawej, z lewej
	local BOK = { V(0, 0, 1), V(-1, 0, 0), V(-0.816, 0, -0.578) }
	-- gdzie kot staje do każdego cięcia: {stanowisko, kierunek, punkt nad którym ląduje czubek broni}
	local stan = {}
	for i, c in cele do
		local a, C = c[2].Unit, U.cios11[i]
		local patrzK = (a * 5 + BOK[i] * C[3]).Unit
		local lad = w + a * C[1] + BOK[i] * C[2]
		stan[i] = { stanowiskoCiosu(lad, patrzK, zas), patrzK, lad }
	end
	local potwory = {}
	for i, c in cele do
		local p = potwor(c[1], w + c[2], w)
		local pl = tabliczkaPotwora(p, c[3])
		local dmg = liczba(punkt(stan[i][3] + c[2].Unit * 0.4), c[4], tc[i], c[5], 2.3)
		potwory[i] = { p, dmg, c[2].Unit, pl }
	end
	local pet = A.nowy("Pet")
	pet.model:ScaleTo(0.55)
	pet.wys *= 0.55
	local kamery = {}
	for i = 1, 3 do
		local a, l, K = potwory[i][3], BOK[i], U.kam11[i]
		kamery[i] = {
			w + a * K[1] + l * K[2] + V(0, 2.7, 0),
			w + a * (K[1] + 0.2) + l * (K[2] - 0.4) + V(0, 2.65, 0),
			w + a * K[3] + V(0, 2.2, 0),
		}
	end
	schowaj(w + U.schowaj7[1], U.schowaj7[2], true)
	local isk = iskry(w + V(0, 1.8, 0), KOLOR_CIOSU[1], 16)
	local bl = blysk(w, 1.3, "FFF0A0")
	return {
		czas = 2.0,
		kamera = {
			{ t = 0, poz = kamery[1][1], cel = kamery[1][3], fov = 46 },
			{ t = 0.75, poz = kamery[1][2], cel = kamery[1][3], fov = 45 },
			{ t = 0.7501, poz = kamery[2][1], cel = kamery[2][3], fov = 46 },
			{ t = 1.25, poz = kamery[2][2], cel = kamery[2][3], fov = 45 },
			{ t = 1.2501, poz = kamery[3][1], cel = kamery[3][3], fov = 46 },
			{ t = 2.0, poz = kamery[3][2], cel = kamery[3][3], fov = 45 },
		},
		klatka = function(t: number)
			local i = if t < 0.75 then 1 elseif t < 1.25 then 2 else 3
			lv(t)
			local kier = potwory[i][3]
			local stoi = stan[i][1]
			k:ustaw(stoi, stoi + stan[i][2] * 5)
			ciosKota(k, t, tc[i])
			for j, p in potwory do
				trafiony(p[1], t - tc[j], p[3], true, 1.2)
				if j ~= i then
					p[1].hrp.CFrame = CF(0, -500, 0) -- w kadrze tylko potwór bieżącego cięcia
				end
				p[2](if j == i then t else -100)
				przezr(p[4], if j == i then 0 else 1)
			end
			local bu = -1
			for j = 1, 3 do
				local u = (t - tc[j]) / 0.16
				if u > 0 and u < 1 then
					bu = u
					local bb = A.scena():FindFirstChild("Blysk") :: BasePart?
					if bb then
						bb.CFrame = CF(stan[j][3] + V(0, zas.Y, 0))
					end
				end
			end
			bl(bu)
			-- pet kibicuje przy nodze kota od strony kamery: podskoki w rytm ciosów
			local h = abs(sin(t * math.pi * 2)) * 0.8
			pet:ustaw(stoi - kier * 1.1 + BOK[i] * U.pet11 + V(0, h, 0), w + kier * 4 + V(0, h, 0))
			pet:poza({
				LapaPrzodL = { 60 + 30 * sin(t * 20), 0, 0 },
				LapaPrzodP = { 60 - 30 * sin(t * 20), 0, 0 },
				UchoL = { 0, 0, 20 },
				UchoP = { 0, 0, -20 },
				Ogon = { 0, sin(t * 22) * 35, 0 },
			})
		end,
		zdarzenia = {
			{ t = 0.5, fn = function()
				isk.Parent.CFrame = CF(stan[1][3] + V(0, zas.Y, 0))
				isk:Emit(30)
			end },
			{ t = 1.0, fn = function()
				isk.Parent.CFrame = CF(stan[2][3] + V(0, zas.Y, 0))
				isk:Emit(30)
			end },
			{ t = 1.5, fn = function()
				isk.Parent.CFrame = CF(stan[3][3] + V(0, zas.Y, 0))
				isk:Emit(30)
			end },
		},
		wstrzasy = { { 0.5, 0.12, 0.15 }, { 1.0, 0.14, 0.15 }, { 1.5, 0.16, 0.15 } },
	}
end

-- Strażnik Gaju z gry (straznik_lasu, 14,5 studa) przed drugą bramą; głowa ok. 2,2 studa pod czubkiem
local function straznik(poz: Vector3, patrz: Vector3): any
	local p = potwor("straznik_lasu", poz, patrz)
	p.glowa = p.cf0.Position + V(0, p.nadKorzeniem - 2.2, 0)
	return p
end

-- 12 · 23,5–27,0 · cisza: poślizg, Strażnik ląduje (0,8 s), ryczy, kamera powoli wznosi się do jego twarzy
zrob[12] = function()
	local sp = P.straznik
	local stop = sp + V(-8.0, 0, 0)
	local k = kot(stop + V(-2.5, 0, 0), sp, "legenda")
	bron(k, "las_legenda_straznik")
	local tk = lvKota(k:czesc("Head"), 9, k.gora + 0.75)
	przezr(tk, 1)
	local stp = straznik(sp, stop)
	local cf0 = stp.cf0
	local ts = tabliczkaPotwora(stp, 10, false, 6.5)
	przezr(ts, 1)
	local glowaSt = stp.hrp
	local pet = A.nowy("Pet")
	pet.model:ScaleTo(0.55)
	pet.wys *= 0.55
	local glowaS = stp.glowa
	local _ = glowaSt
	local pyl = iskry(sp + V(0, 0.4, 0), Color3.fromRGB(230, 220, 200), 12)
	return {
		czas = 3.5,
		gladko = true,
		kamera = {
			{ t = 0, poz = stop + V(-5.0, 1.5, 8.0), cel = stop + V(3.5, 2.8, 0), fov = 50 },
			{ t = 1.0, poz = stop + V(-4.7, 1.6, 7.5), cel = stop + V(3.5, 3.2, 0), fov = 50 },
			{ t = 1.9, poz = stop + V(-3.6, 3.6, 1.8), cel = glowaS + V(0, -3.0, 0), fov = 46 },
			{ t = 2.8, poz = stop + V(-2.2, 5.0, 1.6), cel = glowaS, fov = 44 },
			{ t = 3.5, poz = stop + V(-2.0, 5.25, 1.5), cel = glowaS + V(0, 0.2, 0), fov = 43 },
		},
		klatka = function(t: number)
			-- poślizg 0–0,55 s
			local u = Film.wygladzWyjscie(przedz(t, 0, 0.55))
			local x = stop.X - 2.5 + 2.5 * u
			k:ustaw(V(x, stop.Y, stop.Z), sp)
			local miecz = g(przedz(t, 0.1, 0.6))
			local strach = g(przedz(t, 0.85, 1.25))
			local roz = 36 * (1 - 0.6 * strach)
			k:poza(A.dodaj(zycieKota(t, 0.5), {
				-- poślizg w rozkroku: nogi proste, stopy płasko; korzeń opuszczony z zapasem — podparcie stawia buty na ścieżce
				LowerTorso = { 0, 0, 0, -0.6 * (1 - strach * 0.6) },
				UpperTorso = { 16 * (1 - u) + 6 * strach, 0, 0 },
				LeftUpperLeg = { roz, 0, -8 },
				LeftFoot = { -roz, 0, 0 },
				RightUpperLeg = { -roz, 0, 8 },
				RightFoot = { roz, 0, 0 },
				RightUpperArm = { 40 + 120 * miecz, 0, 20 },
				RightLowerArm = { 20, 0, 0 },
				RightHand = { -60 * miecz, 0, 0 },
				LeftUpperArm = { 20, 0, -35 },
				Head = { 10 + 25 * strach, 0, 0 },
			}))
			-- Strażnik spada z nieba i uderza w ścieżkę w 0,8 s (z prędkością, bez zapadania się w ziemię — wstrząs robi resztę)
			local spad = clamp((0.8 - t) / 0.3, 0, 1)
			stp.hrp.CFrame = CF(0, 34 * (0.5 * spad + 0.5 * spad * spad), 0) * cf0
			-- klipy gry: w locie i przy lądowaniu spoczynek, potem ryk (2 s)
			if t < 1.15 then
				petla(stp, "idle", t)
			else
				stp.klipy:poza("ryk", math.min(t - 1.15, stp.dl("ryk") - 0.01))
			end
			-- pet chowa się za kota
			local pc = g(przedz(t, 0.9, 1.5))
			local pp = (stop + V(-0.8, 0, 2.4)):Lerp(stop + V(-1.4, 0, 0.6), pc)
			pet:ustaw(pp, if pc < 0.5 then sp else stop + V(-6, 0, 0))
			pet:poza({ UchoL = { 0, 0, 45 * pc }, UchoP = { 0, 0, -45 * pc }, Ogon = { 14 * pc, 0, 0 } })
			-- LV kota znika, zanim kamera uniesie się ku Strażnikowi (inaczej wisi ucięta przy krawędzi kadru)
			przezr(tk, clamp(1 - przedz(t, 0.5, 0.65) + przedz(t, 1.3, 1.5), 0, 1))
			przezr(ts, 1 - przedz(t, 2.4, 2.6))
		end,
		zdarzenia = { { t = 0.8, fn = function() pyl:Emit(60) end } },
		wstrzasy = { { 0.8, 0.5, 0.6 } },
	}
end

-- 13 · 27,0–29,5 · MEW: widok z wysokości Strażnika — mały kot na dole z uniesionym mieczem; oczy rosną, uszy kładą
-- się po sobie, miecz wypada z łapy i brzdęka o ścieżkę (1,08 s), łapy składają się na piersi, po policzku spływa kropla,
-- pet wygląda zza nogi; kamera powoli najeżdża na pyszczek; ciche „mew” w dymku (1,7 s)
zrob[13] = function()
	local sp = P.straznik
	local stop = sp + V(-8.0, 0, 0)
	local k = kot(stop, sp, "legenda")
	local miecz = bron(k, "las_legenda_straznik")
	local spaw = miecz:FindFirstChildOfClass("Weld") :: Weld
	local kosc = spaw.Part0 :: BasePart
	local oczy = oczyKota(k)
	local glowa = k:czesc("Head")
	-- Strażnika nie ma w kadrze: kamera patrzy z wysokości jego pyska
	local pet = A.nowy("Pet")
	pet.model:ScaleTo(0.55)
	pet.wys *= 0.55
	local hp = glowa.Position
	local kropla = blok(A.scena(), "Kropla", V(0.3, 0.46, 0.3), CF(0, -50, 0), "B4E2FF", Enum.Material.SmoothPlastic, Enum.PartType.Ball)
	local mew, mewT = dymek(glowa, "mew", 0.3, 1.7)
	przezr(mew, 1)
	local K = U.kam13
	local TD, TL, TM = 0.7, 1.08, 1.7 -- miecz wypada, miecz ląduje, „mew”
	-- miecz: chwyt uniesiony (ostrze w górę obok głowy), potem lot na ścieżkę przed kotem
	local RAMIE0 = { RightUpperArm = { 166, 0, 24 }, RightLowerArm = { 0, 0, 0 }, RightHand = { -180, 0, 0 } }
	k:poza(RAMIE0)
	local startM = fk(k, kosc.Name) * spaw.C0
	local sz = miecz.Size
	local plasko = if sz.Z <= sz.X then ANG(rad(90), 0, 0) else ANG(0, 0, rad(90))
	local lezyPoz = stop + V(U.miecz13[1], math.min(sz.X, sz.Z) / 2 + 0.04, U.miecz13[2])
	local lezy = CF(lezyPoz) * ANG(0, rad(U.miecz13[3]), 0) * plasko
	local pylM = kurz(lezyPoz + V(0, 0.15, 0), nil, 0.5)
	return {
		czas = 2.5,
		kamera = {
			{ t = 0, poz = hp + K[1], cel = hp + K[2], fov = K[5] },
			{ t = 0.5, poz = hp + K[1] * 0.97, cel = hp + K[2], fov = K[5] },
			{ t = 1.7, poz = hp + K[3], cel = hp + K[4], fov = K[6] },
			{ t = 2.5, poz = hp + K[3] * 0.96, cel = hp + K[4], fov = K[6] - 1 },
		},
		klatka = function(t: number)
			local uszy = g(przedz(t, 0.3, 0.8))
			local wielkie = g(przedz(t, 0.15, 0.5))
			local prosi = g(przedz(t, TD, TD + 0.7)) -- po upuszczeniu miecza łapy składają się na piersi
			local mw = g(przedz(t, TM, TM + 0.12)) * (1 - g(przedz(t, TM + 0.35, TM + 0.7)))
			local drz = sin(t * 46) * 0.9 * g(przedz(t, 0.5, 1.1)) -- drżenie
			k:przesun(CF(0, -0.12 * uszy, 0))
			k:poza(A.dodaj(zycieKota(t, 0.25), {
				Head = { 34 - 4 * uszy + 3 * mw, drz, 5 * mw },
				LeftEar = { 10 * uszy, 0, 58 * uszy },
				RightEar = { 10 * uszy, 0, -58 * uszy },
				RightUpperArm = { 166 - 108 * prosi + drz, 0, 24 - 44 * prosi },
				RightLowerArm = { 74 * prosi, 0, 0 },
				RightHand = { -180 + 180 * prosi, 0, 0 },
				UpperTorso = { 6 - 4 * uszy, drz * 0.5, 0 },
				LeftUpperArm = { 15 + 20 * uszy + 23 * prosi, 0, -20 + 12 * uszy + 28 * prosi },
				LeftLowerArm = { 50 * uszy + 24 * prosi, 0, 0 },
				LeftUpperLeg = { 0, 0, 4 * uszy },
				RightUpperLeg = { 0, 0, -4 * uszy },
				Tail = { -26 * uszy, drz * 3, 0 },
			}, ugiecie(18 * uszy)))
			oczy(mruganie(t, { 1.36 }), 1 + 0.38 * wielkie)
			-- miecz: do chwili TD w łapie, potem leci na ścieżkę, podskakuje i nieruchomieje
			if t < TD then
				spaw.Enabled = true
				miecz.Anchored = false
			else
				spaw.Enabled = false
				miecz.Anchored = true
				local u = clamp((t - TD) / (TL - TD), 0, 1)
				local pp = startM.Position:Lerp(lezyPoz, u)
				pp = V(pp.X, startM.Position.Y + (lezyPoz.Y - startM.Position.Y) * u * u, pp.Z)
				local po = math.max(t - TL, 0)
				local hop = if t > TL then 0.4 * abs(sin(po * 13)) * math.exp(-po * 6) else 0
				local kiw = if t > TL then rad(16) * sin(po * 26) * math.exp(-po * 6) else 0
				miecz.CFrame = CF(pp + V(0, hop, 0)) * startM.Rotation:Lerp(lezy.Rotation, g(u)) * ANG(kiw, 0, 0)
			end
			-- kropla potu spływa po policzku od strony kamery
			local uk = przedz(t, 0.8, 1.65)
			if uk > 0 and uk < 1 then
				kropla.CFrame = fk(k, "Head") * CF(U.kropla13[1], U.kropla13[2] - 0.9 * uk * uk, U.kropla13[3])
				kropla.Transparency = if uk > 0.8 then (uk - 0.8) / 0.2 else 0.05
			else
				kropla.Transparency = 1
			end
			-- pet wygląda zza nogi kota, uszy po sobie
			local wygl = g(przedz(t, 0.5, 1.0))
			pet:ustaw(stop + V(-1.5 + 0.35 * wygl, 0, 0.9 + 0.5 * wygl), sp)
			pet:poza({ UchoL = { 0, 0, 45 }, UchoP = { 0, 0, -45 }, Ogon = { 14, 0, 0 }, Glowa = { 10, 0, 8 * sin(t * 30) * 0.3 } })
			-- dymek „mew”
			local um = przedz(t, TM, TM + 0.16)
			przezr(mew, if t < TM then 1 else clamp((t - 2.3) / 0.2, 0, 1))
			mewT.off = fk(k, "Head").RightVector * U.mew13[1] + V(0, U.mew13[2] + 0.25 * wyj(przedz(t, TM, 2.5)), 0)
			mewT.r = 1.7 * (0.5 + 0.5 * back(um))
		end,
		zdarzenia = { { t = TL, fn = function() pylM:Emit(10) end } },
		wstrzasy = { { TL, 0.05, 0.15 } },
	}
end

-- 14 · 29,5–33,5 · plansza końcowa: otwarta brama o wschodzie, łańcuchy i kłódka na bruku; z lasu wypada kot w panice
-- (za nim pet) i przebiega obok kamery; logo i napisy nakłada montaż
zrob[14] = function()
	local brama = bramaA()
	local s = przywroc(brama)
	local ziemia = P.bruk
	otworz(brama, 1, 1)
	local klL = klodkaLezy(s, brama.Klodka.Size)
	brama.Klodka.CFrame = klL
	zrzucLancuchy(brama, 5, klL)
	-- klucz leży płasko tam, gdzie upadł w ujęciu 6 (obok toru ucieczki)
	local _, ustawKlucz, _, rozmKl = nowyKlucz()
	ustawKlucz(polozNa(CF(U.klucz14[1], 0, U.klucz14[2]) * ANG(0, rad(40), 0) * ANG(rad(90), 0, 0), rozmKl / 2,
		grunt(V(U.klucz14[1], P.bruk, U.klucz14[2])).Y))
	-- światło otwartej bramy: strojone na stanie po kilku sekundach (silnik dolicza światło stopniowo po przeskoku kamery)
	local lampa = blok(A.scena(), "SwiatloZaBrama", V(1, 1, 1), CF(70, ziemia + 5, 4800), "FFFFFF")
	lampa.Transparency = 1
	local l = Instance.new("PointLight")
	l.Color = Color3.fromRGB(255, 208, 140)
	l.Range = 46
	l.Brightness = U.swiatlo14[1]
	l.Parent = lampa
	local promienie = Lighting:FindFirstChild("FilmPromienie") :: SunRaysEffect?
	if promienie then
		promienie.Intensity = U.swiatlo14[2]
	end
	local poswiata = Lighting:FindFirstChild("FilmBloom") :: BloomEffect?
	if poswiata then
		poswiata.Intensity, poswiata.Threshold = U.swiatlo14[4], U.swiatlo14[5]
	end
	Lighting.ExposureCompensation = U.SWIATLA.swit.L.ExposureCompensation + U.swiatlo14[3]
	-- (bez świecących pyłków w bramie: przy pełnej jakości grafiki ich poświata zalewała cały kadr żółcią)
	-- uciekinierzy
	local k = kot(V(90, ziemia, 4800), V(40, ziemia, 4800), "legenda")
	local oczy = oczyKota(k)
	local pet = A.nowy("Pet")
	pet.model:ScaleTo(0.55)
	pet.wys *= 0.55
	local kurzB = kurz(V(60, ziemia + 0.2, 4800.8), nil, 0.9)
	local K = U.kam14
	local T = U.t14 -- { start biegu, koniec biegu }
	-- tor ucieczki: środkiem bramy (między leżącymi łańcuchami), za progiem łukiem obok kamery; po prawdziwym bruku
	local function tor(u: number): Vector3
		local x = 88 - 41 * u
		local z = 4800.15 + 19 * math.max(0, u - 0.6) ^ 2
		return V(x, gruntRuchu(x, z, ziemia), z)
	end
	return {
		czas = 4.0,
		kamera = {
			{ t = 0, poz = K[1], cel = K[2], fov = K[5] },
			{ t = 4.0, poz = K[3], cel = K[4], fov = K[5] },
		},
		klatka = function(t: number)
			local u = przedz(t, T[1], T[2])
			if u <= 0 or u >= 1 then
				k.korzen.CFrame = CF(0, -500, 0)
			else
				local p = tor(u)
				k:ustaw(p, tor(u + 0.05))
				local f = (t - T[1]) * 4.6
				local bieg = biegKota(f, 1)
				-- panika: łapy w górze, głowa zadarta, uszy po sobie
				bieg.RightUpperArm = { 168 + 14 * sin(f * 12.6), 0, 24 }
				bieg.LeftUpperArm = { 168 - 14 * sin(f * 12.6), 0, -24 }
				bieg.RightLowerArm = { 18, 0, 0 }
				bieg.LeftLowerArm = { 18, 0, 0 }
				bieg.Head = { 22, 0, 0 }
				k:poza(bieg)
				oczy(0, 1.4)
			end
			local up = przedz(t, T[1] + 0.28, T[2] + 0.34)
			if up <= 0 or up >= 1 then
				pet.korzen.CFrame = CF(0, -500, 0)
			else
				local p = tor(up) + V(0, 0, -0.5)
				pet:ustaw(p + V(0, abs(sin((t - T[1]) * 15)) * 0.8, 0), tor(up + 0.05) + V(0, 0, -0.5))
				pet:poza({ UchoL = { 0, 0, 50 }, UchoP = { 0, 0, -50 }, Ogon = { 40, 0, 0 },
					LapaPrzodL = { 60 * sin(t * 30), 0, 0 }, LapaPrzodP = { -60 * sin(t * 30), 0, 0 } })
			end
		end,
		zdarzenia = { { t = T[1] + (T[2] - T[1]) * 0.66, fn = function() kurzB:Emit(8) end } },
	}
end

function U.zrob(n: number): any
	A.wyczysc()
	table.clear(tabliczki)
	warstwaNapisow():ClearAllChildren()
	odkryj()
	swiatlo(SWIATLO_UJEC[n] or "swit")
	local u = zrob[n]()
	u.numer = n
	local k = u.klatka
	u.klatka = function(t: number)
		if k then
			k(t)
		end
		ustawTabliczki()
	end
	return u
end

function U.graj(n: number, skala: number?, przed: number?)
	Film.stop()
	Film.przesuniecie = 0
	local u = U.zrob(n)
	Film.graj(u, skala, przed)
	return u.czas
end

-- Stopklatka do sprawdzenia kadru bez nagrania: ujęcie n w chwili t
function U.stopklatka(n: number, t: number)
	Film.stop()
	local u = U.zrob(n)
	Film.przesuniecie = t
	Film.graj(u, 1e-6, 0)
	return u
end

-- pomocnicy dla innych filmów w tym samym miejscu (np. swiat/seria_kot/zrodla/UjeciaKot.luau): ci sami aktorzy,
-- światło, pozy i efekty, bez kopiowania kodu
U.pomoc = {
	przedz = przedz, g = g, wyj = wyj, wej = wej, back = back, imp = imp, drg = drg, odbij = odbij, stopT = stopT,
	swiatlo = swiatlo, blok = blok, model = model, bron = bron, iskry = iskry, blysk = blysk,
	warstwaNapisow = warstwaNapisow, tabliczka = tabliczka, plakietka = plakietka, przezr = przezr, dymek = dymek,
	punkt = punkt, liczba = liczba, napisPrzezr = napisPrzezr, lvKota = lvKota, ustawTabliczki = ustawTabliczki,
	tabliczki = tabliczki, grunt = grunt, gruntStop = gruntStop, gruntRuchu = gruntRuchu, dolBryly = dolBryly,
	kot = kot, fk = fk, oczyKota = oczyKota, mruganie = mruganie, zycieKota = zycieKota, biegKota = biegKota,
	chodKota = chodKota, ugiecie = ugiecie, zamknijOczy = zamknijOczy, zetki = zetki, chrapanie = chrapanie,
	bramaA = bramaA, stan = stan, przywroc = przywroc, otworz = otworz, zrzucLancuchy = zrzucLancuchy,
	potwor = potwor, petla = petla, trafiony = trafiony, straznik = straznik, gwiazdka = gwiazdka, kurz = kurz,
	schowaj = schowaj, odkryj = odkryj, atakGry = atakGry, ciosKota = ciosKota, zasiegCiosu = zasiegCiosu,
	stanowiskoCiosu = stanowiskoCiosu,
}

local _ = Lighting
return U
