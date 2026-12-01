--[[
	SerwerTeleportu — serwerowa połowa „teleportu przez chmury” (Script, RunContext = Server, w kontenerze
	Workspace/TeleportChmury; wymaganie Karola z 16.11.2026, D-075 z doprecyzowaniem). Budowa: swiat/teleport_chmury/zbuduj.py.

	Serwer jest jedyną stroną, która przenosi postać. Klient (KlientTeleportu) robi tylko kamerę, chmury i wybór na
	makiecie, a potem prosi zdalną funkcję Zdalne/Teleport:
		InvokeServer("stan")            → { odblokowane = { id, … }, zostalo = s do końca blokady, odstep = s }
		InvokeServer("przenies", id, punkt?) → { ok = true, punkt = Vector3, patrz = Vector3, zrodlo = "…" }
		                                  albo { ok = false, powod = "zamknieta" | "za_szybko" | "trwa" | "nieznana" |
		                                         "brak_postaci" | "brak_punktu" | "za_duzo" | "zle_dane" | "blad" |
		                                         "postac_zajeta" | "odmowa_krainy" | "punkt_zamkniety" | "nieznany_punkt" }
	Kontrole w tej kolejności: dane → limit próśb → przeniesienie w toku → blokada czasu (odstęp) → znana kraina →
	odblokowana DLA TEGO GRACZA → żywa postać → punkt przybycia. Potem ta sama bezpieczna droga co w
	swiat/biom_las/zrodla/TeleportLasu.server.luau: RequestStreamAroundAsync (okolica celu wczytana u gracza),
	dopiero wtedy PivotTo i zerowanie prędkości.

	Odblokowanie trzyma serwer, osobno dla każdego gracza (na razie tylko w pamięci, bez zapisu): na start krainy
	z od_poczatku = true (Miasteczko, Las). Później strażnik biomu odblokuje następną krainę jednym wywołaniem:
		workspace.TeleportChmury.Sygnaly.SterowanieSerwera:Invoke("odblokuj", "bagno", gracz)
	Od 17.11.2026 kraina może mieć w danych odblokowanie = { atrybut_gracza = "…" }: jest wtedy otwarta, gdy gracz ma
	ten atrybut = true — Bagno: PokonalStraznikaLasu, który ustawia serwer lasu-pasa po wygranej ze Strażnikiem Gaju
	(jedno źródło: stan bramy lasu; teleport nie trzyma osobnej flagi). Atrybut ustawia tylko serwer.

	Punkty przybycia (krainy.json → przybycie, pierwszy pasujący):
		{ gdy_jest = "LasPasGra", uchwyt = "PrzeniesDoLasu", punkt = "las", przelot_po_s = s } — postać przenosi pakiet
		                                                       lasu-pasa (jego uchwyt); pierwszy przelot kamery czeka s
		{ gdy_jest = "LasPas", xz = {…}, patrz_xz = {…} }  — tylko gdy w Workspace jest ten obiekt; wysokość z rzutu
		                                                       promienia w dół (tylko części z kolizją, bez postaci)
		{ atrybut = { "MiasteczkoBazarGra", "PunktStartuBazaru", "PatrzStartuBazaru" } } — odczyt atrybutów cudzego kontenera (tylko odczyt)
		{ xyz = {…}, patrz_xyz = {…} }                       — zapas wpisany w danych
		{ xz = {…}, patrz_xz = {…} }                         — rzut promienia (krainy jeszcze niezbudowane)

	Punkty w krainie (D-175, 30.11.2026): krainy z polem punkty (Dane.krainy[i].punkty — Start, strefy, Strażnik; liczy
	zbuduj.py z planu krótkiej mapy). „stan” zwraca też punkty = { [kraina] = { id, … } } (otwarte dla gracza), a
	„przenies” z trzecim argumentem (id punktu) stawia postać w tym punkcie — przez uchwyt pakietu krainy z
	{ punkt = "pozycja", poz, patrz } (pakiet pilnuje granic pasa i bramy), a gdy uchwytu nie ma, rzutem promienia.
	Odblokowanie (Dane.punkty.odblokowanie): „pieszo” — punkt otwiera się, gdy gracz pierwszy raz dojdzie do strefy
	(koło strefy albo zasieg_odwiedzin od punktu lądowania; sprawdzane co sekundę), „od_razu” — wszystkie. Start
	zawsze. Odwiedzone punkty idą do profilu gracza przez StanGracza/Sygnaly/DanePakietu (pakiet
	Dane.punkty.pakiet_zapisu); bez StanGracza — tylko pamięć serwera.

	Blokada portalu (D-205, 1.12.2026; Dane.portal, wlaczony = false ją wyłącza): bez odblokowania „przenies” odmawia
	{ ok = false, powod = "portal_zablokowany", komunikat }, a „stan” ma zablokowany = true. Po wygranej ze Strażnikiem
	Gaju gracz dostaje Forest Gem (atrybut GemLasu, zdarzenie Zdalne/Portal "gem" → baner u klienta); E przy gnieździe
	(Gniazdo/Punkt E, odległość sprawdza serwer) → "odblokowano" (scenka u klienta) albo "brak_gemu". Atrybut gracza
	TeleportOdblokowany (true / false) pisze tylko ten serwer — czyta go klient Teleportu i HUD (wyszarzenie przycisku).
	Stan idzie do profilu w danych pakietu razem z punktami (pole portal = gem | odblokowany); stary zapis z
	pokonanym Strażnikiem i bez pola portal → odblokowany od razu, bez gemu.

	Działa tylko w Roblox Studio: poza Studio skrypt usuwa cały kontener, jak pozostałe prototypy.
	Haczyk testowy: BindableFunction Sygnaly/SterowanieSerwera (polecenia w funkcji sterowanie niżej).
]]
if not game:GetService("RunService"):IsStudio() then
	script.Parent:Destroy()
	return
