-- Testy otwierania kapsuły i zagród poza Studio. Uruchamia je podglad_kapsuly.py --test (skleja namiastkę API, moduły gry i ten plik).
-- Część pierwsza działa przed modułami: własny zegar, własny planista wątków i liczenie instancji.
local prawdziwyZegar = os.clock
local ZEGAR = 100
local os = { clock = function() return ZEGAR end }
local czekaja = {}
local function wznow(co, ...)
	local ok, d = coroutine.resume(co, ...)
	if not ok then error("wątek: " .. tostring(d) .. "\n" .. debug.traceback(co), 0) end
	if coroutine.status(co) ~= "dead" then table.insert(czekaja, { co = co, t = ZEGAR + (d or 0) }) end
end
task = {
	spawn = function(f, ...) wznow(coroutine.create(f), ...) end,
	wait = function(d) return coroutine.yield(d or 0) end,
	delay = function(d, f) table.insert(czekaja, { co = coroutine.create(f), t = ZEGAR + d }) end,
}
task.defer = task.spawn
local function tik(dt) -- jedna klatka
	ZEGAR += dt
	local teraz = czekaja
	czekaja = {}
	for _, w in teraz do if w.t <= ZEGAR then wznow(w.co, dt) else table.insert(czekaja, w) end end
end
local STWORZONE, ZNISZCZONE = 0, 0
local staryNowy = nowy
nowy = function(k)
	STWORZONE += 1
	return staryNowy(k)
end
function Obiekt.Destroy(s)
	if not rawget(s, "_znisz") then
		odepnij(s)
		s._p.Parent = nil
		rawset(s, "_znisz", true)
		ZNISZCZONE += 1
	end
	for _, d in table.clone(s._dz) do d:Destroy() end
end
local ustawPole2 = I.__newindex
I.__newindex = function(s, k, v)
	if k == "Parent" and v ~= nil and rawget(s, "_znisz") then error("The Parent property of " .. s.Name .. " is locked", 2) end
	ustawPole2(s, k, v)
end
function Obiekt.BulkMoveTo(_, cz, cfy) -- w Roblox rusza tylko części, które są w świecie
	for i, c in cz do if c:IsDescendantOf(workspace) then c.CFrame = cfy[i] end end
end
local OPOZNIENIE = 0 -- ile klatek trwa zrobienie jednej siatki
local szybkaCzesc = Obiekt.CreateMeshPartAsync
function Obiekt.CreateMeshPartAsync(s, c)
	for _ = 1, OPOZNIENIE do task.wait() end
	return szybkaCzesc(s, c)
end
--#MODULY#--
local sciezki = { Otw = "RS/Otwieranie", Zw = "RS/Crycket/Zwierzaki", Sia = "RS/Crycket/Zwierzaki/Siatka", Zag = "RS/Crycket/Zwierzaki/Zagroda", Kl = "RS/Pojedynek/Wspolne/Klocki" }
local function mod(sc) return require(wezel(sc)) end
local BD, Katalog, Wzory, Swiat, LD, Postac = mod("RS/Crycket/BoiskoDane"), mod("RS/Crycket/Katalog"), mod("RS/Crycket/Wzory"), mod("RS/Crycket/Swiat"), mod("RS/Crycket/LobbyDane"), mod("RS/Crycket/Postac")
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local Lighting = uslugi.Lighting
local cam = workspace.CurrentCamera
cam.CFrame, cam.FieldOfView = CF(0, 10, 30), 50
local BLEDY = 0
local function sprawdz(ok, co, ...)
	if ok then return end
	BLEDY += 1
	if BLEDY <= 25 then print("BLAD: " .. co, ...) end
