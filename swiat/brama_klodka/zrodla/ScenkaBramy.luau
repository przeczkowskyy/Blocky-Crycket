--[[
	ScenkaBramy — scenka pierwszego otwarcia Bramy Leśnej (ModuleScript; używa jej tylko klient, KlientBramy).
	Wszystko dzieje się po stronie klienta, więc każdy gracz widzi swój stan bramy: łańcuchy z kłódką to części tworzone
	lokalnie (folder BramaKlodkaZamek w Workspace — nie replikuje się), a skrzydła wrót to modele WrotaLewe / WrotaPrawa
	z mapy (swiat/miasteczko_bazar/budynki/brama_lesna.py), które klient obraca u siebie na zawiasach.

	Interfejs:
		S.brama(D)                   → opis bramy z modelu w Workspace (ramka, skrzydła, zawiasy) albo nil
		S.ustawOtwarta(b, otwarta)   → skrzydła od razu w pozycji otwartej / zamkniętej
		S.zbudujZamek(D, b)          → łańcuchy, kłódka i kotwica podpowiedzi (lokalne części)
		S.usunZamek(zamek)
		S.odtworz(D, b, zamek, opcje) → cała scenka (czeka do końca): kamera kinowa, dymek OPEN!, klucz, pęknięcie kłódki,
		                               łańcuchy, wrota, powrót kamery. opcje: kontener (atrybut próby ScenaPauza),
		                               przed(), po() — np. wyłączenie i włączenie sterowania postacią.
	Jedna oś czasu (sekundy od początku, czasy w D.scena); wszystko liczone z jednego zegara, który haczyk próby
	(atrybut ScenaPauza na kontenerze) potrafi zatrzymać w podanej sekundzie — zrzuty z próby są wtedy powtarzalne.
]]
local RunService = game:GetService("RunService")

local S = {}

local TUSZ = Color3.fromHex("2E2022")
local ZLOTO = Color3.fromHex("F2B030")
local METAL = Color3.fromRGB(96, 100, 116)
local METAL_J = Color3.fromRGB(150, 154, 170)

-- część skrzydła → CFrame zamknięty (taki, jaki daje serwer; pierwszy odczyt). Zwykła tabela, NIE słaba: wpis zniknąłby, gdy
-- silnik zwolni owijkę Instancji, a ponowny odczyt wziąłby już obróconą część za zamkniętą (skrzydła dryfowałyby co jakiś czas)
local oryg = {}

------------------------------------------------------------------ pomocnicze
local function wolno(a)
	return -(math.cos(math.pi * a) - 1) / 2
end

local function wyjscie(a, p)
	return 1 - (1 - a) ^ (p or 3)
end

local function wejscie(a, p)
	return a ^ (p or 2)
end

local function powrot(a)
	local x = a - 1
	return 1 + 2.70158 * x * x * x + 1.70158 * x * x
end

local function pozioma(v)
	return Vector3.new(v.X, 0, v.Z).Unit
end

local function obrotWokol(punkt, kat)
	return CFrame.new(punkt) * CFrame.Angles(0, kat, 0) * CFrame.new(-punkt)
end

------------------------------------------------------------------ brama z modelu
-- części skrzydła z zapamiętanym CFrame zamkniętym (część, która pojawi się później — np. po wczytaniu okolicy — jest
-- u klienta w pozycji z serwera, czyli zamkniętej, więc pierwszy odczyt zawsze daje pozycję zamkniętą)
local function czesciSkrzydla(model)
	local lista = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			if not oryg[d] then
				oryg[d] = d.CFrame
			end
			table.insert(lista, d)
		end
	end
	return lista
end

