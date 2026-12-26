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
local opcje = { pasy = false, napisyPrzelotu = false, fovSkala = nil :: number?, fov = nil :: number?, czysto = false, fovDobicia = nil :: number? }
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

local plan: any = nil
local scena: any = nil
local uj: any = nil
local hit = { t = -100, sila = 0, nr = -1 }
local licznik = {}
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
	local lista = plan[k] or plan[if k == "wynik" then "koniec" else "gracz"] or plan.start
	if not lista then
		return
	end
	local znak = k .. (if k == "gracz" or k == "wrog" then tostring(st.biezace) else "")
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
RunService:BindToRenderStep("ReklamaTor", Enum.RenderPriority.Last.Value + 5, function()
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
	L.scenka("start", "kuznia", { czas = L.CZAS_BEBNA, rodzaj = d.rodzaj or "Weapon", przedmiot = d.przedmiot, slot = d.slot, gui = okno, kolory = kolory })
	local pola, wynik = L.polaBebna(pula, szanse, wynikId, 26)
	L.beben(warstwa, nil, pola, wynik, function()
		local rz = KD.RzadkoscPoId[wynikId]
		local stopien = KD.StopienRzadkosci[rz.id]
		zapis("kuznia_wynik")
		L.scenka("wynik", "kuznia", { przedmiot = d.przedmiot, slot = d.slot, ikona = d.ikona, kolor = rz.kolor, mocna = stopien >= 3 })
		L.rzadkieTrafienie(warstwa, rz.kolor, rz.nazwa .. "!", stopien, true)
		task.delay(d.poWyniku or 5, function()
			L.scenka("koniec", "kuznia")
			okno:Destroy()
			zapis("kuznia_koniec")
		end)
	end, { scenka = true })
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
			(opcje :: any)[k] = if v == "brak" then nil else v
		end
		mojFov = -1
		return Http:JSONEncode(opcje)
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
