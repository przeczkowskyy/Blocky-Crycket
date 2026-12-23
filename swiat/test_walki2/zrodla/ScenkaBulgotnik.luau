--[[
	ScenkaBulgotnik — dwie umiejętności Bulgotnika według arkuszy z assets/refs/vfx_umiejetnosci/ (D-326).

	Wielka bańka (bagno_bubble_shield.jpg): wkoło potwora wstają bąbelki, z obręczy na kiju wydmuchuje się mydlana błona i puchnie
	w wielką bańkę → bańka zamyka się wokół niego, na pochylonym torze krążą perły, u stóp zostaje kołnierz z pereł i krąg piany.
	Stan (bariera) = ta sama bańka: przy ciosie wgniata się od strony uderzenia i idą po niej fale, a na koniec pęka na sześć
	skorupek.

	Błędne ogniki (bagno_will_o_wisps.jpg): na kiju otwiera się latarnia, wylatują z niej trzy ogniki z oczami → lecą wężykiem
	do kota, za każdym krople ognia → tańczą wokół niego z długimi ogonami, z ziemi bije wieniec niebieskiego ognia → zostaje
	turkusowa kałuża ze świeczkami, a otruty kot nosi na głowie smutny, żółtozielony ognik, z którego kapie.

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla kota (k.s = 1).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	bulgotnik = {
		bariera = { styl = "na_siebie", aura = "bariera", scenka = "mydlana_banka", nazwa = "Wielka bańka", wyglady = { bariera = "banka_mydlana" } },
		chmura_zarodnikow = { styl = "chmura", kolor = "#8FA83A", wybuch = "zarodniki", wstrzas = 0.3, scenka = "taniec_ognikow", stop = 0.06, wlasnyLot = true, nazwa = "Błędne ogniki", wyglady = { trucizna = "smutny_ognik" } },
	},
}
local rad = math.rad

------------------------------------------------------------------ WIELKA BAŃKA
local function banka(K, Scenki, Efekty)
	local V = Vector3.new
	local ruch, po, r = K.ruch, K.po, K.r
	local gladko, wybicie, sprezyscie = K.gladko, K.wybicie, K.sprezyscie
	local MIETA, MIETA_J, MORSKI, MORSKI_C = "#86DEC6", "#CBF8E8", "#5FC6C2", "#3E98A2"
	local ROZ, LILA, LILA_J, BIEL = "#F7AEE2", "#B99BF2", "#E4D4FF", "#FFFFFF"
	local DREWNO, DREWNO_C = "#7A4B34", "#573324"
	local PIANA, PIANA_C = "#F7FCFF", "#CFE6EA"

	-- bańka o promieniu 1: przezroczysta kula, gruby jasny brzeg, kolorowe łaty i dwa białe błyski
	local banka1 = { { "kula", 2, 2, 2, 0, 0, 0, MIETA, prz = 0.76 } }
	table.insert(banka1, { "elipsa", 0.42, 0.24, 0.06, -0.36, 0.42, 0.82, BIEL, 0, 0, 40, prz = 0.05 })
	table.insert(banka1, { "elipsa", 0.15, 0.18, 0.06, -0.6, 0.12, 0.78, BIEL, prz = 0.05 })
	table.insert(banka1, { "elipsa", 0.3, 0.16, 0.06, 0.42, -0.54, 0.74, LILA_J, 0, 0, 40, prz = 0.15 })
	local brzeg = K.luk({ R = 0.95, szer = 0.1, gr = 0.12, n = 12, barwy = { MIETA_J, MIETA } })
	local laty = K.luk({ R = 0.73, szer = 0.3, gr = 0.03, n = 9, od = 4, do_ = 364, barwy = { ROZ, MIETA_J, MIETA, MIETA_J, MORSKI, LILA, MIETA, LILA, MORSKI } })
	for i, q in brzeg do
		q.prz = 0.22
		if laty[i] then
			laty[i].prz = 0.5 -- wieniec kolorowych łat tuż pod brzegiem, środek zostaje pusty
		end
	end
	local BANKA = K.przedmiot("banka", K.razem({ banka1 }, { brzeg, 0, 0, 0.26 }, { laty, 0, 0, 0.72 }))

	-- perła i bąbelek
	local PERLA = K.przedmiot("perla", { { "kula", 1, 1, 1, 0, 0, 0, MIETA }, { "elipsa", 0.8, 0.5, 0.8, 0.06, -0.24, 0.06, LILA }, { "elipsa", 0.3, 0.24, 0.16, -0.2, 0.24, 0.4, BIEL } })
	local BABEL = K.przedmiot("babel", { { "kula", 1, 1, 1, 0, 0, 0, MORSKI }, { "elipsa", 0.34, 0.26, 0.16, -0.2, 0.22, 0.4, BIEL } })
	local BABELEK = K.przedmiot("babelek", { { "kula", 1, 1, 1, 0, 0, 0, MIETA } })

	-- obręcz z gałązki, przez którą dmucha błonę
	local OBRECZ = K.przedmiot("obrecz", K.razem({ K.luk({ R = 1, szer = 0.24, gr = 0.26, n = 9, barwy = { DREWNO, DREWNO_C } }) }, { { { "blok", 0.26, 1.3, 0.26, 0, -1.7, 0, DREWNO_C, 0, 0, 6 } } }))

	-- skorupka pękniętej bańki: gruby łuk z poszarpanym brzegiem od środka; czubkiem na zewnątrz
	local SKORUPKA = K.przedmiot("skorupka", K.razem({ K.luk({ R = 1.5, szer = 0.34, gr = 0.7, n = 4, od = 48, do_ = 132, barwy = { MIETA_J, MIETA } }), 0, -1.5, 0 }, { K.zab(0.6, 0.62, 0.4, MORSKI, MORSKI_C), -0.5, -0.16, 0, 0, 0, 200 }, { K.zab(0.75, 0.7, 0.4, LILA, MORSKI), 0.22, -0.1, 0, 0, 0, 172 }))
	-- fale na bańce w miejscu ciosu
	local FALE = K.przedmiot("fale", K.razem({ K.luk({ R = 0.62, szer = 0.2, gr = 0.2, n = 8, barwy = { MORSKI_C, MORSKI } }) }, { K.luk({ R = 1.15, szer = 0.22, gr = 0.2, n = 8, barwy = { MIETA_J, MIETA } }) }, { { { "elipsa", 1, 1, 0.3, 0, 0, -0.1, MORSKI_C, prz = 0.25 } } }))

	-- krąg piany na ziemi (promień 3)
	local piana = {}
	for i = 0, 15 do
		local a = rad(i * 22.5)
		local g = ({ 0.96, 0.6, 0.8, 0.52 })[i % 4 + 1] * (if math.sin(a) > 0.3 then 0.8 else 1) -- z przodu mniejsze: kamera stoi blisko
		table.insert(piana, { "elipsa", g * 1.4, g * 0.8, g * 1.2, math.cos(a) * (3 + 0.14 * (i % 3)), g * 0.14, math.sin(a) * (3 + 0.14 * (i % 3)), if i % 4 == 1 then MIETA_J elseif i % 4 == 3 then PIANA_C else PIANA })
	end
	local KRAG_PIANY = K.przedmiot("krag_piany", piana)

	local function promien(A): number
		return math.max(K.promienPostaci(A), A.wpis.wysokosc * 0.5) + 0.7
	end
	local function srodek(A): Vector3
		return A:cfZiemi().Position + V(0, A.wpis.wysokosc * 0.5, 0)
	end

	Scenki.mydlana_banka = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local R, h = promien(A), A.wpis.wysokosc
			-- bąbelki wstają spiralą, u góry coraz większe
			ruch(fx, T + 0.1, function(b)
				local l = {}
				for i = 1, 10 do
					l[i] = { rys = K.bryly(b, if i % 3 == 0 then PERLA else BABEL), f = i / 10, kat = i * 1.35, w = 0.36 + 0.055 * i }
				end
				return function(wiek)
					local z = K.kuKamerze(A:cfZiemi().Position)
					for _, q in l do
						local u = math.clamp((wiek - q.f * 0.24) / (T * 0.8), 0, 1)
						local a = q.kat + u * 4.4
						q.rys(z * CFrame.new(math.cos(a) * R * 0.86, h * (0.05 + 1.16 * u * (0.35 + 0.65 * q.f)), math.sin(a) * R * -0.86), q.w * math.min(1, u * 6) * (1 - gladko((u - 0.84) / 0.16)))
					end
				end
			end)
			-- obręcz na kiju i błona, która puchnie w bańkę i obejmuje potwora
			po(fx, T * 0.12, function()
				local trwa = T * 0.88
				K.pokaz(fx, OBRECZ, { czas = trwa * 0.8, w = 0.86, rosnie = 0.1, znika = 0.14, ruch = function(wiek)
					return K.kuKamerze(K.punktA(A, "Pocisk", 0.9)) * CFrame.Angles(0, rad(42), rad(-12 + 8 * math.sin(wiek * 12)))
				end })
				K.pokaz(fx, BANKA, { czas = trwa, w = R, rosnie = 0, znika = 0, ruch = function(wiek, u)
					local x = gladko((u - 0.1) / 0.9)
					local p = K.punktA(A, "Pocisk", 0.9):Lerp(srodek(A), gladko((u - 0.3) / 0.62))
					return K.kuKamerze(p) * CFrame.Angles(0, 0, 0.5 * (1 - x)), 0.12 + 0.88 * x, 1 - 0.26 * math.sin(math.pi * x) + 0.05 * math.sin(wiek * 30)
				end })
			end)
		end,

		aura = function(fx, k)
			local A, z = k.A, k.ziemia
			local R = promien(A)
			K.blysk(fx, A, K.hex(MIETA_J), 0.12)
			-- bańka domyka się i drga; po chwili to samo miejsce zajmuje ozdoba stanu
			K.pokaz(fx, BANKA, { czas = 0.92, w = R, rosnie = 0, znika = 0, ruch = function(wiek)
				local d = math.exp(wiek * -5) * math.cos(wiek * 21)
				return K.kuKamerze(srodek(A)), 1 + 0.14 * d, 1 - 0.13 * d
			end })
			-- perły na pochylonym torze
			ruch(fx, 1.15, function(b)
				local l = {}
				for i = 1, 6 do
					l[i] = { rys = K.bryly(b, if i % 2 == 0 then BABEL else PERLA), kat = i / 6 * 6.283, w = ({ 1.05, 0.72, 0.9, 0.62, 0.98, 0.7 })[i] }
				end
				return function(wiek, u)
					local c = K.kuKamerze(srodek(A)) * CFrame.Angles(rad(16), 0, rad(24))
					for _, q in l do
						local a = q.kat + 5.2 * wybicie(u)
						local x = R * (0.8 + 0.42 * wybicie(wiek / 0.3))
						q.rys(K.kuKamerze((c * CFrame.new(math.cos(a) * x, 0, math.sin(a) * x)).Position), q.w * math.min(1, wiek / 0.08) * (1 - gladko((u - 0.76) / 0.24)))
					end
				end
			end)
			-- kołnierz z pereł u stóp i krąg piany
			K.krag(fx, z, { PERLA, BABEL }, { ile = 9, R = R * 0.98, czas = 1.35, w = 1.12, wys = 0.42, doWidza = true, kolejno = 0.14, rosnie = 0.16, znika = 0.24, losowo = 0.12, przed = 0.86, ruch = function(wiek, i)
				return 1, 0.1 * math.abs(math.sin(wiek * 7 + i))
			end })
			K.pokaz(fx, KRAG_PIANY, { czas = 1.5, w = R / 3 * 1.24, rosnie = 0.2, znika = 0.3, cf = K.kuKamerze(z) * CFrame.new(0, 0.05, 0) })
			K.rozrzut(fx, { BABELEK, BABEL }, { p = srodek(A), ile = 6, sila = 9, gora = 9, czas = 0.7, podloga = z.Y, w = 0.5 })
		end,
	}

	-- stan: bańka stoi tak długo, jak bariera; cios wgniata ją od swojej strony, koniec bariery = bańka pęka
	Efekty.WYGLADY.banka_mydlana = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.5)
		local R = promien(aktor)
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		local rys, perly = K.bryly(b, BANKA), {}
		for i = 1, 4 do
			perly[i] = { rys = K.bryly(b, BABELEK), kat = i / 4 * 6.283, w = ({ 0.62, 0.4, 0.52, 0.34 })[i] }
		end
		local cios, strona = 9, Vector3.zero
		function o:rysuj(cf, d)
			cios += d or 0
			local c = cf.Position + V(0, self.w.wysokosc * 0.5, 0)
			local ugina = math.exp(cios * -5) * math.cos(cios * 22)
			local puls = self.pulsy / 0.5
			rys(K.kuKamerze(c + strona * (R * 0.26 * ugina)), R, 1 + 0.03 * math.sin(self.wiek * 2.6) + 0.1 * puls * math.sin(puls * 13) + 0.26 * ugina)
			local tor = K.kuKamerze(c) * CFrame.Angles(rad(12), 0, rad(18))
			for i, q in perly do
				local a = q.kat + self.wiek * 1.1
				q.rys(tor * CFrame.new(math.cos(a) * R * 1.16, 0.12 * math.sin(self.wiek * 3 + i), math.sin(a) * R * 1.16), q.w)
			end
		end
		function o:trafiony(p: Vector3, kier: Vector3)
			cios, strona = 0, kier
			local c = aktor:cfZiemi().Position + V(0, self.w.wysokosc * 0.5, 0)
			local q = c - kier * (R * 0.8) + V(0, math.clamp(p.Y - c.Y, R * -0.4, R * 0.4), 0)
			-- krążki fal patrzą na bijącego i trochę na widza (skos jak na arkuszu)
			local cf = CFrame.lookAt(q, q + kier + K.kuKamerze(q).LookVector * 0.55)
			K.pokaz(fx, FALE, { czas = 0.5, w = R * 0.36, rosnie = 0, znika = 0.18, ruch = function(wiek)
				return cf * CFrame.new(0, 0, R * -0.12 * math.exp(wiek * -9)), 0.5 + 0.72 * wybicie(wiek / 0.4)
			end })
			K.rozrzut(fx, { BABELEK }, { p = q, ile = 3, sila = 7, gora = 8, czas = 0.6, podloga = aktor:cfZiemi().Position.Y, w = 0.42, kier = kier * -1 })
		end
		function o:koniec()
			local c = aktor:cfZiemi().Position + V(0, self.w.wysokosc * 0.5, 0)
			K.wachlarz(fx, SKORUPKA, { p = c, ile = 6, od = 30, do_ = 390, R0 = R * 0.9, R1 = R * 1.75, czas = 0.55, w = R * 0.5, blizej = 0.6, obrot = 40, losowo = 0.1 })
			K.rozrzut(fx, { BABELEK, BABEL }, { p = c, ile = 6, sila = 10, gora = 9, czas = 0.7, podloga = aktor:cfZiemi().Position.Y, w = 0.46 })
		end
		return o
	end
