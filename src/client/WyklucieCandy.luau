--!nonstrict
--[[
	WyklucieCandy — scenka wyklucia jajek Candy Sky (Paweł 15.12.2026: „tak, wgraj modele jajek i buduj scenke w studio”;
	uwagi #8, #26, #27, #29, #32 z playtestu). Wzór: filmy swiat/jajka_candy/filmy, układ czasu z swiat/jajka_candy/scena.py.
	Woła ją src/client/JajkoKoroweClient.client.luau dla modeli z atrybutem Candy = true; stare jajka mają starą scenkę.

	Przebieg: kliknięcia (jajko podskakuje coraz wyżej, pęknięcia świecą w barwie krainy) → kolor pęknięć zdradza
	rzadkość → chwila ciszy → BOOM → świecąca sylwetka „WHO IS IT?!” → odsłona z obrotem, rzadkość i prawdziwa szansa →
	pet ląduje przed gniazdem i robi swój popis (PetyProba/Moduly/PopisWyklucia) → karta peta → pet leci do gracza.
	Im rzadszy pet, tym dłużej i mocniej (Common ok. 4 s po ostatnim kliknięciu). ×2 i ×3: wszystkie jajka stoją obok
	siebie i pękają po kolei, najrzadsze na końcu. Kliknięcie po odsłonie przyspiesza scenkę.

	Efekty według skilla animacje-i-efekty: miękkie światło, fale, iskry, słup, konfetti od Epic — bez kolczastych gwiazd.
	Wszystko lokalnie, części zakotwiczone, jedna pula na jajko, tworzona na czas scenki.

	Paweł 22.12 („ulepszanie efektów otwierania jaj dla każdego biomu”): duże sceny krain z brył są w module WyklucieSceny
	(las rośnie wokół jajka, bąbel je połyka, pnącze oplata…); tu zostaje wspólny przebieg i drobne cząstki (MOTYWY).

	WC.nowe(model) → j                 jajko gotowe do scenki (wołaj, gdy części stoją na swoich miejscach)
	WC.graj(j, wyniki, N, mojeJajko)   gra całą scenkę i wraca po niej; N = narzędzia z JajkoKoroweClient
	WC.przerwij(j)                     kończy scenkę innego gracza (bo ja właśnie otwieram to jajko)
]]
local RunService = game:GetService("RunService")
local TS = game:GetService("TweenService")
local Players = game:GetService("Players")

local WC = {}

-- sceny krain; bez modułu (albo po błędzie w nim) scenka idzie dalej jak dawniej, z samymi cząstkami
local modulScen = script.Parent:WaitForChild("WyklucieSceny", 5)
local WS: any = nil
if modulScen then
	local ok, w = pcall(require, modulScen)
	WS = if ok then w else nil
	if not ok then
		warn("[WyklucieCandy] sceny krain: " .. tostring(w))
	end
end

-- grafiki już wgrane (assets/manifest.json): KuzniaPoswiata, EncPromienie, KuzniaPierscien
local POSWIATA = "rbxassetid://124841234571968"
local PROMIENIE = "rbxassetid://133887688365140"
local PIERSCIEN = "rbxassetid://138711758310934"
local LISC = "rbxassetid://74456731614971" -- KuzniaSklLisc (assets/manifest.json, wgrany wcześniej; zielony, nie do barwienia)
local KULA = "rbxasset://textures/particles/explosion01_implosion_main.dds"
local DYM = "rbxasset://textures/particles/smoke_main.dds"
local LG = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local FREDOKA = Font.new("rbxasset://fonts/families/FredokaOne.json")
local KONTUR = Color3.fromRGB(26, 30, 58)
local GRANAT = Color3.fromRGB(22, 28, 74)
local BIEL = Color3.new(1, 1, 1)

local RANGA = { pospolity = 0, zwykly = 1, rzadki = 2, epicki = 3, legendarny = 4, unikat = 4 } -- unikat: jajko premium (D-332)
-- czas po wybuchu (mnożnik), ładowanie przed wybuchem [s], odłamki, iskry, konfetti, promienie [m], słup [m], błysk, wstrząs
local EF = {
	[0] = { tempo = 0.6, lad = 0.35, odl = 10, iskry = 14, konf = 0, prom = 5.0, slup = 0, blysk = 4.5, wstrzas = 0.1 },
	[1] = { tempo = 0.65, lad = 0.4, odl = 12, iskry = 18, konf = 0, prom = 5.6, slup = 0, blysk = 5, wstrzas = 0.12 },
	[2] = { tempo = 0.8, lad = 0.65, odl = 14, iskry = 24, konf = 0, prom = 6.6, slup = 0, blysk = 5.5, wstrzas = 0.16 },
	[3] = { tempo = 0.92, lad = 0.95, odl = 16, iskry = 32, konf = 30, prom = 8.0, slup = 6, blysk = 6.5, wstrzas = 0.25 },
	[4] = { tempo = 1.0, lad = 1.35, odl = 18, iskry = 40, konf = 60, prom = 9.6, slup = 9.5, blysk = 8, wstrzas = 0.4 },
}
-- kraina jajka (motyw efektów otwierania): atrybut Biom modelu, bez niego JajkoId, bez obu — Las (jajko korowe)
local KRAINA_JAJKA = { jajko_lesne = "las", jajko_bagienne = "bagno", jajko_dzungli = "dzungla", jajko_pustyni = "pustynia", jajko_gor = "gory",
	jajko_lodowca = "lodowiec" }
local ZAPOWIEDZ = { [0] = "ALMOST!", [1] = "ALMOST!", [2] = "OOH! BLUE GLOW?!", [3] = "WHOA! PURPLE GLOW?!", [4] = "NO WAY! GOLD GLOW?!" }
local ZAPOWIEDZ_UNIKAT = "NO WAY! PINK GLOW?!" -- Unique świeci na różowo, nie na złoto
local CZEKAJ_NA_KLIK = 5 -- bez kliknięcia scenka idzie dalej sama
local SZYBKO = 2.6 -- ile razy szybciej idzie końcówka po kliknięciu gracza
local ODSTEP = 4.6 -- odstęp jajek przy ×2 i ×3 [m pliku]

------------------------------------------------------------------ drobiazgi
local function lerp(a: number, b: number, u: number): number
	return a + (b - a) * u
end
local function zacisk(x: number): number
	return math.clamp(x, 0, 1)
end
local function wyjscie(x: number): number
	return 1 - (1 - zacisk(x)) ^ 4
end
local function gladko(x: number): number
	x = zacisk(x)
	return x * x * (3 - 2 * x)
end
local function sprezyscie(x: number): number
	x = zacisk(x)
	return 1 + 2.9 * (x - 1) ^ 3 + 1.9 * (x - 1) ^ 2
end
local function jasniej(c: Color3, u: number): Color3
	return c:Lerp(BIEL, u)
end
local function los(a: number, b: number): number
	return a + (b - a) * math.random()
end
local function ciag(...): NumberSequence
	local a, k = { ... }, {}
	for i = 1, #a, 2 do
		table.insert(k, NumberSequenceKeypoint.new(a[i], a[i + 1]))
	end
	return NumberSequence.new(k)
end

local function czesc(nazwa: string, rodzic: Instance, klasa: string?): any
	local p: any = Instance.new(klasa or "Part")
	p.Name = nazwa
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.SmoothPlastic
	p.Transparency = 1
	p.Size = Vector3.new(0.1, 0.1, 0.1)
	p.Parent = rodzic
	return p
end

local CZESCI_JAJA = { "Egg", "ShellBottom", "ShellTopLeft", "ShellTopRight" }

------------------------------------------------------------------ jajko
function WC.nowe(m: Model): any
	local korzen = m.PrimaryPart or m:FindFirstChild("Korzen")
	local jajo = m:FindFirstChild("Egg")
	if not (korzen and korzen:IsA("BasePart") and jajo and jajo:IsA("BasePart")) then
		return nil
	end
	local s = m:GetScale()
	local j = { model = m, korzen = korzen, skala = s, cz = {}, liscie = {}, blaski = {}, loty = {}, folder = nil, pet = nil,
		amp = 0.6, czest = 7, blask = 0.55, blaskCel = 0.55, roz = 0, przysiad = 0, klik = -10, nr = 0, faza = "spokoj", tBoom = 0,
		barwa = BIEL, barwaCel = BIEL }
	for _, n in CZESCI_JAJA do
		local c = m:FindFirstChild(n)
		if c and c:IsA("BasePart") then
			j.cz[n] = { c = c, rel = korzen.CFrame:ToObjectSpace(c.CFrame), roz = c.Size }
		end
	end
	if not (j.cz.ShellBottom and j.cz.ShellTopLeft and j.cz.ShellTopRight) then
		return nil
	end
	-- Paweł 21.12 (jajko Gór): czapa śniegu „Cap” to osobna siatka — jedzie z jajem, przy wybuchu wylatuje w górę
	local cap = m:FindFirstChild("Cap")
	if cap and cap:IsA("BasePart") then
		j.czapa = { c = cap, rel = korzen.CFrame:ToObjectSpace(cap.CFrame), roz = cap.Size }
	end
	for _, c in m:GetChildren() do
		if c:IsA("BasePart") and string.match(c.Name, "^Leaves%d") then
			table.insert(j.liscie, { c = c, rel = korzen.CFrame:ToObjectSpace(c.CFrame) })
		end
	end
	for _, d in m:GetDescendants() do
		if d:IsA("SurfaceAppearance") then
			table.insert(j.blaski, d)
		end
	end
	-- dno jaja i środek nad korzeniem [studs]
	local e = j.cz.Egg
	j.dno = e.rel.Position.Y - e.roz.Y / 2
	j.srodekY = e.rel.Position.Y
	local kz = m:GetAttribute("KolorZyl")
	j.energia = if typeof(kz) == "Color3" then kz else Color3.fromHex("46F0E2")
	local kw = m:GetAttribute("KolorSkorupy")
	j.skorupa = if typeof(kw) == "Color3" then kw else Color3.fromHex("2F7A52")
	local ko = m:GetAttribute("KolorOdlamka")
	j.odlamek = if typeof(ko) == "Color3" then ko else jasniej(j.energia, 0.2)
	j.barwa, j.barwaCel = j.energia, j.energia
	local biom = m:GetAttribute("Biom")
	local id = m:GetAttribute("JajkoId")
	-- jajko leśne (JajkoKorowePodglad) nie ma ani Biom, ani JajkoId — tak samo w wynikach serwera bez id jajka (LESNE.id)
	j.kraina = if type(biom) == "string" then biom elseif type(id) == "string" then KRAINA_JAJKA[id] else "las"
	return j
end

-- kopia jajka obok (×2 i ×3): części na miejscach spoczynkowych oryginału, nie w trakcie kołysania
local function kopia(j: any, przes: Vector3): any
	local m = j.model:Clone()
	for _, n in { "Rdzen", "Slup swiatla", "Poswiata slupa", "ObrysKomiksowy" } do
		local d = m:FindFirstChild(n)
		if d then
			d:Destroy()
		end
	end
	for n, w in j.cz do
		local c = m:FindFirstChild(n)
		c.CFrame = j.korzen.CFrame * w.rel
		c.Size = w.roz
	end
	m.Name = "JajkoObok"
	m:SetAttribute("JajkoId", nil) -- JajkoKoroweClient ma go nie brać za nowe stanowisko
	m:PivotTo(j.model:GetPivot() + przes)
	m.Parent = workspace
	local k = WC.nowe(m)
	if not k then
		m:Destroy()
		return nil
	end
	k.kopia, k.baza, k.glab = true, m:GetPivot(), 4.4 * k.skala
	return k
end

-- podest kopii: ta sama drewniana skrzynia, na której stoi główne jajko (części mapy „Gniazdo dno”, „Mech”,
-- „Korzeń gniazda”), sklonowana tylko u klienta i przedłużona w dół, bo obok płyty grunt jest niżej
local PODEST = { ["Gniazdo dno"] = true, ["Mech"] = true, ["Korzeń gniazda"] = true }
local function podest(j: any, k: any, przes: Vector3)
	k.podest = {}
	for _, c in workspace:GetPartBoundsInRadius(j.korzen.Position, 5) do
		if PODEST[c.Name] then
			local n = c:Clone()
			n.Anchored, n.CanCollide, n.CanQuery, n.CanTouch = true, false, false, false
			local w = 0
			if c.Name == "Korzeń gniazda" then
				w = 0.9
				n.Size += Vector3.new(0, w, 0)
			end
			n.CFrame = c.CFrame + przes - Vector3.new(0, w / 2 + 0.03, 0)
			n.Parent = workspace
			table.insert(k.podest, { c = n, cf = n.CFrame })
		end
	end
end

-- wjazd spod ziemi (z przestrzeleniem) i zjazd po scence: całe stanowisko kopii — podest, gniazdo i jajo
local WJAZD, ZJAZD = 0.5, 0.45
local function krokStanowiska(j: any, t: number)
	if not j.kopia or not j.tWjazd then
		return
	end
	local y
	if j.tZjazd then
		y = -j.glab * math.clamp((t - j.tZjazd) / ZJAZD, 0, 1) ^ 2
	else
		local u = math.clamp((t - j.tWjazd) / WJAZD, 0, 1)
		y = -j.glab * (1 - sprezyscie(u))
		if u >= 1 then
			y = 0
		end
	end
	if y == j.wys then
		return
	end
	j.wys = y
	local o = Vector3.new(0, y, 0)
	j.model:PivotTo(j.baza + o)
	for _, w in j.podest do
		w.c.CFrame = w.cf + o
	end
end

local function ustawBlask(j: any)
	for _, sa in j.blaski do
		(sa :: any).EmissiveStrength = j.blask
		pcall(function()
			sa.Color, sa.EmissiveTint = BIEL, j.barwa
		end)
	end
end

local function spokoj(j: any)
	for n, w in j.cz do
		w.c.CFrame = j.korzen.CFrame * w.rel
		w.c.Size = w.roz
		w.c.Transparency = if n == "Egg" then 0 else 1
	end
	for _, l in j.liscie do
		l.c.CFrame = j.korzen.CFrame * l.rel
	end
	if j.czapa then
		j.czapa.c.CFrame = j.korzen.CFrame * j.czapa.rel
		j.czapa.c.Size = j.czapa.roz
		j.czapa.c.Transparency = 0
	end
	j.faza, j.roz, j.przysiad, j.nr, j.klik = "spokoj", 0, 0, 0, -10
	j.tint, j.tintCel = 0, 0
	j.amp, j.czest, j.blask, j.blaskCel = 0.6, 7, 0.55, 0.55
	j.barwa, j.barwaCel = j.energia, j.energia
	table.clear(j.loty)
	ustawBlask(j)
end

------------------------------------------------------------------ pula efektów jednego jajka
local function bilbord(rodzic: Instance, przy: BasePart, obraz: string, wglab: number): any
	local b = Instance.new("BillboardGui")
	b.Size = UDim2.fromScale(0.1, 0.1)
	b.StudsOffset = Vector3.new(0, 0, wglab)
	b.LightInfluence = 0
	b.Brightness = 1.4
	b.Adornee = przy
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency = 1
	im.AnchorPoint, im.Position, im.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	im.Image = obraz
	im.ImageTransparency = 1
	im.Parent = b
	b.Parent = rodzic
	return { gui = b, im = im }
end

------------------------------------------------------------------ motywy krain (efekty otwierania jajka)
--[[
	Paweł 21.12: „każde jajko krainy ma mieć własne efekty otwierania, tak jak Peak Egg Gór”. Jeden motyw na krainę
	i ten sam przebieg co śnieg Gór (plan Gór §5): przy kliknięciu osyp i obłok z czubka, od 2. etapu nalot na skorupie,
	od 3. para z czubka, coś unosi się z gniazda i rój krąży wokół skorupy, w 4. rój gęstnieje i bierze barwę rzadkości,
	przy ładowaniu się zacieśnia, przy wybuchu rozlatuje; od Epic opad nad petem. Same miękkie kulki, liście, bąble
	i dym, bez gwiazdek (skill animacje-i-efekty).
	Góry: śnieg i zamieć (wygląd bez zmian). Las: liście i świetliki. Bagno: bąble i mgła. Dżungla: pyłek i motyle.
	Pustynia: piasek i żar. Kraina: atrybut Biom, bez niego JajkoId (KRAINA_JAJKA), bez obu Las.
	Motyw zwraca stół: osyp, oblok, nalot, para, grunt, wybuch, opad (do tego wybuch2 i opad2), platki (rój), ruch (jak
	krąży rój), tempa (para i grunt w etapach 3 i 4), smuga (barwa smug przed rzadkością), dzw (dźwięk przy wybuchu).
]]
local function emiter(rodzic: Instance, w: any): ParticleEmitter
	local e: any = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.Rate = 0
	e.LightInfluence = 0
	e.Texture = KULA
	for k, v in w do
		e[k] = v
	end
	e.Parent = rodzic
	return e
end

-- miejsca efektów: czubek jaja (osyp, obłok, para), skorupa (nalot), gniazdo (grunt) i niebo nad jajem (opad)
local function miejscaMotywu(j: any, f: Instance, x: any): any
	local s = j.skala
	local M: any = {}
	M.gora = Instance.new("Attachment")
	local czubek = if j.czapa then j.czapa.rel.Position.Y else j.srodekY + j.cz.Egg.roz.Y * 0.42
	M.gora.Position = Vector3.new(0, czubek - j.srodekY + 0.15 * s, 0)
	M.gora.Parent = x.srodek
	M.skorupa = czesc("NalotSkorupy", f)
	M.skorupa.Size = Vector3.new(1.9, 2.5, 1.9) * s
	M.skorupa.CFrame = x.srodek.CFrame
	M.gniazdo = czesc("ZGniazda", f)
	M.gniazdo.Size = Vector3.new(3.4 * s, 0.1, 3.4 * s)
	M.gniazdo.CFrame = j.korzen.CFrame * CFrame.new(0, 0.15 * s, 0)
	M.niebo = czesc("Opad", f)
	M.niebo.Size = Vector3.new(6 * s, 0.1, 5 * s)
	M.niebo.CFrame = j.korzen.CFrame * CFrame.new(0, j.srodekY + 5 * s, 0)
	return M
end

-- ruch roju: tempo krążenia, bujanie w pionie, krycie, mruganie (świetliki), wznoszenie po spirali od dol do gora
-- (bąble, piasek) z lejkiem (promień u dołu względem góry) i rośnięciem w czasie wznoszenia (bąble)
local function nowyMotyw(baza: Color3, ruch: any?): any
	local r = ruch or {}
	return { moc = 0, mocCel = 0, ciasno = 0, baza = baza, kol = baza, kolCel = baza, platki = {},
		tempa = { para = { 6, 9 }, grunt = { 12, 20 } },
		ruch = { tempo = r.tempo or 1, buja = r.buja or 0.2, krycie = r.krycie or 0.95, mrug = r.mrug or 0, wznos = r.wznos or 0,
			dol = r.dol or -1.2, gora = r.gora or 1.4, lejek = r.lejek or 1, rosnie = r.rosnie or false } }
end

-- rój kulek wokół skorupy (płatki śniegu, świetliki, bąble, ziarnka piasku); w.smuga = długość smugi albo nic
local function roj(sn: any, f: Instance, s: number, ile: number, w: any)
	for i = 1, ile do
		local p = czesc(w.nazwa, f)
		p.Shape = Enum.PartType.Ball
		p.Size = Vector3.one * los(w.roz[1], w.roz[2]) * s
		p.Color = sn.baza
		if w.neon then
			p.Material = Enum.Material.Neon
		end
		local tr: any = nil
		if w.smuga then
			local g, d = Instance.new("Attachment"), Instance.new("Attachment")
			g.Position, d.Position = Vector3.new(0, 0.05 * s, 0), Vector3.new(0, -0.05 * s, 0)
			g.Parent, d.Parent = p, p
			tr = Instance.new("Trail")
			tr.Attachment0, tr.Attachment1 = g, d
			tr.Lifetime, tr.FaceCamera = w.smuga, true
			tr.LightEmission, tr.LightInfluence = w.blask or 0.15, 0
			tr.Transparency = ciag(0, 0.35, 1, 1)
			tr.Color = ColorSequence.new(w.smugaKol or sn.baza)
			tr.Enabled = false
			tr.Parent = p
		end
		local rr, hh = w.r or { 1.35, 1.95 }, w.h or { -1.1, 1.0 }
		sn.platki[i] = { c = p, t = tr, roz = p.Size, kat = los(0, math.pi * 2), wir = los(2.6, 3.6), r = los(rr[1], rr[2]),
			h = los(hh[1], hh[2]), fal = los(1.5, 3), prog = (i - 1) / ile * 0.7, mix = los(0.55, 1) }
	end
end

-- motyle Dżungli: ciałko i dwa skrzydła na zawiasie wzdłuż ciała, lecą przodem w kierunku krążenia
local function motyle(sn: any, f: Instance, s: number, barwy: { Color3 })
	for i, kol in barwy do
		local cialo = czesc("Motyl", f)
		cialo.Shape = Enum.PartType.Ball
		cialo.Size = Vector3.one * 0.1 * s
		cialo.Color = Color3.fromRGB(70, 44, 80)
		local sk = {}
		for k = 1, 4 do -- 1–2 większe z przodu, 3–4 mniejsze z tyłu
			local p = czesc("Skrzydlo", f)
			local m = Instance.new("SpecialMesh") -- zaokrąglone: płaskie prostokąty wyglądały w Play jak deseczki (22.12)
			m.MeshType = Enum.MeshType.Sphere
			m.Parent = p
			p.Size = (if k <= 2 then Vector3.new(0.46, 0.07, 0.36) else Vector3.new(0.32, 0.07, 0.28)) * s
			p.Color = if k <= 2 then kol else kol:Lerp(BIEL, 0.35)
			sk[k] = { c = p, st = if k % 2 == 1 then 1 else -1, tyl = if k <= 2 then -0.12 * s else 0.17 * s, jasne = if k <= 2 then 0 else 0.35 }
		end
		sn.platki[i] = { c = cialo, skrzydla = sk, baza = kol, kat = los(0, math.pi * 2), wir = los(1.6, 2.4), r = los(1.5, 2.1),
			h = los(0.1, 1.7), fal = los(1.2, 2.2), trzep = los(11, 14), prog = (i - 1) / #barwy * 0.7, mix = los(0.05, 0.2) }
	end
end

local MOTYWY: any = {}

-- Góry (Paweł 21.12, plan Gór §5 „Scenka wyklucia”): śnieżne akcenty jajka z czapą śniegu (Cap). Osyp z czapy przy
-- kliknięciu, szron na skorupie, zimna para z czubka i śnieg unoszący się z gniazda, zamieć płatków wokół skorupy
-- (z bieli w barwę rzadkości), wybuch śniegu, od Epic opad płatków.
MOTYWY.gory = function(j: any, f: Instance, x: any, przyS: Attachment): any
	local s = j.skala
	local SNIEG, LOD = Color3.fromRGB(244, 250, 255), Color3.fromRGB(150, 214, 255)
	local sn = nowyMotyw(SNIEG)
	local M = miejscaMotywu(j, f, x)
	sn.osyp = emiter(M.gora, { Size = ciag(0, 0.24 * s, 1, 0.12 * s), Speed = NumberRange.new(1.6 * s, 3.2 * s), Drag = 1.2,
		SpreadAngle = Vector2.new(70, 70), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, -9 * s, 0),
		Lifetime = NumberRange.new(0.6, 1.0), LightEmission = 0.05, Color = ColorSequence.new(SNIEG, LOD),
		Transparency = ciag(0, 0, 0.8, 0.15, 1, 1) })
	sn.oblok = emiter(M.gora, { Texture = DYM, Size = ciag(0, 0.5 * s, 1, 1.5 * s), Speed = NumberRange.new(1 * s, 2.2 * s), Drag = 3,
		SpreadAngle = Vector2.new(180, 60), Lifetime = NumberRange.new(0.45, 0.75), Color = ColorSequence.new(BIEL),
		Transparency = ciag(0, 0.25, 1, 1), RotSpeed = NumberRange.new(-40, 40), Rotation = NumberRange.new(0, 360) })
	sn.para = emiter(M.gora, { Texture = DYM, Size = ciag(0, 0.7 * s, 1, 2.4 * s), Speed = NumberRange.new(1.2 * s, 2.4 * s), Drag = 1.5,
		SpreadAngle = Vector2.new(20, 20), EmissionDirection = Enum.NormalId.Top, Lifetime = NumberRange.new(0.9, 1.4),
		Color = ColorSequence.new(Color3.fromRGB(236, 248, 255), Color3.fromRGB(196, 230, 255)), Transparency = ciag(0, 1, 0.2, 0.35, 1, 1),
		RotSpeed = NumberRange.new(-30, 30), Rotation = NumberRange.new(0, 360) })
	sn.nalot = emiter(M.skorupa, { Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		Speed = NumberRange.new(0), Lifetime = NumberRange.new(1.2, 2.0), LightEmission = 0.25, Color = ColorSequence.new(BIEL, LOD),
		Size = ciag(0, 0, 0.2, 0.22 * s, 0.8, 0.16 * s, 1, 0), Transparency = ciag(0, 0.1, 0.8, 0.2, 1, 1) })
	sn.grunt = emiter(M.gniazdo, { EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(1.2 * s, 2.6 * s), Drag = 0.8,
		Acceleration = Vector3.new(0, 0.6 * s, 0), Lifetime = NumberRange.new(1.0, 1.6), LightEmission = 0.05, Color = ColorSequence.new(SNIEG, LOD),
		Size = ciag(0, 0, 0.2, 0.2 * s, 1, 0), Transparency = ciag(0, 1, 0.15, 0.1, 0.8, 0.3, 1, 1) })
	sn.wybuch = emiter(przyS, { Size = ciag(0, 0.2 * s, 1, 0.08 * s), Speed = NumberRange.new(5 * s, 10 * s), Drag = 2.5,
		SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -6 * s, 0), Lifetime = NumberRange.new(1.0, 1.8),
		LightEmission = 0.05, Color = ColorSequence.new(SNIEG, LOD), Transparency = ciag(0, 0, 0.75, 0.15, 1, 1) })
	sn.opad = emiter(M.niebo, { EmissionDirection = Enum.NormalId.Bottom, Speed = NumberRange.new(1.2 * s, 2.2 * s),
		Acceleration = Vector3.new(0, -0.8 * s, 0), Lifetime = NumberRange.new(2.4, 3.4), LightEmission = 0.1,
		Size = ciag(0, 0.12 * s, 1, 0.1 * s), Transparency = ciag(0, 1, 0.1, 0.05, 0.85, 0.2, 1, 1),
		RotSpeed = NumberRange.new(-60, 60) })
	-- zamieć: pula płatków krążących wokół skorupy, każdy ze smugą wiatru
	roj(sn, f, s, 14, { nazwa = "Zamiec", roz = { 0.12, 0.2 }, smuga = 0.28 })
	sn.dzw = { "dzingiel", 0.3, 1.7 } -- mały dzwonek
	return sn