end
local function zostalo() return #workspace:GetDescendants() - 1, #Lighting:GetDescendants() end -- bez kamery
local function wynik(id, wariant, rozmiar) return { id = id, wariant = wariant, rozmiar = rozmiar, szansa = Wzory.szansa(id, wariant, rozmiar) } end
local function graj(Otw, w, op)
	op = op or {}
	local nap = {}
	local o = Otw.graj({ wynik = w, pilka = BD.CF * CF(0, 0.9, -31), kotek = op.kotek or BD.CF * CF(4, 0, 10), kamera = op.kamera or BD.CF * CFrame.lookAt(V3(8, 9, 24), V3(4, 3.5, 10)), powrot = op.powrot,
		napis = function(co) nap[co] = (nap[co] or 0) + 1 end })
	return o, nap
end
local KL = 1 / 60
local function swieze() -- moduły bez zbudowanych siatek
	for _, n in { "Otw", "Zw", "Sia", "Zag" } do WCZ[sciezki[n]] = nil end
	return mod(sciezki.Otw)
end

if CO == "" or CO == "sceny" then
	local Otw = mod(sciezki.Otw)
	for _, s in Katalog.STREFY do task.spawn(Otw.przygotuj, s.id) end
	for _ = 1, 200 do tik(KL) end
	local KTO = { { "krolik", "zwykly", "normal" }, { "kaczka", "gold", "small" }, { "lis", "zwykly", "big" }, { "jelen", "rainbow", "colossal" }, { "krolik", "diamond", "huge" }, { "mis", "zwykly", "colossal" }, { "smoczek", "zwykly", "normal" } }
	for _, k in KTO do task.spawn(mod(sciezki.Zw).przygotuj, k[1], k[2]) end
	for _ = 1, 200 do tik(KL) end
	local ile, najdl, najkr = 0, 0, 99
	local function scena(k, op) -- op: szybko = chwila przyspieszenia, usun = chwila usunięcia, dt
		local w0, l0 = zostalo()
		local z0 = STWORZONE - ZNISZCZONE
		local o, nap = graj(Otw, wynik(k[1], k[2], k[3]))
		local op2 = op or {}
		local t, czas, robi = 0, 0, STWORZONE
		while true do
			tik(op2.dt or KL)
			if op2.szybko and t >= op2.szybko then o:przyspiesz() end
			if op2.usun and t >= op2.usun then
				o:usun()
				o:usun()
				break
			end
			local przed = STWORZONE
			local koniec = o:ustaw(op2.dt or KL)
			if czas > 0.1 then sprawdz(STWORZONE == przed, "instancje tworzone w czasie klatki", k[1], o.t) end
			o:kamera()
			czas += op2.dt or KL
			t = o.t
			if koniec then break end
			if czas > 20 then
				sprawdz(false, "scena się nie kończy", k[1])
				break
			end
		end
		for _ = 1, 30 do tik(KL) end
		o:usun() -- gra woła usun także po końcu
		local w1, l1 = zostalo()
		sprawdz(w1 == w0, "zostały instancje w Workspace", w1 - w0, table.concat(k, " "), op2.szybko or "", op2.usun or "")
		sprawdz(l1 == l0, "zostały instancje w Lighting", l1 - l0, table.concat(k, " "))
		sprawdz(STWORZONE - ZNISZCZONE == z0, "niezniszczone instancje poza światem", STWORZONE - ZNISZCZONE - z0, table.concat(k, " "), op2.szybko or "", op2.usun or "")
		if not op2.usun then sprawdz(nap.wynik == 1 and nap.koniec == 1, "napisy", nap.wynik, nap.koniec) end
		ile += 1
		return czas, o
	end
	for _, k in KTO do
		local c, o = scena(k)
		najdl, najkr = math.max(najdl, c), math.min(najkr, c)
		print(("  %-28s klasa %d, orb %.2f, cala scena %.2f s"):format(table.concat(k, " "), o.klasa, o.rO, c))
		scena(k, { dt = 1 / 12 }) -- wolny telefon
		scena(k, { dt = 0.5 })
		for i = 0, 32 do
			if i * 0.25 < o.CH.koniec then
				local cs = scena(k, { szybko = i * 0.25 })
				sprawdz(cs - i * 0.25 < 1.75, "przyspieszenie trwa za długo", cs - i * 0.25, k[1], i * 0.25)
				scena(k, { usun = i * 0.25 })
			end
		end
	end
	print(("SCENY: %d przebiegów, najkrótsza %.2f s, najdłuższa %.2f s"):format(ile, najkr, najdl))
	-- siatki budują się dopiero w czasie sceny: czekanie na scenę, na zwierzaka, usunięcie w trakcie budowy
	local pozne = 0
	for _, op in { { op = 1 }, { op = 6 }, { op = 20 }, { op = 60 }, { op = 1e9 } } do
		for _, us in { 0, 0.05, 0.4, 1.5, 4, 99 } do
			OPOZNIENIE = op.op
			local O2 = swieze()
			local w0, l0 = zostalo()
			local o = graj(O2, wynik("jelen", "gold", "huge"))
			local czas = 0
			while czas < 25 do
				tik(KL)
				czas += KL
				if czas > us then
					o:usun()
					break
				end
				if o:ustaw(KL) then break end
				o:kamera()
			end
			sprawdz(czas < 25, "scena czeka bez końca", op.op, us)
			OPOZNIENIE = 0
			if op.op < 1e6 then for _ = 1, 9000 do tik(KL) end end -- wszystko się dobudowuje już po końcu
			sprawdz(o.pet == nil and (o.syl == nil or next(o.syl) == nil), "spóźniony model żyje po końcu", op.op, us)
			o:usun()
			local w1, l1 = zostalo()
			sprawdz(w1 == w0 and l1 == l0, "po późnej budowie zostało", w1 - w0, l1 - l0, "opóźnienie", op.op, "usunięcie", us)
			pozne += 1
		end
	end
	czekaja = {}
	print("PÓŹNE MODELE: " .. pozne .. " przebiegów")
	-- spóźnia się tylko zwierzak: scena czeka, potem idzie dalej z orbem zamiast niego
	for _, opz in { 30, 400, 1e9 } do
		local O2 = swieze()
		task.spawn(O2.przygotuj, "trawa")
		for _ = 1, 200 do tik(KL) end
		OPOZNIENIE = opz
		local w0, l0 = zostalo()
		local o, nap = graj(O2, wynik("lis", "gold", "normal"))
		local czas = 0
		while czas < 25 do
			tik(KL)
			czas += KL
			if o:ustaw(KL) then break end
		end
		OPOZNIENIE = 0
		if opz < 1e6 then for _ = 1, 9000 do tik(KL) end end
		local w1, l1 = zostalo()
		sprawdz(w1 == w0 and l1 == l0, "po spóźnionym zwierzaku zostało", w1 - w0, l1 - l0, opz)
		sprawdz(nap.wynik == 1 and nap.koniec == 1, "napisy przy spóźnionym zwierzaku")
		print(("  zwierzak spóźniony o %s klatek na siatkę: scena %.1f s, bez zwierzaka: %s"):format(tostring(opz), czas, tostring(o.bezPeta == true)))
	end
	czekaja = {}
	-- błąd budowy (brak pamięci na siatki) nie blokuje następnych scen
	local O3 = swieze()
	local dobre = Obiekt.CreateMeshPartAsync
	Obiekt.CreateMeshPartAsync = function() error("za mało pamięci") end
	local w0, l0 = zostalo()
	pcall(function()
		local o = graj(O3, wynik("lis", "gold", "normal"))
	end)
	Obiekt.CreateMeshPartAsync = dobre
	local o = graj(O3, wynik("lis", "gold", "normal"))
	local czas = 0
	while czas < 25 do
		tik(KL)
		czas += KL
		if o:ustaw(KL) then break end
	end
	sprawdz(czas < 9, "po błędzie budowy następna scena nie rusza", czas)
	swieze()