end

local Players = game:GetService("Players")

local kontener = script.Parent
local Dane = require(kontener:WaitForChild("Dane"))
local zdalna = kontener:WaitForChild("Zdalne"):WaitForChild("Teleport") :: RemoteFunction
-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
local sterowanie = kontener:WaitForChild("Sygnaly"):WaitForChild("SterowanieSerwera") :: BindableFunction
-- @/proby

local PREFIKS = "[TeleportChmury] "
local S = Dane.serwer
local KRAINY: { [string]: any } = {}
for _, k in Dane.krainy do
	KRAINY[k.id] = k
end

type Wpis = { odblokowane: { [string]: boolean }, ostatnio: number, wTrakcie: boolean, prosby: { number },
	ostatniWynik: any?, odwiedzone: { [string]: { [string]: boolean } }, doZapisu: boolean,
	wczytany: boolean, portal: string?, portalZapisany: any, zrodloPortalu: string?, ostatnieE: number }
local gracze: { [Player]: Wpis } = {}

local function wpis(gracz: Player): Wpis
	local w = gracze[gracz]
	if not w then
		w = { odblokowane = {}, ostatnio = -1e9, wTrakcie = false, prosby = {}, odwiedzone = {}, doZapisu = false,
			wczytany = false, portal = nil, portalZapisany = nil, zrodloPortalu = nil, ostatnieE = -1e9 }
		for _, k in Dane.krainy do
			if k.od_poczatku then
				w.odblokowane[k.id] = true
			end
		end
		gracze[gracz] = w
	end
	return w
end

-- otwarta dla gracza: od początku / odblokowana haczykiem albo (pole odblokowanie) atrybut gracza z serwera biomu
local function otwarta(gracz: Player, w: Wpis, k: any): boolean
	if w.odblokowane[k.id] then
		return true
	end
	local o = k.odblokowanie
	return type(o) == "table" and type(o.atrybut_gracza) == "string" and gracz:GetAttribute(o.atrybut_gracza) == true
end

local function listaOdblokowanych(gracz: Player, w: Wpis): { string }
	local t = {}
	for _, k in Dane.krainy do
		if otwarta(gracz, w, k) then
			table.insert(t, k.id)
		end
	end
	return t
end

------------------------------------------------------------------ punkty w krainie (D-175, 30.11.2026)
local P = Dane.punkty
local PUNKTY: { [string]: { [string]: any } } = {}
for _, k in Dane.krainy do
	if type(k.punkty) == "table" then
		local t = {}
		for _, p in k.punkty do
			t[p.id] = p
		end
		PUNKTY[k.id] = t
	end
end

local function punktOtwarty(w: Wpis, kid: string, pid: string): boolean
	local p = PUNKTY[kid] and PUNKTY[kid][pid]
	if not p then
		return false
	end
	if pid == "start" or P.odblokowanie == "od_razu" then
		return true
	end
	return w.odwiedzone[kid] ~= nil and w.odwiedzone[kid][pid] == true
end

local function listaPunktow(gracz: Player, w: Wpis): { [string]: { string } }
	local t = {}
	for _, k in Dane.krainy do
		if type(k.punkty) == "table" and otwarta(gracz, w, k) then
			local l = {}
			for _, p in k.punkty do
				if punktOtwarty(w, k.id, p.id) then
					table.insert(l, p.id)
				end
			end
			t[k.id] = l
		end
	end
	return t
end

-- zapis w profilu (StanGracza/Sygnaly/DanePakietu): { punkty = { [kraina] = { [id] = true } } }
local function sygnalDanych(): BindableFunction?
	local st = workspace:FindFirstChild("StanGracza")
	local sy = st and st:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild("DanePakietu")
	return if f and f:IsA("BindableFunction") then f else nil
end