end

-- liście jako cząstki (grafika zielona, więc bez barwienia)
local function liscie(rodzic: Instance, w: any): ParticleEmitter
	w.Texture, w.LightInfluence = LISC, 0.4
	w.Rotation = w.Rotation or NumberRange.new(0, 360)
	return emiter(rodzic, w)
end

-- Las („las się budzi”): liście sypią się z czubka, skorupę porasta świetlisty mech, z gniazda podrywają się liście,
-- wokół skorupy krążą mrugające świetliki; wybuch liści i świetlików; od Epic świetliste kulki w barwie rzadkości i liście z góry
MOTYWY.las = function(j: any, f: Instance, x: any, przyS: Attachment): any
	local s = j.skala
	local SWIATLO, ZIELEN, MECH = Color3.fromRGB(222, 246, 84), Color3.fromRGB(120, 214, 90), Color3.fromRGB(54, 150, 80)
	local sn = nowyMotyw(SWIATLO, { mrug = 2.6, buja = 0.35, tempo = 0.7 })
	sn.smuga = SWIATLO
	local M = miejscaMotywu(j, f, x)
	sn.osyp = liscie(M.gora, { Size = ciag(0, 0.2 * s, 1, 0.16 * s), Speed = NumberRange.new(1.4 * s, 2.8 * s), Drag = 1.6,
		SpreadAngle = Vector2.new(70, 70), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, -5 * s, 0),
		Lifetime = NumberRange.new(0.9, 1.4), RotSpeed = NumberRange.new(-220, 220), Transparency = ciag(0, 0, 0.8, 0.1, 1, 1) })
	sn.oblok = emiter(M.gora, { Size = ciag(0, 0.16 * s, 1, 0), Speed = NumberRange.new(1.5 * s, 3 * s), Drag = 3,
		SpreadAngle = Vector2.new(180, 180), Lifetime = NumberRange.new(0.5, 0.9), LightEmission = 0.3,
		Color = ColorSequence.new(SWIATLO, ZIELEN), Transparency = ciag(0, 0, 0.7, 0.2, 1, 1) })
	-- świetliki wzlatują z czubka i mrugają
	sn.para = emiter(M.gora, { Size = ciag(0, 0, 0.15, 0.14 * s, 0.85, 0.12 * s, 1, 0), Speed = NumberRange.new(0.8 * s, 1.6 * s), Drag = 1,
		SpreadAngle = Vector2.new(35, 35), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, 0.3 * s, 0),
		Lifetime = NumberRange.new(1.3, 2.0), LightEmission = 0.3, Color = ColorSequence.new(SWIATLO),
		Transparency = ciag(0, 1, 0.15, 0.1, 0.35, 0.65, 0.5, 0.1, 0.7, 0.6, 0.85, 0.15, 1, 1) })
	-- świetlisty mech porasta skorupę
	sn.nalot = emiter(M.skorupa, { Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		Speed = NumberRange.new(0), Lifetime = NumberRange.new(1.2, 2.0), LightEmission = 0.2, Color = ColorSequence.new(SWIATLO, MECH),
		Size = ciag(0, 0, 0.2, 0.2 * s, 0.8, 0.15 * s, 1, 0), Transparency = ciag(0, 0.1, 0.8, 0.2, 1, 1) })
	sn.grunt = liscie(M.gniazdo, { EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(1.2 * s, 2.4 * s), Drag = 0.8,
		Acceleration = Vector3.new(0, 0.3 * s, 0), Lifetime = NumberRange.new(1.1, 1.7), RotSpeed = NumberRange.new(-180, 180),
		Size = ciag(0, 0, 0.2, 0.17 * s, 1, 0.12 * s), Transparency = ciag(0, 1, 0.15, 0, 0.8, 0.2, 1, 1) })
	sn.tempa = { para = { 5, 8 }, grunt = { 5, 9 } }
	sn.wybuch = liscie(przyS, { Size = ciag(0, 0.26 * s, 1, 0.18 * s), Speed = NumberRange.new(5 * s, 10 * s), Drag = 2.5,
		SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -5 * s, 0), Lifetime = NumberRange.new(1.2, 2.0),
		RotSpeed = NumberRange.new(-260, 260), Transparency = ciag(0, 0, 0.8, 0.1, 1, 1) })
	sn.wybuch2 = emiter(przyS, { Size = ciag(0, 0.16 * s, 1, 0.06 * s), Speed = NumberRange.new(3 * s, 7 * s), Drag = 3,
		SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, 0.6 * s, 0), Lifetime = NumberRange.new(1.0, 1.8),
		LightEmission = 0.3, Color = ColorSequence.new(SWIATLO), Transparency = ciag(0, 0, 0.5, 0.5, 0.7, 0.1, 1, 1) })
	sn.opad = emiter(M.niebo, { EmissionDirection = Enum.NormalId.Bottom, Speed = NumberRange.new(1 * s, 2 * s),
		Acceleration = Vector3.new(0, -0.5 * s, 0), Lifetime = NumberRange.new(2.4, 3.4), LightEmission = 0.2,
		Size = ciag(0, 0.14 * s, 1, 0.1 * s), Transparency = ciag(0, 1, 0.1, 0.05, 0.85, 0.2, 1, 1) })
	sn.opad2 = liscie(M.niebo, { EmissionDirection = Enum.NormalId.Bottom, Speed = NumberRange.new(1 * s, 1.8 * s),
		Acceleration = Vector3.new(0, -0.6 * s, 0), Lifetime = NumberRange.new(2.6, 3.6), RotSpeed = NumberRange.new(-140, 140),
		Size = ciag(0, 0.2 * s, 1, 0.16 * s), Transparency = ciag(0, 1, 0.1, 0, 0.85, 0.1, 1, 1) })
	roj(sn, f, s, 12, { nazwa = "Swietlik", roz = { 0.16, 0.22 }, neon = true, smuga = 0.45, blask = 0.3, h = { -0.5, 1.4 } })
	sn.dzw = { "czar", 0.3, 1.5 }
	return sn
end

