--!strict
--[[
	Okna w stylu Candy Sky (D-249) są zbudowane w pikselach projektu: ekran 1920 × 1080, panel okna 1740 × 1000
	(tools/candy_ui.py). Do prawdziwego ekranu zmniejsza je jeden UIScale na panelu — razem z oknem chudną wtedy
	obrysy (UIStroke), rogi i ramki 9-polowe, więc ramki są tak cienkie jak na makietach także na telefonie (D-257).

	Użycie w skrypcie okna:  CandyOkno.dopasuj(gui:WaitForChild("Panel"))

	Karol 17.12.2026 (zadanie: napisy w oknach na telefonie co najmniej ok. 11 px — pytanie 246, wariant a): okno, które
	woła CandyOkno.dopasuj(panel, true), na małym ekranie (CandyOkno.telefon(): skala < PROG_TELEFONU) wypełnia ekran
	WŁASNYM rozmiarem panelu zamiast ekranu projektu 1920 × 1080 — np. ekwipunek (panel 1620 × 872) na Galaxy A06 ma
	skalę 0,37 zamiast 0,31, więc wszystko w nim (także napisy) rośnie o ok. 1/6. Bez drugiego argumentu bez zmian.
]]
local CandyOkno = {}

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")

CandyOkno.EKRAN = Vector2.new(1920, 1080)

-- ile razy ekran gracza jest mniejszy (albo większy) od ekranu projektu
function CandyOkno.skala(): number
	local kamera = workspace.CurrentCamera
	local v = if kamera then kamera.ViewportSize else CandyOkno.EKRAN
	if v.X < 2 or v.Y < 2 then
		return 1
	end
	return math.min(v.X / CandyOkno.EKRAN.X, v.Y / CandyOkno.EKRAN.Y)
end

CandyOkno.PROG_TELEFONU = 0.45 -- skala okna: iPhone 14 0,36, Galaxy A06 0,31, iPad 0,53 i więcej
CandyOkno.ZAPAS_TELEFONU = Vector2.new(0.97, 0.95) -- część ekranu na panel przy ciasnym dopasowaniu

-- mały ekran (telefon w poziomie): okna mają tam układ z większymi napisami
function CandyOkno.telefon(): boolean
	return CandyOkno.skala() < CandyOkno.PROG_TELEFONU
end

-- skala panelu: ekran projektu; na telefonie przy ciasno = true — własny rozmiar panelu (w pikselach projektu)
function CandyOkno.skalaPanelu(panel: Instance, ciasno: boolean?): number
	local s = CandyOkno.skala()
	if ciasno and s < CandyOkno.PROG_TELEFONU and panel:IsA("GuiObject") then
		local w, h = panel.Size.X.Offset, panel.Size.Y.Offset
		local kamera = workspace.CurrentCamera
		local v = if kamera then kamera.ViewportSize else CandyOkno.EKRAN
		if w > 0 and h > 0 and v.X > 2 and v.Y > 2 then
			s = math.max(s, math.min(v.X * CandyOkno.ZAPAS_TELEFONU.X / w, v.Y * CandyOkno.ZAPAS_TELEFONU.Y / h))
		end
	end
	return s
end

-- Karol 19.12 (zadanie: uwagi z gry na telefonie, „przyciski z lewego górnego rogu nachodzą na chat robloxowy
-- i mikrofon”): ramki odniesienia — cały ekran i bezpieczny obszar urządzenia w pikselach ekranu. Kamera tego nie daje:
-- w symulatorze telefonu ViewportSize to sam bezpieczny obszar (A06: 705 × 338 zamiast 799 × 359).
local ramkiOdniesienia: { [string]: Frame } = {}
local function ramka(nazwa: string, insets: Enum.ScreenInsets): Frame?
	local f = ramkiOdniesienia[nazwa]
	if f and f.Parent and f.Parent.Parent then
		return f
	end
	local gracz = Players.LocalPlayer
	local pg = gracz and gracz:FindFirstChildOfClass("PlayerGui")
	if not pg then
		return nil
	end
	local g = Instance.new("ScreenGui")
	g.Name = "_CandyOkno" .. nazwa
	g.ResetOnSpawn = false
	g.IgnoreGuiInset = true
	pcall(function()
		(g :: any).ScreenInsets = insets
	end)
	g.DisplayOrder = -1000
	local nowa = Instance.new("Frame")
	nowa.Size = UDim2.fromScale(1, 1)
	nowa.BackgroundTransparency = 1
	nowa.Active = false
	nowa.Parent = g
	g.Parent = pg
	ramkiOdniesienia[nazwa] = nowa
	return nowa