------------------------------------------------------------------ blokada Teleportu gemem (D-205, 1.12.2026)
-- Nowy gracz ma Teleport zablokowany (do Lasu idzie pieszo przez Bramę Leśną). Wygrana ze Strażnikiem Gaju
-- (PO.atrybut_straznika ustawia serwer lasu-pasa) daje Forest Gem; E przy gnieździe obok portalu w mieście odblokowuje
-- Teleport. Stan w = "brak" | "gem" | "odblokowany" (nil = profil jeszcze się wczytuje); do profilu idzie razem z
-- punktami (pole portal). Atrybuty gracza (tylko ten serwer je pisze): PO.atrybut_odblokowania (czyta HUD i klient
-- Teleportu) i PO.atrybut_gemu. Stary zapis z pokonanym Strażnikiem, bez pola portal → odblokowany od razu.
local PO = Dane.portal
local BLOKADA = type(PO) == "table" and PO.wlaczony == true
local RANGA = { brak = 0, gem = 1, odblokowany = 2 }
local pamiecPortalu: { [number]: string } = {} -- UserId → gem | odblokowany (ponowne wejście na ten sam serwer)
local zdalneF = kontener:FindFirstChild("Zdalne")
local zdarzeniePortalu: RemoteEvent? = nil
do
	local z = zdalneF and zdalneF:FindFirstChild("Portal")
	if z and z:IsA("RemoteEvent") then
		zdarzeniePortalu = z
	end
end

local function portalOtwarty(w: Wpis): boolean
	return not BLOKADA or w.portal == "odblokowany"
end

local function doKlienta(gracz: Player, co: string)
	local z = zdarzeniePortalu
	if z then
		z:FireClient(gracz, co)
	end
end

local function ustawAtrybutyPortalu(gracz: Player, w: Wpis)
	if not BLOKADA then
		if type(PO) == "table" and type(PO.atrybut_odblokowania) == "string" then
			gracz:SetAttribute(PO.atrybut_odblokowania, true)
		end
		return
	end
	gracz:SetAttribute(PO.atrybut_odblokowania, w.portal == "odblokowany")
	gracz:SetAttribute(PO.atrybut_gemu, w.portal == "gem")
end

-- stan po wczytaniu profilu: zapis (pole portal) albo pamięć serwera; bez nich pokonany Strażnik = stary zapis
local function decyzjaPortalu(gracz: Player, zapisany: any): (string, string)
	local z: string? = if zapisany == "gem" or zapisany == "odblokowany" then zapisany else nil
	local p = pamiecPortalu[gracz.UserId]
	if p and (z == nil or RANGA[p] > RANGA[z :: string]) then
		z = p
	end
	if z then
		return z :: string, "zapis"
	end
	if gracz:GetAttribute(PO.atrybut_straznika) == true then
		return "odblokowany", "stary_zapis"
	end
	return "brak", "nowy"
end

local function zapiszPunkty(gracz: Player, w: Wpis)
	local f = sygnalDanych()
	if not f then
		return
	end
	if not w.wczytany then
		w.doZapisu = true -- profil jeszcze się wczytuje: zapis po wczytaniu (pętla co sekundę)
		return
	end
	local kopia = {}
	for kid, t in w.odwiedzone do
		local tt = {}
		for pid, v in t do
			if v then
				tt[pid] = true
			end
		end
		kopia[kid] = tt
	end
	local tabela: { [string]: any } = { punkty = kopia }
	-- portal: tylko gem / odblokowany (brak = bez pola); przy wyłączonej blokadzie zostaje to, co było w zapisie
	if BLOKADA then
		tabela.portal = if w.portal == "gem" or w.portal == "odblokowany" then w.portal else nil
	else
		tabela.portal = w.portalZapisany
	end
	local ok, wynik = pcall(function()
		return (f :: BindableFunction):Invoke("zapisz", gracz, P.pakiet_zapisu, tabela)
	end)
	if not ok or type(wynik) ~= "table" or wynik.ok ~= true then
		warn(PREFIKS .. "zapis punktów nieudany: " .. tostring(if ok and type(wynik) == "table" then wynik.powod else wynik))
	end
end

local function ustawPortal(gracz: Player, w: Wpis, stan: string, zapisz: boolean)
	w.portal = stan
	if stan == "gem" or stan == "odblokowany" then
		pamiecPortalu[gracz.UserId] = stan
	end
	ustawAtrybutyPortalu(gracz, w)
	if zapisz then
		task.spawn(zapiszPunkty, gracz, w)
	end
end

-- czeka na sygnał danych pakietów, a przy włączonym zapisie postępu — aż serwer stanu skończy wczytywać profil
-- (wtedy atrybuty postępu, np. pokonany Strażnik, są już przywrócone; DanePakietu do tego czasu odmawia)
local function czekajNaProfil(gracz: Player): BindableFunction?
	local t0 = os.clock()
	local f = sygnalDanych()
	while not f and os.clock() - t0 < 30 and gracz.Parent do
		task.wait(1)
		f = sygnalDanych()
	end
	if not f or not gracz.Parent then
		return nil
	end
	local st = workspace:FindFirstChild("StanGracza")
	while st and st:GetAttribute("SerwerStanuGotowy") ~= true and os.clock() - t0 < 30 and gracz.Parent do
		task.wait(0.5)
	end
	local zapisAktywny = st ~= nil and st:GetAttribute("ZapisAktywny") == true
	while gracz.Parent and os.clock() - t0 < 90 do
		local wcz = gracz:GetAttribute("StanGraczaWczytany")
		if wcz == true or (not zapisAktywny and wcz ~= false) then
			break
		end
		task.wait(0.5)
	end
	return f
