--[[
	ScenkaStraznik — „Root Grip” Strażnika Gaju według arkusza assets/refs/vfx_umiejetnosci/las_root_grip.jpg (D-326).

	Przebieg: do kryształu w piersi zlatują się zwinięte korzonki i liście → pięści biją w ziemię i do kota biegną trzy
	coraz większe kopce z korzeniem → ziemia wokół kota pęka na sześć płyt z trawą → pięć korzeni z klipu Strażnika zaciska
	się jak dłoń (to one trafiają), nad ich czubkami staje wielki szmaragd → na ziemi rozchodzą się płaskie korzenie z mchem
	i różowymi kwiatkami → kot kończy z plecionym wiankiem na głowie (status STUN).

	Korzenie dłoni są w klipie (kości K1A…K5C, pierścień 2,4 studa, czubki ok. 5,3 nad ziemią), więc wymiary są stałe, bez k.s.
	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	straznik_lasu = {
		uscisk_korzeni = { styl = "w_klipie", punkt = "Korzenie", puszcza = 0.53, wstrzas = 0.45, kamera = "boczny", dojazd = 0.85, scenka = "korzenie_gaju", stop = 0.07, nazwa = "Uścisk korzeni", wyglady = { ogluszenie = "wianek" } },
	},
}
local rad = math.rad

local function zbuduj(K, Scenki, Efekty)
	local V = Vector3.new
	local ruch, po, r = K.ruch, K.po, K.r
	local gladko = K.gladko
	-- barwy z arkusza
	local KORZEN, KORZEN_JASNY, KORZEN_CIEMNY = "#A9562F", "#DD854A", "#74391F"
	local ZIEMIA, ZIEMIA_CIEMNA, ZIEMIA_JASNA = "#8B5C3A", "#64402A", "#A87548"
	local TRAWA, TRAWA_JASNA = "#8FA03A", "#AEBE4C"
	local SZMARAGD, SZMARAGD_JASNY, SZMARAGD_CIEMNY, ODBLASK = "#27C883", "#6FEFB4", "#138A5C", "#C9FFE4"
	local LIST, LIST_CIEMNY = "#6CBF45", "#3E8A33"
	local ROZ, ROZ_CIEMNY, SRODEK = "#FF8DAF", "#EC5F8C", "#FFE59A"

	------------------------------------------------------------------ przedmioty
	-- wielki szmaragd: sześcian w środku, ostrza u góry i u dołu, jasna ścianka z przodu
	local KRYSZTAL = K.przedmiot("krysztal", K.razem(
		{ { { "blok", 0.75, 0.95, 0.95, -0.37, 0.1, 0, SZMARAGD_JASNY }, { "blok", 0.75, 0.95, 0.95, 0.37, 0.1, 0, SZMARAGD } } },
		{ K.zab(0.85, 1.5, 0.95, SZMARAGD_JASNY, SZMARAGD), 0, 0.57, 0 },
		{ K.zab(1.15, 1.5, 0.95, SZMARAGD_CIEMNY, SZMARAGD), 0, -0.37, 0, 0, 0, 180 },
		{ { { "blok", 0.62, 1.1, 1.1, 0.02, 0.1, 0, ODBLASK, 0, 0, 14 } } }))

	-- zwinięty korzonek i listek zlatujące się do kryształu
	local ZAWIJAS = K.przedmiot("zawijas", K.luk({ R = 0.48, szer = 0.3, gr = 0.3, n = 4, od = 10, do_ = 230, barwy = { KORZEN_JASNY, KORZEN, KORZEN, KORZEN_CIEMNY } }))
	local LISC = K.przedmiot("lisc", K.razem({ K.zab(0.5, 0.42, 0.1, LIST, LIST_CIEMNY) }, { K.zab(0.28, 0.42, 0.1, LIST_CIEMNY, LIST), 0, 0, 0, 0, 0, 180 }))

	-- kopce ziemi: mały, środkowy z pętlą korzenia, duży z czubkiem wychylonym ku kotu (w lewo)
	local function kopiec(szer: number)
		return {
			{ "blok", szer * 0.5, szer * 0.5, szer * 0.72, 0, 0, 0, ZIEMIA },
			{ "klin", szer * 0.66, szer * 0.5, szer * 0.34, szer * -0.41, 0, 0, ZIEMIA_JASNA, 0, 90, 0 },
			{ "klin", szer * 0.66, szer * 0.5, szer * 0.34, szer * 0.41, 0, 0, ZIEMIA_CIEMNA, 0, -90, 0 },
			{ "blok", szer * 0.64, szer * 0.14, szer * 0.76, 0, szer * 0.26, 0, TRAWA, 0, 7, 0 },
			{ "blok", szer * 0.34, szer * 0.22, szer * 0.8, szer * -0.12, szer * 0.22, 0.02, TRAWA_JASNA, 0, -5, 0 },
		}
	end
	local KOPIEC_MALY = K.przedmiot("kopiec_maly", kopiec(1.7))
	local KOPIEC_PETLA = K.przedmiot("kopiec_petla", K.razem({ kopiec(2.3) }, { K.luk({ R = 0.72, szer = 0.42, gr = 0.42, n = 5, od = -20, do_ = 200, barwy = { KORZEN_CIEMNY, KORZEN, KORZEN_JASNY } }), 0, 0.85, 0.1 }))
	local KOPIEC_CZUBEK = K.przedmiot("kopiec_czubek", K.razem({ kopiec(2.9) }, { K.zab(2.3, 0.95, 0.7, KORZEN_JASNY, KORZEN), -0.45, 0.5, 0.2, 0, 0, 34 }))

	-- płyta pękającej ziemi: podstawa w y = 0, trawa na górnej krawędzi, korzonek z boku
	local PLYTA = K.przedmiot("plyta", { { "blok", 2.1, 1.55, 0.8, 0, 0.6, 0, ZIEMIA }, { "klin", 0.78, 0.8, 1.5, 0.3, -0.42, 0, ZIEMIA_CIEMNA, 0, 90, 180 }, { "blok", 2.2, 0.42, 0.95, 0, 1.45, 0, TRAWA }, { "blok", 0.8, 0.3, 0.98, -0.5, 1.2, 0.02, TRAWA_JASNA } })

	-- ślad na ziemi (płasko): cztery rozgałęzione korzenie, mech i różowe kwiatki
	local galaz = { { "blok", 2.3, 0.26, 0.5, 1.75, 0, 0, KORZEN, 0, 8, 0 }, { "blok", 1.7, 0.22, 0.34, 3.45, -0.01, 0.35, KORZEN_JASNY, 0, -22, 0 }, { "blok", 1.5, 0.2, 0.28, 3.15, -0.02, -0.75, KORZEN_CIEMNY, 0, 40, 0 } }
	local kwiatek = { { "blok", 0.8, 0.16, 0.36, 0, 0, 0, ROZ, 0, 20, 0 }, { "blok", 0.8, 0.16, 0.36, 0, 0.01, 0, ROZ_CIEMNY, 0, 110, 0 }, { "kula", 0.3, 0.3, 0.3, 0, 0.1, 0, SRODEK } }
	local slad = { { galaz, 0, 0, 0, 0, 38, 0 }, { galaz, 0, 0, 0, 0, 142, 0 }, { galaz, 0, 0, 0, 0, 215, 0, 0.92 }, { galaz, 0, 0, 0, 0, 325, 0, 0.92 } }
	for i, q in { { 8, 1.9, 1.5 }, { 172, 1.7, 1.7 }, { 268, 2, 1.4 }, { 90, 1.7, 1.3 } } do
		local a = rad(q[1])
		table.insert(slad, { { { "elipsa", q[3], 0.2, q[3] * 0.7, math.cos(a) * q[2], -0.03, math.sin(a) * q[2] * -1, if i % 2 == 0 then TRAWA_JASNA else TRAWA } } })
	end
	for i, q in { { 2, 3.2 }, { 78, 2.6 }, { 180, 3.2 }, { 240, 2.8 }, { 298, 2.8 } } do
		local a = rad(q[1])
		table.insert(slad, { kwiatek, math.cos(a) * q[2], 0.14, math.sin(a) * q[2] * -1, 0, i * 37, 0 })
	end
	local SLAD = K.przedmiot("slad", K.razem(table.unpack(slad)))

	-- drobiazgi
	local GRUDA = K.przedmiot("gruda", { { "blok", 0.7, 0.6, 0.66, 0, 0, 0, ZIEMIA, 0, 25, 14 }, { "blok", 0.5, 0.56, 0.6, 0.18, 0.1, 0.05, ZIEMIA_JASNA, 20, 0, -30 } })
	local KORZONEK = K.przedmiot("korzonek", { { "blok", 0.26, 0.9, 0.26, 0, -0.2, 0, KORZEN, 0, 0, 24 }, { "blok", 0.22, 0.62, 0.22, -0.3, 0.42, 0, KORZEN_JASNY, 0, 0, 52 }, { "blok", 0.2, 0.5, 0.2, 0.02, 0.45, 0, KORZEN_CIEMNY, 0, 0, -22 } })
	local ODLAMEK = K.przedmiot("odlamek", K.razem({ K.zab(0.5, 0.42, 0.24, SZMARAGD_JASNY, SZMARAGD) }, { K.zab(0.3, 0.42, 0.24, SZMARAGD_CIEMNY, SZMARAGD), 0, 0, 0, 0, 0, 180 }))

	-- wianek: dwa splecione korzenie dookoła uszu, z przodu kwiat i dwa liście
	local splot = {}
	for i = 0, 17 do
		local a, zn = rad(i * 20), if i % 2 == 0 then 1 else -1
		splot[i + 1] = { "blok", 0.42, 0.44, 0.98, math.cos(a) * 1.42, zn * 0.07, math.sin(a) * -1.42, ({ KORZEN, KORZEN_CIEMNY, "#5E2C18" })[i % 3 + 1], rot = CFrame.Angles(0, a, 0) * CFrame.Angles(rad(27 * zn), 0, 0) }
	end
	local kwiat = { { "kula", 0.4, 0.4, 0.4, 0, 0, 0.12, SRODEK } }
	for i = 0, 4 do
		local a = rad(90 + i * 72)
		table.insert(kwiat, { "elipsa", 0.72, 0.56, 0.2, math.cos(a) * 0.4, math.sin(a) * 0.4, 0, if i % 2 == 0 then ROZ else ROZ_CIEMNY, 0, 0, 90 + i * 72 })
	end
	local LISTEK = K.zab(0.72, 0.5, 0.12, LIST, LIST_CIEMNY)
	local WIANEK = K.przedmiot("wianek", K.razem({ splot, 0, 0, 0, 14 }, { kwiat, -0.5, -0.12, 1.62, 0, 0, 0, 0.86 }, { LISTEK, -0.12, -0.12, 1.46, 0, 0, -68 }, { LISTEK, -0.86, -0.12, 1.42, 0, 0, 62 }, { LISTEK, 1.12, 0.1, 1.2, 0, 40, -40, 0.9 }, { LISTEK, 0.2, 0.2, -1.5, 0, 0, 10, 0.9 }))
	local PLATEK = K.przedmiot("platek", { { "elipsa", 0.5, 0.36, 0.12, 0, 0, 0, ROZ } })

	------------------------------------------------------------------ scenka
	Scenki.korzenie_gaju = {
		start = function(fx, k)
			local A, z, T = k.A, k.ziemia, math.max(0.4, k.czas)
			-- pięści biją w ziemię w kl. 26–30 klipu, korzenie dłoni wychodzą w kl. 32, zaciskają się w kl. 50 (= k.czas)
			local BIJE, PEKA = T * 0.56, T * 0.63
			ruch(fx, BIJE, function(b)
				local l, krysztal = {}, K.bryly(b, KRYSZTAL)
				for i = 1, 8 do
					l[i] = { rys = K.bryly(b, if i % 2 == 0 then LISC else ZAWIJAS), a = i * 0.785 + r(-0.2, 0.2), R = r(3.4, 4.4), kr = r(3, 6) * (if i % 4 < 2 then 1 else -1), w = if i % 2 == 0 then 1.5 else 1.35 }
				end
				return function(wiek, u)
					local c = K.kuKamerze(K.punktA(A, "Piers", 0.58))
					local gasnie = 1 - gladko((u - 0.84) / 0.16)
					for i, o in l do
						local s = (u * 1.5 + i / 8) % 1
						local R, a = o.R * (1 - s ^ 1.6), o.a + s * 1.5
						o.rys(c * CFrame.new(math.cos(a) * R, math.sin(a) * R, 1.8) * CFrame.Angles(0, 0, a + wiek * o.kr), o.w * math.min(1, s * 6) * (1 - 0.6 * s) * math.min(1, u * 8) * gasnie)
					end
					krysztal(c * CFrame.new(0, 0, 1.2) * CFrame.Angles(0, math.sin(wiek * 5) * 0.4, 0), 1.1 * gladko(u / 0.4) * gasnie * (1 + 0.08 * math.sin(wiek * 22)))
				end
			end)
			-- korzeń biegnie pod ziemią: trzy coraz większe kopce od nóg Strażnika do kota, łukiem od strony widza
			-- (na wprost stoją jego pięści)
			local widz = K.przodKamery(z)
			local od, do_ = A:cfZiemi().Position + k.kier * 0.4 + widz * 5.2, z - k.kier * 4.2 + widz * 2.6
			for i, q in { { KOPIEC_MALY, 1 }, { KOPIEC_PETLA, 1.05 }, { KOPIEC_CZUBEK, 1.05 } } do
				po(fx, BIJE - 0.06 + (i - 1) * T * 0.055, function()
					local p = od:Lerp(do_, (i - 1) / 2)
					K.pokaz(fx, q[1], { czas = T * 0.44 + 0.34 - i * 0.05, w = q[2], cf = K.kuKamerze(p), rosnie = 0.13, znika = 0.22 })
					K.kurz(fx, p, k.kier, 3, 0.9, 6)
				end)
			end
			-- ziemia pęka: sześć płyt z trawą odchyla się na zewnątrz
			po(fx, PEKA, function()
				K.krag(fx, z, PLYTA, { ile = 6, R = 3.5, czas = T - PEKA + 0.8, w = 1, od = 30, do_ = 390, pochyl = 36, kolejno = 0.08, rosnie = 0.16, znika = 0.28, losowo = 0.1, przed = 0.55 })
				K.kurz(fx, z, k.kier, 7, 1.2, 9)
			end)
		end,

		trafienie = function(fx, k)
			local z = k.ziemia
			K.blysk(fx, k.D, K.hex(SZMARAGD_JASNY), 0.08)
			-- wielki szmaragd nad zaciśniętymi czubkami korzeni
			local p = z + V(0, 5.7, 0)
			K.pokaz(fx, KRYSZTAL, { czas = 0.66, w = 1.2, rosnie = 0.15, znika = 0.18, ruch = function(wiek)
				return K.kuKamerze(p) * CFrame.new(0, 0.16 * math.sin(wiek * 7), 0) * CFrame.Angles(0, 0.55 * math.sin(wiek * 3.4), 0), 1
			end })
			-- płaskie korzenie rozchodzą się od środka (przy krytyku dopiero po wspólnym wybuchu, żeby nie było za dużo naraz)
			po(fx, if k.krytyk then 0.32 else 0.06, function()
				K.pokaz(fx, SLAD, { czas = 1.65, w = 1.12, cf = K.kuKamerze(z) * CFrame.new(0, 0.14, 0), rosnie = 0.24, znika = 0.3 })
			end)
			K.rozrzut(fx, { GRUDA, KORZONEK, LISC, ODLAMEK }, { p = z + V(0, 1.4, 0), ile = if k.krytyk then 4 else 11, sila = 12, gora = 16, czas = 1.1, podloga = z.Y, w = 1.15 })
		end,
	}

	------------------------------------------------------------------ status: ogłuszony kot nosi wianek
	Efekty.WYGLADY.wianek = K.stan(WIANEK, { puls = 0.6, w = 0.95, gora = 1.3, tyl = 0.1, kiwa = 0.07, szczyt = 0.6, odpryski = { PLATEK, LISC }, ile = 5 })
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	zbuduj(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty3D)
end

return M
