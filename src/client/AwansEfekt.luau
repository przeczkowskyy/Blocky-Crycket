--!nonstrict
--[[
	AwansEfekt — efekt awansu wokół kota (Paweł 23.12.2026, arkusz ośmiu klatek): niebieski krąg na ziemi, kurtyna
	światła, iskry do środka, smugi obrotu, obłoczki przy lądowaniu, napis LEVEL UP! ze strzałką, pod nim „+N” i
	Diament, konfetti. Ruch kota (skok z obrotem) gra osobno: klip „awans” w src/shared/KlipyKota.

	local e = AwansEfekt.graj({
		punkt = function() return Vector3? end,   -- ziemia pod kotem w tej klatce; nil = kota nie ma, efekt znika
		gui = ScreenGui,                          -- warstwa na napis (StarterGui.Awans)
		diamenty = 10,                            -- 0 albo nil = bez wiersza z Diamentami
	})
	e.stop()                                      -- znika od razu (np. zaczęła się walka)

	Wszystko powstaje u klienta, z brył i ozdób silnika; żadnych nowych grafik (ikona Diamentu jest z CandyKit).
	Czasy pochodzą z klatek klipu (tools/studio/klip_awansu.py) — po zmianie klipu popraw T.
]]
local RunService = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")
local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit"))
local Liczby = require(Shared:WaitForChild("Liczby"))

local M = {}

local T = {
	wybicie = 11 / 30, ladowanie = 32 / 30, poza = 43 / 30, -- klatki klipu „awans”
	napis = 1.08, diamenty = 1.4, konfetti = 1.15,
	znika = 3.35, koniec = 3.8,
}
M.CZAS = T.koniec
local PROMIEN = 2.9
local WYS_KOTA = 4.35
local C = {
	granat = Color3.fromHex("16264F"), niebieski = Color3.fromHex("1E73D8"), blekit = Color3.fromHex("27B9F5"),
	jasny = Color3.fromHex("A5F3FF"), piana = Color3.fromHex("EFE3C8"), bialy = Color3.new(1, 1, 1),
}
local KONFETTI = { "F2405A", "FFC42E", "35C759", "2F9BFF", "A855F7", "FF8A2B" }
local CZCIONKA = Font.new("rbxasset://fonts/families/LuckiestGuy.json")

------------------------------------------------------------------ pomocnicze
local function wsp(t: number, od: number, do_: number): number
	return math.clamp((t - od) / (do_ - od), 0, 1)
end
local function wyjscie(u: number): number -- szybko, potem hamuje
	return 1 - (1 - u) ^ 3
end
local function sprezyna(u: number): number -- wyskakuje ponad cel i wraca
	if u <= 0 then
		return 0
	elseif u >= 1 then
		return 1
	end
	return 1 - math.exp(-6 * u) * math.cos(9 * u)
end
local function bryla(rodzic: Instance, ksztalt: Enum.PartType, kolor: Color3, material: Enum.Material?): Part
	local p = Instance.new("Part")
	p.Shape, p.Color, p.Material = ksztalt, kolor, material or Enum.Material.SmoothPlastic
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Size = Vector3.one * 0.05
	p.Transparency = 1
	p.Parent = rodzic
	return p
end
local PION = CFrame.Angles(math.rad(90), 0, 0)
local function obrecz(kotwica: BasePart, kolor: Color3, warstwa: number): CylinderHandleAdornment
	local a = Instance.new("CylinderHandleAdornment")
	a.Adornee, a.Color3, a.ZIndex, a.AlwaysOnTop = kotwica, kolor, warstwa, false
	a.Radius, a.InnerRadius, a.Height, a.Visible = 0.1, 0.05, 0.1, false
	a.Parent = kotwica
	return a
end
local function ustawObrecz(a: CylinderHandleAdornment, zewn: number, wewn: number, wys: number, y: number, przezr: number)
	a.Visible = przezr < 0.99 and zewn > 0.05
	if a.Visible then
		a.Radius, a.InnerRadius, a.Height, a.Transparency = zewn, math.max(0, wewn), wys, przezr
		a.CFrame = CFrame.new(0, y, 0) * PION
	end
end

