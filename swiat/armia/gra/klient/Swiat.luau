--!nonstrict
-- Kocia armia: pierwsze wejście do nowego świata. Zasłona zakrywa ekran, za nią podmienia się pokój, potem kamera pokazuje całość
-- i przelatuje nad nowym torem do domu.
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D = require(W:WaitForChild("Dane"))
local U = require(script.Parent.Ui)
local E = require(script.Parent.Efekty)
local K = require(script.Parent.Kamera)
local Dz = require(script.Parent.Dzwiek)
local H = require(script.Parent.Hud)
local Kot = require(script.Parent.Kot)
local Zas = require(script.Parent.Zasoby) :: any
local S = { trwa = false }
local V3, hex, rnd, min, max, exp = Vector3.new, Color3.fromHex, math.random, math.min, math.max, math.exp
local STYL = {
	lazienka = { obraz = "banka", tlo = "#7FD6F0", barwa = "#FFFFFF", pek = "pop", napis = "#8CE8FF", pyl = "banki", pod = "10 NEW BASES. NEW ENEMIES. WET CATS." },
	noc = { obraz = "gwiazda", tlo = "#1D1647", barwa = "#FFE9A8", pek = "moneta", napis = "#C9B6FF", pyl = "gwiazdozbior", pod = "THE LIGHTS ARE OFF. EVERYONE IS BACK." },
	ogrod = { obraz = "gwiazda", tlo = "#8FD46A", barwa = "#FFF6C9", pek = "pop", napis = "#D9FF9C", pyl = "platki", pod = "WHO LET THE CATS OUT?" },
	klinika = { obraz = "serce", tlo = "#FF9CC6", barwa = "#FFFFFF", pek = "pop", napis = "#FFC4DD", pyl = "serca", pod = "NOBODY WANTS TO BE HERE. NOT EVEN THE DOCTOR." },
	dzien = { obraz = "lapa", tlo = "#FFB45E", barwa = "#FFF3DC", pek = "pop", napis = "#FFE46B", pyl = "gwiazdki", pod = "BACK WHERE IT ALL STARTED." },
}
-- zasłona z baniek (albo gwiazd): zwraca funkcję, która ją zdejmuje
local function zaslona(st)
	local r, g = U.ekran("ArmiaZaslona", 70, true)
	local tlo = U.n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex(st.tlo), BackgroundTransparency = 1, ZIndex = 1 }, r)
	local l = {}
	local KOL, RZ = 9, 6
	for i = 1, KOL * RZ do
		local x, y = (i - 1) % KOL, (i - 1) // KOL
		local roz = 170 + rnd() * 150
		local cel = UDim2.fromScale((x + 0.5 + (rnd() - 0.5) * 0.7) / KOL, (y + 0.5 + (rnd() - 0.5) * 0.7) / RZ)
		local im = U.n("ImageLabel", { Image = Zas.cz[st.obraz], ImageColor3 = hex(st.barwa):Lerp(hex(st.tlo), rnd() * 0.35), Size = UDim2.fromOffset(roz, roz), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(cel.X.Scale, (rnd() - 0.5) * 120, 1.25 + rnd() * 0.3, 0), Rotation = rnd(-40, 40), BackgroundTransparency = 1, ZIndex = 2 + i % 3 }, r)
		U.n("UIAspectRatioConstraint", {}, im)
		l[i] = { im = im, roz = roz }
		task.delay(rnd() * 0.3 + (RZ - 1 - y) * 0.03, function() if im.Parent then U.ruch(im, 0.55, { Position = cel, Rotation = 0 }, Enum.EasingStyle.Back) end end)
	end
	task.delay(0.28, function() U.ruch(tlo, 0.4, { BackgroundTransparency = 0 }) end)
	Dz.graj("woda", { tempo = 1.2 })
	Dz.graj("narasta", { glosnosc = 0.8 })
	return function()
		U.ruch(tlo, 0.45, { BackgroundTransparency = 1 })
		for i, q in l do
			task.delay(rnd() * 0.5, function()
				if i % 6 == 0 then Dz.graj(st.pek, { tempo = 0.8 + rnd() * 0.7, glosnosc = 0.6, co = 0.05 }) end
				U.ruch(q.im, 0.16, { Size = UDim2.fromOffset(q.roz * 1.35, q.roz * 1.35), ImageTransparency = 1 })
			end)
		end
		task.delay(1, function() g:Destroy() end)
	end
end
local function wygl(u: number) u = math.clamp(u, 0, 1); return u * u * (3 - 2 * u) end

