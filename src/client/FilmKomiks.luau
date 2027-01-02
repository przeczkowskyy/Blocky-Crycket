--!nonstrict
--[[
	FilmKomiks — ożywiona strona komiksu na początku filmu otwarcia (ModuleScript; używa go FilmWstepu). Kadry są
	wzięte z filmu „Zero to Hero” z Instagrama (porwanie kotki, król, zamek), rozcięte na tło i postacie; kamera jedzie
	po stronie od kadru do kadru. Czwarty kadr to dziura w papierze: widać przez nią żywą scenę 3D, a na końcu strona
	rośnie, aż kadr wypełni ekran.

		K.zbuduj(rodzic) → k        k.krok(t) → dziura { dx, dy, wys, obr } (px od środka ekranu przed obrotem strony, wysokość kadru, stopnie)
		K.S — długość w sekundach   k.koniec()
	Jednostka strony = szerokość pierwszego kadru. Napisy to zwykłe TextLabel (gra tłumaczy je sama).
]]
local A = require(script.Parent:WaitForChild("FilmAktorzy")) :: any

local K = {}
K.S = 12.6 -- cała strona; od K.ZOOM kadr z żywą sceną rośnie na cały ekran
K.ZOOM = 11.7

K.OBRAZY = {
	k1tlo = "rbxassetid://97374899235771", k1postacie = "rbxassetid://87879563001913",
	k2tlo = "rbxassetid://82432419307496", k2krol = "rbxassetid://132796561011218", k2poduszka = "rbxassetid://129645970439994",
	k3tlo = "rbxassetid://139733490024877", k3koty = "rbxassetid://97329285976958",
	papier = "rbxassetid://124782958185891", raster = "rbxassetid://75769256845188", poswiata = "rbxassetid://96899279047882",
	linie = "rbxassetid://120934741246846", dymek = "rbxassetid://79043466813339", ramka = "rbxassetid://109198173106043",
	smuga = "rbxassetid://95807552731007",
}

local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local TUSZ = Color3.fromRGB(12, 6, 10)
local ZIELEN = Color3.fromRGB(110, 255, 90)
local REF = 1480 -- tyle pikseli ma jednostka strony, dla której podane są wymiary napisów

-- kadry: środek i szerokość w jednostkach strony, proporcje obrazu
local KADR = {
	k1 = { x = 0, y = 0, w = 1, h = 1035 / 1600, zr = 1164 },
	k2 = { x = 1.05, y = 0.015, w = 1, h = 1041 / 1600, zr = 1171 },
	k3 = { x = 0.01, y = 0.695, w = 1, h = 1055 / 1600, zr = 1187 },
	k4 = { x = 1.085, y = 0.705, w = 1.08, h = 1.08 * 1000 / 1600 },
}
-- wnętrze ramki czwartego kadru (ułamki obrazu FilmRamka)
local DZIURA = { x0 = 0.017, x1 = 0.983, y0 = 0.023, y1 = 0.975 }
local STRONA = { x0 = -1.2, y0 = -0.9, x1 = 2.35, y1 = 1.75 }

-- kamera po stronie: { chwila, x, y, widoczna szerokość, obrót, sposób dojścia }
local KAMERA = {
	{ 0.00, 0.066, -0.150, 0.43, -3.0 },
	{ 1.20, 0.072, -0.146, 0.385, -2.0, "plyn" },
	{ 1.56, 0.00, 0.000, 1.43, 0.9, "rzut" },
	{ 2.72, -0.01, 0.000, 1.39, 0.5, "plyn" },
	{ 2.96, -0.02, 0.020, 1.24, -0.7, "rzut" },
	{ 4.02, -0.035, 0.021, 1.17, -0.35, "plyn" },
	{ 4.36, -0.222, 0.018, 0.50, -2.4, "rzut" }, -- „the King truly loved”: przestraszona kotka z bliska
	{ 5.35, -0.212, 0.010, 0.45, -1.4, "plyn" },
	{ 5.72, 1.10, -0.062, 1.12, 1.6, "rzut" },
	{ 7.25, 1.05, -0.006, 1.38, 0.6, "plyn" },
	{ 7.62, 0.205, 0.500, 0.66, -1.6, "rzut" },
	{ 8.10, 0.205, 0.505, 0.63, -1.3, "plyn" },
	{ 8.62, 0.01, 0.690, 1.44, -0.5, "rzut" },
	{ 10.00, -0.01, 0.692, 1.37, -0.2, "plyn" },
	{ 10.38, 1.085, 0.705, 1.46, 0.8, "rzut" },
	{ 11.70, 1.085, 0.705, 1.32, 0.0, "plyn" },
	{ 12.60, 1.085, 0.705, 0, 0.0, "zblizenie" }, -- 0: tyle, żeby dziura zakryła cały ekran
}
-- chwile błysku pioruna i ich moc
local PIORUNY = { { 0.12, 1.0 }, { 1.52, 0.75 }, { 2.78, 0.35 }, { 7.62, 0.6 }, { 9.15, 0.5 }, { 9.33, 0.35 } }

