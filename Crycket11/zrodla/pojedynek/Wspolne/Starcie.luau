--!native
--!optimize 2
-- STARCIE EKRANÓW (prośba Pawła z 24.12.2026): skośna plansza strzelca i skośna plansza bramkarza, barwy ze StylAtaku i StylObrony,
-- zderzają się na środku i przepychają. Każda ma siłę; krawędź stoi tam, gdzie wypada stosunek sił. Komu siła spadnie do zera, tego plansza pęka.
-- Wszystko stoi w układzie kamery: x i y w połowach wysokości kadru, d = odległość. Strona `s`: −1 strzelec (lewo), +1 bramkarz (prawo).
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local S = require(script.Parent.Siatki)
local Kot = require(script.Parent.Kot)
local Czas = require(script.Parent.Czas)
local Napisy = require(script.Parent.Napisy)
local gladko, udzial, wyjscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.mix, L.los, L.klucze
local Smuga, E = L.Smuga, S.E
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, exp, pi, rad, max, min, abs = math.sin, math.cos, math.exp, math.pi, math.rad, math.max, math.min, math.abs
local TAU = 2 * pi
local BIEL = RGB(255, 255, 255)
local W = {}
W.__index = W
local WZDLUZ = V3(0.265, 0.964, 0).Unit -- kierunek krawędzi w górę
local SKOS = WZDLUZ.X / WZDLUZ.Y
local KAT = math.atan2(WZDLUZ.Y, WZDLUZ.X)
local SZER = 4.3
local DN = 1.3 -- odległość napisów
local GOL, S1, S2, ZD, WALKA, LICZ, BOJ, PEK = Czas.GOL, Czas.S1, Czas.S2, Czas.ZD, Czas.WALKA, Czas.LICZ, Czas.BOJ, Czas.PEK
local PRZ = if GOL then 1 else -1 -- strona przegranego
local KON, KR0 = PEK - 0.30 * (PEK - BOJ) / 3, 1.15 -- od tej chwili przegrany ma zero; gdzie wtedy stoi krawędź

-- barwy stron: pasy planszy (od krawędzi w głąb, ostatni sięga SZER), linie, słońce, kręgi, napisy (lico góra i dół, obwódka góra i dół, tło)
local STYL = { [-1] = require(script.Parent.StylAtaku), [1] = require(script.Parent.StylObrony) }

---------------------------------------------------------------- siły: start to prawdziwa siła gracza i bramkarza; spadają zrywami, ostatni zryw kończy
-- Przegrany schodzi do zera, a zwycięzcy zostaje to, o ile był silniejszy. Kolumny: czas od BOJ, ile zostało przegranemu (1 → 0), ile drogi zrobił zwycięzca (0 → 1).
local PRZEGRYWA = { { 0, 1 }, { 0.35, 0.988 }, { 0.85, 0.949 }, { 1.30, 0.92 }, { 1.72, 0.638 }, { 2.08, 0.447 }, { 2.26, 0.418 }, { 2.46, 0.199 }, { 2.62, 0 } }
local WYGRYWA = { { 0, 0 }, { 0.35, 0.138 }, { 0.85, 0.590 }, { 1.30, 0.705 }, { 1.72, 0.752 }, { 2.08, 0.784 }, { 2.38, 0.915 }, { 2.71, 0.973 }, { 3.0, 1 } }
local TS = 3.0 / (PEK - BOJ) -- zwykły strzał kontra zwykły bramkarz: te same krzywe w ułamku sekundy
local START, KONIEC, SZERTXT = { [-1] = 0, [1] = 0 }, { [-1] = 0, [1] = 0 }, nil
function W.sily(a, o) -- bez liczb: moc ze stylu (podgląd)
	START[-1], START[1] = max(1, a or STYL[-1].moc), max(1, o or STYL[1].moc)
	local wy, prz = START[-PRZ], START[PRZ]
	KONIEC[PRZ], KONIEC[-PRZ] = 0, if wy >= prz then max(1, wy - prz) else 0.339 * wy
	SZERTXT = nil
end
W.sily()
W.ZRYWY = { BOJ + 0.55 / TS, BOJ + 1.52 / TS, BOJ + 2.45 / TS } -- chwile, w których ktoś pcha najmocniej
local function sila(s, t)
	local e = (t - BOJ) * TS
	if s == PRZ then return max(0, START[s] * klucze(PRZEGRYWA, e, 2)) end
	return mix(START[s], KONIEC[s], math.clamp(klucze(WYGRYWA, e, 2), 0, 1))
end
W.sila = sila

local function ekran()
	if W.ASP then return W.ASP end
	local e = workspace.CurrentCamera.ViewportSize
	return math.clamp(e.X / max(1, e.Y), 1.5, 2.3)
end
local ZDERZ = { { ZD, 0.35 }, { ZD + 0.10, -0.13 }, { ZD + 0.25, 0.06 }, { ZD + 0.40, -0.03 }, { ZD + 0.55, 0 }, { BOJ + 0.1, 0 } }
-- krawędzie obu plansz; przed zderzeniem i po pęknięciu to dwie różne liczby
local function krawedzie(t, asp)
	local ks = asp / 1.78
	local poza = asp + 0.75
	local wspolna
	if t >= ZD then
		local a, b = sila(-1, t), sila(1, t)
		local r = (a - b) / max(1, a + b)
		local e = KR0 * math.tanh(3 * r) / math.tanh(3)
		e = mix(klucze(ZDERZ, t, 2), e, gladko(BOJ - 0.1, BOJ + 0.25, t))
		local walka = gladko(ZD + 0.3, WALKA + 0.1, t) * (1 - gladko(PEK, PEK + 0.1, t))
		e += walka * (0.013 * sin(t * 41) + 0.009 * sin(t * 67 + 1))
		for i, z in W.ZRYWY do
			local q = t - z
			if q > 0 then e += 0.05 * exp(-9 * q) * sin(33 * q) * (if i == 2 then -PRZ else PRZ) end
		end
		wspolna = e * ks
	end
	local A = if t < ZD then mix(-poza, 0.35 * ks, wyjscie(udzial(S1, S1 + 0.32, t), 4)) else wspolna
	local B = if t < ZD then mix(poza, 0.35 * ks, udzial(S2, ZD, t) ^ 1.7) else wspolna
	if t > PEK then -- zwycięska plansza wraca na swoją stronę
		local x = gladko(PEK + 0.10, PEK + 0.56, t)
		if GOL then A = mix(A, -poza, x) else B = mix(B, poza, x) end
	end
	return A, B
end
W.krawedzie = krawedzie
W.ASP = nil -- próba innych proporcji ekranu
function W.zakryte(t) return not W.GRA and t > ZD + 0.02 and t < PEK end -- plansze zasłaniają całą scenę

