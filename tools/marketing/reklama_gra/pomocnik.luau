-- ReklamaPomocnik: tylko w Play (próba), nic nie trafia do zapisanego miejsca.
-- Kamera reklamy w pionie dla walki (haczyk na interfejsie walki), wolna kamera poza walką, pasek czasu dla montażu,
-- dziennik chwil i scenka kuźni z wybranym wynikiem (te same moduły co w grze).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Http = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local lp = Players.LocalPlayer

local kont = Instance.new("Folder")
kont.Name = "Reklama"
kont.Parent = workspace
local polecenie = Instance.new("BindableFunction")
polecenie.Name = "Polecenie"
polecenie.Parent = kont

local dziennik = {}
local function ms(): number
	return math.floor(os.clock() * 1000)
end
local function zapis(n: string, d: any?)
	if #dziennik < 4000 then
		table.insert(dziennik, { ms(), n, d })
	end
end

------------------------------------------------------------------ pasek czasu (dół ekranu, wycinany w montażu)
local gui = Instance.new("ScreenGui")
gui.Name = "Freecam" -- (tej nazwy nie chowa ani walka, ani przelot krainy)
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.DisplayOrder = 100000
pcall(function()
	gui.ScreenInsets = Enum.ScreenInsets.None
end)
local WYS_PASKA = 12
local pasek = Instance.new("Frame")
pasek.BorderSizePixel = 0
pasek.BackgroundColor3 = Color3.new(0, 0, 0)
pasek.AnchorPoint = Vector2.new(0, 1)
pasek.Position = UDim2.fromScale(0, 1)
pasek.Size = UDim2.new(1, 0, 0, WYS_PASKA)
pasek.Parent = gui
local komorki = {}
for i = 1, 24 do
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.Position = UDim2.fromScale((i - 1) / 24, 0)
	f.Size = UDim2.fromScale(1 / 24, 1)
	f.BackgroundColor3 = if i == 1 then Color3.new(1, 1, 1) else Color3.new(0, 0, 0)
	f.Parent = pasek
	komorki[i] = f
end
gui.Parent = lp:WaitForChild("PlayerGui")
local stareBity = {}
-- paski, umiejetnosci: karty ze statystykami i wstęgi z nazwami ciosów (Karol 26.12.2026: w reklamie bez nich)
local opcje: any = { pasy = false, napisyPrzelotu = false, fovSkala = nil, fov = nil, czysto = false, fovDobicia = nil,
	paski = false, umiejetnosci = false, baner = nil, jajkoNapisy = false, tabliczki = false, platki = false, obrysy = true, chmurka = true, dof = nil }
local mojFov = -1
local function schowajPasy(pg: Instance)
	for _, n in { "BramaKino", "KinoPasy", "PanelAdmina" } do
		local g = pg:FindFirstChild(n)
		if g and g:IsA("ScreenGui") and g.Enabled then
			g.Enabled = false
		end
	end
	local t = pg:FindFirstChild("KinoJajkaTlo")
	if t then
		for _, f in t:GetChildren() do
			if f:IsA("Frame") and f.BackgroundColor3 == Color3.new(0, 0, 0) and f.Size.X.Scale == 1 and f.Size.Y.Scale > 0 and f.Size.Y.Scale <= 0.091 then
				f.Visible = false
			end
		end
	end
	local kj = pg:FindFirstChild("KinoJajka")
	if kj and kj:IsA("ScreenGui") and kj.Enabled and not opcje.jajkoNapisy then
		kj.Enabled = false -- okrzyki i karta peta; konfetti (KinoJajkaTlo) zostaje
	end
	local c = pg:FindFirstChild("CutscenkaBiomuTlo")
	if c then
		for _, n in { "PasGora", "PasDol" } do
			local f = c:FindFirstChild(n)
			if f and f:IsA("GuiObject") then
				f.Visible = false
			end
		end
	end
end
local ZOSTAW = { Freecam = true, Awans = true, HUD = true, TouchGui = true, ReklamaBeben = true }
local function czysto(pg: Instance)
	for _, g in pg:GetChildren() do
		if g:IsA("ScreenGui") and g.Enabled and not ZOSTAW[g.Name] and string.sub(g.Name, 1, 4) ~= "Kino" then
			g.Enabled = false
		end
	end
	local hud = pg:FindFirstChild("HUD")
	if hud then
		for _, f in hud:GetChildren() do
			if f:IsA("GuiObject") and f.Visible then
				f.Visible = false
			end
		end
	end
	for _, n in { "WykrzyknikMistrza", "WykrzyknikQuestow" } do -- czerwone „!” w miasteczku
		local w = pg:FindFirstChild(n)
		if w and w:IsA("LayerCollector") then
			w.Enabled = false
		end
	end
	local szyldy = pg:FindFirstChild("SzyldyMiasta")
	for _, n in { "Kosci", "Questy" } do
		local w = szyldy and szyldy:FindFirstChild(n)
		w = w and w:FindFirstChild("Wykrzyknik")
		if w and w:IsA("GuiObject") then
			w.Visible = false
		end
	end
end
------------------------------------------------------------------ świat bez tabliczek, dużych płatków śniegu i konturów
local schowaneGui: { [Instance]: boolean } = {}
local function tabliczka(d: Instance)
	if opcje.chmurka == false and d.Name == "Chmurka" and d:IsA("BillboardGui") then
		d.Enabled = false -- dymek z „?” nad kowadłem (kuźnia w reklamie: widać kucie, a potem czysty przedmiot)
		return
	end
	if not opcje.tabliczki and d:IsA("BillboardGui") and d.Enabled and d:FindFirstChildWhichIsA("TextLabel", true) then
		d.Enabled = false
		schowaneGui[d] = true
	end