end

if CO == "" or CO == "kadry" then
	local Otw = mod(sciezki.Otw)
	local tylkoKot = staryNowy("Folder")
	local kot = Postac.nowa(mod("RS/DaneKota"), tylkoKot, true)
	local wys, szer = 0, 0
	kot:ustaw(CF(), { t = 1, dt = 0.1 })
	for i = 1, 60 do kot:ustaw(CF(), { t = 1 + i / 30, dt = 1 / 30 }) end
	local rogi = {}
	for _, d in tylkoKot:GetDescendants() do
		if d:IsA("BasePart") and d.Name ~= "Cien" then
			local h = d.Size / 2
			for _, a in { -1, 1 } do for _, b in { -1, 1 } do for _, c in { -1, 1 } do
				local p = d.CFrame * V3(h.X * a, h.Y * b, h.Z * c)
				if d._klasa == "MeshPart" then -- pudełko siatki jest większe od niej, więc liczą się wierzchołki
				else table.insert(rogi, p) end
			end end end
			local em = rawget(d, "_em")
			if em then for i, w in em.em.w do if em.em.k[1] and i > 6 then table.insert(rogi, d.CFrame * ((w - em.sr) * (d.Size.X / em.roz.X))) end end end
		end
	end
	for _, p in rogi do wys, szer = math.max(wys, p.Y), math.max(szer, math.abs(p.X)) end
	print(("KOT: wysokość %.2f, półszerokość %.2f, oczy %s"):format(wys, szer, tostring(kot.oczy[1].a.CFrame.Position)))
	local oko = { kot.oczy[1].a.CFrame.Position, kot.oczy[2].a.CFrame.Position }
	local krok = {}
	for i = 1, #rogi, math.max(1, #rogi // 400) do table.insert(krok, rogi[i]) end
	local function ekran(cf, fov, punkty)
		local tg = math.tan(math.rad(fov / 2))
		local q, z = { 9, -9, 9, -9 }, 1e9
		for _, p in punkty do
			local v = cf:PointToObjectSpace(p)
			if v.Z < -0.3 then
				local x, y = v.X / (-v.Z * tg * 16 / 9), v.Y / (-v.Z * tg)
				q[1], q[2], q[3], q[4], z = math.min(q[1], x), math.max(q[2], x), math.min(q[3], y), math.max(q[4], y), math.min(z, -v.Z)
			end
		end
		return q, z
	end
	local function pokrycie(a, b) -- jaka część b jest pod a
		local x, y = math.min(a[2], b[2]) - math.max(a[1], b[1]), math.min(a[4], b[4]) - math.max(a[3], b[3])
		return if x <= 0 or y <= 0 then 0 else x * y / ((b[2] - b[1]) * (b[4] - b[3]))
	end
	local kary, n = {}, 0
	local zle = { zaslania = 0, oczy = 0, pozaKadrem = 0, wejscie = 0, ziemia = 0, szarpie = 0, poza = 0 }
	local przyklady = {}
	local function zlicz(co, opis)
		zle[co] += 1
		przyklady[co] = przyklady[co] or opis
	end
	local czasU, najU = 0, 0
	for _, roz in { { "krolik", "zwykly", "small" }, { "jelen", "zwykly", "normal" }, { "smoczek", "zwykly", "colossal" } } do
		task.spawn(Otw.przygotuj, Katalog.wg.PETY[roz[1]].strefa)
		task.spawn(mod(sciezki.Zw).przygotuj, roz[1], roz[2])
		for _ = 1, 60 do tik(KL) end
		for _, x in { -22, 0, 22 } do for _, z in { -26, -8, 12, 32, 50 } do for kk = 0, 315, 90 do for kg = 0, 330, 60 do
			local K = BD.CF * CF(x, 0, z) * KAT(0, math.rad(kk), 0)
			local g = math.rad(kg)
			local gracz = CFrame.lookAt(K.Position + V3(math.sin(g) * 13, 7.5, math.cos(g) * 13), K.Position + V3(0, 3.4, 0))
			local r0 = prawdziwyZegar()
			local o = graj(Otw, wynik(roz[1], roz[2], roz[3]), { kotek = K, kamera = gracz })
			r0 = prawdziwyZegar() - r0
			czasU += r0
			najU = math.max(najU, r0)
			n += 1
			table.insert(kary, o.kara)
			local opis = ("%s x %d z %d kot %d kamera %d, kara %.1f"):format(roz[3], x, z, kk, kg, o.kara)
			local cialo = {}
			for i, p in krok do cialo[i] = K * p end
			local prev, gra = nil, gracz -- gra: kamera w grze, init.client płynnie ją przejmuje
			local chwile = { o.CH.otwarcie - 0.05, o.CH.spadek + 0.4, o.CH.powrot - 0.06 }
			while not o:ustaw(1 / 24) do
				tik(1 / 24)
				local cf, fov = o:kamera()
				local xg = math.clamp(o.t / 0.7, 0, 1)
				cf = gra:Lerp(cf, xg * xg * xg * (xg * (xg * 6 - 15) + 10))
				gra = cf
				local pk = cf.Position
				local lok = K:PointToObjectSpace(pk)
				if math.abs(lok.X) < 1.9 and math.abs(lok.Z) < 1.6 and lok.Y < 5.9 then zlicz("wejscie", opis .. (" t %.2f"):format(o.t)) end
				if pk.Y < 0.8 then zlicz("ziemia", opis) end
				if prev then
					local kat = math.deg(math.acos(math.clamp(prev.LookVector:Dot(cf.LookVector), -1, 1))) * 24
					if kat > 420 then zlicz("szarpie", opis .. (" t %.2f, %d st./s"):format(o.t, kat)) end
				end
				prev = cf
				if chwile[1] and o.t >= chwile[1] then
					local nr = 4 - #chwile
					table.remove(chwile, 1)
					local kq, kz = ekran(cf, fov, cialo)
					local cel = {}
					if nr == 1 then
						for _, c in o.kaps do table.insert(cel, c.m) end
					elseif nr == 3 then
						cel = o.pet.m
					end
					local pk2 = {}
					for _, m in cel do
						if m.Transparency < 0.9 then
							for _, a in { -0.36, 0.36 } do for _, b in { -0.36, 0.36 } do for _, c in { -0.36, 0.36 } do table.insert(pk2, m.CFrame * (m.Size * V3(a, b, c))) end end end
						end
					end
					if nr == 2 then
						local b = o.kula.Kula.m
						for i = 0, 11 do table.insert(pk2, b.CFrame * V3(math.cos(i) * b.Size.X / 2, math.sin(i) * b.Size.X / 2, 0)) end
					end
					local cq, cz = ekran(cf, fov, pk2)
					if cq[1] < -0.98 or cq[2] > 0.98 or cq[4] > (if nr == 3 then 0.62 else 0.9) or cq[3] < -0.98 then zlicz("pozaKadrem", opis .. (" faza %d: %.2f %.2f %.2f %.2f"):format(nr, cq[1], cq[2], cq[3], cq[4])) end
					if kq[1] < kq[2] and kz < cz and pokrycie(kq, cq) > 0.12 then zlicz("zaslania", opis .. (" faza %d: %.2f"):format(nr, pokrycie(kq, cq))) end
					-- oczy pod napisami (tylko gdy kotek jest twarzą do kamery)
					if nr > 1 and (pk - K.Position):Dot(K.LookVector) > 0 then
						local e = ekran(cf, fov, { K * oko[1], K * oko[2] })
						if e[1] <= e[2] and e[4] > 0.33 and e[4] < 1 and e[2] > -0.64 and e[1] < 0.64 then zlicz("oczy", opis .. (" faza %d: x %.2f..%.2f y %.2f"):format(nr, e[1], e[2], e[4])) end
					end
					local bk = BD.CF:PointToObjectSpace(pk)
					if math.abs(bk.X) > 27.6 or bk.Z > 60 or bk.Z < -33 then zlicz("poza", opis .. (" faza %d: %.1f %.1f"):format(nr, bk.X, bk.Z)) end
				end
			end
		end end end end
	end
	table.sort(kary)
	print(("KADRY: %d ułożeń, kara mediana %.1f, 90%% %.1f, najgorsza %.1f; liczenie średnio %.2f ms, najdłużej %.2f ms"):format(n, kary[#kary // 2], kary[#kary * 9 // 10], kary[#kary], czasU / n * 1000, najU * 1000))
	for co, ile in zle do print(("  %-12s %d  %s"):format(co, ile, przyklady[co] or "")) end
end

if CO == "" or CO == "zagrody" then
	local Zag, Zw = mod(sciezki.Zag), mod(sciezki.Zw)
	local dom = Instance.new("Folder")
	dom.Parent = workspace
	Swiat.kotwicz(1)
	local ROZ = { "small", "normal", "normal", "normal", "big", "normal", "huge", "normal", "small", "colossal" }
	local function lista(nr, ile, kolosy)
		local w = {}
		for i = 1, ile do w[i] = { uid = nr .. "_" .. i, id = Katalog.PETY[(i * 5 + nr) % 12 + 1].id, wariant = Katalog.WARIANTY[(i + nr) % 4 + 1].id, rozmiar = if i <= kolosy then "colossal" else ROZ[(i + nr) % 9 + 1] } end
		return w
	end
	for _, p in Katalog.PETY do for _, w in Katalog.WARIANTY do task.spawn(Zw.przygotuj, p.id, w.id) end end
	for _ = 1, 100 do tik(KL) end
	-- 1: nowy zwierzak, gdy nikt nie liczy zagród (gracz jest na boisku)
	local g = Zag.nowa(dom, LD.ZAGRODY[2])
	g:pety(lista(2, 1, 0))
	for _ = 1, 10 do tik(KL) end
	local function wZerze()
		local n = 0
		for _, d in workspace:GetDescendants() do if d:IsA("BasePart") and d.Position.Magnitude < 6 then n += 1 end end
		return n
	end
	print("ZWIERZAK W ZERZE ŚWIATA przed pierwszym ustaw: " .. wZerze() .. " części")
	sprawdz(wZerze() == 0, "nowy zwierzak stoi w punkcie 0, 0, 0, czyli na boisku")
	g:usun()
	-- 2: sześć pełnych zagród
	local kam = Swiat.lobby()
	local zag = {}
	for nr = 1, 6 do
		zag[nr] = Zag.nowa(dom, LD.ZAGRODY[nr])
		zag[nr]:pety(lista(nr, 20, ({ 0, 3, 5, 0, 10, 20 })[nr]))
	end
	for _ = 1, 60 do tik(KL) end
	local t = 0
	local function klatki(n, dt)
		local s = prawdziwyZegar()
		for _ = 1, n do
			t += dt
			for _, z in zag do z:ustaw(t, dt) end
		end
		return (prawdziwyZegar() - s) / n * 1000
	end
	cam.ViewportSize = { X = 1280, Y = 592 }
	local bylo, droga, zach, poza, ruszyl = {}, {}, 0, 0, 0
	for nr, z in zag do
		cam.CFrame = Swiat.lobby() * LD.ZAGRODY[nr].cf * CFrame.lookAt(V3(0, 14, -30), V3())
		sprawdz(#z.p == 20, "nie wszystkie zwierzaki", nr, #z.p)
		local najgorzej, stoi = 0, 0
		local d = {}
		for i, p in z.p do d[i] = { p.x, p.y, 0 } end
		for k = 1, 60 * 40 do
			t += KL
			z:ustaw(t, KL)
			if k > 300 then
				for i, p in z.p do
					d[i][3] += math.sqrt((p.x - d[i][1]) ^ 2 + (p.y - d[i][2]) ^ 2)
					d[i][1], d[i][2] = p.x, p.y
					if math.abs(p.x) + p.r > z.hx + 0.02 or math.abs(p.y) + p.r > z.hz + 0.02 then poza += 1 end
					if k % 20 == 0 then
						for j = i + 1, #z.p do
							local q = z.p[j]
							najgorzej = math.max(najgorzej, (p.r + q.r - math.sqrt((p.x - q.x) ^ 2 + (p.y - q.y) ^ 2)) / math.min(p.r, q.r))
						end
					end
				end
			end
			if k <= 300 then for i, p in z.p do d[i][1], d[i][2] = p.x, p.y end end
		end
		local suma, malo = 0, 0
		for i = 1, #z.p do
			suma += d[i][3]
			if d[i][3] < 2 then malo += 1 end
		end
		print(("  zagroda %d: skala %.2f, średnio %.1f studa na 35 s, prawie stoi %d z 20, najgłębiej wchodzą w siebie na %.0f%% promienia"):format(nr, z.sc, suma / #z.p, malo, najgorzej * 100))
		sprawdz(najgorzej < 0.35, "zwierzaki wchodzą w siebie", nr, najgorzej)
	end
	sprawdz(poza == 0, "zwierzak wystaje za płotek", poza)
	-- 3: koszt
	local L = Swiat.lobby()
	cam.CFrame = L * CFrame.lookAt(V3(0, 16, 30), V3(0, 3, 57))
	klatki(30, KL)
	print(("KOSZT sześciu zagród po 20: przed zagrodami %.3f ms na klatkę"):format(klatki(600, KL)))
	cam.CFrame = L * CFrame.lookAt(V3(0, 16, -20), V3(0, 3, 57))
	klatki(30, KL)
	print(("  z drugiego końca placu %.3f ms"):format(klatki(600, KL)))
	cam.CFrame = L * CFrame.lookAt(V3(0, 16, 20), V3(0, 3, -60))
	print(("  za plecami %.4f ms"):format(klatki(600, KL)))
	cam.CFrame = L * CFrame.lookAt(V3(0, 16, -330), V3(0, 3, 57))
	klatki(5, KL)
	print(("  z ostatniego pasa %.4f ms, w świecie zostaje %d instancji"):format(klatki(600, KL), #dom:GetDescendants()))
	sprawdz(#dom:GetDescendants() == 0, "dalekie zagrody nie są schowane")
	-- 4: świat jedzie: schowane i te poza kadrem trafiają razem z nim
	local function gdzie()
		local najg = 0
		for nr, z in zag do
			for _, p in z.p do
				for _, m in p.z.m do
					local q = (Swiat.lobby() * LD.ZAGRODY[nr].cf):PointToObjectSpace(m.Position)
					najg = math.max(najg, math.abs(q.X) - 10, math.abs(q.Z) - 13.5)
				end
			end
		end
		return najg
	end
	sprawdz(gdzie() < 1, "przed przesunięciem", gdzie())
	Swiat.kotwicz(3)
	sprawdz(gdzie() < 1, "po przesunięciu schowane zostały w starym miejscu", gdzie())
	cam.CFrame = Swiat.lobby() * CFrame.lookAt(V3(0, 16, 20), V3(0, 3, -60))
	klatki(3, KL)
	sprawdz(#dom:GetDescendants() > 1000, "po powrocie nie widać zwierzaków", #dom:GetDescendants())
	Swiat.kotwicz(1)
	sprawdz(gdzie() < 1, "po przesunięciu te za plecami zostały w starym miejscu", gdzie())
	cam.CFrame = Swiat.lobby() * CFrame.lookAt(V3(0, 16, 30), V3(0, 3, 57))
	klatki(12, KL)
	sprawdz(gdzie() < 1, "po powrocie", gdzie())
	for _, z in zag do z:usun() end
	sprawdz(#dom:GetDescendants() == 0, "po usunięciu zagród zostało", #dom:GetDescendants())
	sprawdz(Swiat.kotwicz(2).Magnitude > 0, "kotwica")
end
print(if BLEDY == 0 then "WSZYSTKO DOBRZE" else "BŁĘDÓW: " .. BLEDY)
