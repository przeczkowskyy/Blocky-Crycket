--[[
	ScenkaStany — JEDEN WYGLĄD KAŻDEGO STANU, bez względu na umiejętność, która go nałożyła (Paweł 23.12.2026: „trochę dużo tak,
	a może jeśli chodzi o efekty np. stuna, żeby miały jedną animację, np. kręcące się nad kotem gwiazdki”).

	Zasady: ten sam symbol co na ikonce stanu przy pasku życia; każdy stan ma swoje stałe miejsce na postaci, więc dwa naraz się
	nie zlewają; najwyżej 24 bryły; stan, który mija sam, maleje albo odlatuje (KONIEC), zamiast zgasnąć nagle.
	  ogluszenie        trzy złote gwiazdki krążą nad głową
	  spowolnienie      łapy przymarznięte do ziemi: bryłki lodu dookoła stóp
	  podpalenie        płomyki na plecach i przy biodrach
	  trucizna          zielone bańki płyną w górę wzdłuż ciała
	  krwawienie        czerwone krople spadają z boku
	  zdarcie_pancerza  pęknięta tarcza wisi za plecami
	  kamienna_skora    kamienie krążą na wysokości pasa
	  bariera           przezroczysta bańka dookoła ciała
	  skupienie         złoty celownik za głową

	Odtwarzacz (Sesja.wygladEfektu) bierze wygląd z tabeli M.STANY. Stan usunięty z tej tabeli wraca do osobnych wyglądów
	umiejętności (pole `wyglady` we wpisach, tabele WYGLADY w plikach Scenka<Nazwa>).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.STANY = {
	ogluszenie = "stan_gwiazdki",
	spowolnienie = "stan_lod",
	podpalenie = "stan_plomyki",
	trucizna = "stan_banki",
	krwawienie = "stan_krople",
	zdarcie_pancerza = "stan_tarcza",
	kamienna_skora = "stan_kamienie",
	bariera = "stan_kopula",
	skupienie = "stan_celownik",
}

local rad = math.rad
local V = Vector3.new
local KONIEC = 0.3 -- s; stan, który mija sam, nie gaśnie nagle, tylko odlatuje albo maleje

function M.zarejestruj(Efekty, ScenkiWalki)
	local K = ScenkiWalki.narzedzia
	local gladko, sprezyscie = K.gladko, K.sprezyscie

	--[[ Wspólna podstawa. przygotuj(b, q, aktor) → rysuj(m, wiek, puls, wejscie, d); b jak w K.bryly, q = wielkość postaci,
		m = { ziemia, glowa (Vector3), kot = to kot, h = wzrost, R = promień ciała, bok = strona pleców na ekranie, e = układ
		przodem do widza w punkcie na ziemi, koniec = 0 → 1 przy pożegnaniu }; puls 1 → 0 po nałożeniu i każdym tyknięciu;
		wejscie 0 → 1, a przy pożegnaniu z powrotem do 0. oslania = ozdoba drga, gdy przyjmie cios. ]]
	local function stan(czasPulsu: number, przygotuj, odpryski, oslania: boolean?)
		return function(fx, aktor)
			local o = K.nowyStatus(fx, aktor, czasPulsu)
			local h = K.wzrostCelu(aktor)
			local q = math.clamp(h / 4.4, 0.9, 1.8)
			local R = K.cialo(aktor)
			local kosc = aktor.model and aktor.model:FindFirstChild("Head") -- kot
			local kark = not kosc and aktor.model and aktor.model:FindFirstChild("Glowa") -- potwór: sam staw szyi, wysokość z tabeli
			local rysuj = przygotuj(function(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
				return o:bryla(ks, kolor, mat)
			end, q, aktor)
			local bok = -1
			local zegar = 0
			local zegna: number? = nil
			local zniszcz = o.zniszcz
			function o:rysuj(cf, d)
				zegar += d
				local wej, u = sprezyscie(zegar / 0.3), 0
				if zegna then
					u = math.min(zegna + d / KONIEC, 1)
					zegna = u
					wej = 1 - gladko(u)
					self.wiek = 0.3 * (1 - u) -- kamera liczy z `wiek` miejsce nad głową: wraca łagodnie, zamiast skoczyć
				end
				local e = K.kuKamerze(cf.Position)
				local zwrot = cf.LookVector:Dot(e.RightVector)
				if math.sign(zwrot) ~= 0 then
					bok = -math.sign(zwrot)
				end
				local glowa = if kosc and kosc:IsA("BasePart") then kosc.Position else cf.Position + V(0, h * 0.84, 0)
				if kark and kark:IsA("BasePart") then
					glowa = V(kark.Position.X, glowa.Y, kark.Position.Z)
				end
				o.czubek = rysuj({ ziemia = cf.Position, glowa = glowa, kot = kosc ~= nil, h = h, R = R, bok = bok, e = e, koniec = u }, zegar, self.pulsy / czasPulsu, wej, d) or o.czubek
				if u >= 1 then
					zniszcz(self)
				end
			end
			-- odtwarzacz woła koniec(), a zaraz po nim zniszcz(): to pierwsze zniszcz() tylko zaczyna pożegnanie
			function o:koniec()
				zegna = 0
			end
			function o:zniszcz()
				if zegna == 0 then
					zegna = 0.001
				else
					zniszcz(self)
				end
			end
			if oslania then
				function o:trafiony()
					self.pulsy = czasPulsu
				end
			end
			if odpryski then
				function o:buch(cf)
					K.rozrzut(fx, odpryski, { p = cf.Position + V(0, h * 0.5, 0), ile = 3, sila = 5, gora = 8, czas = 0.6, podloga = cf.Position.Y, w = 0.8 * q })
				end
			end
			return o
		end
	end

	------------------------------------------------------------------ ogłuszenie
	-- pulchna gwiazdka z pięciu elipsoid: każda leży wzdłuż linii łączącej dwa czubki
	local gw = {}
	for i = 1, 5 do
		local a = 90 + i * 72
		gw[i] = { "elipsa", 1, 0.3, 0.34, math.cos(rad(a)) * 0.15, math.sin(rad(a)) * 0.15, 0, "#FFC928", 0, 0, a + 90, neon = true }
	end
	local GWIAZDKA = K.przedmiot("gwiazdka", gw)
	local OGONEK = K.przedmiot("ogonek_gwiazdki", { { "kula", 1, 1, 1, 0, 0, 0, "#FFE58A", neon = true } })
	Efekty.WYGLADY.stan_gwiazdki = stan(0.7, function(b, q: number, aktor)
		local gwiazdki, ogonki = {}, {}
		for i = 1, 3 do
			gwiazdki[i] = K.bryly(b, GWIAZDKA)
			ogonki[i] = { K.bryly(b, OGONEK), K.bryly(b, OGONEK) }
		end
		local kat = 0
		return function(m, wiek: number, puls: number, wej: number, d: number)
			-- nad kotem krążą ponad uszami, nad niskim potworem tuż nad czubkiem, u wysokiego na wysokości czoła (wyżej są paski życia)
			local gora = if m.h > 5.6 then 0.3 * q elseif m.kot then 1.6 * q else 0.16 * m.h + 0.4 * q
			local R = math.max(1.45 * q, math.min(aktor.wpis.szerokosc * 0.42, 3)) * (1 + 0.9 * m.koniec) -- na koniec rozlatują się na boki
			kat += d * (3.4 + 5 * puls)
			local c = K.kuKamerze(m.glowa + V(0, gora, 0)) * CFrame.Angles(rad(7), 0, rad(-5) + 0.05 * math.sin(wiek * 2.2))
			for i, rys in gwiazdki do
				local a = kat + i * 2.094
				local p = c * V(math.cos(a) * R, 0.12 * q * math.sin(wiek * 6 + i * 2), math.sin(a) * R)
				rys(K.kuKamerze(p) * CFrame.Angles(0, 0, 0.3 * math.sin(wiek * 4 + i)), 0.94 * q * wej * (1 + 0.25 * puls))
				for j, og in ogonki[i] do
					local aj = a - 0.42 - 0.24 * j
					og(CFrame.new(c * V(math.cos(aj) * R, 0, math.sin(aj) * R)), (0.3 - 0.08 * j) * q * wej)
				end
			end
			return m.glowa.Y - m.ziemia.Y + gora + 0.6 * q
		end
	end)

	------------------------------------------------------------------ spowolnienie
	local LOD, LOD_J = "#5AA2F0", "#A2CEFA"
	-- kryształ: jasna i ciemna połowa, spiczasty czubek
	local BRYLKA = K.przedmiot("brylka_lodu", K.razem({ { { "blok", 0.34, 0.9, 0.5, -0.17, 0.3, 0, LOD_J }, { "blok", 0.34, 0.9, 0.5, 0.17, 0.3, 0, LOD } } }, { K.zab(0.5, 0.68, 0.5, "#E4F4FF", LOD_J), 0, 0.75, 0 }))
	local TAFLA = K.przedmiot("tafla_pod_lapami", { { "walec", 0.12, 2, 2, 0, 0, 0, LOD_J, 0, 0, 90 }, { "walec", 0.16, 1.5, 1.5, 0, 0, 0, LOD, 0, 0, 90 } })
	local PLATEK = K.przedmiot("sniezek", { { "kula", 0.26, 0.26, 0.26, 0, 0, 0, "#F2FBFF" } })
	Efekty.WYGLADY.stan_lod = stan(0.5, function(b, q: number)
		local tafla, brylki, sniezki = K.bryly(b, TAFLA), {}, {}
		-- z przodu niższe, żeby nie zasłaniały łap
		local MIEJSCA = { { 192, 0.85 }, { 148, 1.2 }, { 38, 1.3 }, { -10, 0.95 }, { -72, 0.5 } }
		for i, x in MIEJSCA do
			brylki[i] = { K.bryly(b, BRYLKA), rad(x[1]), x[2] }
		end
		for i = 1, 2 do
			sniezki[i] = K.bryly(b, PLATEK)
		end
		return function(m, wiek: number, puls: number, wej: number)
			local R = m.R + 0.1
			tafla(m.e * CFrame.new(0, 0.08, 0), (R + 0.5) * wej)
			for i, x in brylki do
				-- wyrastają jeden po drugim, na koniec maleją razem
				local g = sprezyscie((wiek - 0.03 * i) / 0.22) * (1 - gladko(m.koniec)) * x[3] * q * (1 + 0.22 * math.sin(math.pi * puls))
				-- przodem do widza, każdy pochylony na zewnątrz
				x[1](m.e * CFrame.new(math.cos(x[2]) * R * 1.12, 0, math.sin(x[2]) * R * -0.95) * CFrame.Angles(0, 0, rad(-17) * math.cos(x[2])), g)
			end
			for i, rys in sniezki do
				local u = (wiek * 0.4 + i * 0.5) % 1
				local a = i * 1.7 + wiek * 0.8
				rys(m.e * CFrame.new(math.cos(a) * R * 1.1, m.h * (0.8 - 0.75 * u), math.sin(a) * R * 0.8), q * wej * math.min(1, u * 6, (1 - u) * 6))
			end
		end
	end)

	------------------------------------------------------------------ podpalenie
	local PLOMYK = K.przedmiot("plomyk", { { "elipsa", 0.92, 0.94, 0.7, 0, 0.4, 0, "#FF6A14", neon = true }, { "elipsa", 0.66, 1.06, 0.56, 0.05, 0.68, 0, "#FF6A14", 0, 0, -8, neon = true },
		{ "elipsa", 0.34, 0.8, 0.34, 0.17, 1.08, 0, "#FF6A14", 0, 0, -16, neon = true }, { "elipsa", 0.52, 0.76, 0.5, -0.02, 0.36, 0.16, "#FFC21E", neon = true } })
	local ISKRA = K.przedmiot("iskierka", { { "kula", 0.22, 0.22, 0.22, 0, 0, 0, "#FFC02E", neon = true } })
	Efekty.WYGLADY.stan_plomyki = stan(0.45, function(b)
		-- x = w stronę pleców (1 = brzeg ciała), y = część wzrostu, z = ku widzowi, wielkość
		local MIEJSCA = { { 0.95, 0.6, 0.2, 1.1 }, { 0.8, 0.3, 0.75, 0.9 }, { -0.7, 0.22, 0.7, 0.75 }, { 0.15, 0.12, 0.95, 0.7 } }
		local pl, isk = {}, {}
		for i, x in MIEJSCA do
			pl[i] = { K.bryly(b, PLOMYK), x }
		end
		for i = 1, 3 do
			isk[i] = K.bryly(b, ISKRA)
		end
		return function(m, wiek: number, puls: number, wej: number)
			local s = math.clamp(m.h / 4.4, 0.9, 1.8)
			for i, p in pl do
				local x = p[2]
				local g = x[4] * s * wej * (1 + 0.5 * puls)
				p[1](m.e * CFrame.new(x[1] * m.R * 0.8 * m.bok, x[2] * m.h, x[3] * m.R * 0.8) * CFrame.Angles(0, 0, 0.16 * math.sin(wiek * 9 + i * 2)), g, 1 + 0.2 * math.sin(wiek * 15 + i * 1.7))
			end
			for i, rys in isk do
				local u = (wiek * 0.9 + i * 0.333) % 1
				rys(m.e * CFrame.new((0.5 + 0.3 * math.sin(i * 2.6 + u * 4)) * m.R * m.bok, m.h * (0.55 + 0.55 * u), m.R * 0.4), s * wej * (1 - u))
			end
		end
	end)

	------------------------------------------------------------------ trucizna
	local BANKA = K.przedmiot("trujaca_banka", { { "kula", 1, 1, 1, 0, 0, 0, "#6CBE2C" }, { "elipsa", 0.36, 0.28, 0.2, -0.2, 0.24, 0.4, "#D8F7A8", 0, 0, 30 } })
	Efekty.WYGLADY.stan_banki = stan(0.5, function(b)
		local l = {}
		for i = 1, 7 do
			l[i] = K.bryly(b, BANKA)
		end
		local t = 0
		return function(m, _: number, puls: number, wej: number, d: number)
			t += d * (1 + 2 * puls)
			local s = math.clamp(m.h / 4.4, 0.9, 1.8)
			for i, rys in l do
				local u = (t * 0.5 + i / 7) % 1
				-- na przemian po obu bokach ciała; środek i pyszczek zostają odsłonięte
				local str = if i % 2 == 0 then 1 else -1
				local x = str * m.R * (0.62 + 0.14 * math.sin(u * 7 + i * 2))
				local g = (0.42 + 0.16 * ((i * 3) % 4) / 3) * math.min(1, u * 5) * (if u > 0.9 then 1 + (u - 0.9) * 4 else 1) * (if u > 0.985 then 0 else 1)
				rys(m.e * CFrame.new(x, m.h * (0.08 + 0.92 * u), m.R * (if i % 3 == 0 then -0.5 else 0.55)), g * s * wej * (1 + 0.3 * puls))
			end
		end
	end)

	------------------------------------------------------------------ krwawienie
	-- kula i trójkąt styczny do niej; neon, bo bez cieniowania nie widać łączenia (płaska kropla jak na ikonce)
	local KROPLA = K.przedmiot("kropla", K.razem({ { { "kula", 0.6, 0.6, 0.6, 0, 0, 0, "#C41430", neon = true } } }, { K.zab(0.6, 0.546, 0.2, "#C41430", nil, true), 0, 0.125, 0 },
		{ { { "elipsa", 0.13, 0.22, 0.12, -0.14, 0.02, 0.26, "#FFA2A8", 0, 0, -20, neon = true } } }))
	Efekty.WYGLADY.stan_krople = stan(0.45, function(b)
		local l = {}
		for i = 1, 4 do
			l[i] = K.bryly(b, KROPLA)
		end
		local t = 0
		return function(m, _: number, puls: number, wej: number, d: number)
			t += d * (1 + 0.8 * puls)
			local s = math.clamp(m.h / 4.4, 0.9, 1.8)
			for i, rys in l do
				local u = (t * 0.75 + i * 0.25) % 1
				local wisi = math.min(u / 0.35, 1) -- rośnie i wisi, potem spada
				local sp = math.max(0, (u - 0.35) / 0.65)
				local x = m.bok * m.R * (0.8 - 0.4 * ((i * 2) % 5) / 4)
				local y = m.h * (0.5 + 0.07 * (i % 3)) * (1 - sp * sp) + 0.2
				rys(m.e * CFrame.new(x, y, m.R * 0.75), 0.74 * s * wej * wisi * (if u > 0.97 then 0 else 1) * (1 + 0.35 * puls), 1 + 0.25 * sp)
			end
		end
	end)

	------------------------------------------------------------------ zdarta zbroja
	-- tarcza: prostokąt u góry, dwa kliny w czubek u dołu, za nią ta sama większa i ciemna (rama), na wierzchu pęknięcie
	local function tarcza(w: number, gr: number, z: number, lewa: string, prawa: string)
		local dol = K.razem({ K.zab(0.9 * w, 1.5 * w, gr, prawa, lewa), 0, -0.1 * w, z, 0, 0, 180 })
		return { dol[1], dol[2], { "blok", 0.75 * w, 1.05 * w, gr, -0.375 * w, 0.42 * w, z, lewa }, { "blok", 0.75 * w, 1.05 * w, gr, 0.375 * w, 0.42 * w, z, prawa } }
	end
	local TARCZA = K.przedmiot("peknieta_tarcza", K.razem({ tarcza(1.22, 0.2, -0.06, "#7A4A2A", "#7A4A2A") }, { tarcza(1, 0.26, 0.02, "#C2BCD2", "#928CAA") },
		{ { { "blok", 0.17, 0.7, 0.34, 0.1, 0.72, 0.06, "#2C2436", 0, 0, 24 }, { "blok", 0.17, 0.72, 0.34, 0.02, 0.2, 0.06, "#2C2436", 0, 0, -34 }, { "blok", 0.15, 0.7, 0.34, 0.02, -0.34, 0.06, "#2C2436", 0, 0, 26 } } }))
	local ODPRYSK = K.przedmiot("odprysk_tarczy", { { "blok", 0.5, 0.42, 0.16, 0, 0, 0, "#AAA4BE", 0, 0, 20 } })
	Efekty.WYGLADY.stan_tarcza = stan(0.6, function(b, q: number)
		local rys = K.bryly(b, TARCZA)
		return function(m, wiek: number, puls: number, wej: number)
			local trz = puls * math.sin(wiek * 46)
			rys(m.e * CFrame.new(m.bok * (m.R + 0.42 * q), m.h * 0.52 + 0.1 * q * math.sin(wiek * 2.4), 0.3) * CFrame.Angles(0, 0, rad(-9) * m.bok + 0.05 * math.sin(wiek * 1.9) + 0.14 * trz), 0.74 * q * wej * (1 + 0.2 * puls))
		end
	end, { ODPRYSK })

	------------------------------------------------------------------ kamienna skóra
	local KAMIEN = K.przedmiot("kamien_skory", K.razem({ K.heks(0.54, 0.66, "#8A7F80"), 0, 0, 0, 90, 0, 0 }, { { { "blok", 0.62, 0.26, 0.6, -0.03, 0.4, 0, "#BCB0AC", 0, 30, 0 } } }))
	Efekty.WYGLADY.stan_kamienie = stan(0.45, function(b, q: number)
		local l = {}
		for i = 1, 5 do
			l[i] = K.bryly(b, KAMIEN)
		end
		return function(m, wiek: number, puls: number, wej: number)
			local R = (m.R + 0.75 * q) * (1 - 0.22 * puls)
			for i, rys in l do
				local a = wiek * 1.3 + i * 1.257
				rys(m.e * CFrame.new(math.cos(a) * R, m.h * 0.36 + 0.14 * q * math.sin(wiek * 2.6 + i * 2), math.sin(a) * R * 0.9) * CFrame.Angles(0, a, 0.22 * math.sin(i * 2)), (if i % 2 == 0 then 0.86 else 0.7) * q * wej)
			end
		end
	end, nil, true)

	------------------------------------------------------------------ bariera
	local KULA = K.przedmiot("banka", { { "kula", 2, 2, 2, 0, 0, 0, "#6FB4FF", prz = 0.78 } })
	local BLIK = K.przedmiot("blik_banki", K.razem({ K.luk({ R = 0.86, szer = 0.1, gr = 0.06, n = 4, od = 108, do_ = 166, barwy = { "#F2FBFF" }, neon = true }) }, { K.luk({ R = 0.86, szer = 0.07, gr = 0.06, n = 2, od = -58, do_ = -32, barwy = { "#CDEBFF" }, neon = true }) }))
	Efekty.WYGLADY.stan_kopula = stan(0.45, function(b)
		local kula, blik = K.bryly(b, KULA), K.bryly(b, BLIK)
		return function(m, wiek: number, puls: number, wej: number)
			local r = math.max(m.R, m.h * 0.5) + 0.55
			local c = m.e * CFrame.new(0, m.h * 0.5, 0)
			-- lekko się ugina jak bańka mydlana, przy ciosie mocniej
			local sy = 1 + (0.02 + 0.09 * puls) * math.sin(wiek * (5 + 14 * puls))
			kula(c, r * wej * (1 + 0.06 * puls), sy)
			blik(c * CFrame.new(0, 0, r * 0.5), r * wej * (1 + 0.06 * puls), sy)
		end
	end, nil, true)

	------------------------------------------------------------------ skupienie
	local kreski = {}
	for i = 1, 4 do
		local a = i * 90 + 45
		kreski[i] = { "blok", 0.5, 0.16, 0.16, math.cos(rad(a)) * 1, math.sin(rad(a)) * 1, 0, "#FFC928", 0, 0, a, neon = true }
	end
	local CELOWNIK = K.przedmiot("celownik", K.razem({ K.luk({ R = 1, szer = 0.12, gr = 0.12, n = 12, barwy = { "#FFC928" }, neon = true }) }, { kreski }))
	Efekty.WYGLADY.stan_celownik = stan(0.5, function(b, q: number, aktor)
		local rys = K.bryly(b, CELOWNIK)
		return function(m, wiek: number, puls: number, wej: number)
			local R = math.max(1.5 * q, math.min(aktor.wpis.szerokosc * 0.4, 2.8))
			rys(K.kuKamerze(m.glowa) * CFrame.new(0, 0.1 * q, -1.1 * q) * CFrame.Angles(0, 0, wiek * 0.7), R * wej * (1 + 0.05 * math.sin(wiek * 4) - 0.2 * puls))
		end
	end)

	Efekty.STANY = M.STANY -- na końcu: przy błędzie wyżej walka gra dawne wyglądy
end

return M