end
workspace.DescendantAdded:Connect(function(d)
	if d:IsA("BillboardGui") then
		task.defer(tabliczka, d)
	elseif d:IsA("Highlight") and not opcje.obrysy then
		task.defer(function()
			d.Enabled = false
		end)
	end
end)
-- strój z kuźni wygrywa ze startowym od kowala: nagranie przebiera kota z pominięciem okna ekwipunku, więc zwykły hełm trzeba zdjąć samemu
local function jedenStroj()
	for k, v in lp:GetAttributes() do
		local klasa = string.match(k, "^StrojProba_(.+)$")
		local kuz = klasa and lp:GetAttribute("StrojKuzni_" .. klasa)
		if klasa and v ~= "" and type(kuz) == "string" and string.find(kuz, "_helm", 1, true) then
			lp:SetAttribute(k, "")
		end
	end
end
lp.AttributeChanged:Connect(function(n: string)
	if string.sub(n, 1, 5) == "Stroj" then
		task.defer(jedenStroj)
	end
end)
task.defer(jedenStroj)
local function porzadki(): string
	jedenStroj()
	local a, b, c = 0, 0, 0
	for _, d in workspace:GetDescendants() do
		if d:IsA("BillboardGui") then
			local byl = d.Enabled
			tabliczka(d)
			if byl and not d.Enabled then
				a += 1
			end
		elseif d:IsA("Highlight") and not opcje.obrysy and d.Enabled then
			d.Enabled = false
			schowaneGui[d] = true
			b += 1
		elseif d:IsA("ParticleEmitter") and d.Name == "Duze" and not opcje.platki then -- świąteczny śnieg (SwietaClient)
			for _, e in { d, d.Parent and d.Parent:FindFirstChild("Male") } do
				if e and e:IsA("ParticleEmitter") then
					e.Enabled = false
					e:Clear()
					c += 1
				end
			end
		end
	end
	if opcje.tabliczki or opcje.obrysy then
		for g in schowaneGui do
			if (g:IsA("BillboardGui") and opcje.tabliczki) or (g:IsA("Highlight") and opcje.obrysy) then
				(g :: any).Enabled = true
				schowaneGui[g] = nil
			end
		end
	end
	return string.format("tabliczki %d, obrysy %d, platki %d", a, b, c)
end
local dof: DepthOfFieldEffect? = nil
local function glebia()
	local w = opcje.dof
	if not w then
		if dof then
			dof:Destroy()
			dof = nil
		end
		return
	end
	local e = dof
	if not e or not e.Parent then
		e = Instance.new("DepthOfFieldEffect")
		e.Name = "ReklamaGlebia"
		e.Parent = workspace.CurrentCamera
		dof = e
	end
	(e :: DepthOfFieldEffect).FocusDistance = w.dal or 17;
	(e :: DepthOfFieldEffect).InFocusRadius = w.promien or 9;
	(e :: DepthOfFieldEffect).FarIntensity = w.tlo or 0.25;
	(e :: DepthOfFieldEffect).NearIntensity = w.blisko or 0
end

RunService:BindToRenderStep("ReklamaCzas", Enum.RenderPriority.Last.Value + 20, function()
	if not gui.Enabled then
		gui.Enabled = true
	end
	local pg = lp:FindFirstChildOfClass("PlayerGui")
	if pg then
		if not opcje.pasy then
			schowajPasy(pg)
		end
		if opcje.czysto then
			czysto(pg)
		end
		if not opcje.napisyPrzelotu then
			local n = pg:FindFirstChild("CutscenkaBiomuNapisy")
			if n and n:IsA("ScreenGui") and n.Enabled then
				n.Enabled = false
			end
		end
	end
	local kam = workspace.CurrentCamera
	local dob = opcje.fovDobicia and workspace:FindFirstChild("DobiciaUnique")
	if dob and dob:GetAttribute("Trwa") == true then
		if math.abs(kam.FieldOfView - mojFov) > 0.01 then
			mojFov = math.deg(2 * math.atan(math.tan(math.rad(kam.FieldOfView / 2)) * (opcje.fovDobicia :: number)))
			kam.FieldOfView = mojFov
			mojFov = kam.FieldOfView
		end
	elseif opcje.fov then
		kam.FieldOfView = opcje.fov
	elseif opcje.fovSkala then
		if math.abs(kam.FieldOfView - mojFov) > 0.01 then
			mojFov = math.min(110, math.deg(2 * math.atan(math.tan(math.rad(kam.FieldOfView / 2)) * opcje.fovSkala)))
			kam.FieldOfView = mojFov
			mojFov = kam.FieldOfView
		end
	end
	local t = ms() % 4194304
	for b = 0, 21 do
		local v = math.floor(t / 2 ^ b) % 2 == 1
		if stareBity[b] ~= v then
			stareBity[b] = v
			komorki[23 - b].BackgroundColor3 = if v then Color3.new(1, 1, 1) else Color3.new(0, 0, 0)
		end
	end
end)

------------------------------------------------------------------ walka: interfejs w pionie i kamera
local M = workspace:WaitForChild("TestWalki2", 60):WaitForChild("Moduly", 30)
local I = require(M:WaitForChild("InterfejsWalki2")) :: any
local O = require(M:WaitForChild("OdtwarzaczWalki2")) :: any
local A = require(M:WaitForChild("Aktorzy")) :: any
local P = I
local pion = M:FindFirstChild("InterfejsWalki2Pion")
if pion then
	P = require(pion) :: any
	I.nowy = P.nowy
end
kont:SetAttribute("Pion", pion ~= nil)
local awansPion = script:FindFirstChild("AwansEfektPion")
if awansPion then
	local klient = lp.PlayerScripts:FindFirstChild("Client")
	local org = klient and klient:FindFirstChild("AwansEfekt")
	if org then
		local a, b = require(org) :: any, require(awansPion) :: any
		a.graj = b.graj
		kont:SetAttribute("AwansPion", true)
	end
end
P.pokazTempo = function() end
P.pokazDzwiek = function() end
P.pokazPomin = function() end
P.pokazInfoPominiecia = function() end
P.zapowiedzPasywki = function() end
local starePaski, stareUm, staryBaner = P.pokazPaski, P.pokazUmiejetnosc, P.pokazBaner
P.pokazPaski = function(ui: any, widoczne: boolean)
	return starePaski(ui, widoczne and opcje.paski)