-- NA BOISKU (prośba Pawła z 24.12.2026: nic nie otwiera nowego ekranu): W.GRA = true. Plansze są wąskie i wjeżdżają na widok gry z boków,
-- a między nimi cały czas widać boisko. Najpierw strzelec (zamach), potem bramkarz (lot piłki), na końcu obaj naraz: siła na planszach, siłowanie na boisku.
W.GRA = true
local BL = 0.5 -- plansze i portrety stoją dwa razy bliżej kamery i są dwa razy mniejsze: wyglądają tak samo, a nic z boiska przed nie nie wchodzi
local WEJ = { [-1] = { 0.62, 2.70 }, [1] = { 3.20, 4.80 } } -- zapowiedź: wjazd i zjazd
local WALKA_OD = { [-1] = 5.20, [1] = 5.34 } -- wjazd na starcie
if Czas.SZYBKO then WEJ, WALKA_OD = { [-1] = { 99, 99 }, [1] = { 99, 99 } }, { [-1] = 0.08, [1] = 0.55 } end -- bez zapowiedzi: od razu plansze z liczbami
local SZW, PRZERWA, ZASIEG = 0.70, 0.40, 0.17 -- szerokość zapowiedzi, pół przerwy w starciu i jej największe przesunięcie (w połowach szerokości kadru)
-- krawędź i czas od wjazdu; nil, gdy planszy nie ma
local function naBoisku(s, t, asp)
	local z = WEJ[s]
	if t < WALKA_OD[s] then
		if t <= z[1] or t >= z[2] + 0.30 then return nil end
		local w = t - z[1]
		local ile = mix(-0.75, SZW * asp + 0.02 * w, wyjscie(udzial(0, 0.30, w), 4))
		ile = mix(ile, -0.75, udzial(z[2], z[2] + 0.30, t) ^ 2)
		return s * (asp - ile), w, 1
	end
	if t > PEK + 0.60 then return nil end
	local a, b = sila(-1, t), sila(1, t)
	local r = (a - b) / max(1, a + b)
	local e = ZASIEG * asp * math.tanh(3 * r) / math.tanh(3) * gladko(BOJ - 0.1, BOJ + 0.25 / TS, t)
	e += gladko(BOJ - 0.4, BOJ, t) * (0.010 * sin(t * 41) + 0.007 * sin(t * 67 + 1))
	for i, zr in W.ZRYWY do
		local q = t - zr
		if q > 0 then e += 0.07 * exp(-9 * q) * sin(33 * q) * (if i == 2 then -PRZ else PRZ) end
	end
	e += s * PRZERWA * asp
	local w = t - WALKA_OD[s]
	local q = max(0, w - 0.28)
	e += s * (0.75 + asp * (1 - PRZERWA)) * (1 - wyjscie(udzial(0, 0.28, w), 3)) - s * 0.10 * exp(-11 * q) * sin(30 * q)
	if t > PEK then e = mix(e, s * (asp + 0.75), gladko(PEK + 0.10, PEK + 0.56, t)) end
	return e, w + 3, 2 -- +3: twarz i oczy są już otwarte
end

---------------------------------------------------------------- siatki
local function siatka(r, f)
	local em = L.siatka()
	L.naroza(em, r)
	f(em)
	local m = L.czesc(em, Enum.Material.Neon, 0.02)
	m.DoubleSided = true
	return m
end
local function troj(em, a, b, c, ka, kb, kc)
	em:SetFaceColors(em:AddTriangle(em:AddVertex(a), em:AddVertex(b), em:AddVertex(c)), { ka, kb, kc })
end
local function czworo(em, a, b, c, d, ka, kb, kc, kd)
	troj(em, a, b, c, ka, kb, kc)
	troj(em, a, c, d, ka, kc, kd)
end
-- Układ planszy: x wzdłuż krawędzi (w górę), y w głąb strzelca (dodatnie) albo bramkarza (ujemne).
local function plansza(s)
	return siatka(4.6, function(em)
		local pasy = STYL[s].pasy
		for i = 1, #pasy - 1 do
			local a, b = pasy[i], pasy[i + 1]
			local ka, kb = em:AddColor(E(a[2]), 1), em:AddColor(E(b[2]), 1)
			czworo(em, V3(-2.6, -s * a[1], 0), V3(2.6, -s * a[1], 0), V3(2.6, -s * b[1], 0), V3(-2.6, -s * b[1], 0), ka, ka, kb, kb)
		end
	end)
end
local OKRES = 4
local function pedy(s, n, ziarno, grub, krycie) -- linie pędu wzdłuż krawędzi; wzór powtarza się co OKRES
	return siatka(7, function(em)
		for i = 1, n do
			local a, b, c, d = los(i, ziarno), los(i, ziarno + 1), los(i, ziarno + 2), los(i, ziarno + 3)
			local h, dl = grub * (0.35 + c * c), 0.7 + 1.6 * d
			local y = -s * (0.06 + b * (3.2 - 0.2))
			local z, k = em:AddColor(E(STYL[s].linie[i % 4 + 1]), 0), em:AddColor(E(STYL[s].linie[i % 4 + 1]), krycie * (0.4 + 0.6 * a))
			for p = -1, 1 do
				local x = (a + p - 0.5) * OKRES
				local gl, og = V3(x + dl * 0.3, y, 0), V3(x - dl, y, 0)
				troj(em, gl, V3(x, y - h, 0), V3(x, y + h, 0), z, k, k)
				troj(em, V3(x, y - h, 0), og, V3(x, y + h, 0), k, z, k)
			end
		end
	end)
end
-- jedna siatka z trzema warstwami: lico, obwódka, ciemne tło; `wybor` zostawia tylko część trójkątów (odłamki zera)
local function napis(id, styl, wybor)
	local d = Napisy[id]
	local p = STYL[styl].pismo
	return siatka(max(d.szer / 2 + 0.2, 0.9), function(em)
		for i = 3, 1, -1 do
			local war = d.warstwy[i]
			local v, k = {}, {}
			for j = 1, #war[1], 2 do
				local x, y = war[1][j] / 1000, war[1][j + 1] / 1000
				local q = (j + 1) / 2
				v[q] = V3(x, y, -0.02 * (i - 1))
				local c = if i == 1 then p[1]:Lerp(p[2], gladko(0.10, -0.45, y)) elseif i == 2 then p[3]:Lerp(p[4], gladko(0.42, -0.42, y)) else p[5]
				k[q] = em:AddColor(E(c), 1)
			end
			for j = 1, #war[2], 3 do
				local a, b, c = war[2][j], war[2][j + 1], war[2][j + 2]
				if not wybor or wybor((v[a] + v[b] + v[c]) / 3) then troj(em, v[a], v[b], v[c], k[a], k[b], k[c]) end
			end
		end
	end)
end

-- Pas zapowiedzi: ta sama plansza przycięta do wąskiego paska. Początek układu w środku ścięcia, x w prawo, y w górę.
local PAS = 0.18 -- połowa wysokości pasa
local function pas(s)
	return siatka(4.6, function(em)
		local st = STYL[s]
		local function X(q, y) return s * q + y * SKOS end -- q: odległość od ścięcia w głąb swojej strony
		local function plat(q0, q1, y0, y1, z, k0, k1)
			czworo(em, V3(X(q0, y0), y0, z), V3(X(q0, y1), y1, z), V3(X(q1, y1), y1, z), V3(X(q1, y0), y0, z), k0, k0, k1, k1)
		end
		for i = 1, #st.pasy - 1 do
			local a, b = st.pasy[i], st.pasy[i + 1]
			plat(a[1], b[1], -PAS, PAS, 0, em:AddColor(E(a[2]), 1), em:AddColor(E(b[2]), 1))
		end
		local brzeg, jasny = em:AddColor(E(st.pismo[3]), 1), em:AddColor(E(st.pismo[1]), 1)
		plat(0, SZER, PAS, PAS + 0.014, 0, brzeg, brzeg)
		plat(0, SZER, -PAS - 0.014, -PAS, 0, brzeg, brzeg)
		plat(-0.075, -0.045, -PAS - 0.014, PAS + 0.014, 0, brzeg, brzeg) -- cienkie cięcie przed pasem
		plat(-0.012, 0.012, -PAS - 0.014, PAS + 0.014, 0.02, jasny, jasny)
		for i = 1, 46 do -- linie pędu równoległe do ścięcia, jak na planszy
			local q, c, d = 0.05 + 3.4 * los(i, 31 + s), los(i, 33 + s), los(i, 35 + s)
			local y0 = -PAS + 2 * PAS * 0.7 * c
			local kol = E(st.linie[i % 4 + 1])
			local k = em:AddColor(kol, 0.30 + 0.25 * d)
			plat(q, q + 0.006 + 0.014 * d * d, y0, min(PAS, y0 + PAS * (0.5 + 1.2 * d)), 0.02, k, k)
		end
	end)
end