------------------------------------------------------------------ napis nad kotem
local function strzalka(rodzic: GuiObject)
	-- strzałka z ramek (bez wgrywania grafiki): grot = połowa obróconego kwadratu, trzon = prostokąt;
	-- pod spodem ta sama strzałka większa, granatowa = obrys. Jednostką jest szerokość pudełka (proporcja 1 : 1,3)
	local W, H = 1, 1.3
	local e = 0.06
	local function warstwa(kolor: Color3, przejscie: ColorSequence?, czubek: number, podstawa: number, szerTrzonu: number, dol: number, z: number)
		local pol = podstawa - czubek
		local okno = Instance.new("Frame")
		okno.BackgroundTransparency, okno.ClipsDescendants, okno.ZIndex = 1, true, z
		okno.Position, okno.Size = UDim2.fromScale(0.5 - pol, czubek / H), UDim2.fromScale(2 * pol, pol / H)
		okno.Parent = rodzic
		local grot = Instance.new("Frame")
		grot.BorderSizePixel, grot.BackgroundColor3, grot.ZIndex = 0, kolor, z
		grot.AnchorPoint, grot.Position, grot.Rotation = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 1), 45
		local bok = pol * math.sqrt(2)
		grot.Size = UDim2.fromScale(bok / (2 * pol), bok / pol)
		grot.Parent = okno
		local trzon = Instance.new("Frame")
		trzon.BorderSizePixel, trzon.BackgroundColor3, trzon.ZIndex = 0, kolor, z
		trzon.Position = UDim2.fromScale(0.5 - szerTrzonu / 2, (podstawa - 0.02) / H)
		trzon.Size = UDim2.fromScale(szerTrzonu, (dol - podstawa + 0.02) / H)
		trzon.Parent = rodzic
		if przejscie then
			local g = Instance.new("UIGradient")
			g.Color, g.Rotation = przejscie, 90
			g.Parent = trzon
		end
	end
	warstwa(C.granat, nil, 0, 0.5 * W, 0.52, H, 3)
	warstwa(C.blekit, ColorSequence.new(C.bialy, Color3.fromHex("BFFBFF")), e * math.sqrt(2), 0.5 - e, 0.52 - 2 * e, H - e, 4)
end

local function tekst(rodzic: Instance, napis: string, z: number): (TextLabel, UIStroke)
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency, l.FontFace, l.TextScaled = 1, CZCIONKA, true
	l.TextColor3, l.Text, l.ZIndex = C.bialy, napis, z
	local o = Instance.new("UIStroke")
	o.Color, o.LineJoinMode = C.granat, Enum.LineJoinMode.Round
	o.Parent = l
	l.Parent = rodzic
	return l, o
end