end
P.pokazUmiejetnosc = function(ui: any, ...)
	if opcje.umiejetnosci then
		return stareUm(ui, ...)
	end
end
local staryNapis = P.napis
P.napis = function(ui: any, punkt: any, tekst: any, styl: any, przes: any, obrot: any, kolor: any, kto: any, dane: any)
	if type(dane) == "table" and dane.efekt and not opcje.umiejetnosci then
		return -- tabliczka nałożonego stanu („ARMOR BREAK! 3”); liczby obrażeń i „CRITICAL!” zostają
	end
	return staryNapis(ui, punkt, tekst, styl, przes, obrot, kolor, kto, dane)
end
P.pokazBaner = function(ui: any, tekst: string, a: any, b: any, wys: number?)
	return staryBaner(ui, tekst, a, b, opcje.baner or wys)
end

local plan: any = nil
local scena: any = nil
local uj: any = nil
local hit = { t = -100, sila = 0, nr = -1 }
local licznik = {}
local dobicieBylo = false
local gladkie = { p = Vector3.zero, c = Vector3.zero }
local poprzedni = os.clock()

local function gladko(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function ziemia(m: any): CFrame
	return m.hrp.CFrame * m.kor:Inverse()
end
local function znajdz(ui: any)
	for _, k in workspace:GetChildren() do
		local f = k:FindFirstChild("ScenaLokalna")
		if f then
			local g, w
			for _, m in f:GetChildren() do
				if m:IsA("Model") and m:GetAttribute("Lokalny") then
					if m:GetAttribute("WlascicielId") then
						g = m
					else
						w = w or m
					end
				end
			end
			if g and w then
				local function opis(m: Model): any
					local klucz = string.sub(m.Name, 1, -9)
					local wp = A.wpis(klucz)
					return { model = m, klucz = klucz, hrp = m:FindFirstChild("HumanoidRootPart"), h = wp.wysokosc, szer = wp.szerokosc,
						kor = CFrame.new(wp.hrp[1], wp.hrp[2], wp.hrp[3]) }
				end
				local a, b = opis(g), opis(w)
				local pa, pb = ziemia(a).Position, ziemia(b).Position
				local d = Vector3.new(pb.X - pa.X, 0, pb.Z - pa.Z)
				local X = d.Unit
				local Y = Vector3.yAxis
				local s = { ui = ui, gracz = a, wrog = b, S = d.Magnitude, hG = a.h, hW = b.h,
					cf = CFrame.fromMatrix((pa + pb) / 2, X, Y, X:Cross(Y)) }
				s.dom = { gracz = s.cf:PointToObjectSpace(pa), wrog = s.cf:PointToObjectSpace(pb) }
				return s
			end
		end
	end
	return nil
end
local function wart(r: any, s: any): number
	return r[1] * s.S + r[2] * s.hG + r[3] * s.hW + r[4]
end
local function wek(p: any, s: any): Vector3
	return Vector3.new(wart(p[1], s), wart(p[2], s), wart(p[3], s))
end
local function klucz(st: any): string
	if st.tPokonany and st.tau >= st.tPokonany - 0.38 + (plan.koniecPo or 0) then
		if plan.wynik and st.tRadosc and st.tau >= st.tRadosc + (plan.wynikPo or 0) then
			return "wynik"
		end
		return "koniec"
	end
	if not st.biezace or not st.kto then
		return "start"
	end
	return st.kto
end
local autoMiejsce: any = nil
local function rezyser(ui: any)
	if not opcje.paski then
		for _, p in ui.paski do
			if p.tabliczka.Visible then
				p.tabliczka.Visible = false
			end
		end
	end
	if ui.vs and ui.vs.Visible then
		ui.vs.Visible = false
	end
	if ui.tura and ui.tura.Visible then
		ui.tura.Visible = false
	end
	if ui.turaTlo and ui.turaTlo.Visible then
		ui.turaTlo.Visible = false
	end
	if not autoMiejsce or not autoMiejsce.Parent then
		autoMiejsce = lp.PlayerGui:FindFirstChild("MiejsceAuto", true)
	end
	if autoMiejsce and autoMiejsce.Visible then
		autoMiejsce.Visible = false
	end
	local ab = lp.PlayerGui:FindFirstChild("AutoWalka")
	if ab and ab:IsA("ScreenGui") and ab.Enabled then
		ab.Enabled = false
	end
	if not scena or scena.ui ~= ui then
		local s = znajdz(ui)
		if not s then
			return
		end
		scena, uj, licznik = s, nil, {}
		hit.nr = -1
		dobicieBylo = false
		zapis("scena", { S = s.S, hG = s.hG, hW = s.hW, gracz = s.gracz.klucz, wrog = s.wrog.klucz })
	end
	local st = O.stan()
	local teraz = os.clock()
	local dt = math.clamp(teraz - poprzedni, 0.001, 0.1)
	poprzedni = teraz
	-- chwile trafień do dziennika i do wstrząsu
	if st.trafienie and st.biezace ~= hit.nr and st.tau >= st.trafienie then
		hit.nr = st.biezace
		hit.t = teraz
		hit.sila = (if st.krytyk then 1.6 else 1) * ((plan and plan.wstrzas) or 0.25)
		zapis("cios", { kto = st.kto, krytyk = st.krytyk, tau = st.tau, hpW = st.paskiWrog, hpG = st.paskiGracz, um = st.umiejetnosc })
	end
	if not plan then
		return
	end
	local k = klucz(st)
	-- ciag: jedno ciągłe ujęcie przez cios i powalenie (bez skoku kamery); po dobiciu Unique obowiązuje już „koniec”
	local trwa = if plan.ciag and uj and (uj.k == "gracz" or uj.k == "wrog") and not dobicieBylo then uj.k else nil
	if trwa and k == "koniec" then
		k = trwa
	end
	local lista = plan[k] or plan[if k == "wynik" then "koniec" else "gracz"] or plan.start
	if not lista then
		return
	end
	local znak = k .. (if k == "gracz" or k == "wrog" then tostring(st.biezace) else "")
	if trwa and k == trwa then
		znak = uj.znak
	end
	if not uj or uj.znak ~= znak then
		local tenSam = uj and uj.k == k and plan.trzymaj
		if not tenSam then
			licznik[k] = (licznik[k] or 0) + 1
			local u = lista[(licznik[k] - 1) % #lista + 1]
			uj = { znak = znak, k = k, t0 = teraz, u = u }
			gladkie.p, gladkie.c = nil :: any, nil :: any
			zapis("ujecie", { k = k, nr = licznik[k], tau = st.tau, ev = st.biezace, kto = st.kto })
		else
			uj.znak = znak
		end
	end
	local u = uj.u
	local s = scena
	if not s.gracz.hrp.Parent or not s.wrog.hrp.Parent then
		return
	end
	local q = (teraz - uj.t0) / (u.czas or 1.5)
	q = if u.liniowo then math.clamp(q, 0, 1) else gladko(q)
	local p = wek(u.p0, s):Lerp(wek(u.p1 or u.p0, s), q)
	local c = wek(u.c0, s):Lerp(wek(u.c1 or u.c0, s), q)
	local fov = (u.fov and u.fov[1] or 55) + ((u.fov and (u.fov[2] or u.fov[1]) or 55) - (u.fov and u.fov[1] or 55)) * q
	local sl = u.sledz
	if sl then
		local kto = s[sl[1]]
		local d = s.cf:PointToObjectSpace(ziemia(kto).Position) - s.dom[sl[1]]
		local dp, dc = d * sl[2], d * sl[3]
		local a = 1 - math.exp(-dt * (sl[4] or 14))
		gladkie.p = if gladkie.p then gladkie.p:Lerp(dp, a) else dp
		gladkie.c = if gladkie.c then gladkie.c:Lerp(dc, a) else dc
		p += gladkie.p
		c += gladkie.c
	end
	local w = teraz - hit.t
	local dr = Vector3.zero
	if w < 0.9 and hit.sila > 0 then
		local amp = hit.sila * math.exp(-w * 7)
		dr = Vector3.new(math.noise(w * 26, 1.7), math.noise(w * 26, 9.3), math.noise(w * 26, 17.1)) * amp * 2
		fov -= (plan.wjazd or 4) * math.exp(-w * 6)
	end
	local kam = workspace.CurrentCamera
	local cf = CFrame.lookAt(s.cf:PointToWorldSpace(p) + dr, s.cf:PointToWorldSpace(c) + dr * 0.35)
	if u.roll then
		cf *= CFrame.Angles(0, 0, math.rad(u.roll))
	end
	kam.CFrame = cf
	kam.FieldOfView = math.clamp(fov, 5, 110)
end
local stareBez = P.bezNapisow
P.bezNapisow = function(ui: any)
	local ok, blad = pcall(rezyser, ui)
	if not ok then
		kont:SetAttribute("BladRezysera", tostring(blad))
	end
	return stareBez(ui)
end

------------------------------------------------------------------ wolna kamera poza walką
local tor: any = nil
local kon: any = nil -- ostatnia scena (niżej)
local pokaz: any = nil -- pokaz przedmiotu z kuźni (niżej)
local kino: any = nil -- kamera kuźni z gry odsunięta w układzie kamery: { cofnij, gora, bok, pochyl, fov, [to samo z „1” = koniec], czas }
local function kinoKamera()
	local k = kino
	local kam = workspace.CurrentCamera
	local q = gladko((os.clock() - k.t0) / (k.czas or 1.5))
	local function w(n: string): number
		local a = k[n] or 0
		return a + ((k[n .. "1"] or a) - a) * q
	end
	kam.CFrame = kam.CFrame * CFrame.new(w("bok"), w("gora"), w("cofnij")) * CFrame.Angles(math.rad(w("pochyl")), 0, 0)
	if k.fov then
		kam.FieldOfView = w("fov")
	end
end
RunService:BindToRenderStep("ReklamaTor", Enum.RenderPriority.Last.Value + 5, function()
	if kon then
		local k, q = kon.kam, if kon.dl > 0 then kon.s / kon.dl else 0
		local function v(a: any, b: any): Vector3
			return Vector3.new(a[1], a[2], a[3]):Lerp(Vector3.new((b or a)[1], (b or a)[2], (b or a)[3]), q)
		end
		local kam = workspace.CurrentCamera
		kam.CameraType = Enum.CameraType.Scriptable
		kam.CFrame = kon.cf * CFrame.lookAt(v(k.p, k.p1), v(k.c, k.c1))
		kam.FieldOfView = k.fov + ((k.fov1 or k.fov) - k.fov) * q
		return
	end
	if kino then
		kinoKamera()
	end
	if pokaz then
		pokaz()
	end
	if not tor then
		return
	end
	local kam = workspace.CurrentCamera
	local q = math.clamp((os.clock() - tor.t0 - (tor.czekaj or 0)) / (tor.czas or 2), 0, 1)
	if not tor.liniowo then
		q = gladko(q)
	end
	local function v(a: any, b: any): Vector3
		local x = Vector3.new(a[1], a[2], a[3])
		return if b then x:Lerp(Vector3.new(b[1], b[2], b[3]), q) else x
	end
	local p, c = v(tor.p0, tor.p1), v(tor.c0, tor.c1)
	if tor.zaKotem then
		local h = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
		if h then
			p += h.Position
			c += h.Position
		end
	end
	kam.CameraType = Enum.CameraType.Scriptable
	local cf = CFrame.lookAt(p, c)
	if tor.roll then
		cf *= CFrame.Angles(0, 0, math.rad(tor.roll))
	end
	kam.CFrame = cf
	kam.FieldOfView = (tor.fov0 or 55) + ((tor.fov1 or tor.fov0 or 55) - (tor.fov0 or 55)) * q
end)

------------------------------------------------------------------ dziennik zmian atrybutów scen
local function sledzAtr(o: Instance?, nazwa: string, skrot: string)
	if o then
		o:GetAttributeChangedSignal(nazwa):Connect(function()
			zapis(skrot, tostring(o:GetAttribute(nazwa)))
		end)
	end
end
local dobicia = workspace:FindFirstChild("DobiciaUnique")
sledzAtr(dobicia, "Trwa", "dobicie")
if dobicia then
	dobicia:GetAttributeChangedSignal("Trwa"):Connect(function()
		if dobicia:GetAttribute("Trwa") == true then
			dobicieBylo = true
		end
	end)
end
if dobicia then
	dobicia.ChildAdded:Connect(function(p)
		if not opcje.pasy and p:IsA("BasePart") and p.Color == Color3.new(0, 0, 0) and math.abs(p.Size.Z - 0.05) < 0.001 then
			p.LocalTransparencyModifier = 1
		end
	end)
end
sledzAtr(workspace:FindFirstChild("BramyKrain"), "BramaKrainyEtap", "brama")
sledzAtr(workspace:FindFirstChild("BramaKlodka"), "KrolScena", "krol")
sledzAtr(workspace:FindFirstChild("CutscenkaBiomu"), "KlientTrwa", "przelot")
sledzAtr(lp, "Level", "poziom")

------------------------------------------------------------------ czyste jajko: pęknięcie i pupil bez białych zasłon, słupa, latających połówek skorupy i czarnej resztki
local JAJKO_KONFETTI = 3 -- zostaje co trzeci kawałek konfetti (całość zasłania peta)
local nrKonfetti, pekniete = 0, 0
local jajo: Model? = nil
local popisBezEfektow: () -> ()
popisBezEfektow = function() -- popis pupila zostaje (ruch), znikają jego kolce, słup i wielkie liście przed kamerą
	local k = workspace:FindFirstChild("PetyProba")
	local mod = k and k:FindFirstChild("PopisWyklucia", true)
	local ok, P = pcall(function()
		return if mod and mod:IsA("ModuleScript") then require(mod) :: any else nil
	end)
	if not (ok and type(P) == "table" and P.nowy) or P.reklama == popisBezEfektow then
		return
	end
	P.reklama = popisBezEfektow
	P.nowy0 = P.nowy0 or P.nowy
	P.nowy = function(w: any, ...: any)
		if opcje.czysto and type(w) == "table" then
			w.bezEfektow = true
		end
		return P.nowy0(w, ...)
	end
end
local function pilnujJajka()
	local k = workspace:FindFirstChild("JajkoKorowePodglad")
	local m = k and k:FindFirstChild("Jajko korowe")
	if not (m and m:IsA("Model")) or jajo == m then
		return
	end
	jajo = m
	m:GetAttributeChangedSignal("Final"):Connect(function()
		pekniete = os.clock()
		zapis("pekniecie")
		popisBezEfektow()
	end)
end
lp:WaitForChild("PlayerGui").DescendantAdded:Connect(function(d)
	if not opcje.czysto or not d:IsA("Frame") then
		return
	end
	if d.Name == "Blysk" then
		d.Visible = false
	elseif d.Name == "Konfetti" then
		nrKonfetti += 1
		if nrKonfetti % JAJKO_KONFETTI ~= 0 then
			d.Visible = false
		end
	end
end)
RunService:BindToRenderStep("ReklamaJajko", Enum.RenderPriority.Last.Value + 6, function()
	pilnujJajka()
	local m = jajo
	if not m then
		return
	end
	local trwa = opcje.czysto and os.clock() - pekniete < 12
	for _, n in { "ShellTopLeft", "ShellTopRight" } do
		local c = m:FindFirstChild(n)
		if c and c:IsA("BasePart") then
			c.LocalTransparencyModifier = if trwa then 1 else 0
		end
	end
	local dol = m:FindFirstChild("ShellBottom")
	if dol and dol:IsA("BasePart") then
		dol.LocalTransparencyModifier = if trwa and dol.Transparency > 0.004 then 1 else 0
	end
	local fx = trwa and workspace:FindFirstChild("WyklucieFx")
	local sr = fx and fx:FindFirstChild("Srodek")
	for _, d in if sr then sr:GetChildren() else {} do
		if d:IsA("Beam") then
			d.Enabled = false
		end
	end
end)

------------------------------------------------------------------ czysta kuźnia: samo kucie i prawdziwe iskry (bez chmury, promieni i krzyżyków)
local czystaKuznia = false
local function iskryKowala(rodzic: Instance): ParticleEmitter
	local a = Instance.new("Attachment")
	a.Position = Vector3.new(0, 0.15, 0)
	a.Parent = rodzic
	local e = Instance.new("ParticleEmitter")
	e.Name = "IskryReklamy"
	e.Rate = 0
	e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	e.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 252, 226)), ColorSequenceKeypoint.new(0.3, Color3.fromRGB(255, 214, 92)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(255, 104, 26)) })
	e.LightEmission, e.LightInfluence, e.Brightness = 1, 0, 3
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.30), NumberSequenceKeypoint.new(0.6, 0.20), NumberSequenceKeypoint.new(1, 0) })
	e.Squash = NumberSequence.new(1.5)
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.EmissionDirection = Enum.NormalId.Top
	e.SpreadAngle = Vector2.new(72, 72)
	e.Speed = NumberRange.new(6, 17)
	e.Acceleration = Vector3.new(0, -32, 0)
	e.Drag = 1.1
	e.Lifetime = NumberRange.new(0.28, 0.7)
	e.Parent = a
	return e