local function odc(t: number, a: number, b: number): number
	return math.clamp((t - a) / (b - a), 0, 1)
end
local function gladko(u: number): number
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function sprezyna(u: number): number
	u = math.clamp(u, 0, 1)
	local c = 1.9
	return 1 + (c + 1) * (u - 1) ^ 3 + c * (u - 1) ^ 2
end

local function obraz(rodzic: Instance, nazwa: string, zrodlo: string, z: number): ImageLabel
	local i = Instance.new("ImageLabel")
	i.Name = nazwa
	i.BackgroundTransparency, i.BorderSizePixel = 1, 0
	i.Image, i.ZIndex = zrodlo, z
	i.Parent = rodzic
	return i
end

function K.zbuduj(rodzic: ScreenGui): any
	local k: any = { napisy = {}, kadry = {} }
	local strona = Instance.new("Frame")
	strona.Name = "StronaKomiksu"
	strona.BackgroundTransparency, strona.BorderSizePixel = 1, 0
	strona.AnchorPoint = Vector2.new(0.5, 0.5)
	strona.Parent = rodzic
	k.strona = strona
	local SW, SH = STRONA.x1 - STRONA.x0, STRONA.y1 - STRONA.y0
	local srodek = Vector2.new((STRONA.x0 + STRONA.x1) / 2, (STRONA.y0 + STRONA.y1) / 2)
	local function miejsce(x0: number, y0: number, x1: number, y1: number): (UDim2, UDim2) -- prostokąt w jednostkach strony
		return UDim2.fromScale((x0 - STRONA.x0) / SW, (y0 - STRONA.y0) / SH), UDim2.fromScale((x1 - x0) / SW, (y1 - y0) / SH)
	end

	-- papier: cztery arkusze dookoła dziury czwartego kadru
	local d = KADR.k4
	local hx0, hx1 = d.x - d.w / 2 + d.w * DZIURA.x0, d.x - d.w / 2 + d.w * DZIURA.x1
	local hy0, hy1 = d.y - d.h / 2 + d.h * DZIURA.y0, d.y - d.h / 2 + d.h * DZIURA.y1
	local m = 0.004 -- arkusze zachodzą pod kreskę ramki
	for _, r in { { STRONA.x0, STRONA.y0, STRONA.x1, hy0 - m }, { STRONA.x0, hy1 + m, STRONA.x1, STRONA.y1 },
		{ STRONA.x0, hy0 - m - 0.001, hx0 - m, hy1 + m + 0.001 }, { hx1 + m, hy0 - m - 0.001, STRONA.x1, hy1 + m + 0.001 } } do
		local p = obraz(strona, "Papier", K.OBRAZY.papier, 1)
		p.BackgroundTransparency, p.BackgroundColor3 = 0, Color3.fromRGB(242, 232, 207)
		p.Position, p.Size = miejsce(r[1], r[2], r[3], r[4])
		p.ScaleType, p.TileSize = Enum.ScaleType.Tile, UDim2.fromOffset(420, 420)
	end

	local function kadr(nazwa: string, tlo: string): any
		local w = KADR[nazwa]
		local x0, y0 = w.x - w.w / 2, w.y - w.h / 2
		local cien = Instance.new("Frame")
		cien.Name, cien.BorderSizePixel, cien.ZIndex = "Cien", 0, 2
		cien.BackgroundColor3, cien.BackgroundTransparency = TUSZ, 0.82
		cien.Position, cien.Size = miejsce(x0 + 0.018, y0 + 0.020, x0 + w.w + 0.004, y0 + w.h + 0.008)
		cien.Parent = strona
		local f = Instance.new("Frame")
		f.Name, f.BackgroundTransparency, f.BorderSizePixel, f.ZIndex = nazwa, 1, 0, 3
		f.Position, f.Size = miejsce(x0, y0, x0 + w.w, y0 + w.h)
		f.Parent = strona
		local t = obraz(f, "Tlo", tlo, 3)
		t.Size = UDim2.fromScale(1, 1)
		local kd = { f = f, w = w, warstwy = {} }
		-- postać wycięta z kadru: prostokąt w pikselach planszy źródłowej (szerokość 1800)
		function kd.warstwa(n: string, zr: string, r: { number }, z: number, arkusz: { number }?): any
			local i = obraz(f, n, zr, z)
			i.AnchorPoint = Vector2.new(0.5, 0.5)
			if arkusz then
				i.ImageRectOffset, i.ImageRectSize = Vector2.new(arkusz[1], arkusz[2]), Vector2.new(arkusz[3], arkusz[4])
			end
			local l = { i = i, x = (r[1] + r[3]) / 2 / 1800, y = (r[2] + r[4]) / 2 / w.zr, w = (r[3] - r[1]) / 1800, h = (r[4] - r[2]) / w.zr, r = r }
			-- przesunięcie w jednostkach strony, skala, obrót
			function l.ustaw(dx: number, dy: number, skala: number, obr: number)
				i.Position = UDim2.fromScale(l.x + dx / w.w, l.y + dy / w.h)
				i.Size = UDim2.fromScale(l.w * skala, l.h * skala)
				i.Rotation = obr
			end
			-- świecąca plama na postaci (px planszy źródłowej)
			function l.blask(px: number, py: number, sr: number, kolor: Color3): ImageLabel
				local b = obraz(i, "Blask", K.OBRAZY.poswiata, z + 1)
				b.AnchorPoint = Vector2.new(0.5, 0.5)
				b.Position = UDim2.fromScale((px - r[1]) / (r[3] - r[1]), (py - r[2]) / (r[4] - r[2]))
				b.Size = UDim2.fromScale(sr / (r[3] - r[1]), sr / (r[4] - r[2]))
				b.ImageColor3 = kolor
				return b
			end
			l.ustaw(0, 0, 1, 0)
			return l
		end
		function kd.blask(px: number, py: number, sr: number, kolor: Color3): ImageLabel
			local b = obraz(f, "BlaskTla", K.OBRAZY.poswiata, 4)
			b.AnchorPoint = Vector2.new(0.5, 0.5)
			b.Position, b.Size = UDim2.fromScale(px / 1800, py / w.zr), UDim2.fromScale(sr / 1800, sr / w.zr)
			b.ImageColor3 = kolor
			return b
		end
		k.kadry[nazwa] = kd
		return kd
	end

	local k1, k2, k3 = kadr("k1", K.OBRAZY.k1tlo), kadr("k2", K.OBRAZY.k2tlo), kadr("k3", K.OBRAZY.k3tlo)
	local mag = k1.warstwa("Mag", K.OBRAZY.k1postacie, { 323, 0, 1648, 966 }, 6)
	local magOczy = { mag.blask(912, 352, 190, ZIELEN), mag.blask(1016, 322, 210, ZIELEN) }
	local magKrysztal = mag.blask(1196, 58, 330, ZIELEN)
	local krol = k2.warstwa("Krol", K.OBRAZY.k2krol, { 596, 174, 1469, 1054 }, 6)
	local poduszka = k2.warstwa("Poduszka", K.OBRAZY.k2poduszka, { 192, 742, 978, 1170 }, 7)
	local okno = k2.blask(470, 380, 620, ZIELEN)
	local lzy = {}
	for i, w in { { 958, 430 }, { 1078, 442 } } do
		local l = obraz(krol.i, "Lza", A.TWARZE, 7)
		local p = A.POLA.lza
		l.ImageRectOffset, l.ImageRectSize = Vector2.new(p[1], p[2]), Vector2.new(p[3], p[4])
		l.AnchorPoint = Vector2.new(0.5, 0)
		l.Size = UDim2.fromScale(24 / 873, 48 / 880)
		lzy[i] = { i = l, x = (w[1] - 596) / 873, y = (w[2] - 174) / 880 }
	end
	local koty = {
		k3.warstwa("Kot1", K.OBRAZY.k3koty, { 132, 723, 371, 1035 }, 6, { 0, 0, 212, 277 }),
		k3.warstwa("Kot2", K.OBRAZY.k3koty, { 302, 723, 581, 1080 }, 7, { 212, 0, 248, 317 }),
		k3.warstwa("Kot3", K.OBRAZY.k3koty, { 513, 801, 748, 1106 }, 8, { 460, 0, 209, 271 }),
	}
	k.koty = koty
	local wieza = k3.blask(1248, 190, 420, ZIELEN)

	-- czwarty kadr: ramka z dziurą i raster na żywym obrazie
	do
		local w = KADR.k4
		local r = obraz(strona, "Raster", K.OBRAZY.raster, 2)
		r.Position, r.Size = miejsce(hx0, hy0, hx1, hy1)
		r.ScaleType, r.ImageColor3, r.ImageTransparency = Enum.ScaleType.Tile, TUSZ, 0.72
		k.raster = r
		local f = obraz(strona, "Ramka", K.OBRAZY.ramka, 3)
		f.Position, f.Size = miejsce(w.x - w.w / 2, w.y - w.h / 2, w.x + w.w / 2, w.y + w.h / 2)
	end

	-- napisy: żółta tabliczka narratora, krzyk w dymku, dźwięk literami
	local function napis(w: any)
		local f = Instance.new("Frame")
		f.Name = "Napis"
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.BackgroundTransparency, f.BorderSizePixel = 1, 0
		f.Position = (miejsce(w.x, w.y, w.x, w.y))
		f.Size = UDim2.fromOffset(w.szer, w.wys)
		f.Rotation = w.obr or 0
		f.ZIndex, f.Visible = 20, false
		local sk = Instance.new("UIScale")
		sk.Parent = f
		local n = { f = f, sk = sk, w = w, kreski = {}, poz = f.Position, poza = f.Position + UDim2.fromOffset(0, -30000) }
		f.Position, sk.Scale = n.poza, 0.02
		local function kreska(na: Instance, gr: number, ramka: boolean?)
			local o = Instance.new("UIStroke")
			o.Color, o.LineJoinMode = TUSZ, Enum.LineJoinMode.Round
			o.ApplyStrokeMode = if ramka then Enum.ApplyStrokeMode.Border else Enum.ApplyStrokeMode.Contextual
			o.Parent = na
			table.insert(n.kreski, { o, gr })
		end
		if w.styl == "tabliczka" then
			for i = 1, 2 do
				local b = Instance.new("Frame")
				b.BorderSizePixel, b.ZIndex = 0, 19 + i
				b.Size = UDim2.fromScale(1, 1)
				if i == 1 then
					b.Position, b.BackgroundColor3, b.BackgroundTransparency = UDim2.fromOffset(9, 10), TUSZ, 0.55
				else
					b.BackgroundColor3 = Color3.fromRGB(255, 210, 40)
					kreska(b, 7, true)
				end
				b.Parent = f
			end
		elseif w.styl == "dymek" then
			local b = obraz(f, "Dymek", K.OBRAZY.dymek, 20)
			b.Size = UDim2.fromScale(1, 1)
		end
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency, l.AnchorPoint = 1, Vector2.new(0.5, 0.5)
		l.Position = UDim2.fromScale(0.5, 0.52)
		l.Size = UDim2.fromScale(if w.styl == "dymek" then 0.66 else 0.94, if w.styl == "dymek" then 0.42 else 0.9)
		l.FontFace, l.Text, l.TextScaled = FONT, w.tekst, true
		l.TextColor3 = w.kolor or TUSZ
		l.ZIndex = 22
		l.Parent = f
		if w.styl == "dzwiek" then
			kreska(l, 13)
		end
		f.Parent = strona
		n.l = l
		table.insert(k.napisy, n)
	end
	napis({ styl = "tabliczka", tekst = "ONE DARK NIGHT...", x = -0.30, y = -0.262, szer = 540, wys = 92, obr = -2, od = 1.75, do_ = 2.86 })
	napis({ styl = "dzwiek", tekst = "YOINK!", kolor = Color3.fromRGB(128, 255, 60), x = 0.245, y = 0.185, szer = 560, wys = 190, obr = -9, od = 2.78 })
	napis({ styl = "dymek", tekst = "MY CAT!!!", x = 0.80, y = -0.165, szer = 620, wys = 386, obr = -4, od = 6.05, trzes = 0.5 })
	napis({ styl = "tabliczka", tekst = "NO ONE DARED TO FOLLOW.", x = -0.215, y = 0.434, szer = 720, wys = 92, obr = -2, od = 8.55 })
	napis({ styl = "tabliczka", tekst = "...EXCEPT YOU.", x = 0.82, y = 0.475, szer = 600, wys = 116, obr = -2, od = 10.95 })

	-- smugi pędu przy rzutach kamery, błysk, czarna zasłona na start
	local smugi = obraz(rodzic, "Ped", K.OBRAZY.smuga, 40)
	smugi.AnchorPoint, smugi.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	smugi.Size = UDim2.fromScale(1.6, 1.9)
	smugi.ScaleType, smugi.ImageTransparency = Enum.ScaleType.Tile, 1
	local linie = obraz(rodzic, "Linie", K.OBRAZY.linie, 39)
	linie.AnchorPoint, linie.Position, linie.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1.25, 1.25)
	linie.ImageTransparency = 1
	local blysk = Instance.new("Frame")
	blysk.Name, blysk.BorderSizePixel, blysk.ZIndex = "Blysk", 0, 45
	blysk.Size, blysk.BackgroundColor3, blysk.BackgroundTransparency = UDim2.fromScale(1, 1), Color3.fromRGB(240, 226, 255), 1
	blysk.Parent = rodzic
	local czern = Instance.new("Frame")
	czern.Name, czern.BorderSizePixel, czern.ZIndex = "Czern", 0, 44
	czern.Size, czern.BackgroundColor3 = UDim2.fromScale(1, 1), Color3.new(0, 0, 0)
	czern.Parent = rodzic

	local function zKoniec(ekran: Vector2): number -- widoczna szerokość, przy której dziura zakrywa cały ekran
		local w, h = hx1 - hx0, hy1 - hy0
		local naSzer = math.min(ekran.X, ekran.Y * 16 / 9)
		return math.min(w * naSzer / ekran.X, h * naSzer / ekran.Y) * 0.955
	end

	function k.kamera(t: number, ekran: Vector2): (number, number, number, number, number) -- x, y, widoczna szerokość, obrót, pęd 0–1
		local i = 1
		while i < #KAMERA - 1 and t >= KAMERA[i + 1][1] do
			i += 1
		end
		local a, b = KAMERA[i], KAMERA[i + 1]
		local u = odc(t, a[1], b[1])
		local za, zb = a[4], if b[4] == 0 then zKoniec(ekran) else b[4]
		local sposob, ped = b[6], 0
		local e, ez = u, u
		if sposob == "rzut" then
			e = if u < 0.5 then 8 * u ^ 4 else 1 - (-2 * u + 2) ^ 4 / 2
			ez = e
			ped = math.sin(math.clamp(u, 0, 1) * math.pi)
		elseif sposob == "zblizenie" then
			e = gladko(u)
			ez = u * u * (2.2 - 1.2 * u)
		else
			e = 1 - (1 - u) ^ 1.6 -- po rzucie kamera dojeżdża miękko
			ez = e
		end
		-- szerokość zmienia się w skali logarytmicznej: najazd ma wtedy równe tempo
		local z = math.exp(math.log(za) + (math.log(zb) - math.log(za)) * ez)
		return a[2] + (b[2] - a[2]) * e, a[3] + (b[3] - a[3]) * e, z, a[5] + (b[5] - a[5]) * e, ped
	end

	function k.krok(t: number): any
		local ekran = rodzic.AbsoluteSize
		if ekran.X < 2 or ekran.Y < 2 then
			ekran = workspace.CurrentCamera.ViewportSize
		end
		local x, y, z, obr, ped = k.kamera(t, ekran)
		-- wstrząs przy uderzeniach
		local wst = 0
		for _, w in { { 1.54, 1 }, { 2.78, 0.9 }, { 6.05, 0.8 }, { 8.62, 0.5 }, { 10.95, 0.45 } } do
			local u = t - w[1]
			if u >= 0 and u < 0.45 then
				wst = math.max(wst, w[2] * (1 - u / 0.45) ^ 2)
			end
		end
		local px = math.min(ekran.X, ekran.Y * 16 / 9) / z -- pikseli na jednostkę strony
		local sx, sy = math.noise(t * 31, 1.5) * wst * 0.018 * z, math.noise(t * 31, 7.5) * wst * 0.018 * z
		local kat = math.rad(obr)
		local rx, ry = (x + sx - srodek.X) * px, (y + sy - srodek.Y) * px
		strona.Size = UDim2.fromOffset(SW * px, SH * px)
		strona.Rotation = obr
		strona.Position = UDim2.new(0.5, -(rx * math.cos(kat) - ry * math.sin(kat)), 0.5, -(rx * math.sin(kat) + ry * math.cos(kat)))

		-- kadr 1: czarnoksiężnik z kotką
		if t < 6.2 then
			local yo = odc(t, 2.78, 3.12)
			local e = sprezyna(yo)
			local od = math.sin(t * 2.1) * 0.002
			local dr = if t > 2.78 then math.exp(-(t - 2.78) * 4) else 0
			mag.ustaw(0.010 * e - (x - KADR.k1.x) * 0.03 + math.sin(t * 47) * 0.004 * dr, -0.012 * e - (y - KADR.k1.y) * 0.03 + od, 1.02 + 0.040 * e + 0.010 * odc(t, 3.2, 5.4), -1.0 * e)
			local pu = 0.5 + 0.5 * math.sin(t * 7.5)
			for _, b in magOczy do
				b.ImageTransparency = 0.52 - 0.22 * pu - (if t < 1.3 then 0.12 else 0)
			end
			magKrysztal.ImageTransparency = 0.45 - 0.25 * (0.5 + 0.5 * math.sin(t * 5.2 + 1))
		end
		-- kadr 2: król
		if t > 5.2 and t < 7.9 then
			local w = gladko(odc(t, 5.5, 6.1))
			local krzyk = if t > 6.05 then math.exp(-(t - 6.05) * 2.6) else 0
			krol.ustaw(0.045 * (1 - w) - (x - KADR.k2.x) * 0.05, 0.012 * (1 - w) - 0.008 * krzyk - (y - KADR.k2.y) * 0.05, 1.01 + 0.04 * krzyk + 0.012 * odc(t, 6, 7.5), 0.9 * math.sin(t * 5.5) * (0.4 + krzyk) - 1.1 * w)
			poduszka.ustaw(-0.03 * (1 - w) - (x - KADR.k2.x) * 0.10, 0.006 - (y - KADR.k2.y) * 0.08, 1.03 + 0.015 * odc(t, 5.6, 7.5), 0)
			okno.ImageTransparency = 0.66 + 0.14 * math.sin(t * 3.3)
			for i, l in lzy do
				local u = (t * 1.25 + i * 0.5) % 1
				l.i.Position = UDim2.fromScale(l.x + (if i == 1 then -0.004 else 0.006) * u, l.y + 0.13 * u * u + 0.015)
				l.i.ImageTransparency = math.clamp(odc(u, 0.72, 1) + odc(u, 0.12, 0), 0, 1)
			end
		end
		-- kadr 3: rycerze przed zamkiem trzęsą się ze strachu
		if t > 7 and t < 10.9 then
			local skok = odc(t, 8.62, 8.98)
			for i, w in koty do
				local hop = math.sin(math.pi * odc(t, 8.60 + i * 0.05, 8.92 + i * 0.05)) * 0.020
				local cofka = gladko(odc(t, 9.15 + i * 0.07, 9.55 + i * 0.07)) * 0.014
				w.ustaw(math.sin(t * (41 + i * 5)) * 0.0016 * (0.35 + skok) - cofka - (x - KADR.k3.x) * 0.07, -hop + 0.004 - (y - KADR.k3.y) * 0.07, 1.02, math.sin(t * 9 + i) * 0.5 - cofka * 60)
			end
			wieza.ImageTransparency = 0.42 + 0.22 * math.sin(t * 4.1)
		end
		-- napisy wyskakują sprężyście i trzymają się strony
		for _, n in k.napisy do
			local u = t - n.w.od
			local widac = u >= 0 and t < (n.w.do_ or n.w.od + 6) -- do_: znika, zanim najazd utnie go w pół
			-- świeżo odkryty napis przez dwie klatki ma jeszcze poprzedni rozmiar i miejsce, więc odkrywa się
			-- pół sekundy wcześniej, mały i daleko poza stroną
			local szykuje = u < 0 and u > -0.5
			n.f.Visible = widac or szykuje
			n.f.Position = if u < 0 then n.poza else n.poz
			if widac or szykuje then
				local s = math.max(0.02, sprezyna(math.min(1, u / 0.26))) * px / REF
				n.sk.Scale = s
				for _, kr in n.kreski do
					kr[1].Thickness = math.max(1.5, kr[2] * s)
				end
				if n.w.trzes then
					local dr = math.max(0, 1 - u / n.w.trzes)
					n.f.Rotation = (n.w.obr or 0) + math.sin(t * 60) * 4 * dr
				end
			end
		end
		-- błyski piorunów
		local bl = 0
		for _, p in PIORUNY do
			local u = t - p[1]
			if u >= 0 and u < 0.34 then
				bl = math.max(bl, p[2] * (1 - u / 0.34) ^ 1.7)
			end
		end
		blysk.BackgroundTransparency = 1 - bl * 0.92
		czern.BackgroundTransparency = if t < 0.12 then 0 else 1
		-- pęd: smugi w kierunku jazdy
		smugi.ImageTransparency = 1 - 0.55 * ped
		smugi.TileSize = UDim2.fromOffset(ekran.X * 0.9, ekran.Y * 0.34)
		smugi.Rotation = if t > 7 and t < 8 then 145 elseif t > 8.1 and t < 8.7 then 110 else 0
		smugi.Position = UDim2.new(0.5, ((t * 2600) % 200) - 100, 0.5, 0)
		local yk = t - 2.78
		linie.ImageTransparency = if yk >= 0 and yk < 0.5 then 0.25 + yk * 1.5 else (if t > K.ZOOM then 1 - 0.5 * math.sin(math.pi * odc(t, K.ZOOM, K.S)) else 1)
		linie.Rotation = math.floor(t * 16) * 37
		-- dziura: środek i wysokość na ekranie, dla kamery 3D
		local ddx, ddy = ((hx0 + hx1) / 2 - x - sx) * px, ((hy0 + hy1) / 2 - y - sy) * px
		k.raster.TileSize = UDim2.fromOffset(px * 0.022, px * 0.022)
		k.raster.ImageTransparency = 0.72 + 0.28 * gladko(odc(t, K.ZOOM, K.S - 0.15))
		return { dx = ddx, dy = ddy, wys = (hy1 - hy0) * px, obr = obr } -- przed obrotem strony: kamera 3D obraca się razem z nią
	end

	-- czy obrazy widoczne w tym kadrze są już na ekranie (warstwa potrafi dojść kilka klatek później). Kadrów spoza ekranu
	-- Roblox nie rysuje, więc ich IsLoaded nigdy nie byłoby prawdą: liczą się tylko obrazy wchodzące w ekran z zapasem
	local function widac(d: ImageLabel): boolean
		local e, p, r = rodzic.AbsoluteSize, d.AbsolutePosition - rodzic.AbsolutePosition, d.AbsoluteSize
		if d.ImageTransparency > 0.99 or r.X < 1 or r.Y < 1 or p.X > e.X * 0.9 or p.Y > e.Y * 0.9 or p.X + r.X < e.X * 0.1 or p.Y + r.Y < e.Y * 0.1 then
			return false
		end
		local o: Instance? = d
		while o and o ~= rodzic do
			if o:IsA("GuiObject") and not o.Visible then
				return false
			end
			o = o.Parent
		end
		return true
	end
	function k.gotowy(): boolean
		for _, d in strona:GetDescendants() do
			if d:IsA("ImageLabel") and not d.IsLoaded and widac(d) then
				return false
			end
		end
		return true
	end

	function k.koniec()
		for _, x in { strona, smugi, linie, blysk, czern } do
			x:Destroy()
		end
	end
	return k
end

return K