-- nr = numer świata; o: x0, podmien() wołane pod zasłoną
function S.wejscie(nr: number, o)
	if S.trwa then return end
	S.trwa = true
	local s = D.SWIATY[nr]
	local st = STYL[s.swiatlo] or STYL.dzien
	Dz.muzyka(nil)
	local odslon = zaslona(st)
	task.wait(1.05)
	o.podmien()
	-- ujęcie pierwsze: cały pokój z góry, powolny najazd
	local x0 = o.x0
	local u = 0
	local bok = if x0 > 0 then -1 else 1
	K.ustaw("scena", function(dt)
		u += dt
		local q = wygl(u / 3.4)
		return CFrame.lookAt(V3(bok * (190 - 40 * q), 110 - 22 * q, 62 - 12 * q), V3(bok * -30, 12, -104)), 66 - 8 * q
	end)
	task.wait(0.35)
	odslon()
	task.wait(0.3)
	H.duzy(s.nazwa, { roz = 112, kolor = hex(st.napis), pod = "NEW WORLD!", czas = 2.1, y = 0.3, od = 3.2 })
	Dz.graj("fanfara3")
	K.wstrzasnij(0.8, 0.35)
	for i = 0, 5 do
		task.delay(i * 0.3, function() E.pyl(if i % 2 == 0 then "gwiazdozbior" else st.pyl, V3(bok * (90 - i * 34), 40 + rnd() * 24, 10 - i * 16), { skala = 2, kolor = Color3.fromHSV(i * 0.16 % 1, 0.5, 1) }) end)
	end
	task.wait(2.6)
	-- ujęcie drugie: od końca własnego toru do domu, nad głowami nowych wrogów
	H.blysk(Color3.new(1, 1, 1), 0.3, 0.8)
	u = 0
	local CZ = 3.6
	K.ustaw("scena", function(dt)
		u += dt
		local q = wygl(u / CZ)
		local z = -178 + 233 * q
		-- nad bramą z nazwą gracza kamera przeskakuje górą
		local nad = 20 * math.exp(-((z - 4) / 26) ^ 2)
		return CFrame.lookAt(V3(x0 + math.sin(q * 3.1) * 9, 12 + 9 * q + nad, z), V3(x0, 5 - 2 * q + nad * 0.35, z - 34 - 14 * q)), 66
	end)
	Dz.graj("wiatr", { glosnosc = 0.8 })
	H.duzy(st.pod, { roz = 46, kolor = Color3.new(1, 1, 1), czas = 2.3, y = 0.2, od = 1.6 })
	task.wait(CZ - 0.15)
	Dz.graj("plusk")
	H.blysk(Color3.new(1, 1, 1), 0.25, 0.6)
	S.trwa = false
end