end
local function kowalBezChmury(klient: Instance)
	local ok, SK = pcall(function()
		return require(klient:WaitForChild("ScenkaKowala", 5) :: any) :: any
	end)
	if not ok or type(SK) ~= "table" or SK.reklama == iskryKowala then
		return
	end
	SK.reklama = iskryKowala -- znak tego wgrania pomocnika: po ponownym wgraniu podmieniamy jeszcze raz, od funkcji z gry
	SK.start0, SK.krok0 = SK.start0 or SK.start, SK.krok0 or SK.krok
	local nic = function() end
	local start, krok = SK.start0, SK.krok0
	SK.start = function(s: any, dane: any)
		local w = start(s, dane)
		local m = s.k
		if w and m and czystaKuznia then
			for _, n in { "kula", "gwiazdka" } do
				m.fx[n] = nic
			end
			for _, n in { "kula", "gwiazdka", "slup", "blok", "krazek", "pierscien" } do
				m.bl[n] = nic
			end
			m.pytajnik:ClearAllChildren()
			m.iskryReklamy = iskryKowala(m.kotwicaFx)
		end
		return w
	end
	SK.krok = function(s: any, t: number, dt: number)
		local m = s.k
		local nast = if m then m.nast else 0
		krok(s, t, dt)
		if m and m.iskryReklamy then
			if m.nast > nast then
				m.iskryReklamy:Emit(34)
				zapis("mlot", m.nast - 1)
			end
			if m.wynikT and not m.iskraWyniku then
				m.iskraWyniku = true
				m.iskryReklamy:Emit(70)
			end
		end
	end