-- Bagno („bagno bulgocze”): bąbelki pękają u czubka, na skorupie nabrzmiewają bąble, z czubka sączy się mgła, a z gniazda
-- pełznie nisko nad ziemią; wokół skorupy wznoszą się po spirali półprzezroczyste bąble; wybuch to plusk szlamu i chmura
-- bąbli; od Epic bąble w barwie rzadkości wznoszą się z bagna wokół peta
MOTYWY.bagno = function(j: any, f: Instance, x: any, przyS: Attachment): any
	local s = j.skala
	local BANKA, LIMONKA = Color3.fromRGB(196, 255, 150), Color3.fromRGB(150, 236, 70)
	local MGLA, BLOTO = Color3.fromRGB(176, 214, 168), Color3.fromRGB(96, 150, 70)
	local sn = nowyMotyw(BANKA, { krycie = 0.75, wznos = 0.3, dol = -1.1, gora = 1.7, lejek = 0.85, rosnie = true, tempo = 0.45 })
	local M = miejscaMotywu(j, f, x)
	M.niebo.CFrame = j.korzen.CFrame * CFrame.new(0, 0.2 * s, 0) -- bąble wznoszą się z ziemi zamiast opadać
	sn.osyp = emiter(M.gora, { Texture = PIERSCIEN, Size = ciag(0, 0.08 * s, 0.7, 0.3 * s, 1, 0.4 * s), Speed = NumberRange.new(1.6 * s, 3.4 * s),
		Drag = 1.5, SpreadAngle = Vector2.new(80, 80), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, 1 * s, 0),
		Lifetime = NumberRange.new(0.5, 0.9), LightEmission = 0.3, Color = ColorSequence.new(BANKA, LIMONKA),
		Transparency = ciag(0, 0.1, 0.85, 0.25, 1, 1) })
	sn.oblok = emiter(M.gora, { Texture = DYM, Size = ciag(0, 0.5 * s, 1, 1.6 * s), Speed = NumberRange.new(0.8 * s, 1.8 * s), Drag = 3,
		SpreadAngle = Vector2.new(180, 60), Lifetime = NumberRange.new(0.6, 1.0), Color = ColorSequence.new(MGLA),
		Transparency = ciag(0, 0.35, 1, 1), RotSpeed = NumberRange.new(-40, 40), Rotation = NumberRange.new(0, 360) })
	sn.para = emiter(M.gora, { Texture = DYM, Size = ciag(0, 0.8 * s, 1, 2.8 * s), Speed = NumberRange.new(0.6 * s, 1.4 * s), Drag = 1.2,
		SpreadAngle = Vector2.new(25, 25), EmissionDirection = Enum.NormalId.Top, Lifetime = NumberRange.new(1.4, 2.2),
		Color = ColorSequence.new(MGLA, Color3.fromRGB(150, 200, 140)), Transparency = ciag(0, 1, 0.25, 0.3, 1, 1),
		RotSpeed = NumberRange.new(-20, 20), Rotation = NumberRange.new(0, 360) })
	sn.nalot = emiter(M.skorupa, { Texture = PIERSCIEN, Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.7, 1.3), LightEmission = 0.3, Color = ColorSequence.new(BANKA, LIMONKA),
		Size = ciag(0, 0, 0.85, 0.22 * s, 1, 0.3 * s), Transparency = ciag(0, 0.2, 0.85, 0.25, 1, 1) })
	sn.grunt = emiter(M.gniazdo, { Texture = DYM, EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(0.4 * s, 1 * s),
		SpreadAngle = Vector2.new(75, 75), Drag = 1, Acceleration = Vector3.new(0, -0.15 * s, 0), Lifetime = NumberRange.new(1.8, 2.6),
		Color = ColorSequence.new(MGLA), Size = ciag(0, 1.2 * s, 1, 3.4 * s), Transparency = ciag(0, 1, 0.3, 0.5, 1, 1),
		RotSpeed = NumberRange.new(-15, 15), Rotation = NumberRange.new(0, 360) })
	sn.tempa = { para = { 5, 8 }, grunt = { 4, 7 } }
	sn.wybuch = emiter(przyS, { Size = ciag(0, 0.2 * s, 1, 0.08 * s), Speed = NumberRange.new(5 * s, 10 * s), Drag = 2.5,
		SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -9 * s, 0), Lifetime = NumberRange.new(0.8, 1.4),
		LightEmission = 0.1, Color = ColorSequence.new(LIMONKA, BLOTO), Transparency = ciag(0, 0, 0.75, 0.15, 1, 1) })
	sn.wybuch2 = emiter(przyS, { Texture = PIERSCIEN, Size = ciag(0, 0.1 * s, 0.8, 0.34 * s, 1, 0.42 * s), Speed = NumberRange.new(2 * s, 5 * s),
		Drag = 3, SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, 1.2 * s, 0), Lifetime = NumberRange.new(0.9, 1.5),
		LightEmission = 0.3, Color = ColorSequence.new(BANKA), Transparency = ciag(0, 0.1, 0.85, 0.25, 1, 1) })
	sn.opad = emiter(M.niebo, { Texture = PIERSCIEN, EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(0.8 * s, 1.6 * s),
		Acceleration = Vector3.new(0, 0.6 * s, 0), Lifetime = NumberRange.new(2.2, 3.2), LightEmission = 0.3,
		Size = ciag(0, 0.08 * s, 0.8, 0.24 * s, 1, 0.32 * s), Transparency = ciag(0, 1, 0.1, 0.1, 0.85, 0.25, 1, 1) })
	roj(sn, f, s, 10, { nazwa = "Babel", roz = { 0.2, 0.34 } })
	sn.osypIle = 0.45 -- mniej, za to większe (22.12: drobne kółka zlewały się w jedną plamę nad jajkiem)
	sn.dzw = { "plusk", 0.45, 0.8 }
	return sn
end

-- Dżungla („dżungla kwitnie”): pyłek prószy z czubka, na skorupie rozkwitają różowe i pomarańczowe kropki, złoty pyłek
-- unosi się z czubka, z gniazda podrywają się liście, wokół skorupy krążą motyle; wybuch płatków, pyłku i liści;
-- od Epic pyłek w barwie rzadkości i liście z góry
MOTYWY.dzungla = function(j: any, f: Instance, x: any, przyS: Attachment): any
	local s = j.skala
	local PYLEK, ROZ = Color3.fromRGB(255, 214, 70), Color3.fromRGB(255, 104, 186)
	local POMAR, TURKUS = Color3.fromRGB(255, 150, 50), Color3.fromRGB(70, 200, 255)
	local sn = nowyMotyw(PYLEK, { buja = 0.45, tempo = 0.55 })
	local M = miejscaMotywu(j, f, x)
	sn.osyp = emiter(M.gora, { Size = ciag(0, 0.13 * s, 1, 0.06 * s), Speed = NumberRange.new(1.2 * s, 2.6 * s), Drag = 2,
		SpreadAngle = Vector2.new(70, 70), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, -2.5 * s, 0),
		Lifetime = NumberRange.new(0.8, 1.3), LightEmission = 0.2, Color = ColorSequence.new(PYLEK, POMAR),
		Transparency = ciag(0, 0, 0.8, 0.15, 1, 1) })
	sn.oblok = emiter(M.gora, { Texture = DYM, Size = ciag(0, 0.4 * s, 1, 1.3 * s), Speed = NumberRange.new(0.8 * s, 2 * s), Drag = 3,
		SpreadAngle = Vector2.new(180, 60), Lifetime = NumberRange.new(0.5, 0.8), Color = ColorSequence.new(Color3.fromRGB(255, 232, 140)),
		Transparency = ciag(0, 0.4, 1, 1), RotSpeed = NumberRange.new(-40, 40), Rotation = NumberRange.new(0, 360) })
	sn.para = emiter(M.gora, { Size = ciag(0, 0, 0.2, 0.11 * s, 1, 0), Speed = NumberRange.new(0.6 * s, 1.4 * s), Drag = 1,
		SpreadAngle = Vector2.new(40, 40), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, 0.4 * s, 0),
		Lifetime = NumberRange.new(1.4, 2.2), LightEmission = 0.25, Color = ColorSequence.new(PYLEK),
		Transparency = ciag(0, 1, 0.2, 0.1, 0.8, 0.3, 1, 1) })
	sn.nalot = emiter(M.skorupa, { Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		Speed = NumberRange.new(0), Lifetime = NumberRange.new(1.2, 2.0), LightEmission = 0.15, Color = ColorSequence.new(ROZ, POMAR),
		Size = ciag(0, 0, 0.25, 0.24 * s, 0.8, 0.18 * s, 1, 0), Transparency = ciag(0, 0.05, 0.8, 0.2, 1, 1) })
	sn.grunt = liscie(M.gniazdo, { EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(1.2 * s, 2.4 * s), Drag = 0.8,
		Acceleration = Vector3.new(0, 0.3 * s, 0), Lifetime = NumberRange.new(1.1, 1.7), RotSpeed = NumberRange.new(-180, 180),
		Size = ciag(0, 0, 0.2, 0.17 * s, 1, 0.12 * s), Transparency = ciag(0, 1, 0.15, 0, 0.8, 0.2, 1, 1) })
	sn.tempa = { para = { 6, 9 }, grunt = { 4, 7 } }
	sn.wybuch = emiter(przyS, { Size = ciag(0, 0.2 * s, 1, 0.1 * s), Speed = NumberRange.new(5 * s, 10 * s), Drag = 2.5,
		SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -4 * s, 0), Lifetime = NumberRange.new(1.0, 1.8),
		LightEmission = 0.15, Color = ColorSequence.new(ROZ, PYLEK), Transparency = ciag(0, 0, 0.75, 0.15, 1, 1) })
	sn.wybuch2 = liscie(przyS, { Size = ciag(0, 0.24 * s, 1, 0.16 * s), Speed = NumberRange.new(4 * s, 8 * s), Drag = 2.5,
		SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -5 * s, 0), Lifetime = NumberRange.new(1.2, 2.0),
		RotSpeed = NumberRange.new(-260, 260), Transparency = ciag(0, 0, 0.8, 0.1, 1, 1) })
	sn.opad = emiter(M.niebo, { EmissionDirection = Enum.NormalId.Bottom, Speed = NumberRange.new(1 * s, 2 * s),
		Acceleration = Vector3.new(0, -0.5 * s, 0), Lifetime = NumberRange.new(2.4, 3.4), LightEmission = 0.2,
		Size = ciag(0, 0.12 * s, 1, 0.08 * s), Transparency = ciag(0, 1, 0.1, 0.05, 0.85, 0.2, 1, 1) })
	sn.opad2 = liscie(M.niebo, { EmissionDirection = Enum.NormalId.Bottom, Speed = NumberRange.new(1 * s, 1.8 * s),
		Acceleration = Vector3.new(0, -0.6 * s, 0), Lifetime = NumberRange.new(2.6, 3.6), RotSpeed = NumberRange.new(-140, 140),
		Size = ciag(0, 0.2 * s, 1, 0.16 * s), Transparency = ciag(0, 1, 0.1, 0, 0.85, 0.1, 1, 1) })
	motyle(sn, f, s, { ROZ, POMAR, TURKUS, PYLEK, ROZ, TURKUS, POMAR, PYLEK })
	sn.dzw = { "brzdek", 0.35, 1.2 }
	return sn
end

-- Pustynia („piasek i żar”): piasek sypie się z czubka, na skorupie żarzy się żar, z czubka wzlatują iskry żaru, piasek
-- podrywa się z gniazda, wokół skorupy wiruje piaskowy wir (lejek, wąski u dołu); wybuch piasku i iskier;
-- od Epic złoty piasek w barwie rzadkości z góry
MOTYWY.pustynia = function(j: any, f: Instance, x: any, przyS: Attachment): any
	local s = j.skala
	local PIASEK, PIASEK2 = Color3.fromRGB(242, 204, 128), Color3.fromRGB(214, 160, 90)
	local ZAR, ZLOTO = Color3.fromRGB(255, 120, 40), Color3.fromRGB(255, 196, 60)
	local sn = nowyMotyw(PIASEK, { wznos = 0.55, dol = -1.4, gora = 1.5, lejek = 0.5, tempo = 1.7, buja = 0 })
	local M = miejscaMotywu(j, f, x)
	sn.osyp = emiter(M.gora, { Size = ciag(0, 0.1 * s, 1, 0.06 * s), Speed = NumberRange.new(0.8 * s, 2.2 * s), Drag = 1,
		SpreadAngle = Vector2.new(55, 55), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, -10 * s, 0),
		Lifetime = NumberRange.new(0.6, 1.0), LightEmission = 0, Color = ColorSequence.new(PIASEK, PIASEK2),
		Transparency = ciag(0, 0, 0.8, 0.1, 1, 1) })
	sn.oblok = emiter(M.gora, { Texture = DYM, Size = ciag(0, 0.5 * s, 1, 1.5 * s), Speed = NumberRange.new(1 * s, 2.2 * s), Drag = 3,
		SpreadAngle = Vector2.new(180, 60), Lifetime = NumberRange.new(0.45, 0.75), Color = ColorSequence.new(Color3.fromRGB(236, 206, 150)),
		Transparency = ciag(0, 0.3, 1, 1), RotSpeed = NumberRange.new(-40, 40), Rotation = NumberRange.new(0, 360) })
	sn.para = emiter(M.gora, { Size = ciag(0, 0.12 * s, 1, 0), Speed = NumberRange.new(1 * s, 2.2 * s), Drag = 1.2,
		SpreadAngle = Vector2.new(30, 30), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, 0.8 * s, 0),
		Lifetime = NumberRange.new(1.0, 1.6), LightEmission = 0.35, Color = ColorSequence.new(ZLOTO, ZAR),
		Transparency = ciag(0, 0, 0.5, 0.3, 0.6, 0, 1, 1) })
	sn.nalot = emiter(M.skorupa, { Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.8, 1.4), LightEmission = 0.35, Color = ColorSequence.new(ZLOTO, ZAR),
		Size = ciag(0, 0, 0.2, 0.18 * s, 1, 0), Transparency = ciag(0, 0.1, 0.5, 0.4, 0.7, 0.1, 1, 1) })
	sn.grunt = emiter(M.gniazdo, { EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(1.4 * s, 2.8 * s), Drag = 1,
		SpreadAngle = Vector2.new(30, 30), Acceleration = Vector3.new(0, -2 * s, 0), Lifetime = NumberRange.new(1.0, 1.5),
		Color = ColorSequence.new(PIASEK, PIASEK2), Size = ciag(0, 0, 0.15, 0.12 * s, 1, 0.06 * s), Transparency = ciag(0, 1, 0.15, 0.1, 0.8, 0.3, 1, 1) })
	sn.tempa = { para = { 8, 12 }, grunt = { 14, 22 } }
	sn.wybuch = emiter(przyS, { Size = ciag(0, 0.18 * s, 1, 0.08 * s), Speed = NumberRange.new(5 * s, 10 * s), Drag = 2.5,
		SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -8 * s, 0), Lifetime = NumberRange.new(1.0, 1.6),
		LightEmission = 0, Color = ColorSequence.new(PIASEK, PIASEK2), Transparency = ciag(0, 0, 0.75, 0.15, 1, 1) })
	sn.wybuch2 = emiter(przyS, { Size = ciag(0, 0.14 * s, 1, 0), Speed = NumberRange.new(2 * s, 5 * s), Drag = 2,
		SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, 1.5 * s, 0), Lifetime = NumberRange.new(1.0, 1.7),
		LightEmission = 0.4, Color = ColorSequence.new(ZLOTO, ZAR), Transparency = ciag(0, 0, 0.6, 0.2, 1, 1) })
	sn.opad = emiter(M.niebo, { EmissionDirection = Enum.NormalId.Bottom, Speed = NumberRange.new(1.4 * s, 2.4 * s),
		Acceleration = Vector3.new(0, -1 * s, 0), Lifetime = NumberRange.new(2.2, 3.2), LightEmission = 0.2,
		Size = ciag(0, 0.09 * s, 1, 0.07 * s), Transparency = ciag(0, 1, 0.1, 0.05, 0.85, 0.2, 1, 1) })
	roj(sn, f, s, 14, { nazwa = "Ziarno", roz = { 0.1, 0.18 }, smuga = 0.22, blask = 0, smugaKol = PIASEK2, r = { 1.3, 1.9 } })
	sn.smuga = PIASEK2 -- przed rzadkością smugi były białe (22.12)
	sn.dzw = { "swist", 0.4, 0.75 }
	return sn
end