end

local function wczytajPunkty(gracz: Player)
	local f = czekajNaProfil(gracz)
	if not gracz.Parent then
		return
	end
	local d: any = nil
	if f then
		local ok, wynik = pcall(function()
			return (f :: BindableFunction):Invoke("czytaj", gracz, P.pakiet_zapisu)
		end)
		if ok and type(wynik) == "table" then
			d = wynik
		end
	end
	local w = wpis(gracz)
	w.wczytany = true
	w.portalZapisany = d and d.portal
	if BLOKADA then
		local stan, zrodlo = decyzjaPortalu(gracz, d and d.portal)
		w.zrodloPortalu = zrodlo
		-- stary zapis (Strażnik pokonany przed blokadą) od razu zapisujemy jako odblokowany
		ustawPortal(gracz, w, stan, zrodlo == "stary_zapis")
	else
		ustawAtrybutyPortalu(gracz, w)
	end
	if not d or type(d.punkty) ~= "table" then
		return
	end
	for kid, t in d.punkty do
		if type(kid) == "string" and PUNKTY[kid] and type(t) == "table" then
			w.odwiedzone[kid] = w.odwiedzone[kid] or {}
			for pid, v in t do
				if type(pid) == "string" and PUNKTY[kid][pid] and v == true then
					w.odwiedzone[kid][pid] = true
				end
			end
		end
	end
end

local function odwiedz(w: Wpis, kid: string, pid: string): boolean
	if not (PUNKTY[kid] and PUNKTY[kid][pid]) or pid == "start" then
		return false
	end
	w.odwiedzone[kid] = w.odwiedzone[kid] or {}
	if w.odwiedzone[kid][pid] then
		return false
	end
	w.odwiedzone[kid][pid] = true
	w.doZapisu = true
	return true
end

-- co sekundę: gracz w kole strefy albo blisko punktu lądowania → punkt odwiedzony
task.spawn(function()
	local Z2 = P.zasieg_odwiedzin * P.zasieg_odwiedzin
	while true do
		task.wait(1)
		for _, g in Players:GetPlayers() do
			local r = g.Character and g.Character:FindFirstChild("HumanoidRootPart")
			if not r or not r:IsA("BasePart") then
				continue
			end
			local x, z = r.Position.X, r.Position.Z
			local w = wpis(g)
			for kid, t in PUNKTY do
				for pid, p in t do
					if pid ~= "start" then
						local dx, dz = x - p.srodek[1], z - p.srodek[2]
						local lx, lz = x - p.poz[1], z - p.poz[2]
						if dx * dx + dz * dz <= p.r * p.r or lx * lx + lz * lz <= Z2 then
							odwiedz(w, kid, pid)
						end
					end
				end
			end
			if w.doZapisu then
				w.doZapisu = false
				task.spawn(zapiszPunkty, g, w)
			end
		end
	end
end)

------------------------------------------------------------------ punkt przybycia
local function postacieGraczy(): { Instance }
	local t: { Instance } = {}
	for _, g in Players:GetPlayers() do
		if g.Character then
			table.insert(t, g.Character)
		end
	end
	table.insert(t, kontener)
	return t
end

-- wysokość środka HumanoidRootPart nad gruntem dla tej postaci
local function wysokoscKorzenia(humanoid: Humanoid, korzen: BasePart): number
	if humanoid.RigType == Enum.HumanoidRigType.R15 then
		return humanoid.HipHeight + korzen.Size.Y / 2 + S.zapas_nad_gruntem
	end
	return 3 + S.zapas_nad_gruntem
end

local function wolneMiejsce(pozycja: Vector3, korzen: BasePart): boolean
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = postacieGraczy()
	op.RespectCanCollide = true
	local wys = korzen.Size.Y * 2.2
	local czesci = workspace:GetPartBoundsInBox(CFrame.new(pozycja + Vector3.new(0, wys * 0.12, 0)),
		Vector3.new(2.2, wys * 0.8, 2.2), op)
	return #czesci == 0
end

