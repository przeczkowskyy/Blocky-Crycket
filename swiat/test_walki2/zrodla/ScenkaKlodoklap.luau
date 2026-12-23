--[[
	ScenkaKlodoklap — „Log Chomp” Kłodokłapa według arkusza assets/refs/vfx_umiejetnosci/bagno_log_chomp.jpg (D-326).

	Przebieg: wokół kota wyrastają z ziemi wielkie zęby jak otwarta pułapka → kłoda skacze, za nią łuk ciemnej wody z korą i
	bąblami → nad kotem i pod nim rozwiera się ogromna paszcza z dwóch połówek pnia i zatrzaskuje się dokładnie w chwili
	trafienia (kot zostaje widoczny w środku, w przerwie między zębami) → dwa łuki drewna odskakują w górę i w dół, lecą zęby i
	drzazgi → na ziemi zostaje odcisk zębów z pęknięciami, a kot nosi nadgryzioną tarczę (stan: zdarty pancerz).

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla kota (k.s = 1).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	klodoklap = {
		miazdzacy_cios = { styl = "wrecz", smuga = false, fala = "#A0703E", wstrzas = 0.8, kamera = "boczny", zamach = 3.5, scenka = "paszcza_z_klody", stop = 0.1, nazwa = "Kłap kłodą", wyglady = { zdarcie_pancerza = "nadgryziona_tarcza" } },
	},
}
local rad = math.rad

local function zbuduj(K, Scenki, Efekty)
	local V = Vector3.new
	local ruch, po, r = K.ruch, K.po, K.r
	local gladko, wybicie, sprezyscie = K.gladko, K.wybicie, K.sprezyscie
	-- barwy z arkusza
	local KORA, KORA_J, KORA_C = "#55332C", "#73473A", "#3B2327"
	local MIOD, MIOD_J, MIOD_C = "#D9943F", "#F3C077", "#B06F2C"
	local KOSC, KOSC_J, KOSC_C = "#E9D9AC", "#F8EBC4", "#C4AE7E"
	local ZIEMIA, ZIEMIA_C, PEKNIECIE = "#7A5A3A", "#4A3230", "#2B1F33"
	local WODA, WODA_J, WODA_C, BABEL = "#2F6B63", "#4A9184", "#1F4A4A", "#A9DDB9"
	local STAL, STAL_J, STAL_C = "#7E8A96", "#AEB8C2", "#58626F"
	local MECH, MECH_C = "#4C8A3A", "#336429"

	------------------------------------------------------------------ przedmioty
	-- 1–2. połowa rozłupanego pnia (górna szczęka): zawias w (0, 0, 0), pysk ku +X, zęby w dół; przerwa w zębach tam, gdzie kot
	local szczeka = {
		{ "blok", 5.3, 0.5, 2.3, 2.6, 0.24, 0, MIOD },
		{ "blok", 5.2, 0.6, 2.6, 2.6, 0.78, 0, KORA }, { "blok", 5, 0.5, 1.7, 2.5, 1.18, 0, KORA_J }, { "blok", 3.2, 0.26, 0.8, 1.9, 1.48, -0.2, KORA_C },
		{ "blok", 0.2, 1.3, 2.2, 5.24, 0.66, 0, MIOD_J }, { "blok", 0.26, 0.86, 1.46, 5.26, 0.64, 0, MIOD_C }, { "blok", 0.32, 0.46, 0.8, 5.28, 0.62, 0, MIOD_J },
	}
	-- kły: przy zawiasie małe, na końcu wielkie; między trzecim a czwartym przerwa na kota
	local kly = {}
	for _, q in { { 0.95, 0.64, 1 }, { 1.8, 0.84, 1 }, { 4.3, 1.16, 1 }, { 5.02, 1, 1 }, { 1.4, 0.8, -1 }, { 4.7, 1.05, -1 } } do
		table.insert(kly, { K.zab(1.5, 0.86, 0.66, KOSC_C, if q[3] > 0 then KOSC_J else KOSC), q[1], 0.06, 0.86 * q[3], 0, 0, 180, q[2] })
	end
	local SZCZEKA = K.przedmiot("szczeka", K.razem({ szczeka }, table.unpack(kly)))

	-- 4. ząb wyrastający z ziemi: podstawa w y = 0, czubek lekko do środka (−Z)
	local KIEL = K.przedmiot("kiel", { { "elipsa", 1.4, 0.66, 1.1, 0, 0.04, 0, ZIEMIA }, { "elipsa", 0.92, 1.7, 0.8, 0, 0.62, 0.02, KOSC, -6, 0, 0 }, { "elipsa", 0.6, 1.4, 0.5, 0, 1.42, -0.2, KOSC_J, -22, 0, 0 } })

	-- 3. smuga wypadu: łuk ciemnej wody, gruby na lewym końcu, z płatami kory i bąblami (płaszczyzna ekranu)
	local smuga = {}
	for i = 1, 7 do
		local s = (i - 1) / 6
		local a = rad(168 - 150 * s)
		local w = 1.5 * (1 - s) ^ 0.7 + 0.24
		table.insert(smuga, { "elipsa", 1.9 - 0.5 * s, w, 0.9 * w + 0.2, math.cos(a) * 3, math.sin(a) * 2.1, 0, ({ WODA_C, WODA, WODA_J })[i % 3 + 1], 0, 0, math.deg(a) - 90 })
	end
	for _, q in { { 0.24, 1.15, 40 }, { 0.42, 1.05, 14 }, { 0.62, 0.95, -20 } } do
		local a = rad(168 - 150 * q[1])
		table.insert(smuga, { "blok", 1.05 * q[2], 0.5 * q[2], 0.34, math.cos(a) * 3.1, math.sin(a) * 2.25, 0.5, KORA_J, 0, 0, q[3] })
	end
	for _, q in { { -1.7, 2.4, 0.6 }, { 0.6, 0.9, 0.52 }, { -0.4, 0.2, 0.7 } } do
		table.insert(smuga, { "kula", q[3], q[3], q[3], q[1], q[2], 0.4, BABEL })
	end
	local SMUGA = K.przedmiot("smuga", smuga)

	-- 5. łuk drewna, który odskakuje przy zatrzaśnięciu
	local KLAPS = K.przedmiot("klaps", K.razem({ K.luk({ R = 2.9, szer = 0.62, gr = 0.62, n = 5, od = 44, do_ = 136, barwy = { MIOD_C, MIOD } }), 0, -2.9, 0 }, { K.luk({ R = 3.14, szer = 0.3, gr = 0.66, n = 5, od = 44, do_ = 136, barwy = { KORA_J, KORA } }), 0, -2.9, 0 }))

	-- 6. drobiazgi
	local ZAB = K.przedmiot("zab", K.razem({ { { "blok", 0.74, 0.62, 0.56, 0, 0.5, 0, KOSC } } }, { K.zab(1.05, 0.74, 0.56, KOSC_C, KOSC_J), 0, 0.2, 0, 0, 0, 180 }))
	local DRZAZGA = K.przedmiot("drzazga", { { "blok", 0.42, 0.9, 0.3, 0, -0.2, 0, MIOD }, { "klin", 0.3, 0.8, 0.42, 0, 0.62, 0, MIOD_J, 0, 90, 0 } })
	local PLAT = K.przedmiot("plat_kory", { { "blok", 1.2, 0.72, 0.28, 0, 0, 0, KORA }, { "blok", 1.05, 0.26, 0.36, 0.08, 0.12, 0, KORA_J, 0, 0, 5 } })
	local GRZYB = K.przedmiot("grzyb", { { "elipsa", 0.36, 0.72, 0.36, 0, -0.2, 0, "#F3E3C2" }, { "elipsa", 1.02, 0.66, 1.02, 0, 0.2, 0, "#E4502A" }, { "elipsa", 0.24, 0.2, 0.12, -0.16, 0.3, 0.44, "#FFF3DE" } })
	local KEPKA = K.przedmiot("kepka_mchu", { { "blok", 0.9, 0.56, 0.8, 0, 0, 0, MECH_C, 0, 20, 0 }, { "blok", 0.6, 0.6, 0.6, 0.12, 0.14, 0.06, MECH, 0, -15, 12 } })

	-- 8. odcisk zębów: dwa rzędy dołków naprzeciw siebie i pęknięcia
	local slad = {}
	for zn = -1, 1, 2 do
		for i = 0, 5 do
			local a = rad(28 + i * 24.8)
			local x, z = math.cos(a) * 3, zn * (math.sin(a) * 1.35 + 0.55)
			table.insert(slad, { "elipsa", 1.16, 0.16, 0.92, x, 0, z, ZIEMIA, 0, math.deg(a) - 90, 0 })
			table.insert(slad, { "elipsa", 0.74, 0.22, 0.58, x, 0.02, z, ZIEMIA_C, 0, math.deg(a) - 90, 0 })
		end
	end
	for _, q in { { 0.3, -2.3, 95, 1.7 }, { 2.7, -1.2, 35, 1.8 }, { 3.2, 0.4, 5, 1.4 }, { 1.4, 2.4, -60, 1.6 }, { -2.8, 1.3, 215, 1.8 }, { -3.3, -0.3, 172, 1.4 } } do
		table.insert(slad, { "klin", 0.12, 0.62, q[4], q[1], 0.05, q[2], PEKNIECIE, 0, q[3] + 90, 90 })
	end
	local SLAD = K.przedmiot("odcisk_zebow", slad)

	-- 7. nadgryziona tarcza: brak prawego górnego kęsa, w brzegu tkwią dwa zęby
	local TARCZA = K.przedmiot("nadgryziona_tarcza", K.razem({ K.luk({ R = 1.18, szer = 0.34, gr = 0.4, n = 8, od = 96, do_ = 378, barwy = { STAL_J, STAL } }) }, { {
		{ "blok", 1.06, 1.76, 0.26, -0.5, 0, 0, STAL }, { "blok", 1.86, 0.98, 0.26, 0.02, -0.46, 0.01, STAL_C }, { "blok", 0.86, 0.86, 0.28, -0.12, 0.1, 0.01, STAL, 0, 0, 45 },
		{ "elipsa", 0.62, 0.62, 0.5, -0.16, -0.06, 0.12, STAL_J },
		{ "blok", 0.09, 0.66, 0.3, -0.72, 0.42, 0.02, PEKNIECIE, 0, 0, 34 }, { "blok", 0.09, 0.62, 0.3, 0.3, -0.78, 0.02, PEKNIECIE, 0, 0, -28 },
	} }, { K.zab(0.86, 0.52, 0.4, KOSC_J, KOSC_C), 0.2, 0.98, 0.12, 0, 0, 158 }, { K.zab(0.86, 0.52, 0.4, KOSC_J, KOSC_C), 0.98, 0.42, 0.12, 0, 0, 128 }))

	------------------------------------------------------------------ ruch
	-- wielka paszcza: rozwiera się i zatrzaskuje w chwili k.czas; pusta = kot odskoczył, więc zamyka się do końca
	local function paszcza(fx, k, pusta: boolean)
		local s, wyprz = k.s * 1.28, math.min(0.46, k.czas)
		po(fx, k.czas - wyprz, function()
			local h = if pusta then 3.6 * s else K.wzrostCelu(k.D)
			local uklad, zn = K.ukladCiosu(k.ziemia + V(0, h * 0.46, 0), k.kier)
			-- zawias od strony potwora i trochę w głąb: po obróceniu paszczy ku widzowi kot stoi w jej środku
			local zawias = uklad * CFrame.new(-3.1 * s * zn, 0, -1.05 * s) * CFrame.Angles(0, rad(-19) * zn, 0) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0)
			ruch(fx, wyprz + 0.46, function(b)
				local gora, dol = K.bryly(b, SZCZEKA), K.bryly(b, SZCZEKA)
				return function(wiek)
					local t = wiek - wyprz
					local rozwarcie: number
					if t < -0.12 then
						rozwarcie = 14 + 48 * sprezyscie(wiek / (wyprz - 0.12) * 0.9)
					elseif t < 0 then
						local x = (t + 0.12) / 0.12
						rozwarcie = 62 - (if pusta then 78 else 36) * x * x
					else
						rozwarcie = (if pusta then -16 else 26) + 5 * math.exp(t * -14) * math.abs(math.sin(t * 40)) + 36 * gladko((t - 0.2) / 0.24)
					end
					local g = s * sprezyscie(wiek / 0.16) * (1 - gladko((t - 0.24) / 0.22))
					local skok = CFrame.new(-1.9 * (1 - gladko(wiek / (wyprz * 0.7))) * s, 0, 0)
					gora(zawias * skok * CFrame.Angles(0, 0, rad(rozwarcie)), g)
					dol(zawias * skok * CFrame.Angles(0, 0, rad(-19)) * CFrame.Angles(math.pi, 0, 0), g) -- dolna leży na ziemi
				end
			end)
		end)
	end

	Scenki.paszcza_z_klody = {
		start = function(fx, k)
			local s, z, T = k.s, k.ziemia, k.czas
			-- pułapka: zęby wyrastają kolejno wokół kota, a przy zatrzaśnięciu zaciskają się i znikają w paszczy
			ruch(fx, T, function(b)
				local l = {}
				for i, kat in { 24, 156, 54, 126, 204, 336, 236, 304 } do
					l[i] = { rys = K.bryly(b, KIEL), kat = rad(kat), o = 0.02 + 0.035 * i, w = r(0.92, 1.1) * (if kat > 220 and kat < 320 then 0.62 elseif kat > 180 then 0.8 else 1.12) }
				end
				local uklad = K.kuKamerze(z)
				return function(wiek)
					local zac = gladko((wiek - T + 0.1) / 0.1)
					for _, q in l do
						local R = (2.5 - 0.6 * zac) * s
						local wy = sprezyscie((wiek - q.o) / 0.16)
						local x = uklad * CFrame.new(math.cos(q.kat) * R, -1.6 * s * (1 - math.min(wy, 1)) - 0.5 * s * zac, math.sin(q.kat) * -R) * CFrame.Angles(0, q.kat + math.pi / 2, 0)
						q.rys(x * CFrame.Angles(rad(-6 - 16 * zac), 0, 0), if wiek < q.o then 0 else s * q.w)
					end
				end
			end)
			-- wypad: za kłodą zostaje łuk ciemnej wody z korą
			po(fx, math.max(0, T - k.doskok - 0.06), function()
				local A = k.A
				local _, zn = K.ukladCiosu(z, k.kier)
				local start = A:cfZiemi().Position
				K.pokaz(fx, SMUGA, { czas = 0.62, w = 1.15 * s, rosnie = 0, znika = 0, ruch = function(wiek)
					local c = K.kuKamerze(start:Lerp(A:cfZiemi().Position, 0.4)) * CFrame.new(-1.4 * zn, 0.1, K.promienPostaci(A) * 0.6)
					local glowa, ogon = wiek / 0.3 * 1.1, gladko((wiek - 0.26) / 0.34) * 1.2
					return c * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0), 1, nil, function(i)
						local x = if i <= 7 then (i - 1) / 6 elseif i <= 10 then 0.24 + 0.19 * (i - 8) else 0.3 * (i - 10)
						return math.clamp((glowa - x) * 5, 0, 1) * math.clamp(1 - (ogon - x) * 5, 0, 1)
					end
				end })
				K.kurz(fx, start, k.kier * -1, 5, 0.9, 8)
			end)
			paszcza(fx, k, k.unik)
			if k.unik then
				po(fx, T, function()
					K.wachlarz(fx, { DRZAZGA, PLAT }, { p = z + V(0, 1.6 * s, 0), ile = 7, R0 = 1.4 * s, R1 = 3.8 * s, czas = 0.5, w = 0.9 * s, obrot = 120 })
					K.kurz(fx, z, k.kier, 6, 1 * s, 9)
				end)
			end
		end,

		trafienie = function(fx, k)
			local s, z, D = k.s, k.ziemia, k.D
			local h = K.wzrostCelu(D)
			K.blysk(fx, D, K.hex(MIOD_J), 0.08)
			-- dwa łuki drewna odskakują od paszczy (przy krytyku dolny: górny chowałby się w jego błysku)
			local c = K.kuKamerze(z + V(0, h * 0.5, 0)) * CFrame.new(0, 0, 1.4)
			for zn = -1, if k.krytyk then -1 else 1, 2 do
				K.pokaz(fx, KLAPS, { czas = 0.4, w = s * 1.15, rosnie = 0.04, znika = 0.18, ruch = function(wiek)
					local x = wybicie(wiek / 0.34)
					local cf = if zn > 0 then CFrame.new(0, h * 0.5 + 0.3 + 0.9 * x, 0) else CFrame.new(0, h * -0.5 + 0.7, 0.6 + 1.6 * x) * CFrame.Angles(0, 0, math.pi)
					return c * cf, 0.86 + 0.3 * x
				end })
			end
			-- cztery wielkie zęby lecą na boki czubkiem w stronę kota, między nimi drzazgi
			K.wachlarz(fx, ZAB, { p = z + V(0, h * 0.5, 0), katy = { 20, -14, 160, 194 }, R0 = 1.8 * s, R1 = 4.3 * s, czas = 0.56, w = 1.25 * s, blizej = 1, obrot = 60, losowo = 0.08 })
			if not k.krytyk then
				K.wachlarz(fx, DRZAZGA, { p = z + V(0, h * 0.5, 0), katy = { 44, 66, 114, 136, -44, 224 }, R0 = 1.6 * s, R1 = 4 * s, czas = 0.46, w = 0.95 * s, blizej = 0.8, obrot = 30 })
			end
			po(fx, if k.krytyk then 0.3 else 0.08, function()
				K.rozrzut(fx, { ZAB, GRZYB, PLAT, DRZAZGA, KEPKA, ZAB, PLAT, DRZAZGA }, { p = z + V(0, h * 0.6, 0), ile = if k.krytyk then 6 else 8, sila = 9, gora = 14, czas = 1.1, podloga = z.Y, w = 0.95 * s })
			end)
			-- odcisk zębów
			po(fx, 0.44, function()
				K.pokaz(fx, SLAD, { czas = 1.35, w = s, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0), rosnie = 0.12, znika = 0.3 })
			end)
		end,
	}

	------------------------------------------------------------------ stan: nadgryziona tarcza wisi kotu przy plecach
	Efekty.WYGLADY.nadgryziona_tarcza = K.stan(TARCZA, {
		puls = 0.5, w = 0.9, plecy = 1.6, y = -0.75, z = 0.5, prosto = true, kiwa = 0.11, szczyt = 0.6, odpryski = { DRZAZGA, ZAB }, ile = 4,
	})
end

function M.zarejestruj(Efekty, ScenkiWalki)
	zbuduj(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