end

-- prawa krawędź całego ekranu i bezpiecznego obszaru (piksele ekranu)
function CandyOkno.prawaKrawedz(): (number?, number?)
	local e, b = ramka("Ekran", Enum.ScreenInsets.None), ramka("Bezp", Enum.ScreenInsets.DeviceSafeInsets)
	if not e or not b or e.AbsoluteSize.X < 2 then
		return nil, nil
	end
	return e.AbsolutePosition.X + e.AbsoluteSize.X, b.AbsolutePosition.X + b.AbsoluteSize.X
end

-- o ile przesunąć panel w prawo, żeby jego lewy górny róg nie wchodził pod przyciski Robloxa (logo, menu, czat,
-- mikrofon) — tylko na telefonie i tylko tyle, ile mieści się do prawej krawędzi bezpiecznego obszaru
local function przesuniecieOdPaska(panel: GuiObject, obecne: number): number
	if not CandyOkno.telefon() then
		return 0
	end
	local ok, r = pcall(function()
		return (GuiService :: any).TopbarInset
	end)
	if not ok or typeof(r) ~= "Rect" or r.Min.X <= 0 or r.Max.Y <= 0 then
		return 0
	end
	local _, prawaBezp = CandyOkno.prawaKrawedz()
	local a, s = panel.AbsolutePosition, panel.AbsoluteSize
	if not prawaBezp or s.X < 10 then
		return obecne
	end
	local gui = panel:FindFirstAncestorWhichIsA("ScreenGui")
	local gora = a.Y + (if gui and not gui.IgnoreGuiInset then GuiService:GetGuiInset().Y else 0)
	if gora >= r.Max.Y then
		return 0
	end
	local lewo = a.X - obecne
	-- prawy zasięg z dziećmi wystającymi poza panel (krzyżyk zamykania), bez dużych teł i zasłon
	local prawa = a.X + s.X
	for _, d in panel:GetChildren() do
		if d:IsA("GuiObject") and d.Visible and d.AbsoluteSize.X < s.X * 1.2 then
			prawa = math.max(prawa, d.AbsolutePosition.X + d.AbsoluteSize.X)
		end
	end
	local potrzeba = r.Min.X + 6 - lewo
	local miejsce = prawaBezp - (prawa - obecne)
	return math.floor(math.max(0, math.min(potrzeba, miejsce)))
end

-- pilnuje UIScale panelu przy każdej zmianie wielkości ekranu (obrót telefonu, zmiana okna)
function CandyOkno.dopasuj(panel: Instance, ciasno: boolean?)
	local s = panel:FindFirstChild("UIScale")
	if not (s and s:IsA("UIScale")) then
		return
	end
	local uiScale: UIScale = s
	local polaczenie: RBXScriptConnection? = nil
	-- Karol 19.12: przesunięcie w prawo od przycisków Robloxa (opis przy przesuniecieOdPaska)
	local baza: UDim2? = if panel:IsA("GuiObject") then panel.Position else nil
	local function omin()
		if not baza or not panel:IsA("GuiObject") then
			return
		end
		local obecne = panel.Position.X.Offset - baza.X.Offset
		local dx = przesuniecieOdPaska(panel, obecne)
		if dx ~= obecne then
			panel.Position = baza + UDim2.fromOffset(dx, 0)
		end
	end
	if panel:IsA("GuiObject") then
		panel:GetPropertyChangedSignal("AbsoluteSize"):Connect(omin)
		pcall(function()
			GuiService:GetPropertyChangedSignal("TopbarInset" :: any):Connect(omin)
		end)
	end
	local function ustaw()
		uiScale.Scale = CandyOkno.skalaPanelu(panel, ciasno)
		task.defer(omin)
	end
	local function podepnij()
		if polaczenie then
			polaczenie:Disconnect()
			polaczenie = nil
		end
		local kamera = workspace.CurrentCamera
		if kamera then
			polaczenie = kamera:GetPropertyChangedSignal("ViewportSize"):Connect(ustaw)
		end
		ustaw()
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(podepnij)
	podepnij()
end

return CandyOkno
