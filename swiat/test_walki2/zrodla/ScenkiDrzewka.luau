--[[
	ScenkiDrzewka — duże efekty 12 nowych umiejętności ze ścieżek klas (Karol 22.12.2026, D-325): sześciu czwartych
	umiejętności ścieżek i sześciu super-umiejętności (raz na walkę, gdy wróg ma najwyżej połowę życia).

	Zbudowane na bibliotece efektów Pawła (ScenkiWalki.narzedzia: pula brył, kłęby, pierścienie, ślady…) i według tych
	samych zasad (.claude/skills/animacje-i-efekty/references/walka.md): jedna umiejętność = JEDEN kształt, który
	zapamięta gracz, fazy „start” → „wypuszczenie” (tylko pociski) → „trafienie”, wszystko w czasie sceny.

	  dzikie_pazury      Wild Claws       wielka czerwona łapa drapie cel dwa razy
	  cios_tarcza        Shield Bash      złoto-niebieska tarcza wpada na cel
	  krok_cienia        Shadow Step      kot znika w fioletowym dymie i tnie zza pleców
	  sidla              Snare Trap       żelazny potrzask zatrzaskuje się na nogach
	  klatwa             Dark Curse       fioletowa czaszka z zielonym płomieniem siada na celu
	  lancuch_blyskawic  Chain Lightning  piorun z kostura przeskakuje po kulach wokół celu
	  ostrze_niebios     SKY BLADE        ogromny miecz spada z nieba i wbija się w ziemię
	  mlot_swiatla       SUN HAMMER       ogromny młot, a przy uderzeniu wschodzi słońce
	  taniec_cieni       SHADOW DANCE     cztery koty-cienie przebiegają przez cel
	  ulewa_strzal       ARROW STORM      deszcz zielonych strzał, które zostają w ziemi
	  czarna_dziura      BLACK HOLE       czarna kula z wirem nad celem, potem zapada się w niego
	  spadajaca_gwiazda  FALLING STAR     gwiazda z nieba z długim ogonem, korona lodu

	k = kontekst fazy jak w ScenkiWalki (A, D, kier, od, punkt, ziemia, s, krytyk, unik, czas, doskok).
	Użycie: require(ScenkiDrzewka).zarejestruj(Efekty3D, ScenkiWalki) — po ScenkiWalki.zarejestruj.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
local rad = math.rad
local V = Vector3.new
local PI2 = 2 * math.pi

local function zbuduj(N, Scenki, Efekty)
	local wez, oddaj, po, kleby = N.wez, N.oddaj, N.po, N.kleby
	local odlamki, pierscien, naZiemi, doKamery, slad = N.odlamki, N.pierscien, N.naZiemi, N.doKamery, N.slad
	local zbieranie, smugiPedu, kurz, pekniecia, blysk = N.zbieranie, N.smugiPedu, N.kurz, N.pekniecia, N.blysk
	local plama, slupy, snop, promienie, promienPostaci = N.plama, N.slupy, N.snop, N.promienie, N.promienPostaci
	local bryzg, obloki, pazury, iskry, rdzen, przodKamery = N.bryzg, N.obloki, N.pazury, N.iskry, N.rdzen, N.przodKamery
	local paleta, r = N.paleta, N.r
	local gladko, wybicie, sprezyscie = N.gladko, N.wybicie, N.sprezyscie
	-- promień samego ciała: szerokość aktora liczy też broń, a potrzask i pnącza mają objąć nogi, nie maczugę
	local function promienCiala(A): number
		return math.min(A.wpis.szerokosc, A.wpis.glebokosc, A.wpis.wysokosc * 0.6) * 0.5 + 0.4
	end
	local NEON, GLADKI = Enum.Material.Neon, Enum.Material.SmoothPlastic

	-- barwy: Neon w świetle gry wybiela, więc odcienie są ciemniejsze niż na ikonach
	local CZERWIEN = paleta({ "#FFB49A", "#F0442E", "#B0142E" })
	local ZLOTO = paleta({ "#FFE27A", "#F2A50C", "#C9720A" })
	local SWIATLO = paleta({ "#FFF6D8", "#FFC83A", "#F08A12" })
	local BLEKIT = paleta({ "#BFE4FF", "#3F8FE0", "#234F9E" })
	local CIEN = paleta({ "#C79BFF", "#7A35C8", "#3E1A78", "#1E0F3E" })
	local DYM = paleta({ "#9A5BE0", "#5E2AA6", "#35155F" })
	local ZELAZO = paleta({ "#E4DFD6", "#8E867C" })
	local PNACZE = paleta({ "#8FDC3A", "#4FA32A", "#2F6F24" })
	local JAD = paleta({ "#D8FF7A", "#7FDB22", "#3C9E2E" })
	local PIORUN = paleta({ "#FFF3A6", "#FFC21A", "#2C9BE0" })
	local KOSMOS = paleta({ "#FF9AE8", "#C03BE0", "#6A1FB0", "#12061F" })
	local GWIAZDA = paleta({ "#FFE27A", "#F2A50C", "#8FD6FF", "#2C86E0" })
	local SKALA = paleta({ "#A98C66", "#8A6E4E", "#C4A97F" })

	--[[ Rekwizyt: rysunek z brył { kształt, wymiar, położenie, obrót (CFrame) albo false, kolor, materiał } prowadzony
		funkcją ruch(wiek) → CFrame, skala; nil = koniec. Skala poniżej 0,03 chowa cały rysunek. ]]
	local function rekwizyt(fx, bryly, ruch)
		local cz = {}
		for i, b in bryly do
			cz[i] = wez(fx, b[1], b[5], b[6] or GLADKI)
		end
		local wiek = 0
		return fx:dodaj({
			krok = function(_, d)
				wiek += d
				local cf, w = ruch(wiek)
				if not cf then
					return false
				end
				for i, b in bryly do
					local p = cz[i]
					if w < 0.03 then
						p.Transparency = 1
					else
						p.Size = V(math.max(b[2].X * w, 0.05), math.max(b[2].Y * w, 0.05), math.max(b[2].Z * w, 0.05))
						local c = cf * CFrame.new(b[3] * w)
						p.CFrame = if b[4] then c * b[4] else c
						p.Transparency = 0
					end
				end
				return true
			end,
			zniszcz = function()
				for i, b in bryly do
					oddaj(fx, b[1], cz[i])
				end
			end,
		})
	end

	-- miejsce dużego rysunku nad celem (przesunięcie od ziemi): u małych nad głową, u dużych na wysokości piersi i przed
	-- ciałem, od strony kamery — wyżej zasłaniałyby go paski życia i znak VS
	local function nadCelem(D, nad: number, grubosc: number): Vector3
		local h = D.wpis.wysokosc
		local y = h + nad
		if y <= 5.7 then
			return V(0, y, 0)
		end
		return V(0, math.max(h * 0.6, 5.7), 0) + przodKamery(D:cfZiemi().Position) * (promienCiala(D) + grubosc)
	end

	-- układ stojący w punkcie, przodem (−Z) do kamery, ale pionowy: duże rysunki nie kładą się przy kamerze z góry
	local function pionowo(p: Vector3): CFrame
		return CFrame.lookAt(p, p + przodKamery(p))
	end
	local function piersCelu(D): Vector3
		return D:cfZiemi().Position + V(0, D.wpis.wysokosc * 0.5, 0)
	end
	local function lapa(A): Vector3
		local b = A:punkt("Bron")
		return if b then b.Position else piersCelu(A)
	end
	local function wylot(A): Vector3
		local g = A:punkt("Pocisk")
		return if g then g.Position else piersCelu(A) + V(0, 1, 0)
	end

	-- kłęby dymu na boki i ku kamerze (cel zostaje widoczny)
	local function dym(fx, p: Vector3, ile: number, sila: number, rozmiar: number, zycie: number, kolory)
		local przod = przodKamery(p)
		local bok = przod:Cross(Vector3.yAxis)
		local l = {}
		for i = 1, ile do
			local kat = i / ile * PI2 + r(-0.2, 0.2)
			local v = (bok * math.cos(kat) + Vector3.yAxis * (math.sin(kat) * 0.7 + 0.15) + przod * r(-0.2, 0.3)) * sila * r(0.7, 1.15)
			l[i] = { poz = p + v * 0.05, v = v, r = rozmiar * r(0.7, 1.2), zycie = zycie * r(0.75, 1.1), opoz = r(0, 0.05), paleta = kolory }
		end
		kleby(fx, l, 5, 2)
	end

	-- piorun: łamana z odcinków od → do_ (punkt albo funkcja), dwie warstwy; co 0,045 s łamie się od nowa
	local function piorun(fx, od, do_, czas: number, szer: number, opoz: number)
		local ILE = 6
		local seg = {}
		for i = 1, ILE do
			seg[i] = { a = wez(fx, "blok", PIORUN[3], NEON), b = wez(fx, "blok", PIORUN[1], NEON) }
		end
		local wiek, nast, pkt = -opoz, 0, {}
		return fx:dodaj({
			krok = function(_, d)
				wiek += d
				if wiek < 0 then
					return true
				end
				if wiek >= czas then
					return false
				end
				nast -= d
				local p0 = if type(od) == "function" then od() else od
				local p1 = if type(do_) == "function" then do_() else do_
				if nast <= 0 then
					nast = 0.045
					local l = (p1 - p0).Magnitude * 0.13
					for i = 1, ILE - 1 do
						pkt[i] = V(r(-l, l), r(-l, l), r(-l, l) * 0.5)
					end
				end
				local g = szer * (1 - 0.85 * gladko((wiek - czas * 0.6) / (czas * 0.4)))
				local x = p0
				local blizej = przodKamery(p0) * g * 0.5
				for i = 1, ILE do
					local y = if i < ILE then p0:Lerp(p1, i / ILE) + pkt[i] else p1
					local dl = (y - x).Magnitude
					local q = seg[i]
					if dl > 0.02 then
						local s = (x + y) / 2
						q.a.Size, q.a.CFrame, q.a.Transparency = V(g, g, dl + g * 0.6), CFrame.lookAt(s, y), 0.15
						q.b.Size, q.b.CFrame, q.b.Transparency = V(g * 0.42, g * 0.42, dl + g * 0.7), CFrame.lookAt(s + blizej, y + blizej), 0
					end
					x = y
				end
				return true
			end,
			zniszcz = function()
				for _, q in seg do
					oddaj(fx, "blok", q.a)
					oddaj(fx, "blok", q.b)
				end
			end,
		})
	end

	------------------------------------------------------------------ Wojownik: Berserker
	-- wielka łapa: poduszka, cztery palce i pazury (przód do kamery)
	local LAPA = {
		{ "elipsa", V(2.3, 1.9, 0.9), V(0, -0.5, 0), false, CZERWIEN[2] },
		{ "elipsa", V(1.3, 1.0, 0.5), V(0, -0.55, -0.35), false, CZERWIEN[1] },
	}
	for i = 1, 4 do
		local x = (i - 2.5) * 0.72
		local y = 0.72 - math.abs(i - 2.5) * 0.22
		table.insert(LAPA, { "elipsa", V(0.82, 0.95, 0.75), V(x, y, 0), false, CZERWIEN[2] })
		table.insert(LAPA, { "elipsa", V(0.2, 0.8, 0.3), V(x * 1.12, y + 0.62, -0.2), CFrame.Angles(0, 0, -x * 0.16), CZERWIEN[1], NEON })
	end
	local function machnij(fx, p: Vector3, podloga: number, s: number, strona: number, opoz: number)
		po(fx, opoz, function()
			local cf = doKamery(p, 3)
			rekwizyt(fx, LAPA, function(t)
				local u = t / 0.22
				if u >= 1 then
					return nil, 0
				end
				local x = -3.4 + 6.8 * gladko(u)
				local w = (if u < 0.3 then 0.55 + 0.45 * u / 0.3 else 1 - ((u - 0.3) / 0.7) ^ 3) * 1.05 * s
				return cf * CFrame.new(-strona * x * s, -x * 0.7 * s, 0) * CFrame.Angles(0, 0, strona * rad(-46)), w
			end)
			pazury(fx, p, rad(-40) * strona, s * 0.95, 0.03)
			odlamki(fx, p, przodKamery(p) * 0.5, 0.9, { CZERWIEN[1], CZERWIEN[2] }, 6, 19, 0.45 * s, 0.45, podloga, true, NEON)
		end)
	end
	Scenki.dzikie_pazury = {
		start = function(fx, k)
			zbieranie(fx, function()
				return lapa(k.A)
			end, CZERWIEN, 12, 2.4, math.max(0.2, k.czas - 0.1), 0.34)
			po(fx, math.max(0, k.czas - k.doskok), function()
				kurz(fx, k.A:cfZiemi().Position, k.kier * -1, 7, 1, 8)
				smugiPedu(fx, k.A, k.kier, k.doskok * 0.8, { CZERWIEN[2], CZERWIEN[3] })
			end)
		end,
		trafienie = function(fx, k)
			local s, p = k.s, k.punkt
			blysk(fx, k.D, CZERWIEN[2], 0.08)
			machnij(fx, p, k.ziemia.Y, s, 1, 0)
			machnij(fx, p, k.ziemia.Y, s, -1, 0.13)
			pierscien(fx, doKamery(p, 1), CZERWIEN[2], 0.6 * s, 3.6 * s, 0.34, 0.14, 0.34 * s, GLADKI)
			bryzg(fx, p, k.kier, { CZERWIEN[2], CZERWIEN[3] }, 8, 12, s, -34)
			kurz(fx, k.ziemia, k.kier, 6, 1 * s, 8)
		end,
	}

	-- ogromny miecz: ostrzem w dół, środek układu = czubek ostrza
	local MIECZ = {
		{ "blok", V(1.75, 3.5, 0.36), V(0, 2.75, 0), false, SWIATLO[1] },
		{ "blok", V(1.237, 1.237, 0.35), V(0, 1.0, 0), CFrame.Angles(0, 0, rad(45)), SWIATLO[1] },
		{ "blok", V(0.4, 3.5, 0.5), V(0, 2.7, 0), false, SWIATLO[2], NEON },
		{ "blok", V(4.2, 0.74, 0.95), V(0, 4.75, 0), false, ZLOTO[2] },
		{ "kula", V(1.1, 1.1, 1.1), V(-2.15, 4.75, 0), false, ZLOTO[3] },
		{ "kula", V(1.1, 1.1, 1.1), V(2.15, 4.75, 0), false, ZLOTO[3] },
		{ "elipsa", V(0.95, 0.95, 0.5), V(0, 4.75, -0.42), false, CZERWIEN[2] },
		{ "blok", V(0.62, 1.4, 0.62), V(0, 5.75, 0), false, SKALA[2] },
		{ "kula", V(1.1, 1.1, 1.1), V(0, 6.65, 0), false, ZLOTO[2] },
	}
	local SPADA = 0.26
	Scenki.ostrze_niebios = {
		start = function(fx, k)
			local A, D = k.A, k.D
			local s = k.s
			zbieranie(fx, function()
				return lapa(A)
			end, { SWIATLO[1], ZLOTO[1], ZLOTO[2] }, 16, 3.2, k.czas * 0.7, 0.4)
			promienie(fx, A, 9, promienPostaci(A) + 0.4, A.wpis.wysokosc * 1.3, k.czas * 0.8, ZLOTO)
			-- na ziemi pod celem zapala się znak: tu spadnie
			local z = D:cfZiemi().Position
			for i = 0, 2 do
				pierscien(fx, naZiemi(z), SWIATLO[2], (4.6 - i) * s, 1.2 * s, 0.36, k.czas * 0.4 + i * 0.16, 0.36 * s)
			end
			po(fx, math.max(0, k.czas - SPADA), function()
				local cel = z + przodKamery(z) * (promienPostaci(D) + 0.5)
				if k.unik then
					cel += k.kier * 2.4
				end
				local cf = pionowo(cel) * CFrame.Angles(0, 0, rad(7))
				snop(fx, cel, 26 * s, 2.6 * s, SWIATLO[2], SWIATLO[1], SPADA + 0.12)
				rekwizyt(fx, MIECZ, function(t)
					if t < SPADA then
						local u = t / SPADA
						return cf * CFrame.new(0, 24 * s * (1 - u * u) - 0.5 * s, 0), s
					end
					local x = t - SPADA
					if x >= 0.85 then
						return nil, 0
					end
					-- wbity w ziemię: drga, a na końcu kurczy się i znika
					local w = s * (1 - gladko((x - 0.62) / 0.22))
					return cf * CFrame.new(0, -0.9 * s, 0) * CFrame.Angles(0, 0, rad(5) * math.sin(x * 46) * math.exp(-x * 8)), w
				end)
			end)
		end,
		trafienie = function(fx, k)
			local s, z = k.s, k.ziemia
			blysk(fx, k.D, SWIATLO[2], 0.12)
			pierscien(fx, naZiemi(z), SWIATLO[2], 1.2 * s, 7.6 * s, 0.5, 0, 0.8 * s)
			pierscien(fx, naZiemi(z), ZLOTO[3], 0.8 * s, 9 * s, 0.6, 0.08, 0.5 * s, GLADKI)
			pekniecia(fx, z, k.kier, 5, 6.6 * s, SWIATLO[2], rad(320))
			odlamki(fx, z + V(0, 0.5, 0), Vector3.yAxis, 0.8, SKALA, 9, 24, 0.9 * s, 0.9, z.Y)
			odlamki(fx, k.punkt, Vector3.yAxis, 0.9, { SWIATLO[1], ZLOTO[1], ZLOTO[2] }, 8, 22, 0.55 * s, 0.6, z.Y, true, NEON)
			kurz(fx, z, k.kier, 8, 1.6 * s, 13)
		end,
	}

	------------------------------------------------------------------ Wojownik: Paladyn
	-- tarcza: złoty brzeg, niebieskie pole, świecący romb; przód = −Z
	local TARCZA = {
		{ "blok", V(2.9, 2.3, 0.4), V(0, 0.55, 0), false, ZLOTO[2] },
		{ "blok", V(2.05, 2.05, 0.39), V(0, -0.6, 0), CFrame.Angles(0, 0, rad(45)), ZLOTO[2] },
		{ "blok", V(2.35, 1.8, 0.5), V(0, 0.6, -0.03), false, BLEKIT[2] },
		{ "blok", V(1.62, 1.62, 0.49), V(0, -0.52, -0.03), CFrame.Angles(0, 0, rad(45)), BLEKIT[2] },
		{ "blok", V(1.0, 1.0, 0.62), V(0, 0.2, -0.05), CFrame.Angles(0, 0, rad(45)), SWIATLO[2], NEON },
		{ "kula", V(0.42, 0.42, 0.42), V(-1.2, 1.45, -0.2), false, ZLOTO[1] },
		{ "kula", V(0.42, 0.42, 0.42), V(1.2, 1.45, -0.2), false, ZLOTO[1] },
	}
	Scenki.cios_tarcza = {
		start = function(fx, k)
			local A, D = k.A, k.D
			local LOT = 0.16
			rekwizyt(fx, TARCZA, function(t)
				if t >= k.czas + 0.02 then
					return nil, 0
				end
				local a = piersCelu(A) + k.kier * (promienPostaci(A) + 0.9)
				local b = piersCelu(D) - k.kier * (promienPostaci(D) + 0.1)
				local w = 1.05 * k.s * sprezyscie(math.min(t / 0.24, 1))
				local u = math.clamp((t - (k.czas - LOT)) / LOT, 0, 1)
				-- cofa się do zamachu i wpada na cel; lico (−Z) patrzy na cel
				local p = a:Lerp(b, u * u) - k.kier * (0.7 * math.sin(math.pi * math.clamp(t / k.czas, 0, 1)) * (1 - u))
				return CFrame.lookAt(p, p + k.kier) * CFrame.Angles(0, 0, 0.1 * math.sin(t * 22) * (1 - u)), w
			end)
			po(fx, math.max(0, k.czas - k.doskok), function()
				kurz(fx, A:cfZiemi().Position, k.kier * -1, 7, 1, 8)
				smugiPedu(fx, A, k.kier, k.doskok * 0.8, { BLEKIT[2], ZLOTO[2] })
			end)
		end,
		trafienie = function(fx, k)
			local s, p = k.s, k.punkt
			local przod = k.kier * -1
			blysk(fx, k.D, SWIATLO[2], 0.1)
			rdzen(fx, p, ZLOTO[2], SWIATLO[1], 1.7 * s, 0.22)
			iskry(fx, p, { ZLOTO[2], SWIATLO[2], BLEKIT[2] }, 12, 1.8 * s, 4.6 * s, 1.5 * s, 0.42 * s, 0.36)
			pierscien(fx, doKamery(p, 1.4), BLEKIT[2], 0.8 * s, 4.2 * s, 0.36, 0.02, 0.44 * s, GLADKI)
			pierscien(fx, naZiemi(k.ziemia), ZLOTO[2], 0.8 * s, 5.2 * s, 0.44, 0.04, 0.55 * s, GLADKI)
			-- tarcza pęka na złote i niebieskie płyty
			odlamki(fx, p + przod * 0.6, przod * 0.6 + V(0, 0.8, 0), 0.9, { ZLOTO[2], BLEKIT[2], ZLOTO[1] }, 10, 18, 0.85 * s, 0.8, k.ziemia.Y)
			kurz(fx, k.ziemia, k.kier, 9, 1.2 * s, 10)
		end,
	}

	-- ogromny młot: środek układu = środek obucha; trzonek w stronę −X (do Wojownika), lico w dół
	local MLOT = {
		{ "blok", V(2.7, 3.9, 2.7), V(0, 0, 0), false, ZLOTO[2] },
		{ "blok", V(3.2, 0.9, 3.2), V(0, -1.75, 0), false, ZLOTO[1] },
		{ "blok", V(3.2, 0.9, 3.2), V(0, 1.75, 0), false, ZLOTO[1] },
		{ "blok", V(3.5, 0.72, 0.72), V(-3.0, 0, 0), false, SKALA[2] },
		{ "kula", V(1.2, 1.2, 1.2), V(-4.9, 0, 0), false, ZLOTO[1] },
		{ "elipsa", V(1.9, 1.9, 3.1), V(0, 0, 0), false, SWIATLO[2], NEON },
		{ "elipsa", V(1.1, 1.1, 3.3), V(0, 0, 0), false, SWIATLO[1], NEON },
	}
	-- słońce: tarcza i dziesięć promieni, przodem do kamery
	local SLONCE = {
		{ "elipsa", V(2.7, 2.7, 0.3), V(0, 0, 0), false, SWIATLO[2], NEON },
		{ "elipsa", V(1.9, 1.9, 0.34), V(0, 0, -0.1), false, SWIATLO[1], NEON },
	}
	for i = 1, 10 do
		local kat = i / 10 * PI2
		local dl = if i % 2 == 0 then 1.5 else 1.05
		table.insert(SLONCE, { "elipsa", V(0.52, dl, 0.24), V(math.sin(kat) * -(1.75 + dl / 2), math.cos(kat) * (1.75 + dl / 2), 0), CFrame.Angles(0, 0, kat), if i % 2 == 0 then SWIATLO[2] else SWIATLO[3], NEON })
	end
	local function slonce(fx, p: Vector3, s: number, czas: number)
		rekwizyt(fx, SLONCE, function(t)
			if t >= czas then
				return nil, 0
			end
			local w = s * sprezyscie(math.min(t / 0.2, 1)) * (1 - gladko((t - czas + 0.24) / 0.24))
			return doKamery(p + V(0, 1.6 * s * wybicie(t / czas), 0), 1.4) * CFrame.Angles(0, 0, t * 1.6), w
		end)
	end
	Scenki.mlot_swiatla = {
		start = function(fx, k)
			local A, D = k.A, k.D
			local s = k.s
			zbieranie(fx, function()
				return A:cfZiemi().Position + V(0, A.wpis.wysokosc + 2, 0)
			end, { SWIATLO[1], SWIATLO[2], ZLOTO[2] }, 16, 4.2, k.czas * 0.7, 0.46)
			promienie(fx, A, 8, promienPostaci(A) + 0.4, A.wpis.wysokosc * 1.2, k.czas * 0.8, ZLOTO)
			local ROSNIE, OBROT = 0.4, 0.3
			-- uderza tuż przed celem, od strony kamery i Wojownika (w środku bryły dużego potwora nie byłoby go widać)
			local z = D:cfZiemi().Position + przodKamery(D:cfZiemi().Position) * (promienCiala(D) + 0.6 * s) - k.kier * 0.8 * s
			local hs = 0.82 * s
			local bok = k.kier:Cross(Vector3.yAxis)
			-- młot rośnie nad Wojownikiem i zatacza łuk nad jego głową na cel (obrót wokół końca trzonka)
			local start = math.max(0, k.czas - ROSNIE - OBROT - 0.12)
			local T = k.czas - start
			po(fx, start, function()
				rekwizyt(fx, MLOT, function(t)
					if t >= T + 0.5 then
						return nil, 0
					end
					local u = math.clamp((t - (T - OBROT)) / OBROT, 0, 1)
					local w = hs * (if t < ROSNIE then sprezyscie(t / ROSNIE) else 1) * (1 - gladko((t - T - 0.3) / 0.2))
					-- oś trzonka: od pionu za głową do poziomu nad celem; po uderzeniu odbicie
					local kat = rad(104) * (1 - u ^ 2.2)
					if t > T then
						kat = rad(6) * math.abs(math.sin((t - T) * 20)) * math.exp(-(t - T) * 9)
					end
					local reka = z - k.kier * 4.9 * hs + V(0, 2.1 * hs, 0)
					local os_ = k.kier * math.cos(kat) + Vector3.yAxis * math.sin(kat)
					local gora = Vector3.yAxis * math.cos(kat) - k.kier * math.sin(kat)
					return CFrame.fromMatrix(reka + os_ * 4.9 * w, os_, gora, bok), w
				end)
			end)
		end,
		trafienie = function(fx, k)
			local s, z = k.s, k.ziemia
			blysk(fx, k.D, SWIATLO[2], 0.14)
			slonce(fx, k.punkt + V(0, 1.2 * s, 0), 1.25 * s, 0.85)
			promienie(fx, k.D, 12, promienCiala(k.D) + 1.4 * s, k.D.wpis.wysokosc * 1.1, 0.6, ZLOTO)
			pierscien(fx, naZiemi(z), SWIATLO[2], 1.2 * s, 7.4 * s, 0.5, 0, 0.8 * s)
			pierscien(fx, naZiemi(z), ZLOTO[3], 0.8 * s, 9 * s, 0.62, 0.08, 0.55 * s, GLADKI)
			odlamki(fx, z + V(0, 0.6, 0), Vector3.yAxis, 0.8, SKALA, 9, 23, 0.9 * s, 0.9, z.Y)
			kurz(fx, z, k.kier, 9, 1.7 * s, 14)
		end,
	}

	------------------------------------------------------------------ Zwiadowca: Zabójca
	Scenki.krok_cienia = {
		start = function(fx, k)
			local A = k.A
			local z0 = A:cfZiemi().Position
			zbieranie(fx, function()
				return piersCelu(A)
			end, { DYM[1], DYM[2] }, 12, 3, math.max(0.2, k.czas - k.doskok), 0.5)
			po(fx, math.max(0, k.czas - k.doskok), function()
				dym(fx, z0 + V(0, A.wpis.wysokosc * 0.45, 0), 11, 9, 1.0, 0.6, DYM)
				pierscien(fx, naZiemi(z0), CIEN[2], 0.6, 3.6, 0.4, 0, 0.5)
				smugiPedu(fx, A, k.kier, k.doskok, { CIEN[2], CIEN[3] })
			end)
		end,
		trafienie = function(fx, k)
			local s, p = k.s, k.punkt
			local za = p + k.kier * (promienPostaci(k.D) + 0.5)
			blysk(fx, k.D, CIEN[2], 0.09)
			dym(fx, za, 8, 8 * s, 0.9 * s, 0.55, DYM)
			-- trzy cięcia, każde z innej strony
			slad(fx, p, rad(-58), 6.2 * s, 1.0 * s, 0, CIEN)
			slad(fx, p, rad(12), 5.4 * s, 0.85 * s, 0.07, CIEN)
			slad(fx, p, rad(62), 6.6 * s, 1.1 * s, 0.14, CIEN)
			pierscien(fx, doKamery(p, 1.2), CIEN[2], 0.5 * s, 3.8 * s, 0.34, 0.12, 0.34 * s)
			odlamki(fx, p, k.kier + V(0, 0.5, 0), 0.8, { CIEN[1], CIEN[2] }, 10, 22, 0.5 * s, 0.5, k.ziemia.Y, true, NEON)
		end,
	}

	-- kot-cień w biegu: przód = −Z, środek układu na ziemi
	local KOT = {
		{ "elipsa", V(1.15, 1.2, 2.5), V(0, 1.5, 0), false, CIEN[3] },
		{ "elipsa", V(1.35, 1.25, 1.2), V(0, 2.25, -1.3), false, CIEN[3] },
		{ "blok", V(0.42, 0.7, 0.2), V(-0.42, 2.95, -1.25), CFrame.Angles(0, 0, rad(16)), CIEN[2] },
		{ "blok", V(0.42, 0.7, 0.2), V(0.42, 2.95, -1.25), CFrame.Angles(0, 0, rad(-16)), CIEN[2] },
		{ "elipsa", V(0.26, 0.36, 0.2), V(-0.32, 2.32, -1.86), false, SWIATLO[2], NEON },
		{ "elipsa", V(0.26, 0.36, 0.2), V(0.32, 2.32, -1.86), false, SWIATLO[2], NEON },
		{ "elipsa", V(0.3, 0.3, 2.0), V(0, 2.2, 1.75), CFrame.Angles(rad(38), 0, 0), CIEN[2] },
		{ "elipsa", V(0.34, 0.4, 1.5), V(-0.35, 0.8, -1.2), CFrame.Angles(rad(28), 0, 0), CIEN[2] },
		{ "elipsa", V(0.34, 0.4, 1.5), V(0.35, 0.8, 1.1), CFrame.Angles(rad(-28), 0, 0), CIEN[2] },
	}
	Scenki.taniec_cieni = {
		start = function(fx, k)
			local A, D = k.A, k.D
			local s = k.s
			zbieranie(fx, function()
				return piersCelu(A)
			end, { DYM[1], CIEN[2], DYM[2] }, 14, 3.6, k.czas * 0.5, 0.5)
			dym(fx, A:cfZiemi().Position + V(0, 1.4, 0), 9, 7, 0.9, 0.7, DYM)
			-- cztery koty przebiegają przez cel, po kolei z czterech stron
			local c = D:cfZiemi().Position
			local BIEG = 0.24
			for i, st in { 35, 215, 125, 305 } do
				po(fx, math.max(0, k.czas - 0.16 - (4 - i) * 0.17 - BIEG / 2), function()
					local kk = (CFrame.Angles(0, rad(st), 0) * CFrame.new(k.kier)).Position
					local dal = promienPostaci(D) + 5.5 * s
					rekwizyt(fx, KOT, function(t)
						local u = t / BIEG
						if u >= 1 then
							return nil, 0
						end
						local luk = math.sin(math.pi * u)
						local p = c - kk * dal * (1 - 2 * u) + V(0, 1.1 * s * luk, 0)
						return CFrame.lookAt(p, p + kk), s * 0.95 * math.max(luk, 0) ^ 0.4
					end)
					po(fx, BIEG * 0.45, function()
						slad(fx, piersCelu(D), rad(if i % 2 == 0 then 48 - 6 * i else -52 + 6 * i), 5.2 * s, 0.8 * s, 0, CIEN)
					end)
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p = k.s, k.punkt
			blysk(fx, k.D, CIEN[2], 0.12)
			slad(fx, p, rad(-45), 9 * s, 1.5 * s, 0, CIEN)
			slad(fx, p, rad(45), 9 * s, 1.5 * s, 0.05, CIEN)
			dym(fx, p, 13, 15 * s, 1.35 * s, 0.7, DYM)
			pierscien(fx, doKamery(p, 1.4), CIEN[2], 0.8 * s, 5.4 * s, 0.42, 0.03, 0.46 * s)
			pierscien(fx, naZiemi(k.ziemia), CIEN[3], 0.8 * s, 7 * s, 0.5, 0.05, 0.6 * s, GLADKI)
			odlamki(fx, p, V(0, 0.6, 0), 1, { CIEN[1], CIEN[2], SWIATLO[2] }, 12, 25, 0.55 * s, 0.6, k.ziemia.Y, true, NEON)
		end,
	}

	------------------------------------------------------------------ Zwiadowca: Łowca
	-- potrzask: dwie niskie szczęki z zębami leżą otwarte przed i za celem, skaczą do góry i łapią nogi; owijają je pnącza
	local function potrzask(fx, z: Vector3, R: number, s: number)
		local ILE, WYS = 7, 0.62 * R + 0.5 * s -- wysokość łuku szczęki
		local bryly = {}
		for strona = -1, 1, 2 do
			for i = 1, ILE do
				table.insert(bryly, { st = strona, a = rad(-90 + 180 * (i - 1) / ILE), b = rad(-90 + 180 * i / ILE), p = wez(fx, "blok", ZELAZO[2], GLADKI), q = wez(fx, "blok", ZELAZO[1], GLADKI) })
			end
		end
		local pn = {}
		for i = 1, 5 do
			pn[i] = { p = wez(fx, "elipsa", PNACZE[(i - 1) % 3 + 1], GLADKI), kat = i / 5 * PI2 }
		end
		local baza = pionowo(z + V(0, 0.15, 0))
		local wiek = 0
		return fx:dodaj({
			krok = function(_, d)
				wiek += d
				if wiek >= 1.05 then
					return false
				end
				local w = 1 - gladko((wiek - 0.8) / 0.24)
				-- leży płasko, zatrzaskuje się i pochyla ku nogom, drży
				local nachyl = rad(88) - rad(112) * wybicie(wiek / 0.11) + rad(5) * math.sin(wiek * 60) * math.exp(-wiek * 9)
				for _, b in bryly do
					local os_ = baza * CFrame.new(0, 0, b.st * R) * CFrame.Angles(nachyl * b.st, 0, 0)
					local od = V(math.sin(b.a) * R * w, math.cos(b.a) * WYS * w, 0)
					local do_ = V(math.sin(b.b) * R * w, math.cos(b.b) * WYS * w, 0)
					local v = do_ - od
					local n = if v.Magnitude > 0.001 then v.Unit else V(1, 0, 0)
					local c = os_ * CFrame.fromMatrix((od + do_) * 0.5, n, V(-n.Y, n.X, 0))
					b.p.Size = V(v.Magnitude * 1.12 + 0.05, 0.42 * s * w + 0.05, 0.42 * s * w + 0.05)
					b.p.CFrame = c
					b.p.Transparency = if w < 0.04 then 1 else 0
					-- ząb: romb wystający nad szczękę
					b.q.Size = V(0.6 * s * w + 0.05, 0.6 * s * w + 0.05, 0.26 * s * w + 0.05)
					b.q.CFrame = c * CFrame.new(0, 0.36 * s * w, 0) * CFrame.Angles(0, 0, rad(45))
					b.q.Transparency = b.p.Transparency
				end
				for i, o in pn do
					local h = 2.3 * s * w * wybicie((wiek - 0.08 - i * 0.02) / 0.2)
					o.p.Size = V(0.42 * s, math.max(h, 0.05), 0.42 * s)
					o.p.CFrame = CFrame.new(z + V(math.cos(o.kat) * R * 0.8, h * 0.45, math.sin(o.kat) * R * 0.8)) * CFrame.Angles(math.sin(o.kat) * -0.4, 0, math.cos(o.kat) * 0.4)
					o.p.Transparency = if h < 0.1 then 1 else 0
				end
				return true
			end,
			zniszcz = function()
				for _, b in bryly do
					oddaj(fx, "blok", b.p)
					oddaj(fx, "blok", b.q)
				end
				for _, o in pn do
					oddaj(fx, "elipsa", o.p)
				end
			end,
		})
	end
	-- spowolnienie albo ogłuszenie po potrzasku i ulewie strzał: niski wieniec pnączy z kolcami przy samych nogach
	Efekty.WYGLADY.sidla_candy = function(fx, aktor)
		local o = N.nowyStatus(fx, aktor, 0.4)
		local s = o.s
		local R = promienCiala(aktor) + 0.2
		local ILE = 10
		local se, ko = {}, {}
		for i = 1, 2 * ILE do
			se[i] = o:bryla("blok", if i <= ILE then PNACZE[3] else PNACZE[2], GLADKI)
		end
		for i = 1, 6 do
			ko[i] = o:bryla("elipsa", if i % 2 == 0 then ZELAZO[1] else PNACZE[1], GLADKI)
		end
		function o:rysuj(cf)
			local c = cf.Position
			local rr = R * (2 - sprezyscie(math.min(self.wiek / 0.25, 1))) * (1 - 0.2 * self.pulsy)
			local function pkt(j: number, pas: number): Vector3
				local kat = j / ILE * PI2 + pas * 0.3
				return c + V(math.cos(kat) * rr, s * (0.3 + 0.42 * pas + 0.16 * math.sin(kat * 3 + pas * 2 + self.wiek * 1.5)), math.sin(kat) * rr)
			end
			for i, p in se do
				local pas = if i <= ILE then 0 else 1
				local a, b = pkt(i, pas), pkt(i + 1, pas)
				p.Size = V(0.34 * s, 0.34 * s, (b - a).Magnitude * 1.15)
				p.CFrame = CFrame.lookAt(a, b) * CFrame.new(0, 0, (b - a).Magnitude * -0.5)
				p.Transparency = 0
			end
			for i, p in ko do
				local kat = i / 6 * PI2 + 0.3
				p.Size = V(0.32, 1.15, 0.32) * s
				p.CFrame = CFrame.new(c + V(math.cos(kat) * rr, 0.75 * s, math.sin(kat) * rr)) * CFrame.Angles(math.sin(kat) * -0.5, 0, math.cos(kat) * 0.5)
				p.Transparency = 0
			end
		end
		return o
	end
	Scenki.sidla = {
		start = function(fx, k)
			zbieranie(fx, function()
				return wylot(k.A)
			end, { PNACZE[1], ZELAZO[1], PNACZE[2] }, 12, 2.3, k.czas, 0.36)
		end,
		wypuszczenie = function(fx, k)
			pierscien(fx, CFrame.lookAt(k.od, k.punkt) * CFrame.new(0, 0, -0.6), PNACZE[1], 0.3, 2, 0.28, 0, 0.3, GLADKI)
			kurz(fx, k.A:cfZiemi().Position, k.kier * -1, 5, 0.8, 5)
		end,
		trafienie = function(fx, k)
			local s, z = k.s, k.ziemia
			local R = promienCiala(k.D) + 0.5 * s
			blysk(fx, k.D, PNACZE[1], 0.08)
			potrzask(fx, z, R, s)
			po(fx, 0.08, function()
				pierscien(fx, naZiemi(z), PNACZE[1], R, R + 3.4 * s, 0.38, 0, 0.5 * s, GLADKI)
				iskry(fx, z + V(0, 1.6 * s, 0), { SWIATLO[2], ZELAZO[1] }, 9, 1.4 * s, 3.6 * s, 1 * s, 0.28 * s, 0.3)
				kurz(fx, z, k.kier * 0, 8, 1.1 * s, 9)
				odlamki(fx, z + V(0, 0.4, 0), Vector3.yAxis, 0.8, { PNACZE[1], PNACZE[2], SKALA[1] }, 9, 16, 0.55 * s, 0.7, z.Y)
			end)
		end,
	}

	-- deszcz strzał: spadają skośnie falą, wbijają się w ziemię i zostają na chwilę
	local function deszcz(fx, z: Vector3, kier: Vector3, promien: number, ile: number, s: number, od: number, czas: number)
		local lista = {}
		local os_ = (kier * 0.42 - Vector3.yAxis).Unit
		for i = 1, ile do
			local kat, R = i * 2.4, promien * math.sqrt((i - 0.5) / ile)
			lista[i] = { p = wez(fx, "blok", PNACZE[3], GLADKI), g = wez(fx, "elipsa", JAD[2], NEON), l = wez(fx, "elipsa", JAD[1], NEON),
				c = z + V(math.cos(kat) * R, 0, math.sin(kat) * R), t = od + czas * ((i * 7) % ile) / ile, w = r(0.85, 1.15) * s, spadla = false }
		end
		local LOT = 0.15
		local koniec = od + czas + LOT + 0.6
		local wiek = 0
		return fx:dodaj({
			krok = function(_, d)
				wiek += d
				if wiek >= koniec then
					return false
				end
				local zanik = math.max(1 - gladko((wiek - koniec + 0.25) / 0.25), 0.05)
				for _, o in lista do
					local u = (wiek - o.t) / LOT
					if u > 0 then
						local w = math.min(u, 1)
						local m = o.w * zanik
						local c = o.c - os_ * (17 * s * (1 - w) + o.w)
						local cf = CFrame.lookAt(c, c + os_)
						-- lotka, a w locie długa smuga za strzałą
						local ogon = if w < 1 then 5 else 0.75
						o.p.Size, o.p.CFrame, o.p.Transparency = V(0.17, 0.17, 2.7) * m, cf, 0
						o.g.Size, o.g.CFrame, o.g.Transparency = V(0.55, 0.55, 0.95) * m, cf * CFrame.new(0, 0, -1.35 * m), 0
						o.l.Size, o.l.CFrame, o.l.Transparency = V(0.36, 0.36, ogon) * m, cf * CFrame.new(0, 0, (1.1 + ogon * 0.4) * m), if w < 1 then 0.35 else 0
						if w >= 1 and not o.spadla then
							o.spadla = true
							kleby(fx, { { poz = o.c + V(0, 0.2, 0), v = V(r(-2, 2), 3, r(-2, 2)), r = 0.42 * s, zycie = 0.3, paleta = { JAD[2], JAD[3] } } }, 3, 0)
						end
					end
				end
				return true
			end,
			zniszcz = function()
				for _, o in lista do
					oddaj(fx, "blok", o.p)
					oddaj(fx, "elipsa", o.g)
					oddaj(fx, "elipsa", o.l)
				end
			end,
		})
	end
	Scenki.ulewa_strzal = {
		start = function(fx, k)
			zbieranie(fx, function()
				return wylot(k.A)
			end, { JAD[1], JAD[2], PNACZE[1] }, 16, 3, k.czas, 0.42)
			promienie(fx, k.A, 9, promienPostaci(k.A) + 0.4, k.A.wpis.wysokosc * 1.3, k.czas, JAD)
		end,
		wypuszczenie = function(fx, k)
			pierscien(fx, CFrame.lookAt(k.od, k.od + V(0, 3, 0) + k.kier), JAD[2], 0.4, 2.6, 0.3, 0, 0.36, GLADKI)
			-- nad celem otwiera się zielony krąg; pierwsze strzały spadają tuż przed trafieniem, ostatnie po nim
			local z = k.D:cfZiemi().Position
			for i = 0, 2 do
				pierscien(fx, naZiemi(z), JAD[2], (6 - i) * k.s, 1.4 * k.s, 0.4, i * 0.12, 0.34 * k.s)
			end
			deszcz(fx, z, k.kier, 4.2 * k.s, 18, k.s, math.max(0, k.czas - 0.3), 0.5)
		end,
		trafienie = function(fx, k)
			local s, z = k.s, k.ziemia
			blysk(fx, k.D, JAD[2], 0.12)
			plama(fx, z, 3.6 * s, JAD[3], JAD[2], 0.9)
			pierscien(fx, naZiemi(z), JAD[2], 1 * s, 6.8 * s, 0.5, 0, 0.6 * s, GLADKI)
			iskry(fx, k.punkt, { JAD[1], JAD[2] }, 9, 1.2 * s, 3.8 * s, 1.2 * s, 0.32 * s, 0.32)
			kurz(fx, z, k.kier, 8, 1.3 * s, 11)
		end,
	}

	------------------------------------------------------------------ Mag: Czarnoksiężnik
	-- czaszka-świeca: fioletowa, zielone oczy, na czubku zielony płomień; przód = −Z
	local CZASZKA = {
		{ "elipsa", V(2.5, 2.3, 2.0), V(0, 0.2, 0), false, DYM[1] },
		{ "blok", V(1.4, 0.8, 1.2), V(0, -1.05, -0.12), false, DYM[1] },
		{ "elipsa", V(0.75, 0.85, 0.4), V(-0.56, 0.1, -0.85), false, CIEN[4] },
		{ "elipsa", V(0.75, 0.85, 0.4), V(0.56, 0.1, -0.85), false, CIEN[4] },
		{ "elipsa", V(0.34, 0.4, 0.3), V(-0.52, 0.06, -1.02), false, JAD[2], NEON },
		{ "elipsa", V(0.34, 0.4, 0.3), V(0.52, 0.06, -1.02), false, JAD[2], NEON },
		{ "elipsa", V(0.32, 0.36, 0.3), V(0, -0.5, -0.95), false, CIEN[4] },
		{ "blok", V(0.1, 0.55, 0.14), V(-0.26, -1.15, -0.72), false, CIEN[4] },
		{ "blok", V(0.1, 0.55, 0.14), V(0.26, -1.15, -0.72), false, CIEN[4] },
		{ "elipsa", V(1.0, 1.7, 0.9), V(0, 1.9, 0), false, JAD[3], NEON },
		{ "elipsa", V(0.5, 1.5, 0.5), V(0.12, 2.6, 0), CFrame.Angles(0, 0, rad(-12)), JAD[2], NEON },
		{ "elipsa", V(0.5, 0.95, 0.5), V(0, 1.75, -0.35), false, JAD[1], NEON },
	}
	Scenki.klatwa = {
		start = function(fx, k)
			zbieranie(fx, function()
				return wylot(k.A)
			end, { DYM[1], JAD[2], DYM[2] }, 15, 2.8, k.czas, 0.4)
			pierscien(fx, naZiemi(k.A:cfZiemi().Position), DYM[1], 0.6, 2.9, 0.5, 0.05, 0.4)
		end,
		wypuszczenie = function(fx, k)
			local cf = CFrame.lookAt(k.od, k.punkt)
			pierscien(fx, cf * CFrame.new(0, 0, -0.6), DYM[1], 0.4, 2.3, 0.3, 0, 0.34)
			pierscien(fx, cf * CFrame.new(0, 0, -1.6), JAD[2], 0.3, 1.5, 0.28, 0.05, 0.26, GLADKI)
		end,
		trafienie = function(fx, k)
			local s, p = k.s, k.punkt
			local h = k.D.wpis.wysokosc
			blysk(fx, k.D, DYM[1], 0.1)
			dym(fx, p, 9, 11 * s, 0.95 * s, 0.6, DYM)
			pierscien(fx, doKamery(p, 1.3), DYM[1], 0.5 * s, 3.8 * s, 0.34, 0, 0.36 * s)
			-- czaszka wyrasta nad głową, kiwa się i siada na celu
			local nad = nadCelem(k.D, 1.9 * s, 1.1 * s)
			local gora = k.ziemia + nad
			rekwizyt(fx, CZASZKA, function(t)
				if t >= 1 then
					return nil, 0
				end
				local siada = gladko((t - 0.6) / 0.3)
				local w = s * 0.95 * sprezyscie(math.min(t / 0.2, 1)) * (1 - 0.9 * siada)
				return pionowo(gora - V(0, (nad.Y - h * 0.45) * siada, 0)) * CFrame.Angles(0, 0, 0.16 * math.sin(t * 13)), w
			end)
			po(fx, 0.88, function()
				pierscien(fx, naZiemi(k.ziemia), JAD[2], 0.6 * s, 4.4 * s, 0.36, 0, 0.5 * s)
				obloki(fx, p, przodKamery(p), { JAD[2], JAD[3], DYM[2] }, 8, 9, 0.5 * s, 0.5)
			end)
		end,
	}

	--[[ Czarna dziura: czarna kula ze świecącą obwódką i trzema ramionami wiru. Rośnie nad celem (dużemu przed piersią) przez `czas`,
		potem zsuwa się na pierś i znika w ciele. ]]
	local function dziura(fx, D, s: number, czas: number)
		local obw2, obw, kula = wez(fx, "elipsa", KOSMOS[2], NEON), wez(fx, "elipsa", KOSMOS[1], NEON), wez(fx, "elipsa", KOSMOS[4], GLADKI)
		local ram = {}
		for i = 0, 2 do
			for j = 1, 8 do
				table.insert(ram, { p = wez(fx, "elipsa", KOSMOS[(j + i) % 3 + 1], NEON), i = i, j = j })
			end
		end
		local wiek = 0
		local function krazek(p, cf: CFrame, sr: number, blizej: number)
			p.Size, p.CFrame, p.Transparency = V(sr + 0.05, sr + 0.05, 0.3), cf * CFrame.new(0, 0, -blizej), 0
		end
		return fx:dodaj({
			krok = function(_, d)
				wiek += d
				local z = math.clamp((wiek - czas) / 0.14, 0, 1)
				if z >= 1 then
					return false
				end
				local w = 1.2 * s * sprezyscie(math.min(wiek / (czas * 0.45), 1)) * (1 - z * z)
				local nad = nadCelem(D, 2.4 * s, 0.8 * s)
				local cf = doKamery(D:cfZiemi().Position + nad - V(0, (nad.Y - D.wpis.wysokosc * 0.5) * z * z, 0), 0.6)
				krazek(obw2, cf, 2.8 * w, 0)
				krazek(obw, cf, 2.35 * w * (1 + 0.05 * math.sin(wiek * 30)), 0.18)
				krazek(kula, cf, 2 * w, 0.35)
				for _, o in ram do
					local kat = o.i * 2.094 + o.j * 0.3 - wiek * 9
					o.p.Size = V(math.max(w * 0.85, 0.05), math.max(w * (0.62 - 0.062 * o.j), 0.05), 0.16)
					o.p.CFrame = cf * CFrame.Angles(0, 0, kat) * CFrame.new(0, w * (1.3 + 0.2 * o.j), 0.1) * CFrame.Angles(0, 0, rad(-16))
					o.p.Transparency = if w < 0.05 then 1 else 0
				end
				return true
			end,
			zniszcz = function()
				for _, p in { obw2, obw, kula } do
					oddaj(fx, "elipsa", p)
				end
				for _, o in ram do
					oddaj(fx, "elipsa", o.p)
				end
			end,
		})
	end
	Scenki.czarna_dziura = {
		start = function(fx, k)
			zbieranie(fx, function()
				return wylot(k.A)
			end, { KOSMOS[1], KOSMOS[2], KOSMOS[3] }, 18, 3.4, k.czas, 0.44)
			pierscien(fx, naZiemi(k.A:cfZiemi().Position), KOSMOS[2], 3.6, 0.8, 0.6, 0.1, 0.44)
		end,
		wypuszczenie = function(fx, k)
			local D = k.D
			dziura(fx, D, k.s, k.czas)
			-- wir wciąga okruchy z ziemi wokół celu
			zbieranie(fx, function()
				return D:cfZiemi().Position + nadCelem(D, 2.4 * k.s, 0.8 * k.s)
			end, { KOSMOS[1], SKALA[1], KOSMOS[2] }, 16, 6 * k.s, k.czas + 0.05, 0.55)
			pierscien(fx, naZiemi(D:cfZiemi().Position), KOSMOS[2], 6.5 * k.s, 1 * k.s, k.czas, 0, 0.5 * k.s)
		end,
		trafienie = function(fx, k)
			local s, p = k.s, k.punkt
			plama(fx, k.ziemia, 3.4 * s, KOSMOS[4], KOSMOS[2], 1.0)
			po(fx, 0.1, function()
				blysk(fx, k.D, KOSMOS[2], 0.14)
				rdzen(fx, p, KOSMOS[2], KOSMOS[1], 2.6 * s, 0.26)
				pierscien(fx, doKamery(p, 1.5), KOSMOS[1], 0.8 * s, 6.4 * s, 0.46, 0, 0.5 * s)
				pierscien(fx, naZiemi(k.ziemia), KOSMOS[2], 1 * s, 8 * s, 0.55, 0.04, 0.7 * s)
				dym(fx, p, 13, 17 * s, 1.4 * s, 0.7, { KOSMOS[2], KOSMOS[3], KOSMOS[4] })
				odlamki(fx, p, V(0, 0.7, 0), 1, { KOSMOS[1], KOSMOS[2], KOSMOS[4] }, 14, 25, 0.7 * s, 0.85, k.ziemia.Y)
			end)
		end,
	}

	------------------------------------------------------------------ Mag: Arcymag
	local PRAD = {
		{ "elipsa", V(1.3, 1.3, 0.2), V(0, 0, 0), false, PIORUN[3], NEON },
		{ "elipsa", V(0.8, 0.8, 0.24), V(0, 0, -0.08), false, PIORUN[1], NEON },
	}
	local function kulaPradu(fx, poz: Vector3, s: number, czas: number)
		rekwizyt(fx, PRAD, function(t)
			if t >= czas then
				return nil, 0
			end
			return doKamery(poz, 0.8), s * (1 + 0.12 * math.sin(t * 40)) * sprezyscie(math.min(t / 0.1, 1)) * (1 - gladko((t - czas + 0.12) / 0.12))
		end)
	end
	Scenki.lancuch_blyskawic = {
		start = function(fx, k)
			zbieranie(fx, function()
				return wylot(k.A)
			end, PIORUN, 15, 2.7, k.czas, 0.36)
			-- trzy krótkie łuki prądu wokół kostura
			for i = 1, 3 do
				po(fx, k.czas * (0.25 + 0.2 * i), function()
					piorun(fx, wylot(k.A) + V(r(-1.4, 1.4), r(-1.2, 1.4), r(-1.4, 1.4)), function()
						return wylot(k.A)
					end, 0.16, 0.16, 0)
				end)
			end
		end,
		wypuszczenie = function(fx, k)
			pierscien(fx, CFrame.lookAt(k.od, k.punkt) * CFrame.new(0, 0, -0.5), PIORUN[3], 0.4, 2.4, 0.28, 0, 0.36)
		end,
		trafienie = function(fx, k)
			local s, p, z = k.s, k.punkt, k.ziemia
			blysk(fx, k.D, PIORUN[2], 0.12)
			piorun(fx, wylot(k.A), p, 0.42, 0.46 * s, 0)
			rdzen(fx, p, PIORUN[3], PIORUN[1], 1.5 * s, 0.24)
			-- łańcuch: prąd przeskakuje po trzech kulach dookoła celu
			local bok = przodKamery(p):Cross(Vector3.yAxis)
			local a = p
			for i, q in { p + bok * 3.1 * s + V(0, 1.3 * s, 0), p + V(0, 3.0 * s, 0) - bok * 0.6 * s, p - bok * 3.0 * s - V(0, 0.2 * s, 0) } do
				local opoz = 0.05 + i * 0.07
				piorun(fx, a, q, 0.36, 0.3 * s, opoz)
				po(fx, opoz, function()
					kulaPradu(fx, q, s, 0.5)
				end)
				a = q
			end
			pierscien(fx, naZiemi(z), PIORUN[3], 0.8 * s, 5.2 * s, 0.42, 0.03, 0.5 * s)
			odlamki(fx, p, V(0, 0.5, 0), 1, PIORUN, 11, 23, 0.45 * s, 0.55, z.Y, true, NEON)
		end,
	}

	-- pięcioramienna gwiazda przodem do kamery: niebieski brzeg (bryły 1–5), złoty środek (6–11)
	local GWIAZDKA, MALA = {}, {}
	for w = 1, 2 do
		for i = 1, 5 do
			local kat = i / 5 * PI2
			local dl = if w == 1 then 3.6 else 2.7
			local ramie = { "elipsa", V(if w == 1 then 1.75 else 1.15, dl, if w == 1 then 0.5 else 0.6), V(math.sin(kat) * -dl * 0.36, math.cos(kat) * dl * 0.36, if w == 1 then 0 else -0.16),
				CFrame.Angles(0, 0, kat), if w == 1 then GWIAZDA[4] else GWIAZDA[2], NEON }
			table.insert(GWIAZDKA, ramie)
			if w == 2 then
				table.insert(MALA, ramie)
			end
		end
	end
	table.insert(GWIAZDKA, { "elipsa", V(1.5, 1.5, 0.7), V(0, 0, -0.22), false, GWIAZDA[1], NEON })
	table.insert(MALA, GWIAZDKA[11])
	local OGON = {}
	for i = 1, 9 do
		OGON[i] = { "elipsa", V(0.85 - 0.05 * i, 0.85 - 0.05 * i, 5.5), V((i % 3 - 1) * 0.75, (math.floor((i - 1) / 3) - 1) * 0.75, 2.6 + 0.8 * (i % 4)), false,
			if i % 3 == 0 then GWIAZDA[1] elseif i % 2 == 0 then GWIAZDA[3] else GWIAZDA[4], NEON }
	end
	Scenki.spadajaca_gwiazda = {
		start = function(fx, k)
			zbieranie(fx, function()
				return wylot(k.A)
			end, { GWIAZDA[1], GWIAZDA[3], GWIAZDA[4] }, 18, 3.4, k.czas, 0.44)
			promienie(fx, k.A, 9, promienPostaci(k.A) + 0.4, k.A.wpis.wysokosc * 1.4, k.czas, { GWIAZDA[3], GWIAZDA[4], GWIAZDA[1] })
			-- z kostura idzie w niebo słup światła: stamtąd przyleci gwiazda
			po(fx, k.czas * 0.6, function()
				snop(fx, wylot(k.A), 22, 1.5, GWIAZDA[4], GWIAZDA[3], k.czas * 0.4 + 0.1)
			end)
		end,
		wypuszczenie = function(fx, k)
			local z = k.D:cfZiemi().Position
			for i = 0, 2 do
				pierscien(fx, naZiemi(z), GWIAZDA[4], (6 - i) * k.s, 1.2 * k.s, k.czas * 0.7, i * k.czas * 0.12, 0.36 * k.s)
			end
			-- gwiazda leci z nieba zza pleców Maga, obraca się i rośnie; za nią długi ogon
			local cel = k.punkt
			local skad = cel - k.kier * 9 * k.s + V(0, 21 * k.s, 0)
			local kierunek = (cel - skad).Unit
			rekwizyt(fx, GWIAZDKA, function(t)
				local u = t / k.czas
				if u >= 1 then
					return nil, 0
				end
				return doKamery(skad:Lerp(cel, u ^ 1.5), 1.2) * CFrame.Angles(0, 0, t * 7), k.s * (0.75 + 0.45 * u)
			end)
			rekwizyt(fx, OGON, function(t)
				local u = t / k.czas
				if u >= 1 then
					return nil, 0
				end
				local p = skad:Lerp(cel, u ^ 1.5)
				return CFrame.lookAt(p, p + kierunek), k.s * math.min(1, u * 4)
			end)
		end,
		trafienie = function(fx, k)
			local s, p, z = k.s, k.punkt, k.ziemia
			blysk(fx, k.D, GWIAZDA[3], 0.14)
			rdzen(fx, p, GWIAZDA[4], GWIAZDA[1], 2.3 * s, 0.24)
			slupy(fx, z, 9, 3.4 * s, 3.0 * s, 0.75, 0.5, GWIAZDA[4], GWIAZDA[3])
			pierscien(fx, naZiemi(z), GWIAZDA[3], 1 * s, 8 * s, 0.55, 0, 0.75 * s)
			pierscien(fx, naZiemi(z), GWIAZDA[2], 0.8 * s, 6 * s, 0.5, 0.07, 0.5 * s, GLADKI)
			-- cztery małe gwiazdki wyskakują z krateru i spadają
			for i = 1, 4 do
				local kat = i / 4 * PI2 + 0.5
				local v = V(math.cos(kat) * 7, 13 + 2 * (i % 2), math.sin(kat) * 7) * s
				local kierObrotu = if i % 2 == 0 then 9 else -9
				rekwizyt(fx, MALA, function(t)
					if t >= 0.75 then
						return nil, 0
					end
					return doKamery(p + v * t + V(0, -19 * t * t, 0), 0.6) * CFrame.Angles(0, 0, t * kierObrotu), 0.42 * s * (1 - gladko((t - 0.5) / 0.25))
				end)
			end
			odlamki(fx, p, V(0, 0.8, 0), 0.9, { GWIAZDA[1], GWIAZDA[3], GWIAZDA[4] }, 9, 24, 0.6 * s, 0.7, z.Y, true, NEON)
			kurz(fx, z, k.kier, 8, 1.5 * s, 13)
		end,
	}

	------------------------------------------------------------------ pociski
	-- zwinięty potrzask: żelazny krążek z zębami owinięty pnączem, koziołkuje w locie
	function Efekty.POCISKI.potrzask(fx, od: Vector3, do_: Vector3, czas: number, opcje)
		local d = fx:czesc({ Name = "Potrzask", Size = V(1.25, 0.32, 1.25), Color = ZELAZO[2], Material = GLADKI })
		local e = fx:czesc({ Name = "Potrzask", Size = V(1.25, 0.3, 1.25), Color = ZELAZO[1], Material = GLADKI })
		local g = fx:czesc({ Name = "PotrzaskPnacze", Shape = Enum.PartType.Ball, Size = V(0.7, 0.7, 0.7), Color = PNACZE[1], Material = GLADKI })
		fx:trail(d, V(0, 0.3, 0.3), V(0, -0.3, 0.3), PNACZE[1], 0.3, 1)
		opcje.luk = opcje.luk or 1.8
		opcje.wirowanie = 0.35
		return fx.lotPocisku(fx, { { d, CFrame.identity }, { e, CFrame.Angles(0, rad(45), 0) }, { g, CFrame.identity } }, od, do_, czas, opcje)
	end

	-- kula z krążącymi okruchami i dymkiem: ognik klątwy, kula prądu, mroczna kula, iskra gwiazdy
	local function pKula(srodek: Color3, plaszcz: Color3, krazace: Color3, rozmiar: number, dymek)
		return function(fx, od: Vector3, do_: Vector3, czas: number, opcje)
			local g = fx:czesc({ Name = "KulaDrzewka", Shape = Enum.PartType.Ball, Size = Vector3.one * rozmiar, Color = srodek })
			local o = fx:czesc({ Name = "KulaDrzewkaPlaszcz", Shape = Enum.PartType.Ball, Size = Vector3.one * rozmiar * 1.5, Color = plaszcz, Transparency = 0.4 })
			fx:trail(g, V(0, rozmiar * 0.45, 0), V(0, -rozmiar * 0.45, 0), plaszcz, 0.32, 1)
			local krazy = {}
			for i = 1, 5 do
				krazy[i] = wez(fx, "kula", krazace, NEON)
			end
			local wiek, nast = 0, 0
			opcje.wLocie = function(cf: CFrame, u: number, d: number)
				wiek += d
				for i, p in krazy do
					local kat = wiek * 17 + i * 1.257
					p.Size = Vector3.one * rozmiar * 0.34
					p.CFrame = cf * CFrame.new(math.cos(kat) * rozmiar, math.sin(kat) * rozmiar, 0.3)
					p.Transparency = 0
				end
				nast -= d
				if nast <= 0 and u < 0.97 then
					nast = 0.035
					kleby(fx, { { poz = (cf * CFrame.new(r(-0.3, 0.3), r(-0.3, 0.3), rozmiar)).Position, v = V(r(-1, 1), r(0, 1.5), r(-1, 1)), r = rozmiar * r(0.3, 0.5), zycie = r(0.3, 0.45), paleta = dymek } }, 2, 1)
				end
			end
			opcje.poLocie = function()
				for _, p in krazy do
					oddaj(fx, "kula", p)
				end
				table.clear(krazy)
			end
			return fx.lotPocisku(fx, { { g, CFrame.identity }, { o, CFrame.identity } }, od, do_, czas, opcje)
		end
	end
	Efekty.POCISKI.ognik_klatwy = pKula(JAD[2], DYM[2], DYM[1], 0.95, DYM)
	Efekty.POCISKI.kula_pradu = pKula(PIORUN[1], PIORUN[3], PIORUN[2], 0.8, { PIORUN[2], PIORUN[3] })
	Efekty.POCISKI.mroczna_kula = pKula(KOSMOS[4], KOSMOS[2], KOSMOS[1], 1.0, { KOSMOS[2], KOSMOS[3], KOSMOS[4] })
	Efekty.POCISKI.iskra_gwiazdy = pKula(GWIAZDA[1], GWIAZDA[4], GWIAZDA[3], 0.6, { GWIAZDA[3], GWIAZDA[4] })
end

function M.zarejestruj(Efekty, ScenkiWalki)
	zbuduj(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