end

------------------------------------------------------------------ scenka kuźni z wybranym wynikiem
local function kuznia(d: any)
	local klient = lp.PlayerScripts:FindFirstChild("Client") or lp.PlayerScripts
	local L = require(klient:WaitForChild("OknaLosowania")) :: any
	local KD = require(RS.Shared.KuzniaDane) :: any
	local okno = Instance.new("ScreenGui")
	okno.Name = "ReklamaBeben"
	okno.IgnoreGuiInset = true
	okno.ResetOnSpawn = false
	okno.DisplayOrder = 200
	local warstwa = Instance.new("Frame")
	warstwa.BackgroundTransparency = 1
	warstwa.Size = UDim2.fromScale(1, 1)
	warstwa.Parent = okno
	okno.Parent = lp.PlayerGui
	local syg = RS:FindFirstChild("ScenkaLosowania")
	if syg then
		syg:SetAttribute("BebenStrona", d.strona or "dol")
		syg:SetAttribute("BebenWysokosc", d.wysokosc or 0.17)
	end
	local ikony = nil
	pcall(function()
		ikony = (require(RS.Shared.CandyKit) :: any).Kuznia.Rzadkosc
	end)
	local kolory, pula, szanse = {}, {}, {}
	for i, rz in ipairs(KD.RzadkosciKuzni) do
		if i > 1 then
			table.insert(kolory, rz.kolor)
		end
		table.insert(pula, { id = rz.id, tekst = rz.nazwa, kolor = rz.kolor, ikona = ikony and ikony[string.lower(rz.id)] or nil })
		szanse[rz.id] = ({ 0.5, 0.25, 0.12, 0.08, 0.05 })[i] or 0.05
	end
	local wynikId = d.rzadkosc or "Unique"
	zapis("kuznia_start")
	local bezBebna = d.bezBebna == true
	if bezBebna then
		okno.Enabled = false
	end
	if d.pokaz then
		opcje.chmurka = false
		czystaKuznia = true
		kowalBezChmury(klient)
	end
	kino = d.kam
	if kino then
		kino.t0 = os.clock()
	end
	L.scenka("start", "kuznia", { czas = L.CZAS_BEBNA, rodzaj = d.rodzaj or "Weapon", przedmiot = d.przedmiot, slot = d.slot, gui = okno, kolory = kolory })
	if czystaKuznia then
		task.defer(function() -- bez szarych obłoków dymu nad kowadłem
			local f = workspace:FindFirstChild("KinoLosowania")
			local kotw = f and f:FindFirstChild("Kotwica")
			for _, x in if kotw then kotw:GetDescendants() else {} do
				if x:IsA("ParticleEmitter") then
					x.Enabled = false
				end
			end
		end)
	end
	local pola, wynik = L.polaBebna(pula, szanse, wynikId, 26)
	L.beben(warstwa, nil, pola, wynik, function()
		local rz = KD.RzadkoscPoId[wynikId]
		local stopien = KD.StopienRzadkosci[rz.id]
		zapis("kuznia_wynik")
		if d.kamWynik then
			kino = d.kamWynik
			kino.t0 = os.clock()
		end
		if d.dof then
			opcje.dof = d.dof
			glebia()
		end
		L.scenka("wynik", "kuznia", { przedmiot = d.przedmiot, slot = d.slot, ikona = d.ikona, kolor = rz.kolor, mocna = stopien >= 3 })
		if d.pokaz then -- czyste odsłonięcie: sam model przodem do kamery, bez rozbłysku z grafiki i bez napisu okna
			task.spawn(function()
				local w, od = d.pokaz, os.clock()
				local f, kotw, m
				repeat
					f = workspace:FindFirstChild("KinoLosowania")
					kotw = f and f:FindFirstChild("Kotwica")
					m = f and f:FindFirstChild("Przedmiot_" .. tostring(d.przedmiot))
					if not m then
						task.wait()
					end
				until m or os.clock() - od > 1.5
				if not (f and kotw and m and m:IsA("Model")) then
					zapis("brak_modelu")
					return
				end
				for _, x in f:GetDescendants() do
					if x:IsA("BillboardGui") or x:IsA("Highlight") then
						x.Enabled = false
					elseif x:IsA("ParticleEmitter") and w.bezDymu then
						x.Enabled = false
						x:Clear()
					end
				end
				for _, x in kotw:GetDescendants() do -- poświata w kolorze przedmiotu, nie rzadkości
					if x:IsA("PointLight") and w.swiatlo then
						x.Color = Color3.fromRGB(w.swiatlo[1], w.swiatlo[2], w.swiatlo[3])
						x.Brightness, x.Range = w.jasnosc or 2, w.zasieg or 14
					end
				end
				local blyszczy = Instance.new("Part")
				blyszczy.Name = "IskierkiPokazu"
				blyszczy.Anchored, blyszczy.CanCollide, blyszczy.CanQuery, blyszczy.CanTouch, blyszczy.Transparency = true, false, false, false, 1
				blyszczy.Size = Vector3.one * (w.skala or 3) * 1.35
				blyszczy.Position = (kotw :: BasePart).Position + Vector3.new(0, (w.y or 1.4), 0)
				local e = Instance.new("ParticleEmitter")
				e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
				e.Color = ColorSequence.new(Color3.new(1, 1, 1), if w.swiatlo then Color3.fromRGB(w.swiatlo[1], w.swiatlo[2], w.swiatlo[3]) else Color3.fromRGB(255, 230, 150))
				e.LightEmission, e.LightInfluence, e.Brightness = 1, 0, 2
				e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.4, 0.34), NumberSequenceKeypoint.new(1, 0) })
				e.Rate, e.Lifetime, e.Speed = w.iskierki or 16, NumberRange.new(0.5, 0.95), NumberRange.new(0.1, 0.5)
				e.Shape, e.ShapeStyle = Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShapeStyle.Volume
				e.Parent = blyszczy
				blyszczy.Parent = f
				local obrot = CFrame.identity
				if w.obrot then
					obrot = CFrame.Angles(math.rad(w.obrot[1]), math.rad(w.obrot[2]), math.rad(w.obrot[3]))
				end
				local _, r0 = m:GetBoundingBox()
				local pelna = m:GetScale() * (w.skala or 3) / math.max(r0.X, r0.Y, r0.Z)
				local baza = (kotw :: BasePart).Position + Vector3.new(0, (w.y or 1.4), 0)
				local lampa: BasePart? = nil -- wąskie światło z przodu tylko na przedmiot (jego kolor nie ginie w pomarańczowej kuźni)
				if w.lampa then
					local l = Instance.new("Part")
					l.Name = "LampaPokazu"
					l.Anchored, l.CanCollide, l.CanQuery, l.CanTouch, l.Transparency = true, false, false, false, 1
					l.Size = Vector3.one * 0.2
					local s = Instance.new("SpotLight")
					s.Face, s.Shadows = Enum.NormalId.Front, false
					s.Angle, s.Range, s.Brightness = w.lampa.kat or 50, w.lampa.zasieg or 8, w.lampa.jasnosc or 3
					s.Color = Color3.fromRGB(w.lampa.kolor[1], w.lampa.kolor[2], w.lampa.kolor[3])
					s.Parent = l
					l.Parent = f
					lampa = l
				end
				local t0 = os.clock()
				zapis("pokaz")
				pokaz = function()
					if not m.Parent then
						pokaz = nil
						return
					end
					local t = os.clock() - t0
					local u = math.clamp(t / 0.34, 0, 1)
					local e = 1 + 2.7 * (u - 1) ^ 3 + 1.7 * (u - 1) ^ 2
					m:ScaleTo(math.max(0.02, pelna * (0.15 + 0.85 * e)))
					local kp = workspace.CurrentCamera.CFrame.Position
					local poz = baza + Vector3.new(0, -0.9 * (1 - u) ^ 2 + 0.07 * math.sin(t * 2.4), 0)
					local kol = math.rad((w.kolysanie or 24) * math.sin(t * (w.tempo or 1.9) + (w.faza or -0.9)) + 220 * (1 - u) ^ 2)
					m:PivotTo(CFrame.lookAt(poz, Vector3.new(kp.X, poz.Y, kp.Z)) * CFrame.Angles(0, kol, 0) * obrot)
					if lampa then
						local kam = workspace.CurrentCamera.CFrame
						lampa.CFrame = CFrame.lookAt(poz + (kam.Position - poz).Unit * (w.lampa.odl or 4) - kam.RightVector * 1.8 + Vector3.new(0, 1.8, 0), poz)
					end
				end
			end)
		else
			L.rzadkieTrafienie(warstwa, rz.kolor, rz.nazwa .. "!", stopien, true)
		end
		task.delay(d.poWyniku or 5, function()
			pokaz, kino = nil, nil
			opcje.dof = nil
			glebia()
			opcje.chmurka, czystaKuznia = true, false
			L.scenka("koniec", "kuznia")
			okno:Destroy()
			zapis("kuznia_koniec")
		end)
	end, { scenka = true })
