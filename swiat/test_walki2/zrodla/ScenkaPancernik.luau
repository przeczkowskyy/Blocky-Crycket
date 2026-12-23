--[[
	ScenkaPancernik — Pradawna skorupa Pancernika Ruin według arkusza assets/refs/vfx_umiejetnosci/dzungla_ancient_shell.jpg (D-326).

	Z ziemi wstają spiralą klocki świątyni z turkusowym rytem, wokół krąży sześć łukowych płyt → pięć kamiennych obręczy wysuwa się
	od ogona do głowy i zamyka zwiniętego pancernika jak skorupa, z przodu zatrzaskują się dwie płyty zamka z turkusowym błyskiem,
	pod spodem kręci się kamienna posadzka ze spiralą → zostaje pas ośmiu małych tarcz. Gdy ktoś go uderzy, wyrasta wygięta płyta
	i trzy turkusowe łuki odbijają się tam, skąd przyszedł cios.

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	pancernik_ruin = {
		kamienna_skora = { styl = "na_siebie", aura = "ruiny", scenka = "skorupa_swiatyni", wstrzas = 0.3, nazwa = "Pradawna skorupa", wyglady = { kamienna_skora = "pas_tarcz" } },
	},
}
local rad = math.rad
local V = Vector3.new

local function skorupa(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local KAM, KAM_J, KAM_C = "#7B849B", "#9CA6BA", "#5D607F"
	local CYJ, CYJ_J = "#34E4F2", "#C4FCFF"
	local MECH, MECH_J, PNACZE = "#5E9E36", "#8CC74C", "#4C7A2E"

	-- klocek świątyni z rytem przez wierzch i przód
	local KLOCEK = K.przedmiot("klocek_z_rytem", { { "blok", 1.5, 0.95, 1.4, 0, 0, 0, KAM }, { "blok", 1.52, 0.24, 1.42, 0, 0.42, 0, KAM_J }, { "blok", 0.26, 0.18, 1.48, 0.05, 0.48, 0, CYJ, neon = true }, { "blok", 0.26, 1, 0.16, 0.05, 0, 0.67, CYJ, neon = true } })
	-- łukowa płyta: wypukła na zewnątrz (+Z), ryt przechodzi na wylot, więc widać go z obu stron
	local PLYTA = K.przedmiot("lukowa_plyta", K.razem({ K.razem({ K.luk({ R = 3.6, szer = 0.74, gr = 1.35, n = 2, od = 68, do_ = 112, barwy = { KAM, KAM_J } }), 0, -3.6, 0 }, { K.luk({ R = 3.6, szer = 0.86, gr = 0.28, n = 2, od = 71, do_ = 109, barwy = { CYJ }, neon = true }), 0, -3.6, 0 }), 0, 0, 0, 90 }))
	-- obręcz skorupy: pół pierścienia nad grzbietem, w środku szerokości turkusowy ryt, na krawędzi kępka mchu
	local R0 = 3.75
	local OBRECZ = K.przedmiot("obrecz_skorupy", K.razem({ K.luk({ R = R0, szer = 0.66, gr = 1.85, n = 5, od = 0, do_ = 180, barwy = { KAM_C, KAM, KAM_J, KAM, KAM_C } }) }, { K.luk({ R = R0 + 0.28, szer = 0.22, gr = 0.32, n = 5, od = 0, do_ = 180, barwy = { CYJ }, neon = true }) },
		{ { { "elipsa", 0.6, 1.9, 0.9, math.cos(rad(58)) * (R0 + 0.2), math.sin(rad(58)) * (R0 + 0.2), 0.85, MECH, 0, 0, 54 } } }))
	-- płyta zamka: ząb u góry; druga to ta sama obrócona do góry nogami
	local ZAMEK = K.przedmiot("plyta_zamka", { { "blok", 1.9, 2.9, 0.8, -1.2, 0, 0, KAM }, { "blok", 1.6, 2.6, 0.3, -1.24, 0, 0.36, KAM_J }, { "blok", 0.72, 0.9, 0.8, 0.02, 0.72, 0, KAM }, { "blok", 0.2, 2.7, 0.9, -0.28, 0, 0.02, CYJ, neon = true } })
	local ISKRA = K.przedmiot("blysk_zamka", K.razem({ K.heks(0.95, 0.4, CYJ, true) }, { K.heks(0.58, 0.6, CYJ_J, true) }))
	local OKRUCH = K.przedmiot("turkusowy_okruch", { { "blok", 0.42, 0.42, 0.42, 0, 0, 0, CYJ, 20, 0, 45, neon = true } })

	-- posadzka: krąg płyt i turkusowa spirala
	local posadzka = { { "walec", 0.34, 6.2, 6.2, 0, 0, 0, KAM_C, 0, 0, 90 } }
	for i = 1, 9 do
		local a = i * 40
		table.insert(posadzka, { "blok", 2.1, 0.46, 1.25, math.cos(rad(a)) * 3.35, 0, math.sin(rad(a)) * 3.35, if i % 3 == 0 then KAM_C elseif i % 3 == 1 then KAM else KAM_J, 0, 90 - a, 0 })
	end
	local tor, krok = K.spirala(12, 0.35, 2.55, 1.6, 0)
	for _, q in tor do
		table.insert(posadzka, { "blok", krok * 1.2, 0.5, 0.42, q[1], 0, q[2], CYJ, 0, -q[3], 0, neon = true })
	end
	local POSADZKA = K.przedmiot("posadzka_ze_spirala", posadzka)

	-- drobiazgi
	local ODLAMEK = K.przedmiot("odlamek_kamienia", { { "blok", 0.62, 0.5, 0.56, 0, 0, 0, KAM_J, 12, 25, 20 }, { "blok", 0.46, 0.46, 0.44, 0.12, 0.1, 0.05, KAM_C, 30, 0, -25 } })
	local LISTEK = K.przedmiot("listek_mchu", K.razem({ { { "elipsa", 0.66, 1.05, 0.12, 0, 0, -0.06, MECH } } }, { K.romb(1.15, 0.6, 0.18, MECH_J, MECH, 0.6) }))
	local PEDZIK = K.przedmiot("pedzik", K.sznur({ { -0.62, -0.3, 0.24 }, { -0.2, 0, 0.26 }, { 0.2, 0.06, 0.24 }, { 0.6, 0.4, 0.18 } }, 0.24, 0.18, 0, { PNACZE, MECH }, 2.4))
	local KRYSZTAL = K.przedmiot("turkusowy_krysztal", K.romb(1.35, 0.6, 0.4, CYJ_J, CYJ, 0.6, true))

	-- wgnieciona płyta i trzy łuki odbicia (lecą w +X)
	local TARCZA = K.przedmiot("wgnieciona_plyta", { { "blok", 1.5, 1.7, 0.5, 0, 0.78, -0.14, KAM_J, 16 }, { "blok", 1.5, 1.7, 0.5, 0, -0.78, -0.14, KAM, -16 }, { "elipsa", 0.86, 0.86, 0.3, 0.05, 0.05, 0.16, KAM_C }, { "blok", 0.13, 0.9, 0.2, 0.36, 0.62, 0.16, KAM_C, 16, 0, -30 }, { "blok", 0.13, 0.8, 0.2, -0.32, -0.56, 0.16, KAM_C, -16, 0, -28 } })
	local ODBICIE = K.przedmiot("trzy_luki", K.razem(
		{ K.luk({ R = 1.5, szer = 0.5, gr = 0.42, n = 3, od = 20, do_ = 115, barwy = { CYJ, CYJ_J, CYJ }, neon = true }), 0.1, -0.5, 0 },
		{ K.luk({ R = 1.6, szer = 0.46, gr = 0.42, n = 3, od = -8, do_ = 80, barwy = { CYJ_J, CYJ, CYJ_J }, neon = true }), 0, -1.7, 0.1 },
		{ K.luk({ R = 1.5, szer = 0.42, gr = 0.42, n = 2, od = -40, do_ = 24, barwy = { CYJ }, neon = true }), -0.1, -2.1, 0.2 }))

	-- mała tarcza pasa (co druga z turkusowym rombem)
	local function tarczka(rysa: boolean)
		local l = { { "blok", 1, 0.66, 0.32, 0, 0.22, 0, KAM_J } }
		for _, q in K.razem({ K.zab(0.66, 1, 0.32, KAM_C, KAM), 0, -0.1, 0, 0, 0, 180 }) do
			table.insert(l, q)
		end
		if rysa then
			table.insert(l, { "blok", 0.34, 0.34, 0.42, 0, 0.1, 0.02, CYJ, 0, 0, 45, neon = true })
		end
		return l
	end
	local TARCZKA, TARCZKA_R = K.przedmiot("tarczka", tarczka(false)), K.przedmiot("tarczka_z_rytem", tarczka(true))

	-- obręcze od ogona do głowy: miejsce na osi ciała, wielkość, pochylenie
	local OSIE = { { -2.95, 0.68, -22 }, { -1.6, 0.9, -11 }, { 0, 1, 0 }, { 1.6, 0.9, 11 }, { 2.95, 0.68, 22 } }

	Scenki.skorupa_swiatyni = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.35, k.czas)
			-- sześć klocków wstaje z ziemi po spirali, im wyżej, tym większe
			ruch(fx, T, function(b)
				local l = {}
				for i = 1, 6 do
					l[i] = K.bryly(b, KLOCEK)
				end
				return function(wiek)
					local c = K.kuKamerze(A:cfZiemi().Position)
					local zbiega = gladko((wiek - T * 0.7) / (T * 0.3))
					for i, rys in l do
						local t = math.clamp((wiek - 0.03 * (i - 1)) / (T * 0.55), 0, 1)
						local x = wybicie(t)
						local a = rad(150 + 56 * i) + 1.6 * x + wiek * 1.4
						local R = (4.7 - 0.3 * i) * (1 - 0.45 * zbiega)
						rys(c * CFrame.new(math.cos(a) * R, (0.2 + 0.72 * i) * x - 0.7 * (1 - x) + 0.5 * zbiega, math.sin(a) * R) * CFrame.Angles(0.16, wiek * 2.4 + i, 0.14 * math.sin(wiek * 9 + i)), (0.42 + 0.13 * i) * math.min(1, t * 6) * (1 - gladko((zbiega - 0.55) / 0.45)))
					end
				end
			end)
			-- sześć łukowych płyt krąży na pochylonym kręgu i zaciska się na skorupie
			local od = T * 0.3
			po(fx, od, function()
				ruch(fx, T - od + 0.06, function(b)
					local l = {}
					for i = 1, 6 do
						l[i] = K.bryly(b, PLYTA)
					end
					return function(wiek)
						local c = K.kuKamerze(A:cfZiemi().Position + V(0, 2.1, 0)) * CFrame.Angles(rad(17), 0, rad(-9))
						local zac = gladko((wiek - (T - od) + 0.12) / 0.18)
						for i, rys in l do
							local a = i / 6 * 6.283 + 0.4 + wiek * 3
							local R = 4.7 - 1.3 * zac
							rys(c * CFrame.new(math.cos(a) * R, 0, math.sin(a) * R) * CFrame.Angles(0, math.pi / 2 - a, 0), 0.94 * sprezyscie((wiek - 0.02 * i) / 0.15) * (1 - gladko((zac - 0.6) / 0.4)))
						end
					end
				end)
			end)
		end,
		aura = function(fx, k)
			local A, z = k.A, k.ziemia
			K.blysk(fx, A, K.hex(CYJ), 0.1)
			K.pokaz(fx, POSADZKA, { czas = 1.3, w = 1.12, rosnie = 0.15, znika = 0.28, ruch = function(wiek)
				return K.kuKamerze(z) * CFrame.new(0, 0.06 - 0.5 * math.exp(wiek * -14), 0) * CFrame.Angles(0, 1.1 * wybicie(wiek / 0.6), 0), 1
			end })
			-- obręcze: najpierw wszystkie przy ogonie, potem wysuwają się jedna spod drugiej aż do głowy
			local ZAMYKA, STOI = 0.2, 0.62
			ruch(fx, STOI + 0.2, function(b)
				local l = {}
				for i = 1, 5 do
					l[i] = K.bryly(b, OBRECZ)
				end
				return function(wiek)
					local p = z + V(0, 0.1, 0)
					local c = CFrame.lookAt(p, p + A:cfZiemi().LookVector)
					local x = gladko(wiek / ZAMYKA)
					local t = math.max(0, wiek - ZAMYKA)
					local otwiera = gladko((wiek - STOI) / 0.2)
					for i, rys in l do
						local q = OSIE[i]
						local klik = 1 + 0.12 * math.exp(t * -12) * math.cos(t * 34) * (if t > 0 then 1 else 0)
						rys(c * CFrame.new(0, 0, 3.2 - (q[1] + 3.2) * x) * CFrame.Angles(rad(q[3]) * x, if i % 2 == 0 then math.pi else 0, 0), q[2] * klik * math.min(1, wiek / 0.05) * (1 - otwiera))
					end
				end
			end)
			-- zamek z przodu: dwie płyty zderzają się w chwili, gdy skorupa się domyka
			po(fx, 0.05, function()
				local c = K.kuKamerze(z + V(0, 1.15, 0)) * CFrame.new(0, 0, 4.4)
				for i = 1, 2 do
					local bok = if i == 1 then -1 else 1
					K.pokaz(fx, ZAMEK, { czas = 0.66, w = 0.46, rosnie = 0.05, znika = 0.16, ruch = function(wiek)
						local u, t = math.min(1, wiek / 0.15), math.max(0, wiek - 0.15)
						local d = 2.6 * (1 - u * u) + 0.22 * math.exp(t * -10) * math.sin(math.min(t * 26, math.pi)) + 1.1 * gladko((wiek - 0.5) / 0.16)
						return c * CFrame.new(bok * d, 0, 0) * CFrame.Angles(0, 0, if i == 1 then 0 else math.pi), 1
					end })
				end
				po(fx, 0.14, function()
					K.pokaz(fx, ISKRA, { czas = 0.3, w = 0.72, rosnie = 0.04, znika = 0.2, ruch = function(wiek)
						return c * CFrame.new(0, 0, 0.5) * CFrame.Angles(0, 0, wiek * 3), 1
					end })
					K.wachlarz(fx, OKRUCH, { p = c.Position, ile = 8, R0 = 0.6, R1 = 2.7, czas = 0.4, w = 0.7, blizej = 0.5 })
				end)
			end)
			po(fx, 0.22, function()
				K.rozrzut(fx, { ODLAMEK, KRYSZTAL, LISTEK, ODLAMEK, PEDZIK, KRYSZTAL }, { p = z + V(0, 2.4, 0), ile = 6, sila = 12, gora = 14, czas = 0.85, podloga = z.Y, w = 1 })
			end)
		end,
	}

	-- stan: osiem małych tarcz krąży nisko wokół pancernika (po elipsie, bo jest długi)
	Efekty.WYGLADY.pas_tarcz = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.45)
		local l = {}
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		for i = 1, 8 do
			l[i] = { rys = K.bryly(b, if i % 2 == 0 then TARCZKA_R else TARCZKA), kat = i / 8 * 6.283 }
		end
		function o:rysuj(cf)
			local bok, dal = self.w.szerokosc * 0.5 + 0.75, self.w.glebokosc * 0.5 + 0.45
			local puls = self.pulsy / 0.45
			for i, q in l do
				local a = q.kat + self.wiek * 0.6
				local x, zz = math.cos(a) * bok, math.sin(a) * dal
				q.rys(cf * CFrame.new(x * (1 - 0.14 * puls), 1.2 + 0.12 * math.sin(self.wiek * 2.6 + i), zz * (1 - 0.14 * puls)) * CFrame.Angles(0, math.atan2(x / (bok * bok), zz / (dal * dal)), 0), 1.05 * sprezyscie((self.wiek - 0.03 * i) / 0.25))
			end
		end
		function o:trafiony(p: Vector3, kier: Vector3)
			local c = K.kuKamerze(p) * CFrame.new(0, 0, 1.3)
			local zn = if math.sign(kier:Dot(c.RightVector)) > 0 then -1 else 1 -- łuki wracają tam, skąd przyszedł cios
			K.pokaz(fx, TARCZA, { czas = 0.5, w = 1.05, rosnie = 0.06, znika = 0.16, ruch = function(wiek)
				return c * CFrame.new(-0.7 * zn - 0.35 * zn * math.exp(wiek * -12), 0, 0) * CFrame.Angles(0, zn * 0.85, 0), 1
			end })
			K.pokaz(fx, ODBICIE, { czas = 0.46, w = 0.9, rosnie = 0.05, znika = 0.2, ruch = function(_, u)
				return c * CFrame.new(1.3 * zn * wybicie(u) + 0.2 * zn, 1.1, 0.3) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0), 0.7 + 0.45 * u
			end })
			K.rozrzut(fx, { ODLAMEK }, { p = p, ile = 1, sila = 8, gora = 10, czas = 0.7, podloga = o.aktor:cfZiemi().Position.Y, kier = kier * -1 })
		end
		return o
	end
end

function M.zarejestruj(Efekty, ScenkiWalki)
	skorupa(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
