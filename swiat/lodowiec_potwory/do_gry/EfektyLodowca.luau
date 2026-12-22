--[[
	EfektyLodowca — efekty umiejętności przeciwników Lodowca (Brainfreeze Glacier). PRZYGOTOWANE W PLIKACH, jeszcze
	nie wdrożone do Studio (D-322: budowa po otwarciu Gór). Podgląd bez Studia: swiat/lodowiec_potwory/podglad_efektu.py.

	Pisane pod scenki walki v2 (swiat/test_walki2/zrodla/ScenkiWalki.luau): jedna umiejętność = fazy „start” (kształty do
	środka), „wypuszczenie” (na zewnątrz) i „trafienie” (szczyt i gaśnięcie). Same bryły z puli fx.pulaBryl, wszystko
	w czasie sceny. Bez grafik, bez cząsteczek, bez świateł i bez kolczastych gwiazdek.

	Każda umiejętność ma JEDEN kształt, który zapamiętuje gracz:
	  kregle      Bowling      (Mossball Pack)     lodowe kręgle wokół celu, trzy kule mchu rozbijają je po kolei
	  totem       Totem        (Mossball Pack)     trzy obręcze nasuwają się na wieżę jak na słupek i zaciskają
	  zdjecie     Cold Flash   (Auroscope)         ramka wizjera leci do celu, FLESZ i cel zamarza w wielkim zdjęciu
	  zorza       Aurora Veil  (Auroscope)         falująca kurtyna zorzy dookoła; zostaje jako ozdoba bariery
	  plyta       Topple       (Slabhammer)        cień płyty rośnie na lodzie, potem kry odchylają się jak płatki
	  skorupa     Tuck In      (Slabhammer)        kamienne płyty z muszlami zatrzaskują się jak pancerz żółwia
	  wynurzenie  Breach       (Drillhorn Narwhal) cień płynie pod lodem, słup wody i korona z kry
	  solanka     Brine Spout  (Drillhorn Narwhal) łuk solanki, cel obrasta kostkami soli
	  kly         Tusk Quake   (Frosttusk Mammoth) pęknięcie biegnie po lodzie, dwa lodowe kły zamykają się nad celem
	  zamiec      Deep Breath  (Frosttusk Mammoth) leżący wir śniegu, cel zostaje bałwanem
	  zamarza     Refreeze     (Frosttusk Mammoth) szron ściąga się do mamuta i wybija wieńcem lodu
	  peka        (próg życia mamuta)              lód z grzbietu rozpryskuje się na tafle

	k = kontekst fazy jak w ScenkiWalki (A, D, kier, od, punkt, ziemia, s, krytyk, unik, czas).
	Użycie: require(EfektyLodowca).zarejestruj(Efekty3D, ScenkiWalki)
]]
local M = {}
local los = Random.new()
local rad = math.rad
local V = Vector3.new
local PI2 = 2 * math.pi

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
-- lód: od światła do granatu (tło krainy jest jasnoniebieskie, więc kształty trzyma ciemny brzeg)
local LOD = paleta({ "#F4FCFF", "#7FDBFF", "#2E9BE6", "#1F5FB8", "#2B3A86" })
local SNIEG = paleta({ "#FFFFFF", "#E8F2FF", "#B9CFF2", "#8E9BDC" })
local ZORZA = paleta({ "#FF5FC4", "#B45CF0", "#5B7BFF", "#2FE0C0" })
local MECH = paleta({ "#B6E04A", "#6FB52C", "#3F8A2E", "#2A5A3C" })
local KAMIEN = paleta({ "#8B7FC0", "#5E5496", "#423A72", "#2C2654" })
local MUSZLA = hex("#FFD9A0")
local POMARANCZ = hex("#FF8A24")
local WODA = paleta({ "#E6FFFF", "#58D6F2", "#1E92D8", "#22499C" })
local SOL = paleta({ "#FFFFFF", "#FFD3EE", "#FF9ED6" })
local CIEN = hex("#2B2A66")