end

------------------------------------------------------------------ ostatnia scena: Crycket tańczy, a głowa Strażnika mówi (klipy z taniec.py)
local function koniecStop()
	if not kon then
		return
	end
	local k = kon
	kon = nil
	k.pol:Disconnect()
	for _, a in k.aktorzy do
		a:zniszcz()
	end
	k.folder:Destroy()
	for m, r in k.schowane do
		m.Parent = r
	end
end
local function dodajKlip(aktor: any, kan: any, fps: number, dl: number)
	local K = aktor.klipy
	local kosci, klatki = {}, table.create(dl + 1)
	for nazwa in kan do
		table.insert(kosci, K.nazwyKosci[nazwa])
	end
	for f = 0, dl do
		local w = {}
		for nazwa, t in kan do
			local v = if type(t[1]) == "table" then t[f + 1] else t
			w[K.nazwyKosci[nazwa]] = CFrame.new(v[1], v[2], v[3]) * CFrame.fromOrientation(v[4], v[5], v[6])
		end
		klatki[f + 1] = w
	end
	K.klipy.reklama = { nazwa = "reklama", fps = fps, petla = false, dl = dl, dlugosc = dl / fps, kosci = kosci, klatki = klatki }
end
local function koniecStart(d: any): string
	koniecStop()
	if not scena then
		return "brak sceny walki"
	end
	local zrodlo = kont:FindFirstChild("DaneTanca")
	if not zrodlo then
		return "brak danych tańca"
	end
	local dane = Http:JSONDecode((zrodlo :: StringValue).Value)
	local f = Instance.new("Folder")
	f.Name = "ReklamaKoniec"
	f.Parent = workspace
	local us = d.scena or dane.scena
	local function cf(u: any): CFrame -- { x, z, kąt od kamery }
		return scena.cf * CFrame.new(u[1], u[4] or 0, u[2]) * CFrame.Angles(0, math.pi + math.rad(u[3]), 0)
	end
	local kot = A.nowy(scena.gracz.klucz, cf(us.kot), { rodzic = f, reczny = true, bezSpoczynku = true, stroj = d.stroj })
	kot.model:SetAttribute("WlascicielId", lp.UserId) -- po tym atrybucie KotRasySwiatClient zakłada zbroję, a efekty broni są pełne
	local gruz = A.nowy(scena.wrog.klucz, cf(us.gruz), { rodzic = f, reczny = true, bezSpoczynku = true })
	dodajKlip(kot, dane.aktorzy.kot_wojownik, dane.fps, dane.dl)
	dodajKlip(gruz, dane.aktorzy.straznik_lasu, dane.fps, dane.dl)
	if d.klinga then -- obrót miecza wokół własnej osi (płazem do kamery)
		kot.klipy:ustawNakladke("StaffPivot", CFrame.Angles(0, math.rad(d.klinga), 0))
	end
	local schowane = {}
	for _, m in { scena.gracz.model, scena.wrog.model } do
		schowane[m] = m.Parent
		m.Parent = nil
	end
	local k: any = { aktorzy = { kot, gruz }, folder = f, schowane = schowane, cf = scena.cf, kam = us.kam, dl = dane.dl / dane.fps, s = d.s or 0, v = 0, t0 = os.clock(), s0 = d.s or 0 }
	k.pol = RunService.PreSimulation:Connect(function()
		k.s = math.clamp(k.s0 + (os.clock() - k.t0) * k.v, 0, k.dl)
		for _, a in k.aktorzy do
			a.klipy:poza("reklama", k.s)
		end
	end)
	kon = k
	return "ok"
