--!nonstrict
-- Kocia armia: wszystko, co wybucha, sypie się i świeci. Pule obiektów, jeden krok na klatkę.
local Zas = require(script.Parent.Zasoby) :: any
local M = require(script.Parent.Modele)
local E = {}
local sin, cos, pi, rnd, max, min, floor = math.sin, math.cos, math.pi, math.random, math.max, math.min, math.floor
local V3 = Vector3.new

local baza = Instance.new("Part")
baza.Name, baza.Anchored, baza.CanCollide, baza.CanQuery, baza.CanTouch, baza.Transparency, baza.Size = "ArmiaEfekty", true, false, false, false, 1, V3(1, 1, 1)
baza.CFrame = CFrame.new(0, 0, 0)
baza.Parent = workspace
E.baza = baza

------------------------------------------------------------------ cząstki
local function ns(...)
	local a, l = { ... }, {}
	for i = 1, #a, 2 do table.insert(l, NumberSequenceKeypoint.new(a[i], a[i + 1])) end
	return NumberSequence.new(l)
end
local function kol(...)
	local a, l = { ... }, {}
	for i, h in a do l[i] = ColorSequenceKeypoint.new(if #a == 1 then 0 else (i - 1) / (#a - 1), Color3.fromHex(h)) end
	if #a == 1 then l[2] = ColorSequenceKeypoint.new(1, Color3.fromHex(a[1])) end
	return ColorSequence.new(l)
end
local NR = NumberRange.new
local ZNIKA = ns(0, 0, 0.6, 0.1, 1, 1)
local WZORY = {
	kurz = { { "dym", 7, { Size = ns(0, 1.1, 1, 3), Lifetime = NR(0.35, 0.6), Speed = NR(5, 11), SpreadAngle = Vector2.new(75, 75), Color = kol("#F4DFC4", "#D9B48C"), Transparency = ns(0, 0.25, 1, 1), Drag = 5, Rotation = NR(0, 360), Acceleration = V3(0, 4, 0) } } },
	dym = { { "dym", 9, { Size = ns(0, 1.6, 1, 5), Lifetime = NR(0.7, 1.3), Speed = NR(3, 9), SpreadAngle = Vector2.new(60, 60), Color = kol("#6B5A74", "#3B2F45"), Transparency = ns(0, 0.25, 1, 1), Drag = 3, Rotation = NR(0, 360), RotSpeed = NR(-60, 60), Acceleration = V3(0, 9, 0) } } },
	trafienie = {
		{ "bum", 1, { Size = ns(0, 1.6, 0.35, 4, 1, 4.4), Lifetime = NR(0.13, 0.17), Speed = NR(0, 0), Color = kol("#FFFFFF", "#FFE46B"), Transparency = ns(0, 0, 0.6, 0.1, 1, 1), Rotation = NR(0, 360), LightEmission = 0.7, ZOffset = 2 } },
		{ "iskra", 5, { Size = ns(0, 0.9, 1, 0), Lifetime = NR(0.2, 0.4), Speed = NR(16, 30), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFF6C9", "#FF9A3D"), Drag = 4, LightEmission = 0.8, Rotation = NR(0, 360) } },
	},
	wybuch = {
		{ "bum", 1, { Size = ns(0, 4, 0.3, 11, 1, 12.5), Lifetime = NR(0.2, 0.24), Speed = NR(0, 0), Color = kol("#FFFFFF", "#FFC23D"), Transparency = ns(0, 0, 0.55, 0.1, 1, 1), Rotation = NR(0, 360), LightEmission = 0.8, ZOffset = 3 } },
		{ "iskra", 22, { Size = ns(0, 1.7, 1, 0), Lifetime = NR(0.4, 0.85), Speed = NR(24, 52), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFF3B0", "#FF6A3D"), Drag = 3, LightEmission = 0.8, Rotation = NR(0, 360), Acceleration = V3(0, -30, 0) } },
		{ "dym", 9, { Size = ns(0, 3, 1, 8), Lifetime = NR(0.6, 1.1), Speed = NR(8, 18), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFE2C2", "#A98AA6"), Transparency = ns(0, 0.15, 1, 1), Drag = 5, Rotation = NR(0, 360) } },
	},
	woda = {
		{ "banka", 8, { Size = ns(0, 0.9, 1, 0.1), Lifetime = NR(0.3, 0.55), Speed = NR(10, 20), SpreadAngle = Vector2.new(75, 75), Color = kol("#DDF6FF", "#5CC4FF"), Transparency = ZNIKA, Acceleration = V3(0, -50, 0), LightEmission = 0.2 } },
		{ "dym", 2, { Size = ns(0, 1, 1, 3.2), Lifetime = NR(0.25, 0.35), Speed = NR(1, 3), Color = kol("#CFF1FF"), Transparency = ns(0, 0.4, 1, 1) } },
	},
	deszcz = { { "banka", 5, { Size = ns(0, 0.5, 1, 0.35), Lifetime = NR(0.3, 0.36), Speed = NR(36, 44), SpreadAngle = Vector2.new(7, 7), Color = kol("#DDF6FF", "#5CC4FF"), Transparency = ZNIKA, LightEmission = 0.25 } } },
	krople = { { "banka", 2, { Size = ns(0, 0.5, 0.3, 1.5, 1, 1.1), Lifetime = NR(0.5, 0.8), Speed = NR(0, 1), SpreadAngle = Vector2.new(40, 40), Color = kol("#FFC83D"), Transparency = ns(0, 0, 0.8, 0.05, 1, 1), Acceleration = V3(0, -9, 0), LightEmission = 0.1 } } },
	konfetti = { { "gwiazda", 9, { Size = ns(0, 0.6, 0.8, 0.5, 1, 0), Lifetime = NR(0.9, 1.6), Speed = NR(16, 34), SpreadAngle = Vector2.new(60, 60), Color = kol("#FFFFFF"), Drag = 2.5, RotSpeed = NR(-400, 400), Rotation = NR(0, 360), Acceleration = V3(0, -20, 0), LightEmission = 0.2 } } },
	banki = { { "banka", 3, { Size = ns(0, 0.2, 0.3, 1, 0.92, 1.35, 1, 0), Lifetime = NR(1.1, 2.1), Speed = NR(1.5, 4), SpreadAngle = Vector2.new(50, 50), Color = kol("#FFFFFF", "#BFF1FF"), Transparency = ns(0, 0.15, 0.9, 0.3, 1, 1), Acceleration = V3(0, 2.2, 0), LightEmission = 0.3 } } },
	mydlo = { { "banka", 11, { Size = ns(0, 1.2, 1, 0.15), Lifetime = NR(0.3, 0.6), Speed = NR(9, 20), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFFFFF", "#8FE8FF"), Transparency = ZNIKA, Drag = 3, LightEmission = 0.4 } }, { "krag", 1, { Size = ns(0, 2, 1, 7), Lifetime = NR(0.2, 0.22), Speed = NR(0, 0), Color = kol("#E6FBFF"), Transparency = ns(0, 0.2, 1, 1), LightEmission = 0.5, ZOffset = 1 } } },
	para = { { "dym", 12, { Size = ns(0, 2.5, 1, 9), Lifetime = NR(0.7, 1.2), Speed = NR(12, 24), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFFFFF", "#E4DDF2"), Transparency = ns(0, 0.3, 1, 1), Drag = 3, Rotation = NR(0, 360), RotSpeed = NR(-40, 40), Acceleration = V3(0, 8, 0) } } },
	leczenie = { { "serce", 5, { Size = ns(0, 0.4, 0.3, 1.2, 1, 0.5), Lifetime = NR(0.6, 1), Speed = NR(3, 6), SpreadAngle = Vector2.new(40, 40), Color = kol("#8CFFB0", "#3DDC78"), Transparency = ZNIKA, Acceleration = V3(0, 5, 0), LightEmission = 0.3 } } },
	gwiazdki = { { "gwiazda", 3, { Size = ns(0, 0.3, 0.3, 1, 1, 0), Lifetime = NR(0.5, 0.8), Speed = NR(3, 6), SpreadAngle = Vector2.new(70, 70), Color = kol("#FFE46B"), Transparency = ZNIKA, RotSpeed = NR(-200, 200), LightEmission = 0.4 } } },
	magia = {
		{ "blask", 2, { Size = ns(0, 2, 0.4, 7, 1, 8), Lifetime = NR(0.22, 0.3), Speed = NR(0, 0), Color = kol("#E9C9FF", "#9A4DFF"), Transparency = ns(0, 0.2, 1, 1), LightEmission = 1, ZOffset = 1 } },
		{ "iskra", 10, { Size = ns(0, 1.2, 1, 0), Lifetime = NR(0.3, 0.6), Speed = NR(12, 26), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFFFFF", "#C77BFF"), Drag = 4, LightEmission = 1, Rotation = NR(0, 360) } },
	},
	ogien = { { "dym", 14, { Size = ns(0, 1.2, 0.5, 4, 1, 1.4), Lifetime = NR(0.35, 0.65), Speed = NR(24, 40), SpreadAngle = Vector2.new(16, 16), Color = kol("#FFF3A6", "#FF8A2B", "#B8261C"), Transparency = ns(0, 0.1, 0.7, 0.4, 1, 1), Drag = 2, Rotation = NR(0, 360), LightEmission = 0.7 } } },
	lawa = { { "iskra", 26, { Size = ns(0, 2.4, 1, 0.4), Lifetime = NR(0.8, 1.4), Speed = NR(34, 60), SpreadAngle = Vector2.new(34, 34), Color = kol("#FFF3A6", "#FF6A1F", "#B8261C"), Acceleration = V3(0, -80, 0), LightEmission = 0.8, Rotation = NR(0, 360), RotSpeed = NR(-200, 200) } }, { "dym", 7, { Size = ns(0, 3, 1, 9), Lifetime = NR(0.8, 1.4), Speed = NR(10, 20), SpreadAngle = Vector2.new(30, 30), Color = kol("#5A4152"), Transparency = ns(0, 0.3, 1, 1), Drag = 2, Rotation = NR(0, 360) } } },
	swiatlo = { { "promienie", 1, { Size = ns(0, 6, 1, 26), Lifetime = NR(0.6, 0.7), Speed = NR(0, 0), Color = kol("#FFF3B0"), Transparency = ns(0, 0.35, 1, 1), LightEmission = 1, RotSpeed = NR(40, 60) } }, { "iskra", 14, { Size = ns(0, 1, 1, 0), Lifetime = NR(0.6, 1), Speed = NR(8, 22), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFFFFF", "#FFD85C"), Drag = 3, LightEmission = 1 } } },
	pop = { { "gwiazda", 6, { Size = ns(0, 1.1, 1, 0), Lifetime = NR(0.3, 0.5), Speed = NR(12, 22), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFFFFF", "#FFE46B"), Drag = 4, RotSpeed = NR(-300, 300) } }, { "dym", 4, { Size = ns(0, 1.2, 1, 3.6), Lifetime = NR(0.25, 0.4), Speed = NR(4, 9), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFFFFF"), Transparency = ns(0, 0.2, 1, 1), Drag = 5, Rotation = NR(0, 360) } } },
	pazur = { { "pazur", 1, { Size = ns(0, 3.2, 0.4, 5.6, 1, 6), Lifetime = NR(0.16, 0.18), Speed = NR(0, 0), Color = kol("#FFFFFF"), Transparency = ns(0, 0, 0.5, 0.15, 1, 1), Rotation = NR(-25, 25), LightEmission = 0.6, ZOffset = 3 } } },
	zloto = { { "iskra", 9, { Size = ns(0, 0.9, 1, 0), Lifetime = NR(0.5, 0.9), Speed = NR(5, 12), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFF6C9", "#FFC23D"), Drag = 2, LightEmission = 1, RotSpeed = NR(-120, 120) } } },
	ssanie = { { "smuga", 5, { Size = ns(0, 2.4, 1, 0.8), Lifetime = NR(0.4, 0.5), Speed = NR(70, 90), SpreadAngle = Vector2.new(4, 4), Color = kol("#FFFFFF", "#E8D6FF"), Transparency = ns(0, 1, 0.3, 0.45, 1, 1), LightEmission = 0.5, Orientation = Enum.ParticleOrientation.VelocityParallel } } },
	gwiazdozbior = { { "gwiazda", 30, { Size = ns(0, 0.4, 0.2, 2.2, 1, 0), Lifetime = NR(0.9, 1.7), Speed = NR(20, 46), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFFFFF"), Drag = 2, RotSpeed = NR(-240, 240), LightEmission = 0.6, Acceleration = V3(0, -16, 0) } } },
	fala = { { "krag", 1, { Size = ns(0, 1, 1, 20), Lifetime = NR(0.38, 0.4), Speed = NR(0.02, 0.02), Color = kol("#FFFFFF"), Transparency = ns(0, 0.1, 0.5, 0.35, 1, 1), LightEmission = 0.5, Orientation = Enum.ParticleOrientation.VelocityPerpendicular } } },
	pylek = { { "blask", 2, { Size = ns(0, 0.1, 0.2, 0.75, 0.8, 0.6, 1, 0), Lifetime = NR(2.6, 4.4), Speed = NR(0.8, 2.6), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFF8C9", "#FFE08A"), Transparency = ns(0, 1, 0.15, 0.15, 0.8, 0.3, 1, 1), Acceleration = V3(0.5, 0.35, 0), LightEmission = 0.7 } } },
	platki = { { "serce", 2, { Size = ns(0, 0.1, 0.15, 0.85, 0.9, 0.75, 1, 0), Lifetime = NR(2.6, 4), Speed = NR(1, 3), SpreadAngle = Vector2.new(180, 180), Color = kol("#FFD3E4", "#FF9CC6"), Transparency = ns(0, 0.1, 0.85, 0.2, 1, 1), Acceleration = V3(0.7, -1.7, 0), Rotation = NR(0, 360), RotSpeed = NR(-90, 90) } } },
	serca = { { "serce", 4, { Size = ns(0, 0.3, 0.3, 1.1, 1, 0.3), Lifetime = NR(0.7, 1.2), Speed = NR(2, 5), SpreadAngle = Vector2.new(35, 35), Color = kol("#FF7FA8"), Transparency = ZNIKA, Acceleration = V3(0, 3, 0) } } },
}
local pule = {}
local POJ = 9
local function wPuli(nazwa)
	local p = pule[nazwa]
	if not p then
		p = { i = 0 }
		for i = 1, POJ do
			local a = Instance.new("Attachment")
			a.Name = nazwa
			local l = {}
			for j, w in WZORY[nazwa] do
				local e = Instance.new("ParticleEmitter")
				e.Enabled, e.Rate, e.Texture = false, 0, Zas.cz[w[1]] or ""
				e.EmissionDirection = Enum.NormalId.Top
				for k, v in w[3] do (e :: any)[k] = v end
				e.Parent = a
				l[j] = { e = e, n = w[2], size = w[3].Size, kolor = w[3].Color, sk = 1 }
			end
			a.Parent = baza
			p[i] = { a = a, l = l }
		end
		pule[nazwa] = p
	end
	p.i = p.i % POJ + 1
	return p[p.i]
end
local function razy(s: NumberSequence, m: number)
	local l = {}
	for i, k in s.Keypoints do l[i] = NumberSequenceKeypoint.new(k.Time, k.Value * m, k.Envelope * m) end
	return NumberSequence.new(l)
end
E.jakosc = 1 -- telefon: mniej cząstek
-- o: skala, kolor (Color3), kier (CFrame), ile (mnożnik)
function E.pyl(nazwa: string, poz: Vector3, o)
	local x = wPuli(nazwa)
	x.a.WorldCFrame = if o and o.kier then CFrame.lookAt(poz, poz + o.kier) * CFrame.Angles(-pi / 2, 0, 0) else CFrame.new(poz)
	local sk = o and o.skala or 1
	for _, q in x.l do
		if q.sk ~= sk then q.sk = sk; q.e.Size = if sk == 1 then q.size else razy(q.size, sk) end
		if o and o.kolor then q.e.Color = ColorSequence.new(o.kolor); q.kz = true elseif q.kz then q.e.Color = q.kolor; q.kz = false end
		q.e:Emit(max(1, floor(q.n * E.jakosc * (o and o.ile or 1) + 0.5)))
	end
end

------------------------------------------------------------------ napisy w świecie: obrażenia i „SMASH!”
local napisy, wolneN = {}, {}
local function nowyNapis()
	local a = Instance.new("Attachment")
	a.Parent = baza
	local b = Instance.new("BillboardGui")
	b.Adornee, b.AlwaysOnTop, b.LightInfluence, b.Size, b.ResetOnSpawn = a, true, 0, UDim2.fromOffset(460, 130), false
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency, t.Size, t.FontFace, t.TextSize, t.AnchorPoint, t.Position = 1, UDim2.fromScale(1, 1), Zas.czcionka, 40, Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	local s = Instance.new("UIStroke")
	s.Thickness, s.Color, s.LineJoinMode = 3, Color3.fromHex("#2A1633"), Enum.LineJoinMode.Round
	s.Parent = t
	local u = Instance.new("UIScale")
	u.Parent = t
	t.Parent = b
	b.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	return { a = a, b = b, t = t, s = s, u = u }
end
-- słowa (KNOCKOUT!, MEGA CAT!) mają wagę i na ekranie stoi zawsze jedno: ważniejsze zdmuchuje mniej ważne, a to samo słowo nie wraca od razu.
-- waga: 1 żart, 2 zwykłe, 3 ważne, 4 MEGA, 5 boss. Dopóki wisi baner albo wielki napis (E.cisza ustawia Hud), przechodzą tylko 5.
-- Liczby obrażeń wagi nie mają i nie czekają.
local slowo, kiedy = nil :: any, {} :: { [string]: number }
E.cisza = 0
E.szept = 0 -- dopóki wisi komunikat, przechodzą tylko ważne słowa (4 i 5)
local function wpusc(txt: string, w: number): boolean
	local t = os.clock()
	if w < 4 and t < E.szept then return false end
	if w < 5 and (t < E.cisza or t - (kiedy[txt] or -99) < (if w < 4 then 6 else 4)) then return false end
	if slowo then
		if t < slowo.kon then
			if w <= slowo.w then return false end
			slowo.n.t0 = max(slowo.n.t0, slowo.n.czas * 0.82)
		elseif w < 4 and t < slowo.kon + 0.45 then return false end
	end
	kiedy[txt] = t
	return true
end
-- napis z dalekiego końca toru wchodził pod pasek bossa, a słowo kota tuż przy kamerze na karty i ATTACK:
-- przesuwamy go w wolne miejsce ekranu, w tej samej odległości od kamery (bok = najdalej jak na boki: 0 lewo, 1 prawo)
local function wPasie(poz: Vector3, gora: number, dol: number, lewo: number?, prawo: number?): Vector3
	local kam = workspace.CurrentCamera
	local e, widac = kam:WorldToViewportPoint(poz)
	if e.Z < 1 or not (widac or lewo) then return poz end
	local v = kam.ViewportSize
	local x, y = math.clamp(e.X, (lewo or 0.08) * v.X, (prawo or 0.92) * v.X), math.clamp(e.Y, gora * v.Y, dol * v.Y)
	if x == e.X and y == e.Y then return poz end
	local j = 2 * e.Z * math.tan(math.rad(kam.FieldOfView / 2)) / v.Y
	return poz + kam.CFrame.RightVector * ((x - e.X) * j) - kam.CFrame.UpVector * ((y - e.Y) * j)
end
-- wielkości podajemy dla telefonu; na większym ekranie napisy rosną razem z całym interfejsem (ten sam wzór co U.skala)
local function naEkran(): number
	local v = workspace.CurrentCamera.ViewportSize
	return math.clamp(min(v.Y / 560, v.X / 1000), 0.5, 1.7) / 0.7
end
-- o: kolor, wielkosc, czas, wznos, obrys, waga, gora (najwyżej jak na ekranie: 0 góra, 1 dół)
function E.napis(poz: Vector3, txt: string, o)
	o = o or {}
	if #napisy > 34 or (o.waga and not wpusc(txt, o.waga)) then return end
	local n = table.remove(wolneN) or nowyNapis()
	-- piętra: liczby wież pod paskiem bossa, słowa niżej, nad kotami; tylko boss (5) mówi z góry
	local slowko = E.podPaskiem and o.waga ~= nil and o.waga < 5
	if slowko then poz = wPasie(poz, 0.5, 0.57, 0.2, 0.66) elseif E.podPaskiem or o.gora then poz = wPasie(poz, o.gora or 0.29, 9) end
	n.a.WorldPosition = poz
	local r = naEkran()
	local roz = (o.wielkosc or 26) * r
	if #txt > 7 then roz = min(roz, workspace.CurrentCamera.ViewportSize.X * 0.5 / (#txt * 0.6)) end -- długie słowo mieści się na telefonie
	n.t.Text, n.t.TextColor3, n.t.TextSize = txt, o.kolor or Color3.new(1, 1, 1), min(100, roz)
	n.s.Color, n.s.Thickness = o.obrys or Color3.fromHex("#2A1633"), max(2, (o.wielkosc or 26) / 11 * r)
	n.b.Size = UDim2.fromOffset(460 * r, 130 * r)
	n.t.TextTransparency, n.s.Transparency = 0, 0
	n.t.Rotation = o.obrot or (rnd() * 14 - 7)
	n.poz, n.t0, n.czas, n.wznos, n.wx = poz, 0, o.czas or 0.75, if slowko then 1.5 else o.wznos or 5, (rnd() - 0.5) * 3
	n.b.Enabled = true
	n.czyj = nil
	table.insert(napisy, n)
	if o.waga then slowo = { n = n, w = o.waga, kon = os.clock() + n.czas } end
	return n
end

-- koniec walki: wiszące liczby i słowa szybko gasną, żeby nie zasłaniały finału
function E.bezNapisow() for _, n in napisy do n.t0 = max(n.t0, n.czas * 0.72) end end
-- jedna liczba na cel: przy kolejnych ciosach rośnie w miejscu, a odpływa, gdy ciosy ustaną (zamiast deszczu liczb zakrywającego koty)
-- pas = gdzie wisi pasek życia: liczba staje nad nim, a gdy z bliska brakuje tam miejsca, to pod nim, nigdy na nim
function E.licznik(x, poz: Vector3, ile: number, tekst: (number) -> string, kolor: Color3, wielkosc: number, gora: number?, pas: Vector3?)
	local n = x.napis
	local g = gora or 0.39
	if pas then
		local kam = workspace.CurrentCamera
		local v = kam.ViewportSize.Y
		if kam:WorldToViewportPoint(poz).Y < g * v then g = max(g, kam:WorldToViewportPoint(pas).Y / v + 0.068) end
	end
	if n and n.czyj == x then
		n.poz = wPasie(poz, g, 9) -- kamera jedzie za armią, więc piętro liczymy przy każdym ciosie od nowa
		x.razem += ile
		x.serii += 1
		n.t0 = 0
		n.t.Text, n.t.TextColor3 = tekst(x.razem), kolor
		n.t.TextSize = min(100, (wielkosc + min(6, x.serii)) * naEkran())
		return
	end
	x.razem, x.serii = ile, 0
	n = E.napis(poz, tekst(ile), { kolor = kolor, wielkosc = wielkosc, czas = 1, wznos = 0, obrot = rnd() * 8 - 4, gora = g })
	if n then n.czyj, n.wx = x, 0 end
	x.napis = n
end

------------------------------------------------------------------ odłamki: kawałki wież, polegli, rybki
local odl, listaP, listaC = {}, {}, {}
E.listaP, E.listaC = listaP, listaC -- wspólne listy zbiorczego przesuwania (opróżnia Start)
-- o: v, av, czas, ziemia, bez (nie niszcz, tylko koniec), zostan, dym
function E.odlamek(czesci, cf: CFrame, o)
	table.insert(odl, { cz = czesci, cf = cf, v = o.v or V3(rnd() * 20 - 10, 26, rnd() * 20 - 10), av = o.av or V3(rnd() * 12 - 6, rnd() * 12 - 6, rnd() * 12 - 6), t = 0, czas = o.czas or 1.1, ziemia = o.ziemia or 0.6, koniec = o.koniec, g = o.g or -78, zmniejsz = o.zmniejsz ~= false })
end

-- rybki: wyskakują z wieży i lecą do kota gracza
local rybki, wolneR = {}, {}
function E.rybki(poz: Vector3, ile: number, cel: () -> Vector3?, co: (() -> ())?)
	local d = M.dane.rzeczy.ryba.cz.Rzecz
	for i = 1, ile do
		if #rybki > 40 then break end
		local p = table.remove(wolneR) or M.czesc(d, nil, 1.15, workspace)
		p.CastShadow = false
		local k = rnd() * pi * 2
		table.insert(rybki, { p = p, poz = poz + V3(0, 2, 0), v = V3(cos(k) * (8 + rnd() * 14), 26 + rnd() * 16, sin(k) * (8 + rnd() * 14)), t = -i * 0.02, o = rnd() * 6, cel = cel, co = co })
	end
end

------------------------------------------------------------------ pociski
local pociski = {}
-- siatka z rzeczy (p_woda, p_tost…), lot po łuku. o: luk, skala, obrot, koniec, slad, celFn
function E.pocisk(id: string, od: Vector3, doo: Vector3, lot: number, o)
	o = o or {}
	local cz = (M.dane.rzeczy[id] or M.dane.rzeczy.p_kurz).cz
	local p = M.czesc(cz.Rzecz_szklo or cz.Rzecz, nil, o.skala or 1, workspace)
	if cz.Rzecz_szklo then p.Transparency, p.Color = 0.3, Color3.fromHex("#8FD8FF") end
	p.CastShadow = false
	table.insert(pociski, { p = p, od = od, doo = doo, t = 0, lot = max(0.05, lot), luk = o.luk or 0, obrot = o.obrot or 0, koniec = o.koniec, slad = o.slad, sl = 0, cel = o.cel, osc = o.os or V3(1, 0, 0), przod = o.przod })
end

------------------------------------------------------------------ czerwone koło: tu zaraz coś spadnie
local znaki, wolneZ = {}, {}
function E.znak(poz: Vector3, r: number, czas: number, kolor: Color3?)
	local z = table.remove(wolneZ)
	if not z then
		z = Instance.new("Part")
		z.Shape, z.Anchored, z.CanCollide, z.CanQuery, z.CanTouch, z.CastShadow, z.Material = Enum.PartType.Cylinder, true, false, false, false, false, Enum.Material.Neon
	end
	z.Color = kolor or Color3.fromHex("#FF3B4E")
	z.CFrame = CFrame.new(poz.X, if poz.Y > 100 then poz.Y + 0.1 else 0.37, poz.Z) * CFrame.Angles(0, 0, pi / 2)
	z.Parent = workspace
	table.insert(znaki, { p = z, r = r, t = 0, czas = czas })
end

------------------------------------------------------------------ promień lasera i kropka
local promienie, wolneP = {}, {}
function E.promien(id, od: () -> Vector3?, doo: () -> Vector3?, czas: number, grube: number?, kolor: Color3?)
	if kolor and #promienie > 22 then return end -- tłum robotów i słoneczników: najwyżej tyle promieni naraz
	local barwa = kolor or Color3.fromHex("#FF2E4C")
	local wolny = table.remove(wolneP)
	if wolny then
		local p, k, r = wolny.p, wolny.k, wolny.r
		p.Color, k.Color, p.Transparency = barwa, barwa, if grube then 0.45 else 0.25
		p.Parent, k.Parent = workspace, workspace
		r.Parent = if grube then workspace else nil
		table.insert(promienie, { p = p, k = k, r = if grube then r else nil, r0 = r, g = grube or 1, od = od, doo = doo, t = 0, czas = czas })
		return
	end
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Material, p.Color, p.Transparency = true, false, false, false, false, Enum.Material.Neon, barwa, 0.25
	p.Size = V3(0.22, 0.22, 1)
	p.Parent = workspace
	local k = Instance.new("Part")
	k.Shape, k.Anchored, k.CanCollide, k.CanQuery, k.CanTouch, k.CastShadow, k.Material, k.Color = Enum.PartType.Ball, true, false, false, false, false, Enum.Material.Neon, barwa
	k.Size = V3(1.6, 1.6, 1.6)
	k.Parent = workspace
	-- bialy srodek: tylko przy grubym promieniu (laser z polki)
	local r = p:Clone()
	r.Color, r.Transparency = Color3.new(1, 1, 1), 0.05
	if grube then
		r.Parent = workspace
		p.Transparency = 0.45
	end
	table.insert(promienie, { p = p, k = k, r = if grube then r else nil, r0 = r, g = grube or 1, od = od, doo = doo, t = 0, czas = czas })
end

------------------------------------------------------------------ krok
E.czas = 0
function E.krok(dt: number)
	E.czas += dt
	for i = #napisy, 1, -1 do
		local n = napisy[i]
		n.t0 += dt
		local u = n.t0 / n.czas
		if u >= 1 then
			n.b.Enabled = false
			n.czyj = nil
			table.insert(wolneN, n)
			napisy[i] = napisy[#napisy]
			napisy[#napisy] = nil
		else
			local w = 1 - (1 - u) ^ 3
			n.a.WorldPosition = n.poz + V3(n.wx * w, n.wznos * w, 0)
			n.u.Scale = if n.czyj then 1 + 0.28 * max(0, 1 - n.t0 / 0.15) elseif n.t0 < 0.09 then 0.4 + n.t0 / 0.09 * 1.05 elseif n.t0 < 0.18 then 1.45 - (n.t0 - 0.09) / 0.09 * 0.45 else 1
			local z = max(0, (u - 0.65) / 0.35)
			n.t.TextTransparency, n.s.Transparency = z, z
		end
	end
	local kam = workspace.CurrentCamera.CFrame.Position
	for i = #odl, 1, -1 do
		local q = odl[i]
		q.t += dt
		if q.t >= q.czas then
			odl[i] = odl[#odl]
			odl[#odl] = nil
			if q.koniec then q.koniec(q) else for _, c in q.cz do c.p:Destroy() end end
		else
			q.v += V3(0, q.g * dt, 0)
			local poz = q.cf.Position + q.v * dt
			if poz.Y < q.ziemia and q.v.Y < 0 then
				poz = V3(poz.X, q.ziemia, poz.Z)
				q.v = V3(q.v.X * 0.6, -q.v.Y * 0.38, q.v.Z * 0.6)
				q.av *= 0.6
			end
			q.cf = CFrame.new(poz) * CFrame.Angles(q.av.X * dt, q.av.Y * dt, q.av.Z * dt) * q.cf.Rotation
			local z = if q.zmniejsz then min(1, (q.czas - q.t) / 0.28) else 1
			-- odłamek tuż przed kamerą robi się przezroczysty, żeby nie zasłonił napisu ani kota
			local bl = math.clamp((16 - (poz - kam).Magnitude) / 6, 0, 1)
			if bl ~= (q.bl or 0) then
				q.bl = bl
				for _, c in q.cz do c.p.LocalTransparencyModifier = bl end
			end
			for _, c in q.cz do
				if z < 1 then
					c.s0 = c.s0 or c.p.Size
					c.p.Size = c.s0 * max(z, 0.03)
				end
				table.insert(listaP, c.p)
				table.insert(listaC, q.cf * (if z < 1 then c.off.Rotation + c.off.Position * z else c.off))
			end
		end
	end
	for i = #rybki, 1, -1 do
		local r = rybki[i]
		r.t += dt
		local cel = r.cel()
		if r.t > 0.5 and cel then
			local d = cel + V3(0, 2, 0) - r.poz
			local o = d.Magnitude
			local pr = 40 + (r.t - 0.5) * 190
			if o < pr * dt + 1.2 then
				r.p.CFrame = CFrame.new(0, -60, 0)
				table.insert(wolneR, r.p)
				rybki[i] = rybki[#rybki]
				rybki[#rybki] = nil
				if r.co then r.co() end
				continue
			end
			r.poz += d / o * pr * dt
		elseif r.t > 2.5 then
			r.p.CFrame = CFrame.new(0, -60, 0)
			table.insert(wolneR, r.p)
			rybki[i] = rybki[#rybki]
			rybki[#rybki] = nil
			continue
		else
			r.v += V3(0, -80 * dt, 0)
			r.poz += r.v * dt
			if r.poz.Y < 1.2 and r.v.Y < 0 then r.poz = V3(r.poz.X, 1.2, r.poz.Z); r.v = V3(r.v.X * 0.7, -r.v.Y * 0.45, r.v.Z * 0.7) end
		end
		table.insert(listaP, r.p)
		table.insert(listaC, CFrame.new(r.poz) * CFrame.Angles(0, E.czas * 7 + r.o, 0))
	end
	for i = #pociski, 1, -1 do
		local q = pociski[i]
		q.t += dt
		local u = q.t / q.lot
		if u >= 1 then
			pociski[i] = pociski[#pociski]
			pociski[#pociski] = nil
			q.p:Destroy()
			if q.koniec then q.koniec(q.doo) end
		else
			if q.cel then local c = q.cel(); if c then q.doo = c end end
			local a = q.od:Lerp(q.doo, u) + V3(0, sin(u * pi) * q.luk, 0)
			local cf
			if q.przod then
				local u2 = min(1, u + 0.03)
				local b = q.od:Lerp(q.doo, u2) + V3(0, sin(u2 * pi) * q.luk, 0)
				cf = (if (b - a).Magnitude > 0.01 then CFrame.lookAt(a, b) else CFrame.new(a)) * M.POL
				if q.obrot ~= 0 then cf *= CFrame.Angles(0, 0, q.obrot * q.t) end
			else
				cf = CFrame.new(a) * CFrame.fromAxisAngle(q.osc, q.obrot * q.t)
			end
			table.insert(listaP, q.p)
			table.insert(listaC, cf)
			if q.slad then
				q.sl -= dt
				if q.sl <= 0 then q.sl = 0.05; E.pyl(q.slad, a, { ile = 0.2, skala = 0.6 }) end
			end
		end
	end
	for i = #znaki, 1, -1 do
		local z = znaki[i]
		z.t += dt
		local u = z.t / z.czas
		if u >= 1 then
			z.p.Parent = nil
			table.insert(wolneZ, z.p)
			znaki[i] = znaki[#znaki]
			znaki[#znaki] = nil
		else
			local d = z.r * 2 * (0.35 + 0.65 * u)
			z.p.Size = V3(0.12, d, d)
			z.p.Transparency = 0.62 - 0.25 * math.abs(sin(z.t * 14))
		end
	end
	for i = #promienie, 1, -1 do
		local q = promienie[i]
		q.t += dt
		local a, b = q.od(), q.doo()
		if q.t >= q.czas or not a or not b then
			q.p.Parent, q.k.Parent, q.r0.Parent = nil, nil, nil
			table.insert(wolneP, { p = q.p, k = q.k, r = q.r0 })
			promienie[i] = promienie[#promienie]
			promienie[#promienie] = nil
		else
			local o = (b - a).Magnitude
			local g = (0.16 + 0.14 * math.abs(sin(q.t * 40))) * q.g * min(1, (q.czas - q.t) / 0.12)
			q.p.Size = V3(g, g, max(0.1, o))
			q.p.CFrame = CFrame.lookAt(a:Lerp(b, 0.5), b)
			q.k.CFrame = CFrame.new(b)
			if q.r then
				q.r.Size = V3(g * 0.4, g * 0.4, max(0.1, o))
				q.r.CFrame = q.p.CFrame
			end
			local r = (1.3 + 0.6 * math.abs(sin(q.t * 11))) * (if q.r then 1.7 else 1)
			q.k.Size = V3(r, r, r)
		end
	end
end
function E.przesun()
	if #listaP > 0 then
		workspace:BulkMoveTo(listaP, listaC, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(listaP)
		table.clear(listaC)
	end
end
return E
