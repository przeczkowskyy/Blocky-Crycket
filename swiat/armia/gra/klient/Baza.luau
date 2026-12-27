--!nonstrict
-- Kocia armia: sprzęty na torze i obaj Królowie (Odkurzacz, Sedes). Celują, strzelają, trzęsą się od ciosów i rozpadają na kawałki.
-- x.typ = konkretny sprzęt, x.jak = sprzęt, po którym ma kości, ruch i zachowanie (Dane.budynki.jak).
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local M = require(script.Parent.Modele)
local E = require(script.Parent.Efekty)
local K = require(script.Parent.Kamera)
local Kot = require(script.Parent.Kot)
local Szt = require(script.Parent.Sztuczki)
local Dz = require(script.Parent.Dzwiek)
local Zas = require(script.Parent.Zasoby) :: any
local U = require(script.Parent.Ui) :: any
local Walka = require(W:WaitForChild("Bitwa")) :: any
local B = {}
B.__index = B
local V3, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, abs, atan2, min, max, floor, rnd, exp, clamp = math.sin, math.cos, math.pi, math.abs, math.atan2, math.min, math.max, math.floor, math.random, math.exp, math.clamp
local hex = Color3.fromHex
local WYS = {
	banki = 11, butelka = 12, laser = 9.5, toster = 8.5, blizniak = 14, ogorek = 8, wiatrak = 12.5, czajnik = 10.5, baza = 17, krol = 45,
	zraszacz = 12.5, karmnik = 10.6, krasnal = 12.1, dyniarka = 10.4, dmuchawa = 12.4, grill = 12.2, -- ogród
	strzykawka = 12.5, lampa = 11.5, stozkarka = 11.2, termometr = 8.7, pigularka = 10.5, sprej = 10.4, -- gabinet
}
local PASEK = { butelka = 6.5, laser = 6.5, toster = 7, blizniak = 10, ogorek = 7, wiatrak = 7, czajnik = 7.5, baza = 11, krol = 0 }

-- czapka małego bossa mówi z daleka, że to ktoś ważny; każda cecha ma swoją
local CZAPKI = { gruby = "dod_kucharz", matka = "dod_urodziny", tarcza = "dod_korona", kolce = "dod_rogi", medyk = "dod_cylinder", zly = "dod_pirat", szybki = "dod_sluchawki", wybuch = "dod_kowboj" }
local function czapka(x, rodzic)
	local cz = M.dane.czuby and (M.dane.czuby[x.typ] or M.dane.czuby[x.jak])
	local d = M.dane.rzeczy[CZAPKI[x.cecha] or "dod_korona"]
	if not cz or not d then return end
	local s = (cz[5] or 1) * x.sk
	x.w.cz.Czapka = { p = M.czesc(d.cz.Rzecz, nil, s, rodzic), kosc = cz[1], off = CF(cz[2] * x.sk, cz[3] * x.sk, cz[4] * x.sk) * M.przesun(d.cz.Rzecz, s) }
end
-- nad wieżą: pasek życia, a na jego początku ikona klasy, której wieża się boi. Bez liczb: te lecą przy każdym ciosie
local function pasek(rodzic, x)
	local b = Instance.new("BillboardGui")
	b.Name = "pasek"
	-- część w pikselach pilnuje, żeby z daleka na telefonie pasek nie zniknął; wysokie rzeczy mają go niżej i bliżej
	b.Size, b.LightInfluence, b.AlwaysOnTop, b.MaxDistance, b.ClipsDescendants = (if x.mini then UDim2.new(11, 34, 2.8, 17) else UDim2.new(PASEK[x.jak] * 0.94, 24, 1.9, 14)), 0, true, 180, false
	b.StudsOffsetWorldSpace = if x.wys > 13 then V3(0, 11.8, 7) else V3(0, x.wys + 2.1, 0)
	b.Adornee = x.kotwica
	local t = Instance.new("Frame")
	t.AnchorPoint, t.Position, t.Size, t.BackgroundColor3, t.BorderSizePixel = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 0.46), hex("#2A1633"), 0
	Instance.new("UICorner", t).CornerRadius = UDim.new(0.5, 0)
	local w = Instance.new("Frame")
	w.AnchorPoint, w.Position, w.Size, w.BackgroundTransparency = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.new(1, -4, 1, -4), 1
	w.Parent = t
	local function pas(kolor, z)
		local f = Instance.new("Frame")
		f.Size, f.BackgroundColor3, f.BorderSizePixel, f.ZIndex = UDim2.fromScale(1, 1), kolor, 0, z
		Instance.new("UICorner", f).CornerRadius = UDim.new(0.5, 0)
		f.Parent = w
		return f
	end
	local z = { b = b, bialy = pas(hex("#FFF3DC"), 1), kolor = pas(hex("#FF5B6E"), 2), tar = pas(hex("#5CC8FF"), 3), v = 1 } :: any
	-- tarcza zasłania życie na niebiesko, dopóki się nie rozbije
	z.tar.Visible = false
	if x.nazwa then
		local m = U.tekst(b, x.nazwa, 20, { size = UDim2.fromScale(1.3, 0.55), pos = UDim2.fromScale(0.5, 0.2), kotw = Vector2.new(0.5, 1), z = 5, kolor = hex("#FFE46B"), obrys = 2 })
		m.TextScaled = true
	end
	t.Parent = b
	b.Parent = rodzic
	return z
end
-- ikona słabości na początku paska wieży. Król jej nie ma, bo zasłaniałaby mu twarz: mówi o tym napis pod górnym paskiem
local function slabosc(x)
	if not x.pasek then return end
	local ikona = D.klasy[x.slaby].ikona
	if x.znak then U.zmienIkone(x.znak.i, ikona) return end
	local i = U.ikona(x.pasek.b, ikona, { size = UDim2.fromScale(1, 1), pos = UDim2.fromScale(0, 0.5), kotw = Vector2.new(0.3, 0.5), z = 6 })
	i.UIAspectRatioConstraint.DominantAxis = Enum.DominantAxis.Height
	local s = Instance.new("UIScale")
	s.Parent = i
	x.znak = { i = i, s = s }
end

