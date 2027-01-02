--[[
	Prowadzenie — prowadzenie gracza za rękę (poradnik v3; Karol 2.01.2027, uwagi graczy: „tutorial jako filmik prowadzący
	gracza za rękę. Tutorial i to tepanie było niejasne dla ludzi”; ModuleScript w kontenerze Workspace/Poradnik, działa
	tylko u gracza — używa go KlientPoradnika).

		M.bieg(o) → "cel" | "utknal" | "czas" | "przerwany" | "brak"   (czeka do końca biegu)
			król biegnie przed kotem do celu kroku, kot biegnie za nim sam, kamera leci za plecami kota; u celu kamera
			łagodnie wraca do zwykłej, a sterowanie do gracza. o = { D, L, RigNpc, RIG, krol, cel(), krolKoniec(), patrz(),
			brama, lokalne, stopOdl, przerwij(), krolStanal(k) }; cel() może się ruszać (slime)
		M.samKrol(o) — bez biegu kota: król dobiega na swoje miejsce przy celu, sterowanie i kamera zostają graczowi
		M.przelot(o) → true, gdy zagrał do końca — kamera jedzie ulicą miasteczka (D.przelot), przy każdym budynku podpis(i)
		M.podejdz(punkt, odl, maks, przerwij) → true, gdy kot doszedł (zwykłym krokiem, kamera zostaje graczowi)
		M.zajmij() → funkcja oddająca sterowanie, podpowiedzi E i drążek
		M.schowajEkrany(zostaw, pilnowane) → funkcja włączająca z powrotem te ekrany gry, które schowała
	Trasa: L.trasaBiegu (oś Bramy Leśnej, potem prosto), a gdy coś na niej stoi — PathfindingService. Ruch kota to zwykły
	Humanoid:MoveTo u gracza (jak w scence bramy), więc klip biegu dobiera sobie sam model kota. Gdy kot utknie (B.utknal_s)
	albo bieg trwa za długo (B.maks_s), gracz od razu dostaje sterowanie, a król biegnie dalej i czeka przy celu.
]]
local CAS = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local PathfindingService = game:GetService("PathfindingService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local RunService = game:GetService("RunService")

local M = {}
M.kamera = false -- bieg albo przelot trzyma teraz kamerę (czyta to strażnik kamery w KlientPoradnika)
local UP = Vector3.yAxis
local BLOKADA = "PoradnikProwadzenieBlokada"
local KAMERA = "PoradnikProwadzenieKamera"
local KLAWISZE = { Enum.KeyCode.W, Enum.KeyCode.A, Enum.KeyCode.S, Enum.KeyCode.D, Enum.KeyCode.Up, Enum.KeyCode.Down,
	Enum.KeyCode.Left, Enum.KeyCode.Right, Enum.KeyCode.Space, Enum.KeyCode.Thumbstick1, Enum.KeyCode.ButtonA,
	Enum.PlayerActions.CharacterForward, Enum.PlayerActions.CharacterBackward, Enum.PlayerActions.CharacterLeft,
	Enum.PlayerActions.CharacterRight, Enum.PlayerActions.CharacterJump }

------------------------------------------------------------------ pomocnicze
local function plasko(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

local function kierunek(v: Vector3, zapas: Vector3): Vector3
	local w = plasko(v)
	return if w.Magnitude > 1e-3 then w.Unit else zapas
end

local function wolno(a: number): number
	return a * a * (3 - 2 * a)
end

-- obrót w poziomie od kierunku a do b o część `ile` kąta, krótszą stroną i najwyżej o `maks` (bez skoku przy zwrocie)
local function obroc(a: Vector3, b: Vector3, ile: number, maks: number?): Vector3
	local kat = math.atan2(a.X * b.Z - a.Z * b.X, a:Dot(b)) * ile
	if maks then
		kat = math.clamp(kat, -maks, maks)
	end
	local c, s = math.cos(kat), math.sin(kat)
	return Vector3.new(a.X * c - a.Z * s, 0, a.X * s + a.Z * c).Unit
end

local function postac()
	local c = Players.LocalPlayer.Character
	local hum = c and c:FindFirstChildOfClass("Humanoid")
	local hrp = c and c:FindFirstChild("HumanoidRootPart")
	if hum and hrp and hrp:IsA("BasePart") and hum.Health > 0 then
		return hum, hrp
	end
	return nil, nil
end

-- promienie: bez postaci graczy i bez rzeczy poradnika; przeszkodą jest tylko to, przez co nie da się przejść
local function parametry(lokalne)
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	local bezNich = { lokalne }
	for _, g in Players:GetPlayers() do
		if g.Character then
			table.insert(bezNich, g.Character)
		end
	end
	par.FilterDescendantsInstances = bezNich
	par.RespectCanCollide = true
	return par
end

-- sterowanie postacią, podpowiedzi E i drążek na telefonie wyłączone; zwraca funkcję, która oddaje je raz, tak jak były
function M.zajmij(): () -> ()
	local podpowiedzi, dotyk = ProximityPromptService.Enabled, GuiService.TouchControlsEnabled
	ProximityPromptService.Enabled = false
	GuiService.TouchControlsEnabled = false
	pcall(function()
		CAS:BindActionAtPriority(BLOKADA, function()
			return Enum.ContextActionResult.Sink
		end, false, Enum.ContextActionPriority.High.Value + 100, table.unpack(KLAWISZE))
	end)
	local oddane = false
	return function()
		if oddane then
			return
		end
		oddane = true
		pcall(function()
			CAS:UnbindAction(BLOKADA)
		end)
		ProximityPromptService.Enabled = podpowiedzi
		GuiService.TouchControlsEnabled = dotyk
	end
end

-- włączone ekrany gry (HUD, przyciski) chowają się na czas biegu i przelotu, jak w scence bramy; zwraca funkcję, która
-- włącza te same. zostaw = zbiór ekranów poradnika; pilnowane = nazwy ekranów, które ich skrypt sam włącza z powrotem
-- (D.pilnowane_ekrany) — chowamy je za każdym razem, a na koniec zostają takie, jak chciał ich skrypt
function M.schowajEkrany(zostaw: { [Instance]: boolean }, pilnowane: { string }?): () -> ()
	local schowane, polaczenia = {}, {}
	local function schowaj(g: ScreenGui)
		g.Enabled = false
		if not table.find(schowane, g) then
			table.insert(schowane, g)
		end
	end
	for _, g in Players.LocalPlayer:WaitForChild("PlayerGui"):GetChildren() do
		if g:IsA("ScreenGui") and not zostaw[g] then
			if g.Enabled then
				schowaj(g)
			end
			if pilnowane and table.find(pilnowane, g.Name) then
				table.insert(polaczenia, g:GetPropertyChangedSignal("Enabled"):Connect(function()
					if g.Enabled then
						schowaj(g)
					end
				end))
			end
		end
	end
	return function()
		for _, c in polaczenia do
			c:Disconnect()
		end
		table.clear(polaczenia)
		for _, g in schowane do
			if g.Parent then
				g.Enabled = true
			end
		end
		table.clear(schowane)
	end
end

------------------------------------------------------------------ trasa: łamana w rzucie z góry
local function linia(P)
	local dl, suma = { 0 }, 0
	for i = 2, #P do
		suma += (P[i] - P[i - 1]).Magnitude
		dl[i] = suma
	end
	return { P = P, dl = dl, suma = suma }
end

local function punktNa(l, s: number): (Vector3, Vector3)
	local P, dl = l.P, l.dl
	s = math.clamp(s, 0, l.suma)
	for i = 2, #P do
		if s <= dl[i] or i == #P then
			local odcinek = dl[i] - dl[i - 1]
			local a = if odcinek > 1e-3 then math.clamp((s - dl[i - 1]) / odcinek, 0, 1) else 1
			return P[i - 1]:Lerp(P[i], a), kierunek(P[i] - P[i - 1], Vector3.xAxis)
		end
	end
	return P[1], Vector3.xAxis
end

-- jak daleko na trasie jest punkt p (szukamy od odS w przód, żeby nie wracać na odcinek, który kot już minął)
local function rzut(l, p: Vector3, odS: number): number
	local naj, najD = odS, math.huge
	for i = 2, #l.P do
		if l.dl[i] >= odS - 1 and l.dl[i - 1] <= odS + 25 then
			local a, ab = l.P[i - 1], l.P[i] - l.P[i - 1]
			local d2 = ab:Dot(ab)
			local t = if d2 > 1e-4 then math.clamp((p - a):Dot(ab) / d2, 0, 1) else 1
			local s = l.dl[i - 1] + t * math.sqrt(d2)
			local d = (a + ab * t - p).Magnitude
			if s >= odS - 1 and d < najD - 0.01 then
				naj, najD = s, d
			end
		end
	end
	return math.max(odS, naj)
end

-- zwraca: punkty, "prosto" | "nawigacja" | "zaslonieta", nazwa tego, co stoi na trasie prostej (do prób)
local function punktyTrasy(o, skad: Vector3, dokad: Vector3, par)
	local os = if typeof(o.brama) == "Vector3" then { o.brama.X, o.brama.Z } else false
	local P = { plasko(skad) }
	for _, q in o.L.trasaBiegu(o.D.bieg, os, { skad.X, skad.Z }, { dokad.X, dokad.Z }) do
		local v = Vector3.new(q[1], 0, q[2])
		if (v - P[#P]).Magnitude > 1 then
			table.insert(P, v)
		end
	end
	if #P < 2 then
		table.insert(P, plasko(dokad))
	end
	-- coś stoi na trasie → droga z nawigacji (gdy i ona się nie uda, kot biegnie prosto, a utknięcie kończy bieg)
	local wys = UP * (skad.Y + 0.4)
	for i = 2, #P do
		local a, b = P[i - 1] + wys, P[i] + wys
		-- ostatnie 4 studa to sam cel (jajko, lada kuźni)
		local d = (b - a).Magnitude - (if i == #P then 4 else 0)
		local stoi = if d > 1 then workspace:Spherecast(a, 1.1, (b - a).Unit * d, par) else nil
		if stoi then
			local sciezka = PathfindingService:CreatePath({ AgentRadius = 2, AgentHeight = 5, AgentCanJump = false })
			local ok = pcall(function()
				sciezka:ComputeAsync(skad, Vector3.new(dokad.X, skad.Y, dokad.Z))
			end)
			if ok and sciezka.Status == Enum.PathStatus.Success then
				local Q = { plasko(skad) }
				for _, w in sciezka:GetWaypoints() do
					local v = plasko(w.Position)
					if (v - Q[#Q]).Magnitude > 1 then
						table.insert(Q, v)
					end
				end
				if #Q >= 2 then
					return Q, "nawigacja", stoi.Instance:GetFullName()
				end
			end
			return P, "zaslonieta", stoi.Instance:GetFullName()
		end
	end
	return P, "prosto", nil
end

------------------------------------------------------------------ król: biegnie własną linią obok trasy kota, z przewagą
-- zwraca funkcję kroku (dt) wołaną co klatkę przez KlientPoradnika (k.bieg); na miejscu obraca się i kończy (krolStanal)
local function biegKrola(o, k, stan, par)
	local B, RigNpc = o.D.bieg, o.RigNpc
	local dlugosc = RigNpc.dlugosc(o.RIG, "bieg")
	local bieganie = false
	local v, s = 0, 0
	local y = k.cf.Position.Y
	local kier = kierunek(k.cf.LookVector, Vector3.xAxis)
	-- po której stronie trasy biegnie: tam, gdzie już stoi względem kota
	local P = stan.linia.P
	local k0 = kierunek(P[2] - P[1], Vector3.xAxis)
	local bok = if (k.cf.Position - P[1]):Dot(k0:Cross(UP)) < -0.5 then -1 else 1
	stan.bok = bok
	local function ulozLinie(skad: Vector3)
		local W = { plasko(skad) }
		local Pk = stan.linia.P
		-- król stoi za kotem albo obok niego: mija go bokiem, nie przez środek
		local kot = if stan.hrp and stan.hrp.Parent then plasko(stan.hrp.Position) else Pk[1]
		local kp = kierunek(Pk[2] - Pk[1], k0)
		if (W[1] - kot):Dot(kp) < 2 then
			table.insert(W, kot + kp * 1.5 + kp:Cross(UP) * (B.krol_mija * bok))
		end
		-- punkty, które król ma już za sobą, pomija (nowa trasa w biegu nie może go zawrócić)
		local minal = rzut(stan.linia, W[1], stan.s) + 1.5
		local uCelu = plasko(o.krolKoniec(stan.linia.P, bok).Position)
		-- nowa trasa w biegu (slime odszedł), a król jest już prawie na miejscu: prosto tam — punkt osi furtki leżał za nim
		-- i zawracał go tuż przed kota (próba na telefonie 2.01.2027: 2 studa)
		if stan.wersja == 1 or (uCelu - W[1]).Magnitude > 16 then
			for i = 2, #Pk - 1 do
				if stan.linia.dl[i] > minal then
					local kd = kierunek(Pk[i + 1] - Pk[i - 1], k0)
					table.insert(W, Pk[i] + kd:Cross(UP) * (B.krol_bok * bok))
				end
			end
		end
		table.insert(W, uCelu)
		return linia(W)
	end
	local l = ulozLinie(k.cf.Position)
	local odswiezono, wersja = os.clock(), stan.wersja
	return function(dt: number)
		if wersja ~= stan.wersja then -- kot dostał nową trasę (slime odszedł)
			wersja = stan.wersja
			l, s = ulozLinie(k.cf.Position), 0
		end
		-- cel, który się rusza (slime): ostatni punkt linii za nim
		if os.clock() - odswiezono > 0.25 and l.suma - s > 2 then
			odswiezono = os.clock()
			l.P[#l.P] = plasko(o.krolKoniec(stan.linia.P, bok).Position)
			l = linia(l.P)
		end
		local reszta = l.suma - s
		-- przewaga = o ile dalej na trasie kota jest król; kot już nie biegnie → król dobiega sam
		local przewaga = rzut(stan.linia, plasko(k.cf.Position), stan.s) - stan.s
		stan.przewaga = przewaga
		local chce = if stan.koniec then B.predkosc
			else math.clamp(math.max(stan.v, 8) + 2.4 * (B.krol_przed - przewaga), 0, B.krol_maks)
		if not stan.koniec and przewaga > B.krol_przed * 2.4 then
			chce = 0 -- kot został z tyłu: król czeka
		end
		chce = math.min(chce, 5 + reszta * 5)
		v += (chce - v) * math.min(1, dt * 7)
		s = math.min(l.suma, s + v * dt)
		local p, kd = punktNa(l, s)
		local naMiejscu = l.suma - s < 0.2
		if naMiejscu then
			kd = kierunek(o.krolKoniec(stan.linia.P, bok).LookVector, kd)
		end
		kier = obroc(kier, kd, 1 - math.exp(-dt * 9))
		local g = workspace:Raycast(Vector3.new(p.X, y + 5, p.Z), -UP * 14, par)
		if g then
			y += (g.Position.Y - y) * math.min(1, dt * 14)
		end
		local poz = Vector3.new(p.X, y, p.Z)
		k.cf = CFrame.lookAt(poz, poz + kier)
		RigNpc.ustaw(k.u, k.cf)
		if not naMiejscu and v > 2.5 and not bieganie then
			bieganie = true
			RigNpc.graj(k.u, "bieg", 0.15)
		elseif bieganie and (naMiejscu or v < 1.2) then
			bieganie = false
			RigNpc.graj(k.u, "spoczynek", 0.2)
		end
		local tempo = if bieganie then math.clamp(v * dlugosc / B.krok_st, 0.55, 1.7) else 1
		RigNpc.krok(k.u, dt * tempo, 0, 0)
		if naMiejscu and kier:Dot(kd) > 0.995 then
			k.bieg = nil
			o.krolStanal(k)
		end
	end
end

------------------------------------------------------------------ kamera za plecami kota
local function kameraBiegu(o, hrp, stan, par)
	local K = o.D.bieg.kamera
	local kam = workspace.CurrentCamera
	local z0, pole0 = kam.CFrame, kam.FieldOfView
	-- odległość zwykłej kamery: na koniec oddajemy ją dokładnie tam, gdzie postawi ją moduł kamery Robloxa
	local odl0 = math.clamp((z0.Position - kam.Focus.Position).Magnitude, 7, 24)
	local kier = kierunek(z0.LookVector, Vector3.xAxis)
	local zbl, t0 = 1, os.clock()
	local wyjscie: number? = nil
	local pole1 = pole0
	M.kamera = true
	kam.CameraType = Enum.CameraType.Scriptable
	RunService:BindToRenderStep(KAMERA, Enum.RenderPriority.Camera.Value + 1, function(dt)
		if kam ~= workspace.CurrentCamera or not hrp.Parent then
			return
		end
		local teraz = os.clock()
		local p = hrp.Position
		-- kadr patrzy na punkt trasy K.przod studów przed kotem: zakręt zaczyna się wcześniej, a zwrot idzie właściwą stroną
		local q, kt = punktNa(stan.linia, stan.s + K.przod)
		local kd = kierunek(q - plasko(p), kt)
		if wyjscie then
			kd = kierunek(o.patrz() - p, kier)
			if o.skos then -- kadr z boku kota: cel po jednej stronie, król po drugiej
				kd = kd * math.cos(o.skos) + kd:Cross(UP) * (math.sin(o.skos) * (stan.bok or 1))
			end
		end
		kier = obroc(kier, kd, 1 - math.exp(-dt * (if wyjscie then 6 else 3.6)), K.obrot * dt)
		local prawo = kier:Cross(UP)
		local poz = p - kier * K.tyl + UP * K.gora - prawo * (K.bok * (stan.bok or 1))
		local patrz = p + kier * K.przed + UP
		local od = p + UP * 3
		local r = workspace:Spherecast(od, 0.7, poz - od, par)
		local ile = if r then math.max(0.25, r.Distance / (poz - od).Magnitude) else 1
		zbl += (ile - zbl) * math.min(1, dt * (if ile < zbl then 14 else 2.5))
		local cf = CFrame.lookAt(od + (poz - od) * zbl, patrz)
		local a = wolno(math.clamp((teraz - t0) / K.wejscie_s, 0, 1))
		kam.FieldOfView = pole0 + (K.pole - pole0) * a
		if a < 1 then
			cf = z0:Lerp(cf, a)
		end
		if wyjscie then
			-- zwykła kamera: patrzy na głowę kota z tej samej odległości co przed biegiem, lekko z góry
			local e = wolno(math.clamp((teraz - wyjscie) / K.wyjscie_s, 0, 1))
			local glowa = p + UP * 1.5
			cf = cf:Lerp(CFrame.lookAt(glowa - (kier * 18 - UP * 5).Unit * odl0, glowa), e)
			kam.FieldOfView = pole1 + (pole0 - pole1) * e
		end
		kam.CFrame = cf
		kam.Focus = CFrame.new(p + UP * 1.5)
	end)
	local function puszczaj()
		pcall(function()
			RunService:UnbindFromRenderStep(KAMERA)
		end)
		M.kamera = false
		if kam.CameraType == Enum.CameraType.Scriptable then
			kam.CameraType = Enum.CameraType.Custom
		end
		kam.FieldOfView = pole0
	end
	return {
		-- łagodny powrót do zwykłej kamery
		koniec = function()
			pole1 = kam.FieldOfView
			wyjscie = os.clock()
			task.wait(K.wyjscie_s)
			puszczaj()
		end,
		-- natychmiast (kamerę przejęła scenka albo walka)
		utnij = puszczaj,
	}
end

------------------------------------------------------------------ bieg
function M.bieg(o): string
	local B = o.D.bieg
	local hum, hrp = postac()
	local cel = o.cel()
	if not (hum and hrp) or hrp.Anchored or not cel then
		return "brak"
	end
	local par = parametry(o.lokalne)
	local P, droga, stoi0 = punktyTrasy(o, hrp.Position, cel, par)
	hum, hrp = postac() -- nawigacja mogła chwilę liczyć
	if not (hum and hrp) or hrp.Anchored or o.przerwij() then
		return "przerwany"
	end
	local stan = { linia = linia(P), s = 0, v = 0, koniec = false, bok = 1, droga = droga, hrp = hrp, wersja = 1, przewaga = 0,
		dokad = plasko(cel), przebiegl = 0, przeszkoda = stoi0 } -- .nowa: trasa policzona w biegu obok
	local k = o.krol
	if k then
		k.bieg = biegKrola(o, k, stan, par)
	end
	local oddaj = M.zajmij()
	local kamera = kameraBiegu(o, hrp, stan, par)
	local predkosc = hum.WalkSpeed
	hum.WalkSpeed = B.predkosc
	local wynik = "czas"
	local t0 = os.clock()
	local ok, blad = pcall(function()
		local ostatni, stoi, skok, liczy = 0, 0, false, false
		local przeliczono, ruszyl = t0, if k then nil else t0 -- kot rusza, gdy król jest już przed nim
		local poprzedni = plasko(hrp.Position)
		while os.clock() - t0 < B.maks_s do
			local dt = RunService.Heartbeat:Wait()
			if o.przerwij() or hum.Health <= 0 or not hrp.Parent or hrp.Anchored then
				wynik = "przerwany"
				return
			end
			local p = plasko(hrp.Position)
			stan.v = plasko(hrp.AssemblyLinearVelocity).Magnitude
			stan.przebiegl += (p - poprzedni).Magnitude
			poprzedni = p
			-- nowa trasa do celu, który odszedł (policzona obok): od miejsca, w którym kot jest teraz
			local n = stan.nowa
			if n then
				stan.nowa = nil
				cel = n.cel
				stan.linia, stan.dokad, stan.s = n.linia, plasko(n.cel), 0
				stan.wersja += 1
				if n.droga ~= "prosto" then
					stan.droga, stan.przeszkoda = n.droga, n.przeszkoda
				end
			end
			stan.s = rzut(stan.linia, p, stan.s)
			local c = o.cel() or cel
			if (p - plasko(c)).Magnitude <= o.stopOdl then
				wynik = "cel"
				return
			end
			if not ruszyl and (stan.przewaga >= B.rusza_st or os.clock() - t0 > B.rusza_s) then
				ruszyl = os.clock()
			end
			-- cel, który chodzi (slime): gdy odszedł od końca trasy, liczymy ją od nowa od miejsca kota
			-- (nawigacja liczy chwilę, więc obok — kot i król biegną w tym czasie dalej)
			if ruszyl and not liczy and os.clock() - przeliczono > B.przelicz_s and (plasko(c) - stan.dokad).Magnitude > B.przelicz_st then
				liczy = true
				task.spawn(function()
					local okT, P2, droga2, stoi2 = pcall(punktyTrasy, o, hrp.Position, c, par)
					przeliczono = os.clock()
					liczy = false
					if okT and not stan.koniec then
						stan.nowa = { linia = linia(P2), cel = c, droga = droga2, przeszkoda = stoi2 }
					end
				end)
			end
			if ruszyl and os.clock() - ostatni >= B.odswiez_s then
				ostatni = os.clock()
				if (c - cel).Magnitude > 0.5 then
					cel = c
					stan.linia.P[#stan.linia.P] = plasko(c)
					stan.linia = linia(stan.linia.P)
				end
				local q = punktNa(stan.linia, stan.s + B.punkt_przed)
				hum:MoveTo(Vector3.new(q.X, hrp.Position.Y, q.Z))
			end
			-- utknął: najpierw jeden podskok (próg, korzeń), potem sterowanie wraca do gracza
			stoi = if stan.v < 3 and ruszyl and os.clock() - ruszyl > 0.5 then stoi + dt else 0
			if stoi > B.utknal_s then
				if skok then
					wynik = "utknal"
					return
				end
				skok, stoi = true, 0
				hum.Jump = true
			end
		end
	end)
	stan.koniec = true -- król dobiega do swojego miejsca sam
	if hum.Parent then
		if hrp.Parent and wynik ~= "przerwany" then
			hum:MoveTo(hrp.Position)
		end
		if hum.WalkSpeed == B.predkosc then
			hum.WalkSpeed = predkosc
		end
	end
	oddaj()
	if wynik == "przerwany" then
		kamera.utnij()
	else
		kamera.koniec()
	end
	if not ok then
		warn(o.D.prefiks .. "bieg: " .. tostring(blad))
		wynik = "przerwany"
	end
	M.ostatni = { wynik = wynik, droga = stan.droga, czas = os.clock() - t0, dlugosc = stan.przebiegl, przeszkoda = stan.przeszkoda }
	return wynik
end

-- kot już stoi przy celu: król biegnie tam sam (to samo `o` co w M.bieg)
function M.samKrol(o)
	local k = o.krol
	local _, hrp = postac()
	if not k then
		return
	end
	local skad = plasko(k.cf.Position)
	local dokad = plasko(if hrp then hrp.Position else k.cf.Position)
	-- linia kota z jednego odcinka (od króla do kota): z niej król bierze tylko kierunek przy slime'ie
	local P = { skad, dokad }
	if (dokad - skad).Magnitude < 0.5 then
		P[2] = skad + kierunek(k.cf.LookVector, Vector3.xAxis)
	end
	local cel = o.cel()
	if cel and (plasko(cel) - skad).Magnitude > 0.5 then
		P[2] = plasko(cel)
	end
	local l = linia(P)
	k.bieg = biegKrola(o, k, { linia = l, s = l.suma, v = 0, koniec = true, bok = 1, hrp = hrp, wersja = 1, przewaga = 0 },
		parametry(o.lokalne))
end

-- kot sam podchodzi zwykłym krokiem (krok „krol”: gracz stoi bez ruchu); ruch gracza od razu to przerywa
function M.podejdz(punkt: Vector3, odl: number, maks: number, przerwij: () -> boolean): boolean
	local t0, ostatni = os.clock(), 0
	while os.clock() - t0 < maks do
		local hum, hrp = postac()
		if not (hum and hrp) or hrp.Anchored or przerwij() then
			return false
		end
		local d = plasko(punkt - hrp.Position)
		if d.Magnitude <= odl then
			hum:MoveTo(hrp.Position)
			return true
		end
		if os.clock() - ostatni > 0.5 then
			ostatni = os.clock()
			hum:MoveTo(hrp.Position + d.Unit * math.max(0.5, d.Magnitude - odl + 1))
		end
		RunService.Heartbeat:Wait()
	end
	return false
end

------------------------------------------------------------------ przelot przez miasteczko (D.przelot)
-- o = { D, zostaw, podpis(i | nil), zaslon(przezroczystosc, czas), przerwij() }; kamera mija budynki jednym ruchem: przy każdym zwalnia
-- (położenie na linii kadrów = x − 0,85·sin(2πx)/2π), a podpis zmienia się w połowie drogi między budynkami
function M.przelot(o): boolean
	local S = o.D.przelot
	local kadry = S.kadry
	local hum, hrp = postac()
	local kam = workspace.CurrentCamera
	if not (hum and hrp and kam) or #kadry < 2 then
		return false
	end
	local A, C = {}, {}
	for i, k in kadry do
		local st = Vector3.new(k.stoisko[1], k.stoisko[2], k.stoisko[3])
		local kier = kierunek(Vector3.new(k.kier[1], 0, k.kier[3]), Vector3.zAxis)
		local oko, patrz = k.oko_od, k.patrz_od -- kadr z własnym miejscem kamery (przesunięcia od stoiska)
		A[i] = if oko then st + Vector3.new(oko[1], oko[2], oko[3]) else st + kier * S.odl + UP * S.gora
		C[i] = if patrz then st + Vector3.new(patrz[1], patrz[2], patrz[3]) else st - kier * S.patrz_w_glab + UP * S.patrz_gora
	end
	local n = #kadry
	local function naLinii(T, x: number): Vector3
		local i = math.clamp(math.floor(x) + 1, 1, n - 1)
		return T[i] + (T[i + 1] - T[i]) * (x - (i - 1))
	end
	local oddaj = M.zajmij()
	local pokazEkrany = nil
	local wynik = false
	local pole0 = kam.FieldOfView
	local powrot = kam.CFrame
	local ok, blad = pcall(function()
		o.zaslon(0, S.ciemno_s)
		pokazEkrany = M.schowajEkrany(o.zostaw, o.D.pilnowane_ekrany)
		hum:MoveTo(hrp.Position)
		M.kamera = true
		kam.CameraType = Enum.CameraType.Scriptable
		local x0, x1 = -0.28, n - 1 + 0.28
		local czas = (x1 - x0) * S.kadr_s
		local t0 = os.clock()
		local napis = 0
		RunService:BindToRenderStep(KAMERA, Enum.RenderPriority.Camera.Value + 1, function()
			local x = x0 + math.clamp((os.clock() - t0) / S.kadr_s, 0, x1 - x0)
			local g = x - 0.85 * math.sin(2 * math.pi * x) / (2 * math.pi)
			kam.CFrame = CFrame.lookAt(naLinii(A, g), naLinii(C, g))
			kam.FieldOfView = S.pole
		end)
		task.spawn(o.zaslon, 1, S.jasno_s)
		while os.clock() - t0 < czas - S.ciemno_s do
			if o.przerwij() then
				return
			end
			local i = math.clamp(math.floor(x0 + (os.clock() - t0) / S.kadr_s + 0.5) + 1, 1, n)
			if i ~= napis then
				napis = i
				o.podpis(i)
			end
			RunService.Heartbeat:Wait()
		end
		wynik = true
	end)
	if not ok then
		warn(o.D.prefiks .. "przelot: " .. tostring(blad))
	end
	o.zaslon(0, S.ciemno_s)
	o.podpis(nil)
	pcall(function()
		RunService:UnbindFromRenderStep(KAMERA)
	end)
	if pokazEkrany then
		pokazEkrany()
	end
	kam.FieldOfView = pole0
	M.kamera = false
	if kam.CameraType == Enum.CameraType.Scriptable then
		kam.CFrame = powrot
		kam.CameraType = Enum.CameraType.Custom
	end
	oddaj()
	o.zaslon(1, S.jasno_s)
	return wynik
end

return M