local ZNAKI = { "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", ".", "K", "M", "B", "T" }
local ILE = { ["."] = 1, K = 1, M = 1, B = 1, T = 1 } -- cyfra może się powtórzyć cztery razy
local function idZnaku(z) return if z == "." then "CKROPKA" else "C" .. z end
-- D-252: ten sam zapis co wspolne/Liczby.luau (od 10 000 litera i najwyżej cztery cyfry, ucięte w dół), więc plansza i ekran gry pokazują to samo.
-- W czasie odliczania zera na końcu zostają („12.00K”), żeby liczba nie skakała na boki.
local LITERY = { "K", "M", "B", "T" }
local function tekst(n, stoi)
	n = math.floor(n + 1e-6)
	if n < 10000 then return tostring(n) end
	local r = 1
	while r < 4 and n >= 10 ^ ((r + 1) * 3) do r += 1 end
	local v = n / 10 ^ (r * 3)
	local m = if v >= 1000 then 0 elseif v >= 100 then 1 elseif v >= 10 then 2 else 3
	local w = string.format("%." .. m .. "f", min(math.floor(v * 10 ^ m + 1e-9) / 10 ^ m, if m > 0 then 10 ^ (4 - m) - 10 ^ -m else math.huge))
	if stoi and m > 0 then w = (w:gsub("0+$", "")):gsub("%.$", "") end
	return w .. LITERY[r]
end
W.tekst = tekst
local function szerokosc(txt)
	local w = 0
	for i = 1, #txt do w += Napisy[idZnaku(txt:sub(i, i))].kr end
	return w
end