function B.nowa(x0: number, opis, rodzic: Instance, wlasna: boolean, etap: number)
	local b = setmetatable({ x0 = x0, l = {}, po = {}, rodzic = rodzic, wlasna = wlasna, etap = etap, rzad = 1, cel = nil, bohater = nil, krol = nil, wiezienie = {}, trwa = false }, B)
	for _, o in opis do
		local d = D.budynki[o.typ]
		local jak = D.jak(o.typ)
		local x = { id = o.id, typ = o.typ, jak = jak, wys = (WYS[o.typ] or WYS[jak]) * (if jak == "krol" then 1 else o.skala or 1), d = d, p = o.p, p0 = o.p, b = o.b, max = o.max, rzad = o.rzad, slaby = o.slaby, mini = o.mini, nazwa = o.nazwa, cecha = o.cecha, hp = 1, sumaW = 0, w = M.rzecz(o.typ, o.skala or 1, rodzic), sk = o.skala or 1, trz = 0, kat = 0, katC = 0, odrzut = 0, faza = nil, ft = 0, ogl = false, suma = 0, sumaT = 0, t = rnd() * 6, dym = 0, wyl = 0 }
		x.cf0 = CF(x0 + o.b, 0, -o.p) * ANG(0, pi, 0)
		x.poz = x.cf0.Position
		for _, c in x.w.cz do c.p.CastShadow = true end
		local kotwica = Instance.new("Attachment")
		kotwica.WorldPosition = x.poz
		kotwica.Parent = E.baza
		x.kotwica = kotwica
		if wlasna and jak ~= "krol" then
			x.pasek = pasek(rodzic, x)
		end
		if wlasna and x.slaby then slabosc(x) end
		if x.mini then czapka(x, rodzic) end
		if jak == "krol" then B.budujKrola(b, x) end
		if o.typ == "baza" and wlasna then
			-- uwięzione koty: wyskoczą, gdy klatka padnie
			for i = 1, 2 do
				local id = D.kolejnosc[(etap * 3 + i * 7) % #D.kolejnosc + 1]
				local s = if (D.koty[id].skala or 1) > 1.2 then 0.75 else 1
				if id == "long" or id == "rocket" then id = "box" end
				table.insert(b.wiezienie, { k = Kot.nowy(id, { skala = s, rodzic = rodzic, klip = "idle" }), cf = x.cf0 * CF(i * 5 - 7.5, 1.6, 0), t = 0 })
			end
		end
		table.insert(b.l, x)
		b.po[o.id] = x
	end
	return b
end

-- ta sama baza stoi już przed domem: bitwa dostaje nowe numery i słabości, modele zostają
function B:przepnij(opis)
	self.po = {}
	for i, o in opis do
		local x = self.l[i]
		x.id, x.max, x.slaby = o.id, o.max, o.slaby
		if self.wlasna and x.slaby then slabosc(x) end
		self.po[o.id] = x
	end
end

------------------------------------------------------------------ Król: wąż z ogniw, głowa, szczęka, powieki
function B.budujKrola(b, x)
	b.krol = x
	local w = x.w
	local o = w.cz.Ogniwo
	x.glowa, x.szczeka, x.powieki, x.nad = CFrame.identity, 0, 0.25, 0
	if not o then return end -- tylko Odkurzacz i Sedes mają węża
	o.p.CastShadow = false
	x.waz = { o.p }
	for i = 2, 24 do
		local c = o.p:Clone()
		c.Parent = b.rodzic
		x.waz[i] = c
	end
	w.cz.Ogniwo = nil
end
local function bez(a, b, c, d, t)
	local q = 1 - t
	return a * (q * q * q) + b * (3 * q * q * t) + c * (3 * q * t * t) + d * (t * t * t)
end

------------------------------------------------------------------ wieści z serwera
function B:stan(lista, bohater: Vector3?)
	for _, s in lista do
		local x = self.po[s.id]
		if x and not x.padl then
			if s.hp < x.hp then x.trz = min(1.4, x.trz + 0.35 + (x.hp - s.hp) * 5) end
			x.hp, x.ogl, x.sen, x.ser, x.ogien, x.jad, x.bandaz = s.hp, s.ogl or s.sen or s.bandaz, s.sen, s.ser, s.ogien, s.jad, s.bandaz
			if s.slaby and s.slaby ~= x.slaby then
				x.slaby = s.slaby
				if x.znak then
					U.zmienIkone(x.znak.i, D.klasy[s.slaby].ikona)
					x.znak.s.Scale = 1.7
					U.ruch(x.znak.s, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
				end
			end
			x.tarcza = s.tarcza or 0
			if x.faza ~= s.faza and x.jak ~= "krol" then x.faza = s.faza end
		end
	end
end
local function liczba(n: number): string return R.skrot(max(1, n)) end
local function liczbaX2(n: number): string return R.skrot(max(1, n)) .. "  x2" end
-- traf = { id, suma, kryt }: liczby obrażeń zbierane po trochu, żeby nie zasypać ekranu
function B:trafienia(traf)
	for _, t in traf do
		local x = self.po[t[1]]
		if x and not x.padl then
			-- cios w słaby punkt zbiera się osobno: ma własną, większą i żółtą liczbę
			if t[4] then x.sumaW += t[2] else x.suma += t[2] end
			x.kryt, x.wTarcze = x.kryt or t[3], t[5]
			local r = x.d.r
			local teraz = os.clock()
			if self.wlasna and teraz > (x.iskraT or 0) then
				-- przy tłumie kotów najwyżej kilkanaście rozbłysków na sekundę, żeby było widać cel
				-- (Król jest wielki: rozbłyski rzadziej i po całym pancerzu, bo inaczej nie widać mu twarzy)
				local k = x.jak == "krol"
				x.iskraT = teraz + (if k then 0.1 else 0.05) + rnd() * 0.06
				E.pyl("trafienie", x.poz + V3((rnd() - 0.5) * r * (if k then 2.2 else 1.5), if k then 2 + rnd() * 17 else 1.5 + rnd() * min(8, x.wys * 0.6), r * (if k then 1.15 else 0.8)), { skala = if t[3] then 1.5 else 0.8 })
				Dz.graj("lup", { tempo = 0.85 + rnd() * 0.4, glosnosc = 0.5, co = 0.09 })
			end
		end
	end
end
local MUSZKA = {
	butelka = function(x) return M.koscSwiat(x.w, "Glowka", x.cf) * V3(0, -0.2, -3.4) end,
	laser = function(x) return M.koscSwiat(x.w, "Glowka", x.cf) * V3(0, 0.1, -4) end,
	toster = function(x) return x.cf * V3(0, 7.5, 0) end,
	blizniak = function(x) return x.cf * V3(0, 13, 0) end,
	ogorek = function(x) return M.koscSwiat(x.w, "Lufa", x.cf) * V3(0, 0.8, -3.8) end,
	wiatrak = function(x) return x.cf * V3(0, 7.4, -3) end,
	czajnik = function(x) return x.cf * V3(-5, 6, 0) end,
	krol = function(x) return x.usta or x.cf * V3(0, 24, -26) end,
	prysznic = function(x) return x.cf * V3(0, 9, -6) end,
}
-- nowe sprzęty mają punkt wylotu w danych modelu
local function wylot(x): Vector3
	local q = M.dane.wyloty and M.dane.wyloty[x.typ]
	if q and M.dane.rzeczy[x.typ] then return M.koscSwiat(x.w, q[1], x.cf) * (V3(q[2], q[3], q[4]) * x.sk) end
	return (MUSZKA[x.typ] or MUSZKA[x.jak])(x)
end
-- pociski lecące po łuku: model, łuk, wielkość, promień znaku na podłodze, kolor znaku i pyłu
local POCISKI = {
	popcorn = { m = "p_popcorn", luk = 15, sk = 1.5, r = 5.5, kolor = "#FFE46B", pyl = "#FFF1B8", strzal = "tost", tempo = 1.7 },
	lod = { m = "p_lod", luk = 9, sk = 1.7, r = 5.5, kolor = "#8CE8FF", pyl = "#DDF8FF", strzal = "armata", dzw = "skorupa", tempo = 1.2 },
	trawa = { m = "p_trawa", luk = 9, sk = 1.7, r = 5.5, kolor = "#9CF58C", pyl = "#8CDB5E" },
	pilka = { m = "p_pilka", luk = 12, sk = 1.7, r = 5.5, kolor = "#E4FF6B", pyl = "#F2FFC0" },
	kosc = { m = "p_kosc", luk = 10, sk = 1.6, r = 5.5, kolor = "#FFE0B0", pyl = "#FFF3DC" },
	igla = { m = "p_strzykawka", luk = 6, sk = 1.5, r = 5.5, kolor = "#FF9CC8", pyl = "#FFC4DD", obrot = 0, przod = true },
	grzyb = { m = "p_grzyb", luk = 20, sk = 1.5, r = 7, traf = "wybuch", strzal = "tost", dzw = "bum" },
	pigula = { m = "p_pigula", luk = 18, sk = 0.7, r = 7, kolor = "#FF9CC8", pyl = "#FFC4DD", strzal = "tost" },
	dynia = { m = "p_dynia", luk = 15, sk = 1.6, r = 9, kolor = "#FFB23D", pyl = "#FF9A3D", strzal = "armata" },
	termometr = { m = "p_termometr", luk = 13, sk = 1.6, r = 9, kolor = "#FF6B7C", pyl = "#FFB0BC", strzal = "armata" },
	stozek = { m = "p_stozek", luk = 6, sk = 1.3, r = 4, kolor = "#FFF3DC", pyl = "#FFFFFF" },
	ptak = { m = "p_ptak", luk = 8, sk = 1.4, r = 5, kolor = "#8CE8FF", pyl = "#DDF8FF", obrot = 0, przod = true },
}
function B:strzal(id, rodzaj, p, bok, lot, celFn, wiel)
	local x = self.po[id]
	if not x or x.padl then return end
	local cel = V3(self.x0 + bok, 0.6, -p)
	x.patrz, x.patrzT = cel, 1
	x.odrzut = 1
	local od = wylot(x)
	local g = if self.wlasna then 1 else 0
	local pc = POCISKI[rodzaj]
	if pc then
		local sk = pc.sk * (wiel or 1)
		x.wyrzut, x.plucie = 1, 0.5
		if self.wlasna then E.znak(cel, pc.r * (if wiel then 1.8 else 1), lot, pc.kolor and hex(pc.kolor) or nil) end
		E.pocisk(pc.m, od, cel, lot, { luk = pc.luk, obrot = pc.obrot or 9, skala = sk, os = V3(1, 0.2, 0.3).Unit, przod = pc.przod, koniec = function(q)
			E.pyl(pc.traf or "pop", q + V3(0, 1.2, 0), { skala = 0.9 + sk * 0.35, kolor = pc.pyl and hex(pc.pyl) or nil })
			if self.wlasna then K.wstrzasnij(if wiel then 0.9 else 0.3, 0.16); Dz.graj(pc.dzw or "boing", { tempo = if wiel then 0.7 else pc.tempo or 1.3, glosnosc = 0.6, co = 0.05 }) end
		end })
		if g > 0 then Dz.graj(pc.strzal or "plucie", { co = 0.12, glosnosc = 0.7 }) end
		return
	end
	if rodzaj == "woda" then
		for i = 1, 3 do
			task.delay(i * 0.03, function()
				if x.padl then return end
				E.pocisk("p_woda", od, cel + V3(0, 1.4, 0), lot, { skala = 1.4 - i * 0.25, przod = true, luk = 1, cel = i == 1 and celFn or nil, koniec = i == 1 and function(z) E.pyl("woda", z) end or nil })
			end)
		end
		if g > 0 then Dz.graj("woda", { tempo = 0.9 + rnd() * 0.25, glosnosc = 0.6 }) end
	elseif rodzaj == "banka" then
		x.wydech = 0.5
		E.pocisk("p_banka", od, cel + V3(0, 2, 0), lot, { luk = 3.5, obrot = 2, skala = 1.5, cel = celFn, koniec = function(z) E.pyl("mydlo", z, { skala = 0.7 }) end })
		E.pyl("banki", od, { skala = 1.2 })
		if g > 0 then Dz.graj("polyka", { tempo = 1.5 + rnd() * 0.4, glosnosc = 0.6, co = 0.08 }) end
	elseif rodzaj == "rolka" then
		x.wyrzut = 1
		Szt.rolka(self.x0, x.p, p, bok, lot, self.wlasna)
		if g > 0 then Dz.graj("tost", { tempo = 0.8 }); Dz.graj("drewno", { tempo = 0.6 }) end
	elseif rodzaj == "pasta" then
		if self.wlasna then E.znak(cel, 8, lot, hex("#38CDBB")) end
		E.pocisk("p_pasta", od, cel, lot, { luk = 14, obrot = 7, skala = 1.7, os = V3(1, 0, 0.4).Unit, koniec = function(z)
			Szt.kleks(V3(cel.X, 0, cel.Z), 4.2)
			E.pyl("pop", z + V3(0, 1.5, 0), { skala = 1.6, kolor = hex("#B8FFF2") })
			if self.wlasna then Dz.graj("plusk", { tempo = 0.8, glosnosc = 0.8 }) end
		end })
		if g > 0 then Dz.graj("armata", { glosnosc = 0.7, tempo = 1.2 }) end
	elseif rodzaj == "skarpeta" then
		x.wyrzut = 1
		if self.wlasna then E.znak(cel, 7, lot) end
		E.pocisk("p_skarpeta", od, cel, lot, { luk = 22, obrot = 8, skala = 1.9, os = V3(0.7, 0, 1).Unit, koniec = function(z)
			E.pyl("pop", z + V3(0, 1.5, 0), { skala = 1.7, kolor = hex("#C9F7A8") })
			E.pyl("dym", z + V3(0, 1, 0), { skala = 0.7, ile = 0.6, kolor = hex("#A9D67A") })
			if self.wlasna then Dz.graj("bum", { glosnosc = 0.4, tempo = 1.6 }); K.wstrzasnij(0.35, 0.18) end
		end })
		if g > 0 then Dz.graj("tost", { tempo = 0.7 }) end
	elseif rodzaj == "kaczka" then
		x.plucie = 0.5
		if self.wlasna then E.znak(cel, 5.5, lot, hex("#FFE46B")) end
		E.pocisk("p_kaczka", od, cel, lot, { luk = 9, obrot = 9, skala = 2, os = V3(1, 0.3, 0).Unit, koniec = function(z)
			E.pyl("woda", z + V3(0, 1, 0), { skala = 1.9 })
			E.pyl("mydlo", z + V3(0, 1.5, 0))
			if self.wlasna then K.wstrzasnij(0.3, 0.15); Dz.graj("boing", { tempo = 1.6, glosnosc = 0.7, co = 0.05 }) end
		end })
		if g > 0 then Dz.graj("plucie", { co = 0.2 }) end
	elseif rodzaj == "deszcz" then
		x.paruje = lot
		if g > 0 then Dz.graj("woda", { tempo = 0.55 }); Dz.graj("para", { tempo = 1.4, glosnosc = 0.6 }) end
	elseif rodzaj == "tost" then
		x.wyrzut = 1
		if self.wlasna then E.znak(cel, 7, lot) end
		E.pocisk("p_tost", od, cel, lot, { luk = 20, obrot = 11, skala = if x.jak == "blizniak" then 1.8 else 1.35, slad = "dym", koniec = function(z)
			E.pyl("wybuch", z + V3(0, 1, 0), { skala = 0.62 })
			if self.wlasna then Dz.graj("bum", { glosnosc = 0.5, tempo = 1.3 }); K.wstrzasnij(0.35, 0.18) end
		end })
		if g > 0 then Dz.graj("tost") end
	elseif rodzaj == "ogorek" then
		if self.wlasna then E.znak(cel, 9, lot, hex("#7BE07A")) end
		E.pocisk("p_ogorek", od, cel, lot, { luk = 15, obrot = 9, skala = 1.7, os = V3(1, 0, 0.4).Unit, koniec = function(z)
			E.pyl("pop", z + V3(0, 1.5, 0), { skala = 1.6, kolor = hex("#9BE86F") })
			if self.wlasna then Dz.graj("boing") end
		end })
		if g > 0 then Dz.graj("armata", { glosnosc = 0.7 }) end
	elseif rodzaj == "kropka" then
		local t0 = os.clock()
		x.cel = cel
		E.promien(id, function() return if x.padl then nil else MUSZKA.laser(x) end, function()
			local t = os.clock() - t0
			return cel + V3(sin(t * 5) * 1.6, 0, cos(t * 4) * 1.6)
		end, lot)
		if g > 0 then Dz.graj("laser", { glosnosc = 0.7 }) end
	elseif rodzaj == "wiatr" then
		x.wieje = lot + 0.4
		if g > 0 then Dz.graj("wiatr") end
	elseif rodzaj == "para" then
		x.paruje = lot
		if g > 0 then Dz.graj("para") end
	elseif rodzaj == "kurz" then
		x.plucie = 0.5
		if self.wlasna then E.znak(cel, 5.5, lot, hex("#C9B7FF")) end
		E.pocisk("p_kurz", od, cel, lot, { luk = 7, obrot = 8, skala = 1.8, slad = "kurz", koniec = function(z)
			E.pyl("wybuch", z + V3(0, 1, 0), { skala = 0.5, kolor = hex("#D9C7F2") })
			if self.wlasna then K.wstrzasnij(0.3, 0.15) end
		end })
		if g > 0 then Dz.graj("plucie", { co = 0.2 }) end
	end
end
-- co wisi nad bossem, gdy jest wykończony, i co na koniec
local ZADYSZKA = { tron = "CLOGGED! HIT HIM!", mikrofala = "DOOR OPEN! HIT HIM!", mroz = "DEFROSTING! HIT HIM!", kosiarka = "OUT OF GAS! HIT HIM!", pies = "BELLY RUBS! HIT HIM!", transporter = "HIT HIM! FREE THE CATS!", rekawica = "TIRED HAND! HIT HIM!" }
-- żart na koniec bossa: podpis pod „BOSS DOWN!” (Start i Sen)
B.KONIEC = { krol = "THE BAG IS FULL!", pralka = "SPUN OUT!", blizniak = "BOTH OF THEM!", tron = "FLUSHED!", mikrofala = "UNPLUGGED!", mroz = "MELTED!", kosiarka = "MOWED DOWN!", pies = "GOOD NIGHT, BOY!", transporter = "EVERYONE OUT!", rekawica = "NO MORE SHOTS!" }
function B:fazaKrola(faza, t)
	local x = self.krol
	if not x or x.padl then return end
	x.faza, x.ft, x.fd = if faza == "wraca" then nil else faza, t, t
	if not self.wlasna then return end
	if faza == "wdech" then Dz.graj("wdech"); K.kop(-3)
	elseif faza == "ssie" then
		if x.waz or x.typ == "transporter" then Dz.graj("ssie"); K.wstrzasnij(0.5, 2.4) elseif x.typ == "kosiarka" then Dz.graj("ryk", { tempo = 1.2 }); K.wstrzasnij(0.9, 2.4) end
		if x.typ == "tron" then Dz.graj("plusk", { tempo = 0.6 }) end
	elseif faza == "kaszel" then
		Dz.graj("kaszel")
		E.napis(x.poz + x.cf0.Rotation * V3(0, 26, -14) * x.sk, ZADYSZKA[x.typ] or "HIT HIM NOW!", { waga = 5, kolor = hex("#FFE46B"), wielkosc = 56, czas = 1.8, wznos = 3, obrot = -4 })
	end
end
function B:powodz(id, czas)
	local x = self.po[id]
	if x and not x.padl then Szt.powodz(self.x0, x.p, czas, self.wlasna) end
end
function B:zly(id)
	local x = self.po[id]
	if x then
		x.wscieky = true
		if self.wlasna then E.napis(x.poz + V3(0, x.wys, 0), "ANGRY!", { waga = 5, kolor = hex("#FF5B6E"), wielkosc = 44, czas = 1.3 }); Dz.graj("ryk", { tempo = 1.3 }) end
	end
end

------------------------------------------------------------------ upadek
function B:padl(id, cel: (() -> Vector3?)?, naRybke)
	local x = self.po[id]
	if not x or x.padl then return end
	x.padl, x.hp = true, 0
	if x.pasek then x.pasek.b:Destroy() end
	x.pasek, x.znak = nil, nil
	if x.bania then x.bania:Destroy(); x.bania = nil end
	if x.tasmy then for _, c in x.tasmy do c:Destroy() end; x.tasmy = nil end
	x.bandaz, x.jad = nil, nil
	x.kotwica:Destroy()
	local p = x.poz
	local duzy = x.jak == "blizniak" or x.jak == "baza" or x.jak == "krol" or x.mini
	local przod = if x.cf0.LookVector.Z < 0 then -1 else 1 -- na torze sprzęty patrzą na dom, a Król z najazdu w drugą stronę
	local function kawalki()
		M.ustaw(x.w, x.cf)
		local bok = 1 -- klatka rozlatuje się na boki, bo kamera zwycięzców staje tuż za nią
		for _, c in x.w.cz do
			local cf = c.p.CFrame
			bok = -bok
			local d = (cf.Position - (p + V3(0, 2, 4)))
			local kier = if d.Magnitude > 0.1 then d.Unit else V3(0, 1, 0)
			E.odlamek({ { p = c.p, off = CFrame.identity } }, cf, { v = if x.jak == "baza" then V3(bok * (40 + rnd() * 18), 26 + rnd() * 16, 4 + rnd() * 12) else kier * (16 + rnd() * 16) + V3((rnd() - 0.5) * 14, 26 + rnd() * 18, (-8 - rnd() * 14) * przod), av = V3((rnd() - 0.5) * 12, (rnd() - 0.5) * 12, (rnd() - 0.5) * 12), czas = 1.35 + rnd() * 0.4, ziemia = min(3, c.p.Size.Y * 0.4) })
		end
		if x.waz then
			for _, c in x.waz do E.odlamek({ { p = c, off = CFrame.identity } }, c.CFrame, { v = V3((rnd() - 0.5) * 46, 20 + rnd() * 34, (rnd() * 26 - 6) * przod), czas = 1.5 + rnd() * 0.5, ziemia = 1.2 }) end
		end
		if x.wir then x.wir:Destroy(); x.wir = nil end
		E.pyl("wybuch", p + V3(0, x.wys * 0.4, 1), { skala = if x.jak == "krol" then 2.6 elseif duzy then 1.9 else 1.25 })
		E.pyl("fala", p + V3(0, 0.4, 0), { skala = if duzy then 2.4 else 1.5 })
		E.pyl("dym", p + V3(0, 3, 0), { skala = if duzy then 1.8 else 1.1 })
	end
	if x.jak == "krol" then
		-- Król pęka na raty
		for i = 1, 6 do
			task.delay(i * 0.16, function()
				E.pyl("wybuch", p + V3((rnd() - 0.5) * 18, 6 + rnd() * 20, (8 + rnd() * 4) * przod) * x.sk, { skala = 0.9 * x.sk })
				x.trz = 1.6
				if self.wlasna then K.wstrzasnij(0.8, 0.2); Dz.graj("bum", { tempo = 0.9 + i * 0.08 }) end
			end)
		end
		task.delay(1.15, function()
			if self.koniec then return end
			x.rozpad = true
			kawalki()
			if self.wlasna then K.wstrzasnij(3, 0.7); K.kop(12); Dz.graj("runiecie", { tempo = 0.7 }); if x.typ == "tron" then for i = 0, 4 do E.pyl("woda", p + V3((i - 2) * 6, 6, 8), { skala = 3, ile = 2 }) end end end
			if self.wlasna and cel then E.rybki(p + V3(0, 10, 6), 26, cel, naRybke) end
		end)
		return
	end
	x.rozpad = true
	kawalki()
	if self.wlasna then
		K.wstrzasnij(if duzy then 2.2 else 1.5, if duzy then 0.5 else 0.34)
		K.kop(if duzy then 9 else 6)
		Dz.graj("runiecie", { tempo = if duzy then 0.8 else 1 })
		-- klatka kończy bitwę, a wtedy i tak wjeżdża wielkie SMASHED!
		if x.typ ~= "baza" then E.napis(p + V3(0, x.wys * 0.55, 5), if duzy then "MEGA SMASH!" else "SMASH!", { waga = if duzy then 5 else 3, kolor = hex("#FFE46B"), wielkosc = if duzy then 74 else 58, czas = 1.1, wznos = 6, obrot = rnd(-8, 8) }) end
		if cel then E.rybki(p + V3(0, 3, 2), if duzy then 14 else 8, cel, naRybke) end
	end
	if x.typ == "baza" then
		for i, w in self.wiezienie do
			w.wolny = true
			w.v = V3(i * 14 - 21, 34, 16)
			w.k:klip("skok")
		end
	end
end

------------------------------------------------------------------ klatka
local RUCH = {}
RUCH.butelka = function(x, dt, t)
	local g = x.w.kosci
	g.Glowka.t = ANG(0, x.kat, 0) * CF(0, 0, x.odrzut * 0.9) * ANG(x.odrzut * 0.3, 0, 0)
	g.Butla.t = ANG(0, x.kat * 0.4, sin(t * 2.2) * 0.02)
end
RUCH.laser = function(x, dt, t)
	x.w.kosci.Glowka.t = ANG(0, x.kat, 0) * ANG(-0.18 + sin(t * 1.4) * 0.05, 0, 0)
end
RUCH.banki = function(x, dt, t)
	-- maszyna pręży się przed bańką i cały czas puszcza małe
	x.wydech = if x.wydech and x.wydech > 0 then x.wydech - dt else nil
	x.w.kosci.Glowka.t = ANG(0, x.kat, 0) * ANG(-0.1 + sin(t * 1.4) * 0.05 + (if x.wydech then sin(x.wydech * 12) * 0.2 else 0), 0, 0) * CF(0, 0, x.odrzut * 0.7)
	if rnd() < dt * 1.6 then E.pyl("banki", M.koscSwiat(x.w, "Glowka", x.cf) * V3(0, 0.4, -3.6), { ile = 0.35 }) end
end
RUCH.toster = function(x, dt, t)
	local s = x.w.s
	if x.wyrzut then x.wyrzut -= dt * 1.6; if x.wyrzut <= 0 then x.wyrzut = nil end end
	local u = x.wyrzut or 0
	local gotowe = 1 - u
	x.w.kosci.Tosty.t = CF(0, if u > 0 then sin(u * pi) * 5 - 1.4 * u else -abs(sin(t * 1.2)) * 0.2, 0)
	x.w.kosci.Dzwignia.t = CF(0, if u > 0.5 then 0 else -1.4 * gotowe * 0.4, 0)
end
RUCH.blizniak = RUCH.toster
RUCH.ogorek = function(x, dt, t)
	x.w.kosci.Lufa.t = ANG(0, x.kat, 0) * ANG(0.42 + sin(t * 1.6) * 0.04, 0, 0) * CF(0, 0, x.odrzut * 1.8)
end
RUCH.wiatrak = function(x, dt, t)
	x.obr = (x.obr or 0) + dt * (if x.wieje then 34 elseif x.ogl then 1 else 7)
	x.w.kosci.Glowka.t = ANG(0, x.kat * 0.7, 0)
	x.w.kosci.Smigla.t = ANG(0, 0, x.obr)
	if x.wieje then
		x.wieje -= dt
		x.ws = (x.ws or 0) - dt
		if x.ws <= 0 then
			x.ws = 0.05
			local od = x.cf * V3((rnd() - 0.5) * 14, 2 + rnd() * 6, -3)
			E.pyl("ssanie", od, { kier = V3(0, 0, 1), skala = 1.3, ile = 0.5, kolor = if x.typ == "suszarka" then hex("#FFB067") else nil })
		end
		if x.wieje <= 0 then x.wieje = nil end
	end
end
RUCH.czajnik = function(x, dt, t)
	local u = if x.paruje then 1 else 0.25
	x.w.kosci.Pokrywka.t = CF(0, abs(sin(t * 23)) * 0.7 * u, 0) * ANG(sin(t * 19) * 0.1 * u, 0, cos(t * 21) * 0.1 * u)
	if x.paruje then
		x.paruje -= dt
		x.ps = (x.ps or 0) - dt
		if x.ps <= 0 then x.ps = 0.16; E.pyl("para", x.poz + V3((rnd() - 0.5) * 16, 2, 4 + rnd() * 12), { skala = 1.2 }) end
		if x.paruje <= 0 then x.paruje = nil end
	elseif rnd() < dt * 1.5 then E.pyl("para", x.poz + V3(0, 11, 0), { skala = 0.35, ile = 0.2 }) end
end
RUCH.prysznic = function(x, dt, t)
	local u = if x.paruje then 1 else 0.2
	x.w.kosci.Pokrywka.t = CF(0, abs(sin(t * 17)) * 0.3 * u, 0) * ANG(sin(t * 13) * 0.05 * u, sin(t * 1.1) * 0.12, 0)
	if x.paruje then
		x.paruje -= dt
		x.ps = (x.ps or 0) - dt
		if x.ps <= 0 then
			x.ps = 0.03
			local a, r = rnd() * 6.28, rnd() ^ 0.5 * (x.d.zasieg - 4)
			local z = x.poz + V3(cos(a) * r, 0, 4 + sin(a) * r)
			E.pyl("deszcz", z + V3(0, 13, 0), { kier = V3(0, -1, 0), ile = 0.6 })
			if rnd() < 0.3 then E.pyl("woda", z + V3(0, 0.5, 0), { skala = 0.8, ile = 0.5 }) end
		end
		if x.paruje <= 0 then x.paruje = nil end
	elseif rnd() < dt * 2 then E.pyl("deszcz", x.cf * V3(0, 9, -5), { kier = V3(0, -1, 0), ile = 0.2 }) end
end
RUCH.baza = function(x, dt, t)
	x.w.kosci.Klatka.t = ANG(0, 0, sin(t * 1.9) * 0.008 * (1 + (1 - x.hp) * 5))
	x.w.kosci.Klodka.t = ANG(0, 0, sin(t * 3) * 0.06)
end
RUCH.krol = function(x, dt, t, b)
	local g = x.w.kosci
	local f = x.faza
	x.ft = max(0, (x.ft or 0) - dt)
	local szczC, gl, powC = 0.12 + abs(sin(t * 1.3)) * 0.08, nil, 0.25
	local bujH, bujV = sin(t * 0.9) * 0.22, sin(t * 1.35) * 0.09
	if f == "wdech" then
		local u = 1 - x.ft / max(0.1, x.fd or 1)
		szczC, powC = 0.2 + 0.6 * u, 0.05
		gl = CF(0, 5 * u, 7 * u) * ANG(0.45 * u, 0, sin(t * 40) * 0.02 * u)
	elseif f == "ssie" then
		szczC, powC = 0.95, 0.5
		gl = CF(sin(t * 3) * 2.5, -13, -3) * ANG(-0.12, sin(t * 2.6) * 0.3, sin(t * 50) * 0.02)
		x.ss = (x.ss or 0) - dt
		if x.ss <= 0 and x.usta then
			x.ss = 0.035
			local od = x.usta + x.cf0.Rotation * V3((rnd() - 0.5) * 26, (rnd() - 0.5) * 8 - 2, -34 - rnd() * 20)
			E.pyl("ssanie", od, { kier = x.usta - od, skala = 1.6, ile = 0.4, kolor = if x.typ == "tron" then hex("#8FE0FF") else nil })
			if x.typ == "tron" and rnd() < 0.4 then local a, r = rnd() * 6.28, 6 + rnd() * 12; E.pyl("woda", x.poz + V3(cos(a) * r, 1, 24 + sin(a) * r), { ile = 0.5 }) end
		end
		if x.typ == "tron" and not x.wir then
			local o = M.dane.kuchnia.wir or M.dane.rzeczy.wir
			if o then x.wir, x.wirOff, x.wirS = M.czesc(o.cz.Rzecz, nil, 1, b.rodzic), M.przesun(o.cz.Rzecz), 0; x.wirR = x.wir.Size end
		end
	elseif f == "kaszel" then
		local k = abs(sin(t * 8))
		szczC, powC = 0.25 + 0.55 * k, 1
		gl = CF(0, -9 + k * 2, 2 - k * 3) * ANG(-0.3 + k * 0.25, sin(t * 8) * 0.2, sin(t * 4) * 0.12)
		if x.usta and rnd() < dt * 9 then E.pyl("dym", x.usta, { skala = 0.8, ile = 0.5 }) end
	else
		gl = CF(sin(t * 0.7) * 2, sin(t * 1.1) * 1.4, 0) * ANG(bujV, bujH, 0)
	end
	if x.wir then
		-- wir na podłodze: rozkręca się, gdy Król ciągnie, i znika zaraz potem
		x.wirS = clamp(x.wirS + (if f == "ssie" then dt * 3 else -dt * 3), 0, 1)
		if x.wirS <= 0 then x.wir:Destroy(); x.wir = nil else
			local s = max(0.05, x.wirS)
			x.wir.Size = V3(x.wirR.X * s, x.wirR.Y, x.wirR.Z * s)
			x.wir.CFrame = CF(x.poz + V3(0, 0.45, 25)) * ANG(0, t * 5, 0) * x.wirOff.Rotation
		end
	end
	if x.plucie then x.plucie -= dt; szczC = 0.8; if x.plucie <= 0 then x.plucie = nil end end
	if x.padl then szczC, powC, gl = 0.9, 1, CF(sin(t * 30), -4, 0) * ANG(-0.2, sin(t * 22) * 0.3, 0.2) end
	local a = 1 - exp(-7 * dt)
	x.glowa = x.glowa:Lerp(gl, a)
	x.szczeka += (szczC - x.szczeka) * (1 - exp(-14 * dt))
	x.powieki += (powC - x.powieki) * a
	x.mrug = (x.mrug or 3) - dt
	local mr = if x.mrug < 0.14 then 1 else 0
	if x.mrug < 0 then x.mrug = 1.8 + rnd() * 3 end
	local pow_ = max(x.powieki, mr)
	g.Korpus.t = CF(0, abs(sin(t * 1.35)) * 0.35, 0) * ANG(0, sin(t * 0.8) * 0.03, sin(t * 1.35) * 0.014)
	g.Glowa.t = x.glowa
	g.Szczeka.t = ANG(-x.szczeka, 0, 0)
	g.PowiekaL.t = CF(0, 0.6 - 2.1 * pow_, 0) * ANG(0, 0, -0.16 * (1 - pow_))
	g.PowiekaP.t = CF(0, 0.6 - 2.1 * pow_, 0) * ANG(0, 0, 0.16 * (1 - pow_))
	-- oczy patrzą na kota gracza
	local cel = b.bohater
	if cel then
		local l = x.cf0:PointToObjectSpace(cel)
		local q = clamp(l.X / 60, -1, 1)
		x.ox = (x.ox or 0) + (q - (x.ox or 0)) * a
		g.OkoL.t = ANG(0, -x.ox * 0.5, 0)
		g.OkoP.t = ANG(0, -x.ox * 0.5, 0)
	end
end
------------------------------------------------------------------ nowi bossowie: wspólne oczy, szczęka i oddech, a każdy ma swój popis
local function twarz(x, dt, b, szczC: number, powC: number)
	local g = x.w.kosci
	local a = 1 - exp(-8 * dt)
	x.szczeka += (szczC - x.szczeka) * (1 - exp(-15 * dt))
	x.powieki += (powC - x.powieki) * a
	x.mrug = (x.mrug or 3) - dt
	local mr = if x.mrug < 0.14 then 1 else 0
	if x.mrug < 0 then x.mrug = 1.8 + rnd() * 3 end
	local q = max(x.powieki, mr)
	if g.PowiekaL then g.PowiekaL.t = CF(0, 0.6 - 2.1 * q, 0) * ANG(0, 0, -0.16 * (1 - q)); g.PowiekaP.t = CF(0, 0.6 - 2.1 * q, 0) * ANG(0, 0, 0.16 * (1 - q)) end
	local cel = b.bohater
	if cel and g.OkoL then
		local l = x.cf0:PointToObjectSpace(cel)
		x.ox = (x.ox or 0) + (clamp(l.X / 60, -1, 1) - (x.ox or 0)) * a
		g.OkoL.t, g.OkoP.t = ANG(0, -x.ox * 0.5, 0), ANG(0, -x.ox * 0.5, 0)
	end
	return a
end
-- faza → czas od jej początku i ułamek
local function faza(x, dt)
	x.ft = max(0, (x.ft or 0) - dt)
	local d = max(0.1, x.fd or 1)
	return x.faza, d - x.ft, 1 - x.ft / d
end
-- który z powtarzanych ciosów trwa: od (pierwszy), co (odstęp) → 0..1 w trakcie uderzenia
local function takt(s: number, od: number, co: number, ile: number, dl: number): number
	local n = floor((s - od) / co)
	if n < 0 or n >= ile then return 0 end
	local u = (s - od - n * co) / dl
	return if u < 1 then sin(u * pi) else 0
end
RUCH.mikrofala = function(x, dt, t, b)
	local g = x.w.kosci
	local f, s, u = faza(x, dt)
	local drzwi, trz, powC, szcz = 0.06 + abs(sin(t * 1.1)) * 0.07, 0, 0.25, 0.1
	if f == "wdech" then drzwi, trz, powC = 0, 0.35 * u, 0.02
	elseif f == "ssie" then drzwi, powC, szcz = 1.75 * takt(s, 0.02, 0.7, 3, 0.62), 0.05, 0.6
	elseif f == "kaszel" then drzwi, powC, szcz = 1.95 + sin(t * 5) * 0.14, 1, 0.5; if rnd() < dt * 7 then E.pyl("para", x.cf * V3(3, 14, -9), { skala = 0.5, ile = 0.3 }) end end
	x.drzwi = (x.drzwi or 0) + (drzwi - (x.drzwi or 0)) * (1 - exp(-16 * dt))
	twarz(x, dt, b, szcz, powC)
	g.Korpus.t = CF(sin(t * 61) * trz, abs(sin(t * 1.4)) * 0.4, 0) * ANG(if f == "kaszel" then 0.05 else 0, sin(t * 0.8) * 0.05, sin(t * 1.4) * 0.02 + sin(t * 47) * trz * 0.03)
	if g.Drzwi then g.Drzwi.t = ANG(0, -x.drzwi, 0) end
	if g.Szczeka then g.Szczeka.t = ANG(-x.szczeka * 0.5, 0, 0) end
	x.obr = (x.obr or 0) + dt * (if f == "wdech" then 9 else 1.6)
	if g.Talerz then g.Talerz.t = ANG(0, x.obr, 0) end
end
RUCH.mroz = function(x, dt, t, b)
	local g = x.w.kosci
	local f, s, u = faza(x, dt)
	local szcz, powC, przech = 0.1 + abs(sin(t * 1.2)) * 0.06, 0.25, 0
	if f == "wdech" then szcz, powC, przech = 0.35 * u, 0.02, 0.1 * u
	elseif f == "ssie" then
		szcz, powC, przech = 1.05, 0.4, -0.1
		x.ss = (x.ss or 0) - dt
		if x.ss <= 0 then x.ss = 0.05; E.pyl("ssanie", wylot(x) + V3((rnd() - 0.5) * 12, (rnd() - 0.5) * 6, 0), { kier = V3(0, -0.15, 1), skala = 1.8, ile = 0.5, kolor = hex("#BFF1FF") }) end
	elseif f == "kaszel" then
		szcz, powC, przech = 0.75 + sin(t * 6) * 0.12, 1, -0.07
		if rnd() < dt * 9 then E.pyl("krople", x.poz + V3((rnd() - 0.5) * 20, 6 + rnd() * 20, 11), { kolor = hex("#8CE8FF") }) end
	end
	twarz(x, dt, b, szcz, powC)
	x.pch = (x.pch or 0) + (przech - (x.pch or 0)) * (1 - exp(-7 * dt))
	g.Korpus.t = CF(0, abs(sin(t * 1.2)) * 0.3, 0) * ANG(x.pch, sin(t * 0.7) * 0.04, sin(t * 1.2) * 0.015 + (if f == "wdech" then sin(t * 55) * 0.012 else 0))
	if g.Szczeka then g.Szczeka.t = ANG(-x.szczeka, 0, 0) end
end
RUCH.kosiarka = function(x, dt, t, b)
	local g = x.w.kosci
	local f, s, u = faza(x, dt)
	local szcz, powC, unos, dr = 0.12 + abs(sin(t * 2)) * 0.1, 0.2, 0, 0.05
	local jazda = 0
	if f == "wdech" then szcz, powC, unos, dr = 0.5, 0.02, 0.2 * u, 0.3 * u; if rnd() < dt * 14 then E.pyl("dym", x.poz + V3((rnd() - 0.5) * 8, 4, -12), { skala = 0.8, ile = 0.4 }) end
	elseif f == "ssie" then
		szcz, powC, dr = 0.9, 0.05, 0.2
		jazda = Walka.szarzaP(s / 2.6)
		if rnd() < dt * 22 then E.pyl("wybuch", x.poz + V3((rnd() - 0.5) * 14, 1, 8), { skala = 0.4, kolor = hex("#8CDB5E") }) end
	elseif f == "kaszel" then szcz, powC, unos = 0.6, 1, -0.06; if rnd() < dt * 9 then E.pyl("dym", x.poz + V3((rnd() - 0.5) * 8, 14, 0), { skala = 1, ile = 0.5 }) end end
	-- cała kosiarka jedzie po torze; tę samą drogę liczy serwer
	x.p = x.p0 - jazda
	x.poz = x.cf0.Position + V3(0, 0, jazda)
	x.kotwica.WorldPosition = x.poz
	twarz(x, dt, b, szcz, powC)
	x.pch = (x.pch or 0) + (unos - (x.pch or 0)) * (1 - exp(-8 * dt))
	x.kolo = (x.kolo or 0) + (jazda - (x.jazda or 0)) / 4
	x.jazda = jazda
	g.Korpus.t = CF(sin(t * 53) * dr, abs(sin(t * 41)) * dr, 0) * ANG(x.pch, 0, sin(t * 47) * dr * 0.04)
	if g.Szczeka then g.Szczeka.t = ANG(-x.szczeka * 0.6, 0, 0) end
	x.obr = (x.obr or 0) + dt * (if f == "kaszel" then 1 elseif f then 34 else 9)
	if g.Noze then g.Noze.t = ANG(0, x.obr, 0) end
	if g.KolaP then g.KolaP.t, g.KolaT.t = ANG(-x.kolo, 0, 0), ANG(-x.kolo * 0.75, 0, 0) end
	if g.Uchwyt then g.Uchwyt.t = ANG(sin(t * 3) * 0.04, 0, 0) end
	x.przes = CF(0, 0, -jazda)
end
RUCH.pies = function(x, dt, t, b)
	local g = x.w.kosci
	local f, s, u = faza(x, dt)
	local szcz, powC, gl = 0.25 + abs(sin(t * 7)) * 0.14, 0.2, CF(0, abs(sin(t * 1.6)) * 0.5, 0) * ANG(sin(t * 1.3) * 0.05, sin(t * 0.8) * 0.2, sin(t * 0.6) * 0.08)
	local ogon, jez = 6, 0.1
	if f == "wdech" then szcz, powC, gl = 0.05, 0.02, CF(0, 2 * u, 3 * u) * ANG(0.4 * u, 0, sin(t * 50) * 0.01)
	elseif f == "ssie" then
		local k = takt(s, 0.1, 0.7, 3, 0.4)
		szcz, powC, gl = 0.1 + 0.95 * k, 0.05, CF(0, -1.5 * k, -6 * k) * ANG(-0.25 * k, 0, 0)
	elseif f == "kaszel" then
		-- zadowolony pies: głowa na bok, język na wierzchu, ogon jak śmigło
		szcz, powC, ogon, jez = 0.6 + abs(sin(t * 9)) * 0.15, 0.95, 16, 0.5
		gl = CF(0, -3, -2) * ANG(-0.1, sin(t * 4) * 0.12, 0.42 + sin(t * 4) * 0.06)
		if rnd() < dt * 5 then E.pyl("serca", x.poz + V3((rnd() - 0.5) * 14, 26, 10), { ile = 0.5 }) end
	end
	local a = twarz(x, dt, b, szcz, powC)
	x.glowa = x.glowa:Lerp(gl, 1 - exp(-(if f == "ssie" then 24 else 9) * dt))
	g.Korpus.t = CF(0, abs(sin(t * 1.6)) * 0.35, 0) * ANG(0, 0, sin(t * 1.6) * 0.015)
	if g.Glowa then g.Glowa.t = x.glowa end
	if g.Szczeka then g.Szczeka.t = ANG(-x.szczeka * 0.6, 0, 0) end
	if g.Jezyk then g.Jezyk.t = ANG(-jez - sin(t * 7) * 0.12, 0, sin(t * 5) * 0.1) end
	if g.UchoL then local m = sin(t * 2.2) * 0.08 + x.szczeka * 0.25; g.UchoL.t, g.UchoP.t = ANG(0, 0, m), ANG(0, 0, -m) end
	if g.Ogon then g.Ogon.t = ANG(0, sin(t * ogon) * 0.6, sin(t * ogon) * 0.2) end
end
RUCH.transporter = function(x, dt, t, b)
	local g = x.w.kosci
	local f, s, u = faza(x, dt)
	local szcz, powC, dr, sk = 0.05, 0.25, 0, 0
	if f == "wdech" then szcz, powC, dr = 0.35 * u, 0.02, 0.14 * u
	elseif f == "ssie" then
		szcz, powC = 1.35, 0.4
		x.ss = (x.ss or 0) - dt
		if x.ss <= 0 then
			x.ss = 0.04
			local w = wylot(x)
			local od = w + V3((rnd() - 0.5) * 26, (rnd() - 0.5) * 8, 30 + rnd() * 22)
			E.pyl("ssanie", od, { kier = w - od, skala = 1.6, ile = 0.4, kolor = hex("#E9C9FF") })
		end
	elseif f == "kaszel" then
		-- koty w środku próbują wyjść: pudło podskakuje
		szcz, powC, sk = 0.08 + abs(sin(t * 11)) * 0.12, 0.9, abs(sin(t * 9)) * 2.2
	end
	twarz(x, dt, b, szcz, powC)
	g.Korpus.t = CF(sin(t * 57) * dr, abs(sin(t * 1.3)) * 0.4 + sk, 0) * ANG(0, sin(t * 0.8) * 0.05, sin(t * 1.3) * 0.02 + (if sk > 0 then sin(t * 9) * 0.07 else 0))
	if g.Szczeka then g.Szczeka.t = ANG(-x.szczeka, 0, 0) end
	if g.Uchwyt then g.Uchwyt.t = ANG(sin(t * 2.4) * 0.05, 0, 0) end
end
RUCH.rekawica = function(x, dt, t, b)
	local g = x.w.kosci
	local f, s, u = faza(x, dt)
	local szcz, powC, pal = 0.12 + abs(sin(t * 1.3)) * 0.08, 0.25, sin(t * 2.4) * 0.12
	local gl = CF(sin(t * 0.9) * 1.6, sin(t * 1.5) * 1, 0) * ANG(0, sin(t * 0.8) * 0.18, sin(t * 0.9) * 0.1)
	if f == "wdech" then szcz, powC, pal, gl = 0.4, 0.02, -0.3 * u, CF(0, 7 * u, 5 * u) * ANG(0.5 * u, 0, sin(t * 45) * 0.02)
	elseif f == "kaszel" then szcz, powC, pal, gl = 0.5 + abs(sin(t * 6)) * 0.2, 1, 0.9, CF(0, -4, -5) * ANG(-0.55 + sin(t * 3) * 0.06, 0, sin(t * 3) * 0.08) end
	twarz(x, dt, b, szcz, powC)
	g.Korpus.t = CF(0, abs(sin(t * 1.5)) * 0.25, 0)
	local k = x.klaps
	if k and g.Glowa then
		-- cała dłoń leci nad cel, bije w podłogę i wraca
		k.t += dt
		local baza = x.cf * g.Korpus.c0 * g.Korpus.t * g.Glowa.c0
		local dol = V3(k.poz.X, 3.4 * x.sk, k.poz.Z)
		local v = clamp(k.t / k.czas, 0, 1)
		local y = if v < 0.72 then 34 else 34 * (1 - ((v - 0.72) / 0.28) ^ 2)
		local nad = CF(dol + V3(0, y, 0)) * ANG(0, pi, 0) * ANG(-pi / 2, 0, 0)
		local w = baza:Lerp(nad, 1 - (1 - min(1, v / 0.6)) ^ 3)
		if v >= 1 and not k.bum then
			k.bum = true
			E.pyl("fala", V3(dol.X, 0.5, dol.Z), { skala = 2.2 })
			E.pyl("wybuch", V3(dol.X, 1.5, dol.Z), { skala = 1.2, kolor = hex("#FFD6E6") })
			if b.wlasna then K.wstrzasnij(1.7, 0.3); Dz.graj("bum", { tempo = 0.9 }); E.napis(dol + V3(0, 6, 0), "SLAP!", { waga = 3, kolor = hex("#FF9CC8"), wielkosc = 58, czas = 0.7 }) end
		end
		if k.t > k.czas then w = nad:Lerp(baza, min(1, (k.t - k.czas - 0.1) / 0.3)); if k.t > k.czas + 0.4 then x.klaps = nil end end
		x.glowa = baza:ToObjectSpace(w)
		pal = 0
	else x.glowa = x.glowa:Lerp(gl, 1 - exp(-8 * dt)) end
	if g.Glowa then g.Glowa.t = x.glowa end
	if g.Szczeka then g.Szczeka.t = ANG(-x.szczeka * 0.6, 0, 0) end
	x.palce = (x.palce or 0) + (pal - (x.palce or 0)) * (1 - exp(-9 * dt))
	if g.Palce then g.Palce.t = ANG(-x.palce, 0, 0) end
	if g.Kciuk then g.Kciuk.t = ANG(-x.palce * 0.5, 0, sin(t * 2) * 0.06) end
	if g.Strzykawka then g.Strzykawka.t = ANG(0, 0, sin(t * 2.4) * 0.05) end
end
local PASY = 5
function B:owin(x, dt: number, teraz: number, cf: CFrame, lista, cele)
	local r = x.d.r * 1.22 * (if x.jak == "krol" then 1 else x.sk)
	if not x.tasmy then
		x.tasmy, x.tasmaT = {}, 0
		for i = 1, PASY do
			local p = Instance.new("Part")
			p.Shape, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Material = Enum.PartType.Cylinder, true, false, false, false, false, Enum.Material.SmoothPlastic
			p.Color = if i % 2 == 0 then hex("#FFF9EC") else hex("#EADFC8")
			p.Parent = self.rodzic
			x.tasmy[i] = p
		end
	end
	x.tasmaT += dt
	local ile = if x.jak == "krol" then min(x.wys, 22) else x.wys
	for i, p in x.tasmy do
		local u = clamp(x.tasmaT * 6 - (i - 1) * 0.7, 0, 1)
		local d = r * 2 * (0.7 + 0.3 * u) * (1 - abs(i - 3) * 0.05)
		p.Size = V3(max(0.05, ile * 0.13 * u), d, d)
		table.insert(lista, p)
		table.insert(cele, cf * CF(0, ile * (0.14 + (i - 1) * 0.165), 0) * ANG((if i % 2 == 0 then 0.13 else -0.11) + sin(teraz * 7 + i) * 0.015, i * 1.3, pi / 2 + (if i % 3 == 0 then 0.1 else -0.07)))
	end
	if not x.bandaz then
		-- pękło: paski lecą na boki
		for _, p in x.tasmy do
			E.odlamek({ { p = p, off = CFrame.identity } }, p.CFrame, { v = V3(rnd() * 30 - 15, 18 + rnd() * 14, 10 + rnd() * 12), czas = 0.6 })
		end
		x.tasmy = nil
	end
end
function B:krok(dt: number, teraz: number, lista, cele)
	for _, x in self.l do
		if x.rozpad then continue end
		x.t += if x.ogl then dt * 0.15 else dt
		x.trz *= exp(-7 * dt)
		x.odrzut *= exp(-8 * dt)
		if x.patrz then
			local l = x.cf0:PointToObjectSpace(x.patrz)
			x.katC = clamp(atan2(-l.X, -l.Z), -1.3, 1.3)
			x.patrzT -= dt
			if x.patrzT <= 0 then x.patrz = nil end
		elseif x.jak == "wiatrak" or x.jak == "laser" then x.katC = sin(x.t * 0.8) * 0.5
		else x.katC *= exp(-1.5 * dt) end
		x.kat += (x.katC - x.kat) * (1 - exp(-12 * dt))
		local s = x.trz
		local cf = x.cf0
		if s > 0.02 then cf *= CF(sin(teraz * 83 + x.t) * s * 0.36, abs(sin(teraz * 61)) * s * 0.18, sin(teraz * 71) * s * 0.36) * ANG(sin(teraz * 67) * s * 0.05, 0, sin(teraz * 73) * s * 0.06) end
		if x.hp < 0.3 and x.jak ~= "krol" then cf *= ANG(0, 0, sin(x.t * 9) * 0.03) end
		if x.wscieky then cf *= CF(0, abs(sin(x.t * 9)) * 0.6, 0) end
		-- śpi po piosence syreny: oddycha, pochyla się i chrapie
		if x.sen then
			x.senU = min(1, (x.senU or 0) + dt * 3)
			x.zzz = (x.zzz or 0) - dt
			if x.zzz <= 0 then x.zzz = 0.7; E.napis(x.poz + V3(2 + rnd() * 2, x.wys * 0.9, 2), "Z", { kolor = hex("#BFD8FF"), wielkosc = 34 + rnd() * 16, czas = 1.1, wznos = 6 }) end
		elseif x.senU then
			x.senU -= dt * 5
			if x.senU <= 0 then x.senU = nil end
		end
		if x.senU then cf *= CF(0, sin(teraz * 2.6) * 0.18 * x.senU, 0) * ANG(0, 0, (0.13 + sin(teraz * 2.6) * 0.03) * x.senU) end
		-- roztopiony ser: żółte krople, dopóki wieża jest oblepiona
		if x.ser then
			x.serT = (x.serT or 0) - dt
			if x.serT <= 0 then x.serT = 0.16; E.pyl("krople", x.poz + V3((rnd() - 0.5) * x.d.r * 1.7, 2 + rnd() * x.wys * 0.7, x.d.r * 0.9), { kolor = hex("#FFC83D") }) end
		end
		-- żądło pszczoły: zielone krople, dopóki trucizna działa
		if x.jad then
			x.jadT = (x.jadT or 0) - dt
			if x.jadT <= 0 then x.jadT = 0.2; E.pyl("krople", x.poz + V3((rnd() - 0.5) * x.d.r * 1.7, 2 + rnd() * x.wys * 0.7, x.d.r * 0.9), { kolor = hex("#9BE83C") }) end
		end
		-- mumia: papier owija sprzęt od dołu do góry, a na końcu pęka
		if x.bandaz or x.tasmy then self:owin(x, dt, teraz, cf, lista, cele) end
		x.cf = cf
		local ruch = if M.dane.rzeczy[x.typ] then RUCH[x.typ] or RUCH[x.jak] else RUCH[x.jak]
		ruch(x, dt, x.t, self)
		if x.przes then cf *= x.przes; x.cf = cf end
		local sw = M.ustaw(x.w, cf, lista, cele)
		if x.jak == "krol" and not x.waz then x.usta = wylot(x)
		elseif x.jak == "krol" then
			local gl = sw.Glowa or M.koscSwiat(x.w, "Glowa", cf)
			local kor = sw.Korpus or cf
			local sk = x.sk
			x.usta = gl * V3(0, 0, -7 * sk)
			local a = kor * (V3(0, 34, 1.6) * sk)
			local d = gl * (V3(0, 3.6, 1.5) * sk)
			local b1, c1 = kor * (V3(0, 50, 7) * sk), gl * (V3(0, 15, 9) * sk)
			local n = #x.waz
			local pop = bez(a, b1, c1, d, 0)
			for i = 1, n do
				local u = i / n
				local fal = sin(teraz * 5 - i * 0.7) * (if x.faza == "ssie" then 0.6 else 0.15)
				local q = bez(a, b1, c1, d, u) + V3(fal, 0, 0)
				table.insert(lista, x.waz[i])
				table.insert(cele, if (q - pop).Magnitude > 0.01 then CFrame.lookAt(q, q + (q - pop)) else CF(q))
				pop = q
			end
		end
		-- pasek i liczby
		if x.pasek then
			local z = x.pasek
			z.b.Enabled = self.trwa and (x.hp < 0.999 or x.rzad <= self.rzad)
			z.kolor.Size = UDim2.fromScale(max(0.02, x.hp), 1)
			z.v += (x.hp - z.v) * (1 - exp(-4 * dt))
			z.bialy.Size = UDim2.fromScale(max(0.02, z.v), 1)
			if z.tar then
				local jest = (x.tarcza or 0) > 0
				if z.tar.Visible ~= jest then z.tar.Visible = jest end
				if jest then z.tar.Size = UDim2.fromScale(max(0.04, x.tarcza), 1) end
			end
		end
		if x.suma > 0 or x.sumaW > 0 then
			x.sumaT += dt
			if x.sumaT > 0.42 then
				if self.wlasna then
					-- liczba stoi nad paskiem życia; u bossów na brzuchu, żeby nie zasłaniać twarzy i imienia
					local slaby = x.sumaW > x.suma
					-- środkowa wieża rzędu ma swoją liczbę piętro wyżej niż boczne: obok siebie się nie mieszczą
					local srodek = x.jak ~= "krol" and not x.mini and abs(x.poz.X - self.x0) < 3
					local gdzie = if x.jak == "krol" then V3(0, 9, x.d.r + 2) elseif x.mini then V3(0, x.wys * 0.42, x.d.r + 2) elseif x.wys > 13 then V3(0, 15.4, 7) else V3(0, x.wys + (if srodek then 10 else 5.4), 0)
					E.licznik(x, x.poz + gdzie, x.suma + x.sumaW, if slaby then liczbaX2 else liczba, if slaby then hex("#FFE12E") elseif x.wTarcze then hex("#8CD8FF") elseif x.kryt then hex("#FF9A3D") else Color3.new(1, 1, 1), if slaby then 30 elseif x.kryt then 27 else 23, if srodek then 0.29 else nil,
						if x.pasek and not srodek and x.jak ~= "krol" and not x.mini then x.pasek.b.Adornee.WorldPosition + x.pasek.b.StudsOffsetWorldSpace else nil)
				end
				x.suma, x.sumaW, x.sumaT, x.kryt = 0, 0, 0, false
			end
		end
		-- słabość widać tylko nad rzędem, przy którym trwa walka
		if x.znak then
			local widac = self.trwa and x.rzad == self.rzad
			if x.znak.i.Visible ~= widac then x.znak.i.Visible = widac end
			if widac then x.znak.i.Rotation = sin(teraz * 3 + x.t) * 6 end
		end
		-- bańka tarczy dookoła sprzętu; pęka, gdy ktoś ją rozbije
		if (x.tarcza or 0) > 0 and self.trwa and x.rzad <= self.rzad then
			if not x.bania then x.bania, x.baniaT = Szt.banka(self.rodzic, hex("#5CC8FF")), 0 end
			x.baniaT += dt
			local q = min(1, x.baniaT * 4) * (1 + sin(teraz * 5) * 0.02) * (1 + x.trz * 0.06)
			x.bania.Size = V3(x.d.r * 3.1 * x.sk, x.wys * 1.32, x.d.r * 3.1 * x.sk) * q
			table.insert(lista, x.bania)
			table.insert(cele, CF(x.poz + V3(0, x.wys * 0.48, 0)))
		elseif x.bania then x.bania:Destroy(); x.bania = nil end
		if x.ogien then
			x.ogT = (x.ogT or 0) - dt
			if x.ogT <= 0 then x.ogT = 0.12; E.pyl("ogien", x.poz + V3((rnd() - 0.5) * x.d.r * 1.3, 1 + rnd() * x.wys * 0.6, x.d.r * 0.7), { kier = V3(0, 1, 0), skala = 0.75, ile = 0.35 }) end
		end
		x.dym -= dt
		if x.hp < 0.45 and x.dym <= 0 and self.wlasna then x.dym = 0.4 + x.hp; E.pyl("dym", x.poz + V3((rnd() - 0.5) * 4, x.wys * 0.7, 0), { skala = 0.5, ile = 0.35 }) end
	end
	for i, w in self.wiezienie do
		if w.wolny then
			w.t += dt
			w.v += V3(0, -78 * dt, 0)
			local p = w.cf.Position + w.v * dt
			if p.Y < 0 then
				p = V3(p.X, 0, p.Z)
				w.v = V3(0, 0, 0)
				if not w.stoi then w.stoi = true; w.k:klip("wiwat"); E.pyl("serca", p + V3(0, 5, 0)); E.pyl("kurz", p) end
			end
			w.cf = CF(p) * ANG(0, pi, 0)
		end
		w.k:krok(dt, w.cf, lista, cele)
	end
end
-- odległość od brzegu budynku, tak jak liczy serwer
function B:odl(x, poz: Vector3): number
	local dp, db = -poz.Z - x.p, poz.X - self.x0 - x.b
	if x.jak == "baza" or x.jak == "krol" then
		local bok = max(0, abs(db) - (if x.typ == "baza" then 13 else 8))
		return max(0, math.sqrt(dp * dp + bok * bok) - x.d.r)
	end
	return max(0, math.sqrt(dp * dp + db * db) - x.d.r)
end
-- odległość najbliższego żywego rzędu od domu: kot sam za niego nie wybiega, a kamera nie zostawia go z tyłu
function B:zywyRzad(): number
	local p = 999
	for _, x in self.l do if not x.padl and x.rzad <= self.rzad then p = min(p, x.p) end end
	return p
end
function B:najblizszy(poz: Vector3)
	local naj, o = nil, math.huge
	for _, x in self.l do
		if not x.padl and x.rzad <= self.rzad then
			local q = self:odl(x, poz)
			if q < o then naj, o = x, q end
		end
	end
	return naj, o
end
function B:zniszcz()
	self.koniec = true
	for _, x in self.l do
		if not x.rozpad then
			M.zniszcz(x.w)
			if x.waz then for _, c in x.waz do c:Destroy() end end
			if x.wir then x.wir:Destroy() end
		end
		if x.pasek then x.pasek.b:Destroy() end
		if x.bania then x.bania:Destroy() end
		if x.tasmy then for _, c in x.tasmy do c:Destroy() end end
		x.kotwica:Destroy()
	end
	for _, w in self.wiezienie do w.k:zniszcz() end
	self.l, self.po, self.wiezienie = {}, {}, {}
end
return B