local function rzut(x: number, z: number, humanoid: Humanoid, korzen: BasePart): Vector3?
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	par.FilterDescendantsInstances = postacieGraczy()
	par.RespectCanCollide = true
	-- środek, potem pierścienie dookoła (gdyby w punkcie coś stało)
	local proby = { Vector2.zero }
	for _, r in { 3, 6, 9 } do
		for i = 0, 7 do
			local a = math.rad(i * 45)
			table.insert(proby, Vector2.new(math.cos(a) * r, math.sin(a) * r))
		end
	end
	for _, d in proby do
		local wynik = workspace:Raycast(Vector3.new(x + d.X, S.rzut_od_y, z + d.Y), Vector3.new(0, -S.rzut_dlugosc, 0), par)
		if wynik then
			local p = Vector3.new(x + d.X, wynik.Position.Y + wysokoscKorzenia(humanoid, korzen), z + d.Y)
			if wolneMiejsce(p, korzen) then
				return p
			end
		end
	end
	return nil
end

local function wektor(t: any): Vector3?
	if type(t) == "table" and #t == 3 then
		return Vector3.new(t[1], t[2], t[3])
	end
	return nil
end

local function punktPrzybycia(kraina: any, humanoid: Humanoid, korzen: BasePart): (Vector3?, Vector3?, string)
	for _, p in kraina.przybycie do
		if p.gdy_jest and not workspace:FindFirstChild(p.gdy_jest) then
			continue
		end
		if p.atrybut then
			local k = workspace:FindFirstChild(p.atrybut[1])
			local punkt = k and k:GetAttribute(p.atrybut[2])
			local patrz = k and k:GetAttribute(p.atrybut[3])
			if typeof(punkt) == "Vector3" and typeof(patrz) == "Vector3" then
				return punkt, patrz, "atrybut " .. p.atrybut[1] .. "." .. p.atrybut[2]
			end
		elseif p.xyz then
			return wektor(p.xyz), wektor(p.patrz_xyz), "zapas z danych"
		elseif p.xz then
			local punkt = rzut(p.xz[1], p.xz[2], humanoid, korzen)
			if punkt then
				local patrz = Vector3.new(p.patrz_xz[1], punkt.Y, p.patrz_xz[2])
				return punkt, patrz, (p.gdy_jest and (p.gdy_jest .. ", ") or "") .. "rzut promienia"
			end
		end
	end
	return nil, nil, "brak"
end

------------------------------------------------------------------ przeniesienie przez uchwyt innego pakietu (las-pas)
-- { gdy_jest = "LasPasGra", uchwyt = "PrzeniesDoLasu", punkt = "las", przelot_po_s = s }: postać przenosi sam pakiet
-- swiat/las_pas_gra (Sygnaly/PrzeniesDoLasu), a jego pierwszy przelot kamery czeka przelot_po_s, aż skończy się
-- nasze opadanie kamery (17.11.2026: bez tego przelot zaczynał się w połowie opadania). Odmowa uchwytu → zwykłe
-- punkty niżej (gracz i tak trafia do lasu; przelot wtedy startuje sam, bez opóźnienia). Zwraca wynik albo nil.
local ODMOWY_UCHWYTU = { brak_postaci = true, przelot_trwa = true, za_szybko = true, nieznany_punkt = true, zamkniete = true }

local function przezUchwyt(gracz: Player, kraina: any, punkt: any?): any?
	for _, p in kraina.przybycie do
		if not p.uchwyt then
			continue
		end
		local k = p.gdy_jest and workspace:FindFirstChild(p.gdy_jest)
		local sygnaly = k and k:FindFirstChild("Sygnaly")
		local f = sygnaly and sygnaly:FindFirstChild(p.uchwyt)
		if not f or not f:IsA("BindableFunction") then
			continue
		end
		local t0 = os.clock()
		local ok, w = pcall(function()
			if punkt then
				return (f :: BindableFunction):Invoke(gracz, { punkt = "pozycja", przelotPo = p.przelot_po_s or 0,
					poz = Vector3.new(punkt.poz[1], 0, punkt.poz[2]), patrz = Vector3.new(punkt.patrz[1], 0, punkt.patrz[2]) })
			end
			return (f :: BindableFunction):Invoke(gracz, { punkt = p.punkt, przelotPo = p.przelot_po_s or 0 })
		end)
		if ok and type(w) == "table" and w.ok == true and typeof(w.punkt) == "Vector3" then
			return { ok = true, punkt = w.punkt, patrz = if typeof(w.patrz) == "Vector3" then w.patrz else w.punkt,
				zrodlo = "uchwyt " .. p.gdy_jest .. "." .. p.uchwyt, wczytanie = os.clock() - t0 }
		end
		-- odmowa z zasad krainy (przelot trwa, za szybko, punkt za bramą / poza pasem, kraina zamknięta) to odmowa —
		-- zwykły punkt przybycia omijałby te zasady (przegląd 30.11.2026); zapas tylko, gdy uchwyt nie działa (brak mapy, błąd)
		if ok and type(w) == "table" and ODMOWY_UCHWYTU[w.powod] then
			return { ok = false, powod = if w.powod == "brak_postaci" then "brak_postaci" else "odmowa_krainy" }
		end
		warn(PREFIKS .. "uchwyt " .. p.uchwyt .. " odmówił (" .. tostring(if ok and type(w) == "table" then w.powod else w)
			.. ") — zwykły punkt przybycia")
	end
	return nil