function S.brama(D)
	local M = D.model
	local mapa = workspace:FindFirstChild(M.mapa)
	local m = mapa and mapa:FindFirstChild(M.brama)
	local lewe = m and m:FindFirstChild(M.lewe)
	local prawe = m and m:FindFirstChild(M.prawe)
	local gl = lewe and lewe:FindFirstChild(M.skrzydlo)
	local gp = prawe and prawe:FindFirstChild(M.skrzydlo)
	if not (lewe and prawe and gl and gp and lewe:IsA("Model") and prawe:IsA("Model")) then
		return nil
	end
	czesciSkrzydla(lewe)
	czesciSkrzydla(prawe)
	local cl, cp = oryg[gl], oryg[gp] -- pozycje zamknięte, także gdy skrzydła są akurat otwarte
	-- „przód” bramy to strona miasteczka: przeciwna do kierunku patrzenia części skrzydła (−Z części = ku Lasowi)
	local las = pozioma(cl.LookVector)
	local przod = -las
	local gora = Vector3.new(0, 1, 0)
	local bok = gora:Cross(przod) -- prawa strona bramy patrząc od strony miasteczka
	local srodek = (cl.Position + cp.Position) / 2
	local ziemia = cl.Position.Y - gl.Size.Y / 2
	local ramka = CFrame.fromMatrix(Vector3.new(srodek.X, ziemia, srodek.Z), bok, gora, przod)
	-- zawias skrzydła: zewnętrzny brzeg jego głównej części (ku filarowi)
	local function zawias(c, g)
		local s = if (c.Position - srodek):Dot(bok) < 0 then -1 else 1
		return c.Position + bok * (s * g.Size.X / 2), s
	end
	local zl, sl = zawias(cl, gl)
	local zp, sp = zawias(cp, gp)
	-- kierunek obrotu: wolny koniec skrzydła ma pójść ku Lasowi
	local function znak(z, c)
		local u = pozioma(c.Position - z)
		local test = CFrame.Angles(0, math.rad(40), 0) * u
		return if test:Dot(las) > 0 then 1 else -1
	end
	return {
		model = m, lewe = lewe, prawe = prawe, ramka = ramka, las = las, przod = przod, bok = bok, srodek = srodek,
		ziemia = ziemia, zawiasL = zl, zawiasP = zp, znakL = znak(zl, cl), znakP = znak(zp, cp),
		stronaL = sl, stronaP = sp, kat = math.rad(D.scena.kat_otwarcia),
	}
end

local function obroc(model, zawias, kat)
	local R = obrotWokol(zawias, kat)
	for _, p in czesciSkrzydla(model) do
		local cel = R * oryg[p]
		if (p.Position - cel.Position).Magnitude > 0.01 or (p.CFrame.LookVector - cel.LookVector).Magnitude > 0.01 then
			p.CFrame = cel
		end
	end
end

-- alfa 0 = zamknięta, 1 = w pełni otwarta (skrzydła obrócone na zawiasach ku Lasowi); części obracane osobno
function S.ustawKat(b, alfa)
	obroc(b.lewe, b.zawiasL, b.znakL * b.kat * alfa)
	obroc(b.prawe, b.zawiasP, b.znakP * b.kat * alfa)
end

function S.ustawOtwarta(b, otwarta)
	S.ustawKat(b, if otwarta then 1 else 0)
end

------------------------------------------------------------------ łańcuchy i kłódka (części lokalne)
local function czesc(rodzic, nazwa, rozmiar, cf, kolor, material, ksztalt)
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = true
	p.Size = rozmiar
	p.CFrame = cf
	p.Color = kolor
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if ksztalt then
		p.Shape = ksztalt
	end
	p.Parent = rodzic
	return p
end