-- Napis leży na ekranie i co klatkę idzie za kotem. Tabliczka w świecie (BillboardGui) nie wychodzi na zrzutach i filmach
-- ze Studio, a z daleka robi się na telefonie za mała; tu szerokość ma dolną i górną granicę (NAPIS).
local NAPIS = { studs = 8.6, min = 0.6, maks = 0.95, proporcja = 2.5, nad = 0.35 } -- min i maks: część wysokości ekranu
local function tablica(gui: ScreenGui, diamenty: number)
	local b = Instance.new("Frame")
	b.Name, b.BackgroundTransparency, b.AnchorPoint = "NapisAwansu", 1, Vector2.new(0.5, 1)
	local gora = Instance.new("Frame") -- LEVEL UP! i strzałka
	gora.Name, gora.BackgroundTransparency = "LevelUp", 1
	gora.AnchorPoint, gora.Position, gora.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.3), UDim2.fromScale(1, 0.5)
	gora.Parent = b
	local sGora = Instance.new("UIScale")
	sGora.Scale, sGora.Parent = 0, gora
	local napis, obrys = tekst(gora, "LEVEL UP!", 5)
	napis.Position, napis.Size = UDim2.fromScale(0, 0.06), UDim2.fromScale(0.8, 0.9)
	napis.TextXAlignment = Enum.TextXAlignment.Right
	local pudlo = Instance.new("Frame")
	pudlo.Name, pudlo.BackgroundTransparency, pudlo.AnchorPoint = "Strzalka", 1, Vector2.new(0, 0.5)
	pudlo.Position, pudlo.Size = UDim2.fromScale(0.83, 0.46), UDim2.fromScale(0.17, 1)
	local prop = Instance.new("UIAspectRatioConstraint")
	prop.AspectRatio, prop.Parent = 1 / 1.3, pudlo
	pudlo.Parent = gora
	strzalka(pudlo)
	local w = { ramka = b, skalaGora = sGora, obrysy = { { obrys, napis } }, strzalka = pudlo }
	if diamenty > 0 then
		local dol = Instance.new("Frame") -- „+N” i Diament za liczbą
		dol.Name, dol.BackgroundTransparency = "Diamenty", 1
		dol.AnchorPoint, dol.Position, dol.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.77), UDim2.fromScale(1, 0.36)
		dol.Parent = b
		local uklad = Instance.new("UIListLayout")
		uklad.FillDirection, uklad.SortOrder = Enum.FillDirection.Horizontal, Enum.SortOrder.LayoutOrder
		uklad.HorizontalAlignment, uklad.VerticalAlignment = Enum.HorizontalAlignment.Center, Enum.VerticalAlignment.Center
		uklad.Padding, uklad.Parent = UDim.new(0.015, 0), dol
		local liczba, obrys2 = tekst(dol, "+" .. Liczby.skrot(diamenty), 5)
		liczba.Name, liczba.LayoutOrder, liczba.TextColor3 = "Ile", 1, C.jasny
		liczba.Size = UDim2.fromScale(0.075 * (#liczba.Text + 0.4), 0.9) -- szerokość z liczby znaków, wysokość stała
		liczba.TextXAlignment = Enum.TextXAlignment.Right
		local ikona = Instance.new("ImageLabel")
		ikona.Name, ikona.LayoutOrder, ikona.BackgroundTransparency, ikona.ZIndex = "Diament", 2, 1, 5
		ikona.Image, ikona.ScaleType, ikona.Size = Kit.Okna.Sklep.Diament[1], Enum.ScaleType.Fit, UDim2.fromScale(0.15, 1)
		ikona.Parent = dol
		local sDol = Instance.new("UIScale")
		sDol.Scale, sDol.Parent = 0, dol
		w.skalaDol, w.dol = sDol, dol
		table.insert(w.obrysy, { obrys2, liczba })
	end
	b.Visible = false
	b.Parent = gui
	return w
end
local function przyklej(ramka: Frame, ziemia: Vector3)
	local kam = workspace.CurrentCamera
	local p, przed = kam:WorldToViewportPoint(ziemia + Vector3.new(0, WYS_KOTA + NAPIS.nad, 0))
	ramka.Visible = przed and p.Z > 0
	if ramka.Visible then
		local ekran = kam.ViewportSize
		local naStud = ekran.Y / (2 * p.Z * math.tan(math.rad(kam.FieldOfView / 2)))
		local szer = math.clamp(NAPIS.studs * naStud, NAPIS.min * ekran.Y, NAPIS.maks * ekran.Y)
		local wys = szer / NAPIS.proporcja
		ramka.Size = UDim2.fromOffset(szer, wys)
		-- cały napis zostaje na ekranie, także przy kamerze tuż za kotem
		ramka.Position = UDim2.fromOffset(math.clamp(p.X, szer / 2, ekran.X - szer / 2), math.clamp(p.Y, wys + 8, ekran.Y))
	end
end

------------------------------------------------------------------ całość
function M.graj(o: any): any
	local start = o.punkt()
	local folder = Instance.new("Folder")
	folder.Name = "AwansEfekt"
	local uchwyt = { trwa = true }
	local polaczenie: RBXScriptConnection? = nil
	local tab: any = nil
	function uchwyt.stop()
		uchwyt.trwa = false
		if polaczenie then
			polaczenie:Disconnect()
			polaczenie = nil
		end
		folder:Destroy()
		if tab then
			tab.ramka:Destroy()
		end
	end
	if not start then
		uchwyt.stop()
		return uchwyt
	end
	folder.Parent = workspace

	local kotwica = bryla(folder, Enum.PartType.Block, C.bialy)
	kotwica.Name, kotwica.CFrame = "Kotwica", CFrame.new(start)
	-- krąg: gruba niebieska obręcz, jasny pasek w środku, poświata na ziemi, druga cienka obręcz
	local ciemna, jasna = obrecz(kotwica, C.niebieski, 1), obrecz(kotwica, C.jasny, 2)
	local rant, fala, poswiata = obrecz(kotwica, C.blekit, 1), obrecz(kotwica, C.blekit, 1), obrecz(kotwica, C.jasny, 0)
	local lampaA = Instance.new("Attachment")
	lampaA.Position, lampaA.Parent = Vector3.new(0, 2.2, 0), kotwica
	local lampa = Instance.new("PointLight")
	lampa.Color, lampa.Range, lampa.Brightness, lampa.Shadows, lampa.Parent = C.blekit, 12, 0, false, lampaA

	-- kurtyna światła: pionowe wstęgi po obwodzie, gasną ku górze
	local kurtyna = {}
	for i = 1, 22 do
		local szeroka = i <= 14
		local kat = if szeroka then i / 14 * 2 * math.pi else (i - 14) / 8 * 2 * math.pi + 0.3
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		local r = PROMIEN - 0.25
		a0.Position = Vector3.new(math.cos(kat) * r, 0.1, math.sin(kat) * r)
		a1.Position = a0.Position
		a0.Parent, a1.Parent = kotwica, kotwica
		local w = Instance.new("Beam")
		w.Attachment0, w.Attachment1, w.FaceCamera, w.Segments = a0, a1, true, 1
		w.Width0 = if szeroka then 1.45 else 0.13
		w.Width1 = w.Width0
		w.Color = ColorSequence.new(if szeroka then C.blekit else C.jasny)
		w.LightEmission, w.LightInfluence, w.Enabled = if szeroka then 0.35 else 0.6, 0, false
		w.Parent = kotwica
		table.insert(kurtyna, { w = w, a0 = a0, a1 = a1, szeroka = szeroka, wys = if szeroka then 2.9 else 2.2 + (i % 4) * 0.7,
			faza = (i * 0.37) % 1 })
	end

	-- iskry lecą do środka przy przysiadzie
	local iskry = {}
	for i = 1, 12 do
		local p = bryla(folder, Enum.PartType.Block, if i % 3 == 0 then C.jasny else C.blekit, Enum.Material.Neon)
		local kat = i / 12 * 2 * math.pi + 0.2
		table.insert(iskry, { p = p, kier = Vector3.new(math.cos(kat), 0, math.sin(kat)), wys = 0.5 + (i * 0.61) % 1.6,
			od = 0.02 + (i % 4) * 0.045 })
	end

	-- smugi obrotu: dwa punkty krążą wokół kota, ciągną wstęgi
	local smugi = {}
	for i = 1, 3 do
		local p = bryla(folder, Enum.PartType.Block, C.jasny)
		p.CFrame = CFrame.new(start)
		local g, d = Instance.new("Attachment"), Instance.new("Attachment")
		g.Position, d.Position = Vector3.new(0, 0.15, 0), Vector3.new(0, -0.15, 0)
		g.Parent, d.Parent = p, p
		local s = Instance.new("Trail")
		s.Attachment0, s.Attachment1, s.Lifetime, s.Enabled, s.FaceCamera = g, d, 0.24, false, true
		s.Color, s.LightEmission, s.LightInfluence = ColorSequence.new(C.jasny, C.blekit), 0.3, 0
		s.Transparency = NumberSequence.new(0.1, 1)
		s.WidthScale = NumberSequence.new(1, 0.2)
		s.Parent = p
		smugi[i] = { p = p, s = s, wys = ({ 1.5, 2.6, 3.4 })[i], kat = i / 3 * 2 * math.pi, r = ({ 2.0, 1.75, 1.9 })[i] }
	end

	-- obłoczki spod łap przy lądowaniu
	local kurz = {}
	for i = 1, 9 do
		local kat = i / 9 * 2 * math.pi + 0.35
		table.insert(kurz, { p = bryla(folder, Enum.PartType.Ball, C.piana), kier = Vector3.new(math.cos(kat), 0, math.sin(kat)),
			r = 0.55 + (i * 0.37) % 0.4 })
	end

	-- konfetti: wystrzela nad kotem i opada
	local los = Random.new()
	local konfetti = {}
	for i = 1, 28 do
		local p = bryla(folder, Enum.PartType.Block, Color3.fromHex(KONFETTI[i % #KONFETTI + 1]))
		local kat = los:NextNumber(0, 2 * math.pi)
		table.insert(konfetti, { p = p, poz = Vector3.new(math.cos(kat) * 0.8, 4.2, math.sin(kat) * 0.8),
			v = Vector3.new(math.cos(kat) * los:NextNumber(1.5, 5), los:NextNumber(5, 10.5), math.sin(kat) * los:NextNumber(1.5, 5)),
			obr = Vector3.new(los:NextNumber(0, 6), los:NextNumber(0, 6), 0), vo = Vector3.new(los:NextNumber(-9, 9), los:NextNumber(-6, 6), 0),
			rozm = Vector3.new(los:NextNumber(0.24, 0.36), 0.04, los:NextNumber(0.16, 0.24)) })
	end

	tab = tablica(o.gui, o.diamenty or 0)

	local t = 0
	polaczenie = RunService.RenderStepped:Connect(function(dt)
		t += dt
		local punkt = o.punkt()
		if not punkt or t >= T.koniec then
			uchwyt.stop()
			return
		end
		kotwica.CFrame = CFrame.new(punkt)
		local gasnie = wsp(t, T.znika, T.koniec)

		-- krąg: cienki przy przysiadzie, gruby od wybicia, puls przy lądowaniu, na końcu znów cienki
		local rosnie = wyjscie(wsp(t, 0, 0.28))
		local gruby = sprezyna(wsp(t, T.wybicie - 0.06, T.wybicie + 0.45)) * (1 - wsp(t, T.znika - 0.35, T.znika))
		local puls = math.sin(math.pi * wsp(t, T.ladowanie, T.ladowanie + 0.28)) * 0.28
		local r = PROMIEN * (0.72 + 0.28 * math.min(1, gruby)) * rosnie + puls
		local grub = 0.1 + 0.42 * gruby
		ustawObrecz(ciemna, r, r - grub, 0.1 + 0.2 * gruby, 0.06 + 0.1 * gruby, gasnie)
		ustawObrecz(rant, r + 0.05, r - 0.07, 0.06, 0.04, gasnie)
		ustawObrecz(jasna, r - grub * 0.55, r - grub - 0.04, 0.12 + 0.2 * gruby, 0.08 + 0.1 * gruby, gasnie)
		local blysk = 1 - wsp(t, T.wybicie, T.wybicie + 0.7)
		ustawObrecz(poswiata, r - grub, 0, 0.03, 0.035, if t < T.wybicie then 1 else 1 - 0.5 * blysk - 0.12 * (1 - gasnie))
		local f = wsp(t, 0.68, 1.15)
		ustawObrecz(fala, 0.5 + 3.4 * wyjscie(f), 0.36 + 3.4 * wyjscie(f), 0.05, 0.07, if f <= 0 or f >= 1 then 1 else f ^ 2)
		lampa.Brightness = 2.2 * wsp(t, T.wybicie - 0.1, T.wybicie) * (0.35 + 0.65 * blysk) * (1 - gasnie)

		-- kurtyna
		local kw, kz = wyjscie(wsp(t, T.wybicie - 0.04, T.wybicie + 0.22)), wsp(t, T.wybicie + 0.35, T.wybicie + 1.0)
		for _, k in kurtyna do
			local widac = kw > 0 and kz < 1
			k.w.Enabled = widac
			if widac then
				local wys = k.wys * kw
				local dolny = if k.szeroka then 0.1 else 0.1 + ((t * 1.6 + k.faza) % 1) * 1.1
				k.a0.Position = Vector3.new(k.a0.Position.X, dolny, k.a0.Position.Z)
				k.a1.Position = Vector3.new(k.a0.Position.X, dolny + wys, k.a0.Position.Z)
				local baza = if k.szeroka then 0.5 else 0.15
				k.w.Transparency = NumberSequence.new(baza + (1 - baza) * kz, 1)
			end
		end

		-- iskry do środka
		for _, i in iskry do
			local u = wsp(t, i.od, i.od + 0.3)
			local zywa = u > 0 and u < 1
			i.p.Transparency = if zywa then 0 else 1
			if zywa then
				local odl = 4.4 - 3.3 * u * u
				local poz = punkt + i.kier * odl + Vector3.new(0, i.wys + 0.6 * u, 0)
				i.p.Size = Vector3.new(0.17, 0.17, 0.2 + 0.7 * u)
				i.p.CFrame = CFrame.lookAt(poz, punkt + Vector3.new(0, i.wys + 0.8, 0))
			end
		end

		-- smugi obrotu
		local wObrocie = t > T.wybicie and t < T.ladowanie
		for _, s in smugi do
			local u = wsp(t, T.wybicie, T.ladowanie)
			local kat = -(u * u * (3 - 2 * u)) * 2.4 * math.pi + s.kat
			local lot = 1.75 * (1 - math.abs(2 * u - 1) ^ 2.4)
			s.p.CFrame = CFrame.new(punkt + Vector3.new(math.cos(kat) * s.r, s.wys + lot * 0.8, math.sin(kat) * s.r))
			s.s.Enabled = wObrocie
		end

		-- obłoczki
		local uk = wsp(t, T.ladowanie - 0.02, T.ladowanie + 0.55)
		for _, k in kurz do
			k.p.Transparency = if uk > 0 and uk < 1 then 0 else 1
			if uk > 0 and uk < 1 then
				local d = k.r * 2 * (if uk < 0.2 then uk / 0.2 else 1 - ((uk - 0.2) / 0.8) ^ 2)
				k.p.Size = Vector3.one * math.max(0.05, d)
				k.p.CFrame = CFrame.new(punkt + k.kier * (0.9 + 1.7 * wyjscie(uk)) + Vector3.new(0, 0.2 + 0.5 * uk, 0))
			end
		end

		-- konfetti
		if t > T.konfetti then
			local krok = math.min(dt, 1 / 20)
			local zostalo = 1 - wsp(t, T.znika - 0.25, T.koniec - 0.1)
			for _, k in konfetti do
				k.v = Vector3.new(k.v.X * (1 - 1.6 * krok), math.max(-3.1, k.v.Y - 17 * krok), k.v.Z * (1 - 1.6 * krok))
				k.poz += k.v * krok
				k.obr += k.vo * krok
				if k.poz.Y < 0.08 then -- leży na ziemi
					k.poz, k.v, k.vo = Vector3.new(k.poz.X, 0.08, k.poz.Z), Vector3.zero, Vector3.zero
					k.obr = Vector3.new(0, k.obr.Y, 0)
				end
				k.p.Transparency = if zostalo > 0.02 then 0 else 1
				k.p.Size = k.rozm * math.max(0.05, zostalo)
				k.p.CFrame = CFrame.new(start + k.poz) * CFrame.Angles(k.obr.X, k.obr.Y, 0)
			end
		end

		-- napis: wyskakuje przy lądowaniu, strzałka podskakuje dwa razy, wszystko zwija się na końcu
		przyklej(tab.ramka, punkt)
		local zwin = 1 - wsp(t, T.znika, T.koniec - 0.1) ^ 2
		tab.skalaGora.Scale = math.max(0.001, sprezyna(wsp(t, T.napis, T.napis + 0.65)) * zwin)
		tab.strzalka.Position = UDim2.fromScale(0.83,
			0.46 - 0.16 * math.abs(math.sin(math.pi * wsp(t, 1.75, 2.95) * 2)) + 0.5 * (1 - wyjscie(wsp(t, T.napis, T.napis + 0.35))))
		if tab.skalaDol then
			tab.skalaDol.Scale = math.max(0.001, sprezyna(wsp(t, T.diamenty, T.diamenty + 0.65)) * zwin)
			tab.dol.Position = UDim2.fromScale(0.5, 0.77 - 0.25 * (1 - wyjscie(wsp(t, T.diamenty, T.diamenty + 0.3))))
		end
		for _, para in tab.obrysy do
			para[1].Thickness = math.clamp(para[2].AbsoluteSize.Y * 0.085, 1, 9) -- obrys rośnie razem z napisem
		end
	end)
	return uchwyt
end

return M