function W.nowe(dom, kotA, kotB, kam)
	local s = setmetatable({}, W)
	local g = Instance.new("Folder")
	g.Name = "Starcie"
	s.g, s.dom = g, dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "KotwicaStarcia", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, g
	local function daj(m, nazwa, gdzie)
		m.Name, m.Transparency, m.Parent = nazwa, 1, gdzie or g
		return { m = m, b = m.Size }
	end
	s.st = {}
	for _, z in { -1, 1 } do
		local b = { styl = STYL[z] }
		local kto = if z < 0 then "Strzelca" else "Bramkarza"
		b.plansza = daj(plansza(z), "Plansza" .. kto)
		b.ped = { daj(pedy(z, 84, 11 + z, 0.012, 0.50), "Ped1" .. kto), daj(pedy(z, 36, 23 + z, 0.028, 0.55), "Ped2" .. kto) }
		b.slonce = daj(siatka(1.2, function(em)
			local c = b.styl.slonce
			local k0, k1, kz = em:AddColor(E(c[1]), 1), em:AddColor(E(c[2]), 1), em:AddColor(E(c[2]), 0)
			local function p(i, r) return V3(cos(i / 90 * TAU) * r, 0, sin(i / 90 * TAU) * r) end
			for i = 0, 89 do
				troj(em, V3(0, 0, 0), p(i, 0.7), p(i + 1, 0.7), k0, k0, k0)
				czworo(em, p(i, 0.7), p(i, 1), p(i + 1, 1), p(i + 1, 0.7), k0, k1, k1, k0)
				czworo(em, p(i, 1), p(i, 1.012), p(i + 1, 1.012), p(i + 1, 1), k1, kz, kz, k1)
			end
		end), "Slonce" .. kto)
		local ob = b.styl.obrecz or function(nr) return S.obrecz(b.styl.krag[nr], if nr == 1 then 0.07 else 0.035, if nr == 1 then 0.6 else 0.8) end
		b.enso = { daj(ob(1), "Enso1" .. kto), daj(ob(2), "Enso2" .. kto) }
		local f = Instance.new("Folder")
		f.Name, f.Parent = "Portret" .. kto, g
		b.portret, b.fp = Kot.nowy(f, if W.GRA then BL else 1, if z < 0 then kotA else kotB), f
		local l = if z < 0 then "A" else "B"
		b.znaki = {} -- zwykła gra nie ma pionowych znaków ani czytania
		for i = 1, if Napisy[l .. 1] then 4 else 0 do b.znaki[i] = daj(napis(l .. i, z), "Znak" .. l .. i) end
		b.kana = if Napisy[l .. "KANA"] then daj(napis(l .. "KANA", z), "Kana" .. l) else nil
		b.n1, b.n2 = daj(napis(l .. "_N1", z), "Nazwa1" .. l), daj(napis(l .. "_N2", z), "Nazwa2" .. l)
		b.sz = { if b.kana then Napisy[l .. "KANA"].szer else 1, Napisy[l .. "_N1"].szer, Napisy[l .. "_N2"].szer }
		b.podpis = daj(napis(if z < 0 then "ATAK" else "OBRONA", z), "Podpis" .. l)
		b.cyfry = {} -- tyle sztuk każdego znaku, ile może stać w jednej liczbie
		for _, zn in ZNAKI do
			local wz = napis(idZnaku(zn), z)
			b.cyfry[zn] = {}
			for p = 1, ILE[zn] or 4 do b.cyfry[zn][p] = daj(if p == 1 then wz else wz:Clone(), "Cyfra" .. l .. p .. "_" .. zn) end
		end
		b.znikaja = { b.ped[1], b.ped[2], b.slonce, b.enso[1], b.enso[2], b.n1, b.n2, b.podpis } -- gaszone razem z planszą
		if b.kana then table.insert(b.znikaja, b.kana) end
		for _, n in b.znaki do table.insert(b.znikaja, n) end
		b.blysk = {}
		for i = 1, 5 do b.blysk[i] = Smuga.nowa(o, b.styl.sw, b.styl.sw, 0, true, 1.2) end -- znaki i liczba
		b.oczy = { Smuga.nowa(o, b.styl.sw, b.styl.sw, 0.1, false, 1.4), Smuga.nowa(o, b.styl.sw, b.styl.sw, 0.1, false, 1.4), Smuga.nowa(o, RGB(255, 246, 220), b.styl.sw, 0.12, false, 1.5), Smuga.nowa(o, RGB(255, 246, 220), b.styl.sw, 0.12, false, 1.5) }
		b.podkr = { Smuga.nowa(o, b.styl.sw, b.styl.pismo[4], 0, false, 1.3), Smuga.nowa(o, RGB(255, 250, 230), b.styl.sw, 0.05, false, 1.5) }
		b.lampa = L.zaczep(o)
		b.sw = Instance.new("PointLight")
		b.sw.Color, b.sw.Shadows, b.sw.Range, b.sw.Brightness, b.sw.Parent = RGB(255, 230, 204), false, 8, 0, b.lampa
		s.st[z] = b
	end
	-- ZAPOWIEDŹ (prośba Pawła z 24.12.2026: napis także przy odpaleniu animacji bramkarza): te same litery i słońce na wąskim pasie
	local zp = Instance.new("Folder")
	zp.Name = "Zapowiedz"
	local oz = o:Clone()
	oz.Name, oz.Parent = "KotwicaZapowiedzi", zp
	s.zp, s.zap = zp, {}
	for _, z in if W.GRA then {} else { -1, 1 } do -- na boisku zapowiedzią jest cała plansza
		local b, l = s.st[z], if z < 0 then "A" else "B"
		local function kopia(x, nazwa) return daj(x.m:Clone(), nazwa .. l, zp) end
		s.zap[z] = {
			pas = daj(pas(z), "Pas" .. l, zp), n1 = kopia(b.n1, "PasNazwa1"), n2 = kopia(b.n2, "PasNazwa2"), kana = kopia(b.kana, "PasKana"),
			znak = kopia(b.znaki[b.styl.godlo], "PasZnak"), slonce = kopia(b.slonce, "PasSlonce"), sz = b.sz,
			sw = Smuga.nowa(oz, b.styl.sw, b.styl.sw, 0, false, 1.4), blysk = Smuga.nowa(oz, b.styl.sw, b.styl.sw, 0, true, 1.2),
		}
	end
	-- krawędź: pasy światła, łuki, skrawki tektury, różowe kłaczki w lewo i kawałki taśmy w prawo
	local ka, kb = STYL[-1].krawedz, STYL[1].krawedz
	s.kraw = { Smuga.nowa(o, ka[1], ka[2], 0, false, 1.3), Smuga.nowa(o, kb[1], kb[2], 0.1, false, 1.4), Smuga.nowa(o, RGB(255, 250, 246), RGB(255, 250, 246), 0.2, false, 2) }
	s.gora = { Smuga.nowa(o, kb[1]:Lerp(BIEL, 0.4), kb[2], 0.2, true, 1.4), Smuga.nowa(o, ka[1], ka[1], 0.1, true, 1.2) }
	s.calosc = Smuga.nowa(o, RGB(255, 236, 200), RGB(255, 236, 200), 0.3, true, 1.6)
	s.luki, s.iskry, s.odpr, s.para = {}, {}, {}, {}
	if not W.GRA then -- osobna scena (dawny układ): łuki, iskry i kłęby na wspólnej krawędzi; na boisku plansze się nie stykają
	local siec = L.Siec.nowa(60, (kam * CF(0, 0, -3)).Position)
	for i = 1, 6 do s.luki[i] = siec:piorun(14, E(if i % 2 == 0 then STYL[-1].luk else STYL[1].luk), E(RGB(255, 252, 236)), false) end
	siec:gotowe("LukiKrawedzi", g)
	local da, db = STYL[-1].krople, STYL[1].krople
	local wz = { S.kropla(db[1], db[2]), S.kropla(da[1], da[2]), S.kropla(db[3], db[4]), S.kropla(da[3], da[4]) } -- parzyste iskry lecą w prawo
	for i = 1, 44 do s.iskry[i] = daj(wz[i % 4 + 1]:Clone(), "Iskra" .. i) end
	for i = 1, 30 do s.odpr[i] = daj(wz[i % 4 + 1]:Clone(), "Odprysk" .. i) end
	for _, w in wz do w:Destroy() end
	-- drobiny wypychane z krawędzi (skrawki tektury, kłęby pary…): parzyste lecą w prawo, więc należą do obrony
	local fa, fb = STYL[-1].drobina or STYL[1].drobina, STYL[1].drobina or STYL[-1].drobina
	local kl = if fa then { fa(3), fb(8) } else {}
	for i = 1, if fa then 14 else 0 do s.para[i] = daj(kl[2 - i % 2]:Clone(), "Drobina" .. i) end
	for _, w in kl do w:Destroy() end
	end

	-- plansza przegranego: najpierw zalewa ją światło, potem pęka na kawałki razem z zerem
	local z = Instance.new("Folder")
	z.Name = "Pekniecie"
	s.z = z
	local st = STYL[PRZ]
	s.zasl = daj(siatka(3, function(em)
		local a, b = em:AddColor(E(st.blysk[1]), 1), em:AddColor(E(st.blysk[2]), 1)
		czworo(em, V3(-1.9, 0, 0), V3(1.9, 0, 0), V3(1.9, -PRZ, 0), V3(-1.9, -PRZ, 0), a, a, b, b)
	end), "Zaslona", z)
	s.kaw = {}
	local NX, NY, DX, DY = 8, 4, 2.6, 1.9
	local function wezel(i, j)
		local x, y = (i / NX - 0.5) * DX, j / NY * DY
		if i > 0 and i < NX then x += (los(i * 9 + j, 201) - 0.5) * 0.22 end
		if j > 0 and j < NY then y += (los(i * 9 + j, 202) - 0.5) * 0.30 end
		return V3(x, -PRZ * y, 0)
	end
	local function barwa(q)
		local p = st.pasy
		for i = 2, #p do if q <= p[i][1] then return p[i - 1][2]:Lerp(p[i][2], (q - p[i - 1][1]) / (p[i][1] - p[i - 1][1])) end end
		return p[#p][2]
	end
	for i = 0, NX - 1 do
		for j = 0, NY - 1 do
			local a, b, c, d = wezel(i, j), wezel(i + 1, j), wezel(i + 1, j + 1), wezel(i, j + 1)
			for _, t in if (i + j) % 2 == 0 then { { a, b, c }, { a, c, d } } else { { a, b, d }, { b, c, d } } do
				local sr = (t[1] + t[2] + t[3]) / 3
				local nr = #s.kaw + 1
				local ton = 0.86 + 0.20 * los(nr, 203)
				s.kaw[nr] = { sr = sr, x = daj(siatka(0.9, function(em)
					local bi = em:AddColor(E(st.blysk[2]:Lerp(st.blysk[1], 0.4)), 1)
					local w, k = {}, {}
					for q = 1, 3 do
						w[q] = (t[q] - sr) * 0.91
						local kol = barwa(abs(t[q].Y) + 0.10)
						k[q] = em:AddColor(E(Color3.new(min(1, kol.R * ton), min(1, kol.G * ton), min(1, kol.B * ton))), 1)
					end
					troj(em, w[1], w[2], w[3], k[1], k[2], k[3])
					for q = 1, 3 do
						local q2 = q % 3 + 1
						czworo(em, t[q] - sr, t[q2] - sr, w[q2], w[q], bi, bi, bi, bi)
					end
				end), "Kawalek" .. nr, z) }
			end
		end
	end
	s.zero = {}
	for q = 1, 7 do
		s.zero[q] = daj(napis("C0", PRZ, function(p) return math.floor((math.atan2(p.Y, p.X) / TAU % 1) * 7) % 7 + 1 == q end), "Zero" .. q, z)
	end
	-- wynik: jeden wielki napis nad boiskiem
	local w = Instance.new("Folder")
	w.Name = "Wynik"
	s.w = w
	s.wynik = daj(napis(if GOL then "GOL" else "OBRONIONE", if GOL then -1 else 1), "Wynik", w)
	s.wszer = Napisy[if GOL then "GOL" else "OBRONIONE"].szer
	return s
end

---------------------------------------------------------------- jedna chwila
local ZN0 = { [-1] = S1 + 0.50, [1] = S2 + 0.52 } -- kiedy uderza pierwszy znak
local NAZ = { [-1] = S1 + 0.92, [1] = S2 + 0.90 }
local function wbicie(t0, t) -- skala przy wbijaniu się napisu: z wielkiej do 1 z odbiciem; 0 = jeszcze go nie ma
	local x = udzial(t0 - 0.13, t0, t)
	if x <= 0 then return 0, 0 end
	local e = max(0, t - t0)
	return (1 + 2.2 * (1 - x) ^ 1.6) * (1 + 0.16 * exp(-13 * e) * sin(40 * e)), min(1, x * 1.6)
end

-- Pas z nazwą umiejętności przy starcie każdej animacji: strzelec u góry z lewej, bramkarz na dole z prawej (piłka, kopnięcie i posąg zostają odkryte).
function W:_zapowiedz(t, C, tg)
	local jest = (t > Czas.NS and t < Czas.NSK + 0.26) or (t > Czas.NB and t < Czas.NBK + 0.26)
	jest = jest and not W.GRA -- na boisku zapowiedzią jest cała plansza
	self.zp.Parent = if jest then self.dom else nil
	if not jest then return end
	local asp = ekran()
	local u = tg * DN
	for _, s in { -1, 1 } do
		local b = self.zap[s]
		local t0, t1 = if s < 0 then Czas.NS else Czas.NB, if s < 0 then Czas.NSK else Czas.NBK
		local w = t - t0
		if w <= 0 or t >= t1 + 0.26 then
			for _, x in { b.pas, b.n1, b.n2, b.kana, b.znak, b.slonce } do x.m.Transparency = 1 end
			b.sw:schowaj()
			b.blysk:schowaj()
			continue
		end
		local function N(x, y, d, kat) return C * CF(x * tg * d, y * tg * d, -d) * CFrame.Angles(0, 0, rad(kat or 0)) end
		local function poloz(n, x, y, h, kat)
			n.m.Transparency = 0
			n.m.Size, n.m.CFrame = V3(n.b.X * h * u, n.b.Y * h * u, n.b.Z * 0.3), N(x, y, DN, kat)
		end
		local zjazd = udzial(t1, t1 + 0.26, t) ^ 2.2
		local dryf = -s * 0.05 * w -- powoli sunie dalej, żeby nie stanął jak naklejka
		local function od(op, sila) return s * (3.6 * sila * (1 - wyjscie(udzial(op, op + 0.26, w), 4)) + 3.8 * zjazd) + dryf end
		local caly = b.sz[2] + 0.40 + b.sz[3]
		local h = min(0.185, asp / caly)
		local y0 = if s < 0 then 0.70 else -0.79
		local zew = s * (asp - 0.34) -- godło: słońce ze znakiem przy zewnętrznym brzegu
		local wew = zew - s * (0.30 + caly * h) -- wewnętrzny koniec nazwy
		local f = tg * (DN + 0.06)
		local xp = wew - s * 0.13 + od(0, 1)
		b.pas.m.Transparency = 0
		b.pas.m.Size, b.pas.m.CFrame = V3(b.pas.b.X * f, b.pas.b.Y * f, b.pas.b.Z * 0.3), N(xp, y0, DN + 0.06)
		local v = C:VectorToWorldSpace(WZDLUZ) * ((PAS + 0.03) / WZDLUZ.Y * f)
		local m = N(xp, y0, DN + 0.05).Position
		b.sw:pokaz(m - v, m + v, 0.075 * f, 0.075 * f, 0.8, 0.8)
		local lewy = (if s < 0 then zew + 0.30 else wew) + od(0.05, 1.15)
		poloz(b.n1, lewy + b.sz[2] * h / 2, y0 - 0.040, h)
		poloz(b.n2, lewy + (b.sz[2] + 0.40 + b.sz[3] / 2) * h, y0 - 0.040, h)
		poloz(b.kana, lewy + caly * h / 2, y0 + 0.118, min(0.078, 1.25 / b.sz[1]))
		-- godło wbija się, gdy pas już stoi
		local sk, kr = wbicie(t0 + 0.30, t)
		local xz = zew + od(0, 1)
		poloz(b.znak, xz, y0, max(0.01, sk * 0.27), -5 * s - 20 * max(0, sk - 1))
		b.znak.m.Transparency = 1 - kr
		local r = 0.205 * wyjscie(udzial(0.12, 0.34, w), 3) * tg * (DN + 0.03)
		b.slonce.m.Transparency = if r < 0.002 then 1 else 0
		b.slonce.m.Size, b.slonce.m.CFrame = b.slonce.b * max(0.002, r), N(xz, y0, DN + 0.03) * CFrame.Angles(pi / 2, 0, 0)
		b.blysk:dysk(N(xz, y0, DN - 0.05).Position, C.RightVector, 0.5 * u, if w < 0.30 then 0 else 0.7 * exp(-7 * (w - 0.30)))
	end
end

-- Zwraca układ dla ognistej łapy i łapy z wody: gdzie stoją na planszach (init rysuje je tymi samymi siatkami co na boisku).
function W:ustaw(t, C, tg)
	local asp = ekran()
	local gA, wA, fA = naBoisku(-1, t, asp)
	local gB, wB, fB = naBoisku(1, t, asp)
	local widac = t > S1 and t < PEK + 0.60
	if W.GRA then widac = gA ~= nil or gB ~= nil end
	self.g.Parent = if widac then self.dom else nil
	local peka = t > PEK - 0.10 and t < PEK + 0.95
	self.z.Parent = if peka then self.dom else nil
	self:_wynik(t, C, tg)
	self:_zapowiedz(t, C, tg)
	if not (widac or peka) then return nil end

	local ks = asp / 1.78
	local eA, eB
	if W.GRA then eA, eB = gA or -(asp + 0.75), gB or asp + 0.75 else eA, eB = krawedzie(t, asp) end
	-- drżenie całego obrazu: zderzenia, wbijane znaki, zrywy i pęknięcie
	local dx, dy = 0, 0
	local function wstrzas(t0, sila)
		local e = t - t0
		if e > 0 and e < 1 then
			dx += sila * 0.6 * exp(-11 * e) * sin(47 * e + t0)
			dy -= sila * exp(-11 * e) * sin(52 * e)
		end
	end
	if W.GRA then
		for _, s in { -1, 1 } do
			for i = 0, 3 do wstrzas(WEJ[s][1] + 0.42 + 0.08 * i, 0.016) end
			wstrzas(WALKA_OD[s] + 0.26, 0.045)
		end
	else
		for _, s in { -1, 1 } do for i = 0, 3 do wstrzas(ZN0[s] + 0.10 * i, 0.022) end end
		wstrzas(ZD, 0.055)
		wstrzas(WALKA, 0.045)
	end
	wstrzas(LICZ, 0.030)
	wstrzas(LICZ + 0.15, 0.030)
	for _, z in self.ZRYWY do wstrzas(z, 0.045) end
	wstrzas(PEK, 0.075)
	local function P(x, y, d) return V3((x + dx) * tg * d, (y + dy) * tg * d, -d) end
	local function M(x, y, d) return C * P(x, y, d) end
	if peka then self:_peka(t, C, tg, if PRZ < 0 then eB else eA, asp, dx, dy) end
	local uk = { M = M, P = P, ks = ks, asp = asp }
	if not widac then return uk end
	local prawo = C.RightVector
	local walka = gladko(WALKA, BOJ, t)
	local zryw = 0
	for _, z in self.ZRYWY do if t > z - 0.05 then zryw = max(zryw, gladko(z - 0.05, z, t) * exp(-6 * max(0, t - z))) end end
	uk.eA, uk.eB, uk.walka, uk.zryw = eA, eB, walka, zryw

	for _, s in { -1, 1 } do
		local b = self.st[s]
		local e = if s < 0 then eA else eB
		local jest = (if s < 0 then t > S1 else t > S2) and not (s == PRZ and t >= PEK)
		local w = t - (if s < 0 then S1 else S2)
		local znT, nazT = ZN0[s], NAZ[s]
		local faza = 0 -- 0 osobna scena; na boisku: 1 zapowiedź, 2 starcie
		if W.GRA then
			local g, od, f = if s < 0 then gA else gB, if s < 0 then wA else wB, if s < 0 then fA else fB
			jest = g ~= nil and not (s == PRZ and t >= PEK)
			w, faza = od or 0, f or 1
			znT = if faza == 1 then WEJ[s][1] + 0.42 else -9
			nazT = if faza == 1 then WEJ[s][1] + 0.34 else -9
		end
		local function PL(d) return C * CF(P(e, 0, d)) * CFrame.Angles(0, 0, KAT) end
		-- 1. plansza i linie pędu
		b.plansza.m.Transparency = if jest then 0 else 1
		b.fp.Parent = if jest then self.g else nil
		if not jest then
			for _, l in b.znikaja do l.m.Transparency = 1 end
			for _, p in b.cyfry do for _, c in p do c.m.Transparency = 1 end end
			for _, q in { b.blysk, b.oczy, b.podkr } do for _, x in q do x:schowaj() end end
			b.sw.Brightness = 0
			continue
		end
		local D0 = if W.GRA then 7.6 * BL else 9 -- na boisku bliżej, żeby dół planszy nie wszedł w trawę
		b.plansza.m.Size = V3(b.plansza.b.X * tg * D0, b.plansza.b.Y * tg * D0, 0.01)
		b.plansza.m.CFrame = PL(D0)
		local peln = gladko(0.10, 0.32, w)
		for i, l in b.ped do
			local d = D0 - 0.2 * (if W.GRA then BL else 1) - 0.3 * (if W.GRA then 0.5 * BL else 1) * i
			l.m.Transparency = 1 - 0.98 * peln
			l.m.Size = V3(l.b.X * tg * d, l.b.Y * tg * d, 0.01)
			l.m.CFrame = PL(d) * CF(-s * (((w * (if i == 1 then 9 else 15)) % OKRES) - OKRES / 2) * tg * d, 0, 0) -- strony lecą w przeciwne kierunki
		end
		-- 2. twarz: na środku swojej części, przegrany zjeżdża z ekranu razem z krawędzią
		local wid = asp - s * e -- ile kadru ma ta strona
		local wygr = gladko(1.0, 1.55, wid / asp) -- rośnie, gdy wygrywa
		local prze = gladko(1.0, 0.45, wid / asp)
		local px = e + s * (if W.GRA then max(0.50 * wid, 0.50 * ks) else max(0.60 * wid, 0.94 * ks))
		if W.GRA then wygr, prze = gladko(0.62, 0.78, wid / asp), gladko(0.58, 0.42, wid / asp) end
		local wjazd = 1 - wyjscie(udzial(0.02, 0.42, w), 4)
		px += s * 1.6 * wjazd
		local napor = walka * (0.012 * sin(t * 37 + s) + 0.008 * sin(t * 61))
		local py, pd = 0.27 - 0.03 * prze, (mix(5.65, 5.10, wygr) + 0.5 * wjazd) * (if W.GRA then BL else 1)
		local otw = gladko(0.44, 0.56, w)
		local gl = C * CF(P(px + napor - s * 0.05 * walka * (1 - prze), py + 0.6 * napor, pd))
			* CFrame.Angles(0, pi + rad(-s * (20 + 8 * walka)), 0) * CFrame.Angles(rad(mix(-10, 1, otw) - 6 * walka + 12 * prze), 0, rad(-s * (3 + 5 * walka) + 0.8 * sin(w * 2.2)))
		b.portret:portret(gl, w, otw, -22 * walka * (0.4 + 0.6 * prze), max(0.55 * walka, prze), walka, if s < 0 then "Left" else "Right")
		do
			local sx, sy = px + s * 0.10, py + 0.20
			local bl = if W.GRA then BL else 1
			local DS = if W.GRA then 7.2 * BL else 8.1
			local r = 0.58 * wyjscie(udzial(0.14, 0.46, w), 3) * tg * DS
			b.slonce.m.Transparency = if r < 0.05 then 1 else 0
			b.slonce.m.Size, b.slonce.m.CFrame = b.slonce.b * max(0.02, r), C * CF(P(sx, sy, DS)) * CFrame.Angles(pi / 2, 0, 0)
			for i, k in b.enso do
				local y = wyjscie(udzial(0.16 + 0.12 * i, 0.70 + 0.12 * i, w), 3)
				k.m.Transparency = 1 - 0.95 * y
				k.m.Size = k.b * (mix(0.5, 0.68 + 0.10 * i, y) * tg * (DS - 0.15 * bl * i))
				k.m.CFrame = C * CF(P(sx, sy, DS - 0.15 * bl * i)) * CFrame.Angles(pi / 2, 0, 0) * CFrame.Angles(0, (if i == 1 then 1 else -1) * (2.6 * y + 0.5 * w), 0)
			end
		end
		do -- błysk otwartych oczu
			local eb = w - 0.49
			local bl = if W.GRA then BL else 1
			local q = gl * (V3(0, 0.10, -0.98) * bl)
			local dl = 1.9 * bl * wyjscie(udzial(-0.03, 0.22, eb), 3)
			local k = if eb < -0.03 then 0 else 1 - gladko(0.12, 0.5, eb)
			for i, x in b.oczy do
				local sz = (if i <= 2 then 0.48 else 0.12) * k * bl
				x:pokaz(q, q + prawo * (if i % 2 == 0 then dl else -dl), sz, sz * 0.15, k, 0)
			end
			b.sw.Brightness = 0.40 * peln + 0.9 * (if eb > 0 then exp(-5 * eb) else 0) + 0.35 * zryw
			b.lampa.CFrame = CF(M(px - s * 0.5, 0.5, 1.6 * bl))
		end
		-- 3. napisy
		local u = tg * DN
		local function N(x, y, kat) return C * CF(P(x, y, DN)) * CFrame.Angles(0, 0, rad(kat or 0)) end
		local function poloz(n, cf, sx, sy, kr)
			n.m.Transparency = 1 - kr
			n.m.Size, n.m.CFrame = V3(n.b.X * sx, n.b.Y * sy, n.b.Z * 0.3), cf -- warstwy liter co 0,006 studa
		end
		local cofa = s * e > 0 -- traci miejsce: napisy jadą sztywno z krawędzią
		local kx = s * max(asp - 0.19, s * e + asp - 0.19)
		for i, n in b.znaki do -- pionowa kolumna przy zewnętrznym brzegu
			local tu = znT + 0.10 * (i - 1)
			local sk, kr = wbicie(tu, t)
			local h = 0.265
			local y = 0.85 - 0.272 * (i - 1)
			poloz(n, N(kx, y, (if i % 2 == 0 then -3 else 3) - 24 * max(0, sk - 1)), sk * h * u, sk * h * u, kr)
			b.blysk[i]:dysk(M(kx, y, DN + 0.05), prawo, (0.28 + 0.4 * wyjscie(udzial(0, 0.3, t - tu), 3)) * u, if t < tu then 0 else exp(-7 * (t - tu)) * 0.8 + 0.04)
		end
		local nx = if cofa and not W.GRA then e + s * asp / 2 else (e + s * asp) / 2
		nx -= 0.5 * SKOS * 0.80
		do -- nazwa wjeżdża od zewnątrz, nad nią czytanie, pod nią kreska
			local x = udzial(nazT, nazT + 0.26, t)
			local od = s * 2.4 * (1 - wyjscie(x, 4))
			local caly = b.sz[2] + 0.40 + b.sz[3]
			local h = min(0.185, (if W.GRA then max(0.5, wid + s * 0.23 - 0.14) else asp - 0.24) / caly)
			local lewy = nx + od - caly * h / 2
			local kr = if x <= 0 then 0 else 1
			poloz(b.n1, N(lewy + b.sz[2] * h / 2, -0.845), h * u, h * u, kr)
			poloz(b.n2, N(lewy + (b.sz[2] + 0.40 + b.sz[3] / 2) * h, -0.845), h * u, h * u, kr)
			local xk = wyjscie(udzial(nazT + 0.12, nazT + 0.32, t), 4)
			local hk = min(0.090, 1.25 / b.sz[1])
			if b.kana then poloz(b.kana, N(nx, -0.690), hk * u * max(0.01, xk), hk * u, if xk <= 0 or faza == 2 then 0 else 1 - gladko(LICZ - 0.22, LICZ - 0.10, t)) end -- ustępuje miejsca liczbie
			local pk = wyjscie(udzial(nazT + 0.10, nazT + 0.36, t), 3)
			for i, p in b.podkr do
				local a = -s * caly * h / 2
				p:pokaz(M(nx - a, -0.955, DN), M(nx + mix(-a, a, pk), -0.955, DN), (if i == 1 then 0.07 else 0.018) * u, (if i == 1 then 0.04 else 0.010) * u, 0.9 * min(1, pk * 4), 0.75 * min(1, pk * 4))
			end
		end
		do -- SIŁA: wielka liczba na środku swojej części
			local tl = if s < 0 then LICZ else LICZ + 0.15
			if Czas.SZYBKO then tl = WALKA_OD[s] + 0.26 elseif W.GRA then tl -= 1.05 end -- na boisku nie ma zderzenia plansz, więc liczby wchodzą od razu
			local sk, kr = wbicie(tl, t)
			local tk = math.floor(t * 24) / 24
			local n = sila(s, tk)
			local txt = tekst(n, tk <= BOJ or (tk - BOJ) * TS >= 3)
			local caly = szerokosc(txt)
			SZERTXT = SZERTXT or { [-1] = szerokosc(tekst(START[-1])), [1] = szerokosc(tekst(START[1])) } -- krótsza liczba nie rośnie w trakcie odliczania
			local krN = e - 0.42 * SKOS -- krawędź na wysokości liczby
			local miejsce = max(0.2, asp - s * krN - (if W.GRA then 0.10 else 0.14))
			local h = min(0.47 * (1 + 0.12 * wygr), miejsce / max(caly, SZERTXT[s], 1.1))
			local sp = sila(s, t - 0.06) - sila(s, t + 0.02) -- jak szybko spada: liczba dygocze i robi się czerwona
			local dyg = min(1, sp / (0.105 * START[s] * max(1, TS / 2)))
			local zero = if n <= 0 then 1 else 0
			local puls = 1 + 0.05 * dyg + zero * 0.10 * abs(sin((t - KON) * 16))
			local sr = (krN + s * asp) / 2 + 0.010 * dyg * sin(t * 83 + s)
			local y0 = -0.43 + 0.012 * dyg * sin(t * 71)
			local x = sr - caly * h * puls * sk / 2
			local barwa = Color3.new(1, 1, 1):Lerp(RGB(255, 96, 70), max(0.75 * dyg, 0.9 * zero))
			local uzyte, ile = {}, {}
			if kr > 0 then
				for i = 1, #txt do
					local zn = txt:sub(i, i)
					local krok = Napisy[idZnaku(zn)].kr * h * puls * sk
					ile[zn] = (ile[zn] or 0) + 1
					local c = b.cyfry[zn][ile[zn]]
					uzyte[c] = true
					poloz(c, N(x + krok / 2, y0, -2 * s), h * puls * sk * u, h * puls * sk * u, kr)
					c.m.Color = barwa
					x += krok
				end
			end
			for _, p in b.cyfry do for _, c in p do if not uzyte[c] then c.m.Transparency = 1 end end end
			b.blysk[5]:dysk(M(sr, y0, DN + 0.08), prawo, 0.75 * h / 0.44 * u, if t < tl then 0 else 0.10 + 0.8 * exp(-7 * (t - tl)) + 0.25 * dyg)
			local xp = wyjscie(udzial(tl - 0.1, tl + 0.12, t), 3)
			poloz(b.podpis, N(sr, -0.070, -2 * s), 0.105 * u * max(0.01, xp), 0.105 * u, if xp <= 0 or miejsce < 0.62 then 0 else 1)
		end
	end

	-- 4. krawędź: światło, łuki, iskry
	if W.GRA then -- na boisku każda plansza niesie swój świecący brzeg, a iskry lecą z prawdziwej piłki
		local d = 3 * BL
		local f = tg * d
		local v = C:VectorToWorldSpace(WZDLUZ) * (1.35 * f)
		for i, s in { -1, 1 } do
			local g = if s < 0 then gA else gB
			if g and not (s == PRZ and t >= PEK) then
				local m, sz = M(g, 0, d), (0.055 + 0.03 * zryw + 0.008 * sin(t * 47)) * f
				self.kraw[i]:pokaz(m - v, m + v, sz, sz, 0.95, 0.95)
			else
				self.kraw[i]:schowaj()
			end
		end
	else
		local jest = t < PEK + 0.02
		local e = if t < S2 then eA else (eA + eB) / 2
		local d = 3
		local f = tg * d
		local gor, dol = M(e, 0, d) + (C:VectorToWorldSpace(WZDLUZ)) * (1.35 * f), M(e, 0, d) - (C:VectorToWorldSpace(WZDLUZ)) * (1.35 * f)
		local styk = gladko(ZD - 0.02, ZD, t)
		local puls = 0.85 + 0.15 * sin(t * 47) + 1.3 * zryw + 1.6 * (if t > ZD then exp(-7 * (t - ZD)) else 0)
		for i, x in self.kraw do
			if t < ZD then -- osobne brzegi: każda plansza niesie swój
				local ee = if i == 1 then eA elseif i == 2 then eB else 99
				local v = C:VectorToWorldSpace(WZDLUZ) * (1.35 * f)
				local m = M(ee, 0, d)
				x:pokaz(m - v, m + v, 0.07 * f, 0.07 * f, if ee == 99 then 0 else 0.9, if ee == 99 then 0 else 0.9)
			elseif jest then
				local sz = ({ 0.20, 0.085, 0.026 })[i] * f * puls
				x:pokaz(dol, gor, sz, sz, ({ 0.75, 0.95, 1 })[i], ({ 0.75, 0.95, 1 })[i])
			elseif i == 2 then -- zwycięska plansza wraca ze swoim brzegiem
				local m, v = M(if GOL then eA else eB, 0, d), C:VectorToWorldSpace(WZDLUZ) * (1.35 * f)
				x:pokaz(m - v, m + v, 0.06 * f, 0.06 * f, 0.9, 0.9)
			else
				x:schowaj()
			end
		end
		local wal = gladko(WALKA - 0.03, WALKA, t) * (if jest then 1 else 0)
		local q = M(e + 0.33 * SKOS, 0.33, d) -- tu ścierają się obie łapy
		self.gora[1]:dysk(q, prawo, (0.26 + 0.05 * sin(t * 39) + 0.45 * zryw + 0.5 * exp(-6 * max(0, t - WALKA))) * f, 0.9 * wal)
		self.gora[2]:dysk(q, prawo, (0.55 + 0.08 * sin(t * 31) + 0.6 * zryw) * f, 0.55 * wal)
		self.calosc:dysk(M(e, 0, 2), prawo, 2.6 * tg * 2, (if t > ZD then 0.55 * exp(-12 * (t - ZD)) else 0) * styk)
		for i, j in self.luki do
			local cykl = (t * (2.6 + 0.5 * los(i, 5)) + los(i, 6))
			local nr, y = math.floor(cykl), cykl % 1
			local kr = wal * min(1, y * 8) * (1 - gladko(0.45, 0.95, y))
			if kr < 0.02 then
				j:schowaj()
			else
				local a = mix(-0.95, 0.75, los(nr, i * 3.1))
				local dl = 0.45 + 0.5 * los(nr, i * 3.1 + 1)
				local v = C:VectorToWorldSpace(WZDLUZ) * f
				local bok = prawo * ((los(nr, i * 3.1 + 2) - 0.5) * 0.18 * f)
				local m = M(e, 0, d - 0.05)
				j:pokaz(L.zygzak(m + v * a + bok, m + v * (a + dl) - bok, nr * 1.7 + i * 5.3, 0.055 * f, t, 14), 0.020 * f, function(x) return kr * sin(pi * min(1, 0.05 + x * 0.95)) ^ 0.4, 1 end)
			end
		end
		for i, k in self.iskry do -- iskry i krople lecą z krawędzi na obie strony
			local a, b = los(i, 171), los(i, 172)
			local okr = 0.42 + 0.40 * b
			local cykl = t / okr + a
			local nr, y = math.floor(cykl), cykl % 1
			local ur = (nr - a) * okr -- kiedy ta iskra powstała
			local c, g, h = los(nr, i * 1.7), los(nr, i * 1.7 + 0.4), los(nr, i * 1.7 + 0.8)
			if ur < WALKA or ur > PEK - 0.05 then
				k.m.Transparency = 1
			else
				local z = if i % 2 == 0 then 1 else -1
				local yy = y * okr
				local vx, vy = z * (0.6 + 1.7 * g), 0.5 + 1.5 * h
				local h2 = (1 - exp(-3 * yy)) / 3
				local sx = e + mix(-0.9, 0.95, c) * SKOS + vx * h2
				local sy = mix(-0.9, 0.95, c) + vy * h2 - 1.1 * yy * yy
				local v = Vector2.new(vx * exp(-3 * yy), vy * exp(-3 * yy) - 2.2 * yy)
				local dl = (0.045 + 0.075 * g) * min(1, y * 9) * (1 - gladko(0.45, 1, y)) * f
				k.m.Transparency = if dl < 0.003 then 1 else 0.02
				k.m.Size = V3(k.b.X * dl * 0.55, k.b.Y * dl * (1 + 0.5 * v.Magnitude), k.b.Z * dl * 0.55)
				k.m.CFrame = C * CF(P(sx, sy, d - 0.1)) * CFrame.Angles(0, 0, math.atan2(v.Y, v.X) + pi / 2) * CFrame.Angles(0, 7 * y, 0)
			end
		end
		for i, k in self.para do -- obłe kłęby pary wypychane z krawędzi, najgęściej u góry i na dole
			local a, b = los(i, 191), los(i, 192)
			local okr = 0.9 + 0.5 * b
			local cykl = t / okr + a
			local nr, y = math.floor(cykl), cykl % 1
			local ur = (nr - a) * okr
			local c, g = los(nr, i * 2.3), los(nr, i * 2.3 + 0.4)
			local dl = if ur < WALKA - 0.1 or ur > PEK - 0.25 then 0 else (0.055 + 0.075 * g) * gladko(0, 0.30, y) * (1 - gladko(0.45, 1, y)) * f
			k.m.Transparency = if dl < 0.003 then 1 else 0
			if dl >= 0.003 then
				local z = if i % 2 == 0 then 1 else -1
				local y0 = if i % 3 == 0 then mix(-1.0, -0.62, c) elseif i % 3 == 1 then mix(0.62, 1.0, c) else mix(-0.15, 0.95, c)
				k.m.Size = k.b * dl
				k.m.CFrame = C * CF(P(e + y0 * SKOS + z * (0.03 + 0.26 * wyjscie(y, 2)), y0 + 0.30 * y, d + 0.25)) * CFrame.Angles(0.6 * a, 1.4 * y + a * 6, 0.8 * y * z)
			end
		end
		for i, k in self.odpr do -- rozbryzg w chwili zderzenia plansz
			local a, b, c = los(i, 181), los(i, 182), los(i, 183)
			local y = (t - ZD) / (0.40 + 0.35 * b)
			if y <= 0 or y >= 1 then
				k.m.Transparency = 1
			else
				local h = 1 - exp(-3.2 * y)
				local yy = mix(-0.9, 0.95, a)
				local z = if i % 2 == 0 then 1 else -1
				local dl = (0.07 + 0.10 * c) * min(1, y * 14) * (1 - gladko(0.35, 1, y)) * f
				k.m.Transparency = 0.02
				k.m.Size = V3(k.b.X * dl * 0.5, k.b.Y * dl * 1.6, k.b.Z * dl * 0.5)
				k.m.CFrame = C * CF(P(0.35 * ks + yy * SKOS + z * (0.2 + 0.9 * c) * h, yy + (0.5 * b - 0.1) * h, d - 0.2)) * CFrame.Angles(0, 0, z * pi / 2 + 0.6 * (b - 0.5))
			end
		end
	end
	return uk
end

-- Pęknięcie planszy przegranego: światło wchodzi od krawędzi, potem kawałki i zero lecą od niej w głąb swojej strony.
function W:_peka(t, C, tg, _, asp, dx, dy)
	local ks = asp / 1.78
	local e = PRZ * KR0 * ks
	if W.GRA then e = naBoisku(PRZ, PEK, asp) end
	local e0t = PEK - 0.09
	local d0 = 1.12
	local f0 = tg * d0
	local caly = t < PEK
	local r = gladko(e0t, PEK - 0.01, t)
	local ek = if W.GRA then naBoisku(PRZ, min(t, PEK), asp) elseif PRZ < 0 then (krawedzie(t, asp)) else select(2, krawedzie(t, asp))
	self.zasl.m.Transparency = if caly and r > 0.002 then 0 else 1
	if caly then
		self.zasl.m.Size = V3(self.zasl.b.X * f0, self.zasl.b.Y * f0 * max(0.002, r * 1.6), 0.004)
		self.zasl.m.CFrame = C * CF((ek + dx) * f0, dy * f0, -d0) * CFrame.Angles(0, 0, KAT)
	end
	for i, k in self.kaw do
		local a, b, c = los(i, 211), los(i, 212), los(i, 213)
		local q = abs(k.sr.Y)
		local ee = max(0, t - PEK - 0.05 * q)
		local zn = 1 - gladko(0.22 + 0.15 * a, 0.52 + 0.28 * b, ee)
		if caly or zn < 0.01 then
			k.x.m.Transparency = 1
		else
			local h = 1 - exp(-3.4 * ee)
			local d = d0 + (0.3 + 1.6 * c) * h
			local f = tg * d
			k.x.m.Transparency = 0
			k.x.m.Size = V3(k.x.b.X, k.x.b.Y, 0.004) * (tg * mix(d0, d, 0.5) * zn * ks)
			k.x.m.CFrame = C * CF(e * f, -0.9 * ee * ee * f, -d) * CFrame.Angles(0, 0, KAT) * CF((k.sr.X * (1 + 0.5 * h) + (a - 0.5) * 0.5 * h) * f * ks, (k.sr.Y - PRZ * (0.25 + 0.9 * b) * h) * f * ks, 0)
				* CFrame.Angles((a - 0.5) * 8 * h, (b - 0.5) * 8 * h, (c - 0.5) * 5 * h)
		end
	end
	local krN = e - 0.42 * SKOS
	local x0 = (krN + PRZ * asp) / 2
	for q, k in self.zero do
		local ee = t - PEK
		local a, b = los(q, 221), los(q, 222)
		local zn = 1 - gladko(0.16 + 0.12 * a, 0.50, ee)
		if ee < 0 or zn < 0.01 then
			k.m.Transparency = 1
		else
			local h = 1 - exp(-3 * ee)
			local f = (q - 0.5) / 7 * TAU
			local sk = 0.47 * tg * DN * zn
			k.m.Transparency = 0
			k.m.Color = RGB(255, 128, 96)
			k.m.Size = V3(k.b.X * sk, k.b.Y * sk, k.b.Z * 0.3)
			k.m.CFrame = C * CF((x0 + (cos(f) * 0.55 - PRZ * 0.25) * h) * tg * DN, (-0.42 + (sin(f) * 0.5 + 0.35) * h - 1.5 * ee * ee) * tg * DN, -DN) * CFrame.Angles(0, 0, (a - 0.5) * 6 * h)
		end
	end
end

function W:_wynik(t, C, tg) -- „GOAL!” albo „SAVED!”: spada na środek nieba, po chwili odlatuje w górę
	local t0 = Czas.NAPIS
	local jest = t > t0 - 0.2 and t < t0 + 1.95
	self.w.Parent = if jest then self.dom else nil
	if not jest then return end
	local asp = ekran()
	local sk, kr = wbicie(t0, t)
	local od = gladko(t0 + 1.50, t0 + 1.90, t)
	local h = min(0.42, (asp * 0.95) / self.wszer) * sk * (1 + 0.03 * sin((t - t0) * 5))
	local n = self.wynik
	n.m.Transparency = 1 - kr
	n.m.Size = V3(n.b.X * h * tg * DN, n.b.Y * h * tg * DN, n.b.Z * 0.3)
	n.m.CFrame = C * CF((if Czas.GOL then -0.46 else -0.50) * asp * tg * DN, (0.62 + 0.9 * od) * tg * DN, -DN) * CFrame.Angles(0, 0, rad(5 - 20 * max(0, sk - 1)))
end
return W
