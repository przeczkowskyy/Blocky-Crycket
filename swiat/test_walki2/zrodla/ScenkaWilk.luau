--[[
	ScenkaWilk — „Thorn Maul” Cierniowego Wilka według arkusza Pawła z 22.12.2026: warkocz pnączy za skaczącym wilkiem,
	bicz-sierp przy zamachu łapy, trzy cierniowe pazury (drugi cios większy, z malinowym brzegiem), rozorana ziemia
	z pętlami pnączy, odłamki (kolce, gałązki, jagody, liście), korona kolców wokół celu i wieniec cierni (BLEED).

	Zbudowane na ScenkiWalki.narzedzia, więc bryły idą z tej samej puli i liczą się w czasie sceny (zatrzymanie klatki,
	zwolnienie krytyka, tempo ×2 / ×4). Użycie: require(ScenkaWilk).zarejestruj(Efekty3D, ScenkiWalki).

	Kształty kanciaste jak na arkuszu: „rog” = CornerWedge (kolec, czubek), „klin” = Wedge (dwa kliny = romb), pnącze =
	dwa pędy z bloków skręcone wokół siebie. Ślady idą za kośćmi modelu (ogon, lewa przednia łapa) z klipu umiejetnosc
	(swiat/postacie/cierniowy_wilk.py: zamachy w kl. 26 i 31); bez kości (inny aktor) liczą się od środka postaci.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
-- wpis choreografii (Choreografie.WPISY_SCENEK): styl i czas jak we wpisie ogólnym, reszta własna; z boku widać skok,
-- warkocz pnączy i koronę cierni
M.WPISY = {
	cierniowy_wilk = {
		rozszarpanie = {
			styl = "wrecz",
			pazury = "#FF3B4F",
			wstrzas = 0.6,
			kamera = "boczny",
			scenka = "cierniowe_pazury",
			stop = 0.08,
			nazwa = "Cierniowe szarpanie",
			wyglady = { krwawienie = "wieniec_cierni" },
		},
	},
}
local rad = math.rad

local function zbuduj(K, Scenki, Efekty)
	local po, r, ust = K.po, K.r, K.ust
	local wybicie, gladko, sprezyscie = K.wybicie, K.gladko, K.sprezyscie
	local doKamery, przodKamery = K.doKamery, K.przodKamery
	local GLADKI = Enum.Material.SmoothPlastic
	local PI2 = 2 * math.pi

	local function hex(h: string): Color3
		return Color3.fromHex(h)
	end
	-- barwy z arkusza; pędy i kolce w trzech odcieniach, żeby ścianki było widać także w płaskim świetle gry
	local PNACZE = { hex("#3B6B38"), hex("#2B5230"), hex("#5A8A46") }
	local PNACZE_CIEMNE = hex("#234428")
	local KREM = { hex("#F5DFA0"), hex("#D8B978") }
	local MALINA, MALINA_CIEMNA, MALINA_JASNA = hex("#D81E5B"), hex("#8F1743"), hex("#F2447C")
	local LISC, LISC_CIEN = hex("#6FA84A"), hex("#3F7A38")
	local ZIEMIA, ZIEMIA_CIEN, ZIEMIA_JASNA = hex("#7A5638"), hex("#38241A"), hex("#A67C52")

	-- jak K.ruch, ale zna też „rog” i „klin” (pula trzyma je osobno, bo ma własną listę na każdą nazwę)
	local function ksztalt(p: BasePart, nazwa: string): BasePart
		if nazwa == "rog" then
			(p :: any).Shape = Enum.PartType.CornerWedge
		elseif nazwa == "klin" then
			(p :: any).Shape = Enum.PartType.Wedge
		end
		return p
	end
	local function ruch(fx, czas: number, buduj)
		return K.ruch(fx, czas, function(b)
			return buduj(function(nazwa: string, kolor: Color3): BasePart
				return ksztalt(b(nazwa, kolor, GLADKI), nazwa)
			end)
		end)
	end

	------------------------------------------------------------------ kształty
	-- osie toru: o = wzdłuż, n = w bok (w płaszczyźnie obrazu), m = ku kamerze
	local function rama(t: Vector3, kuKamerze: Vector3): (Vector3, Vector3, Vector3)
		local o = if t.Magnitude > 0.0005 then t.Unit else Vector3.zAxis
		local n = o:Cross(kuKamerze)
		n = if n.Magnitude > 0.0005 then n.Unit else (if math.abs(o.Y) < 0.9 then o:Cross(Vector3.yAxis).Unit else Vector3.xAxis)
		return o, n, n:Cross(o)
	end

	-- kolec: podstawa w `baza`, czubek w kierunku `os`; rog ma czubek nad rogiem podstawy, więc jest lekko zakrzywiony
	local function kolec(p: BasePart, baza: Vector3, os: Vector3, dl: number, gr: number, kuKamerze: Vector3)
		local o, n = rama(os, kuKamerze)
		ust(p, Vector3.new(gr, dl, gr), CFrame.fromMatrix(baza, n, o, n:Cross(o)) * CFrame.new(gr * -0.25, dl * 0.5, gr * 0.25))
	end

	-- romb z dwóch klinów: długi wzdłuż Z, wysoki w Y, cienki w X; zgiecie robi z niego zakrzywioną drzazgę
	local function romb(p: BasePart, q: BasePart, cf: CFrame, dl: number, wys: number, gr: number, zgiecie: number?)
		local w = Vector3.new(gr, wys, dl * 0.5) * (if dl > 0.12 then 1 else 0)
		local z = zgiecie or 0
		ust(p, w, cf * CFrame.Angles(z, 0, 0) * CFrame.new(0, 0, dl * -0.25))
		ust(q, w, cf * CFrame.Angles(math.pi + z, 0, 0) * CFrame.new(0, 0, dl * -0.25))
	end

	--[[ Warkocz: dwa pędy z N odcinków skręcone wokół toru i kolce po obu stronach.
		koniec = na których końcach pędy schodzą się w szpic (1 = początek toru, 2 = koniec).
		rysuj(tor, grubosc, kuKamerze, obrot, kolce): tor(u) i grubosc(u) dla u = 0…1, kolce = skala kolców. ]]
	local function warkocz(b, N: number, ileKolcow: number, konce: { number }, dlKolca: number, skret: number)
		local pedy, szpice, kolce = { {}, {} }, {}, {}
		for s = 1, 2 do
			for i = 1, N do
				pedy[s][i] = b("blok", PNACZE[(i + s * 2) % 3 + 1])
			end
		end
		for j, k in konce do
			szpice[j] = { p = b("rog", PNACZE[j % 2 + 1]), k = k }
		end
		for i = 1, ileKolcow do
			kolce[i] = { p = b("rog", KREM[i % 2 + 1]), u = (i - 0.4) / ileKolcow, bok = if i % 2 == 0 then 1 else -1, w = r(0.85, 1.15), pochyl = r(-0.1, 0.5) }
		end
		return function(tor, grubosc, kuKamerze: Vector3, obrot: number, skalaKolcow: number)
			local pkt, gr, os, boki, przody = {}, {}, {}, {}, {}
			for i = 0, N do
				local u = i / N
				pkt[i], gr[i] = tor(u), grubosc(u)
			end
			for i = 0, N do
				os[i], boki[i], przody[i] = rama(pkt[math.min(i + 1, N)] - pkt[math.max(i - 1, 0)], kuKamerze)
			end
			for s = 1, 2 do
				local znak = if s == 1 then 1 else -1
				local stary = nil
				for i = 0, N do
					local fi = obrot + i / N * skret * PI2
					local a = gr[i] * 0.5 * znak
					local c = pkt[i] + boki[i] * (math.cos(fi) * a) + przody[i] * (math.sin(fi) * a)
					if stary then
						local g = (gr[i] + gr[i - 1]) * 0.5
						local d = c - stary
						local o, n, m = rama(d, kuKamerze)
						ust(pedy[s][i], Vector3.new(g, g, d.Magnitude + g * 0.45) * (if g > 0.06 and d.Magnitude > 0.02 then 1 else 0),
							CFrame.fromMatrix((c + stary) * 0.5, n, m, o * -1) * CFrame.Angles(0, 0, rad(45)))
					end
					stary = c
				end
			end
			for _, k in szpice do
				local i = if k.k == 1 then 0 else N
				local g = gr[i] * 1.5
				kolec(k.p, pkt[i] - os[i] * (if k.k == 1 then g * -0.2 else g * 0.2), if k.k == 1 then os[i] * -1 else os[i], g * 2.6, g, kuKamerze)
			end
			for _, k in kolce do
				local x = k.u * N
				local i = math.min(math.floor(x), N - 1)
				local g = gr[i] + (gr[i + 1] - gr[i]) * (x - i)
				local c = pkt[i]:Lerp(pkt[i + 1], x - i)
				local w = dlKolca * k.w * skalaKolcow * math.clamp(g * 3.2, 0, 1)
				kolec(k.p, c + boki[i] * (g * 0.45 * k.bok) + przody[i] * (g * 0.35), boki[i] * k.bok + os[i] * k.pochyl + przody[i] * 0.35, w, w * 0.52, kuKamerze)
			end
		end
	end

	------------------------------------------------------------------ odłamki z arkusza
	-- każdy rodzaj: ile brył i jak je ułożyć w układzie lecącego kawałka (s = skala)
	local RODZAJE = {
		kolec = function(b)
			local nasada, czubek = b("blok", PNACZE[2]), b("rog", KREM[1])
			return function(cf: CFrame, s: number)
				ust(nasada, Vector3.new(0.36, 0.26, 0.36) * s, cf * CFrame.new(0, -0.3 * s, 0))
				ust(czubek, Vector3.new(0.34, 0.85, 0.34) * s, cf * CFrame.new(-0.06 * s, 0.25 * s, 0.06 * s))
			end
		end,
		galazka = function(b)
			local x, y, z = b("blok", ZIEMIA), b("blok", PNACZE[2]), b("rog", KREM[2])
			return function(cf: CFrame, s: number)
				ust(x, Vector3.new(0.2, 0.62, 0.2) * s, cf * CFrame.new(0, -0.26 * s, 0) * CFrame.Angles(0, 0.8, 0.24))
				ust(y, Vector3.new(0.18, 0.62, 0.18) * s, cf * CFrame.new(0, 0.26 * s, 0) * CFrame.Angles(0, 0.8, -0.24))
				ust(z, Vector3.new(0.15, 0.32, 0.15) * s, cf * CFrame.new(0.2 * s, 0, 0) * CFrame.Angles(0, 0, rad(-65)))
			end
		end,
		jagoda = function(b)
			local x, y = b("kula", MALINA), b("kula", MALINA_JASNA)
			return function(cf: CFrame, s: number)
				ust(x, Vector3.one * 0.4 * s, cf)
				ust(y, Vector3.one * 0.26 * s, CFrame.new(cf.Position + Vector3.new(0, 0.1 * s, 0)))
			end
		end,
		lisc = function(b)
			local x, y = b("klin", LISC), b("klin", LISC_CIEN)
			return function(cf: CFrame, s: number)
				romb(x, y, cf, 0.95 * s, 0.34 * s, 0.07)
			end
		end,
		drzazga = function(b)
			local x, y = b("klin", MALINA), b("klin", MALINA_CIEMNA)
			return function(cf: CFrame, s: number)
				romb(x, y, cf, 0.8 * s, 0.26 * s, 0.07)
			end
		end,
		gruda = function(b)
			local x = b("blok", if r(0, 1) > 0.5 then ZIEMIA else ZIEMIA_JASNA)
			local w = Vector3.new(r(0.35, 0.6), r(0.28, 0.45), r(0.35, 0.6))
			return function(cf: CFrame, s: number)
				ust(x, w * s, cf)
			end
		end,
	}
	-- kawałki lecą, koziołkują, raz odbijają się od ziemi i kurczą
	local function odlamki(fx, p: Vector3, kier: Vector3, rodzaje: { string }, sila: number, gora: number, w: number, czas: number, podloga: number, ciezar: number?)
		return ruch(fx, czas, function(b)
			local l = {}
			for i, n in rodzaje do
				local kat = i * 2.4 + r(-0.4, 0.4)
				l[i] = { rysuj = RODZAJE[n](b), poz = p, s = w * r(0.8, 1.2), v = Vector3.new(math.cos(kat) * sila, gora * r(0.4, 1.1), math.sin(kat) * sila) * r(0.7, 1.15) + kier * sila * 0.35,
					obr = CFrame.Angles(r(0, 6), r(0, 6), r(0, 6)), kr = Vector3.new(r(-9, 9), r(-6, 6), r(-9, 9)), lezy = false }
			end
			return function(_, u, d)
				for _, o in l do
					o.v += Vector3.new(0, (ciezar or -34) * d, 0)
					o.poz += o.v * d
					if o.poz.Y < podloga + 0.14 and o.v.Y < 0 then
						o.poz = Vector3.new(o.poz.X, podloga + 0.14, o.poz.Z)
						o.v = if o.lezy then Vector3.zero else Vector3.new(o.v.X * 0.45, o.v.Y * -0.35, o.v.Z * 0.45)
						o.lezy = true
					end
					if o.v.Magnitude > 0.8 then
						o.obr *= CFrame.Angles(o.kr.X * d, o.kr.Y * d, o.kr.Z * d)
					end
					o.rysuj(CFrame.new(o.poz) * o.obr, o.s * (1 - u ^ 4))
				end
			end
		end)
	end

	------------------------------------------------------------------ trzy cierniowe pazury
	--[[ Trzy ślady przodem do kamery. Cięcie biegnie od góry w dół, kolce wyskakują chwilę później, a na końcu ślady
		zamykają się w dół. pochyl: 1 = jak na arkuszu („/”), −1 = na krzyż. mocny = grubszy malinowy brzeg i większe kolce. ]]
	local function pazury(fx, p: Vector3, czas: number, W: number, pochyl: number, mocny: boolean)
		return ruch(fx, czas, function(b)
			local l = {}
			local N = 5
			for i = 1, 3 do
				local tlo = {}
				for j = 1, 4 do
					tlo[j] = b("blok", MALINA)
				end
				l[i] = { w = warkocz(b, N, 4, { 1, 2 }, (if mocny then 0.62 else 0.5) * W, 1.15), tlo = tlo, t1 = b("rog", MALINA), t2 = b("rog", MALINA),
					x = (i - 2) * 0.98, y = (i - 2) * -0.26, o = (i - 1) * 0.022, obrot = r(0, 3), dl = if i == 2 then 1.08 else 0.96 }
			end
			local G = (if mocny then 0.28 else 0.25) * W
			return function(wiek)
				local x = doKamery(p, 2.6)
				local ku = (workspace.CurrentCamera.CFrame.Position - x.Position).Unit
				for _, o in l do
					local t = wiek - o.o
					local lo = 1 - wybicie(t / 0.08)
					local zam = gladko((t - (czas - 0.13)) / 0.1)
					local hi = 1 - 0.85 * zam
					local chudnie = 1 - zam * zam
					local function tor(u: number): Vector3
						local s = lo + (hi - lo) * u
						if hi <= lo then
							s = lo
						end
						-- łuk jak na arkuszu: od dołu stromo w górę, potem w bok
						local a, c, e = (1 - s) * (1 - s), 2 * s * (1 - s), s * s
						local px = (a * -0.66 + c * -0.56 + e * 0.78) * o.dl + o.x
						local py = (a * -1.62 + c * 0.2 + e * 1.55) * o.dl + o.y
						return (x * CFrame.new(px * W * -pochyl, py * W, 0)).Position
					end
					local function grubosc(u: number): number
						return G * (0.34 + 0.66 * math.sin(math.pi * (0.06 + 0.88 * u))) * chudnie * math.min(1, math.max(t, 0) * 40)
					end
					o.w(tor, grubosc, ku, o.obrot, sprezyscie((t - 0.03) / 0.12) * chudnie)
					-- malinowy brzeg: szersza wstęga za pnączem, przy pierwszym ciosie wysunięta tylko z jednej strony
					local bok = if mocny then 0 else 0.1 * W
					local tyl = ku * -0.34 + ((x * CFrame.new(pochyl * -bok, bok * -0.5, 0)).Position - x.Position)
					local szer = if mocny then 2.75 else 2.3
					local stary = tor(0)
					local n = #o.tlo
					for j, q in o.tlo do
						local nowy = tor(j / n)
						local d = nowy - stary
						local oo, nn, mm = rama(d, ku)
						local g = grubosc((j - 0.5) / n) * szer
						ust(q, Vector3.new(g, 0.1, d.Magnitude + g * 0.5) * (if g > 0.1 and d.Magnitude > 0.02 then 1 else 0), CFrame.fromMatrix((nowy + stary) * 0.5 + tyl, nn, mm, oo * -1))
						stary = nowy
					end
					local g1, g2 = grubosc(0) * szer, grubosc(1) * szer
					kolec(o.t1, tor(0) + tyl, tor(0) - tor(0.1), g1 * 2.1, g1, ku)
					kolec(o.t2, tor(1) + tyl, tor(1) - tor(0.9), g2 * 2.1, g2, ku)
				end
			end
		end)
	end

	------------------------------------------------------------------ rozorana ziemia
	--[[ Trzy bruzdy z podniesionym brzegiem i dwie pętle pnączy, które wyskakują z ziemi. ]]
	local function bruzdy(fx, z: Vector3, kier: Vector3, dlug: number, czas: number, petle: boolean)
		return ruch(fx, czas, function(b)
			local kam = przodKamery(z)
			-- ukośnie do linii walki, żeby z kamery bocznej było widać długość bruzd
			local os = (kier + kam * 0.55).Unit
			local bok = os:Cross(Vector3.yAxis).Unit
			local l = {}
			for i = 1, 3 do
				local waly = {}
				for j = 1, 4 do
					waly[j] = b("rog", if j % 2 == 0 then ZIEMIA_JASNA else ZIEMIA)
				end
				l[i] = { waly = waly, d = b("klin", ZIEMIA_CIEN), e = b("klin", ZIEMIA_CIEN),
					p = bok * ((i - 2) * 1.35) + os * ((if i == 2 then 0.35 else -0.2) + r(-0.15, 0.15)), dl = dlug * (if i == 2 then 1.12 else r(0.86, 0.98)), o = (i - 1) * 0.03, kat = r(-0.05, 0.05) }
			end
			local pt = {}
			if petle then
				for i = 1, 2 do
					local str = if i == 1 then 1 else -1
					pt[i] = { w = warkocz(b, 5, 2, {}, 0.55, 0.8), c = z + bok * (str * 1.75) + os * (str * 1.15) + kam * 0.5, k = (os * 0.75 + bok * (0.45 * str)).Unit, R = if i == 1 then 0.95 else 0.75, o = 0.05 + i * 0.05 }
				end
			end
			local dol = CFrame.Angles(0, 0, rad(90)) -- romb leży płasko: cienka oś X w górę
			return function(wiek)
				local znika = 1 - gladko((wiek - (czas - 0.35)) / 0.33)
				for i, o in l do
					local g = wybicie((wiek - o.o) / 0.14)
					local x = CFrame.lookAt(z + o.p, z + o.p + os) * CFrame.Angles(0, o.kat, 0)
					local dl = o.dl * g * (if znika > 0.15 then 0.4 + 0.6 * znika else 0)
					romb(o.d, o.e, x * CFrame.new(0, 0.05 + i * 0.003, 0) * dol, dl, 0.85 * g * znika, 0.06)
					-- wały wyrzuconej ziemi: najwyższe w środku bruzdy, do końców schodzą do zera
					local h, sz, pol = 0.42 * g * znika, 0.5 * g * znika, dl * 0.46
					for j, q in o.waly do
						local str, wzd = if j <= 2 then -1 else 1, if j % 2 == 0 then 1 else -1
						local kat = if str < 0 then (if wzd > 0 then 0 else -90) else (if wzd > 0 then 90 else 180)
						ust(q, (if kat == 0 or kat == 180 then Vector3.new(sz, h, pol) else Vector3.new(pol, h, sz)) * (if h > 0.05 then 1 else 0),
							x * CFrame.new(str * (0.2 + sz * 0.5), h * 0.5, wzd * pol * 0.5 + str * 0.18) * CFrame.Angles(0, rad(kat), 0))
					end
				end
				for _, o in pt do
					local t = wiek - o.o
					local w = sprezyscie(t / 0.24) * znika
					local ku = (workspace.CurrentCamera.CFrame.Position - o.c).Unit
					o.w(function(u)
						local kat = math.pi * (1.04 * u - 0.02)
						return o.c + o.k * (math.cos(kat) * o.R) + Vector3.new(0, math.sin(kat) * o.R * 1.15 * w - 0.1, 0)
					end, function()
						return 0.2 * w
					end, ku, wiek * 1.2, w)
				end
			end
		end)
	end

	------------------------------------------------------------------ korona cierni
	--[[ Krąg grubych kolców wyrasta z ziemi wokół celu: ciemnozielona nasada, kremowy czubek, malinowe kolce z boku.
		Od strony kamery kolce są niskie i rozchylone, żeby było widać cel. ]]
	local function korona(fx, z: Vector3, R: number, wys: number, czas: number)
		return ruch(fx, czas, function(b)
			local przod = przodKamery(z)
			local N = 9
			local l = {}
			local start = math.atan2(przod.Z, przod.X) + math.pi / N
			for i = 1, N do
				local kat = start + i / N * PI2
				local k = Vector3.new(math.cos(kat), 0, math.sin(kat))
				local bliski = math.max(0, k.X * przod.X + k.Z * przod.Z)
				local duzy = i % 2 == 0
				l[i] = { k = k, s = Vector3.new(k.Z * -1, 0, k.X), h = wys * (if duzy then r(0.92, 1.08) else r(0.6, 0.74)) * (1 - 0.42 * bliski), o = 0.02 * math.min(i, N - i) + r(0, 0.02),
					wal = b("blok", PNACZE_CIEMNE), a = b("blok", PNACZE[2]), c = b("blok", PNACZE[1]), z = b("rog", KREM[1]), m = b("rog", MALINA), str = if i % 2 == 0 then 1 else -1, g = if duzy then 0.98 else 0.8 }
			end
			local luk = PI2 * R / N
			return function(wiek)
				for _, o in l do
					local t = wiek - o.o
					local w = sprezyscie(t / 0.2)
					local opada = gladko((t - (czas - 0.42)) / 0.3)
					local h = o.h * w * (1 - opada)
					local g = o.g * math.min(1, w) * (1 - opada * 0.6)
					local dol = z + o.k * R
					-- nasada odchyla się na zewnątrz, czubek zagina do środka
					local p1 = dol + o.k * (h * 0.16) + Vector3.new(0, h * 0.36, 0)
					local p2 = dol + o.k * (h * 0.17) + Vector3.new(0, h * 0.64, 0)
					local p3 = dol + o.k * (h * -0.02) + Vector3.new(0, h, 0)
					local ku = o.k
					local widac = if h > 0.15 then 1 else 0
					local function czlon(p, od: Vector3, ddo: Vector3, gr: number)
						local d = ddo - od
						local oo, nn, mm = rama(d, ku)
						ust(p, Vector3.new(gr * 0.86, gr * 0.86, d.Magnitude + gr * 0.3) * widac, CFrame.fromMatrix((od + ddo) * 0.5, nn, mm, oo * -1) * CFrame.Angles(0, 0, rad(45 + o.str * 8)))
					end
					ust(o.wal, Vector3.new(0.75, 0.62 * math.min(1, w) * (1 - opada), luk * 1.12) * widac, CFrame.fromMatrix(dol + Vector3.new(0, 0.2 * (1 - opada), 0), o.k, Vector3.yAxis, o.s * -1) * CFrame.Angles(0, 0, rad(o.str * 16)))
					czlon(o.a, dol, p1, g)
					czlon(o.c, p1, p2, g * 0.76)
					kolec(o.z, p2 - (p3 - p2) * 0.08, p3 - p2, (p3 - p2).Magnitude * 1.3 * widac, g * 0.92 * widac, ku)
					local mw = 0.62 * o.g * sprezyscie((t - 0.12) / 0.16) * (1 - opada)
					kolec(o.m, dol:Lerp(p1, 0.75) + o.s * (o.str * g * 0.36), o.s * o.str + Vector3.new(0, 0.35, 0), mw, mw * 0.5, ku)
				end
			end
		end)
	end

	------------------------------------------------------------------ skok i zamach wilka
	local function start(fx, k)
		local A, kier = k.A, k.kier
		local function czesc(nazwa: string)
			return A.model and A.model:FindFirstChild(nazwa)
		end
		local ogon, tulow, lapa = czesc("OgonKoniec"), czesc("Klatka"), czesc("LapaPrzodL_Stopa")
		local function miejsce(p, przod: number, gora: number): Vector3
			return if p then p.Position else A:cfZiemi().Position + kier * przod + Vector3.new(0, gora, 0)
		end
		local ziemia = A:cfZiemi().Position
		local T = math.max(0.1, k.czas - k.doskok - 0.02) -- wybicie

		-- przysiad: liście i malinowe drzazgi wirują po ziemi i zbiegają się pod wilkiem
		ruch(fx, T + 0.12, function(b)
			local l = {}
			for i = 1, 7 do
				l[i] = { rysuj = RODZAJE[if i % 3 == 0 then "drzazga" else "lisc"](b), kat = i / 7 * PI2, R = r(2.4, 3.3), y = r(0.25, 1.1), o = r(0, 0.12), w = r(1, 1.4) }
			end
			return function(wiek, u)
				local c = miejsce(tulow, 0, 0)
				for _, o in l do
					local x = math.clamp((wiek - o.o) / (T - 0.02), 0, 1)
					local R = o.R * (1 - 0.72 * x * x)
					local kat = o.kat + 4.2 * x * x + 0.6 * x
					local p = Vector3.new(c.X + math.cos(kat) * R, ziemia.Y + o.y + 1.1 * x * x, c.Z + math.sin(kat) * R)
					local dalej = Vector3.new(math.sin(kat) * -1, 0.25, math.cos(kat))
					o.rysuj(CFrame.lookAt(p, p + dalej) * CFrame.Angles(0, 0, wiek * 9 + o.kat), o.w * gladko(x * 4) * (1 - gladko((u - 0.82) / 0.18)))
				end
			end
		end)

		-- wybicie: ziemia i kolce spod łap
		po(fx, T, function()
			odlamki(fx, ziemia + kier * 0.4 + Vector3.new(0, 0.3, 0), kier * -0.6, { "gruda", "lisc", "gruda", "gruda", "kolec" }, 4, 10, 0.95, 0.55, ziemia.Y)
			K.kurz(fx, ziemia, kier * -1, 5, 0.9, 6)

			--[[ Warkocz za wilkiem (pole 3 arkusza): gruba głowa przy ogonie, cienki koniec tam, skąd wyskoczył. Tor =
				to, którędy przeszedł ogon, więc sam układa się w łuk skoku. ]]
			local lot = k.czas - T
			ruch(fx, lot + 0.32, function(b)
				local rysuj = warkocz(b, 7, 7, { 1 }, 0.72, 1.7)
				local slad = {}
				local listki = {}
				for i = 1, 6 do
					listki[i] = { rysuj = RODZAJE[if i % 3 == 0 then "lisc" else "drzazga"](b), u = i / 7, kat = i * 2.2, R = r(0.8, 1.25), w = r(1, 1.35) }
				end
				return function(wiek)
					local p = miejsce(ogon, -2.2, 2.6)
					if wiek <= lot then
						table.insert(slad, p)
					end
					local n = #slad
					local zam = gladko((wiek - lot + 0.06) / 0.34) -- po trafieniu koniec dogania głowę
					local function tor(u: number): Vector3
						local x = 1 + (n - 1) * (zam + (1 - zam) * u) * 0.93
						local i = math.min(math.floor(x), n)
						return slad[i]:Lerp(slad[math.min(i + 1, n)], x - i)
					end
					local dlug = (tor(1) - tor(0)).Magnitude
					local G = 0.74 * math.min(1, dlug / 1.4) * (1 - zam * zam)
					local ku = (workspace.CurrentCamera.CFrame.Position - p).Unit
					rysuj(tor, function(u)
						return G * (0.2 + 0.8 * u ^ 0.8)
					end, ku, wiek * 9, math.min(1, dlug / 2.5) * (1 - zam))
					for _, o in listki do
						local c = tor(o.u)
						local kat = o.kat + wiek * 5
						local os, bok, przod = rama(tor(math.min(1, o.u + 0.1)) - tor(math.max(0, o.u - 0.1)), ku)
						local q = c + bok * (math.cos(kat) * o.R) + przod * (math.sin(kat) * o.R)
						o.rysuj(CFrame.fromMatrix(q, przod, bok, os * -1) * CFrame.Angles(kat, 0.4, 0), o.w * math.min(1, dlug / 3) * (1 - zam))
					end
				end
			end)
		end)

		-- zamach: bicz-sierp przed łapą (pole 4 arkusza); gruba głowa biegnie pierwsza, cienki koniec ją dogania
		po(fx, math.max(0.02, k.czas - 0.17), function()
			ruch(fx, 0.36, function(b)
				local rysuj = warkocz(b, 8, 7, { 1 }, 0.66, 1.6)
				local glowa = b("blok", PNACZE[1])
				local listki = {}
				for i = 1, 5 do
					listki[i] = { rysuj = RODZAJE[if i % 2 == 0 then "lisc" else "drzazga"](b), u = 0.12 + i * 0.16, R = if i % 2 == 0 then -0.75 else 0.7, w = r(1.05, 1.4) }
				end
				local stoi = nil
				return function(wiek)
					local g = 1 - (1 - math.min(wiek / 0.2, 1)) ^ 2
					local z = gladko((wiek - 0.19) / 0.16)
					local c = stoi or miejsce(tulow, 1.2, 3.2) + kier * 0.7
					c = Vector3.new(c.X, math.min(c.Y, ziemia.Y + 3.1), c.Z) -- wyżej łuk chowałby się pod paskami życia
					if wiek >= 0.19 and not stoi then
						stoi = c
					end
					local kam = przodKamery(c)
					local gora = (Vector3.yAxis + kam * 0.32).Unit -- płaszczyzna lekko pochylona ku kamerze
					local od, ddo = rad(162), rad(-46)
					local katG = od + (ddo - od) * g
					local katO = od + (ddo - od) * (0.18 * g + 0.78 * z)
					local R = 2.75 * (0.86 + 0.14 * g + 0.12 * z)
					local function punkt(kat: number, RR: number): Vector3
						return c + kam * 1.1 + kier * (math.cos(kat) * RR) + gora * (math.sin(kat) * RR)
					end
					local ku = (workspace.CurrentCamera.CFrame.Position - c).Unit
					local G = 0.46 * math.min(1, wiek * 14) * (1 - z * z)
					rysuj(function(u)
						return punkt(katO + (katG - katO) * u, R)
					end, function(u)
						return G * (0.14 + 0.86 * u ^ 1.1)
					end, ku, wiek * 4, math.min(1, wiek * 9) * (1 - z))
					local pg, pd = punkt(katG, R), punkt(katG - 0.12, R)
					local o, n, m = rama(pd - pg, ku)
					ust(glowa, Vector3.new(1.55, 1.3, 1.5) * G, CFrame.fromMatrix(pg, n, m, o * -1) * CFrame.Angles(0.2, 0, rad(45)))
					for _, q in listki do
						local kat = katO + (katG - katO) * q.u
						local x, y = punkt(kat, R + q.R), punkt(kat - 0.2, R + q.R)
						local oo, nn, mm = rama(y - x, ku)
						q.rysuj(CFrame.fromMatrix(x, mm, nn, oo * -1) * CFrame.Angles(0.2, 0, 0), q.w * 1.2 * math.min(1, wiek * 9) * (1 - z))
					end
				end
			end)
		end)

		if k.unik then -- pazury minęły cel i orzą ziemię tam, gdzie stał
			po(fx, k.czas, function()
				local z = k.ziemia
				bruzdy(fx, z, kier, 3.8, 0.95, false)
				odlamki(fx, z + Vector3.new(0, 0.3, 0), kier, { "gruda", "gruda", "lisc", "gruda", "kolec" }, 5, 11, 1, 0.6, z.Y)
			end)
		end
	end

	------------------------------------------------------------------ dwa ciosy i korona
	local DRUGI = 0.2 -- s po trafieniu: drugi zamach w klipie (kl. 31)
	local function trafienie(fx, k)
		local D, p, z, kier = k.D, k.punkt, k.ziemia, k.kier
		local srodek = D:cfZiemi().Position + Vector3.new(0, D.wpis.wysokosc * 0.52, 0)
		local W = math.clamp(D.wpis.wysokosc / 4, 0.85, 1.6) 
		local R = K.promienPostaci(D) + 0.25
		K.blysk(fx, D, MALINA_JASNA, 0.1)
		pazury(fx, srodek, DRUGI - 0.01, 0.98 * W, 1, false)
		odlamki(fx, p, kier, { "kolec", "jagoda", "lisc", "kolec", "drzazga", "gruda" }, 6.5, 12, 1.25, 0.62, z.Y)
		po(fx, DRUGI, function()
			pazury(fx, D:cfZiemi().Position + Vector3.new(0, D.wpis.wysokosc * 0.5, 0), 0.32, (if k.krytyk then 0.95 else 1.05) * W, -1, true) -- krytyk gra w zwolnieniu: mniejsze, żeby nie zasłoniły celu
			bruzdy(fx, z, kier, 5, 1.35, true)
			odlamki(fx, p, kier, { "kolec", "galazka", "jagoda", "gruda", "kolec" }, 8, 15, 1.4, 0.9, z.Y)
		end)
		po(fx, DRUGI + 0.34, function()
			korona(fx, z, R, 3.1 * W, 1)
			odlamki(fx, z + Vector3.new(0, 0.4, 0), Vector3.zero, { "drzazga", "jagoda", "drzazga", "jagoda" }, 5.5, 15, 1.35, 0.85, z.Y)
		end)
	end
	Scenki.cierniowe_pazury = {
		start = start,
		trafienie = trafienie,
	}

	------------------------------------------------------------------ BLEED: wieniec cierni i trzy zadrapania
	--[[ Pole 7 arkusza: pleciony wieniec ściska cel w pasie, a nad głową wiszą trzy malinowe zadrapania. Co chwilę
		z wieńca kapie malinowa kropla; przy zadaniu obrażeń wieniec się zaciska, a zadrapania rosną. ]]
	local function wieniecCierni(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.55)
		local s = o.s
		local function b(nazwa: string, kolor: Color3): BasePart
			return ksztalt(o:bryla(nazwa, kolor, GLADKI), nazwa)
		end
		local N = 9
		local pedy, kolce, slady, krople = { {}, {} }, {}, {}, {}
		for i = 1, N do
			pedy[1][i], pedy[2][i] = b("blok", PNACZE[i % 3 + 1]), b("blok", PNACZE[(i + 1) % 3 + 1])
			kolce[i] = { p = b("rog", KREM[i % 2 + 1]), w = r(0.85, 1.2), y = if i % 2 == 0 then 0.5 else -0.35 }
		end
		for i = 1, 3 do
			slady[i] = { b("klin", MALINA), b("klin", MALINA_JASNA) }
			krople[i] = { p = b("rog", MALINA), q = b("blok", MALINA), f = i / 3, kat = i * 2.3 }
		end
		function o:rysuj(cf)
			local w = self.w
			local puls = self.pulsy / 0.55
			local wejscie = sprezyscie(self.wiek / 0.3)
			local scisk = 1 - 0.14 * math.sin(math.pi * math.clamp(puls * 1.4, 0, 1))
			local rx, rz = (w.szerokosc * 0.5 + 0.38 * s) * scisk, (w.glebokosc * 0.5 + 0.45 * s) * scisk
			local x = cf * CFrame.new(0, w.wysokosc * 0.36, 0) * CFrame.Angles(0.07 * math.sin(self.wiek * 1.7), self.wiek * 0.5, 0.07 * math.cos(self.wiek * 1.3))
			local g = 0.23 * s * wejscie
			local srodek = x.Position
			local pkt = {}
			for i = 0, N do
				local kat = i / N * PI2
				local fi = i / N * 3 * PI2 * 0.5 + (if i == N then math.pi else 0) -- trzy półskręty zamykają pęd na drugim pędzie
				local promien = Vector3.new(math.cos(kat) * rx, 0, math.sin(kat) * rz)
				local a = math.cos(fi) * 0.62 * g
				local y = math.sin(fi) * 0.62 * g
				pkt[i] = { (x * CFrame.new(promien * (1 + a / rx) + Vector3.new(0, y, 0))).Position, (x * CFrame.new(promien * (1 - a / rx) - Vector3.new(0, y, 0))).Position }
			end
			for i = 1, N do
				for j = 1, 2 do
					local od, ddo = pkt[i - 1][j], pkt[i][j]
					local d = ddo - od
					local oo, nn, mm = rama(d, Vector3.yAxis)
					ust(pedy[j][i], Vector3.new(g, g, d.Magnitude + g * 0.4), CFrame.fromMatrix((od + ddo) * 0.5, nn, mm, oo * -1) * CFrame.Angles(0, 0, rad(45)))
				end
				local k = kolce[i]
				local c = (pkt[i][1] + pkt[i][2]) * 0.5
				local dl = 0.5 * s * k.w * wejscie * (1 + 0.45 * puls)
				local na = c - srodek
				kolec(k.p, c + na.Unit * g * 0.4, na.Unit + Vector3.new(0, k.y, 0), dl, dl * 0.5, Vector3.yAxis)
			end
			-- zadrapania nad głową, przodem do kamery; otwierają się jedno po drugim
			local glowa = doKamery(cf.Position + Vector3.new(0, math.min(w.wysokosc + 0.5 * s, math.max(w.wysokosc * 0.9, 6.4)), 0), 0.3)
			local wiel = 1.15 * s * (1 + 0.35 * math.sin(math.pi * math.clamp(puls * 1.2, 0, 1)))
			for i, q in slady do
				local otw = sprezyscie((self.wiek - 0.08 * i) / 0.2)
				local dl = wiel * (if i == 2 then 1.12 else 0.95) * otw
				romb(q[1], q[2], glowa * CFrame.new((2 - i) * 0.44 * wiel, (2 - i) * 0.1 * wiel, 0) * CFrame.Angles(0, 0, rad(-28)) * CFrame.Angles(rad(90), 0, 0) * CFrame.Angles(0, 0, rad(90)), dl, 0.27 * wiel * otw, 0.1, 0.14)
			end
			for _, k in krople do
				local u = (self.wiek * 0.8 + k.f) % 1
				local spada = math.max(0, (u - 0.4) / 0.6)
				local kr = 0.2 * s * gladko(u / 0.35) * (if u > 0.95 then 0 else 1)
				local c = (cf * CFrame.new(math.cos(k.kat) * rx, w.wysokosc * 0.33 * (1 - spada * spada) - 0.1, math.sin(k.kat) * rz)).Position
				kolec(k.p, c, Vector3.new(0.02, 1, 0), kr * 1.7, kr, Vector3.zAxis)
				ust(k.q, Vector3.new(kr, kr * 0.7, kr), CFrame.new(c - Vector3.new(0, kr * 0.3, 0)))
			end
		end
		function o:buch(cf)
			odlamki(self.fx or fx, cf.Position + Vector3.new(0, self.w.wysokosc * 0.4, 0), Vector3.zero, { "drzazga", "jagoda", "drzazga", "jagoda", "drzazga" }, 5, 8, 0.8 * s, 0.55, cf.Position.Y)
		end
		return o
	end

	Efekty.WYGLADY.wieniec_cierni = wieniecCierni
end

function M.zarejestruj(Efekty, ScenkiWalki)
	zbuduj(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