-- Lodowiec (kraina jeszcze nie zbudowana; motyw czeka na jajko „jajko_lodowca”, D-322): śnieg jak w Górach, bez czapy
-- STARCANDY EGG (jajko premium, D-332): gwiezdny pył i cukrowa posypka — złoto i róż z polewy, fiolet skorupy
MOTYWY.premium = function(j: any, f: Instance, x: any, przyS: Attachment): any
	local s = j.skala
	local ROZ, ZLOTO, FIOLET = Color3.fromRGB(255, 143, 216), Color3.fromRGB(255, 214, 94), Color3.fromRGB(183, 140, 255)
	local sn = nowyMotyw(ZLOTO, { tempo = 1.1, mrug = 1.6 })
	local M = miejscaMotywu(j, f, x)
	sn.osyp = emiter(M.gora, { Size = ciag(0, 0.2 * s, 1, 0.06 * s), Speed = NumberRange.new(1.6 * s, 3.4 * s), Drag = 1.2,
		SpreadAngle = Vector2.new(70, 70), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, -8 * s, 0),
		Lifetime = NumberRange.new(0.6, 1.0), LightEmission = 0.4, Color = ColorSequence.new(ROZ, ZLOTO), Transparency = ciag(0, 0, 0.8, 0.15, 1, 1) })
	sn.oblok = emiter(M.gora, { Texture = DYM, Size = ciag(0, 0.5 * s, 1, 1.4 * s), Speed = NumberRange.new(1 * s, 2.2 * s), Drag = 3,
		SpreadAngle = Vector2.new(180, 60), Lifetime = NumberRange.new(0.45, 0.75), Color = ColorSequence.new(Color3.fromRGB(255, 214, 240)),
		Transparency = ciag(0, 0.35, 1, 1), RotSpeed = NumberRange.new(-40, 40), Rotation = NumberRange.new(0, 360) })
	sn.para = emiter(M.gora, { Size = ciag(0, 0.18 * s, 1, 0), Speed = NumberRange.new(1.2 * s, 2.4 * s), Drag = 1.2,
		SpreadAngle = Vector2.new(35, 35), EmissionDirection = Enum.NormalId.Top, Lifetime = NumberRange.new(1.0, 1.6), LightEmission = 0.5,
		Color = ColorSequence.new(ZLOTO, FIOLET), Transparency = ciag(0, 0, 0.6, 0.2, 1, 1) })
	sn.nalot = emiter(M.skorupa, { Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.8, 1.5), LightEmission = 0.5, Color = ColorSequence.new(BIEL, ZLOTO),
		Size = ciag(0, 0, 0.2, 0.22 * s, 1, 0), Transparency = ciag(0, 0.1, 0.5, 0.4, 0.7, 0.1, 1, 1) })
	sn.grunt = emiter(M.gniazdo, { EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(1.4 * s, 2.8 * s), Drag = 0.9,
		SpreadAngle = Vector2.new(25, 25), Acceleration = Vector3.new(0, 0.6 * s, 0), Lifetime = NumberRange.new(1.0, 1.6), LightEmission = 0.45,
		Color = ColorSequence.new(FIOLET, ROZ), Size = ciag(0, 0, 0.15, 0.17 * s, 1, 0), Transparency = ciag(0, 1, 0.15, 0.05, 0.8, 0.3, 1, 1) })
	sn.wybuch = emiter(przyS, { Size = ciag(0, 0.24 * s, 1, 0.06 * s), Speed = NumberRange.new(5 * s, 10 * s), Drag = 2.5,
		SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -6 * s, 0), Lifetime = NumberRange.new(1.0, 1.6),
		LightEmission = 0.4, Color = ColorSequence.new(ZLOTO, ROZ), Transparency = ciag(0, 0, 0.75, 0.15, 1, 1) })
	sn.wybuch2 = emiter(przyS, { Size = ciag(0, 0.18 * s, 1, 0), Speed = NumberRange.new(2 * s, 5 * s), Drag = 2,
		SpreadAngle = Vector2.new(180, 180), Lifetime = NumberRange.new(1.0, 1.7), LightEmission = 0.5, Color = ColorSequence.new(FIOLET, BIEL),
		Transparency = ciag(0, 0, 0.6, 0.2, 1, 1) })
	sn.opad = emiter(M.niebo, { EmissionDirection = Enum.NormalId.Bottom, Speed = NumberRange.new(1.4 * s, 2.4 * s),
		Acceleration = Vector3.new(0, -1 * s, 0), Lifetime = NumberRange.new(2.2, 3.2), LightEmission = 0.35,
		Size = ciag(0, 0.14 * s, 1, 0.08 * s), Transparency = ciag(0, 1, 0.1, 0.05, 0.85, 0.2, 1, 1) })
	roj(sn, f, s, 14, { nazwa = "GwiezdnyPyl", roz = { 0.1, 0.17 }, neon = true, smuga = 0.25, blask = 0.4, smugaKol = ROZ, r = { 1.45, 2.05 } })
	sn.smuga = ROZ
	sn.dzw = { "czar", 0.6, 1.2 }
	return sn
end

MOTYWY.lodowiec = function(j: any, f: Instance, x: any, przyS: Attachment): any
	local sn = MOTYWY.gory(j, f, x, przyS)
	sn.dzw = { "dzingiel", 0.35, 1.3 }
	return sn
end

-- wołanie sceny krainy (WyklucieSceny); po błędzie scena znika, a wyklucie idzie dalej
local function scena(j: any, co: string, a: any, b: any)
	local x = j.x
	local S = x and x.scena
	if not S then
		return
	end
	local ok, blad = pcall(WS[co], S, a, b)
	if not ok then
		x.scena = nil
		x.scenaF:Destroy()
		warn("[WyklucieCandy] scena krainy, " .. co .. ": " .. tostring(blad))
	end
end

local function fx(j: any)
	local s = j.skala
	local f = Instance.new("Folder")
	f.Name = "WyklucieFx"
	j.folder = f
	local x: any = {}
	j.x = x
	local root = j.korzen.CFrame
	x.srodek = czesc("Srodek", f)
	x.srodek.CFrame = root * CFrame.new(0, j.srodekY, 0)
	local przyS = Instance.new("Attachment")
	przyS.Parent = x.srodek
	-- za jajkiem: ciemna plama (świat przygasa tylko wokół jajka), poświata i promienie
	x.tlo = bilbord(f, x.srodek, POSWIATA, -5.5 * s)
	x.tlo.im.ImageColor3 = GRANAT
	x.tlo.gui.Brightness = 1
	x.tlo.gui.Size = UDim2.fromScale(17 * s, 13 * s)
	x.promienie = bilbord(f, x.srodek, PROMIENIE, -2.2 * s)
	x.luna = bilbord(f, x.srodek, POSWIATA, -1.9 * s)
	-- przed jajkiem: błysk
	x.blysk = bilbord(f, x.srodek, POSWIATA, 1.6 * s)
	x.blysk.gui.Brightness = 3
	-- rdzeń w skorupie
	x.rdzen = czesc("Rdzen", f)
	x.rdzen.Shape = Enum.PartType.Ball
	x.rdzen.Material = Enum.Material.Neon
	x.lampa = Instance.new("PointLight")
	x.lampa.Range, x.lampa.Brightness, x.lampa.Shadows = 9 * s, 0, false
	x.lampa.Parent = przyS
	-- fale po ziemi: płytki z pierścieniem
	x.fale = {}
	for i = 1, 2 do
		local p = czesc("Fala", f)
		local d = Instance.new("Decal")
		d.Texture = PIERSCIEN
		d.Face = Enum.NormalId.Top
		d.Transparency = 1
		d.Parent = p
		x.fale[i] = { p = p, d = d, t0 = -10, zas = 1 }
	end
	-- słup światła
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.WorldCFrame, a1.WorldCFrame = CFrame.identity, CFrame.identity
	a0.Parent, a1.Parent = x.srodek, x.srodek
	x.slupGora = a1
	a0.Position = Vector3.new(0, j.dno + 0.9 * s - j.srodekY, 0)
	a1.Position = a0.Position
	x.slupy = {}
	for i, szer in { 1.5 * s, 0.6 * s } do
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = a0, a1
		b.FaceCamera = true
		b.LightEmission, b.LightInfluence = if i == 1 then 0.3 else 0.8, 0
		b.Segments = 1
		b.Transparency = ciag(0, 0.35, 0.5, 0.6, 1, 1)
		b.Width0, b.Width1 = 0, 0
		b.ZOffset = -0.6 * s
		b.Parent = x.srodek
		x.slupy[i] = { b = b, szer = szer }
	end
	-- cząstki
	x.iskry = emiter(przyS, { Size = ciag(0, 0.34 * s, 0.6, 0.2 * s, 1, 0), Speed = NumberRange.new(6 * s, 12 * s), Drag = 4,
		SpreadAngle = Vector2.new(180, 180), Lifetime = NumberRange.new(0.5, 1.1), LightEmission = 0.35,
		Transparency = ciag(0, 0.1, 0.7, 0.2, 1, 1), Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = ciag(0, -0.8, 1, 0) })
	x.pyl = emiter(przyS, { Size = ciag(0, 0, 0.2, 0.2 * s, 1, 0), Speed = NumberRange.new(0.5 * s, 1.6 * s), Drag = 1.5,
		SpreadAngle = Vector2.new(180, 180), Lifetime = NumberRange.new(0.9, 1.7), LightEmission = 0.3,
		Transparency = ciag(0, 1, 0.2, 0.15, 0.7, 0.3, 1, 1) })
	x.kurz = emiter(przyS, { Texture = DYM, Size = ciag(0, 0.8 * s, 1, 2.4 * s), Speed = NumberRange.new(3 * s, 5.5 * s), Drag = 4,
		SpreadAngle = Vector2.new(180, 25), Lifetime = NumberRange.new(0.6, 1.1), Color = ColorSequence.new(Color3.fromRGB(232, 246, 242)),
		Transparency = ciag(0, 0.55, 1, 1), RotSpeed = NumberRange.new(-40, 40), Rotation = NumberRange.new(0, 360) })
	x.kula = czesc("Zbieranie", f)
	x.kula.Size = Vector3.one * 4.6 * s
	x.kula.CFrame = x.srodek.CFrame
	x.zbior = emiter(x.kula, { Size = ciag(0, 0.26 * s, 1, 0.1 * s), Speed = NumberRange.new(4.2 * s, 5 * s), Lifetime = NumberRange.new(0.36, 0.44),
		Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, LightEmission = 0.4,
		ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = ciag(0, -1, 1, -1),
		Transparency = ciag(0, 1, 0.25, 0.1, 1, 0.4) })
	-- odłamki skorupy: pula klinów
	x.odlamki = {}
	for i = 1, 18 do
		local p = czesc("Odlamek", f, "WedgePart")
		p.Color = if i % 3 == 0 then j.odlamek else j.skorupa
		x.odlamki[i] = { p = p }
	end
	-- wyładowania: trzy zygzaki po pięć odcinków
	x.pioruny = {}
	for i = 1, 3 do
		local odc = {}
		for k = 1, 5 do
			local p = czesc("Iskrzenie", f)
			p.Material = Enum.Material.Neon
			odc[k] = p
		end
		x.pioruny[i] = { odc = odc, do_ = 0 }
	end
	-- wstęgi wokół peta
	x.wstegi = {}
	for i = 1, 2 do
		local p = czesc("Wstega", f)
		local g, d = Instance.new("Attachment"), Instance.new("Attachment")
		g.Position, d.Position = Vector3.new(0, 0.12 * s, 0), Vector3.new(0, -0.12 * s, 0)
		g.Parent, d.Parent = p, p
		local t = Instance.new("Trail")
		t.Attachment0, t.Attachment1 = g, d
		t.Lifetime = 0.45
		t.FaceCamera = true
		t.LightEmission, t.LightInfluence = 0.4, 0
		t.Transparency = ciag(0, 0.1, 1, 1)
		t.WidthScale = ciag(0, 1, 1, 0)
		t.Enabled = false
		t.Parent = p
		x.wstegi[i] = { p = p, t = t }
	end
	-- motyw krainy (Paweł 21.12): Góry — śnieg z czapy, inne krainy — swój motyw (MOTYWY); bez motywu scenka jak dawniej
	local motyw = MOTYWY[j.kraina or ""]
	if motyw then
		x.mot = motyw(j, f, x, przyS)
	end
	if WS and j.w then
		x.scenaF = Instance.new("Folder")
		x.scenaF.Name = "Scena"
		x.scenaF.Parent = f
		local ok, S = pcall(WS.nowa, j, x.scenaF, { kraina = j.kraina or "", ranga = j.w.ranga, kol = j.w.kol, wiele = j.wiele })
		if ok then
			x.scena = S
		else
			x.scenaF:ClearAllChildren()
			warn("[WyklucieCandy] scena krainy: " .. tostring(S))
		end
	end
	f.Parent = workspace
end

-- rój motywu co klatkę (zamieć Gór, świetliki, bąble, motyle, piasek): gęstnieje z mocą, przy ładowaniu się zacieśnia,
-- po wybuchu rozlatuje się na boki
local function krokMotywu(j: any, t: number, dt: number)
	local sn = j.x.mot
	if not sn then
		return
	end
	local s, root, R = j.skala, j.korzen.CFrame, sn.ruch
	sn.moc = lerp(sn.moc, sn.mocCel, 1 - math.exp(-4 * dt))
	sn.kol = sn.kol:Lerp(sn.kolCel, 1 - math.exp(-3 * dt))
	local boom = if sn.boomT then t - sn.boomT else -1
	for i, p in sn.platki do
		local widac = zacisk((sn.moc - p.prog) / 0.25)
		if boom >= 0 then
			widac *= 1 - zacisk(boom / 0.8)
		end
		local u = 0
		if R.wznos > 0 then -- bąble i piasek: wznoszą się po spirali od dołu, u góry gasną i zaczynają od nowa
			u = (t * R.wznos * p.fal / 2.25 + p.prog * 5) % 1
			widac *= zacisk(u / 0.12) * zacisk((1 - u) / 0.12)
		end
		if widac > 0.02 then
			p.kat += dt * p.wir * (0.6 + 1.4 * sn.moc + 1.2 * sn.ciasno) * R.tempo
			local r = p.r * s * lerp(1.1, 0.78, sn.ciasno)
			local h = p.h + R.buja * math.sin(t * p.fal + i)
			if R.wznos > 0 then
				h = lerp(R.dol, R.gora, u) + 0.08 * math.sin(t * p.fal * 2 + i)
				r *= lerp(R.lejek, 1, u)
			end
			local y = j.srodekY + h * s
			if boom >= 0 then
				r += wyjscie(boom / 0.8) * 5 * s
				y += boom * 1.2 * s
			end
			local poz = Vector3.new(math.cos(p.kat) * r, y, math.sin(p.kat) * r)
			local krycie = R.krycie * widac
			if R.mrug > 0 then -- świetliki mrugają, każdy w swoim rytmie
				krycie *= 0.2 + 0.8 * (0.5 + 0.5 * math.sin(t * R.mrug * p.fal + i * 2.3)) ^ 2
			end
			local kol = (p.baza or sn.baza):Lerp(sn.kol, p.mix)
			if p.skrzydla then -- motyl: przodem w kierunku lotu, skrzydła trzepoczą na zawiasie wzdłuż ciała
				local cf = root * CFrame.lookAt(poz, poz + Vector3.new(-math.sin(p.kat), 0.15 * math.cos(t * p.fal), math.cos(p.kat)))
				-- przechył wierzchem skrzydeł do widza: z boku było widać tylko ciemne kreski
				cf *= CFrame.Angles(0, 0, (if math.sin(p.kat) < 0 then 1 else -1) * math.cos(p.kat * 2) * 0.2) * CFrame.Angles(0.55, 0, 0)
				p.c.CFrame = cf
				local mach = 0.3 + 0.6 * math.sin(t * p.trzep + i)
				for _, sk in p.skrzydla do
					sk.c.CFrame = cf * CFrame.Angles(0, 0, sk.st * mach) * CFrame.new(sk.st * sk.c.Size.X * 0.5, 0, sk.tyl)
					sk.c.Transparency = 1 - krycie
					sk.c.Color = kol:Lerp(BIEL, sk.jasne)
				end
			else
				p.c.CFrame = root * CFrame.new(poz)
				p.c.Color = kol
				if R.rosnie then -- bąbel rośnie w drodze w górę
					p.c.Size = p.roz * lerp(0.6, 1.25, u)
				end
			end
			p.c.Transparency = 1 - krycie
			if p.t then
				p.t.Enabled = widac > 0.3
			end
		elseif p.c.Transparency < 1 or (p.t and p.t.Enabled) then
			p.c.Transparency = 1
			if p.t then
				p.t.Enabled = false
			end
			for _, sk in p.skrzydla or {} do
				sk.c.Transparency = 1
			end
		end
	end
end

local function barwaFx(j: any, kol: Color3)
	local x = j.x
	x.kol = kol
	x.promienie.im.ImageColor3 = jasniej(kol, 0.25)
	x.luna.im.ImageColor3 = kol
	x.blysk.im.ImageColor3 = jasniej(kol, 0.8)
	x.rdzen.Color = jasniej(kol, 0.2)
	x.lampa.Color = jasniej(kol, 0.3)
	local cs = ColorSequence.new(jasniej(kol, 0.35), kol)
	x.iskry.Color, x.pyl.Color, x.zbior.Color = cs, cs, cs
	x.slupy[1].b.Color = ColorSequence.new(kol)
	x.slupy[2].b.Color = ColorSequence.new(jasniej(kol, 0.7))
	for _, w in x.fale do
		w.d.Color3 = jasniej(kol, 0.2)
	end
	for _, w in x.wstegi do
		w.t.Color = cs
	end
	for _, p in x.pioruny do
		for _, o in p.odc do
			o.Color = jasniej(kol, 0.1) -- Neon i tak rozjaśnia
		end
	end
end

local function fala(j: any, i: number, zasieg: number)
	local w = j.x.fale[i]
	w.t0, w.zas = os.clock(), zasieg
end

-- zygzak od skorupy na zewnątrz, w płaszczyźnie widza
local function piorun(j: any, dlug: number)
	local s, x = j.skala, j.x
	for _, pr in x.pioruny do
		if pr.do_ <= os.clock() then
			local root = j.korzen.CFrame
			local a = los(0, math.pi * 2)
			local p = Vector3.new(math.cos(a) * 0.95 * s, j.srodekY + math.sin(a) * 1.25 * s, -1.0 * s)
			local kier = Vector3.new(math.cos(a), math.sin(a), 0)
			local n = Vector3.new(-kier.Y, kier.X, 0)
			for k, o in pr.odc do
				local q = p + kier * (dlug * s / 5) + n * los(-0.22, 0.22) * s
				local A, B = root * p, root * q
				local gr = lerp(0.11, 0.035, k / 5) * s
				o.Size = Vector3.new(gr, gr, (B - A).Magnitude + gr * 0.5)
				o.CFrame = CFrame.lookAt((A + B) / 2, B)
				o.Transparency = 0
				p = q
			end
			pr.do_ = os.clock() + los(0.06, 0.11)
			return
		end
	end
end