end

------------------------------------------------------------------ BŁĘDNE OGNIKI
local function ogniki(K, Scenki, Efekty)
	local V = Vector3.new
	local ruch, po, r = K.ruch, K.po, K.r
	local gladko, wybicie, sprezyscie = K.gladko, K.wybicie, K.sprezyscie
	local OGIEN_J, OGIEN, OGIEN_C, GRANAT = "#A2FFDC", "#3DE0B4", "#1C9F97", "#3B3A86"
	local RDZEN, OKO = "#FBF8B6", "#2A3050"
	local ZOLC_J, ZOLC, ZOLC_C, OKO_Z = "#EEF07A", "#D3DA45", "#9BA32C", "#4C4A24"
	local DREWNO_J, DREWNO, DREWNO_C = "#B0783F", "#8E5C2E", "#5F3B22"
	local TON, TON_J = "#1C6B73", "#2E8E94"

	------------------------------------------------------------------ przedmioty
	-- 2. ognik z twarzą: gruba łza z zawiniętym czubkiem, jasny rdzeń, dwoje oczu, granatowy spód
	local OGNIK = K.przedmiot("ognik", {
		{ "elipsa", 1.72, 1.8, 1.4, 0, 0, 0, OGIEN, neon = true }, { "elipsa", 1.66, 1.3, 1.36, 0.03, -0.36, -0.1, GRANAT },
		{ "elipsa", 1.05, 1.5, 0.9, 0.06, 0.8, -0.04, OGIEN, 0, 0, -8, neon = true }, { "elipsa", 0.62, 1.05, 0.56, 0.34, 1.5, -0.04, OGIEN_J, 0, 0, -30, neon = true }, { "elipsa", 0.4, 0.62, 0.38, 0.76, 1.68, -0.04, OGIEN_C, 0, 0, -108, neon = true },
		{ "elipsa", 1.14, 1.2, 0.5, 0, -0.06, 0.56, RDZEN, neon = true }, { "elipsa", 0.5, 0.95, 0.36, 0.02, 0.56, 0.52, RDZEN, neon = true },
		{ "elipsa", 0.24, 0.42, 0.14, -0.26, 0, 0.8, OKO }, { "elipsa", 0.24, 0.42, 0.14, 0.26, 0, 0.8, OKO },
	})
	-- 3. kropla ognia: czubek w górę
	local ISKRA = K.przedmiot("iskra", { { "elipsa", 0.8, 0.9, 0.7, 0, 0, 0, OGIEN, neon = true }, { "elipsa", 0.4, 0.9, 0.36, 0.05, 0.5, 0, OGIEN_C, 0, 0, -10, neon = true }, { "elipsa", 0.42, 0.5, 0.3, 0, -0.06, 0.28, RDZEN, neon = true } })
	local ISKIERKA = K.przedmiot("iskierka", { { "elipsa", 0.7, 1.05, 0.6, 0, 0, 0, OGIEN_C, neon = true } })
	local OGONEK = K.przedmiot("ogonek", { { "elipsa", 0.76, 1.6, 0.6, 0, 0, 0, OGIEN_C, neon = true } })

	-- 4. latarnia z otwartymi drzwiczkami na krzywym haku
	local LATARNIA = K.przedmiot("latarnia", K.razem({ {
		{ "blok", 1.7, 0.3, 1.3, 0, -0.86, 0, DREWNO }, { "blok", 1.5, 0.2, 1.2, 0, 0.74, 0, DREWNO_C },
		{ "blok", 0.24, 1.5, 0.24, -0.62, -0.05, 0.44, DREWNO_J }, { "blok", 0.24, 1.5, 0.24, 0.62, -0.05, 0.44, DREWNO }, { "blok", 1.3, 1.4, 0.16, 0, -0.05, -0.46, DREWNO_C },
		{ "elipsa", 0.78, 1.05, 0.6, 0, -0.1, 0, OGIEN_J, neon = true },
		{ "blok", 0.16, 1.2, 0.92, 1.06, -0.08, 0.72, DREWNO_J, 0, -52, 0 },
		{ "blok", 0.3, 1.5, 0.3, 1.34, 1.3, -0.1, DREWNO, 0, 0, 14 }, { "blok", 1.5, 0.3, 0.3, 0.62, 2.12, -0.1, DREWNO_J, 0, 0, 16 }, { "blok", 0.22, 0.5, 0.22, 0, 1.68, 0, DREWNO_C },
	} }, { K.zab(0.62, 1.8, 1.3, DREWNO_J, DREWNO), 0, 0.82, 0 }))

	-- 5. język ognia do wieńca: podstawa w y = 0, czubek zawija się do środka (−Z)
	local PLOMIEN = K.przedmiot("plomien", K.razem({ { { "elipsa", 1.44, 1.9, 0.9, 0, 0.6, 0, OGIEN, neon = true }, { "elipsa", 0.66, 1.1, 0.5, 0.04, 0.5, 0.32, RDZEN, neon = true } } }, { K.zab(2.1, 1.2, 0.6, OGIEN, OGIEN_C, true), 0.08, 1, -0.06, -14, 0, -9 }))

	-- 6. drobiazgi
	local BABEL = K.przedmiot("babel_trucizny", { { "kula", 0.72, 0.72, 0.72, 0, 0, 0, "#BFEA45", neon = true }, { "elipsa", 0.24, 0.2, 0.12, -0.14, 0.16, 0.3, "#F6FFC8", neon = true } })
	local PALKA = K.przedmiot("palka_wodna", { { "blok", 0.14, 1.5, 0.14, 0, -0.45, 0, "#6E7A2C" }, { "elipsa", 0.46, 0.95, 0.46, 0, 0.62, 0, "#8A4B26" }, { "blok", 0.1, 0.3, 0.1, 0, 1.2, 0, "#6E7A2C" } })
	local SZKLO = K.przedmiot("szklo", { { "klin", 0.16, 1.1, 0.8, 0, 0, 0, "#CFE9F2", 0, 90, 0 }, { "blok", 0.1, 0.62, 0.2, 0.1, -0.12, 0, "#F4FCFF", 0, 0, 24 } })

	-- 8. kałuża ze świeczkami
	local kaluza = { { "elipsa", 5.6, 0.2, 4.2, 0, 0, 0, TON }, { "elipsa", 2.6, 0.2, 2.2, 1.8, 0, 1.2, TON }, { "elipsa", 2.4, 0.2, 2, -1.9, 0, -1, TON }, { "elipsa", 3, 0.24, 1.6, -0.5, 0.02, 0.4, TON_J }, { "elipsa", 0.9, 0.18, 0.6, 3.3, 0, 1.5, TON } }
	for i, q in { { 16, 2.7 }, { 74, 2.1 }, { 122, 2.2 }, { 172, 2.7 }, { 222, 2.5 }, { 316, 2.6 } } do
		local a = rad(q[1])
		local x, z, w = math.cos(a) * q[2], math.sin(a) * q[2] * -0.86, if i % 2 == 0 then 1.12 else 0.94
		table.insert(kaluza, { "walec", 0.8 * w, 0.42, 0.42, x, 0.42 * w, z, "#8FE6DA", 0, 0, 90 })
		table.insert(kaluza, { "elipsa", 0.44, 0.86, 0.4, x, 1.15 * w, z, if i % 2 == 0 then OGIEN else OGIEN_J, neon = true })
	end
	local KALUZA = K.przedmiot("kaluza_swieczki", kaluza)

	-- 7. smutny ognik na głowę
	local SMUTNY = K.przedmiot("smutny_ognik", {
		{ "elipsa", 1.62, 1.5, 1.3, 0, 0, 0, ZOLC }, { "elipsa", 1.54, 0.96, 1.26, 0.04, -0.36, -0.03, ZOLC_C },
		{ "elipsa", 0.9, 1.25, 0.8, -0.14, 0.78, -0.04, ZOLC, 0, 0, 14 }, { "elipsa", 0.5, 0.9, 0.46, -0.24, 1.42, -0.04, ZOLC_J, 0, 0, -18 }, { "elipsa", 0.4, 0.5, 0.16, -0.36, 0.42, 0.52, ZOLC_J, 0, 0, 20 },
		{ "elipsa", 0.42, 0.28, 0.16, -0.3, -0.04, 0.62, OKO_Z, 0, 0, 28 }, { "elipsa", 0.42, 0.28, 0.16, 0.3, -0.04, 0.62, OKO_Z, 0, 0, -28 },
	})

	------------------------------------------------------------------ ruch
	-- latarnia wisi przed potworem, na wysokości piersi: na czubku kija chowała się pod paskiem życia
	local function lampa(k): Vector3
		local A = k.A
		return A:cfZiemi().Position + k.kier * (math.max(K.promienPostaci(A), A.wpis.wysokosc * 0.5) + 1.5) + V(0, A.wpis.wysokosc * 0.5, 0)
	end
	-- ognik w locie: czubek zostaje z tyłu, twarz do widza; v = kierunek ruchu w płaszczyźnie ekranu
	local function przechyl(p: Vector3, v: Vector3): CFrame
		local c = K.kuKamerze(p)
		local x, y = math.clamp(v:Dot(c.RightVector), -9, 9), v.Y
		return c * CFrame.Angles(0, 0, math.clamp(math.atan2(x, math.max(y, y * -1) + 0.9) * 1.1, -1.25, 1.25))
	end

	Scenki.taniec_ognikow = {
		-- z latarni na kiju wylatują trzy ogniki i krążą wokół niej, coraz większe
		start = function(fx, k)
			local T = math.max(0.25, k.czas)
			K.pokaz(fx, LATARNIA, { czas = T + 0.2, w = 1.3, rosnie = 0.13, znika = 0.12, ruch = function(wiek)
				return K.kuKamerze(lampa(k)) * CFrame.new(0, 2, 0) * CFrame.Angles(0, rad(-16), rad(11) * math.sin(wiek * 14)) * CFrame.new(0, -2, 0)
			end })
			ruch(fx, T, function(b)
				local l = { K.bryly(b, OGNIK), K.bryly(b, OGNIK), K.bryly(b, OGNIK) }
				return function(wiek, u)
					for i, rys in l do
						local x = gladko((u - 0.1 * i) / 0.55)
						local a = i * 2.094 + wiek * 7
						rys(K.kuKamerze(lampa(k)) * CFrame.new(math.cos(a) * 2.5 * x, (0.3 + math.sin(a) * 1.7) * x, 1.1) * CFrame.Angles(0, 0, math.cos(a) * 0.3), 0.74 * x)
					end
				end
			end)
		end,

		wypuszczenie = function(fx, k)
			local p0, T = lampa(k), math.max(0.1, k.czas)
			local v = k.punkt + V(0, if k.unik then 1.9 * k.s else 0, 0) - p0
			local bok = k.kier:Cross(Vector3.yAxis)
			local s = k.s
			-- unik: ogniki przelatują nad kotem i lecą dalej, aż znikną
			ruch(fx, if k.unik then T * 1.8 else T, function(b)
				local l = {}
				for i = 1, 3 do
					l[i] = { rys = K.bryly(b, OGNIK), o = (i - 1) * 0.15, w = ({ 1, 0.8, 0.9 })[i], s = {} }
					for j = 1, 3 do
						l[i].s[j] = K.bryly(b, if j == 1 then ISKRA else ISKIERKA)
					end
				end
				return function(wiek)
					local u = wiek / T
					for i, q in l do
						local function gdzie(x: number): Vector3
							x = math.max(x, 0)
							local a = i * 2.094 + x * 6.4
							local R = 1.9 * math.sin(math.pi * math.min(x, 1))
							return p0 + v * x + bok * (math.cos(a) * R * 0.6) + V(0, math.sin(a) * R * 0.9 + 1.1 * math.sin(math.pi * math.min(x, 1)), 0)
						end
						local x = math.max(u * 1.3 - q.o, 0) ^ 1.25
						if not k.unik then
							x = math.min(x, 1)
						end
						local p = gdzie(x)
						local g = s * q.w * (1 - gladko((u - 1.3) / 0.5))
						q.rys(przechyl(p, gdzie(x + 0.04) - p), g * (0.8 + 0.2 * u))
						for j, rys in q.s do
							local y = x - 0.085 * j - 0.03
							local e = gdzie(y)
							rys(przechyl(e, gdzie(y + 0.04) - e), if y > 0.02 then g * (0.95 - 0.2 * j) else 0)
						end
					end
				end
			end)
		end,

		trafienie = function(fx, k)
			local s, D, z = k.s, k.D, k.ziemia
			if k.unik then
				return -- ogniki lecą dalej (faza „wypuszczenie”)
			end
			local h = K.wzrostCelu(D)
			K.blysk(fx, D, K.hex(OGIEN), 0.08)
			-- taniec: trzy ogniki gonią się wokół kota, każdy ciągnie zwężający się ogon
			ruch(fx, 1, function(b)
				local l = {}
				for i = 1, 3 do
					l[i] = { rys = K.bryly(b, OGNIK), w = ({ 0.92, 0.72, 0.82 })[i], og = {} }
					for j = 1, 4 do
						l[i].og[j] = K.bryly(b, OGONEK)
					end
				end
				return function(wiek, u)
					local uklad = K.kuKamerze(D:cfZiemi().Position + V(0, h * 0.5, 0)) * CFrame.Angles(rad(20), 0, rad(-8))
					local R = (1.5 + 1.15 * wybicie(wiek / 0.3)) * s
					local g = s * math.min(1, wiek / 0.06 + 0.5) * (1 - gladko((u - 0.78) / 0.22))
					for i, q in l do
						local a = i * 2.094 - wiek * 7.2
						local function gdzie(x: number): Vector3
							return (uklad * CFrame.new(math.cos(x) * R, 0.35 * math.sin(x * 2 + i), math.sin(x) * -R)).Position
						end
						local p = gdzie(a)
						q.rys(przechyl(p, (gdzie(a - 0.1) - p) * 6), g * q.w * (1 + 0.1 * math.sin(a) * -1))
						for j, rys in q.og do
							local x = a + 0.2 + 0.25 * j
							local e, e2 = gdzie(x), gdzie(x - 0.1)
							local c = K.kuKamerze(e)
							local d = e2 - e
							rys(c * CFrame.Angles(0, 0, math.atan2(d.Y, math.clamp(d:Dot(c.RightVector), -9, 9)) - math.pi / 2), g * q.w * (1.1 - 0.21 * j))
						end
					end
				end
			end)
			-- wieniec ognia z ziemi: z przodu niski, z tyłu wysoki (przy krytyku po wspólnym wybuchu)
			po(fx, if k.krytyk then 0.52 else 0.03, function()
				K.krag(fx, z, PLOMIEN, { ile = if k.krytyk then 6 else 8, R = 2.1 * s, czas = 0.62, w = 1.12 * s, rosnie = 0.12, znika = 0.22, losowo = 0.18, kolejno = 0.05, przed = 0.52, od = 22, do_ = 382, doWidza = true, ruch = function(wiek, i)
					return 1 + 0.1 * wybicie(wiek / 0.5), 0, CFrame.Angles(0, 0, 0.14 * math.sin(wiek * 21 + i * 3)), 1 + 0.12 * math.sin(wiek * 26 + i * 2.4)
				end })
			end)
			po(fx, if k.krytyk then 1.12 else 0.65, function()
				K.pokaz(fx, KALUZA, { czas = if k.krytyk then 0.95 else 1.2, w = s, cf = K.kuKamerze(z) * CFrame.new(0, 0.1, 0), rosnie = 0.2, znika = 0.3 })
			end)
			po(fx, if k.krytyk then 0.42 else 0.05, function()
				K.rozrzut(fx, { ISKRA, BABEL, PALKA, BABEL, ISKRA, SZKLO, BABEL }, { p = k.punkt, ile = if k.krytyk then 4 else 7, sila = 9, gora = 13, czas = 1, podloga = z.Y, w = s })
			end)
		end,
	}

	------------------------------------------------------------------ stan: smutny ognik, kapie z niego trucizna
	-- wisi za głową kota, po stronie pleców: nad głową chował się pod paskiem życia, a z przodu zasłaniałby pyszczek
	Efekty.WYGLADY.smutny_ognik = K.stan(SMUTNY, {
		puls = 0.5, w = 0.84, gora = 0.3, tyl = 0.1, plecy = 1.42, kiwa = 0.09, szczyt = 1.75, prosto = true, odpryski = { BABEL }, ile = 4,
		ruch = function(wiek)
			return CFrame.new(0, 0.14 * math.sin(wiek * 2.2), 0.1)
		end,
		dodatki = function(b)
			local krople, bable = {}, {}
			for i, q in { { -0.52, 0.62 }, { 0.06, 0.8 }, { 0.56, 0.5 } } do
				krople[i] = { s = K.bryly(b, { { ks = "elipsa", wym = V(0.3, 1, 0.28), poz = V(0, -0.5, 0), kolor = K.hex(ZOLC_C), mat = Enum.Material.SmoothPlastic } }), k = K.bryly(b, { { ks = "elipsa", wym = V(0.4, 0.52, 0.36), poz = Vector3.zero, kolor = K.hex(ZOLC), mat = Enum.Material.SmoothPlastic } }), x = q[1], dl = q[2], f = i * 0.37 }
			end
			for i = 1, 2 do
				bable[i] = { rys = K.bryly(b, BABEL), x = if i == 1 then 1.12 else -1.12, f = i * 0.5 }
			end
			return function(baza, wiek, puls, _, g)
				for _, q in krople do
					local u = (wiek * (0.6 + 0.8 * puls) + q.f) % 1
					local dl = q.dl * (0.35 + 0.65 * math.min(1, u / 0.6))
					local c = baza * CFrame.new(q.x * g, -0.62 * g, 0.42 * g)
					q.s(c, g, dl)
					local spada = math.max(0, u - 0.62) / 0.38
					q.k(c * CFrame.new(0, (dl * -1 - 1.7 * spada * spada) * g, 0.03), g * (0.7 + 0.3 * math.min(1, u * 2)) * (1 - spada ^ 3))
				end
				for _, q in bable do
					local u = (wiek * 0.55 + q.f) % 1
					q.rys(baza * CFrame.new((q.x + 0.1 * math.sin(wiek * 5 + q.f * 9)) * g, (-0.3 + 1.5 * u) * g, 0), g * 0.6 * math.min(1, u * 5) * (1 - u ^ 4))
				end
			end
		end,
	})
end

function M.zarejestruj(Efekty, ScenkiWalki)
	banka(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
	ogniki(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