------------------------------------------------------------------ nowe życie
-- Kot teatralnie pada, duszek leci do nieba, a niebo odsyła go z powrotem. nr = numer nowego życia, h = kot gracza
function S.noweZycie(nr: number, h, korpus: BasePart?, koniec: () -> ())
	if S.trwa or not h or not h.poz then koniec(); return end
	S.trwa = true
	H.ustaw("nic")
	Dz.muzyka(nil)
	if korpus then korpus.Anchored = true end
	local g = V3(h.poz.X, 0.3, h.poz.Z)
	local r, ekran = U.ekran("ArmiaZycie", 1, true)
	local mrok = U.n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("#1A0B2E"), BackgroundTransparency = 1 }, r)
	local rz = U.n("Frame", { Size = UDim2.fromOffset(9 * 68, 70), Position = UDim2.fromScale(0.5, 0.06), AnchorPoint = Vector2.new(0.5, 0), BackgroundTransparency = 1, ZIndex = 3 }, r)
	-- rząd na środku, ale nigdy pod przyciskami Robloksa: tam chowało się pierwsze, najważniejsze serce
	local function ulozSerca()
		local szer, wolne = r.AbsoluteSize.X / U.skala, (game:GetService("GuiService").TopbarInset.Min.X - r.AbsolutePosition.X) / U.skala
		if szer > 100 then rz.Position = UDim2.new(0, max(szer / 2, wolne + 10 + 9 * 34), 0.06, 0) end
	end
	ulozSerca()
	task.defer(ulozSerca)
	local serca = {}
	for i = 1, 9 do
		local x = U.ikona(rz, "i_serce", { size = UDim2.fromOffset(64, 64), pos = UDim2.fromOffset(i * 68 - 34, 35), kotw = Vector2.new(0.5, 0.5), z = 4 })
		local jest = i < nr
		x.ImageColor3, x.ImageTransparency = if jest then Color3.new(1, 1, 1) else hex("#5A4162"), if jest then 0 else 0.25
		serca[i] = { x = x, s = U.n("UIScale", {}, x) }
	end
	local slup = Instance.new("Part")
	slup.Shape, slup.Anchored, slup.CanCollide, slup.CanQuery, slup.CanTouch, slup.CastShadow = Enum.PartType.Cylinder, true, false, false, false, false
	slup.Material, slup.Color, slup.Transparency = Enum.Material.Neon, hex("#FFF1B8"), 1
	slup.Size, slup.CFrame, slup.Parent = V3(70, 7.5, 7.5), CFrame.new(g + V3(0, 35, 0)) * CFrame.Angles(0, 0, math.pi / 2), workspace
	local duch = Kot.nowy("angel", { klip = "spadanie" })
	for _, c in duch.cz do c.p.Transparency, c.p.CastShadow = 0.28, false end
	duch:skaluj(0.02)
	local u, y, vy, faza, dt0 = 0, 0, 0, 0, 0
	K.ustaw("scena", function(dt)
		u += dt
		if faza > 0 and duch then
			dt0 += dt
			duch:skaluj(min(1, dt0 / 0.35))
			if faza == 1 then y += (8.4 - y) * (1 - exp(-1.9 * dt))
			elseif faza == 3 then vy += 130 * dt; y = max(0, y - vy * dt) end
			duch:krok(dt, CFrame.new(g + V3(if faza == 1 then math.sin(u * 2.6) * 0.9 else 0, y, 0)) * CFrame.Angles(if faza == 3 then 0.5 else 0, math.sin(u * 1.9) * 0.35, 0))
		end
		local a = 0.55 - u * 0.09
		local od = 9.6 + y * 0.72
		return CFrame.lookAt(g + V3(math.sin(a) * od, 3.1 + y * 0.3, -math.cos(a) * od), g + V3(0, 1.1 + y * 0.6, 0)), 60
	end)
	h.klip, h.obrot = "upadek", CFrame.identity
	Dz.graj("kotpada")
	U.ruch(mrok, 0.5, { BackgroundTransparency = 0.7 })
	task.wait(0.8)
	H.duzy("OH NO...", { roz = 70, kolor = hex("#C9B6FF"), czas = 0.9, y = 0.74 })
	task.wait(0.6)
	-- duszek wylatuje
	faza = 1
	Dz.graj("aniol")
	U.ruch(slup, 0.5, { Transparency = 0.4 })
	E.pyl("swiatlo", g + V3(0, 1.5, 0), { skala = 0.7 })
	task.wait(1.9)
	-- niebo mówi nie
	faza = 2
	Dz.graj("stempel")
	K.wstrzasnij(1.1, 0.3)
	H.duzy("NOT YET!", { roz = 124, kolor = hex("#FF6B81"), czas = 0.8, y = 0.7, od = 4, obrot = -7 })
	task.wait(0.8)
	faza = 3
	Dz.graj("spada")
	local t0 = os.clock()
	while y > 0.05 and os.clock() - t0 < 1.2 do task.wait() end
	-- z powrotem w kocie, z nowym życiem
	duch:zniszcz()
	duch = nil
	y = 0
	U.ruch(slup, 0.35, { Transparency = 1 })
	U.ruch(mrok, 0.3, { BackgroundTransparency = 1 })
	h.klip = "wiwat"
	H.blysk(Color3.new(1, 1, 1), 0.45, 0.1)
	K.wstrzasnij(1.6, 0.5)
	E.pyl("fala", g + V3(0, 0.3, 0))
	E.pyl("pop", g + V3(0, 2, 0), { skala = 1.6 })
	Dz.graj("runiecie")
	Dz.graj("fanfara4")
	local q = serca[nr]
	if q then
		q.x.ImageColor3, q.x.ImageTransparency, q.s.Scale = Color3.new(1, 1, 1), 0, 3
		U.ruch(q.s, 0.5, { Scale = 1.12 }, Enum.EasingStyle.Bounce)
	end
	H.duzy("LIFE " .. nr .. " OF 9!", { roz = 112, kolor = hex("#FFE46B"), pod = "ALL CATS AND ALL FISH x1.6, FOREVER", czas = 2.7, y = 0.74, od = 4 })
	for i = 0, 7 do
		task.delay(0.1 + i * 0.3, function()
			E.pyl("gwiazdozbior", g + V3((i % 4 - 1.5) * 6, 5 + i % 3 * 2.4, 4), { kolor = Color3.fromHSV(i * 0.13 % 1, 0.6, 1) })
			E.pyl("serca", g + V3((i % 3 - 1) * 3, 3, 0))
			Dz.graj("pop", { tempo = 0.8 + i * 0.09 })
		end)
	end
	task.wait(3)
	ekran:Destroy()
	slup:Destroy()
	h.klip, h.obrot = nil, nil
	if korpus and korpus.Parent then korpus.Anchored = false end
	S.trwa = false
	koniec()
end
return S