------------------------------------------------------------------ ruch co klatkę
local function krokJaja(j: any, t: number, dt: number)
	local s, root = j.skala, j.korzen.CFrame
	-- blask i barwa pęknięć płyną do celu, klik daje krótkie rozjaśnienie
	local a = 1 - math.exp(-9 * dt)
	j.blask = lerp(j.blask, j.blaskCel, a)
	j.barwa = j.barwa:Lerp(j.barwaCel, a)
	local k = t - j.klik
	local imp = if k < 0.33 then math.sin(math.pi * k / 0.33) else 0
	local puls = (j.blask + 0.9 * imp) * (0.88 + 0.12 * math.sin(t * 22))
	-- skorupa bierze barwę rzadkości razem z żyłami (samo światło na turkusowych żyłach dawało biel zamiast złota)
	j.tint = lerp(j.tint, j.tintCel, a)
	local farba = BIEL:Lerp(j.barwa, j.tint)
	for _, sa in j.blaski do
		sa.EmissiveStrength = puls
		sa.EmissiveTint = j.barwa
		sa.Color = farba
	end
	if j.faza == "skorupa" or j.faza == "pusto" then
		-- dół skorupy: odrzut po wybuchu, na końcu przysiad i rozsypanie
		local w = j.cz.ShellBottom
		local u = t - j.tBoom
		local pion, bok = 1, 1
		if u < 0.4 then
			local g = math.exp(-u * 9) * math.cos(u * 26)
			pion, bok = 1 - 0.12 * g, 1 + 0.12 * g
		end
		if j.faza == "pusto" then
			local z = zacisk((t - j.tPusto) / 0.28)
			pion, bok = lerp(1, 0.25, z), lerp(1, 1.2, z)
			w.c.Transparency = z ^ 3
		end
		w.c.Size = Vector3.new(w.roz.X * bok, w.roz.Y * pion, w.roz.Z * bok)
		w.c.CFrame = root * CFrame.new(w.rel.X, j.dno + (w.rel.Y - j.dno) * pion, w.rel.Z) * w.rel.Rotation
	else
		local rx = math.rad(j.amp) * math.sin(t * j.czest)
		local rz = math.rad(j.amp) * 0.8 * math.sin(t * j.czest * 1.23 + 1)
		local pion, hop = 1 - 0.1 * imp, 0
		if k > 0.12 and k < 0.42 then
			local h = math.sin(math.pi * (k - 0.12) / 0.3)
			hop = (0.1 + 0.055 * j.nr) * h * s
			pion += 0.07 * h
		end
		pion -= 0.17 * j.przysiad
		local bok = 1 + (1 - pion) * 0.6
		local cialo = root * CFrame.new(0, j.dno + hop, 0) * CFrame.Angles(rx, 0, rz)
		j.cialo, j.bok, j.pion = cialo, bok, pion -- pnącze Dżungli jedzie z jajem (WyklucieSceny)
		local otwarte = j.roz > 0.001
		for n, w in j.cz do
			local widac = (n == "Egg") ~= otwarte
			w.c.Transparency = if widac then 0 else 1
			if widac then
				local poz = Vector3.new(w.rel.X * bok, (w.rel.Y - j.dno) * pion, w.rel.Z * bok)
				local cf = CFrame.new(poz) * w.rel.Rotation
				if n == "ShellTopLeft" or n == "ShellTopRight" then
					local st = if w.rel.X >= 0 then 1 else -1
					local r = j.roz * (1 + 0.3 * math.sin(t * 40 + st))
					cf = CFrame.new(st * r * s, r * 0.55 * s, 0) * CFrame.new(poz) * CFrame.Angles(0, 0, -st * r * 0.8) * w.rel.Rotation
				end
				w.c.Size = Vector3.new(w.roz.X * bok, w.roz.Y * pion, w.roz.Z * bok)
				w.c.CFrame = cialo * cf
			end
		end
		if j.czapa then -- czapa śniegu (Góry) drga i ugina się razem z jajem
			local w = j.czapa
			w.c.Size = Vector3.new(w.roz.X * bok, w.roz.Y * pion, w.roz.Z * bok)
			w.c.CFrame = cialo * CFrame.new(w.rel.X * bok, (w.rel.Y - j.dno) * pion, w.rel.Z * bok) * w.rel.Rotation
		end
	end
	-- wszystko, co leci po wybuchu (czubek skorupy i odłamki): tor, odbicie od ziemi, znikanie
	for i = #j.loty, 1, -1 do
		local l = j.loty[i]
		local w = t - l.t0
		l.v -= Vector3.new(0, 11 * s * dt, 0)
		l.poz += l.v * dt
		if l.poz.Y < l.dno and l.v.Y < 0 then
			l.poz = Vector3.new(l.poz.X, l.dno, l.poz.Z)
			l.v = Vector3.new(l.v.X * 0.4, -l.v.Y * 0.28, l.v.Z * 0.4)
			l.w *= 0.4
		end
		l.obr = CFrame.Angles(l.w.X * dt, l.w.Y * dt, l.w.Z * dt) * l.obr
		l.c.CFrame = CFrame.new(l.poz) * l.obr
		local z = zacisk((w - l.zyje) / 0.3)
		l.c.Transparency = z ^ 3
		if z >= 1 then
			table.remove(j.loty, i)
		end
	end
	-- liście gniazda: podmuch wybuchu odchyla je na zewnątrz i wracają sprężyście
	local u = t - j.tBoom
	if u < 1.8 then
		local g = if u < 0.12 then u / 0.12 else math.exp(-(u - 0.12) * 4) * math.cos((u - 0.12) * 10)
		for _, l in j.liscie do
			local od = Vector3.new(l.rel.X, 0, l.rel.Z)
			local os_ = if od.Magnitude > 0.05 then Vector3.yAxis:Cross(od).Unit else Vector3.xAxis
			local stopa = od * 0.45
			l.c.CFrame = root * CFrame.new(stopa) * CFrame.fromAxisAngle(os_, 0.34 * g) * CFrame.new(-stopa) * l.rel
		end
	end
end

local function krokFx(j: any, t: number, dt: number)
	local s, x = j.skala, j.x
	x.kat = (x.kat or 0) + dt * 14
	x.promienie.im.Rotation = x.kat
	for nazwa, w in { tlo = x.tlo, promienie = x.promienie, luna = x.luna } do
		local cel = x.cel and x.cel[nazwa] or 1
		w.im.ImageTransparency = lerp(w.im.ImageTransparency, cel, 1 - math.exp(-7 * dt))
	end
	local pr = (x.promR or 5) * s * (1 + 0.04 * math.sin(t * 6))
	x.promAkt = lerp(x.promAkt or 1, pr, 1 - math.exp(-8 * dt))
	x.promienie.gui.Size = UDim2.fromScale(x.promAkt, x.promAkt)
	x.luna.gui.Size = UDim2.fromScale(x.promAkt * 0.75, x.promAkt * 0.75)
	-- rdzeń rośnie wraz z rozchyleniem skorupy
	local r = if j.faza == "skorupa" or j.faza == "pusto" then 0 else math.min(1, j.roz / 0.12)
	x.rdzen.Transparency = if r > 0.02 then 0 else 1
	if r > 0.02 then
		local q = (0.5 + 0.75 * r) * s * (1 + 0.05 * math.sin(t * 30))
		x.rdzen.Size = Vector3.one * q
		x.rdzen.CFrame = j.korzen.CFrame * CFrame.new(0, j.srodekY + 0.15 * s, 0)
	end
	x.lampa.Brightness = lerp(x.lampa.Brightness, x.lampaCel or 0, 1 - math.exp(-8 * dt))
	for _, w in x.fale do
		local u = (t - w.t0) / 0.6
		if u < 1 then
			local d = lerp(1.0, w.zas, wyjscie(u)) * s * 2
			w.p.Size = Vector3.new(d, 0.05, d)
			w.p.CFrame = j.korzen.CFrame * CFrame.new(0, 0.12 * s, 0)
			w.d.Transparency = 0.1 + 0.9 * u ^ 3
		else
			w.d.Transparency = 1
		end
	end
	local bl = x.blyskT and (t - x.blyskT) / 0.32 or 2
	if bl < 1 then
		local q = x.blyskR * s * lerp(0.35, 1.25, wyjscie(bl))
		x.blysk.gui.Size = UDim2.fromScale(q, q)
		x.blysk.im.ImageTransparency = bl ^ 2
	else
		x.blysk.im.ImageTransparency = 1
	end
	for _, p in x.pioruny do
		if p.do_ <= t then
			for _, o in p.odc do
				o.Transparency = 1
			end
		end
	end
	-- słup: rośnie szybko, gaśnie powoli
	local sl = x.slupT and (t - x.slupT) or 99
	if x.slupT and sl < x.slupCzas then
		local u = wyjscie(sl / 0.3) * (1 - zacisk((sl - x.slupCzas * 0.55) / (x.slupCzas * 0.45)) ^ 2)
		x.slupGora.Position = Vector3.new(0, j.dno + 0.9 * s - j.srodekY + x.slupH * s * wyjscie(sl / 0.35), 0)
		for _, w in x.slupy do
			w.b.Width0 = w.szer * u
			w.b.Width1 = w.szer * 1.35 * u
		end
	elseif x.slupy[1].b.Width0 > 0 then
		for _, w in x.slupy do
			w.b.Width0, w.b.Width1 = 0, 0
		end
	end
	krokMotywu(j, t, dt)
	scena(j, "krok", t, dt)
end

local function blysk(j: any, r: number)
	j.x.blyskT, j.x.blyskR = os.clock(), r
end

-- kliknięcie: osyp i obłok z czubka, od drugiego etapu nalot na skorupie (Góry: śnieg z czapy i szron)
local function motywKlik(j: any, i: number, et: number, ile: number)
	scena(j, "klik", i / ile, os.clock())
	local sn = j.x and j.x.mot
	if not sn then
		return
	end
	sn.osyp:Emit(math.ceil((10 + 3 * i) * (sn.osypIle or 1)))
	sn.oblok:Emit(3)
	if et >= 2 then
		sn.nalot:Emit(14 + 4 * i)
	end
end

-- etapy: 3 — para z czubka, coś z gniazda w górę, rój; 4 — rój gęstnieje i bierze barwę rzadkości
local function motywEtap(j: any, nr: number)
	scena(j, "etap", nr)
	local sn = j.x and j.x.mot
	if not sn then
		return
	end
	if nr == 3 then
		sn.mocCel = 0.5
		sn.para.Rate, sn.para.Enabled = sn.tempa.para[1], true
		sn.grunt.Rate, sn.grunt.Enabled = sn.tempa.grunt[1], true
	elseif nr >= 4 then
		sn.mocCel = 1
		sn.para.Rate = sn.tempa.para[2]
		sn.grunt.Rate = sn.tempa.grunt[2]
		if j.w.ranga > 0 then
			sn.kolCel = jasniej(j.w.kol, 0.15)
			local cs = ColorSequence.new(sn.smuga or BIEL, sn.kolCel)
			for _, p in sn.platki do
				if p.t then
					p.t.Color = cs
				end
			end
		end
	end
end

local function motywBoom(j: any)
	local sn = j.x and j.x.mot
	if not sn then
		return
	end
	sn.boomT = os.clock()
	sn.mocCel = 0
	sn.para.Enabled, sn.grunt.Enabled = false, false
	sn.wybuch:Emit(30 + 8 * j.w.ranga)
	sn.osyp:Emit(14)
	if sn.wybuch2 then
		sn.wybuch2:Emit(10 + 4 * j.w.ranga)
	end
end

-- od Epic: opad motywu w bieli i barwie rzadkości (zamiast zwykłego konfetti nad pupilem), do tego opad2 (np. liście)
local function motywOpad(j: any, wlacz: boolean)
	local sn = j.x and j.x.mot
	if not sn then
		return
	end
	if wlacz then
		local r = j.w.ranga - 3
		sn.opad.Color = ColorSequence.new(BIEL, jasniej(j.w.kol, 0.2))
		sn.opad:Emit(18 + 10 * r)
		sn.opad.Rate, sn.opad.Enabled = 8 + 6 * r, true
		if sn.opad2 then
			sn.opad2:Emit(6 + 4 * r)
			sn.opad2.Rate, sn.opad2.Enabled = 3 + 2 * r, true
		end
	else
		sn.opad.Enabled = false
		if sn.opad2 then
			sn.opad2.Enabled = false
		end
	end
end

------------------------------------------------------------------ pet
local function modulPetow(nazwa: string): any
	local k = workspace:FindFirstChild("PetyProba")
	local mod = k and k:FindFirstChild("Moduly")
	local m = mod and mod:FindFirstChild(nazwa, true)
	if not (m and m:IsA("ModuleScript")) then
		return nil
	end
	local ok, w = pcall(require, m)
	return if ok and type(w) == "table" then w else nil
end

local function nowyPet(j: any, id: string): any
	local R, D = modulPetow("RigPetow"), modulPetow("Rig_" .. id)
	if not (R and R.zbuduj and D) then
		return nil
	end
	local ok, m = pcall(R.zbuduj, D, 1, "PetZJajka")
	if not ok or typeof(m) ~= "Instance" then
		return nil
	end
	local cf, roz = m:GetBoundingBox()
	-- Karol 17.12 (zadanie: Pustynia — pet w scence wyklucia w rozmiarze ze świata, Zadania: „pet rośnie po wykluciu”):
	-- skala jak u peta za graczem (KlientPetow: skala gatunku × rozmiar_w_swiecie.mnoznik z danych petów); dawniej
	-- największy wymiar = 2 × skala jajka, więc po wykluciu pet rósł (Żołędziak o 17%, Sun Scarab o 57%), a Jaguar malał.
	-- Bez danych petów — dawny rozmiar.
	local wSwiecie: number? = nil
	local DP = modulPetow("DanePetow")
	if DP and type(DP.pety) == "table" then
		local mn = if type(DP.rozmiar_w_swiecie) == "table" and type(DP.rozmiar_w_swiecie.mnoznik) == "number"
			then DP.rozmiar_w_swiecie.mnoznik
			else 1
		for _, x in DP.pety do
			if type(x) == "table" and x.id == id then
				wSwiecie = (if type(x.skala) == "number" then x.skala else 1) * mn
			end
		end
	end
	local p = { id = id, model = m, R = R, D = D, srodek = m:GetPivot():PointToObjectSpace(cf.Position), wys = roz.Y,
		skala = wSwiecie or 2.0 * j.skala / math.max(roz.X, roz.Y, roz.Z, 0.1), akt = 0, faza = "skorupa", t0 = os.clock(), cien = {}, obrot = 0 }
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.CanCollide, d.CanTouch, d.CanQuery, d.CastShadow = false, false, false, false
			if d.Transparency < 0.95 then
				-- pet z siatek (jajko premium): tekstura prześwitywałaby przez jednolitą sylwetkę
				table.insert(p.cien, { c = d, kolor = d.Color, mat = d.Material, tex = if d:IsA("MeshPart") then d.TextureID else nil })
			end
		elseif d:IsA("Decal") or d:IsA("SurfaceGui") then
			-- twarz z naklejki schowana, dopóki pet jest sylwetką
			table.insert(p.cien, { n = d, w = if d:IsA("Decal") then d.Transparency else d.Enabled })
		end
	end
	return p
end

-- sylwetka: jednolita świecąca bryła; odsłona przywraca kolory
local function sylwetka(p: any, kol: Color3?)
	for _, z in p.cien do
		if z.c then
			z.c.Color = kol or z.kolor
			z.c.Material = if kol then Enum.Material.Neon else z.mat
			if z.tex then
				z.c.TextureID = if kol then "" else z.tex
			end
		elseif z.n:IsA("Decal") then
			z.n.Transparency = if kol then 1 else z.w
		else
			z.n.Enabled = if kol then false else z.w
		end
	end
end

local function skalujPeta(p: any, k: number)
	k = math.max(0.03, k)
	if math.abs(k - p.akt) > 0.004 then
		p.akt = k
		p.model:ScaleTo(p.skala * k)
	end
end

-- wysokość gruntu przed podestem względem korzenia gniazda [studs]
local function gruntPrzed(j: any, przod: number, ozdoby: { any }?): number
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	local pomin: { Instance } = { j.model }
	for _, g in game:GetService("Players"):GetPlayers() do
		if g.Character then
			table.insert(pomin, g.Character)
		end
	end
	for _, n in { "PetyProba", "BohaterSwiat", "WyklucieFx", "JajkoObok", "PetZJajka" } do
		for _, c in workspace:GetChildren() do
			if c.Name == n then
				table.insert(pomin, c)
			end
		end
	end
	for _, o in ozdoby or {} do
		table.insert(pomin, o.c)
	end
	rp.FilterDescendantsInstances = pomin
	local od = (j.korzen.CFrame * CFrame.new(0, 1, -przod)).Position
	local w = workspace:Raycast(od, Vector3.new(0, -5, 0), rp)
	return if w then math.max(w.Position.Y - j.korzen.Position.Y, -2.5) else -0.84 * j.skala
end