------------------------------------------------------------------ krzywe
local function gladko(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function wybicie(x: number): number
	x = math.clamp(x, 0, 1)
	return 1 - (1 - x) ^ 4
end
local function sprezyscie(x: number): number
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
local function wokol(kat: number, R: number, y: number): Vector3
	return V(math.cos(kat) * R, y, math.sin(kat) * R)
end

------------------------------------------------------------------ pula brył (wspólna z ScenkiWalki: te same nazwy kształtów)
local function wez(fx, ksztalt: string, kolor: Color3, mat: any): any
	fx.pulaBryl = fx.pulaBryl or {}
	local pula = fx.pulaBryl[ksztalt]
	if not pula then
		pula = {}
		fx.pulaBryl[ksztalt] = pula
	end
	local p = table.remove(pula)
	if not p then
		p = fx:czesc({ Name = "Scenka_" .. ksztalt, Size = Vector3.one * 0.05, Klasa = if ksztalt == "klin" then "WedgePart" else "Part" })
		if ksztalt == "kula" then
			p.Shape = Enum.PartType.Ball
		elseif ksztalt == "walec" then
			p.Shape = Enum.PartType.Cylinder
		end
	end
	p.Color = kolor
	p.Material = mat or GLADKI
	p.Transparency = 1
	return p
end
local function oddaj(fx, ksztalt: string, p: any)
	p.Transparency = 1
	p.Size = Vector3.one * 0.05
	table.insert(fx.pulaBryl[ksztalt], p)
end

--[[ Zestaw: bryły jednego kształtu prowadzone jedną funkcją. ustaw(wiek, d) rusza bryłami i zwraca false na końcu.
	Prawie każdy efekt niżej to jeden zestaw, więc sprzątanie jest w jednym miejscu. ]]
local function zestaw(fx, bryly, ustaw)
	local wiek = 0
	return fx:dodaj({
		krok = function(_, d)
			wiek += d
			return ustaw(wiek, d) ~= false
		end,
		zniszcz = function()
			for _, b in bryly do
				oddaj(fx, b.ks, b.p)
			end
		end,
	})
end
local function bryla(fx, bryly, ks: string, kolor: Color3, mat: any): any
	local b = { ks = ks, p = wez(fx, ks, kolor, mat) }
	table.insert(bryly, b)
	return b.p
end
local function pokaz(p, cf: CFrame, x: number, y: number, z: number)
	if x < 0.03 or y < 0.03 or z < 0.03 then
		p.Transparency = 1
		return
	end
	p.Size = V(x, y, z)
	p.CFrame = cf
	p.Transparency = 0
end
local function po(fx, t: number, f)
	return zestaw(fx, {}, function(wiek)
		if wiek >= t then
			f()
			return false
		end
		return true
	end)
end

------------------------------------------------------------------ cegiełki
-- kłęby: pęcznieją przez 22% życia, potem kurczą się do zera; kolor schodzi po palecie
local function kleby(fx, lista, hamowanie: number, unoszenie: number)
	local bryly = {}
	for _, k in lista do
		k.p = bryla(fx, bryly, "kula", k.paleta[1], k.mat)
	end
	return zestaw(fx, bryly, function(wiek, d)
		local zyje = false
		for _, k in lista do
			local w = wiek - (k.opoz or 0)
			local u = w / k.zycie
			if u >= 1 then
				k.p.Transparency = 1
			else
				zyje = true
				if u >= 0 then
					k.v = k.v * math.exp(-hamowanie * d) + V(0, unoszenie * d, 0)
					k.poz += k.v * d
					local g = if u < 0.22 then 0.35 + 0.65 * wybicie(u / 0.22) else 1 - ((u - 0.22) / 0.78) ^ 2.2
					local e = k.r * 2 * g
					pokaz(k.p, CFrame.new(k.poz), e, e, e)
					k.p.Color = zPalety(k.paleta, u)
				end
			end
		end
		return zyje
	end)
end
local function wieniec(fx, srodek: Vector3, ile: number, R: number, predkosc: number, rozm: number, zycie: number, pal: { Color3 }, wGore: number, opoz: number)
	local lista = {}
	for i = 1, ile do
		local kat = (i + r(-0.25, 0.25)) / ile * PI2
		lista[i] = { poz = srodek + wokol(kat, R, 0.2), v = wokol(kat, predkosc * r(0.75, 1.15), wGore * r(0.5, 1.2)), r = rozm * r(0.7, 1.15), zycie = zycie * r(0.75, 1.1),
			paleta = pal, opoz = opoz * r(0.7, 1.3) }
	end
	return kleby(fx, lista, 3.5, 1.5)
end

-- odłamki: lecą w stożku wokół kier, koziołkują, odbijają się raz od ziemi i kurczą
local function odlamki(fx, poz: Vector3, kier: Vector3, rozrzut: number, kolory: { Color3 }, ile: number, predkosc: number, rozm: number, czas: number, podloga: number, ks: string, opoz: number)
	local bryly, lista = {}, {}
	for i = 1, ile do
		local s = rozm * r(0.6, 1.2)
		local v = kier + V(r(-1, 1), r(-0.5, 1), r(-1, 1)) * rozrzut
		lista[i] = { p = bryla(fx, bryly, ks, kolory[(i - 1) % #kolory + 1], GLADKI), poz = poz, v = v.Unit * predkosc * r(0.55, 1.15), a = s, b = s * r(0.55, 0.8), c = s * r(0.8, 1.3),
			obr = CFrame.Angles(r(0, 6), r(0, 6), 0), w = V(r(-9, 9), r(-9, 9), r(-9, 9)), z = czas * r(0.7, 1) }
	end
	return zestaw(fx, bryly, function(wiek, d)
		wiek -= opoz
		if wiek < 0 then
			return true
		end
		for _, o in lista do
			local u = math.min(wiek / o.z, 1)
			o.v += V(0, -42 * d, 0)
			o.poz += o.v * d
			if o.poz.Y < podloga + 0.15 and o.v.Y < 0 then
				o.poz = V(o.poz.X, podloga + 0.15, o.poz.Z)
				o.v = V(o.v.X * 0.5, o.v.Y * -0.35, o.v.Z * 0.5)
			end
			o.obr *= CFrame.Angles(o.w.X * d, o.w.Y * d, o.w.Z * d)
			local g = 1 - u ^ 3
			pokaz(o.p, CFrame.new(o.poz) * o.obr, o.a * g, o.b * g, o.c * g)
		end
		return wiek < czas
	end)
end

-- pierścień z odcinków w płaszczyźnie prostopadłej do osi Z; rośnie (albo kurczy się, gdy r1 < r0) i cienieje do zera
local function pierscien(fx, cf: CFrame, kolor: Color3, r0: number, r1: number, czas: number, opoz: number, grubosc: number, mat: any)
	local N = 16
	local bryly = {}
	for _ = 1, N do
		bryla(fx, bryly, "blok", kolor, mat or GLADKI)
	end
	return zestaw(fx, bryly, function(wiek)
		local u = (wiek - opoz) / czas
		if u < 0 then
			return true
		end
		local R = r0 + (r1 - r0) * wybicie(u)
		local g = grubosc * (if r1 < r0 then math.min(1, 0.3 + 1.2 * u) * (if u > 0.85 then (1 - u) / 0.15 else 1) else 1 - u * u)
		for i, b in bryly do
			pokaz(b.p, cf * CFrame.Angles(0, 0, i / N * PI2) * CFrame.new(0, R, 0), PI2 * R / N * 1.1, math.max(g, 0.031), 0.16)
		end
		return u < 1
	end)
end
local function naZiemi(poz: Vector3): CFrame
	return CFrame.new(poz + V(0, 0.14, 0)) * CFrame.Angles(rad(90), 0, 0)
end
local function doKamery(poz: Vector3, blizej: number): CFrame
	local kam = workspace.CurrentCamera.CFrame.Position
	local v = kam - poz
	return CFrame.lookAt(poz + v.Unit * math.min(blizej, v.Magnitude * 0.4), kam)
end

-- zbieranie: drobiny lecą po spirali do środka (srodek może być funkcją), coraz gęściej; ostatnie 15% czasu to cisza
local function zbieranie(fx, srodek, kolory: { Color3 }, ile: number, R: number, czas: number, rozm: number, ks: string)
	local bryly, lista = {}, {}
	for i = 1, ile do
		local kier = V(r(-1, 1), r(-0.35, 1), r(-1, 1)).Unit
		lista[i] = { p = bryla(fx, bryly, ks, kolory[(i - 1) % #kolory + 1], GLADKI), kier = kier, t0 = czas * 0.55 * ((i - 1) / ile) ^ 0.7, R = R * r(0.75, 1.2), s = rozm * r(0.7, 1.2), kr = r(1.5, 3) }
	end
	local koniec = czas * 0.86
	return zestaw(fx, bryly, function(wiek)
		local c = if type(srodek) == "function" then srodek() else srodek
		for _, o in lista do
			local u = (wiek - o.t0) / (koniec - o.t0)
			if u <= 0 or u >= 1 then
				o.p.Transparency = 1
			else
				local R2 = o.R * (1 - u * u)
				local poz = c + (CFrame.Angles(0, o.kr * u, 0) * CFrame.new(o.kier * R2)).Position
				local g = o.s * math.min(1, u * 5) * (1 - 0.6 * u)
				pokaz(o.p, CFrame.lookAt(poz, c + V(0, 0.01, 0)), g * 0.7, g * 0.7, g * (0.8 + 1.6 * u))
			end
		end
		return wiek < koniec
	end)
end

--[[ Kry: tafle lodu ułożone w wieniec odchylają się od środka jak płatki, stoją chwilę i opadają.
	Każda tafla ma granatowy spód i jasny wierzch. ]]
local function kry(fx, ziemia: Vector3, ile: number, R: number, szer: number, dlug: number, kat: number, trwa: number, wierzch: Color3, spod: Color3, opoz: number)
	local bryly, lista = {}, {}
	for i = 1, ile do
		lista[i] = { a = bryla(fx, bryly, "blok", spod, GLADKI), b = bryla(fx, bryly, "blok", wierzch, GLADKI), az = (i + r(-0.15, 0.15)) / ile * PI2, k = kat * r(0.75, 1.15), s = szer * r(0.8, 1.15), d = dlug * r(0.8, 1.2), o = opoz + r(0, 0.05) }
	end
	return zestaw(fx, bryly, function(wiek)
		for _, o in lista do
			local w = wiek - o.o
			local otw = sprezyscie(w / 0.2)
			local zam = gladko((w - trwa) / 0.35)
			local pion = o.k * otw * (1 - 0.7 * zam)
			local g = (1 - zam) * math.min(1, otw * 2)
			-- zawias na wewnętrznym brzegu tafli, tafla unosi się od strony środka
			local cf = CFrame.new(ziemia) * CFrame.Angles(0, o.az, 0) * CFrame.new(0, 0.1, R + o.d) * CFrame.Angles(pion, 0, 0) * CFrame.new(0, 0, o.d * -0.5)
			if w > 0 then
				pokaz(o.a, cf, o.s * g, 0.5 * g, o.d * g)
				pokaz(o.b, cf * CFrame.new(0, 0.3 * g, 0), o.s * 0.92 * g, 0.16 * g, o.d * 0.92 * g)
			end
		end
		return wiek < trwa + opoz + 0.45
	end)
end

--[[ Kryształ: graniastosłup z dwóch skrzyżowanych bloków i ostrza (oś +Y). Zwraca funkcję ustaw(cf, wys, szer). ]]
local function krysztal(fx, bryly, jasny: Color3, ciemny: Color3)
	local a, b = bryla(fx, bryly, "blok", ciemny, GLADKI), bryla(fx, bryly, "blok", jasny, GLADKI)
	local c, d = bryla(fx, bryly, "klin", jasny, GLADKI), bryla(fx, bryly, "klin", ciemny, GLADKI)
	return function(cf: CFrame, H: number, W: number)
		local h1 = H * 0.68
		pokaz(a, cf * CFrame.new(0, h1 / 2, 0), W, h1, W * 0.7)
		pokaz(b, cf * CFrame.new(0, h1 / 2, 0), W * 0.62, h1 * 0.995, W * 0.86)
		pokaz(c, cf * CFrame.new(0, h1 + H * 0.16, W * -0.175), W, H * 0.32, W * 0.35)
		pokaz(d, cf * CFrame.new(0, h1 + H * 0.16, W * 0.175) * CFrame.Angles(0, math.pi, 0), W, H * 0.32, W * 0.35)
	end
end

-- krople w koronę: łuki wody w dookolnym plusku
local function korona(fx, srodek: Vector3, ile: number, predkosc: number, wGore: number, rozm: number, pal: { Color3 }, opoz: number)
	local lista = {}
	for i = 1, ile do
		local kat = (i + r(-0.3, 0.3)) / ile * PI2
		lista[i] = { poz = srodek, v = wokol(kat, predkosc * r(0.7, 1.15), wGore * r(0.75, 1.2)), r = rozm * r(0.55, 1.2), zycie = r(0.5, 0.75), paleta = pal, opoz = opoz }
	end
	return kleby(fx, lista, 0.3, -38)
end

-- plama cienia / wody na lodzie
local function plama(fx, ziemia: Vector3, promien: number, kolor: Color3, narasta: number, trwa: number, znika: number)
	local bryly = {}
	local p = bryla(fx, bryly, "walec", kolor, GLADKI)
	return zestaw(fx, bryly, function(wiek)
		local w = wybicie(wiek / narasta) * (1 - gladko((wiek - narasta - trwa) / znika)) * promien * 2
		pokaz(p, CFrame.new(ziemia + V(0, 0.06, 0)) * CFrame.Angles(0, 0, rad(90)), 0.08, w, w)
		return wiek < narasta + trwa + znika
	end)
end

local function pktA(k, nazwa: string, wys: number): Vector3
	local b = k.A:punkt(nazwa)
	return if b then b.Position else k.A:cfZiemi().Position + V(0, k.A.wpis.wysokosc * wys, 0)
end

------------------------------------------------------------------ scenki ataków
local Scenki = {}
M.SCENKI = Scenki

-- BOWLING: w lodzie przed celem stają kręgle; mała i średnia kula zbijają po dwa, duża resztę
local function kregiel(fx, bryly)
	local t, s, g, c = bryla(fx, bryly, "walec", LOD[2], GLADKI), bryla(fx, bryly, "walec", POMARANCZ, GLADKI), bryla(fx, bryly, "kula", LOD[1], GLADKI), bryla(fx, bryly, "kula", LOD[3], GLADKI)
	local bok = CFrame.Angles(0, 0, rad(90))
	return function(cf: CFrame, h: number)
		pokaz(c, cf * CFrame.new(0, h * 0.24, 0), h * 0.46, h * 0.46, h * 0.46)
		pokaz(t, cf * CFrame.new(0, h * 0.52, 0) * bok, h * 0.5, h * 0.27, h * 0.27)
		pokaz(s, cf * CFrame.new(0, h * 0.66, 0) * bok, h * 0.1, h * 0.31, h * 0.31)
		pokaz(g, cf * CFrame.new(0, h * 0.86, 0), h * 0.32, h * 0.32, h * 0.32)
	end
end
Scenki.kregle = {
	start = function(fx, k)
		local bok = k.kier:Cross(Vector3.yAxis)
		local bryly, lista = {}, {}
		local HIT = { k.czas - 0.4, k.czas - 0.4, k.czas - 0.23, k.czas - 0.23, k.czas, k.czas }
		local MIEJSCE = { { -1.7, -2.3 }, { -2.9, -1.4 }, { 1.7, -2.3 }, { 2.9, -1.4 }, { -2.3, 0.5 }, { 2.3, 0.5 } }
		for i, m in MIEJSCE do
			local kier = (bok * (m[1] * 0.5 + r(-0.4, 0.4)) + k.kier * r(0.7, 1.2) + V(0, r(0.7, 1.2), 0)).Unit
			lista[i] = { u = kregiel(fx, bryly), poz = k.ziemia + (bok * m[1] + k.kier * m[2]) * k.s, v = kier * r(11, 15), t = HIT[i] + 0.02, h = r(2.0, 2.4) * k.s, w = r(9, 15), os = r(-1, 1) }
		end
		zestaw(fx, bryly, function(wiek, d)
			local zyje = false
			for i, o in lista do
				local w = wiek - o.t
				if w < 0 then
					zyje = true
					o.u(CFrame.new(o.poz), o.h * sprezyscie((wiek - i * 0.02) / 0.18))
				elseif w < 0.75 then
					zyje = true
					o.v += V(0, -34 * d, 0)
					o.poz += o.v * d
					o.u(CFrame.new(o.poz) * CFrame.Angles(o.w * w, o.os * 5 * w, o.os * 9 * w) * CFrame.new(0, o.h * -0.3, 0), o.h * (1 - (w / 0.75) ^ 4))
				end
			end
			return zyje
		end)
		for i, t in { HIT[1], HIT[3] } do -- dwa mniejsze uderzenia przed głównym
			local p = k.ziemia + bok * (if i == 1 then -1.8 else 1.8) * k.s - k.kier * 1.6 * k.s
			po(fx, t, function()
				pierscien(fx, naZiemi(p), MECH[2], 0.3, 2.0 * k.s, 0.3, 0, 0.34, GLADKI)
				odlamki(fx, p + V(0, 1, 0), k.kier + V(0, 0.8, 0), 0.9, MECH, 6, 13, 0.5 * k.s, 0.5, k.ziemia.Y, "blok", 0)
			end)
		end
	end,
	trafienie = function(fx, k)
		local s = k.s
		pierscien(fx, naZiemi(k.ziemia), MECH[2], 0.8 * s, 4.6 * s, 0.42, 0, 0.6 * s, GLADKI)
		pierscien(fx, naZiemi(k.ziemia), LOD[1], 0.5 * s, 5.6 * s, 0.5, 0.06, 0.3 * s, NEON)
		odlamki(fx, k.punkt, k.kier * 0.6 + V(0, 0.8, 0), 0.9, MECH, 12, 17, 0.72 * s, 0.75, k.ziemia.Y, "blok", 0.02)
		wieniec(fx, k.ziemia, 8, 1.4 * s, 9, 0.75 * s, 0.6, SNIEG, 2, 0.05)
	end,
}

-- COLD FLASH: cztery narożniki wizjera lecą do celu i zaciskają się, flesz, cel stoi w wielkim zdjęciu, które opada
local function naroznik(fx, bryly, kolor: Color3)
	local a, b = bryla(fx, bryly, "blok", kolor, GLADKI), bryla(fx, bryly, "blok", kolor, GLADKI)
	return function(cf: CFrame, sx: number, sy: number, dl: number, g: number)
		pokaz(a, cf * CFrame.new(sx * dl * -0.5, 0, 0), dl + g, g, g)
		pokaz(b, cf * CFrame.new(0, sy * dl * -0.5, 0), g, dl + g, g)
	end
end
local ROGI = { { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 } }
local function wizjer(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local cel = if opcje.chybiony then do_ + (do_ - od).Unit * 6 + V(0, 1.2, 0) else do_
	local bryly, rogi = {}, {}
	for i = 1, 4 do
		rogi[i] = naroznik(fx, bryly, ZORZA[i])
	end
	local kon = false
	return zestaw(fx, bryly, function(wiek)
		local u = math.min(wiek / math.max(czas, 0.01), 1)
		local p = od:Lerp(cel, gladko(u))
		-- w locie wizjer obraca się przodem do kamery i zaciska z luźnej ramki do kadru celu
		local kam = doKamery(p, 1.5 * u)
		local W = 1.0 + 2.6 * math.sin(math.pi * u * 0.62)
		for i, q in ROGI do
			rogi[i](kam * CFrame.Angles(0, 0, (1 - gladko(u)) * 2.4) * CFrame.new(q[1] * W, q[2] * W, 0), q[1], q[2], 0.5 + 0.7 * u, 0.34)
		end
		if u >= 1 then
			if opcje.naKoniec and not kon then
				kon = true
				task.spawn(opcje.naKoniec)
			end
			return false
		end
		return true
	end)
end
Scenki.zdjecie = {
	start = function(fx, k)
		zbieranie(fx, function()
			return pktA(k, "Pocisk", 0.7)
		end, ZORZA, 18, 3.4, k.czas, 0.42, "blok")
		pierscien(fx, CFrame.lookAt(pktA(k, "Pocisk", 0.7) + k.kier * 0.4, k.punkt), LOD[1], 2.4, 0.35, k.czas * 0.8, 0, 0.3, NEON)
	end,
	wypuszczenie = function(fx, k)
		local cf = CFrame.lookAt(k.od, k.punkt)
		pierscien(fx, cf * CFrame.new(0, 0, -0.6), LOD[1], 0.4, 3.0, 0.26, 0, 0.5, NEON)
		pierscien(fx, cf * CFrame.new(0, 0, -1.6), ZORZA[1], 0.3, 2.1, 0.3, 0.04, 0.34, GLADKI)
	end,
	trafienie = function(fx, k)
		local s = k.s
		local srodek = k.ziemia + V(0, k.D.wpis.wysokosc * 0.54, 0)
		local W, H = 3.6 * s, 4.0 * s
		local bryly = {}
		local ramka = {}
		-- ramka zdjęcia: cztery białe listwy (dolna szersza, jak w zdjęciu z aparatu natychmiastowego) i kolorowy brzeg
		for i, q in { { 0, 1, 0.42 }, { 0, -1, 1.0 }, { 1, 0, 0.42 }, { -1, 0, 0.42 } } do
			ramka[i] = { q = q, a = bryla(fx, bryly, "blok", LOD[1], GLADKI), b = bryla(fx, bryly, "blok", LOD[4], GLADKI) }
		end
		local flesz = bryla(fx, bryly, "blok", LOD[1], NEON)
		local cf0 = doKamery(srodek, 2.4)
		local prz = rad(-6)
		zestaw(fx, bryly, function(wiek)
			local otw = wybicie(wiek / 0.07)
			local w = 1.5 - 0.5 * otw
			local spad = math.max(0, wiek - 0.95)
			local z = 1 - gladko((wiek - 1.15) / 0.25)
			local cf = cf0 * CFrame.new(0, spad * spad * -16, 0) * CFrame.Angles(0, 0, prz * otw + spad * 1.6)
			for _, l in ramka do
				local q, g = l.q, l.q[3] * s
				local x, y = q[1] * (W / 2 + g / 2) * w, q[2] * (H / 2 + g / 2) * w
				local lx = if q[1] == 0 then W * w + 0.84 * s else g
				local ly = if q[1] == 0 then g else H * w
				pokaz(l.a, cf * CFrame.new(x, y, 0), lx * z, ly * z, 0.2)
				pokaz(l.b, cf * CFrame.new(x, y, 0.14), (lx + 0.26) * z, (ly + 0.26) * z, 0.16)
			end
			-- flesz: jasna szyba na ułamek sekundy, zwija się w poziomą kreskę
			local f = 1 - math.clamp(wiek / 0.1, 0, 1)
			pokaz(flesz, cf * CFrame.new(0, 0, 0.3), W * w * (0.4 + 0.6 * f), H * w * f * f, 0.1)
			return wiek < 1.4
		end)
		-- szron: kryształki wyrastają u stóp i w rogach zdjęcia
		local br2, kr = {}, {}
		for i = 1, 7 do
			local kat = i / 7 * PI2 + 0.3
			kr[i] = { u = krysztal(fx, br2, LOD[2], LOD[3]), cf = CFrame.new(k.ziemia + wokol(kat, 1.5 * s, 0)) * CFrame.Angles(math.sin(kat) * 0.45, 0, math.cos(kat) * -0.45), h = r(1.0, 1.9) * s, o = 0.06 + i * 0.012 }
		end
		zestaw(fx, br2, function(wiek)
			for _, o in kr do
				local g = sprezyscie((wiek - o.o) / 0.2) * (1 - gladko((wiek - 1.0) / 0.35))
				o.u(o.cf, o.h * g, 0.62 * s * g)
			end
			return wiek < 1.4
		end)
		for i = 1, 3 do
			pierscien(fx, cf0 * CFrame.new(0, 0, 0.5), ZORZA[i], 2.4 * s, (4.0 + 0.7 * i) * s, 0.36 + 0.06 * i, 0.03 * i, 0.3 * s, GLADKI)
		end
		wieniec(fx, k.ziemia, 8, 1.4 * s, 6, 0.55 * s, 0.6, SNIEG, 1.5, 0.06)
	end,
}

-- TOPPLE: cień płyty rośnie na lodzie; uderzenie, kry odchylają się od środka, muszle i kamienie lecą na boki
Scenki.plyta = {
	start = function(fx, k)
		plama(fx, k.ziemia, 3.4 * k.s, CIEN, math.max(0.2, k.czas), 0.02, 0.1)
		zbieranie(fx, k.ziemia + V(0, 0.4, 0), { SNIEG[1], SNIEG[3], KAMIEN[1] }, 14, 4.4 * k.s, k.czas, 0.5, "blok")
	end,
	trafienie = function(fx, k)
		local s, g = k.s, k.ziemia
		kry(fx, g, 9, 1.9 * s, 2.0 * s, 2.1 * s, rad(46), 0.75, LOD[1], LOD[4], 0)
		pierscien(fx, naZiemi(g), KAMIEN[1], 1.0 * s, 6.0 * s, 0.45, 0.02, 0.8 * s, GLADKI)
		pierscien(fx, naZiemi(g), LOD[1], 0.8 * s, 7.2 * s, 0.55, 0.08, 0.36 * s, NEON)
		odlamki(fx, g + V(0, 0.6, 0), V(0, 1, 0), 0.85, { KAMIEN[1], KAMIEN[2], KAMIEN[3], MUSZLA }, 11, 20, 0.75 * s, 0.85, g.Y, "blok", 0.03)
		wieniec(fx, g, 12, 2.0 * s, 10, 0.95 * s, 0.65, SNIEG, 2.5, 0.06)
	end,
}

-- BREACH: cień z bąblami płynie pod lodem do celu, słup wody w miejscu wyskoku, przy upadku korona z kry i wody
Scenki.wynurzenie = {
	start = function(fx, k)
		local a = k.A:cfZiemi().Position
		local cel = a + k.kier * math.min(5.0, (k.ziemia - a).Magnitude * 0.42) -- tu klip wynurza narwala
		local plynie = math.max(0.25, k.czas - 0.57) -- 0,57 s przed trafieniem narwal przebija lód
		local bryly = {}
		local c1, c2 = bryla(fx, bryly, "walec", WODA[4], GLADKI), bryla(fx, bryly, "walec", WODA[3], GLADKI)
		local bable = {}
		for i = 1, 14 do
			bable[i] = { p = bryla(fx, bryly, "kula", if i % 3 == 0 then WODA[1] else WODA[2], GLADKI), t = 0.3 + 0.66 * i / 14, b = r(-1, 1), s = r(0.35, 0.75) }
		end
		local bok = k.kier:Cross(Vector3.yAxis)
		zestaw(fx, bryly, function(wiek)
			local u = math.clamp(wiek / plynie, 0, 1)
			local p = a:Lerp(cel, gladko(u))
			local g = math.min(1, u * 6) * (1 - gladko((wiek - plynie) / 0.12))
			local cf = CFrame.lookAt(p + V(0, 0.07, 0), p + V(0, 0.07, 0) + k.kier)
			pokaz(c1, cf * CFrame.Angles(0, 0, rad(90)), 0.08, 3.4 * g, 5.2 * g)
			pokaz(c2, cf * CFrame.new(0, 0.05, 0.4) * CFrame.Angles(0, 0, rad(90)), 0.08, 2.0 * g, 3.4 * g)
			for _, b in bable do
				local w = (wiek - b.t * plynie) / 0.3
				if w > 0 and w < 1 then
					local e = b.s * math.sin(math.pi * w)
					pokaz(b.p, CFrame.new(a:Lerp(cel, gladko(b.t)) + bok * b.b * 1.2 + V(0, 0.2 + w * 1.2, 0)), e, e, e)
				else
					b.p.Transparency = 1
				end
			end
			return wiek < plynie + 0.35
		end)
		po(fx, plynie, function() -- przebicie lodu
			local slup = {}
			for i = 1, 16 do
				slup[i] = { poz = cel + V(r(-0.7, 0.7), 0, r(-0.7, 0.7)), v = V(r(-4, 4), r(13, 26), r(-4, 4)), r = r(0.6, 1.2), zycie = r(0.45, 0.75), paleta = WODA, opoz = r(0, 0.07) }
			end
			kleby(fx, slup, 0.4, -40)
			odlamki(fx, cel, V(0, 1, 0), 0.8, { LOD[1], LOD[2], LOD[4] }, 9, 17, 1.0, 0.7, k.ziemia.Y, "blok", 0)
			pierscien(fx, naZiemi(cel), LOD[1], 0.6, 3.4, 0.35, 0, 0.5, NEON)
		end)
	end,
	trafienie = function(fx, k)
		local s, g = k.s, k.ziemia
		plama(fx, g, 3.0 * s, WODA[3], 0.12, 0.65, 0.4)
		kry(fx, g, 7, 2.3 * s, 1.9 * s, 1.7 * s, rad(58), 0.7, LOD[1], LOD[3], 0.02)
		korona(fx, g + V(0, 0.4, 0), 20, 8.5 * s, 15, 0.62 * s, WODA, 0)
		korona(fx, g + V(0, 0.4, 0), 12, 4.5 * s, 20, 0.5 * s, { WODA[1], WODA[2], WODA[3] }, 0.05)
		pierscien(fx, naZiemi(g), WODA[2], 1.0 * s, 6.2 * s, 0.45, 0.02, 0.7 * s, GLADKI)
	end,
}

-- BRINE SPOUT: krople ściągają się do pyska, łuk solanki z kostkami soli, cel obrasta kostkami, które potem odpadają
local function strugaSolanki(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local cel = if opcje.chybiony then do_ + (do_ - od).Unit * 6 + V(0, 1.2, 0) else do_
	local N, luk = 26, opcje.luk or 2.2
	local bryly, lista = {}, {}
	for i = 1, N do
		local sol = i % 4 == 0
		lista[i] = { p = bryla(fx, bryly, if sol then "blok" else "kula", if sol then SOL[1 + i % 3] else WODA[1 + i % 3], GLADKI), o = (i - 1) / N * 0.62, s = (if sol then 0.7 else 1.15) * r(0.75, 1.2), dx = r(-0.28, 0.28), dy = r(-0.28, 0.28), kr = r(-8, 8) }
	end
	local bok = (cel - od):Cross(Vector3.yAxis).Unit
	local dolecial = false
	return zestaw(fx, bryly, function(wiek)
		local zyje = false
		for _, o in lista do
			local u = (wiek - o.o * czas) / czas
			if u >= 1 then
				o.p.Transparency = 1
			else
				zyje = true
				if u > 0 then
					local p = od:Lerp(cel, u) + V(0, luk * 4 * u * (1 - u) + o.dy * (1 + u), 0) + bok * o.dx * (1 + 1.6 * u)
					local e = o.s * (0.55 + 0.75 * u)
					pokaz(o.p, CFrame.new(p) * CFrame.Angles(wiek * o.kr, wiek * o.kr * 0.7, 0), e, e, e)
				end
			end
		end
		if wiek >= czas and not dolecial then
			dolecial = true
			if opcje.naKoniec then
				task.spawn(opcje.naKoniec)
			end
		end
		return zyje
	end)
end
Scenki.solanka = {
	start = function(fx, k)
		zbieranie(fx, function()
			return pktA(k, "Pocisk", 0.6)
		end, { WODA[1], WODA[2], WODA[3], SOL[2] }, 18, 3.0, k.czas, 0.5, "kula")
	end,
	wypuszczenie = function(fx, k)
		local cf = CFrame.lookAt(k.od, k.punkt + V(0, 4, 0))
		pierscien(fx, cf * CFrame.new(0, 0, -0.5), WODA[2], 0.3, 1.9, 0.28, 0, 0.36, GLADKI)
		pierscien(fx, cf * CFrame.new(0, 0, -1.4), WODA[1], 0.2, 1.3, 0.26, 0.05, 0.26, NEON)
	end,
	trafienie = function(fx, k)
		local s, h = k.s, k.D.wpis.wysokosc
		korona(fx, k.punkt, 16, 7 * s, 9, 0.5 * s, WODA, 0)
		plama(fx, k.ziemia, 2.4 * s, WODA[2], 0.15, 0.7, 0.35)
		pierscien(fx, doKamery(k.punkt, 1.4), WODA[1], 0.5 * s, 3.2 * s, 0.32, 0, 0.34 * s, NEON)
		-- sól: kostki wyskakują na brzegach sylwetki (nie na twarzy), stoją i odpadają po kolei
		local bryly, sol = {}, {}
		for i = 1, 18 do
			local kat = i / 18 * PI2
			local y = (0.12 + 0.5 * ((i * 7) % 18) / 18) * h
			local R = (1.35 + r(-0.1, 0.25)) * s
			sol[i] = { p = bryla(fx, bryly, "blok", SOL[1 + i % 3], GLADKI), poz = k.ziemia + wokol(kat, R, y), obr = CFrame.Angles(r(0, 1.5), r(0, 1.5), r(0, 1.5)), e = r(0.55, 1.05) * s, o = 0.03 + r(0, 0.1), spada = 0.85 + i * 0.015, v = wokol(kat, 3.5, 2) }
		end
		zestaw(fx, bryly, function(wiek)
			for _, o in sol do
				local w = math.max(0, wiek - o.spada)
				local e = o.e * sprezyscie((wiek - o.o) / 0.16) * (1 - (w / 0.45) ^ 3)
				if w < 0.45 then
					pokaz(o.p, CFrame.new(o.poz + o.v * w + V(0, -16 * w * w, 0)) * o.obr * CFrame.Angles(w * 6, 0, w * 4), e, e, e)
				else
					o.p.Transparency = 1
				end
			end
			return wiek < 1.6
		end)
	end,
}

-- TUSK QUAKE: kły walą w lód, pęknięcie biegnie zygzakiem do celu, dwa lodowe kły wyrastają i zamykają się nad nim
local function rysa(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local ziemiaY = if opcje.ziemia then opcje.ziemia else math.min(od.Y, do_.Y) - 2.6
	local a, b = V(od.X, ziemiaY, od.Z), V(do_.X, ziemiaY, do_.Z)
	if opcje.chybiony then
		b += (b - a).Unit * 5
	end
	local kier = (b - a).Unit
	local bok = kier:Cross(Vector3.yAxis)
	local N = 9
	local pkt = { a }
	for i = 1, N do
		pkt[i + 1] = a:Lerp(b, i / N) + bok * (if i == N then 0 else (if i % 2 == 0 then 0.55 else -0.55) * r(0.6, 1.2))
	end
	local bryly, seg = {}, {}
	for i = 1, N do
		local cf = CFrame.lookAt((pkt[i] + pkt[i + 1]) * 0.5 + V(0, 0.08, 0), pkt[i + 1] + V(0, 0.08, 0))
		seg[i] = { r = bryla(fx, bryly, "blok", LOD[5], GLADKI), g = bryla(fx, bryly, "blok", LOD[2], NEON), l = bryla(fx, bryly, "blok", LOD[1], GLADKI), p = bryla(fx, bryly, "blok", LOD[2], GLADKI), cf = cf, dl = (pkt[i + 1] - pkt[i]).Magnitude, t = (i - 0.6) / N * czas,
			s = r(0.8, 1.25) }
	end
	local dolecial = false
	return zestaw(fx, bryly, function(wiek)
		for _, o in seg do
			local w = wiek - o.t
			if w > 0 then
				local z = 1 - gladko((w - 0.55) / 0.5)
				local otw = wybicie(w / 0.12)
				pokaz(o.r, o.cf, 0.95 * otw * z, 0.1, o.dl * 1.08)
				pokaz(o.g, o.cf * CFrame.new(0, 0.05, 0), 0.4 * otw * z * (1 - gladko(w / 0.5)), 0.1, o.dl)
				-- tafle po obu stronach stają dęba w chwili, gdy mija je czoło pęknięcia
				local dab = sprezyscie(w / 0.14) * (1 - 0.8 * gladko((w - 0.2) / 0.3))
				local e = o.s * z
				pokaz(o.l, o.cf * CFrame.new(-1.15 * o.s, 0.1, 0) * CFrame.Angles(0, 0, rad(-52) * dab) * CFrame.new(0.1, 0.1, 0), 1.7 * e, 0.42 * e, o.dl * 0.85 * z)
				pokaz(o.p, o.cf * CFrame.new(1.15 * o.s, 0.1, 0) * CFrame.Angles(0, 0, rad(52) * dab) * CFrame.new(-0.1, 0.1, 0), 1.7 * e, 0.42 * e, o.dl * 0.85 * z)
			end
		end
		if wiek >= czas and not dolecial then
			dolecial = true
			if opcje.naKoniec then
				task.spawn(opcje.naKoniec)
			end
		end
		return wiek < czas + 1.1
	end)
end
Scenki.kly = {
	start = function(fx, k)
		zbieranie(fx, function()
			return pktA(k, "Bron", 0.5)
		end, { LOD[1], LOD[2], LOD[3] }, 20, 4.2, k.czas, 0.6, "blok")
	end,
	wypuszczenie = function(fx, k)
		local g = V(k.od.X, k.ziemia.Y, k.od.Z)
		pierscien(fx, naZiemi(g), LOD[1], 0.6, 4.6, 0.36, 0, 0.6, NEON)
		odlamki(fx, g, V(0, 1, 0), 0.8, { LOD[1], LOD[2], LOD[4] }, 10, 16, 0.9, 0.6, k.ziemia.Y, "blok", 0)
		wieniec(fx, g, 8, 1.2, 8, 0.8, 0.5, SNIEG, 2, 0.03)
	end,
	trafienie = function(fx, k)
		local s, g = k.s, k.ziemia
		-- kły stoją w płaszczyźnie ekranu: po lewej i prawej stronie celu, żeby go nie zasłonić
		local kam = (workspace.CurrentCamera.CFrame.Position - g) * V(1, 0, 1)
		local bok = kam.Unit:Cross(Vector3.yAxis)
		local bryly, kly = {}, {}
		local N = 7
		for _, zn in { 1, -1 } do
			for i = 1, N do
				table.insert(kly, { a = bryla(fx, bryly, "walec", if i <= 2 then LOD[4] elseif i <= 4 then LOD[3] elseif i <= 6 then LOD[2] else LOD[1], GLADKI), i = i, zn = zn })
			end
		end
		local function naKle(zn: number, x: number, w: number): Vector3 -- krzywa kła: wyrasta z boku i zawija się nad cel
			local kat = rad(-20 + 128 * x)
			return g + bok * zn * (0.75 + 2.5 * math.cos(kat)) * s * w + V(0, (0.75 + 4.4 * math.sin(kat)) * s, 0)
		end
		zestaw(fx, bryly, function(wiek)
			local wzr = sprezyscie(wiek / 0.17)
			local zam = 1.25 - 0.25 * wybicie((wiek - 0.08) / 0.14) -- domknięcie nad głową celu
			local z = gladko((wiek - 0.85) / 0.35)
			for _, o in kly do
				local x0, x1 = (o.i - 1) / N * wzr, math.min(1, o.i / N * wzr)
				local p, q = naKle(o.zn, x0, zam) - V(0, 5 * z * s, 0), naKle(o.zn, x1, zam) - V(0, 5 * z * s, 0)
				local gr = (1.5 - 1.25 * ((o.i - 0.5) / N) ^ 1.3) * s * math.min(1, wiek / 0.05) * (1 - z)
				if (q - p).Magnitude > 0.05 then
					pokaz(o.a, CFrame.lookAt((p + q) * 0.5, q) * CFrame.Angles(0, rad(90), 0), (q - p).Magnitude + 0.3 * gr, gr, gr)
				end
			end
			return wiek < 1.2
		end)
		pierscien(fx, naZiemi(g), LOD[1], 0.8 * s, 6.4 * s, 0.5, 0.07, 0.36 * s, NEON)
		odlamki(fx, g + V(0, 0.5, 0), V(0, 1, 0), 0.75, { LOD[1], LOD[2], LOD[3], LOD[4] }, 13, 19, 0.95 * s, 0.8, g.Y, "blok", 0.03)
		wieniec(fx, g, 10, 1.8 * s, 9, 0.85 * s, 0.6, SNIEG, 2, 0.05)
	end,
}

-- DEEP BREATH: śnieg z całej okolicy wpada do trąby, potem leżący wir idzie do celu i lepi z niego bałwana
local function wir(fx, od: Vector3, do_: Vector3, czas: number, opcje)
	local cel = if opcje.chybiony then do_ + (do_ - od).Unit * 6 + V(0, 1.2, 0) else do_
	local bryly, klab, pas = {}, {}, {}
	for i = 1, 30 do
		klab[i] = { p = bryla(fx, bryly, "kula", SNIEG[1 + i % 3], GLADKI), o = (i - 1) / 30 * 0.72, f = i * 2.4, s = r(0.75, 1.25) }
	end
	for i = 1, 12 do
		pas[i] = { p = bryla(fx, bryly, "blok", if i % 3 == 0 then ZORZA[4] else LOD[3], GLADKI), o = (i - 1) / 12 * 0.75, f = i * 1.9 }
	end
	local osL = CFrame.lookAt(od, cel)
	local L = (cel - od).Magnitude
	local dolecial = false
	return zestaw(fx, bryly, function(wiek)
		local zyje = false
		for _, o in klab do -- stożek: im dalej, tym szerszy krąg i większe kłęby
			local u = (wiek - o.o * czas) / czas
			if u >= 1 then
				o.p.Transparency = 1
			else
				zyje = true
				if u > 0 then
					local kat = o.f + u * 9
					local R = 0.15 + 1.75 * u
					local e = o.s * (0.6 + 1.25 * u) * math.min(1, (1 - u) * 5)
					pokaz(o.p, osL * CFrame.new(math.cos(kat) * R, math.sin(kat) * R, -L * u), e, e, e)
				end
			end
		end
		for _, o in pas do -- smugi wiatru owijają stożek po zewnętrznej
			local u = (wiek - o.o * czas) / czas
			if u > 0 and u < 1 then
				local kat = o.f + u * 11
				local R = 0.4 + 2.35 * u
				local g = math.sin(math.pi * u)
				pokaz(o.p, osL * CFrame.Angles(0, 0, kat) * CFrame.new(R, 0, -L * u) * CFrame.Angles(rad(58), 0, 0), 0.26, 0.26, 3.0 * g)
			else
				o.p.Transparency = 1
			end
		end
		if wiek >= czas and not dolecial then
			dolecial = true
			if opcje.naKoniec then
				task.spawn(opcje.naKoniec)
			end
		end
		return zyje
	end)
end
Scenki.zamiec = {
	start = function(fx, k)
		zbieranie(fx, function()
			return pktA(k, "Pocisk", 0.3)
		end, { SNIEG[1], SNIEG[2], SNIEG[3], LOD[2] }, 30, 7.5, k.czas, 0.75, "kula")
	end,
	wypuszczenie = function(fx, k)
		local cf = CFrame.lookAt(k.od, k.punkt)
		pierscien(fx, cf * CFrame.new(0, 0, -0.6), LOD[1], 0.4, 2.6, 0.3, 0, 0.5, NEON)
		pierscien(fx, cf * CFrame.new(0, 0, -2.0), LOD[3], 0.3, 1.9, 0.3, 0.05, 0.34, GLADKI)
	end,
	trafienie = function(fx, k)
		local s, g, h = k.s, k.ziemia, k.D.wpis.wysokosc
		local przod = (workspace.CurrentCamera.CFrame.Position - g) * V(1, 0, 1)
		przod = przod.Unit
		local bryly = {}
		-- bałwan: zaspa po pas, kula śniegu na brzuchu i czapa na głowie; twarz zostaje odsłonięta
		local dol, brzuch, czapa, pompon = bryla(fx, bryly, "kula", SNIEG[2], GLADKI), bryla(fx, bryly, "kula", SNIEG[1], GLADKI), bryla(fx, bryly, "kula", SNIEG[1], GLADKI), bryla(fx, bryly, "kula", POMARANCZ, GLADKI)
		local guz = { bryla(fx, bryly, "kula", KAMIEN[4], GLADKI), bryla(fx, bryly, "kula", KAMIEN[4], GLADKI) }
		local PEKA = 1.0
		zestaw(fx, bryly, function(wiek)
			local a, b, c = sprezyscie(wiek / 0.16), sprezyscie((wiek - 0.06) / 0.16), sprezyscie((wiek - 0.14) / 0.16)
			local drzy = if wiek > PEKA - 0.2 then math.sin(wiek * 90) * 0.08 else 0
			local z = if wiek > PEKA then 0 else 1
			local x = V(drzy, 0, 0)
			pokaz(dol, CFrame.new(g + x + V(0, 0.55 * s, 0)), 4.0 * s * a * z, 4.0 * s * a * z, 4.0 * s * a * z)
			pokaz(brzuch, CFrame.new(g + x + V(0, h * 0.42, 0)), 3.1 * s * b * z, 3.1 * s * b * z, 3.1 * s * b * z)
			pokaz(czapa, CFrame.new(g + x + V(0, h * 1.0, 0)), 2.1 * s * c * z, 2.1 * s * c * z, 2.1 * s * c * z)
			pokaz(pompon, CFrame.new(g + x + V(0, h * 1.0 + 1.15 * s * c, 0)), 0.7 * s * c * z, 0.7 * s * c * z, 0.7 * s * c * z)
			for i, p in guz do
				pokaz(p, CFrame.new(g + x + V(0, h * (0.3 + 0.16 * i), 0) + przod * 1.52 * s * b), 0.4 * s * b * z, 0.4 * s * b * z, 0.4 * s * b * z)
			end
			return wiek < PEKA + 0.02
		end)
		po(fx, PEKA, function()
			odlamki(fx, g + V(0, h * 0.4, 0), V(0, 0.7, 0), 1, { SNIEG[1], SNIEG[2], SNIEG[3] }, 18, 13, 1.15 * s, 0.7, g.Y, "kula", 0)
		end)
		pierscien(fx, naZiemi(g), LOD[3], 1.2 * s, 5.6 * s, 0.45, 0, 0.7 * s, GLADKI)
		wieniec(fx, g, 12, 1.8 * s, 10, 0.95 * s, 0.6, SNIEG, 2.5, 0.03)
	end,
}

------------------------------------------------------------------ aury (umiejętności na siebie): fx, poz (pierś), s, aktor?
-- wymiary aktora: podany albo model stojący najbliżej punktu (w walce fx.folder trzyma oba modele)
local function wymiary(fx, poz: Vector3, s: number, aktor)
	if aktor then
		return aktor:cfZiemi().Position, aktor.wpis.wysokosc, math.max(aktor.wpis.szerokosc, aktor.wpis.glebokosc) / 2
	end
	local naj, wys, szer, odl = nil, 5.5 * s, 2 * s, 9
	for _, m in fx.folder:GetChildren() do
		if m:IsA("Model") then
			local cf, rozm = m:GetBoundingBox()
			local d = (V(cf.Position.X, 0, cf.Position.Z) - V(poz.X, 0, poz.Z)).Magnitude
			if d < odl then
				naj, odl, wys, szer = V(cf.Position.X, cf.Position.Y - rozm.Y / 2, cf.Position.Z), d, rozm.Y, math.max(rozm.X, rozm.Z) / 2
			end
		end
	end
	return naj or poz - V(0, 2.6 * s, 0), wys, szer
end

-- TOTEM: trzy obręcze spadają na wieżę jak kółka na słupek (duża na dół) i zaciskają się, liście unoszą się w górę
local function aTotem(fx, poz: Vector3, s: number, aktor)
	local g, _, _ = wymiary(fx, poz, s, aktor)
	local bryly, segm = {}, {}
	local N = 14
	for j, o in { { 1.6, 2.6, ZORZA[1] }, { 4.6, 2.1, POMARANCZ }, { 7.0, 1.7, ZORZA[4] } } do
		for i = 1, N do
			table.insert(segm, { p = bryla(fx, bryly, "blok", o[3], GLADKI), y = o[1], R = o[2], kat = i / N * PI2, t = (j - 1) * 0.12 })
		end
	end
	zestaw(fx, bryly, function(wiek)
		for _, q in segm do
			local w = wiek - q.t
			local sp = math.clamp(w / 0.22, 0, 1)
			local y = q.y + 5.5 * (1 - sp * sp) + (if w > 0.22 then 0.5 * math.exp((0.22 - w) * 7) * math.sin((w - 0.22) * 24) else 0)
			local R = q.R * (1.5 - 0.4 * gladko((w - 0.2) / 0.12)) * (1 - gladko((wiek - 1.0) / 0.3) * 0.9)
			local gr = 0.42 * math.min(1, w * 12) * (1 - gladko((wiek - 1.05) / 0.25))
			if w > 0 then
				pokaz(q.p, CFrame.new(g + V(0, y, 0)) * CFrame.Angles(0, q.kat + wiek * 1.6, 0) * CFrame.new(0, 0, R), PI2 * R / N * 1.1, gr, gr)
			end
		end
		return wiek < 1.32
	end)
	po(fx, 0.22, function()
		pierscien(fx, naZiemi(g), MECH[2], 1.5, 5.0, 0.4, 0, 0.5, GLADKI)
		local lista = {}
		for i = 1, 14 do
			lista[i] = { poz = g + wokol(i / 14 * PI2, 2.6, 0.4), v = wokol(i / 14 * PI2 + 1.2, 2.2, r(6, 11)), r = r(0.2, 0.42), zycie = r(0.6, 0.95), paleta = MECH, opoz = i * 0.015 }
		end
		kleby(fx, lista, 0.6, 0)
	end)
end

-- wstęgi zorzy na okręgu: ustaw(kat, wzrost, faza) używa ich aura i ozdoba bariery
local function kurtyna(fx, bryly, N: number)
	local w = {}
	for i = 1, N do
		w[i] = { a = bryla(fx, bryly, "blok", zPalety(ZORZA, (i % 8) / 7), GLADKI), b = bryla(fx, bryly, "blok", LOD[1], NEON) }
	end
	-- z tyłu kurtyna jest wysoka, od strony kamery niska: potwora widać cały czas
	return function(g: Vector3, R: number, H: number, wzrost: number, wiek: number, pulsuj: number)
		local kam = (workspace.CurrentCamera.CFrame.Position - g) * V(1, 0, 1)
		kam = kam.Unit
		for i, q in w do
			local kat = i / N * PI2 + wiek * 0.55
			local fal = math.sin(kat * 3 + wiek * 3.4)
			local R2 = R * (1 + 0.05 * fal + 0.12 * pulsuj)
			local tyl = 0.5 - 0.5 * (math.sin(kat) * kam.X + math.cos(kat) * kam.Z)
			local h = H * (0.2 + 0.72 * gladko(tyl * 1.25 - 0.1)) * (1 + 0.16 * math.sin(kat * 4 - wiek * 5)) * wzrost
			local sz = PI2 * R2 / N * 1.1 * math.min(1, wzrost * 2)
			local cf = CFrame.new(g) * CFrame.Angles(0, kat, 0) * CFrame.new(0, h / 2 + 0.15, R2) * CFrame.Angles(0, fal * 0.3, 0)
			pokaz(q.a, cf, sz, h, 0.14)
			pokaz(q.b, cf * CFrame.new(0, h / 2, 0), sz, 0.24 * math.min(1, wzrost * 2), 0.24) -- jasny górny brzeg
		end
	end
end
local function aZorza(fx, poz: Vector3, s: number, aktor)
	local g, h, sz = wymiary(fx, poz, s, aktor)
	local bryly = {}
	local ustaw = kurtyna(fx, bryly, 26)
	local R = math.max(sz + 0.9, 2.6)
	zestaw(fx, bryly, function(wiek)
		local w = sprezyscie(wiek / 0.4) * (1 - gladko((wiek - 1.15) / 0.35))
		ustaw(g, R * (1.35 - 0.35 * wybicie(wiek / 0.5)), h * 0.95, w, wiek * 1.6, 0)
		return wiek < 1.5
	end)
	pierscien(fx, naZiemi(g), ZORZA[1], 0.8, R + 2.2, 0.5, 0, 0.5, GLADKI)
	pierscien(fx, naZiemi(g), ZORZA[4], 0.6, R + 3.2, 0.6, 0.1, 0.36, GLADKI)
end

-- płyta z muszlą (ammonit z trzech kółek); oś Z = na zewnątrz
local function plytaMuszla(fx, bryly, i: number)
	local a, b = bryla(fx, bryly, "blok", KAMIEN[2], GLADKI), bryla(fx, bryly, "blok", KAMIEN[1], GLADKI)
	local m = { bryla(fx, bryly, "walec", MUSZLA, GLADKI), bryla(fx, bryly, "walec", KAMIEN[3], GLADKI), bryla(fx, bryly, "walec", MUSZLA, GLADKI) }
	return function(cf: CFrame, w: number, h: number)
		pokaz(a, cf, w, h, 0.5)
		pokaz(b, cf * CFrame.new(0, 0, 0.18) * CFrame.Angles(0, 0, 0.04 * (i % 3 - 1)), w * 0.84, h * 0.84, 0.34)
		for j, p in m do
			local d = h * (0.56 - 0.17 * j)
			pokaz(p, cf * CFrame.new(0.04 * j, 0, 0.32 + 0.06 * j) * CFrame.Angles(0, rad(90), 0), 0.12, d, d)
		end
	end
end
local function aSkorupa(fx, poz: Vector3, s: number, aktor)
	local g, h, sz = wymiary(fx, poz, s, aktor)
	local bryly, pl = {}, {}
	for i = 1, 6 do
		pl[i] = plytaMuszla(fx, bryly, i)
	end
	local R = math.max(sz * 0.8, 2.2)
	zestaw(fx, bryly, function(wiek)
		local z = 1 - gladko((wiek - 1.1) / 0.3)
		for i, u in pl do
			local w = math.clamp((wiek - (i - 1) * 0.035) / 0.2, 0, 1)
			local R2 = R + 5 * (1 - w * w)
			local y = h * 0.36 + 2.5 * (1 - w)
			if w > 0 then
				u(CFrame.new(g + V(0, y, 0)) * CFrame.Angles(0, i / 6 * PI2, 0) * CFrame.new(0, 0, R2) * CFrame.Angles(rad(-14) + (1 - w) * 2.5, 0, 0), 2.3 * z, 2.5 * z, 1)
			end
		end
		return wiek < 1.42
	end)
	po(fx, 0.36, function() -- zatrzaśnięcie
		pierscien(fx, naZiemi(g), KAMIEN[1], R, R + 3.4, 0.4, 0, 0.7, GLADKI)
		pierscien(fx, CFrame.new(g + V(0, h * 0.62, 0)) * CFrame.Angles(rad(90), 0, 0), MUSZLA, R * 0.8, R + 1.6, 0.35, 0, 0.3, NEON)
		wieniec(fx, g, 10, R, 7, 0.7, 0.5, SNIEG, 1.5, 0)
	end)
end

-- REFREEZE: szron ściąga się po lodzie do środka, wieniec kryształów wybija wokół mamuta i na grzbiecie
local function aZamarza(fx, poz: Vector3, s: number, aktor)
	local g, h, sz = wymiary(fx, poz, s, aktor)
	local R = sz * 0.72
	pierscien(fx, naZiemi(g), LOD[1], R + 6, R * 0.7, 0.28, 0, 0.6, NEON)
	pierscien(fx, naZiemi(g), LOD[3], R + 8, R * 0.7, 0.32, 0.03, 0.4, GLADKI)
	local bryly, kr = {}, {}
	for i = 1, 11 do
		local kat = i / 11 * PI2
		local du = if i % 2 == 0 then 1 else 0.66
		kr[i] = { u = krysztal(fx, bryly, if i % 3 == 0 then LOD[1] else LOD[2], if i % 2 == 0 then LOD[3] else LOD[4]), o = 0.22 + (i % 4) * 0.03, h = 5.6 * du, w = 1.9 * du,
			cf = CFrame.new(g + wokol(kat, R + 0.6, -0.1)) * CFrame.Angles(math.sin(kat) * 0.38, 0, math.cos(kat) * -0.38) }
	end
	zestaw(fx, bryly, function(wiek)
		local z = gladko((wiek - 1.15) / 0.35)
		for _, o in kr do
			local w = sprezyscie((wiek - o.o) / 0.2) * (1 - z)
			if wiek > o.o then
				o.u(o.cf, o.h * w, o.w * (0.4 + 0.6 * w) * (1 - z))
			end
		end
		return wiek < 1.5
	end)
	po(fx, 0.26, function()
		wieniec(fx, g, 12, R + 0.8, 8, 0.95, 0.6, SNIEG, 3, 0)
		odlamki(fx, g + V(0, h * 0.75, 0), V(0, 1, 0), 0.7, { LOD[1], LOD[2], LOD[3] }, 10, 13, 0.8, 0.8, g.Y, "blok", 0)
	end)
end

-- próg życia mamuta: tafle lodu odpryskują z grzbietu na boki
local function aPeka(fx, poz: Vector3, s: number, aktor)
	local g, h, _ = wymiary(fx, poz, s, aktor)
	local p = g + V(0, h * 0.78, 0) -- grzbiet, nie głowa
	odlamki(fx, p, V(0, 0.8, 0), 1, { LOD[1], LOD[2], LOD[3], LOD[4] }, 22, 17, 1.7, 1.0, g.Y, "blok", 0)
	odlamki(fx, p, V(0, 1, 0), 1, { LOD[1], LOD[2] }, 12, 21, 0.7, 0.8, g.Y, "klin", 0.03)
	pierscien(fx, doKamery(p, 3), LOD[1], 0.8, 5.0, 0.35, 0, 0.6, NEON)
	pierscien(fx, doKamery(p, 2.6), LOD[4], 0.6, 6.2, 0.45, 0.05, 0.36, GLADKI)
	wieniec(fx, p - V(0, 1, 0), 9, 1.5, 7, 1.0, 0.55, SNIEG, 3, 0.03)
end

------------------------------------------------------------------ ozdoby, które trwają tyle co efekt (bariera, twarda skóra)
local function ozdoba(fx, aktor, ustaw, bryly, zamyka: number)
	local o = { aktor = aktor, zniszczona = false, wiek = 0, uderz = 0 }
	function o:krok(d)
		self.wiek += d
		self.uderz = math.max(0, self.uderz - d / 0.35)
		ustaw(aktor:cfZiemi().Position, self.wiek, self.uderz, math.min(1, sprezyscie(self.wiek / 0.3)))
	end
	function o:puls()
		self.uderz = 1
	end
	function o:zniszcz()
		if not self.zniszczona then
			self.zniszczona = true
			local g = aktor:cfZiemi().Position
			for _, b in bryly do
				if b.p.Transparency < 1 then
					zamyka -= 1
					if zamyka >= 0 then
						odlamki(fx, b.p.CFrame.Position, V(0, 0.6, 0), 1, { b.p.Color }, 1, 9, 0.6, 0.5, g.Y, "blok", 0)
					end
				end
				oddaj(fx, b.ks, b.p)
			end
		end
	end
	table.insert(fx.ozdoby, o)
	return o
end
local function wZorza(fx, aktor)
	local bryly = {}
	local ustaw = kurtyna(fx, bryly, 14)
	local h, R = aktor.wpis.wysokosc, math.max(aktor.wpis.szerokosc, aktor.wpis.glebokosc) / 2 + 0.5
	return ozdoba(fx, aktor, function(g, wiek, uderz, w)
		ustaw(g, R, h * (0.42 + 0.3 * uderz), w, wiek, uderz)
	end, bryly, 6)
end
local function wSkorupa(fx, aktor)
	local bryly, pl = {}, {}
	for i = 1, 4 do
		pl[i] = plytaMuszla(fx, bryly, i)
	end
	local h, R = aktor.wpis.wysokosc, math.max(aktor.wpis.szerokosc, aktor.wpis.glebokosc) / 2 + 0.4
	return ozdoba(fx, aktor, function(g, wiek, uderz, w)
		for i, u in pl do
			u(CFrame.new(g + V(0, h * 0.3 + 0.2 * math.sin(wiek * 2 + i * 1.6), 0)) * CFrame.Angles(0, i / 4 * PI2 + wiek * 0.7, 0) * CFrame.new(0, 0, R + 0.5 * uderz) * CFrame.Angles(rad(-10), 0, 0), 1.5 * w, 1.6 * w, 1)
		end
	end, bryly, 8)
end
local function wTafle(fx, aktor)
	local bryly, kr = {}, {}
	for i = 1, 5 do
		kr[i] = krysztal(fx, bryly, LOD[2], if i % 2 == 0 then LOD[3] else LOD[4])
	end
	local h, R = aktor.wpis.wysokosc, math.max(aktor.wpis.szerokosc, aktor.wpis.glebokosc) / 2 * 0.8
	return ozdoba(fx, aktor, function(g, wiek, uderz, w)
		for i, u in kr do
			local kat = i / 5 * PI2 + wiek * 0.5
			u(CFrame.new(g + wokol(kat, R + 0.6 * uderz, h * 0.22 + 0.25 * math.sin(wiek * 1.8 + i))) * CFrame.Angles(math.sin(kat) * 0.25, 0, math.cos(kat) * -0.25), 2.3 * w, 0.95 * w)
		end
	end, bryly, 8)
end

------------------------------------------------------------------ rejestracja
M.POCISKI = { wizjer = wizjer, struga_solanki = strugaSolanki, rysa = rysa, wir = wir }
M.WYBUCHY = { totem = aTotem, zorza = aZorza, skorupa = aSkorupa, zamarza = aZamarza, peka = aPeka }
M.WYGLADY = { zorza = wZorza, skorupa = wSkorupa, tafle = wTafle }

function M.zarejestruj(Efekty, ScenkiWalki)
	for n, f in M.POCISKI do
		Efekty.POCISKI[n] = f
	end
	for n, f in M.WYBUCHY do
		Efekty.WYBUCHY[n] = f
	end
	for n, f in M.WYGLADY do
		Efekty.WYGLADY[n] = f
	end
	for n, sc in Scenki do
		ScenkiWalki.SCENKI[n] = sc
	end
	return true
end

return M
