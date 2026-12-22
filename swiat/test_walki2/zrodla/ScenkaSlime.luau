--[[
	ScenkaSlime — „Acid Splash” Leśnego Slime'a według arkusza Pawła z 22.12.2026: wielki glut z liściem i grzybkiem
	w środku, ogon z kropli, korona gęstego żelu wokół celu, bąblująca kałuża i pęknięta tarcza (ARMOR BREAK).

	Zbudowane na ScenkiWalki.narzedzia, więc bryły idą z tej samej puli i liczą się w czasie sceny (zatrzymanie klatki,
	zwolnienie krytyka, tempo ×2 / ×4). Użycie: require(ScenkaSlime).zarejestruj(Efekty3D, ScenkiWalki).

	Glut nie ma własnego toru: idzie za kością „Kula” z klipu modelu (swiat/postacie/lesny_slime.py, klip umiejetnosc),
	więc wylatuje i dolatuje w tych samych chwilach co dotąd. Bez kości (inny aktor) leci zwykłym łukiem.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
local rad = math.rad

local function zbuduj(K, Scenki, Efekty)
	local wez, ruch, ust, po = K.wez, K.ruch, K.ust, K.po
	local wybicie, gladko, sprezyscie, r = K.wybicie, K.gladko, K.sprezyscie, K.r
	local doKamery, naZiemi = K.doKamery, K.naZiemi
	local NEON, GLADKI = Enum.Material.Neon, Enum.Material.SmoothPlastic

	local function hex(h: string): Color3
		return Color3.fromHex(h)
	end
	-- od światła do cienia: żółty środek, limonka, zieleń, ciemny brzeg i fioletowy cień od spodu
	local JASNY, CYTRYNA, LIMONKA, ZIELEN, CIEMNY, FIOLET = hex("#F2FF8A"), hex("#CDF03C"), hex("#86D62A"), hex("#45A832"), hex("#1E7448"), hex("#6B4A86")
	local BIEL = hex("#FFFFFF")
	local LISC, LISC_CIEN = hex("#2F9A38"), hex("#1E6B2C")
	local GRZYB, TRZON = hex("#E2392B"), hex("#F6EAD2")
	local STAL, STAL_CIEN, STAL_BRZEG = hex("#B2BDCB"), hex("#8592A6"), hex("#46505F")

	-- jak CFrame.lookAt, ale dwa te same punkty nie dają NaN
	local function wzdluz(a: Vector3, b: Vector3): CFrame
		return if (b - a).Magnitude > 0.001 then CFrame.lookAt(a, b) else CFrame.new(a)
	end

	local ROZMIAR = 2.05 -- średnica gluta w locie (slime ma 2,7, kot 4,0 wzrostu)

	--[[ Glut: ciemny i fioletowy brzeg z tyłu, żółty środek, liść i grzybek od strony kamery, a na wierzchu przezroczysta
		skórka z połyskiem. rysuj(p, kier, w, dl, obrot): p = środek, kier = kierunek lotu, w = średnica, dl = wydłużenie. ]]
	local function glut(b)
		local fiolet, brzeg = b("elipsa", FIOLET), b("elipsa", CIEMNY)
		local srodek, serce, swiatlo = b("elipsa", LIMONKA), b("elipsa", CYTRYNA), b("elipsa", JASNY)
		local skorka = b("elipsa", LIMONKA)
		local polysk, polysk2 = b("elipsa", BIEL), b("elipsa", BIEL)
		local lisc = { b("elipsa", LISC), b("elipsa", LISC), b("elipsa", LISC), b("blok", LISC_CIEN) }
		local trzon, kapelusz = b("elipsa", TRZON), b("elipsa", GRZYB)
		local kropki = { b("elipsa", TRZON), b("elipsa", TRZON), b("elipsa", TRZON) }
		return function(p: Vector3, kier: Vector3, w: number, dl: number, obrot: number)
			local lot = CFrame.lookAt(p, p + kier)
			local kam = doKamery(p, 0) -- −Z patrzy w kamerę
			local bok = 1 - (dl - 1) * 0.45
			local W = Vector3.new(w * bok, w * bok, w * dl)
			local tyl = kam * CFrame.new(0, 0, w * 0.12)
			ust(fiolet, W * 1.02, (lot - p) + (tyl * CFrame.new(w * -0.04, w * -0.06, w * 0.08)).Position)
			ust(brzeg, W * 1.04, (lot - p) + (tyl * CFrame.new(0, w * -0.035, 0)).Position)
			ust(srodek, W * 0.93, lot)
			ust(serce, W * 0.8, (lot - p) + (kam * CFrame.new(0, w * 0.03, w * -0.1)).Position)
			ust(swiatlo, W * 0.56, (lot - p) + (kam * CFrame.new(w * 0.05, w * 0.07, w * -0.22)).Position)
			ust(skorka, W, lot, 0.68)
			ust(polysk, Vector3.new(0.3, 0.13, 0.05) * w, kam * CFrame.new(w * 0.22 * bok, w * 0.3 * bok, w * -0.38) * CFrame.Angles(0, 0, rad(-38)))
			ust(polysk2, Vector3.new(0.09, 0.08, 0.05) * w, kam * CFrame.new(w * 0.36 * bok, w * 0.13 * bok, w * -0.36))
			-- liść po lewej, grzybek po prawej (od strony widza), lekko kiwają się w żelu
			local x = kam * CFrame.new(0, 0, w * -0.45) * CFrame.Angles(0, 0, math.sin(obrot) * 0.22)
			local l = x * CFrame.new(w * 0.19, w * 0.02, 0) * CFrame.Angles(0, 0, rad(32))
			ust(lisc[1], Vector3.new(0.13, 0.36, 0.06) * w, l * CFrame.new(0, w * 0.03, 0))
			ust(lisc[2], Vector3.new(0.11, 0.26, 0.055) * w, l * CFrame.new(w * 0.055, w * -0.01, 0) * CFrame.Angles(0, 0, rad(-48)))
			ust(lisc[3], Vector3.new(0.11, 0.26, 0.055) * w, l * CFrame.new(w * -0.055, w * -0.01, 0) * CFrame.Angles(0, 0, rad(48)))
			ust(lisc[4], Vector3.new(0.025, 0.4, 0.07) * w, l * CFrame.new(0, w * -0.05, 0))
			local g = x * CFrame.new(w * -0.18, w * -0.06, 0) * CFrame.Angles(0, 0, rad(-14))
			ust(trzon, Vector3.new(0.12, 0.24, 0.07) * w, g * CFrame.new(0, w * -0.08, 0))
			ust(kapelusz, Vector3.new(0.34, 0.22, 0.09) * w, g * CFrame.new(0, w * 0.06, w * -0.01))
			for i, q in { { 0, 0.1, 0.075 }, { 0.095, 0.05, 0.06 }, { -0.095, 0.045, 0.06 } } do
				ust(kropki[i], Vector3.new(q[3], q[3], 0.04) * w, g * CFrame.new(w * q[1], w * q[2], w * -0.05))
			end
		end
	end

	-- kałuża: nieregularna plama z ciemnym brzegiem, jasnym środkiem i bąblami, które rosną i pękają; na końcu wsiąka
	local function kaluza(fx, z: Vector3, promien: number, trwa: number)
		return ruch(fx, trwa + 0.4, function(b)
			local platy = {}
			local N = 7
			for i = 0, N do
				local kat = i / N * 6.283 + r(-0.18, 0.18)
				local R = if i == 0 then 0 else promien * r(0.72, 0.9)
				platy[i + 1] = { d = b("walec", CIEMNY), g = b("walec", LIMONKA), k = Vector3.new(math.cos(kat), 0, math.sin(kat)) * R,
					w = if i == 0 then promien * 1.75 else promien * r(0.5, 0.8), o = if i == 0 then 0 else r(0.02, 0.08), y = i * 0.004 }
			end
			local srodek = b("walec", CYTRYNA)
			local bable = {}
			for i = 1, 5 do
				local kat = i * 2.4 + r(-0.3, 0.3)
				bable[i] = { p = b("kula", if i % 2 == 0 then CYTRYNA else LIMONKA), q = b("kula", BIEL), k = Vector3.new(math.cos(kat), 0, math.sin(kat)) * promien * r(0.55, 0.95),
					w = r(0.45, 0.85), o = r(0, 1), t = r(0.55, 0.8) }
			end
			local walec = CFrame.Angles(0, 0, rad(90))
			return function(wiek)
				local znika = 1 - gladko((wiek - trwa) / 0.4)
				for _, o in platy do
					local w = o.w * sprezyscie((wiek - o.o) / 0.22) * znika
					local c = z + o.k * wybicie((wiek - o.o) / 0.2) * (0.3 + 0.7 * znika)
					ust(o.d, Vector3.new(0.08, w + 0.26 * znika, w + 0.26 * znika), CFrame.new(c + Vector3.new(0, 0.05 + o.y, 0)) * walec)
					ust(o.g, Vector3.new(0.12, w, w), CFrame.new(c + Vector3.new(0, 0.08 + o.y, 0)) * walec)
				end
				local w = promien * 1.25 * sprezyscie((wiek - 0.05) / 0.25) * znika
				ust(srodek, Vector3.new(0.12, w, w), CFrame.new(z + Vector3.new(0, 0.135, 0)) * walec)
				for _, o in bable do
					local u = ((wiek + o.o) / o.t) % 1
					local g = o.w * (if u < 0.85 then gladko(u / 0.6) else 1.15) * (if u > 0.93 then 0 else 1) * znika * math.min(1, wiek * 5)
					ust(o.p, Vector3.one * g, CFrame.new(z + o.k + Vector3.new(0, 0.12 + g * 0.12, 0)))
					ust(o.q, Vector3.one * g * 0.24, doKamery(z + o.k + Vector3.new(0, 0.12 + g * 0.42, 0), g * 0.4))
				end
			end
		end)
	end

	--[[ Korona: niska ściana żelu i grube języki z kroplą na czubku, wygięte na zewnątrz. Od strony kamery ściana i języki
		są niższe, żeby było widać twarz celu. ]]
	local function korona(fx, z: Vector3, R: number, wys: number, czas: number)
		return ruch(fx, czas, function(b)
			local kam = workspace.CurrentCamera.CFrame.Position - z
			local przod = Vector3.new(kam.X, 0, kam.Z).Unit
			local N = 12
			local l = {}
			for i = 1, N do
				local kat = i / N * 6.283
				local k = Vector3.new(math.cos(kat), 0, math.sin(kat))
				local bliski = math.max(0, k.X * przod.X + k.Z * przod.Z)
				local o: any = { k = k, sciana = b("elipsa", if i % 2 == 0 then LIMONKA else ZIELEN), nizej = 1 - 0.62 * bliski, o = r(0, 0.03) }
				if i % 2 == 0 then
					o.h = wys * r(0.8, 1.2) * o.nizej
					o.czlony = { b("elipsa", LIMONKA), b("elipsa", LIMONKA), b("elipsa", CYTRYNA) }
					o.czubek = b("kula", CYTRYNA)
					o.wygiecie = r(0.85, 1.25)
				end
				l[i] = o
			end
			local luk = 6.283 * R / N
			return function(wiek)
				for _, o in l do
					local t = wiek - o.o
					local wstaje = wybicie(t / 0.13)
					local opada = gladko((t - 0.3) / (czas - 0.36))
					local h = wys * 0.42 * o.nizej * wstaje * (1 - opada)
					local rr = R * (0.72 + 0.28 * wstaje + 0.22 * opada)
					local dol = z + o.k * rr
					local gora = dol + o.k * (h * 0.4) + Vector3.new(0, h, 0)
					local g = 0.5 * (1 - opada * 0.8)
					ust(o.sciana, Vector3.new(luk * 1.5, g, (gora - dol).Magnitude * 1.5 + 0.1) * (if h > 0.08 then 1 else 0), wzdluz((dol + gora) * 0.5, gora))
					if o.h then
						local H = o.h * wstaje * (1 - opada ^ 1.6)
						local wyg = o.wygiecie * (0.55 + 0.7 * opada) * wys * 0.42
						local function punkt(u: number): Vector3
							return dol + o.k * (wyg * u * u) + Vector3.new(0, H * (1 - (1 - u) ^ 1.5) - H * 0.18 * opada * u, 0)
						end
						local gr = 0.62 * (1 - opada ^ 2)
						local stary = punkt(0)
						for j, c in o.czlony do
							local nowy = punkt(j / 3)
							local d = (nowy - stary).Magnitude
							local w = gr * (1.15 - 0.24 * j)
							ust(c, Vector3.new(w, w, d * 1.7) * (if H > 0.12 then 1 else 0), wzdluz((stary + nowy) * 0.5, nowy))
							stary = nowy
						end
						ust(o.czubek, Vector3.one * gr * 0.78 * (if H > 0.12 then 1 else 0), CFrame.new(stary))
					end
				end
			end
		end)
	end

	-- krople żelu: lecą, spłaszczają się na ziemi i znikają
	local function krople(fx, p: Vector3, ile: number, sila: number, gora: number, w: number, czas: number, podloga: number, kier: Vector3)
		return ruch(fx, czas, function(b)
			local l = {}
			for i = 1, ile do
				local kat = i / ile * 6.283 + r(-0.3, 0.3)
				l[i] = { p = b("elipsa", if i % 3 == 0 then CYTRYNA elseif i % 3 == 1 then LIMONKA else ZIELEN), poz = p, w = w * r(0.55, 1.2), lezy = 0,
					v = Vector3.new(math.cos(kat) * sila, gora * r(0.45, 1.1), math.sin(kat) * sila) * r(0.7, 1.15) + kier * sila * 0.25 }
			end
			return function(_, u, d)
				for _, o in l do
					if o.lezy == 0 then
						o.v += Vector3.new(0, -38 * d, 0)
						o.poz += o.v * d
						if o.poz.Y < podloga + 0.1 and o.v.Y < 0 then
							o.poz = Vector3.new(o.poz.X, podloga + 0.1, o.poz.Z)
							o.lezy = d
						end
					else
						o.lezy += d
					end
					local g = o.w * (1 - u ^ 4)
					if o.lezy > 0 then
						local s = wybicie(o.lezy / 0.12)
						ust(o.p, Vector3.new(g * (1 + 0.9 * s), g * (1 - 0.72 * s), g * (1 + 0.9 * s)), CFrame.new(o.poz))
					else
						ust(o.p, Vector3.new(g * 0.82, g * 0.82, g * 1.35), wzdluz(o.poz, o.poz + o.v))
					end
				end
			end
		end)
	end

	-- żel spływa po celu: grube krople zjeżdżają z głowy w dół i zostawiają krótki ślad
	local function sciek(fx, D, czas: number)
		return ruch(fx, czas, function(b)
			local w = D.wpis
			local l = {}
			for i = 1, 5 do
				l[i] = { p = b("elipsa", if i % 2 == 0 then CYTRYNA else LIMONKA), x = (i - 3) * 0.21 + r(-0.05, 0.05), g = r(0.32, 0.5), o = r(0, 0.18), h = r(0.86, 0.98), dol = r(0.2, 0.45) }
			end
			return function(wiek)
				local c = D:cfZiemi().Position
				for _, o in l do
					local u = math.clamp((wiek - o.o) / (czas - 0.25), 0, 1)
					local y = w.wysokosc * (o.h + (o.dol - o.h) * u ^ 1.7)
					local x = doKamery(c + Vector3.new(0, y, 0), 0)
					local g = o.g * math.min(1, wiek * 12) * (1 - gladko((u - 0.7) / 0.3))
					ust(o.p, Vector3.new(g * (1 - 0.25 * u), g * (1.1 + 0.9 * math.sin(math.pi * u)), g * 0.55), x * CFrame.new(o.x * w.szerokosc, 0, w.glebokosc * -0.5 - 0.12))
				end
			end
		end)
	end

	-- jasnozielona para: kłębki z ogonkiem unoszą się znad kałuży i kurczą
	local function para(fx, z: Vector3, promien: number, czas: number)
		return ruch(fx, czas, function(b)
			local l = {}
			for i = 1, 3 do
				local kat = i * 2.1 + r(-0.4, 0.4)
				l[i] = { a = b("kula", hex("#BFE58A")), b = b("kula", hex("#A9D873")), k = Vector3.new(math.cos(kat), 0, math.sin(kat)) * promien * r(0.5, 0.95), w = r(0.55, 0.85), o = (i - 1) * 0.17 }
			end
			return function(wiek)
				for _, o in l do
					local u = math.clamp((wiek - o.o) / (czas - 0.36), 0, 1)
					local g = if u <= 0 then 0 else o.w * gladko(u * 5) * (1 - u ^ 2.5)
					local c = z + o.k + Vector3.new(math.sin(u * 7 + o.o * 9) * 0.22, 0.3 + 2.6 * wybicie(u * 0.8), 0)
					ust(o.a, Vector3.one * g, CFrame.new(c))
					ust(o.b, Vector3.one * g * 0.55, CFrame.new(c + Vector3.new(math.sin(u * 7 + 2) * 0.2, g * -0.72, 0)))
				end
			end
		end)
	end

	local function chlapniecie(fx, z: Vector3, sila: number) -- glut, który minął cel: mała korona i kałuża na ziemi
		korona(fx, z, 0.9 * sila, 1.5 * sila, 0.5)
		kaluza(fx, z, 1.4 * sila, 0.8)
		krople(fx, z + Vector3.new(0, 0.5, 0), 8, 5, 12, 0.45, 0.7, z.Y, Vector3.zero)
	end

	Scenki.kwasny_plusk = {
		start = function(fx, k)
			local A, kier = k.A, k.kier
			local kosc = A.model and A.model:FindFirstChild("Kula")
			local ziemia = A:cfZiemi().Position
			local buzia = ziemia + kier * 1.9 + Vector3.new(0, 1, 0)
			local T = math.max(0.12, k.czas - 0.55) -- mniej więcej tyle zostało do wyplucia
			local wylot = nil
			local function gdzie(wiek: number): Vector3
				if kosc then
					-- kość kończy na wysokości piersi; po uniku celu nie ma, więc glut spada na ziemię
					local u = if k.unik and wylot then math.clamp((wiek - wylot) / math.max(k.czas - wylot, 0.05), 0, 1) else 0
					return kosc.Position - Vector3.new(0, 0.84 * u * u, 0)
				end
				local u = math.clamp((wiek - T) / math.max(k.czas - T, 0.05), 0, 1)
				local cel = Vector3.new(k.punkt.X, k.ziemia.Y + 0.4, k.punkt.Z)
				return buzia:Lerp(cel, u) + Vector3.new(0, 10 * u * (1 - u), 0)
			end
			-- mała bańka z modelu jest w środku gluta: na czas scenki schowana, żeby nie mignęła obok niego
			if kosc then
				local banka = {}
				for _, n in { "Banka kwasu", "Banka blysk", "Banka blysk maly" } do
					local b = kosc:FindFirstChild(n)
					if b then
						table.insert(banka, b)
					end
				end
				local zostalo = k.czas + 0.3
				fx:dodaj({
					krok = function(_, d)
						zostalo -= d
						for _, b in banka do
							b.LocalTransparencyModifier = 1
						end
						return zostalo > 0
					end,
					zniszcz = function()
						for _, b in banka do
							b.LocalTransparencyModifier = 0
						end
					end,
				})
			end
			-- placek: galareta chlupie na boki, a krople z ziemi wracają do buzi
			po(fx, T * 0.3, function()
				krople(fx, ziemia + Vector3.new(0, 0.6, 0), 8, 5.5, 7, 0.4, 0.5, ziemia.Y, Vector3.zero)
			end)
			K.zbieranie(fx, function()
				return gdzie(0) + kier * 0.4
			end, { CYTRYNA, LIMONKA }, 10, 2.2, T * 0.95, 0.4)
			local ostatni = nil
			ruch(fx, k.czas, function(b)
				local rysuj = glut(b)
				local ogon = {}
				for j = 1, 7 do
					ogon[j] = b("elipsa", CYTRYNA:Lerp(LIMONKA, math.min(1, j / 4)):Lerp(ZIELEN, math.max(0, (j - 4) / 5)))
				end
				local smugi = { b("elipsa", ZIELEN), b("elipsa", LIMONKA), b("elipsa", CIEMNY) }
				local slad = {}
				local kLotu = kier
				local gub = 0
				return function(wiek, _, d)
					local p = gdzie(wiek)
					local przed = (p.X - ziemia.X) * kier.X + (p.Z - ziemia.Z) * kier.Z
					if not wylot and (if kosc then przed > 2.5 else wiek >= T) then
						wylot = wiek
						local od = buzia + Vector3.new(0, 0.2, 0)
						K.pierscien(fx, CFrame.lookAt(od, od + kLotu), LIMONKA, 0.4, 1.5, 0.24, 0, 0.5, GLADKI)
						krople(fx, od, 7, 4.5, 6, 0.42, 0.5, ziemia.Y, kier * 2)
					end
					ostatni = p
					if not wylot then
						-- rośnie przed buzią i drży, im bliżej plucia, tym mocniej
						local u = math.clamp((wiek - T * 0.42) / (T * 0.5), 0, 1)
						local w = ROZMIAR * 0.58 * gladko(u) * (1 + 0.05 * math.sin(wiek * 45) * u)
						rysuj(p + kier * w * 0.42, kier, w, 0.94, wiek * 5)
						for _, o in ogon do
							ust(o, Vector3.zero, CFrame.new(p))
						end
						for _, o in smugi do
							ust(o, Vector3.zero, CFrame.new(p))
						end
						return
					end
					local t = wiek - wylot
					local w = ROZMIAR * (0.6 + 0.4 * wybicie(t / 0.2))
					table.insert(slad, { p = p, t = wiek }) -- najnowsze na końcu
					if #slad > 24 then
						table.remove(slad, 1)
					end
					local function dawniej(ile: number): Vector3
						for i = #slad - 1, 1, -1 do
							local nowszy, starszy = slad[i + 1], slad[i]
							if wiek - starszy.t >= ile then
								return nowszy.p:Lerp(starszy.p, math.clamp((ile - (wiek - nowszy.t)) / math.max(nowszy.t - starszy.t, 0.001), 0, 1))
							end
						end
						return slad[1].p
					end
					-- kierunek z dłuższego odcinka toru: kość rusza się co drugą klatkę, więc różnica dwóch klatek kłamie
					local tor = p - dawniej(0.07)
					if tor.Magnitude > 0.15 then
						kLotu = tor.Unit
					end
					rysuj(p, kLotu, w, 1.13 + 0.1 * math.sin(t * 24), wiek * 6)
					local gora = kLotu:Cross(Vector3.yAxis):Cross(kLotu)
					for j, o in ogon do
						local op = 0.032 * j
						local c = dawniej(op)
						local wzd = dawniej(math.max(0, op - 0.04)) - dawniej(op + 0.04) -- ogon wygina się po torze
						local kj = if wzd.Magnitude > 0.1 then wzd.Unit else kLotu
						local g = w * (0.78 - 0.085 * j) * math.min(1, t / (op + 0.02))
						-- od czwartego członu ogon rozdwaja się w górę i w dół
						local bok = if j >= 4 then (if j % 2 == 0 then 0.2 else -0.2) * w * (j - 3) * 0.5 else math.sin(wiek * 22 + j) * 0.05 * w
						ust(o, Vector3.new(g * 0.9, g * 0.9, math.max(g * 1.9, w * 0.9 * math.min(1, t / 0.1))), CFrame.lookAt(c + gora * bok, c + gora * bok + kj))
					end
					for j, o in smugi do
						local op = 0.12 + 0.035 * j
						local c = dawniej(op) + gora * ((j - 2) * 0.34 * w) - kLotu * 0.5
						local g = math.min(1, t / (op + 0.04))
						ust(o, Vector3.new(0.13, 0.13, (1.5 + 0.35 * j) * g) * (if g > 0.3 then 1 else 0), CFrame.lookAt(c, c + kLotu))
					end
					gub += d
					if gub > 0.07 then
						gub = 0
						krople(fx, dawniej(0.1), 2, 1.6, 2.5, 0.38, 0.55, ziemia.Y, Vector3.zero)
					end
				end
			end)
			if k.unik then
				po(fx, k.czas, function()
					local p = ostatni or k.punkt
					chlapniecie(fx, Vector3.new(p.X, k.ziemia.Y, p.Z), 1)
				end)
			end
		end,
		trafienie = function(fx, k)
			local D, z, kier = k.D, k.ziemia, k.kier
			local p = Vector3.new(k.punkt.X, math.min(k.punkt.Y, z.Y + 2), k.punkt.Z) -- pierś, nie głowa
			local R = K.promienPostaci(D) + 0.1
			K.blysk(fx, D, LIMONKA, 0.1)
			-- glut rozpłaszcza się na celu
			ruch(fx, 0.17, function(b)
				local a, c = b("elipsa", LIMONKA), b("elipsa", CYTRYNA)
				return function(_, u)
					local g = wybicie(u)
					local cf = CFrame.lookAt(p, p + kier)
					local w = ROZMIAR * (1 + 1.1 * g) * (1 - gladko((u - 0.6) / 0.4) * 0.75)
					ust(a, Vector3.new(w, w * 0.95, ROZMIAR * (1 - 0.7 * g)), cf, 0.25)
					ust(c, Vector3.new(w * 0.62, w * 0.6, ROZMIAR * (1 - 0.6 * g)), cf, 0.1)
				end
			end)
			korona(fx, z, R, 3 * k.s + 0.7, 0.78)
			kaluza(fx, z, R * 1.35, 1.55)
			krople(fx, p, 10, 7.5, 15, 0.62, 0.95, z.Y, kier)
			K.pierscien(fx, naZiemi(z), LIMONKA, R * 0.6, R * 2.5, 0.42, 0.02, 0.5, GLADKI)
			sciek(fx, D, 1.25)
			po(fx, 0.5, function()
				para(fx, z, R, 1.15)
			end)
		end,
	}

	--[[ ARMOR BREAK po kwasie: przed piersią staje stalowa tarcza, pęka zygzakiem, połowy odjeżdżają na boki, a spomiędzy
		nich lecą żółte odłamki. Potem do końca statusu z ciała odpadają małe płytki, a po nich spływa kwas. ]]
	local function tarczaPeka(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 1.35)
		local s = o.s
		--[[ Połowa tarczy = ciemne listwy na brzegach (z ukosa, bez schodków) i płyty pod nimi. Współrzędne w jednostkach
			tarczy: OBRYS dla prawej połowy (lewa to odbicie), PEKNIECIE wspólne dla obu, więc połowy do siebie pasują. ]]
		local OBRYS = { { 0.84, 0.9 }, { 0.86, 0.2 }, { 0.62, -0.42 }, { 0, -1.02 } }
		local PEKNIECIE = { { 0.03, 0.78 }, { -0.11, 0.45 }, { 0.12, 0.12 }, { -0.1, -0.22 }, { 0.09, -0.56 }, { 0, -1.02 } }
		local PLYTY = { { 0.62, 0.42, 0.82, -0.04 }, { 0.28, 0.36, 0.84, 0 }, { -0.05, 0.36, 0.74, 0.01 }, { -0.36, 0.32, 0.55, 0 }, { -0.7, 0.4, 0.17, 0.04 } } -- y, wysokość, brzeg, pęknięcie
		local function listwa(ax: number, ay: number, bx: number, by: number, gr: number, z: number)
			local dx, dy = bx - ax, by - ay
			return { cf = CFrame.new((ax + bx) * 0.5, (ay + by) * 0.5, z), kat = math.atan2(dy, dx), w = Vector3.new(math.sqrt(dx * dx + dy * dy) + gr * 0.8, gr, 0.2) }
		end
		local pol = {}
		for i = 1, 2 do
			local str = if i == 1 then -1 else 1
			local x = {}
			local function dodaj(kolor: Color3, l)
				l.p = o:bryla("blok", kolor, GLADKI)
				table.insert(x, l)
			end
			dodaj(STAL_BRZEG, listwa(PEKNIECIE[1][1], PEKNIECIE[1][2], str * OBRYS[1][1], OBRYS[1][2], 0.13, 0))
			for j = 1, #OBRYS - 1 do
				dodaj(STAL_BRZEG, listwa(str * OBRYS[j][1], OBRYS[j][2], str * OBRYS[j + 1][1], OBRYS[j + 1][2], 0.13, 0))
			end
			for j = 1, #PEKNIECIE - 1 do
				dodaj(STAL_BRZEG, listwa(PEKNIECIE[j][1] + str * 0.03, PEKNIECIE[j][2], PEKNIECIE[j + 1][1] + str * 0.03, PEKNIECIE[j + 1][2], 0.08, 0))
			end
			local jasna, ciemna = if i == 1 then STAL else STAL:Lerp(STAL_CIEN, 0.4), if i == 1 then STAL:Lerp(STAL_CIEN, 0.4) else STAL_CIEN
			for j, q in PLYTY do
				local sz = q[3] - q[4] * str
				dodaj(jasna:Lerp(ciemna, (j - 1) / 4), { cf = CFrame.new((q[4] + str * q[3]) * 0.5, q[1], 0), kat = 0, w = Vector3.new(sz, q[2], 0.12) })
			end
			dodaj(ciemna, listwa(str * 0.5, -0.33, str * 0.14, -0.69, 0.32, 0.005)) -- skos przy szpicu
			dodaj(STAL_BRZEG, listwa(str * 0.12, 0.12, str * 0.45, 0.28, 0.05, -0.04)) -- rysa od pęknięcia
			dodaj(STAL_BRZEG, listwa(str * 0.09, -0.3, str * 0.36, -0.16, 0.05, -0.04))
			pol[i] = x
		end
		local odl = {}
		for i = 1, 5 do
			odl[i] = { p = o:bryla("blok", if i % 2 == 0 then JASNY else CYTRYNA, NEON), x = r(-0.22, 0.22), y = -0.8 + i * 0.32, w = r(0.15, 0.26), o = r(0, 6), v = r(0.5, 1.2) }
		end
		local pl = {}
		for i = 1, 4 do
			pl[i] = { p = o:bryla("blok", if i % 2 == 0 then STAL else STAL_CIEN, GLADKI), q = o:bryla("kula", LIMONKA, GLADKI), f = i / 4, kat = i * 2.5, y = r(0.5, 0.8), w = Vector3.new(r(0.42, 0.62), r(0.36, 0.52), 0.13) * s, o = r(0, 6) }
		end
		function o:rysuj(cf)
			local w = self.w
			for _, k in pl do
				local u = (self.wiek * 0.55 + k.f) % 1
				local sp = math.max(0, (u - 0.3) / 0.7)
				local y = math.max(w.wysokosc * (k.y - 0.95 * sp * sp), 0.1)
				local R = 0.52 + 0.2 * sp
				local c = cf * CFrame.new(math.cos(k.kat) * w.szerokosc * R, y, math.sin(k.kat) * w.glebokosc * R)
				local g = math.min(u / 0.2, 1) * (1 - sp ^ 6)
				ust(k.p, k.w * g, c * CFrame.Angles(k.o + sp * 7, k.o, sp * 4))
				ust(k.q, Vector3.one * 0.3 * s * g * (1 - sp), c * CFrame.new(0, 0.25 * s, 0))
			end
			local u = 1 - self.pulsy / 1.35 -- 0…1 przez cały pokaz tarczy
			local widac = self.pulsy > 0
			local peka = wybicie((u - 0.24) / 0.3)
			local g = (if widac then sprezyscie(u / 0.13) * (1 - gladko((u - 0.84) / 0.16)) else 0) * 1.15 * s
			-- przy bliskiej kamerze (początek następnej tury) mniejsza, żeby nie zasłoniła walki
			g *= math.clamp(((workspace.CurrentCamera.CFrame.Position - cf.Position).Magnitude - 5) / 9, 0.35, 1)
			local x = doKamery(cf.Position + Vector3.new(0, w.wysokosc * 0.6, 0), K.promienPostaci(self.aktor) + 0.7)
			local drzy = if u > 0.12 and u < 0.24 then math.sin(self.wiek * 90) * 0.04 else 0
			for i, q in pol do
				local str = if i == 1 then -1 else 1
				local c = x * CFrame.new((str * (0.02 + 0.34 * peka) + drzy) * g, -0.1 * peka * g, 0) * CFrame.Angles(0, 0, str * -0.2 * peka)
				for _, l in q do
					ust(l.p, l.w * g, c * CFrame.new(l.cf.Position * g) * CFrame.Angles(0, 0, l.kat))
				end
			end
			for _, k in odl do
				local w2 = k.w * g * math.min(1, peka * 2) * (1 - gladko((u - 0.6) / 0.25))
				ust(k.p, Vector3.new(w2 * 0.8, w2 * 1.6, w2 * 0.5), x * CFrame.new(k.x * (1 + peka) * g, (k.y + k.v * peka * 0.45) * g, -0.12 * g) * CFrame.Angles(0, 0, k.o + self.wiek * 3))
			end
		end
		return o
	end

	Efekty.WYGLADY.tarcza_peka = tarczaPeka
end

function M.zarejestruj(Efekty, ScenkiWalki)
	zbuduj(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