local function krokPeta(j: any, p: any, t: number, dt: number)
	local s, root = j.skala, j.korzen.CFrame
	local u = t - p.t0
	if p.faza == "popis" then
		local ok, stan = pcall(p.P.krok, p.popis, dt * (p.tempo or 1))
		if not ok or stan == "koniec" then
			p.faza, p.t0 = "siedzi", t
			p.poPopisie = true
		end
		return
	end
	local y, z, sk, yaw = 0, 0, 1, 0
	local siad = p.wys * p.skala / 2 -- środek peta, gdy stoi
	if p.faza == "skorupa" then
		sk = 0.85 * sprezyscie(u / 0.34)
		y = j.dno + (1.6 + 0.45 * zacisk(u / 0.42)) * s + 0.04 * s * math.sin(t * 12)
		yaw = 0.12 * math.sin(t * 9)
	elseif p.faza == "lot" then
		local w = 1 - (1 - zacisk(u / 0.5)) ^ 3
		sk = 0.85 + 0.15 * w + (if u < 0.33 then 0.2 * math.sin(math.pi * u / 0.33) else 0)
		y = j.dno + (2.05 + 1.0 * w) * s + 0.08 * s * math.sin(u * 5)
		yaw = math.pi * 2 * (1 - (1 - zacisk(u / 0.8)) ^ 3) + (if u > 0.8 then 0.22 * math.sin((u - 0.8) * 2.6) else 0)
	elseif p.faza == "opada" then
		local w = zacisk(u / p.czas)
		y = lerp(p.y0, siad + p.ladY, gladko(w)) + 0.5 * s * math.sin(math.pi * w)
		z = -p.ladZ * gladko(w)
	elseif p.faza == "siedzi" then
		y = siad + p.ladY
		z = -p.ladZ
		if not p.poPopisie then
			y += 0.16 * s * math.abs(math.sin(u * 5.5)) * math.exp(-u * 0.9)
		end
	elseif p.faza == "odlot" then
		local w = zacisk(u / 0.6)
		sk = 1 + 0.35 * w
		local cel = root:PointToObjectSpace(p.cel)
		y = lerp(siad + p.ladY, cel.Y, w) + 1.1 * s * math.sin(math.pi * w * 0.8)
		z = lerp(-p.ladZ, cel.Z, w * w)
		p.x = lerp(0, cel.X, w * w)
		yaw = -0.5 * w
	end
	p.y, p.z = y, z
	skalujPeta(p, sk)
	local cf = root * CFrame.new(p.x or 0, y, z) * CFrame.Angles(0, yaw, 0)
	p.cf = cf
	p.model:PivotTo(cf * CFrame.new(-p.srodek * p.model:GetScale()))
	if p.u then
		pcall(p.R.krok, p.u, dt)
	end
	-- wstęgi krążą wokół peta w powietrzu
	for i, w in j.x.wstegi do
		local wl = p.faza == "lot"
		w.t.Enabled = wl
		if wl then
			local a = t * (if i == 1 then 8.5 else -7.5) + i * 2
			local R = (if i == 1 then 1.3 else 1.55) * s
			w.p.CFrame = CFrame.new(cf.Position) * CFrame.Angles(0.28, 0, if i == 1 then 0.25 else -0.25)
				* CFrame.new(math.cos(a) * R, -0.3 * s, math.sin(a) * R)
		end
	end
	j.x.promienie.gui.StudsOffsetWorldSpace = Vector3.new(0, cf.Position.Y - j.x.srodek.Position.Y, 0)
	j.x.luna.gui.StudsOffsetWorldSpace = j.x.promienie.gui.StudsOffsetWorldSpace
end

------------------------------------------------------------------ interfejs
local function ramka(rodzic: Instance, w: any): any
	local f: any = Instance.new(w.Klasa or "Frame")
	f.BorderSizePixel = 0
	for k, v in w do
		if k ~= "Klasa" and k ~= "Rog" and k ~= "Obrys" and k ~= "KolorObrysu" then
			f[k] = v
		end
	end
	if w.Rog then
		local c = Instance.new("UICorner")
		c.CornerRadius = w.Rog
		c.Parent = f
	end
	if w.Obrys then
		local st = Instance.new("UIStroke")
		st.Thickness, st.Color = w.Obrys, w.KolorObrysu or KONTUR
		st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		st.Parent = f
	end
	f.Parent = rodzic
	return f
end

-- grubość obrysu rośnie z ekranem (telefon ok. 2,5 px, monitor ok. 6 px)
local function gr(sc: any, u: number): number
	return math.max(1.5, sc.gui.AbsoluteSize.Y * u)
end

local function litery(rodzic: Instance, tekst: string, w: any): any
	local t: any = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.FontFace = LG
	t.TextScaled = true
	t.Text = tekst
	t.TextColor3 = BIEL
	for k, v in w do
		if k ~= "Obrys" then
			t[k] = v
		end
	end
	if w.Obrys then
		local st = Instance.new("UIStroke")
		st.Thickness, st.Color = w.Obrys, KONTUR
		st.LineJoinMode = Enum.LineJoinMode.Round
		st.Parent = t
	end
	t.Parent = rodzic
	return t
end

--[[ Hasło: wskakuje z przestrzeleniem, kołysze się i znika po `czas` (albo przez zgas()). x, y w ułamkach ekranu (środek),
	h = wysokość liter; napis mieści się w szerokości `szer` i nigdy nie wychodzi poza ekran. ]]
local function haslo(sc: any, tekst: string, x: number, y: number, h: number, kolor: Color3, opc: any?): () -> ()
	if not sc.gui then
		return function() end
	end
	local o = opc or {}
	local szer = math.min(o.szer or 0.34, 2 * math.min(x, 1 - x) - 0.02)
	local f = ramka(sc.gui, { Name = "Haslo", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x, y),
		Size = UDim2.fromScale(szer, h * 1.15), Rotation = o.obrot or 0, ZIndex = o.z or 6 })
	local ob = gr(sc, h * 0.085)
	litery(f, tekst, { Size = UDim2.fromScale(1, 1), Position = UDim2.fromScale(0, 0.07), TextColor3 = KONTUR, ZIndex = o.z or 6, Obrys = ob })
	local t = litery(f, tekst, { Size = UDim2.fromScale(1, 1), TextColor3 = BIEL, ZIndex = (o.z or 6) + 1, Obrys = ob })
	local g = Instance.new("UIGradient") -- jaśniejsza górna połowa liter (cukierkowy połysk)
	g.Rotation = 90
	g.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, jasniej(kolor, 0.45)), ColorSequenceKeypoint.new(0.48, jasniej(kolor, 0.25)),
		ColorSequenceKeypoint.new(0.52, kolor), ColorSequenceKeypoint.new(1, kolor) })
	g.Parent = t
	local sk = Instance.new("UIScale")
	sk.Scale = 0
	sk.Parent = f
	local t0, koniec = os.clock() + (o.od or 0), nil -- od: opóźnienie wejścia, żeby poprzednie hasło zdążyło zniknąć
	local c
	local function zgas()
		koniec = koniec or os.clock()
	end
	c = RunService.RenderStepped:Connect(function()
		local u = math.max(0, os.clock() - t0)
		if o.czas and u > o.czas then
			zgas()
		end
		local z = if koniec then 1 - zacisk((os.clock() - koniec) / 0.14) else 1
		if z <= 0 or not f.Parent then
			c:Disconnect()
			f:Destroy()
			return
		end
		sk.Scale = sprezyscie(u / 0.28) * z * (1 + (o.puls or 0) * math.abs(math.sin(u * 5)))
		f.Rotation = (o.obrot or 0) + 1.5 * math.sin(u * 7)
	end)
	return zgas
end

-- pasek kliknięć na dole: kawałki zapełniają się z każdym kliknięciem, obok guzik TAP!
local function pasek(sc: any, ile: number): any
	if not sc.gui then
		return { ustaw = function() end, zgas = function() end }
	end
	local f = ramka(sc.gui, { Name = "PasekWyklucia", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.965),
		Size = UDim2.fromScale(0.5, 0.13), ZIndex = 6 })
	local ar = Instance.new("UIAspectRatioConstraint")
	ar.AspectRatio = 5.6
	ar.Parent = f
	local ob = gr(sc, 0.0055)
	local t = litery(f, "", { Size = UDim2.fromScale(0.78, 0.42), ZIndex = 7, Obrys = ob * 0.8 })
	local tor = ramka(f, { BackgroundColor3 = Color3.fromRGB(40, 52, 110), Position = UDim2.fromScale(0, 0.48), Size = UDim2.fromScale(0.78, 0.5),
		ZIndex = 6, Rog = UDim.new(0.5, 0), Obrys = ob })
	local pola = {}
	for i = 1, ile do
		pola[i] = ramka(tor, { BackgroundColor3 = Color3.fromRGB(62, 78, 150), Position = UDim2.fromScale((i - 1) / ile * 0.96 + 0.025, 0.16),
			Size = UDim2.fromScale(0.96 / ile - 0.012, 0.68), ZIndex = 7, Rog = UDim.new(0.4, 0) })
	end
	local tap = ramka(f, { BackgroundColor3 = Color3.fromRGB(255, 122, 60), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.91, 0.7),
		Size = UDim2.fromScale(0.2, 0.62), Rotation = -7, ZIndex = 8, Rog = UDim.new(0.5, 0), Obrys = ob })
	litery(tap, "TAP!", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.54), Size = UDim2.fromScale(0.8, 0.66), ZIndex = 9,
		Obrys = ob * 0.6 })
	local sk = Instance.new("UIScale")
	sk.Parent = tap
	local c = RunService.RenderStepped:Connect(function()
		sk.Scale = 1 + 0.1 * math.abs(math.sin(os.clock() * 5))
	end)
	local function ustaw(n: number)
		t.Text = string.format("HATCHING…  %d / %d", n, ile)
		for i, p in pola do
			p.BackgroundColor3 = if i <= n then sc.energia else Color3.fromRGB(62, 78, 150)
		end
	end
	ustaw(0)
	return { ustaw = ustaw, zgas = function()
		c:Disconnect()
		f:Destroy()
	end }
end

local function winieta(sc: any)
	if not sc.gui then
		return
	end
	sc.winieta = {}
	for i, w in { { 0, 0, 1, 0.22, 90 }, { 0, 0.78, 1, 0.22, 270 }, { 0, 0, 0.14, 1, 0 }, { 0.86, 0, 0.14, 1, 180 } } do
		-- Karol 16.12, noc, telefon: winieta w tle kina na cały ekran (sc.tlo, ScreenInsets None), napisy zostają w obszarze bezpiecznym
		local f = ramka(sc.tlo or sc.gui, { Name = "Winieta", BackgroundColor3 = sc.energia, Position = UDim2.fromScale(w[1], w[2]), Size = UDim2.fromScale(w[3], w[4]),
			ZIndex = 1, BackgroundTransparency = 1 })
		local g = Instance.new("UIGradient")
		g.Rotation = w[5]
		g.Transparency = ciag(0, 0, 1, 1)
		g.Parent = f
		sc.winieta[i] = f
	end
end

local function ustawWiniete(sc: any, kol: Color3, moc: number, czas: number?)
	for _, f in sc.winieta or {} do
		TS:Create(f, TweenInfo.new(czas or 0.35), { BackgroundColor3 = kol, BackgroundTransparency = 1 - moc }):Play()
	end
end

local function blyskEkranu(sc: any, moc: number, czas: number)
	if not sc.gui then
		return
	end
	-- Karol 16.12, noc, telefon: błysk na cały ekran (sc.tlo)
	local f = ramka(sc.tlo or sc.gui, { Name = "Blysk", BackgroundColor3 = BIEL, BackgroundTransparency = 1 - moc, Size = UDim2.fromScale(1, 1), ZIndex = 4 })
	local t = TS:Create(f, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 })
	t.Completed:Once(function()
		f:Destroy()
	end)
	t:Play()
end

local function pigula(sc: any, rodzic: Instance, tekst: string, kol: Color3, w: any): any
	local f = ramka(rodzic, { BackgroundColor3 = kol, Position = w.Position, Size = w.Size, AnchorPoint = w.AnchorPoint or Vector2.zero, ZIndex = 7,
		Rog = UDim.new(0.5, 0), Obrys = gr(sc, 0.004) })
	litery(f, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.54), Size = UDim2.fromScale(0.88, 0.7), ZIndex = 8,
		TextColor3 = w.Tekst or BIEL, Obrys = gr(sc, 0.003) })
	return f
end

--[[ Karta peta: nazwa, rzadkość, szansa, premia, plakietka NEW! (albo ile kopii). Pojedyncze jajko: u góry ekranu;
	×2 i ×3: mniejsze karty w rzędzie u góry, każda nad swoim petem. ]]