end

------------------------------------------------------------------ przeniesienie
local function przenies(gracz: Player, id: string, pid: string?): any
	local w = wpis(gracz)
	if w.wTrakcie then
		return { ok = false, powod = "trwa" }
	end
	local zostalo = w.ostatnio + S.odstep_s - os.clock()
	if zostalo > 0 then
		return { ok = false, powod = "za_szybko", zostalo = zostalo }
	end
	local kraina = KRAINY[id]
	if not kraina then
		return { ok = false, powod = "nieznana" }
	end
	if not otwarta(gracz, w, kraina) then
		return { ok = false, powod = "zamknieta" }
	end
	local punktDef: any = nil
	if pid ~= nil and pid ~= "start" then
		punktDef = PUNKTY[id] and PUNKTY[id][pid]
		if not punktDef then
			return { ok = false, powod = "nieznany_punkt" }
		end
		if not punktOtwarty(w, id, pid) then
			return { ok = false, powod = "punkt_zamkniety" }
		end
	end
	local postac = gracz.Character
	local humanoid = postac and postac:FindFirstChildOfClass("Humanoid")
	local korzen = postac and postac:FindFirstChild("HumanoidRootPart")
	if not postac or not humanoid or humanoid.Health <= 0 or not korzen or not korzen:IsA("BasePart") then
		return { ok = false, powod = "brak_postaci" }
	end
	-- postać zakotwiczona (scenka, przelot innego pakietu): nie przenosimy (przegląd 30.11.2026; bez TreningAFK —
	-- trening wypadł z gry)
	if korzen.Anchored then
		return { ok = false, powod = "postac_zajeta" }
	end
	w.wTrakcie = true
	local ok, wynik = pcall(function()
		if humanoid.SeatPart then
			humanoid.Sit = false
			task.wait()
		end
		local przezPakiet = przezUchwyt(gracz, kraina, punktDef)
		if przezPakiet then
			return przezPakiet
		end
		local punkt, patrz, zrodlo
		if punktDef then
			punkt = rzut(punktDef.poz[1], punktDef.poz[2], humanoid, korzen)
			patrz = punkt and Vector3.new(punktDef.patrz[1], punkt.Y, punktDef.patrz[2])
			zrodlo = "punkt " .. punktDef.id .. ", rzut promienia"
		else
			punkt, patrz, zrodlo = punktPrzybycia(kraina, humanoid, korzen)
		end
		if not punkt or not patrz then
			return { ok = false, powod = "brak_punktu" }
		end
		-- okolica celu musi być wczytana u gracza, zanim postać tam stanie (miejsce ma włączone strumieniowanie)
		local t0 = os.clock()
		pcall(function()
			gracz:RequestStreamAroundAsync(punkt, S.limit_wczytania_s)
		end)
		local wczytanie = os.clock() - t0
		if postac.Parent == nil or gracz.Character ~= postac or humanoid.Health <= 0 then
			return { ok = false, powod = "brak_postaci" }
		end
		if humanoid.SeatPart then
			humanoid.Sit = false
			task.wait()
		end
		local naWprost = Vector3.new(patrz.X, punkt.Y, patrz.Z)
		if (naWprost - punkt).Magnitude < 0.1 then
			naWprost = punkt + Vector3.new(0, 0, -1)
		end
		postac:PivotTo(CFrame.lookAt(punkt, naWprost))
		korzen.AssemblyLinearVelocity = Vector3.zero
		korzen.AssemblyAngularVelocity = Vector3.zero
		return { ok = true, punkt = punkt, patrz = naWprost, zrodlo = zrodlo, wczytanie = wczytanie }
	end)
	w.wTrakcie = false
	if not ok then
		warn(PREFIKS .. "błąd przeniesienia: " .. tostring(wynik))
		wynik = { ok = false, powod = "blad" }
	end
	if wynik.ok then
		w.ostatnio = os.clock()
	end
	w.ostatniWynik = { id = id, punkt = pid, ok = wynik.ok, powod = wynik.powod, zrodlo = wynik.zrodlo, czas = os.clock() }
	return wynik
end

local function limitProsb(w: Wpis): boolean
	local teraz = os.clock()
	local nowe = {}
	for _, t in w.prosby do
		if teraz - t < S.prosby_okno_s then
			table.insert(nowe, t)
		end
	end
	if #nowe >= S.prosby_max then
		w.prosby = nowe
		return false
	end
	table.insert(nowe, teraz)
	w.prosby = nowe
	return true
end

