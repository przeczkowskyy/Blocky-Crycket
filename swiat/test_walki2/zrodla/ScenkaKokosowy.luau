--[[
	ScenkaKokosowy — Kokosy z góry Kokosowego Siłacza według arkusza assets/refs/vfx_umiejetnosci/dzungla_coconut_drop.jpg (D-326).

	Goryl podrzuca trzy kokosy, wokół nich kręcą się liście palmy → bije pięściami w dół (łuk z liści), a z nieba spada na kota
	wielki kokos z białym pęknięciem → pęka na dwie połówki, które kładą się po bokach, chlusta mleko i lecą kawałki łupiny →
	zostaje kałuża mleka z liśćmi, a kot stoi w połówce kokosa jak w hełmie, ze słomką i parasolką. Przy uniku kokos rozbija się
	za kotem.

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla kota (k.s = 1).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	kokosowy_silacz = {
		ciecie = { styl = "wrecz", smuga = false, wybuch = "kokos", wstrzas = 0.7, kamera = "boczny", zamach = 2.2, scenka = "wielki_kokos", stop = 0.09, nazwa = "Kokosy z góry" },
	},
}
local rad = math.rad
local V = Vector3.new

local function kokosy(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie = K.ruch, K.po, K.gladko, K.wybicie
	local BRAZ, BRAZ_J, BRAZ_C, BRAZ_D = "#7E4526", "#A8643A", "#54291A", "#3E1D16"
	local MLEKO, KREM, KREM_C = "#FFF6E4", "#F3DDBB", "#D9B98C"
	local LISC, LISC_J, LISC_C = "#3F9A33", "#74C843", "#256B2C"
	local ROZ, ROZ_J, CZERW = "#F0569A", "#FFA6CB", "#DE3141"

	-- liść palmy: wygięta łodyga z czterema parami listków; +X = od nasady do czubka
	local function palma(dl: number, w: number, n: number?)
		local l, n = {}, n or 5
		for i = 1, n do
			local u = (i - 0.5) / n
			local x, y = dl * u, w * (0.5 * math.sin(u * 2.4))
			local d = w * (1.15 - 0.75 * u)
			table.insert(l, { "elipsa", d, 0.26 * w, 0.16, x + d * 0.22, y + d * 0.26, 0, if i % 2 == 0 then LISC_J else LISC, 0, 0, 52 })
			table.insert(l, { "elipsa", d, 0.26 * w, 0.16, x + d * 0.22, y - d * 0.26, 0, if i % 2 == 0 then LISC else LISC_C, 0, 0, -52 })
		end
		table.insert(l, { "elipsa", dl * 1.1, 0.16 * w, 0.18, dl * 0.52, w * 0.26, 0, LISC_C, 0, 0, 14 })
		return l
	end
	-- pióropusz na czubku kokosa: pięć szerokich liści
	local pioropusz = {}
	for i, q in { { -98, 1.5 }, { -58, 1.9 }, { -20, 2.1 }, { 18, 2.2 }, { 54, 2.1 }, { 92, 1.8 }, { 128, 1.5 } } do
		table.insert(pioropusz, { K.szrama(q[2], 0.62, 0.3, if i % 2 == 0 then LISC else LISC_J), math.sin(rad(q[1])) * q[2] * 0.52, math.cos(rad(q[1])) * q[2] * 0.52, 0.1 * (i % 2), 0, 0, 90 - q[1] })
	end

	-- wielki kokos: ciemna kula, jaśniejsze płaty włókna, zygzak białego pęknięcia
	local peka = {}
	for _, q in { { -1.3, 1.42, -1.12, 0.74 }, { -1.12, 0.74, -0.42, 0.62 }, { -0.42, 0.62, -0.2, -0.04 }, { -0.2, -0.04, 0.62, -0.16 }, { 0.62, -0.16, 0.92, -0.86 }, { 0.62, -0.16, 1.5, 0.2 }, { 0.92, -0.86, 1.3, -1.2 } } do
		local dx, dy = q[3] - q[1], q[4] - q[2]
		local x, y = (q[3] + q[1]) / 2, (q[4] + q[2]) / 2
		table.insert(peka, { "blok", math.sqrt(dx * dx + dy * dy) + 0.2, 0.27, 0.34, x, y, math.sqrt(math.max(0.2, 4 - x * x - y * y)), MLEKO, 0, math.deg(math.atan2(x, math.sqrt(4.84 - x * x))), math.deg(math.atan2(dy, dx)), neon = true })
	end
	local KOKOS = K.przedmiot("wielki_kokos", K.razem({ { { "kula", 4, 4, 4, 0, 0, 0, BRAZ }, { "elipsa", 3.1, 2.4, 2.6, -0.36, 0.86, 0.36, BRAZ_J, 0, 0, 14 }, { "elipsa", 3, 2, 2.6, 0.42, -1, 0.34, BRAZ_C, 0, 0, 14 } } },
		{ peka, 0, 0, 0.06 }, { K.razem(table.unpack(pioropusz)), 0.35, 1.75, 0.2, 0, 0, -10 }))
	-- mały kokos z trzema dziurkami
	local KOKOSEK = K.przedmiot("kokosek", { { "kula", 1.5, 1.5, 1.5, 0, 0, 0, BRAZ }, { "elipsa", 1.1, 0.8, 0.8, -0.14, 0.32, 0.34, BRAZ_J }, { "kula", 0.24, 0.24, 0.14, -0.22, 0.34, 0.68, BRAZ_D }, { "kula", 0.24, 0.24, 0.14, 0.14, 0.42, 0.64, BRAZ_D }, { "kula", 0.22, 0.22, 0.14, 0, 0.1, 0.74, BRAZ_D } })

	-- połówka: łupina na zewnątrz, gruby biały miąższ, ciemne wnętrze; otwór patrzy w +X, zawias przy ziemi
	local POLOWKA = K.przedmiot("polowka_kokosa", { { "elipsa", 2.6, 4, 4, -0.9, 0, 0, BRAZ }, { "elipsa", 1.6, 2.6, 2.2, -1.5, 0.7, 0.7, BRAZ_J }, { "walec", 0.36, 3.94, 3.94, 0.26, 0, 0, BRAZ_C }, { "walec", 0.36, 3.6, 3.6, 0.34, 0, 0, MLEKO }, { "walec", 0.34, 2.3, 2.3, 0.4, 0, 0, KREM }, { "walec", 0.32, 1.5, 1.5, 0.44, 0, 0, KREM_C } })

	-- łuk z liści palmy: długie zielone ostrza z kremowym brzegiem od środka (kąty jak w K.zamachBronia)
	local ILE, luk = 11, {}
	for i = 1, ILE do
		local u = (i - 0.5) / ILE
		local kat = -150 + 182 * u
		local w = 0.35 + 0.65 * u
		luk[i] = { "blok", 0.8 * w, 1.75, 0.34, math.cos(rad(kat)) * 5.1, math.sin(rad(kat)) * 5.1, 0, MLEKO, 0, 0, kat }
		luk[ILE + i] = { "elipsa", 1.05 * w, 3.1, 0.4, math.cos(rad(kat)) * 5.85, math.sin(rad(kat)) * 5.85, 0, if i % 2 == 0 then LISC else LISC_J, 0, 0, kat - 18 }
	end
	local LUK = K.przedmiot("luk_z_lisci", luk)

	-- drobiazgi
	local SKORUPA = K.przedmiot("kawalek_lupiny", { { "elipsa", 1.1, 0.8, 0.5, 0, 0, -0.08, BRAZ }, { "elipsa", 0.86, 0.6, 0.34, 0.02, 0.02, 0.16, MLEKO } })
	local MLEKO_K = K.przedmiot("kropla_mleka", { { "kula", 0.6, 0.6, 0.6, 0, 0, 0, MLEKO }, { "elipsa", 0.3, 0.7, 0.3, 0, 0.36, 0, MLEKO } })
	local MLEKO_D = K.przedmiot("chlust_mleka", { { "kula", 1.04, 1.04, 0.9, 0.1, 0.62, 0, MLEKO }, { "kula", 0.66, 0.66, 0.6, -0.3, -0.12, 0, MLEKO }, { "kula", 0.5, 0.5, 0.44, 0.52, -0.3, 0, MLEKO }, { "kula", 0.36, 0.36, 0.36, 0.02, -0.78, 0, MLEKO } })
	local PALMA = K.przedmiot("lisc_palmy", palma(2.6, 1.15))
	local PALMA_M = K.przedmiot("listek_palmy", K.szrama(1.5, 0.5, 0.2, LISC_J))
	local slomka = {}
	for i = 1, 4 do
		slomka[i] = { "walec", 0.46, 0.27, 0.27, 0, 0.22 + 0.44 * (i - 1), 0, if i % 2 == 1 then CZERW else MLEKO, 0, 0, 90 }
	end
	table.insert(slomka, { "walec", 0.66, 0.27, 0.27, -0.24, 1.8, 0, CZERW, 0, 0, 0 })
	local SLOMKA = K.przedmiot("slomka", slomka)
	local parasol = { { "walec", 1.7, 0.1, 0.1, 0, 0.62, 0, KREM_C, 0, 0, 90 }, { "kula", 0.2, 0.2, 0.2, 0, 1.5, 0, CZERW } }
	for i = 1, 8 do
		-- dwa niskie ostrosłupy z czterech rogów, drugi obrócony o 45° i jaśniejszy: osiem klinów parasolki
		local a = i * 45
		local bok = 0.74
		table.insert(parasol, { "rog", bok, 0.62, bok, math.cos(rad(a + 135)) * bok * 0.707, 1.16, math.sin(rad(a + 135)) * bok * 0.707, if i % 2 == 0 then ROZ else ROZ_J, 0, -a, 0 })
	end
	local PARASOLKA = K.przedmiot("parasolka", parasol)

	-- hełm z połówki kokosa; podstawa (rant) w zerze
	local HELM = K.przedmiot("helm_z_kokosa", K.razem({ { { "elipsa", 2.3, 2.3, 2.2, 0, 0.1, 0, BRAZ }, { "elipsa", 1.5, 1.1, 1.1, -0.2, 0.62, 0.55, BRAZ_J }, { "walec", 0.3, 2.42, 2.42, 0, -0.02, 0, MLEKO, 0, 0, 90 }, { "walec", 0.24, 2.46, 2.46, 0, 0.12, 0, BRAZ_C, 0, 0, 90 }, { "elipsa", 0.44, 0.8, 0.3, 0.72, -0.34, 0.94, MLEKO } } },
		{ slomka, -0.62, 0.72, 0, 0, 0, 14, 0.9 }, { parasol, 0.56, 0.72, 0, 8, 0, -20, 0.95 }))

	-- kałuża mleka z falistym brzegiem, na niej dwa liście i kawałki łupiny
	local kaluza = { { "walec", 0.12, 4.6, 4.6, 0, 0, 0, MLEKO, 0, 0, 90 } }
	for i = 1, 9 do
		local a = i * 40 + 8
		local d = ({ 1.5, 1.15, 1.7, 1.2, 1.55, 1.1, 1.6, 1.25, 1.4 })[i]
		table.insert(kaluza, { "elipsa", d * 1.25, 0.12, d, math.cos(rad(a)) * 2.35, -0.004 * i, math.sin(rad(a)) * 2.35, MLEKO, 0, -a, 0 })
	end
	table.insert(kaluza, { "elipsa", 2.6, 0.13, 1.7, 0.3, 0.02, 0.4, KREM })
	local KALUZA = K.przedmiot("kaluza_mleka", K.razem({ kaluza }, { palma(2.5, 1.2, 3), -2.9, 0.16, 1.3, 90, 0, 28 }, { palma(2.5, 1.2, 3), 0.75, 0.2, 2.1, 90, 0, -24 }))

	Scenki.wielki_kokos = {
		start = function(fx, k)
			local A, D, T, s = k.A, k.D, math.max(0.5, k.czas), math.max(k.s, 0.95)
			local h = A.wpis.wysokosc
			-- trzy kokosy wylatują nad pięści jedne nad drugimi, dwa liście kręcą się wokół
			ruch(fx, T * 0.72, function(b)
				local l, lisc = {}, { K.bryly(b, PALMA_M), K.bryly(b, PALMA_M) }
				for i = 1, 3 do
					l[i] = K.bryly(b, KOKOSEK)
				end
				return function(wiek, u)
					local c = K.kuKamerze(A:cfZiemi().Position + k.kier * 2.6 + V(0, h * 0.42, 0)) * CFrame.new(0, 0, 1)
					local gasnie = 1 - gladko((u - 0.86) / 0.14)
					for i, rys in l do
						local t = math.clamp((wiek - 0.05 * (i - 1)) / (T * 0.6), 0, 1.2)
						local x = ({ -0.75, 0.7, -0.15 })[i]
						rys(c * CFrame.new(x + 0.25 * math.sin(wiek * 9 + i * 2), (1.2 + 1.35 * i) * wybicie(t) - 0.6, 0) * CFrame.Angles(wiek * 3 + i, wiek * 2, i), ({ 1.12, 0.8, 0.98 })[i] * math.min(1, t * 6) * gasnie)
					end
					for i, rys in lisc do
						local a = wiek * 8 + i * math.pi
						rys(c * CFrame.new(math.cos(a) * 2, 1.9 + math.sin(a) * 1.7, 0) * CFrame.Angles(0, 0, a + math.pi / 2), 1.1 * math.min(1, wiek * 8) * gasnie)
					end
				end
			end)
			K.zamachBronia(fx, k, LUK, ILE, 0.17, if k.krytyk then 0.05 else 0.2)
			-- wielki kokos spada na kota, a przy uniku za nim
			local z = D:cfZiemi().Position
			local cel = if k.unik then z + k.kier * 4.6 + V(0, 1.7, 0) else z + V(0, K.wzrostCelu(D) + 0.9 * s, 0)
			local _, zn = K.ukladCiosu(z, k.kier)
			K.spada(fx, KOKOS, { przed = T, cel = cel, wys = 7, lot = 0.3, stoi = 0.03, znika = 0.02, w = 0.92 * s, zgniot = 0.3, bokiem = -1.2 * zn, obrot = CFrame.Angles(0, 0, rad(-8 * zn)), wlot = CFrame.Angles(0, 0, rad(70 * zn)) })
			if k.unik then
				po(fx, T + 0.03, function()
					local p = V(cel.X, z.Y, cel.Z)
					local c = K.kuKamerze(p)
					for i = 1, 2 do
						local bok = if i == 1 then -1 else 1
						K.pokaz(fx, POLOWKA, { czas = 0.85, w = 0.72 * s, rosnie = 0, znika = 0.22, ruch = function(wiek)
							local x = wybicie(wiek / 0.3)
							return c * CFrame.new(bok * (0.4 + 1.5 * x), 1.35 * s, 0) * CFrame.Angles(0, if bok < 0 then rad(-28) else math.pi + rad(28), 0) * CFrame.Angles(0, 0, rad(12 + 34 * x)), 1
						end })
					end
					K.wachlarz(fx, MLEKO_D, { p = p + V(0, 1.2, 0), ile = 7, R0 = 0.8, R1 = 3, czas = 0.4, w = 0.8 * s, blizej = 0.6 })
					K.rozrzut(fx, { SKORUPA, MLEKO_K }, { p = p + V(0, 1, 0), ile = 6, sila = 9, gora = 12, czas = 0.8, podloga = z.Y, w = 0.9 * s })
				end)
			end
			po(fx, math.max(0, T - k.doskok), function()
				K.kurz(fx, A:cfZiemi().Position, k.kier * -1, 7, 1.1, 10)
			end)
		end,
		trafienie = function(fx, k)
			local D, s, p, z = k.D, math.max(k.s, 0.95), k.punkt, k.ziemia
			local h = K.wzrostCelu(D)
			K.blysk(fx, D, K.hex(MLEKO), 0.07)
			-- połówki otwierają się nad głową i kładą po obu stronach kota
			local c = K.kuKamerze(z)
			for i = 1, 2 do
				local bok = if i == 1 then -1 else 1
				K.pokaz(fx, POLOWKA, { czas = 1.05, w = 0.82 * s, rosnie = 0, znika = 0.24, ruch = function(wiek)
					local x, spada = wybicie(wiek / 0.34), math.min(1, wiek / 0.3)
					local y = (h + 0.9 * s) * (1 - spada * spada) + 1.5 * s * spada * spada
					local podskok = 0.35 * math.exp(math.max(0, wiek - 0.3) * -7) * math.abs(math.sin(math.max(0, wiek - 0.3) * 15))
					return c * CFrame.new(bok * (0.5 + 2.35 * x) * s, y + podskok, -0.3) * CFrame.Angles(0, if bok < 0 then rad(-34) else math.pi + rad(34), 0) * CFrame.Angles(0, 0, rad(6 + 26 * x)), 1
				end })
			end
			-- mleko i łupiny w wieńcu, środek pusty
			po(fx, if k.krytyk then 0.1 else 0, function()
				K.wachlarz(fx, { MLEKO_D, SKORUPA }, { p = V(p.X, z.Y + h * 0.62, p.Z), ile = if k.krytyk then 6 else 10, R0 = 1.4 * s, R1 = 4.1 * s, czas = 0.5, w = s, blizej = 1.2, od = 10, do_ = 370, losowo = 0.14 })
			end)
			K.kurz(fx, z, k.kier, 5, 1, 11)
			po(fx, if k.krytyk then 0.46 else 0.14, function()
				K.rozrzut(fx, { SKORUPA, MLEKO_K, PALMA_M, SLOMKA, SKORUPA, PARASOLKA, MLEKO_K }, { p = V(p.X, z.Y + h * 0.7, p.Z), ile = if k.krytyk then 5 else 7, sila = 10, gora = 13, czas = 1, podloga = z.Y, w = 0.95 * s })
			end)
			-- kałuża mleka
			po(fx, if k.krytyk then 0.56 else 0.34, function()
				K.pokaz(fx, KALUZA, { czas = 1.25, w = 0.86 * s, rosnie = 0.2, znika = 0.3, cf = K.kuKamerze(z) * CFrame.new(0, 0.07, 0) })
			end)
			-- kot zostaje w hełmie z połówki kokosa
			local kosc = D.model and D.model:FindFirstChild("Head")
			po(fx, 0.12, function()
				K.pokaz(fx, HELM, { czas = 1.35, w = 0.94 * s, rosnie = 0.14, znika = 0.2, ruch = function(wiek)
					local gora = if kosc and kosc:IsA("BasePart") then kosc.CFrame.Position + kosc.CFrame.UpVector * 0.55 else D:cfZiemi().Position + V(0, h * 0.86, 0)
					local spada = math.min(1, wiek / 0.16)
					local t = math.max(0, wiek - 0.16)
					return K.kuKamerze(gora) * CFrame.new(0, 1.6 * (1 - spada * spada), 0) * CFrame.Angles(0, 0, rad(7) + 0.22 * math.exp(t * -5) * math.sin(t * 22)), 1, 1 - 0.2 * math.exp(t * -10) * math.cos(t * 26) * spada
				end })
			end)
		end,
	}
end

function M.zarejestruj(Efekty, ScenkiWalki)
	kokosy(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