function S.zbudujZamek(D, b)
	local R = b.ramka
	local folder = Instance.new("Folder")
	folder.Name = "BramaKlodkaZamek"
	local z = { folder = folder, ogniwa = {}, korpus = {}, kablak = {}, ramka = R }
	local K0 = R * CFrame.new(0, 6.2, 1.35)
	z.k0 = K0
	local kot = czesc(folder, "Kotwica", Vector3.new(1, 1, 1), K0, TUSZ)
	kot.Transparency = 1
	z.kotwica = kot
	-- dwa łańcuchy na krzyż przez oba skrzydła, krzyżują się w kłódce
	local nr = 0
	for _, w in { { -7.0, 1.4, 7.0, 11.2, 1.05 }, { -7.0, 11.2, 7.0, 1.4, 1.3 } } do
		local dx, dy = w[3] - w[1], w[4] - w[2]
		local n = math.floor(math.sqrt(dx * dx + dy * dy) / 1.1)
		local kat = math.atan2(-dx, dy)
		for i = 1, n do
			local f = (i - 0.5) / n
			nr += 1
			local py = w[2] + dy * f
			local cf = R * CFrame.new(w[1] + dx * f, py, w[5]) * CFrame.Angles(0, 0, kat)
			if nr % 2 == 0 then
				cf = cf * CFrame.Angles(0, math.pi / 2, 0)
			end
			local p = czesc(folder, "Ogniwo", Vector3.new(0.6, 1.05, 0.32), cf, METAL, Enum.Material.Metal)
			table.insert(z.ogniwa, { part = p, cf0 = cf, y = py })
		end
	end
	-- kłódka: korpus ze złota z ciemnym konturem i dziurką na klucz, kabłąk z jasnego metalu
	local function doKorpusu(nazwa, rozmiar, rel, kolor, material)
		local p = czesc(folder, nazwa, rozmiar, K0 * rel, kolor, material)
		table.insert(z.korpus, { part = p, rel = rel })
	end
	doKorpusu("Kłódka kontur", Vector3.new(2.7, 2.3, 0.8), CFrame.new(0, -0.6, -0.05), TUSZ)
	doKorpusu("Kłódka", Vector3.new(2.4, 2.0, 1.0), CFrame.new(0, -0.6, 0), ZLOTO)
	doKorpusu("Kłódka dziurka", Vector3.new(0.5, 0.5, 0.12), CFrame.new(0, -0.5, 0.52), TUSZ)
	doKorpusu("Kłódka dziurka", Vector3.new(0.2, 0.8, 0.12), CFrame.new(0, -0.85, 0.52), TUSZ)
	local function doKabaka(rozmiar, rel)
		local p = czesc(folder, "Kłódka kabłąk", rozmiar, K0 * rel, METAL_J, Enum.Material.Metal)
		table.insert(z.kablak, { part = p, rel = rel })
	end
	doKabaka(Vector3.new(0.45, 1.5, 0.45), CFrame.new(-0.8, 0.75, 0))
	doKabaka(Vector3.new(0.45, 1.0, 0.45), CFrame.new(0.8, 0.5, 0))
	doKabaka(Vector3.new(2.05, 0.45, 0.45), CFrame.new(0, 1.45, 0))
	z.dziurka = K0 * CFrame.new(0, -0.55, 0.58)
	folder.Parent = workspace
	return z
end

function S.usunZamek(z)
	if z and z.folder then
		z.folder:Destroy()
	end
end

