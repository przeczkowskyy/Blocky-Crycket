--[[
	ScenkaSkarabeusz — umiejętności Skarabeusza Kulacza według arkuszy assets/refs/vfx_umiejetnosci/pustynia_rolling_boulder.jpg
	i pustynia_beetle_shell.jpg (D-326). Jedna umiejętność = jedna funkcja niżej.

	  miazdzacy_cios   Rolling Boulder  kula z klipu modelu rośnie w wielką złotą kulę, toczy się po wydeptanym torze i pęka
	                                    na płyty z turkusami; potem hełm spłaszczony jak naleśnik
	  kamienna_skora   Beetle Shell     za skarabeuszem rozkładają się pokrywy skrzydeł i zatrzaskują się; potem egipska kolia,
	                                    która odbija ciosy

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	skarabeusz_kulacz = {
		miazdzacy_cios = { styl = "wrecz", smuga = false, wstrzas = 0.8, kamera = "boczny", zamach = 2, scenka = "zlota_kula", stop = 0.09, nazwa = "Rolling Boulder", wyglady = { zdarcie_pancerza = "plaski_helm" } },
		kamienna_skora = { styl = "na_siebie", aura = "piaskowiec", scenka = "pokrywy_skrzydel", wstrzas = 0.3, nazwa = "Beetle Shell", wyglady = { kamienna_skora = "egipska_kolia" } },
	},
}
local rad = math.rad
local V = Vector3.new
local ZLOTO, ZLOTO_J = "#FA8822", "#FFA842"

------------------------------------------------------------------ ROLLING BOULDER
local function kula(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local ZBR, ZBR_J = "#CC7A38", "#E6924C"
	local KUL, KUL_J, KUL_C = "#94603A", "#BC743E", "#6E432E" -- ciemniejsza niż kot, żeby rudy nie ginął na jej tle
	local GLINA, GLINA_J, GLINA_C = "#A8603A", "#C47C4C", "#7C432E"
	local TURKUS, TURKUS_J = "#12B8A6", "#8CF5E4"

	-- wielka kula (promień 1): dwie grube złote obręcze i turkus z przodu; obręcz to krążek trochę szerszy od kuli
	local OS = rad(112)
	local function obrecz(prz: number, gr: number)
		local d = 2 * math.sqrt(1 - prz * prz) + 0.1
		return { "walec", gr, d, d, math.cos(OS) * prz, math.sin(OS) * prz, 0, ZLOTO, 0, 0, 112 }
	end
	local KULA = K.przedmiot("zlota_kula", { { "kula", 2, 2, 2, 0, 0, 0, KUL }, { "elipsa", 1.62, 1.5, 2.1, -0.1, 0.16, 0, KUL_J }, obrecz(0.4, 0.22), obrecz(-0.52, 0.2),
		{ "blok", 0.62, 0.62, 2.14, 0.06, -0.06, 0, TURKUS, 0, 0, 38 }, { "blok", 0.36, 0.36, 2.2, 0.04, -0.03, 0, TURKUS_J, 0, 0, 38 } })
	local KULKA = K.przedmiot("piaskowa_kulka", { { "kula", 2, 2, 2, 0, 0, 0, KUL_C }, { "elipsa", 1.5, 1.36, 2.08, -0.14, 0.2, 0, KUL } })

	-- wydeptany tor: odcinki rynny z rombem, które kula rozwija za sobą jak dywan; na końcu zostaje zwinięty wałek. +X = kierunek toczenia
	local DL_T = 1.5
	local ODCINEK = K.przedmiot("odcinek_toru", { { "blok", DL_T, 0.12, 2.3, 0, 0, 0, GLINA_J }, { "blok", DL_T + 0.02, 0.26, 0.3, 0, 0.06, 1.12, GLINA }, { "blok", DL_T + 0.02, 0.26, 0.3, 0, 0.06, -1.12, GLINA },
		{ "blok", 0.8, 0.16, 0.8, 0, 0, 0, GLINA_C, 0, 45, 0 }, { "blok", 0.44, 0.18, 0.44, 0, 0, 0, GLINA_J, 0, 45, 0 } })
	local WALEK = K.przedmiot("zwiniety_walek", { { "walec", 2.6, 1.16, 1.16, 0, 0.6, 0, GLINA, 0, 90, 0 }, { "walec", 2.7, 0.8, 0.8, 0.02, 0.58, 0, GLINA_J, 0, 90, 0 }, { "walec", 2.78, 0.46, 0.46, 0.04, 0.6, 0, GLINA_C, 0, 90, 0 } })
	local PLYTKA_S = K.przedmiot("wbita_plytka", { { "blok", 0.5, 0.86, 0.14, 0, 0.34, 0, ZLOTO, 0, 14, 16 } })

	-- uderzenie i drobiazgi
	local PLYTA = K.przedmiot("plyta_piaskowca", { { "blok", 1.3, 1.9, 0.5, 0, 0.8, 0, ZBR }, { "klin", 0.52, 0.5, 1.3, 0, 1.98, 0, ZBR_J, 0, 90, 0 }, { "blok", 0.34, 0.34, 0.62, 0.12, 0.96, 0, TURKUS, 0, 0, 45 } })
	local KLEJNOT = K.przedmiot("turkus", K.romb(0.92, 0.62, 0.36, TURKUS_J, TURKUS, 0.4))
	local GRUDA = K.przedmiot("gruda", { { "blok", 0.86, 0.66, 0.7, 0, 0, 0, GLINA, 14, 24, 18 }, { "blok", 0.58, 0.72, 0.62, 0.1, 0.08, 0, GLINA_J, -18, 50, -24 } })
	local PLYTKA = K.przedmiot("zlota_plytka", { { "blok", 0.62, 0.62, 0.18, 0, 0, 0, ZLOTO, 0, 0, 45 }, { "blok", 0.36, 0.36, 0.24, 0, 0, 0, ZLOTO_J, 0, 0, 45 } })
	local KAWALEK = K.przedmiot("kawalek_obreczy", K.razem({ K.luk({ R = 0.9, szer = 0.3, gr = 0.34, n = 4, od = 40, do_ = 190, barwy = { ZLOTO, ZLOTO_J } }), 0.1, -0.3, 0 }))
	local KAMYK = K.przedmiot("kamyk", { { "kula", 0.4, 0.4, 0.4, 0, 0, 0, ZBR_J } })

	Scenki.zlota_kula = {
		start = function(fx, k)
			local A, T, s = k.A, math.max(0.35, k.czas), math.max(k.s, 0.95)
			local kosc = A.model and A.model:FindFirstChild("Kula")
			local _, zn = K.ukladCiosu(A:cfZiemi().Position, k.kier)
			local Rk, RUSZA, KONIEC = 2.1 * s, T - 0.26, T + 0.44
			-- kula z klipu modelu: w chwili ciosu jest już za kotem; bez niej tor od potwora za cel
			local function miejsce(wiek: number): Vector3
				local z = A:cfZiemi().Position
				if kosc and kosc:IsA("BasePart") then
					local p = kosc.Position
					return V(p.X, z.Y, p.Z)
				end
				return z + (k.ziemia + k.kier * 3 - z) * gladko((wiek - RUSZA) / 0.26)
			end
			-- trzy kule: mała i średnia dotaczają się od tyłu i wchodzą w wielką, która rośnie skokami i przejeżdża po kocie
			ruch(fx, KONIEC, function(b)
				local wielka, mala, srednia = K.bryly(b, KULA), K.bryly(b, KULKA), K.bryly(b, KULKA)
				local pop, droga = nil, 0
				return function(wiek)
					local u = wiek / T
					local p = miejsce(wiek)
					if pop then
						droga += math.clamp((p - pop):Dot(k.kier), -3, 3)
					end
					pop = p
					local w = Rk * (0.8 * sprezyscie(u / 0.16) + 0.1 * sprezyscie((u - 0.3) / 0.12) + 0.1 * sprezyscie((u - 0.5) / 0.12)) * (1 - gladko((wiek - KONIEC + 0.14) / 0.14))
					wielka(K.kuKamerze(p) * CFrame.new(0, w, 0) * CFrame.Angles(0, 0, -zn * (droga / Rk + 1.4 * gladko(u * 1.4))), w)
					for i, q in { { srednia, 0.3, 0.42 }, { mala, 0.5, 0.26 } } do
						local x = math.clamp(u / q[2], 0, 1)
						local r = Rk * q[3]
						q[1](CFrame.new(p - k.kier * ((2.2 + 1.5 * i) * s * (1 - x) + 0.4)) * CFrame.new(0, r, 0), r * (if x >= 1 then 0 else sprezyscie(u / 0.1)))
					end
				end
			end)
			po(fx, RUSZA, function()
				-- spod kuli pryskają grudy, do tyłu i na boki
				po(fx, 0.06, function()
					K.rozrzut(fx, { GRUDA, KAMYK, GRUDA, KAMYK }, { p = miejsce(RUSZA) + V(0, 0.5, 0), ile = 6, sila = 7, gora = 9, czas = 0.6, podloga = A:cfZiemi().Position.Y, w = 0.8 * s, kier = k.kier * -1 })
				end)
				-- tor rozwija się odcinek po odcinku, od kuli przez kota aż za niego
				local a = miejsce(RUSZA) + k.kier * 0.6
				local kon = k.ziemia + k.kier * 3.4
				local cf = CFrame.lookAt(a, V(kon.X, a.Y, kon.Z)) * CFrame.Angles(0, math.pi / 2, 0)
				local ILE = 5
				local krok = (kon - a).Magnitude / ILE
				ruch(fx, 1.7, function(b)
					local l, plytki = {}, {}
					for i = 1, ILE do
						l[i] = K.bryly(b, ODCINEK)
					end
					for i = 1, 3 do
						plytki[i] = K.bryly(b, PLYTKA_S)
					end
					local walek = K.bryly(b, WALEK)
					return function(wiek)
						local g = 1 - gladko((wiek - 1.42) / 0.26)
						for i, rys in l do
							rys(cf * CFrame.new(krok * (i - 0.5), 0.05 + 0.002 * i, 0), krok / DL_T * sprezyscie((wiek - 0.05 * i) / 0.12) * g, 0.86)
						end
						for i, rys in plytki do
							rys(cf * CFrame.new(krok * (2 * i - 1.3), 0, (if i % 2 == 0 then 1.2 else -1.2) * s), s * sprezyscie((wiek - 0.12 - 0.08 * i) / 0.14) * g)
						end
						walek(cf * CFrame.new(krok * (ILE + 0.1), 0, 0), krok / DL_T * 0.86 * sprezyscie((wiek - 0.56) / 0.2) * g)
					end
				end)
			end)
			if k.unik then
				-- pudło: kula przetacza się obok i pęka za kotem
				po(fx, T + 0.02, function()
					local za = V(k.punkt.X, k.ziemia.Y, k.punkt.Z) + k.kier * 3.5
					K.krag(fx, za, PLYTA, { ile = 5, R = 1.9 * s, czas = 0.7, w = 0.72 * s, pochyl = 26, od = 20, do_ = 380, przed = 0.5 })
					K.rozrzut(fx, { KLEJNOT, GRUDA, KAMYK }, { p = za + V(0, 0.8, 0), ile = 6, sila = 9, gora = 11, czas = 0.8, podloga = za.Y, w = 0.85 * s })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 0.95), k.punkt, k.ziemia
			K.blysk(fx, k.D, K.hex(ZLOTO_J), 0.1)
			-- kula pęka: płyty piaskowca rozchylają się wokół kota, między nimi strzelają turkusy
			po(fx, if k.krytyk then 0.12 else 0.02, function()
				K.krag(fx, z, PLYTA, { ile = 7, R = 2.1 * s, czas = 0.85, w = 1.02 * s, pochyl = 26, od = 12, do_ = 372, kolejno = 0.08, rosnie = 0.13, znika = 0.24, przed = 0.42, losowo = 0.14 })
			end)
			K.wachlarz(fx, KLEJNOT, { p = z + V(0, 1.2 * s, 0), ile = if k.krytyk then 4 else 6, od = 25, do_ = 155, R0 = 1.2 * s, R1 = 4 * s, czas = 0.55, w = 0.95 * s, blizej = -0.6, obrot = 120 })
			po(fx, 0.08, function()
				K.rozrzut(fx, { GRUDA, PLYTKA, KAWALEK, KAMYK, GRUDA, PLYTKA, KAMYK }, { p = p, ile = if k.krytyk then 4 else 7, sila = 11, gora = 13, czas = 0.95, podloga = z.Y, w = 0.95 * s })
			end)
		end,
	}

	-- stan: zdarcie pancerza = stalowy hełm rozjechany na naleśnik, nad nim krążą trzy złote kulki
	local STAL, STAL_J, STAL_C = "#8494A8", "#B4C2D2", "#5A6680"
	local HELM = K.przedmiot("plaski_helm", { { "elipsa", 2.7, 0.3, 2.2, 0, 0.1, 0, STAL }, { "elipsa", 1.6, 0.86, 1.5, 0, 0.3, 0, STAL_J }, { "elipsa", 0.3, 1, 1.6, -0.06, 0.32, 0, STAL }, { "blok", 1.02, 0.3, 0.34, 0.12, 0.3, 0.64, STAL_C, 0, 0, 5 }, { "blok", 0.82, 0.12, 0.4, 0.14, 0.31, 0.68, "#20243A", 0, 0, 5 }, { "kula", 0.28, 0.28, 0.28, -0.72, 0.2, 0.44, STAL_C } })
	local ZLOTA_K = K.przedmiot("zlota_kulka", { { "kula", 0.42, 0.42, 0.42, 0, 0, 0, ZLOTO, neon = true } })
	Efekty.WYGLADY.plaski_helm = K.stan(HELM, {
		puls = 0.5, w = 0.92, gora = 0.86, tyl = 0.05, kiwa = 0.07, szczyt = 1.9, odpryski = { PLYTKA, KAMYK }, ile = 4,
		dodatki = function(b)
			local l = { K.bryly(b, ZLOTA_K), K.bryly(b, ZLOTA_K), K.bryly(b, ZLOTA_K) }
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local a = wiek * (3.2 + 3 * puls) + i * 2.094
					rys(baza * CFrame.new(math.cos(a) * 1.15 * g, (1.25 + 0.12 * math.sin(a * 2)) * g, math.sin(a) * 0.9 * g), g)
				end
			end
		end,
	})
end

------------------------------------------------------------------ BEETLE SHELL
local function pokrywy(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local TUR, TUR_J, TUR_C, POM = "#1FAF9A", "#7FEBD0", "#178578", "#FF5E00"

	-- pokrywa skrzydła (lewa): złoty brzeg to większa elipsa z tyłu; środek w zerze, wysokość ok. 4,4
	local lewa = { { "elipsa", 2.5, 4.6, 0.7, 0, 0, -0.16, ZLOTO }, { "elipsa", 2.1, 4.16, 0.96, 0, 0, 0, TUR_C }, { "elipsa", 1.86, 3.3, 1.04, -0.02, 0.36, 0, TUR }, { "elipsa", 1.16, 1.9, 1.16, -0.16, 0.9, 0, TUR_J } }
	local POKRYWA = K.przedmiot("pokrywa", lewa)
	local POKRYWA_P = K.przedmiot("pokrywa_prawa", K.lustro(lewa))
	-- wachlarz złotych piór pod lewą pokrywą
	local piora = {}
	for i = 1, 5 do
		local a = 176 + i * 15
		table.insert(piora, { K.romb(2.9 - 0.12 * i, 0.62, 0.22, ZLOTO_J, ZLOTO, 0.3), math.cos(rad(a)) * 2.3, math.sin(rad(a)) * 2.3, 0.05 * i, 0, 0, a - 90 })
	end
	local lewePiora = K.razem(table.unpack(piora))
	local PIORA, PIORA_P = K.przedmiot("zlote_piora", lewePiora), K.przedmiot("zlote_piora_prawe", K.lustro(lewePiora))
	-- przedplecze z klejnotem: siada na szczycie, gdy pokrywy się zamkną
	local KLEJNOT = K.przedmiot("pomaranczowy_klejnot", { { "elipsa", 1.9, 1.3, 0.8, 0, -0.1, -0.3, TUR_J }, { "kula", 1, 1, 1, 0, 0, 0, POM, neon = true }, { "elipsa", 0.5, 0.42, 1.08, -0.14, 0.18, 0, "#FFB36B", neon = true } })
	local KLAMRA = K.przedmiot("zlota_klamra", { { "blok", 0.8, 0.86, 0.5, -0.62, 0, 0, ZLOTO }, { "blok", 0.8, 0.86, 0.5, 0.62, 0, 0, ZLOTO }, { "blok", 1.3, 0.3, 0.62, 0, 0.18, 0, ZLOTO_J }, { "blok", 0.4, 0.62, 0.7, 0, -0.06, 0, ZLOTO_J } })
	local SZTABKA = K.przedmiot("zlota_sztabka", { { "blok", 0.26, 1.1, 0.24, 0, 0, 0, ZLOTO_J, neon = true } })

	-- drobiazgi: turkusowy odłamek ze złotym brzegiem, złoty koralik, skrzydełko
	local ODLAMEK = K.przedmiot("odlamek_pokrywy", { { "blok", 0.8, 0.9, 0.26, 0, 0, 0, TUR, 0, 0, 14 }, { "blok", 0.5, 0.52, 0.34, -0.06, 0.12, 0, TUR_J, 0, 0, -18 }, { "blok", 0.88, 0.16, 0.32, 0.1, -0.44, 0, ZLOTO, 0, 0, 14 } })
	local KORALIK = K.przedmiot("koralik", { { "kula", 0.44, 0.44, 0.44, 0, 0, 0, ZLOTO_J } })
	local SKRZYDELKO = K.przedmiot("skrzydelko", { { "elipsa", 1.2, 0.3, 0.18, 0.2, 0.24, 0, ZLOTO_J, 0, 0, 34 }, { "elipsa", 1.06, 0.28, 0.18, 0.24, 0.02, 0, ZLOTO, 0, 0, 14 }, { "elipsa", 0.84, 0.26, 0.18, 0.2, -0.16, 0, ZLOTO_J, 0, 0, -6 } })

	-- egipska kolia: złota obręcz, a wokół niej rząd koralików (walce turkus i złoto, co czwarty to pomarańczowa kula); leży, promień 1
	local kolia = { { K.luk({ R = 1, szer = 0.17, gr = 0.13, n = 10, barwy = { ZLOTO, ZLOTO_J } }), 0, 0, 0 } }
	for i = 1, 16 do
		local a = i * 22.5
		table.insert(kolia, { { if i % 4 == 0 then { "kula", 0.27, 0.27, 0.27, 0, 0, 0, POM, neon = true } else { "walec", 0.36, 0.2, 0.2, 0, 0, 0, if i % 2 == 0 then ZLOTO_J else TUR, 0, 0, 90 } }, math.cos(rad(a)) * 1.2, math.sin(rad(a)) * 1.2, 0, 0, 0, a })
	end
	local KOLIA = K.przedmiot("egipska_kolia", K.razem({ K.razem(table.unpack(kolia)), 0, 0, 0, -90 }))
	-- znak na ziemi: złoty pierścień z rozłożonymi skrzydłami po bokach
	local skrzydlo = { { "elipsa", 1.5, 0.14, 0.8, 1.5, 0, 0.16, TUR, 0, -10, 0 }, { "elipsa", 1.3, 0.16, 0.54, 1.56, 0, -0.3, TUR_J, 0, 16, 0 }, { "elipsa", 1.7, 0.1, 1.34, 1.52, -0.02, -0.06, ZLOTO } }
	local ZNAK = K.przedmiot("skrzydlaty_pierscien", K.razem({ K.luk({ R = 1, szer = 0.16, gr = 0.1, n = 14, barwy = { ZLOTO, ZLOTO_J } }), 0, 0, 0, -90 }, { skrzydlo }, { skrzydlo, 0, 0, 0, 0, 180 }))

	-- odbity cios: turkusowa pokrywa z boku i trzy złote łuki
	local ODBICIE = K.przedmiot("zlote_luki", K.razem({ K.luk({ R = 1, szer = 0.24, gr = 0.24, n = 3, od = -50, do_ = 50, barwy = { ZLOTO_J }, neon = true }), 0, 0, 0 }, { K.luk({ R = 1.6, szer = 0.24, gr = 0.24, n = 4, od = -46, do_ = 46, barwy = { ZLOTO }, neon = true }), 0, 0, 0 }, { K.luk({ R = 2.2, szer = 0.22, gr = 0.24, n = 4, od = -42, do_ = 42, barwy = { ZLOTO_J }, neon = true }), 0, 0, 0 }))

	Scenki.pokrywy_skrzydel = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local h = K.wzrostCelu(A)
			-- płytki zlatują się z lewej i z prawej dwoma łukami
			K.zlatuja(fx, { ODLAMEK, KORALIK, ODLAMEK, SKRZYDELKO }, function()
				return A:cfZiemi().Position + V(0, h * 0.7, 0)
			end, { ile = 12, R = K.promienPostaci(A) + 2.6, czas = T, w = 1.05 })
			K.pokaz(fx, ZNAK, { czas = T + 1, w = K.promienPostaci(A) * 0.78, rosnie = T * 0.7, znika = 0.3, ruch = function(wiek)
				return K.kuKamerze(A:cfZiemi().Position) * CFrame.new(0, 0.08, 0), 1
			end })
		end,
		aura = function(fx, k)
			local A, z = k.A, k.ziemia
			local h = K.wzrostCelu(A)
			local w = math.clamp(h * 0.18, 0.75, 1.5)
			local przed = K.promienPostaci(A) * 0.85 + 0.6
			local ZATRZASK, PEKA = 0.32, 0.66
			local sr = z + V(0, 2.12 * w, 0)
			K.blysk(fx, A, K.hex(TUR_J), 0.12)
			-- pokrywy wjeżdżają z obu stron, zatrzaskują się przed skarabeuszem w jedną tarczę, a potem rozchylają i nikną
			ruch(fx, PEKA + 0.2, function(b)
				local lp, pp, l, p, kl = K.bryly(b, PIORA), K.bryly(b, PIORA_P), K.bryly(b, POKRYWA), K.bryly(b, POKRYWA_P), K.bryly(b, KLEJNOT)
				return function(wiek)
					local x = gladko((wiek - ZATRZASK + 0.12) / 0.12) - 0.6 * gladko((wiek - PEKA) / 0.18)
					local g = w * sprezyscie(wiek / 0.16) * (1 - gladko((wiek - PEKA - 0.04) / 0.16))
					local huk = if wiek > ZATRZASK then math.exp((wiek - ZATRZASK) * -10) else 0
					local c = K.kuKamerze(sr) * CFrame.new(0, 0, przed)
					local bok, kat = 1.08 * w + (2.42 * w + 1.1) * (1 - x), rad(40 * (1 - x) + 11 * x)
					l(c * CFrame.new(-bok, 0, 0) * CFrame.Angles(0, 0, kat), g * (1 + 0.09 * huk))
					p(c * CFrame.new(bok, 0, 0) * CFrame.Angles(0, 0, -kat), g * (1 + 0.09 * huk))
					local m = g * (1 - gladko((wiek - ZATRZASK + 0.14) / 0.12))
					lp(c * CFrame.new(-bok + 0.3 * w, 0.2 * w, -0.5) * CFrame.Angles(0, 0, 0.12 * math.sin(wiek * 16)), m)
					pp(c * CFrame.new(bok - 0.3 * w, 0.2 * w, -0.5) * CFrame.Angles(0, 0, -0.12 * math.sin(wiek * 16)), m)
					kl(c * CFrame.new(0, 1.7 * w * math.max(x, 0), 0.4), g * (1 + 0.4 * huk), 1, function(i)
						return if i == 1 then x else 1 -- jasna oprawa dopiero przy zamknięciu: w rozłożonych skrzydłach wyglądała jak oko
					end)
				end
			end)
			-- klamra z hukiem i sześć sztabek
			po(fx, ZATRZASK, function()
				K.pokaz(fx, KLAMRA, { czas = PEKA - ZATRZASK + 0.06, w = 0.8 * w, rosnie = 0.07, znika = 0.1, ruch = function(wiek)
					return K.kuKamerze(sr) * CFrame.new(0, 0.1 * w, przed + 0.5 * w), 1 + 0.6 * math.exp(wiek * -14)
				end })
				K.wachlarz(fx, SZTABKA, { p = sr, katy = { 58, 90, 122, 238, 270, 302 }, R0 = 1 * w, R1 = 2.1 * w, czas = 0.34, w = 0.9 * w, blizej = przed + 0.5 * w, losowo = 0.04 })
			end)
			po(fx, PEKA, function()
				K.rozrzut(fx, { ODLAMEK, KORALIK, SKRZYDELKO, ODLAMEK, KORALIK, ODLAMEK }, { p = sr + K.przodKamery(sr) * przed, ile = 7, sila = 9, gora = 9, czas = 0.8, podloga = z.Y, w = 0.9 })
			end)
		end,
	}

	-- stan: egipska kolia wokół ciała; cios trafia w pokrywę i odbija się trzema łukami
	Efekty.WYGLADY.egipska_kolia = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.45)
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		local kolia = K.bryly(b, KOLIA)
		local R, h = K.promienPostaci(aktor), K.wzrostCelu(aktor)
		local cios = 9
		function o:rysuj(cf, d)
			cios += d or 0
			local puls = self.pulsy / 0.45
			local ugina = math.exp(cios * -7) * math.cos(cios * 26)
			kolia(K.kuKamerze(cf.Position + V(0, h * 0.36 + 0.07 * math.sin(self.wiek * 2.2), 0)) * CFrame.Angles(0.1 + 0.1 * ugina, 0, 0.05 * math.sin(self.wiek * 1.4) + 0.12 * ugina) * CFrame.Angles(0, self.wiek * 0.35, 0),
				(R * 0.86 + 0.3) * sprezyscie((self.wiek - 0.1) / 0.3) * (1 - 0.1 * puls))
		end
		function o:trafiony(p: Vector3, kier: Vector3)
			cios = 0
			local c = K.kuKamerze(p) * CFrame.new(0, 0, 1.2)
			local zn = if math.sign(kier:Dot(c.RightVector)) > 0 then -1 else 1 -- łuki wracają tam, skąd przyszedł cios
			K.pokaz(fx, if zn > 0 then POKRYWA else POKRYWA_P, { czas = 0.5, w = 0.62, rosnie = 0.06, znika = 0.16, ruch = function(wiek)
				return c * CFrame.new(-0.6 * zn - 0.3 * zn * math.exp(wiek * -12), 0.2, 0) * CFrame.Angles(0, zn * 0.7, zn * -0.2), 1
			end })
			K.pokaz(fx, ODBICIE, { czas = 0.46, w = 0.75, rosnie = 0.05, znika = 0.2, ruch = function(_, u)
				return c * CFrame.new((0.2 + 1.2 * wybicie(u)) * zn, 0.3, 0.3) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0), 0.75 + 0.4 * u
			end })
			K.rozrzut(fx, { ODLAMEK }, { p = p, ile = 2, sila = 8, gora = 10, czas = 0.7, podloga = aktor:cfZiemi().Position.Y, w = 0.7, kier = kier * -1 })
		end
		return o
	end
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	local K, Scenki = ScenkiWalki.narzedzia, ScenkiWalki.SCENKI
	kula(K, Scenki, Efekty3D)
	pokrywy(K, Scenki, Efekty3D)
end

return M