end

------------------------------------------------------------------ nazwa konta znika z tablic i tabliczek (nagranie idzie do sieci)
local function bezImienia(): string
	local n = 0
	local t = workspace:FindFirstChild("MiasteczkoBazarGra")
	t = t and t:FindFirstChild("Tablica")
	for _, d in if t then t:GetDescendants() else {} do
		if d:IsA("SurfaceGui") and d.Enabled then
			d.Enabled = false
			n += 1
		end
	end
	local imiona = { string.lower(lp.Name), string.lower(lp.DisplayName) }
	for _, gdzie in { workspace :: Instance, lp:FindFirstChildOfClass("PlayerGui") :: any } do
		for _, d in gdzie:GetDescendants() do
			if (d:IsA("TextLabel") or d:IsA("TextButton")) and d.Visible and d.Text ~= "" then
				local s = string.lower(d.Text)
				for _, i in imiona do
					if #i > 2 and string.find(s, i, 1, true) then
						d.Visible = false
						n += 1
						break
					end
				end
			end
		end
	end
	return tostring(n)
end

------------------------------------------------------------------ polecenia
polecenie.OnInvoke = function(co: string, dane: string?)
	local d = if type(dane) == "string" and dane ~= "" then Http:JSONDecode(dane) else nil
	if co == "plan" then
		plan = d
		uj = nil
		return "ok"
	elseif co == "tor" then
		tor = d
		if tor then
			tor.t0 = os.clock()
		else
			local kam = workspace.CurrentCamera
			kam.CameraType = Enum.CameraType.Custom
			kam.FieldOfView = 70
		end
		return "ok"
	elseif co == "bezImienia" then
		return bezImienia()
	elseif co == "opcje" then
		for k, v in d or {} do
			opcje[k] = if v == "brak" then nil else v
		end
		mojFov = -1
		glebia()
		return Http:JSONEncode(opcje)
	elseif co == "porzadki" then
		return porzadki()
	elseif co == "koniec" then
		if d and d.co == "dane" then -- dane klipów w kawałkach (polecenie ma ograniczoną długość)
			local v = kont:FindFirstChild("DaneTanca") or Instance.new("StringValue")
			v.Name = "DaneTanca";
			(v :: StringValue).Value = (if d.nr == 0 then "" else (v :: StringValue).Value) .. d.tekst
			v.Parent = kont
			return tostring(#(v :: StringValue).Value)
		elseif d and d.co == "przygotuj" then
			return koniecStart(d)
		elseif d and d.co == "graj" and kon then
			kon.s0, kon.t0, kon.v = d.s or 0, os.clock(), d.v or 1
			zapis("taniec", { v = kon.v, s = kon.s0 })
			return "ok"
		elseif d and d.co == "stoj" and kon then
			kon.s0, kon.t0, kon.v = d.s or 0, os.clock(), 0
			return "ok"
		end
		koniecStop()
		return "schowane"
	elseif co == "zapis" then
		zapis(d and d.n or "znak", d and d.d)
		return tostring(ms())
	elseif co == "dziennik" then
		local w = Http:JSONEncode(dziennik)
		if d and d.wyczysc then
			dziennik = {}
		end
		return w
	elseif co == "kuznia" then
		task.spawn(function()
			local ok, blad = pcall(kuznia, d)
			if not ok then
				kont:SetAttribute("BladKuzni", tostring(blad))
				zapis("blad_kuzni", tostring(blad))
			end
		end)
		return "ok"
	elseif co == "scena" then
		if not scena then
			return "brak"
		end
		return Http:JSONEncode({ S = scena.S, hG = scena.hG, hW = scena.hW, wrog = scena.wrog.klucz, gracz = scena.gracz.klucz })
	elseif co == "stan" then
		return Http:JSONEncode({ ms = ms(), blad = kont:GetAttribute("BladRezysera"), pion = pion ~= nil, ujecie = uj and uj.k })
	end
	return "nieznane"
end
pcall(function()
	StarterGui:SetCore("TopbarEnabled", false)
end)
kont:SetAttribute("Gotowy", true)