------------------------------------------------------------------ dymek OPEN! (wzór: dymek() z JajkoKoroweClient — ta sama grafika Pawła)
local function zrobDymek(D, b)
	local kotwica = Instance.new("Part")
	kotwica.Name = "BramaDymekKotwica"
	kotwica.Anchored = true
	kotwica.CanCollide = false
	kotwica.CanQuery = false
	kotwica.CanTouch = false
	kotwica.Transparency = 1
	kotwica.Size = Vector3.new(0.5, 0.5, 0.5)
	kotwica.CFrame = b.ramka * CFrame.new(2.6, 10.3, 3.0)
	kotwica.Parent = workspace
	local bg = Instance.new("BillboardGui")
	bg.Name = "Dymek"
	bg.Adornee = kotwica
	bg.AlwaysOnTop = false -- dymek stoi przed wrotami (z = 3), nic go nie zasłania; narzędzie zrzutów pomija AlwaysOnTop
	bg.LightInfluence = 0
	bg.ResetOnSpawn = false
	bg.Size = UDim2.fromScale(6.4 * D.dymek.proporcje, 6.4)
	bg.Parent = kotwica
	local f = Instance.new("Frame")
	f.Name = "Dymek"
	f.BackgroundTransparency = 1
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.5)
	f.Size = UDim2.fromScale(1, 1)
	f.Rotation = -7
	f.Parent = bg
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency = 1
	im.Size = UDim2.fromScale(1, 1)
	im.Image = D.dymek.obraz
	im.ScaleType = Enum.ScaleType.Stretch
	im.Parent = f
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position = UDim2.fromScale(0.52, 0.43) -- środek „brzucha” dymka (ogonek jest w lewym dolnym rogu)
	t.Size = UDim2.fromScale(0.5, 0.3)
	t.Text = D.teksty.dymek
	t.TextScaled = true
	t.TextColor3 = Color3.fromHex(D.dymek.kolor)
	t.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	t.Parent = f
	local obrys = Instance.new("UIStroke")
	obrys.Thickness = 3
	obrys.Color = Color3.fromRGB(26, 20, 16)
	obrys.Parent = t
	local sk = Instance.new("UIScale")
	sk.Scale = 0
	sk.Parent = f
	return kotwica, sk
end

------------------------------------------------------------------ klucz
local function zrobKlucz(folder)
	local czesci = {}
	local function dodaj(nazwa, rozmiar, rel, kolor, ksztalt)
		local p = czesc(folder, nazwa, rozmiar, CFrame.new(), kolor, Enum.Material.SmoothPlastic, ksztalt)
		table.insert(czesci, { part = p, rel = rel })
	end
	-- trzon wzdłuż −Z (to w tę stronę klucz wchodzi w zamek), uszko z tyłu
	dodaj("Klucz uszko", Vector3.new(0.3, 1.3, 1.3), CFrame.new(0, 0, 1.45), ZLOTO, Enum.PartType.Cylinder)
	dodaj("Klucz uszko dziura", Vector3.new(0.34, 0.6, 0.6), CFrame.new(0, 0, 1.45), TUSZ, Enum.PartType.Cylinder)
	dodaj("Klucz trzon", Vector3.new(0.28, 0.28, 2.6), CFrame.new(0, 0, -0.4), ZLOTO)
	dodaj("Klucz ząb", Vector3.new(0.28, 0.5, 0.3), CFrame.new(0, -0.34, -1.3), ZLOTO)
	dodaj("Klucz ząb", Vector3.new(0.28, 0.5, 0.3), CFrame.new(0, -0.34, -0.8), ZLOTO)
	return czesci
end

local function ustawGrupe(czesci, cf)
	for _, c in czesci do
		c.part.CFrame = cf * c.rel
	end
end

------------------------------------------------------------------ fizyka „na niby” (kłódka, kabłąk, iskry)
local function balistyka(poz, v, w)
	return { poz = poz, v = v, w = w, rot = CFrame.new(), odbicia = 0 }
end

local function krokBalistyki(bl, dt, ziemia, polowa)
	if dt <= 0 then
		return
	end
	bl.v = bl.v - Vector3.new(0, 48 * dt, 0)
	bl.poz = bl.poz + bl.v * dt
	if bl.poz.Y <= ziemia + polowa and bl.v.Y < 0 then
		bl.poz = Vector3.new(bl.poz.X, ziemia + polowa, bl.poz.Z)
		if bl.odbicia < 2 and bl.v.Y < -7 then
			bl.v = Vector3.new(bl.v.X * 0.5, -bl.v.Y * 0.3, bl.v.Z * 0.5)
			bl.w = bl.w * 0.5
		else
			bl.v = Vector3.new(0, 0, 0)
			bl.w = Vector3.new(0, 0, 0)
		end
		bl.odbicia += 1
	end
	bl.rot = bl.rot * CFrame.Angles(bl.w.X * dt, bl.w.Y * dt, bl.w.Z * dt)