local function karta(sc: any, w: any, nr: number, ile: number): any
	if not sc.gui then
		return nil
	end
	local kol = w.kol
	local duza = ile == 1
	-- Karol 16.12, noc, telefon: na małym ekranie (obszar bezpieczny niższy niż 600 pkt) pojedyncza karta jest o 1/3
	-- większa (te same proporcje i układ) — premia peta i pigułki miały na Galaxy A06 11–13 pkt
	local tel = duza and sc.gui.AbsoluteSize.Y < 600
	-- Karol 16.12 (D-286, pytanie 235 a; plik Pawła w porozumieniu): na telefonie przy ×2 i ×3 karta ma tylko nazwę
	-- i rzadkość, większymi literami — premia i „CHANCE” miały 8–13 pkt (Galaxy A06, iPhone 14); premia jest w oknie petów
	local telMala = not duza and sc.gui.AbsoluteSize.Y < 600
	local f = ramka(sc.gui, { Name = "KartaPeta", BackgroundColor3 = Color3.fromRGB(150, 208, 250), AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5 + (nr - (ile + 1) / 2) * (if duza then 0 else 0.9 / math.max(ile, 2.4)), if telMala then 0.16 else 0.05), -- Karol 26.12 (zadanie: zakupy): niżej niż przyciski Robloxa
		Size = if tel then UDim2.fromScale(0.62, 0.36) else UDim2.fromScale(if duza then 0.46 else 0.285, if duza then 0.27 else 0.24),
		ZIndex = 5, Rog = UDim.new(0.14, 0), Obrys = gr(sc, 0.007) })
	local ar = Instance.new("UIAspectRatioConstraint")
	ar.AspectRatio = if duza then 2.7 else 2.1
	ar.Parent = f
	ramka(f, { BackgroundColor3 = Color3.fromRGB(204, 232, 253), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(0.965, 0.92), ZIndex = 5, Rog = UDim.new(0.12, 0) })
	local rz = string.upper(w.rzadkoscNazwa or "")
	if telMala then
		litery(f, string.upper(w.nazwa or ""), { Position = UDim2.fromScale(0.06, 0.1), Size = UDim2.fromScale(0.88, 0.38), ZIndex = 7, Obrys = gr(sc, 0.0055) })
		pigula(sc, f, rz, kol:Lerp(Color3.new(0, 0, 0), 0.12), { Position = UDim2.fromScale(0.17, 0.56), Size = UDim2.fromScale(0.66, 0.32) })
	else
		litery(f, string.upper(w.nazwa or ""), { Position = UDim2.fromScale(0.08, 0.05), Size = UDim2.fromScale(0.84, 0.25), ZIndex = 7, Obrys = gr(sc, 0.0055) })
		if w.szansa then
			pigula(sc, f, rz, kol:Lerp(Color3.new(0, 0, 0), 0.12), { Position = UDim2.fromScale(0.08, 0.35), Size = UDim2.fromScale(0.42, 0.2) })
			pigula(sc, f, w.szansa .. " CHANCE", Color3.fromRGB(40, 52, 110), { Position = UDim2.fromScale(0.53, 0.35), Size = UDim2.fromScale(0.39, 0.2),
				Tekst = Color3.fromRGB(255, 232, 120) })
		else
			pigula(sc, f, rz, kol:Lerp(Color3.new(0, 0, 0), 0.12), { Position = UDim2.fromScale(0.29, 0.35), Size = UDim2.fromScale(0.42, 0.2) })
		end
		local pole = ramka(f, { BackgroundColor3 = Color3.fromRGB(238, 246, 255), Position = UDim2.fromScale(0.05, 0.62), Size = UDim2.fromScale(0.9, 0.3), ZIndex = 6,
			Rog = UDim.new(0.25, 0), Obrys = gr(sc, 0.002), KolorObrysu = Color3.fromRGB(160, 196, 232) })
		litery(pole, w.skill or "", { FontFace = FREDOKA, TextColor3 = Color3.fromRGB(34, 44, 92), AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.94, 0.8), ZIndex = 7, TextWrapped = true })
	end
	local plak = if w.nowy then "NEW!" elseif type(w.kopie) == "number" and w.kopie > 1 then "×" .. tostring(w.kopie) else nil
	if plak then
		local p = pigula(sc, f, plak, if w.nowy then Color3.fromRGB(255, 92, 124) else Color3.fromRGB(79, 140, 235),
			{ AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.95, 0.04), Size = UDim2.fromScale(0.22, 0.24) })
		p.Rotation = 10
		p.ZIndex = 9
		for _, d in p:GetDescendants() do
			if d:IsA("GuiObject") then
				d.ZIndex = 10
			end
		end
	end
	local sk = Instance.new("UIScale")
	sk.Scale = 0.4
	sk.Parent = f
	TS:Create(sk, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	return f
end

------------------------------------------------------------------ kamera i świat
local function ujecie(j: any, ile: number, blizej: number): CFrame
	local cam = workspace.CurrentCamera
	local s, root = j.skala, j.korzen.CFrame
	local pol = math.tan(math.rad(cam.FieldOfView / 2))
	local ekran = cam.ViewportSize
	local szer = ((ile - 1) * ODSTEP + 4.4) * s
	local wys = 5.0 * s
	local odl = math.max(wys / 2 / pol, szer / 2 / (pol * math.max(0.6, ekran.X / math.max(1, ekran.Y)))) + 1.2 * s
	odl *= blizej
	local cel = root.Position + Vector3.new(0, 2.15 * s, 0)
	return CFrame.lookAt(cel + root.LookVector * odl + Vector3.new(0, odl * 0.13, 0), cel)
end

-- kadr z podanej odległości [m pliku]: wysA — wysokość punktu, na który patrzy kamera, nad podstawą gniazda
local function ujecieZ(j: any, odl: number, wysA: number): CFrame
	local s, root = j.skala, j.korzen.CFrame
	local cel = root.Position + Vector3.new(0, wysA * s, 0)
	return CFrame.lookAt(cel + (root.LookVector * odl + Vector3.new(0, odl * 0.13, 0)) * s, cel)
end

-- wyskok: kamera odjeżdża tak, żeby pet był cały w kadrze na szczycie skoku (ok. 4,2 m, pod napisem rzadkości),
-- a przy ×2 i ×3 także te, które już stoją na ziemi przed podestami (Paweł 15.12: „żeby go nie ucinało w połowie”)
local PRZED = 3.25 -- tyle przed środkiem gniazda ląduje pet [m pliku]; podest sięga ok. 2,6
local function kadrSkoku(j: any, ile: number): CFrame
	if ile == 1 then
		return ujecieZ(j, 10, 2.5)
	end
	return ujecieZ(j, 12.2, 1.5)
end

-- po lądowaniu: pety stoją w dolnej części ekranu, karty nad nimi, za nimi podesty
local function kadrPetow(j: any, ile: number, ziemia: number): CFrame
	local cam = workspace.CurrentCamera
	local pol = math.tan(math.rad(cam.FieldOfView / 2))
	local prop = cam.ViewportSize.X / math.max(1, cam.ViewportSize.Y)
	local doPeta = math.max(6, 1.3 * ((ile - 1) / 2 * ODSTEP + 0.95) / (pol * math.max(0.6, prop))) -- z zapasem na efekty popisu
	return ujecieZ(j, doPeta + PRZED, ziemia + 0.84 * doPeta * pol - 0.13 * doPeta)
end

-- ozdoby mapy między kamerą a podestami (kwiatki, grzybki, wielkie liście, latarnie) wchodziły przed kamerę i pod nogi petów: na czas
-- scenki znikają u kupującego. Zostaje wszystko duże (ponad 9 studów), płaskie (płyta, fugi) i same podesty
local function schowajOzdoby(sc: any, j: any, ile: number, srodek: Vector3)
	sc.ozdoby = {}
	local s = j.skala
	local glab = 12.5 * s -- aż za kamerę z najdalszego ujęcia
	local cf = (j.korzen.CFrame + srodek) * CFrame.new(0, 2.9 * s, -(2.4 * s + glab / 2))
	for _, c in workspace:GetPartBoundsInBox(cf, Vector3.new(((ile - 1) * ODSTEP + 6) * s, 7.4 * s, glab)) do
		local z = c.Size
		if not PODEST[c.Name] and math.max(z.X, z.Y, z.Z) < 9 and math.min(z.X, z.Y, z.Z) > 0.12 and c.Transparency < 1
			and not (c:FindFirstAncestorWhichIsA("Model") or c):FindFirstChildOfClass("Humanoid") and not c:IsDescendantOf(j.model) then
			table.insert(sc.ozdoby, { c = c, bylo = c.LocalTransparencyModifier })
			c.LocalTransparencyModifier = 1
		end
	end
end

local function kamera(sc: any, cf: CFrame, czas: number, styl: any?)
	if not sc.kino then
		return
	end
	TS:Create(workspace.CurrentCamera, TweenInfo.new(czas, styl or Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CFrame = cf }):Play()
end

-- miękkie przygaszenie całego świata tylko u mnie (efekt wisi na kamerze, nie w Lighting)
local function swiat(sc: any, moc: number, czas: number)
	if not sc.kino then
		return
	end
	if not sc.filtr then
		local f = Instance.new("ColorCorrectionEffect")
		f.Name = "WyklucieFiltr"
		f.Parent = workspace.CurrentCamera
		sc.filtr = f
	end
	-- 22.12: przygaszenie do 70% robiło szarą mgłę w najważniejszej chwili; teraz lekko ciemniej, za to mocniejsze barwy i kontrast
	TS:Create(sc.filtr, TweenInfo.new(czas), { TintColor = BIEL:Lerp(Color3.fromRGB(206, 202, 218), moc), Saturation = 0.2 * moc,
		Contrast = 0.12 * moc }):Play()
end

------------------------------------------------------------------ przebieg
local PRZERWANE = "wyklucie przerwane"

-- czeka s sekund; kliknięcie po odsłonie (sc.szybko) przyspiesza, przerwanie kończy scenkę
local function czekaj(sc: any, s: number)
	local ile = 0
	while ile < s do
		ile += RunService.RenderStepped:Wait() * (if sc.szybko then SZYBKO else 1)
		if sc.przerwij then
			error(PRZERWANE, 0)
		end
	end
end

local function klik(sc: any, ile: number): boolean
	local jest = false
	local c = sc.N.naKlik(sc.kino, function()
		jest = true
	end)
	local t0 = os.clock()
	while not jest and os.clock() - t0 < ile do
		RunService.RenderStepped:Wait()
		if sc.przerwij then
			c()
			error(PRZERWANE, 0)
		end
	end
	c()
	return jest
end

local function dzw(sc: any, nazwa: string, gl: number, tempo: number?)
	if not sc.glowne.x then
		return -- już po scence
	end
	sc.N.dzwiek(nazwa, if sc.kino then gl else gl * 0.6, tempo, if sc.kino then nil else sc.glowne.x.srodek)
end

-- dźwięk krainy: „klik” przy kliknięciu, „tlo” przy wyrastaniu tła za petem
local function dzwKrainy(sc: any, co: string, tempo: number)
	local d = WS and WS.DZWIEKI[sc.kraina]
	if d then
		dzw(sc, d[co][1], d[co][2], d[co][3] * tempo)
	end
end

local function etap(sc: any, nr: number)
	-- 1 drży, 2 pęka, 3 świeci, 4 zdradza rzadkość
	local AMP, CZ, BL = { 1.3, 3.2, 5.5, 7.5 }, { 20, 34, 42, 48 }, { 0.7, 1.1, 1.5, 1.7 }
	for _, j in sc.jajka do
		j.amp, j.czest, j.blaskCel = AMP[nr], CZ[nr], BL[nr]
		if nr >= 3 then
			j.roz = if nr == 3 then 0.02 else 0.045
			j.x.cel = { promienie = if nr == 3 then 0.55 else 0.25, luna = if nr == 3 then 0.6 else 0.35, tlo = if sc.kino then (if nr == 3 then 0.45 else 0.2) else 1 }
			j.x.promR = if nr == 3 then 5.5 else 6.5
			j.x.lampaCel = if nr == 3 then 1.2 else 2
		end
		if nr >= 4 and j.w.ranga > 0 then
			j.barwaCel, j.tintCel = j.w.kol, 0.3 -- 0,6 robiło ze skorupy brąz (złoto na fiolecie), blask i tak jest w barwie rzadkości
			barwaFx(j, j.w.kol)
		end
		motywEtap(j, nr)
	end
	local naj = sc.naj
	if nr == 3 then
		swiat(sc, 0.5, 0.5)
		ustawWiniete(sc, sc.energia, 0.15)
	elseif nr == 4 then
		swiat(sc, 1, 0.4)
		ustawWiniete(sc, if naj.ranga > 0 then naj.kol else sc.energia, if #sc.jajka > 1 then 0.12 else 0.15)
	end
end

local function hasloEtapu(sc: any, nr: number)
	if sc.zgasHaslo then
		sc.zgasHaslo()
	end
	local e, naj = sc.energia, sc.naj
	local napis = WS and WS.NAPISY[sc.kraina] or { "RUMBLE…", "CRACK!", "IT'S GLOWING!", "BOOM!" } -- własne hasła krainy
	if #sc.jajka > 1 then
		local T = { "CRACK!", napis[2], napis[3], "WHAT'S INSIDE?!" }
		if nr == 1 then
			sc.zgasHaslo = haslo(sc, sc.N.tytulWielu or (if #sc.jajka == 2 then "DOUBLE" else "TRIPLE") .. " HATCH!", 0.5, 0.15, 0.12, Color3.fromRGB(255, 214, 74), { szer = 0.7 })
		else
			sc.zgasHaslo = haslo(sc, T[nr], 0.5, 0.15, 0.11, if nr == 4 and naj.ranga > 0 then naj.kol else jasniej(e, 0.3), { szer = 0.7, obrot = -2,
				puls = if nr == 4 then 0.05 else 0 })
		end
	elseif nr == 1 then
		sc.zgasHaslo = haslo(sc, napis[1], 0.2, 0.36, 0.085, Color3.fromRGB(236, 250, 255), { obrot = -6 })
	elseif nr == 2 then
		sc.zgasHaslo = haslo(sc, napis[2], 0.8, 0.32, 0.12, jasniej(e, 0.3), { obrot = 8 })
	elseif nr == 3 then
		sc.zgasHaslo = haslo(sc, napis[3], 0.2, 0.4, 0.1, jasniej(e, 0.45), { obrot = -6 })
	else
		sc.zgasHaslo = haslo(sc, if naj.rzadkosc == "unikat" then ZAPOWIEDZ_UNIKAT else ZAPOWIEDZ[naj.ranga], 0.5, 0.15, 0.11 + 0.008 * naj.ranga, if naj.ranga >= 2 then naj.kol else BIEL,
			{ szer = 0.8, obrot = 2, puls = if naj.ranga >= 2 then 0.06 else 0 })
		if naj.ranga >= 3 and naj.szansa then
			local g = haslo(sc, "ONLY " .. naj.szansa .. " CHANCE?!", 0.19, 0.62, 0.07, BIEL, { obrot = -5 })
			sc.zgasDrugie = g
		end
	end
end

-- od wybuchu do karty peta; działa osobno dla każdego jajka
local function wykluj(sc: any, j: any, nr: number)
	local w, ef, s = j.w, EF[j.w.ranga], j.skala
	local ile = #sc.jajka
	local T = ef.tempo * (if ile > 1 then 0.85 else 1)
	local x = j.x
	local ekranX = 0.5 + (nr - (ile + 1) / 2) * (0.9 / math.max(ile, 2.4))
	-- BOOM: wszystko w jednej chwili
	local teraz = os.clock()
	j.faza, j.tBoom = "skorupa", teraz
	j.cz.Egg.c.Transparency = 1
	j.cz.ShellBottom.c.Transparency = 0
	local dno = j.korzen.Position.Y
	for _, n in { "ShellTopLeft", "ShellTopRight" } do
		local c = j.cz[n].c
		c.Transparency = 0
		local st = if j.cz[n].rel.X >= 0 then 1 else -1
		table.insert(j.loty, { c = c, poz = c.Position, obr = c.CFrame.Rotation, t0 = teraz, zyje = 0.9, dno = dno + 0.4 * s,
			v = (j.korzen.CFrame.RightVector * st * los(3, 4.4) + j.korzen.CFrame.LookVector * los(-1, 1.2) + Vector3.new(0, los(5, 7), 0)) * s,
			w = Vector3.new(los(-5, 5), los(-4, 4), -st * los(4, 7)) })
	end
	if j.czapa then -- czapa śniegu wylatuje wysoko w górę, kręci się i znika
		local c = j.czapa.c
		table.insert(j.loty, { c = c, poz = c.Position, obr = c.CFrame.Rotation, t0 = teraz, zyje = 1.1, dno = dno + 0.4 * s,
			v = (j.korzen.CFrame.LookVector * los(-0.8, 0.8) + j.korzen.CFrame.RightVector * los(-0.8, 0.8) + Vector3.new(0, los(8, 10), 0)) * s,
			w = Vector3.new(los(-3, 3), los(-7, 7), los(-3, 3)) })
	end
	for i = 1, ef.odl do
		local p = x.odlamki[i].p
		local a = los(0, math.pi * 2)
		p.Size = Vector3.new(los(0.06, 0.1), los(0.14, 0.26), los(0.16, 0.3)) * s
		table.insert(j.loty, { c = p, poz = x.srodek.Position + Vector3.new(math.cos(a) * 0.6, los(0, 0.8), math.sin(a) * 0.6) * s,
			obr = CFrame.Angles(los(0, 6), los(0, 6), 0), t0 = teraz, zyje = los(0.7, 1.1), dno = dno + 0.1 * s,
			v = Vector3.new(math.cos(a) * los(2.4, 5), los(3, 8), math.sin(a) * los(2.4, 5)) * s, w = Vector3.new(los(-9, 9), los(-9, 9), los(-9, 9)) })
	end
	local slabiej = if ile > 1 then 0.6 else 1 -- kilka wybuchów obok siebie nie może zalać ekranu bielą
	blysk(j, ef.blysk * slabiej)
	fala(j, 1, 2.2 + 0.55 * w.ranga)
	if w.ranga >= 3 then
		task.delay(0.12, fala, j, 2, 2.8 + 0.6 * w.ranga)
	end
	x.iskry:Emit(ef.iskry)
	x.kurz:Emit(10)
	scena(j, "boom", teraz)
	if x.mot then -- motyw krainy: wybuch (Góry: śnieg i mały dzwonek, plan Gór §5) i dźwięk motywu
		motywBoom(j)
		local d = x.mot.dzw
		if d then
			dzw(sc, d[1], d[2], d[3])
		end
	end
	x.lampa.Brightness, x.lampaCel = 8, 2.5
	blyskEkranu(sc, (0.35 + 0.1 * w.ranga) * (if ile > 1 then 0.45 else 1), 0.3)
	j.model:SetAttribute("KolorRzadkosci", w.kol)
	j.model:SetAttribute("Final", (tonumber(j.model:GetAttribute("Final")) or 0) + 1)
	j.blaskCel = 1.6
	if sc.kino then
		sc.N.wstrzas(ef.wstrzas * s, 0.35 + 0.1 * w.ranga)
	end
	dzw(sc, "huk", 0.5 + 0.12 * w.ranga, 1.15 - 0.06 * w.ranga)
	dzw(sc, "trzask4", 0.7, 0.9)
	haslo(sc, WS and WS.NAPISY[sc.kraina] and WS.NAPISY[sc.kraina][4] or "BOOM!", ekranX, 0.48, if ile > 1 then 0.14 else 0.24, Color3.fromRGB(255, 196, 50), { szer = if ile > 1 then 0.3 else 0.6, obrot = -5,
		czas = 0.42, z = 10 })

	-- sylwetka w skorupie
	local p = nowyPet(j, w.pet)
	j.pet = p
	if p then
		sylwetka(p, w.kol)
		skalujPeta(p, 0.05)
		p.t0 = os.clock() + 0.12
		p.model.Parent = workspace
	end
	x.cel = { promienie = 0.3 - 0.04 * w.ranga, luna = 0.15, tlo = if sc.kino then 0.12 else 1 }
	x.promR = ef.prom * 0.8
	local znaki = {}
	local zgasKto
	task.delay(0.3 * T, function()
		if j.faza == "skorupa" and not sc.przerwij and p and p.faza == "skorupa" then
			if ile == 1 then
				zgasKto = haslo(sc, "WHO IS IT?!", 0.5, 0.14, 0.12, BIEL, { szer = 0.7, puls = 0.05 })
				table.insert(znaki, haslo(sc, "?", 0.33, 0.4, 0.16, w.kol, { obrot = -14, szer = 0.12 }))
				table.insert(znaki, haslo(sc, "?", 0.67, 0.4, 0.16, w.kol, { obrot = 14, szer = 0.12 }))
			else
				table.insert(znaki, haslo(sc, "?", ekranX, 0.16, 0.16, w.kol, { szer = 0.12 }))
			end
		end
	end)
	czekaj(sc, 1.25 * T)
	if zgasKto then
		zgasKto()
	end
	for _, g in znaki do
		g()
	end

	-- odsłona
	if p then
		sylwetka(p, nil)
		p.faza, p.t0 = "lot", os.clock()
		skalujPeta(p, 1)
		local ok, u = pcall(p.R.uchwyt, p.model, p.D, p.skala)
		p.u = if ok then u else nil
		if p.u and not p.R.graj(p.u, "radosc", 1, "spoczynek") then
			p.R.graj(p.u, "spoczynek")
		end
	end
	blysk(j, ef.blysk * 0.55 * slabiej)
	x.iskry:Emit(math.floor(ef.iskry * 0.6))
	if not sc.oddalone then
		sc.oddalone = true
		kamera(sc, sc.kadrSkoku(), 0.4)
	end
	x.pyl.Rate, x.pyl.Enabled = 6 + 4 * w.ranga, true
	scena(j, "odslona", os.clock()) -- za petem wyrasta tło krainy, tym większe, im rzadszy pet
	if x.scena and x.scena.zTlem then -- łuna i promienie idą za tło: przed nim zasnuwały drzewo i piramidę mgłą
		for _, w2 in { x.promienie, x.luna } do
			w2.gui.StudsOffset = Vector3.new(0, 0, -5.3 * j.skala)
		end
	end
	if w.ranga >= 2 then
		dzwKrainy(sc, "tlo", 1)
	end
	x.promR = ef.prom
	if ef.slup > 0 then
		x.slupT, x.slupH, x.slupCzas = os.clock(), ef.slup, 2.6 * T
	end
	if w.ranga >= 3 then
		fala(j, 1, 3 + 0.5 * w.ranga)
		motywOpad(j, true)
		if sc.kino then
			sc.N.konfetti(sc.kino, w.kol, ef.konf, 2.8 + 0.5 * (w.ranga - 3), WS and WS.KONFETTI[sc.kraina])
		end
	end
	blyskEkranu(sc, (0.15 + 0.06 * w.ranga) * (if ile > 1 then 0.45 else 1), 0.25)
	dzw(sc, "blysk", 0.6, 1.1 - 0.06 * w.ranga)
	if w.ranga == 4 then
		dzw(sc, "fanfara", 0.75)
	elseif w.ranga == 3 then
		dzw(sc, "werbel", 0.65)
	elseif w.ranga == 2 then
		dzw(sc, "dzingiel", 0.45)
	end
	if w.pierwszy and sc.moje then
		sc.N.sygnal("odsloniety")
	end
	local napisy = {}
	local rz = string.upper(w.rzadkoscNazwa or "") .. (if w.ranga >= 2 then "!" else "")
	table.insert(napisy, haslo(sc, rz, ekranX, 0.15, if ile > 1 then 0.09 else 0.12 + 0.01 * w.ranga, w.kol, { od = 0.14, szer = if ile > 1 then 0.3 else 0.8, obrot = -3,
		puls = if w.ranga >= 3 then 0.05 else 0 }))
	czekaj(sc, 0.3 * T)
	if ile == 1 then
		if w.szansa then
			local n = if w.jedenNa and w.ranga >= 2 then ("1 IN %d!  %s CHANCE"):format(w.jedenNa, w.szansa) else w.szansa .. " CHANCE"
			table.insert(napisy, haslo(sc, n, 0.5, 0.275, 0.06, Color3.fromRGB(255, 232, 120), { szer = 0.5 }))
		end
		if w.nowy then
			table.insert(napisy, haslo(sc, "NEW PET!", 0.2, 0.4, 0.1, Color3.fromRGB(255, 120, 150), { obrot = -8 }))
		elseif type(w.kopie) == "number" and w.kopie > 1 then
			table.insert(napisy, haslo(sc, "COPY ×" .. tostring(w.kopie), 0.2, 0.4, 0.085, Color3.fromRGB(120, 200, 255), { obrot = -8 }))
		end
		-- Karol 19.12 (zadanie: uwagi z gry na telefonie, „bardzo dużo tekstu wyskakuje… nie wiem, co się dzieje”): na telefonie
		-- bez haseł premii przy odsłonie — pięć dużych napisów naraz zasłaniało peta i wchodziło na AUTO, a premia i tak
		-- jest sekundę później na karcie peta
		local telefonOdslona = sc.gui and sc.gui.AbsoluteSize.Y < 600
		for i, pr in w.premie do
			if i <= 2 and not telefonOdslona then
				czekaj(sc, 0.22 * T)
				dzw(sc, "pyk", 0.4, 1.2 + 0.15 * i)
				table.insert(napisy, haslo(sc, pr, 0.8, 0.34 + 0.12 * (i - 1), 0.08, Color3.fromRGB(130, 245, 150), { obrot = 6 }))
			end
		end
	end
	czekaj(sc, 1.55 * T)

	-- lądowanie przed gniazdem
	for _, g in napisy do
		g()
	end
	j.faza, j.tPusto = "pusto", os.clock()
	x.kurz:Emit(6)
	scena(j, "siada", os.clock()) -- pet staje na ziemi, a karta zasłania górę kadru: tło zniża się za niego
	x.cel = { promienie = 0.75, luna = 0.6, tlo = if sc.kino then 0.55 else 1 }
	x.lampaCel = 0.8
	x.pyl.Rate = 3
	motywOpad(j, false)
	sc.wyladowane = (sc.wyladowane or 0) + 1
	if sc.wyladowane == ile then
		swiat(sc, 0.15, 0.6)
		ustawWiniete(sc, w.kol, 0)
		kamera(sc, sc.kadrPetow(), 0.7, Enum.EasingStyle.Sine)
	end
	if p then
		p.y0 = p.y
		p.ladZ = PRZED * s
		p.ladY = gruntPrzed(j, p.ladZ, sc.ozdoby) + 0.02 * s
		p.czas = 0.6
		p.faza, p.t0 = "opada", os.clock()
	end
	czekaj(sc, 0.6)
	if p then
		p.faza, p.t0 = "siedzi", os.clock()
		dzw(sc, "pyk", 0.5, 0.8)
		-- przy ×2 i ×3 popis robi każdy pet, ale efekty gra tylko najrzadszy, od Epic (budżet telefonów, Paweł 15.12)
		-- popis peta: gotowy moduł drugiej sesji (PetyProba/Moduly/PopisWyklucia); bez niego zostaje radość
		local P = modulPetow("PopisWyklucia")
		if P and P.nowy and p.u then
			local ok, popis = pcall(P.nowy, { u = p.u, pet = p.id, ziemia = j.korzen.CFrame * CFrame.new(0, p.ladY, -p.ladZ),
				bezEfektow = ile > 1 and not (w == sc.naj and w.ranga >= 3), naUderzenie = function()
					if sc.przerwij then
						return
					end
					dzw(sc, if p.id == "jaguarek" then "ryk" else "czar", 0.6, if p.id == "jaguarek" then 1.5 else 1.15)
					if sc.kino and w.ranga >= 3 then
						sc.N.wstrzas(0.14 * s, 0.3)
					end
					for i, d in { p.popis and p.popis.dymek or false, p.popis and p.popis.dymek2 or false } do
						if type(d) == "string" and ile == 1 then
							task.delay((i - 1) * 1.0, haslo, sc, d, 0.76, 0.55, 0.11, w.kol, { czas = 0.9, obrot = 7 })
						end
					end
				end })
			if ok and popis then
				p.P, p.popis = P, popis
				p.faza = "popis"
			else
				warn("[WyklucieCandy] popis: " .. tostring(popis))
			end
		end
	end
	w.karta = karta(sc, w, nr, ile)
	dzw(sc, "pyk", 0.5, 1.3)
	local trwa = if p and p.popis then math.min(tonumber(p.popis.czas) or 1.6, 6) else 0
	czekaj(sc, math.max(trwa, 1.3 + 0.25 * w.ranga))
	sc.zostalo -= 1
end

local function premie(tekst: string?): { string }
	-- „+15% Strength, +5% Luck” → krótkie hasła obok peta (nazwy statystyk jak na kartach przedmiotów)
	local w = {}
	for cz in string.gmatch(tekst or "", "[^,]+") do
		local t = string.upper(string.gsub(cz, "^%s+", ""))
		for a, b in { STRENGTH = "STR", DEXTERITY = "DEX", CONSTITUTION = "CON", INTELLIGENCE = "INT", [" FROM FIGHTS"] = "" } do
			t = string.gsub(t, a, b)
		end
		if #t <= 16 and string.sub(t, 1, 1) == "+" then
			table.insert(w, t)
		end
	end
	return w
end

function WC.przerwij(j: any)
	if j.scena and not j.scena.moje then
		j.scena.przerwij = true
	end
end

function WC.graj(j: any, wyniki: { any }, N: any, moje: boolean)
	local ile = math.clamp(#wyniki, 1, 3)
	local sc: any = { N = N, moje = moje, glowne = j, jajka = {}, zostalo = ile, energia = j.energia,
		kraina = j.kraina or "" }
	j.scena = sc
	-- dane wyników: ranga, kolor, szansa i premia z tablicy jajka
	local lista = {}
	for i = 1, ile do
		local w = table.clone(wyniki[i])
		w.ranga = RANGA[w.rzadkosc] or 0
		-- napisy i karta: kolor rzadkości z danych petów (Common szary, Paweł 15.12); barwę żył jajka mają przy
		-- Common tylko światła i cząstki
		w.kol = Color3.fromHex(w.kolor or "FFFFFF")
		w.pierwszy = i == 1
		local inf = N.szansa(w.jajko, w.pet)
		if inf then
			local pr = math.floor(inf.szansa * 1000 + 0.5) / 10
			w.szansa = string.format("%g%%", pr)
			-- jajko za Robuxy: „1 IN N” tylko wtedy, gdy jest dokładne (36% to nie „1 IN 3”)
			w.jedenNa = if pr > 0 and not (inf.dokladnie and 100 % pr > 0) then math.floor(100 / pr + 0.5) else nil
			w.skill = inf.skill
		end
		w.premie = premie(w.skill)
		table.insert(lista, w)
	end
	table.sort(lista, function(a, b)
		return a.ranga < b.ranga
	end)
	sc.naj = lista[#lista]
	-- miejsca: kolejność wybuchów od lewej, przy trzech najrzadszy w środku
	local prawo = j.korzen.CFrame.RightVector
	local miejsca = if ile == 1 then { 2 } elseif ile == 2 then { 1, 2 } else { 1, 3, 2 }
	local srodek = if ile == 2 then 1.5 else 2
	local petla: RBXScriptConnection?
	local przes = {}
	for i, w in lista do
		przes[i] = -prawo * (miejsca[i] - srodek) * ODSTEP * j.skala -- kamera patrzy od przodu: prawa strona ekranu to −RightVector
	end
	-- oryginał stoi na swoim miejscu: przy dwóch jajkach kadr przesuwa się do środka pary
	local baza = if ile == 2 then 2 else (if ile == 3 then 3 else 1)
	local kopie = 0
	local okS, blad = pcall(function()
		for i, w in lista do
			local e = if i == baza then j else kopia(j, przes[i] - przes[baza])
			e = e or j
			e.w, e.wiele = w, ile > 1
			table.insert(sc.jajka, e)
			spokoj(e)
			fx(e)
			barwaFx(e, e.energia)
			if e.kopia then
				podest(j, e, przes[i] - przes[baza])
				kopie += 1
				e.tWjazd = os.clock() + 0.1 + 0.22 * kopie
				krokStanowiska(e, e.tWjazd) -- od razu pod ziemią
			end
		end
		petla = RunService.RenderStepped:Connect(function(dt)
			local t = os.clock()
			for _, e in sc.jajka do
				krokStanowiska(e, t)
				krokJaja(e, t, dt)
				krokFx(e, t, dt)
				if e.pet then
					e.pet.tempo = if sc.szybko then SZYBKO else 1 -- kliknięcie przyspiesza też popis, zamiast go ucinać
					krokPeta(e, e.pet, t, dt)
				end
			end
		end)
		if moje then
			sc.kino = N.kinoStart(j)
			sc.gui = sc.kino and sc.kino.gui
			sc.tlo = sc.kino and (sc.kino :: any).tlo -- Karol 16.12, noc, telefon: tła na cały ekran (JajkoKoroweClient)
		end
		local naSrodek = if ile == 2 then (przes[1] - przes[2]) / 2 else Vector3.zero
		local function kadr(b: number): CFrame
			return ujecie(j, ile, b) + naSrodek
		end
		sc.kadrSkoku = function()
			return kadrSkoku(j, ile) + naSrodek
		end
		sc.kadrPetow = function()
			return kadrPetow(j, ile, (j.pet and j.pet.ladY or -1.26) / j.skala) + naSrodek
		end
		if sc.kino then
			schowajOzdoby(sc, j, ile, naSrodek)
		end
		winieta(sc)
		kamera(sc, kadr(1.02), 0.5)
		sc.etap = 1
		etap(sc, 1)
		hasloEtapu(sc, 1)
		for _, e in sc.jajka do -- dodatkowe stanowiska wyskakują z ziemi jedno po drugim
			if e.kopia then
				czekaj(sc, math.max(0, e.tWjazd + 0.12 - os.clock()))
				e.x.kurz:Emit(10)
				dzw(sc, "pyk", 0.6, 0.75)
				dzw(sc, "huk", 0.25, 1.5)
			end
		end
		if kopie > 0 then
			czekaj(sc, 0.35)
		end
		-- kliknięcia
		local K = if sc.kino then N.kliki() else 3
		local pas = pasek(sc, K)
		for i = 1, K do
			if sc.kino then
				klik(sc, CZEKAJ_NA_KLIK)
			else
				czekaj(sc, 0.4)
			end
			pas.ustaw(i)
			local et = if i == K then 4 else math.clamp(math.ceil((i + 1) / (K + 1) * 5) - 1, 1, 4)
			for n, e in sc.jajka do
				e.klik, e.nr = os.clock() + (n - 1) * 0.05, i
				e.x.iskry:Emit(2 + 2 * i)
				motywKlik(e, i, et, K)
			end
			if et ~= sc.etap then
				sc.etap = et
				etap(sc, et)
				hasloEtapu(sc, et)
			end
			dzw(sc, "trzask" .. tostring((i - 1) % 3 + 1), 0.7, 0.95 + 0.06 * i)
			dzw(sc, "pyk", 0.45, 1 + 0.08 * i)
			dzwKrainy(sc, "klik", 1 + 0.07 * i)
			if et >= 3 then
				for _, e in sc.jajka do
					piorun(e, los(0.8, 1.3))
				end
			end
			kamera(sc, kadr(1.0 - 0.03 * i), 0.2, Enum.EasingStyle.Back)
			czekaj(sc, 0.26)
		end
		-- ładowanie: światło zbiega się do jajka, wyładowania, potem krótka cisza i przysiad
		pas.zgas()
		local naj = sc.naj
		local lad = EF[naj.ranga].lad
		if naj.ranga >= 3 then
			dzw(sc, "narastanie", 0.7, 1.15)
		end
		local t0 = os.clock()
		kamera(sc, kadr(0.86), lad + 0.1, Enum.EasingStyle.Sine)
		while os.clock() - t0 < lad do
			local u = (os.clock() - t0) / lad
			for _, e in sc.jajka do
				e.amp, e.blaskCel, e.roz = lerp(7.5, 11.5, u), lerp(1.7, 2.4, u), lerp(0.045, 0.15, u)
				e.x.zbior:Emit(if e.w.ranga >= 3 then 4 else 2)
				scena(e, "laduj", u, os.clock())
				if e.x.mot then
					e.x.mot.ciasno = u -- rój motywu (zamieć Gór, świetliki, bąble…) zacieśnia się wokół skorupy
				end
				if math.random() < 0.3 + 0.12 * e.w.ranga then
					piorun(e, los(0.9, 1.5) * (1 + 0.08 * e.w.ranga))
				end
			end
			czekaj(sc, 0.06)
		end
		for _, e in sc.jajka do
			e.amp, e.przysiad = 1, 1
		end
		czekaj(sc, 0.15)
		if sc.zgasHaslo then
			sc.zgasHaslo()
		end
		if sc.zgasDrugie then
			sc.zgasDrugie()
		end
		-- wybuchy po kolei, najrzadszy na końcu
		kamera(sc, kadr(1.0), 0.25, Enum.EasingStyle.Back)
		local gotowe = 0
		local zle: any = nil
		for i, e in sc.jajka do
			task.spawn(function()
				local ok, b = pcall(wykluj, sc, e, miejsca[i] - (if ile == 1 then 1 else 0))
				if not ok then
					zle = b
					sc.zostalo -= 1
				end
				gotowe += 1
			end)
			if i < ile then
				czekaj(sc, 0.7)
			end
		end
		-- od teraz kliknięcie tylko przyspiesza
		local odpinka = if sc.kino then N.naKlik(sc.kino, function()
			sc.szybko = true
		end) else nil
		while gotowe < ile do
			RunService.RenderStepped:Wait()
		end
		if odpinka then
			odpinka()
		end
		if zle and zle ~= PRZERWANE then
			warn("[WyklucieCandy] " .. tostring(zle))
		end
		if sc.przerwij then
			error(PRZERWANE, 0)
		end
		-- pety lecą do gracza (u innych graczy też: do tego, kto otwierał)
		local cel = N.cel(moje)
		for _, e in sc.jajka do
			if e.w.karta then
				TS:Create(e.w.karta:FindFirstChildOfClass("UIScale"), TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0 }):Play()
			end
			local p = e.pet
			if p then
				if p.P and p.P.zgas then
					pcall(p.P.zgas, p.popis)
				end
				p.cel = cel or (e.korzen.Position + e.korzen.CFrame.LookVector * 8 + Vector3.new(0, 3, 0))
				p.faza, p.t0, p.popis = "odlot", os.clock(), nil
				dzw(sc, "swist", 0.5, 1.3)
			end
			e.tZjazd = os.clock() + 0.1
			scena(e, "zjazd", e.tZjazd)
			e.x.cel = { promienie = 1, luna = 1, tlo = 1 }
			e.x.lampaCel, e.x.pyl.Enabled = 0, false
		end
		swiat(sc, 0, 0.5)
		sc.szybko = false
		czekaj(sc, 0.55)
	end)
	if not okS and blad ~= PRZERWANE then
		warn("[WyklucieCandy] scenka: " .. tostring(blad))
	end
	-- sprzątanie zawsze, także po błędzie
	if petla then
		petla:Disconnect()
	end
	for _, e in sc.jajka do
		if e.pet then
			e.pet.model:Destroy()
			e.pet = nil
		end
		if e.folder then
			e.folder:Destroy()
			e.folder, e.x = nil, nil
		end
		if e.kopia then
			e.model:Destroy()
			for _, w in e.podest or {} do
				w.c:Destroy()
			end
		end
	end
	spokoj(j)
	for _, o in sc.ozdoby or {} do
		if o.c.Parent then
			o.c.LocalTransparencyModifier = o.bylo
		end
	end
	if sc.kino then
		pcall(N.kinoKoniec, sc.kino)
	end
	if sc.filtr then
		sc.filtr:Destroy()
	end
	j.scena = nil
end

return WC