zdalna.OnServerInvoke = function(gracz: Player, polecenie: any, id: any, punkt: any): any
	if type(polecenie) ~= "string" or (id ~= nil and (type(id) ~= "string" or #id > 32))
		or (punkt ~= nil and (type(punkt) ~= "string" or #punkt > 32)) then
		return { ok = false, powod = "zle_dane" }
	end
	local w = wpis(gracz)
	if not limitProsb(w) then
		return { ok = false, powod = "za_duzo" }
	end
	if polecenie == "stan" then
		return {
			ok = true,
			odblokowane = listaOdblokowanych(gracz, w),
			punkty = listaPunktow(gracz, w),
			zostalo = math.max(0, w.ostatnio + S.odstep_s - os.clock()),
			odstep = S.odstep_s,
			zablokowany = not portalOtwarty(w),
		}
	elseif polecenie == "przenies" and id then
		-- D-205: bez odblokowania portalu Teleport odmawia (haczyk serwera „przenies” niżej — dla testów i innych
		-- skryptów serwera — tej blokady nie ma)
		if not portalOtwarty(w) then
			return { ok = false, powod = "portal_zablokowany", komunikat = PO.teksty.zablokowany }
		end
		return przenies(gracz, id, punkt)
	end
	return { ok = false, powod = "zle_dane" }
end

------------------------------------------------------------------ gem i gniazdo przy portalu (D-205)
-- wygrana ze Strażnikiem w tej sesji (atrybut zmienia się po wczytaniu profilu) → Forest Gem i baner u klienta
local function poStrazniku(gracz: Player)
	local w = gracze[gracz]
	if not BLOKADA or not w or not w.wczytany or gracz:GetAttribute(PO.atrybut_straznika) ~= true then
		return
	end
	if w.portal == "brak" then
		ustawPortal(gracz, w, "gem", true)
		doKlienta(gracz, "gem")
		print(PREFIKS .. gracz.Name .. " got the Forest Gem")
	end
end

-- E przy gnieździe: z gemem → odblokowanie (zapis i scenka u klienta), bez gemu → napis u klienta
local function wlozGem(gracz: Player): any
	if not BLOKADA then
		return { ok = false, powod = "wylaczona" }
	end
	local w = gracze[gracz]
	if not w or not w.wczytany then
		return { ok = false, powod = "wczytywanie" }
	end
	local teraz = os.clock()
	if teraz - w.ostatnieE < 0.5 then
		return { ok = false, powod = "za_szybko" }
	end
	w.ostatnieE = teraz
	if w.portal == "odblokowany" then
		return { ok = false, powod = "juz_odblokowany" }
	end
	-- podpowiedź E działa u klienta — odległość od gniazda serwer sprawdza sam
	local g = kontener:FindFirstChild("Gniazdo")
	local gem = g and g:GetAttribute("Gem")
	local r = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart")
	if typeof(gem) ~= "Vector3" or not r or not r:IsA("BasePart") or (r.Position - gem).Magnitude > PO.zasieg_serwera then
		return { ok = false, powod = "daleko" }
	end
	if w.portal ~= "gem" then
		doKlienta(gracz, "brak_gemu")
		return { ok = false, powod = "brak_gemu" }
	end
	ustawPortal(gracz, w, "odblokowany", true)
	doKlienta(gracz, "odblokowano")
	print(PREFIKS .. gracz.Name .. " placed the Forest Gem — portal unlocked")
	return { ok = true }
end

if BLOKADA then
	task.spawn(function()
		local t0 = os.clock()
		local pp: ProximityPrompt? = nil
		while not pp and os.clock() - t0 < 60 and kontener.Parent do
			local g = kontener:FindFirstChild("Gniazdo")
			local e = g and g:FindFirstChild("Punkt E")
			local p = e and e:FindFirstChildOfClass("ProximityPrompt")
			if p then
				pp = p
			else
				task.wait(1)
			end
		end
		if not pp then
			warn(PREFIKS .. "brak gniazda gemu (Gniazdo/Punkt E) — odblokowanie tylko haczykiem testowym")
			return
		end
		local podpowiedz = pp :: ProximityPrompt
		podpowiedz.Triggered:Connect(function(gracz: Player)
			wlozGem(gracz)
		end)
	end)
end

Players.PlayerRemoving:Connect(function(gracz: Player)
	local w = gracze[gracz]
	if w and w.doZapisu then
		w.doZapisu = false
		zapiszPunkty(gracz, w)
	end
	gracze[gracz] = nil
end)
local function nowyGracz(gracz: Player)
	if BLOKADA then
		-- do wczytania profilu Teleport zamknięty (atrybut false — HUD i klient wiedzą od razu)
		gracz:SetAttribute(PO.atrybut_odblokowania, false)
		gracz:GetAttributeChangedSignal(PO.atrybut_straznika):Connect(function()
			poStrazniku(gracz)
		end)
	end
	wczytajPunkty(gracz)
end
Players.PlayerAdded:Connect(nowyGracz)
for _, g in Players:GetPlayers() do
	task.spawn(nowyGracz, g)
end

------------------------------------------------------------------ haczyk testowy i API dla innych skryptów serwera
local function ktory(arg: any): Player?
	if typeof(arg) == "Instance" and arg:IsA("Player") then
		return arg
	elseif type(arg) == "string" then
		return Players:FindFirstChild(arg) :: Player?
	end
	return Players:GetPlayers()[1]
end

-- @proby: haczyk testowy, w wydaniu wycięty (tools/publikacja_bc.py)
sterowanie.OnInvoke = function(polecenie: any, a: any, b: any, c: any): any
	if polecenie == "stan" then
		local g = ktory(a)
		if not g then
			return { ok = false, powod = "brak_gracza" }
		end
		local w = wpis(g)
		local korzen = g.Character and g.Character:FindFirstChild("HumanoidRootPart")
		return {
			ok = true,
			gracz = g.Name,
			odblokowane = listaOdblokowanych(g, w),
			punkty = listaPunktow(g, w),
			wTrakcie = w.wTrakcie,
			odOstatniego = os.clock() - w.ostatnio,
			ostatni = w.ostatniWynik,
			pozycja = korzen and { korzen.Position.X, korzen.Position.Y, korzen.Position.Z } or nil,
		}
	elseif polecenie == "odblokuj" or polecenie == "zablokuj" then
		local g = ktory(b)
		if not g or type(a) ~= "string" or not KRAINY[a] then
			return { ok = false, powod = "zle_dane" }
		end
		wpis(g).odblokowane[a] = (polecenie == "odblokuj") or nil
		return { ok = true, odblokowane = listaOdblokowanych(g, wpis(g)) }
	elseif polecenie == "przenies" then
		-- test: przeniesienie bez kamery i bez blokady czasu (np. postawienie gracza w miasteczku przed próbą)
		local g = ktory(b)
		if not g or type(a) ~= "string" then
			return { ok = false, powod = "zle_dane" }
		end
		wpis(g).ostatnio = -1e9
		local wynik = przenies(g, a, if type(c) == "string" then c else nil)
		wpis(g).ostatnio = -1e9
		return wynik
	elseif polecenie == "odwiedz" then
		-- test: punkt odwiedzony bez chodzenia (a = kraina, b = punkt albo "wszystkie", c = gracz)
		local g = ktory(c)
		if not g or type(a) ~= "string" or not PUNKTY[a] or type(b) ~= "string" then
			return { ok = false, powod = "zle_dane" }
		end
		local w = wpis(g)
		for pid in PUNKTY[a] do
			if b == "wszystkie" or b == pid then
				odwiedz(w, a, pid)
			end
		end
		return { ok = true, punkty = listaPunktow(g, w) }
	elseif polecenie == "zapomnij" then
		-- test: odwiedzone punkty gracza czyszczone (w próbie zapis i tak nie dotyka profilu człowieka)
		local g = ktory(a)
		if not g then
			return { ok = false, powod = "zle_dane" }
		end
		local w = wpis(g)
		w.odwiedzone = {}
		w.doZapisu = true
		return { ok = true, punkty = listaPunktow(g, w) }
	elseif polecenie == "zeruj" then
		local g = ktory(a)
		if g then
			wpis(g).ostatnio = -1e9
		end
		return { ok = g ~= nil }
	elseif polecenie == "portal" then
		-- blokada portalu (D-205): a = "stan" | "ustaw" (b = brak | gem | odblokowany, bez zapisu) | "wczytaj" (b = dane
		-- pakietu z profilu albo nil: decyzja jak po wczytaniu, bez pamięci serwera — test starego zapisu) | "wloz"
		-- (E przy gnieździe, z kontrolą odległości); c = gracz
		local g = ktory(c)
		if not g or not BLOKADA then
			return { ok = false, powod = if g then "wylaczona" else "brak_gracza" }
		end
		local w = wpis(g)
		local wynik: any = { ok = true }
		if a == "ustaw" and (b == "brak" or b == "gem" or b == "odblokowany") then
			w.wczytany = true
			pamiecPortalu[g.UserId] = nil
			ustawPortal(g, w, b, false)
		elseif a == "wczytaj" then
			pamiecPortalu[g.UserId] = nil
			local stan, zrodlo = decyzjaPortalu(g, if type(b) == "table" then b.portal else nil)
			w.zrodloPortalu = zrodlo
			ustawPortal(g, w, stan, false)
		elseif a == "wloz" then
			w.ostatnieE = -1e9
			wynik = wlozGem(g)
		elseif a ~= "stan" then
			return { ok = false, powod = "zle_dane" }
		end
		wynik.portal = w.portal
		wynik.zrodlo = w.zrodloPortalu
		wynik.wczytany = w.wczytany
		wynik.odblokowany = g:GetAttribute(PO.atrybut_odblokowania)
		wynik.gem = g:GetAttribute(PO.atrybut_gemu)
		wynik.straznik = g:GetAttribute(PO.atrybut_straznika)
		return wynik
	end
	return { ok = false, powod = "nieznane_polecenie" }
end
-- @/proby

kontener:SetAttribute("SerwerGotowy", true)