end

local function cfBalistyki(bl)
	return CFrame.new(bl.poz) * bl.rot
end

------------------------------------------------------------------ scenka
function S.odtworz(D, b, zamek, opcje)
	opcje = opcje or {}
	local SC = D.scena
	local R = b.ramka
	local kam = workspace.CurrentCamera
	local kont = opcje.kontener
	local folder = zamek.folder
	local ziemia = b.ziemia
	local stare = { typ = kam.CameraType, cf = kam.CFrame, fov = kam.FieldOfView }

	if opcje.przed then
		opcje.przed()
	end
	kam.CameraType = Enum.CameraType.Scriptable

	-- ujęcia: K1 przed bramą z boku (z dala od kuźni po prawej), K2 — najazd na otwierające się wrota
	local cel1 = R * Vector3.new(0, SC.kamera.cel_y, 0.6) -- cel_y 8.0: dymek (do y ≈ 14) mieści się w kadrze także na wąskim 16:9 i szerokim 19.5:9
	local k1poz = R * Vector3.new(-SC.kamera.w_bok, 6.2 + SC.kamera.wysokosc, SC.kamera.odleglosc)
	local K1 = CFrame.lookAt(k1poz, cel1)
	local k2poz = R * Vector3.new(-SC.kamera.w_bok * 0.45, 6.4 + SC.kamera.wysokosc * 0.6, SC.kamera.odleglosc * 0.62)
	local K2 = CFrame.lookAt(k2poz, R * Vector3.new(0, 5.2, -3.5))

	-- ruchome elementy
	local dymekKotwica, dymekSkala = nil, nil
	local klucz = zrobKlucz(folder)
	local kluczCf = nil
	local kluczPrzy = nil -- gdy klucz tkwi w kłódce: pozycja względem korpusu
	local kablak, korpus = nil, nil
	local iskry = {}
	local tracki = {}

	local function track(t0, t1, fn)
		table.insert(tracki, { t0 = t0, t1 = t1, fn = fn, zrobione = false, ost = nil })
	end

	local rnd = Random.new(7)
	local pS = nil

	-- 1. najazd kamery z widoku gracza na bramę
	track(SC.dojazd[1], SC.dojazd[2], function(a)
		local e = wolno(a)
		kam.CFrame = stare.cf:Lerp(K1, e)
		kam.FieldOfView = stare.fov + (SC.kamera.fov - stare.fov) * e
	end)

	-- 2. dymek OPEN! nad kłódką
	track(SC.dymek[1], SC.dymek[2], function(a)
		if not dymekKotwica then
			dymekKotwica, dymekSkala = zrobDymek(D, b)
		end
		local s = 1
		if a < 0.14 then
			s = powrot(a / 0.14)
		elseif a > 0.86 then
			s = 1 - (a - 0.86) / 0.14
		end
		dymekSkala.Scale = math.max(s, 0)
		dymekKotwica.CFrame = R * CFrame.new(2.6, 10.3 + math.sin(a * 6) * 0.12, 3.0)
	end)

	-- 3. klucz leci w dziurkę (z lewego dolnego rogu kadru), wsuwa się i obraca
	local ostrze = 1.7 -- odległość czubka od początku układu klucza
	local function klucz0(odsuniecie, roll)
		return CFrame.lookAt(zamek.dziurka.Position + b.przod * (ostrze + odsuniecie), zamek.dziurka.Position + b.przod * (ostrze + odsuniecie) + b.las)
			* CFrame.Angles(0, 0, roll)
	end
	track(SC.klucz_lot[1], SC.klucz_lot[2], function(a)
		if not pS then
			pS = kam.CFrame * Vector3.new(-3.4, -2.6, -5)
		end
		local e = wolno(a)
		local cel = klucz0(0.6, 0)
		local p0 = pS
		local p2 = cel.Position
		local ster = (p0 + p2) / 2 + Vector3.new(0, 4.5, 0)
		local x = (1 - e)
		local poz = p0 * (x * x) + ster * (2 * x * e) + p2 * (e * e)
		local rot = CFrame.Angles(x * 2.2, x * -1.4, x * math.pi * 5)
		kluczCf = CFrame.new(poz) * (cel - cel.Position) * rot
		ustawGrupe(klucz, kluczCf)
	end)
	track(SC.klucz_wsunieciu[1], SC.klucz_wsunieciu[2], function(a)
		kluczCf = klucz0(0.6 - 0.9 * wolno(a), 0)
		ustawGrupe(klucz, kluczCf)
	end)
	track(SC.klucz_obrot[1], SC.klucz_obrot[2], function(a)
		kluczCf = klucz0(-0.3, math.rad(90) * wolno(a))
		ustawGrupe(klucz, kluczCf)
	end)

	-- 4. kłódka pęka: kabłąk wystrzeliwuje w górę, korpus z kluczem spada i odbija się od ziemi, iskry
	local function pekniecie()
		kluczPrzy = zamek.k0:ToObjectSpace(kluczCf)
		kablak = { bl = balistyka(zamek.k0.Position + Vector3.new(0, 1.0, 0.0), b.przod * 4 + b.bok * 2.5 + Vector3.new(0, 15, 0), Vector3.new(7, 3, 9)) }
		kablak.bl.rot = zamek.k0 - zamek.k0.Position
		korpus = { bl = balistyka(zamek.k0.Position, b.przod * 3.2 - b.bok * 1.2 + Vector3.new(0, 6, 0), Vector3.new(1.5, 1, -3.2)) }
		korpus.bl.rot = zamek.k0 - zamek.k0.Position
		for i = 1, 16 do
			local p = czesc(folder, "Iskra", Vector3.new(0.3, 0.3, 0.3), CFrame.new(zamek.dziurka.Position),
				if i % 2 == 0 then Color3.fromRGB(255, 244, 190) else ZLOTO, Enum.Material.Neon)
			local kier = (b.przod * rnd:NextNumber(0.2, 1.2) + b.bok * rnd:NextNumber(-1, 1) + Vector3.new(0, rnd:NextNumber(0.2, 1.4), 0)).Unit
			table.insert(iskry, { part = p, bl = balistyka(zamek.dziurka.Position, kier * rnd:NextNumber(7, 14), Vector3.new(0, 0, 0)) })
		end
	end
	track(SC.pekniecie, SC.pekniecie + 2.2, function(a, dt)
		if not korpus then
			pekniecie()
		end
		krokBalistyki(kablak.bl, dt, ziemia, 0.3)
		krokBalistyki(korpus.bl, dt, ziemia, 1.15)
		local cfk = cfBalistyki(korpus.bl)
		for _, c in zamek.kablak do
			c.part.CFrame = cfBalistyki(kablak.bl) * c.rel
		end
		for _, c in zamek.korpus do
			c.part.CFrame = cfk * c.rel
		end
		ustawGrupe(klucz, cfk * kluczPrzy)
		for _, i in iskry do
			krokBalistyki(i.bl, dt, ziemia, 0.15)
			i.part.CFrame = CFrame.new(i.bl.poz)
			local s = math.max(1 - a * 1.6, 0.02)
			i.part.Size = Vector3.new(0.3, 0.3, 0.3) * s
		end
		if a >= 1 then
			for _, i in iskry do
				i.part:Destroy()
			end
			iskry = {}
		end
	end)

	-- 5. łańcuchy zsuwają się z wrót i opadają na ziemię (górne pierwsze), z odbiciem
	local cele = {}
	for i, o in zamek.ogniwa do
		local rnd2 = Random.new(100 + i)
		local cel = R * CFrame.new(rnd2:NextNumber(-6.2, 6.2), 0.3, rnd2:NextNumber(1.6, 5.2)) * CFrame.Angles(0, rnd2:NextNumber(0, math.pi), 0)
			* CFrame.Angles(math.pi / 2 + rnd2:NextNumber(-0.25, 0.25), rnd2:NextNumber(-0.4, 0.4), 0)
		cele[i] = { cel = cel, start = (1 - (o.y - 1.4) / 9.8) * 0.9, czas = rnd2:NextNumber(0.55, 0.8) }
	end
	track(SC.lancuchy[1], SC.lancuchy[2] + 1.2, function(a, dt, t)
		for i, o in zamek.ogniwa do
			local c = cele[i]
			local p = (t - SC.lancuchy[1] - c.start) / c.czas
			if p > 0 then
				local pe = math.min(p, 1)
				local zjazd = wejscie(pe, 2.3)
				local cf = o.cf0:Lerp(c.cel, wyjscie(pe, 1.6))
				local poz = cf.Position
				-- spadek: wysokość z liniowej na kwadratową (przyspiesza), lekki poślizg po wrotach na początku
				local y = o.cf0.Position.Y + (c.cel.Position.Y - o.cf0.Position.Y) * zjazd
				local odbicie = 0
				if p > 1 then
					local q = math.min((p - 1) / 0.35, 1)
					odbicie = math.sin(math.pi * q) * 0.4 * (1 - q)
				end
				o.part.CFrame = (cf - poz) + Vector3.new(poz.X, y + odbicie, poz.Z)
			end
		end
	end)

	-- 6. wrota otwierają się do środka; kamera zbliża się do przejścia
	track(SC.wrota[1], SC.wrota[2], function(a)
		S.ustawKat(b, wolno(a))
	end)
	track(SC.najazd[1], SC.najazd[2], function(a)
		kam.CFrame = K1:Lerp(K2, wolno(a))
	end)

	-- 7. kamera wraca do gracza
	track(SC.powrot[1], SC.powrot[2], function(a)
		local e = wolno(a)
		kam.CFrame = K2:Lerp(stare.cf, e)
		kam.FieldOfView = SC.kamera.fov + (stare.fov - SC.kamera.fov) * e
	end)

	-- zegar sceny
	local ok, blad = pcall(function()
		local t = 0
		local atr = D.scena_test.atrybut_pauzy
		while t < SC.koniec do
			local dt = RunService.Heartbeat:Wait()
			local nt = t + dt
			local pauza = if kont then kont:GetAttribute(atr) else nil
			if type(pauza) == "number" then
				if t >= pauza then
					nt = t
				elseif nt > pauza then
					nt = pauza
				end
			end
			for _, tr in tracki do
				if not tr.zrobione and nt >= tr.t0 then
					local a = 1
					if tr.t1 > tr.t0 then
						a = math.clamp((nt - tr.t0) / (tr.t1 - tr.t0), 0, 1)
					end
					tr.fn(a, if tr.ost then nt - tr.ost else 0, nt)
					tr.ost = nt
					if nt >= tr.t1 then
						tr.zrobione = true
					end
				end
			end
			t = nt
			if kont then
				kont:SetAttribute("ScenaCzas", math.floor(t * 100) / 100)
			end
		end
	end)
	if not ok then
		warn("[BramaKlodka] scenka przerwana: " .. tostring(blad))
	end

	-- sprzątanie: wrota otwarte na stałe, kamera i sterowanie wracają, klucz i dymek znikają, szczątki zostają chwilę
	S.ustawKat(b, 1)
	b.alfa = 1
	kam.CFrame = stare.cf
	kam.FieldOfView = stare.fov
	kam.CameraType = stare.typ
	if dymekKotwica then
		dymekKotwica:Destroy()
	end
	for _, c in klucz do
		c.part:Destroy()
	end
	for _, i in iskry do
		i.part:Destroy()
	end
	if kont then
		kont:SetAttribute("ScenaCzas", nil)
	end
	if opcje.po then
		opcje.po()
	end
	task.delay(SC.sprzatanie_po_s, function()
		S.usunZamek(zamek)
	end)
	return ok
end

return S
