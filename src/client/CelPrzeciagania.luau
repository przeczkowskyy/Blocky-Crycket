--!strict
--[[
	CelPrzeciagania — podświetla miejsca, w które można odłożyć trzymany przedmiot (Paweł 22.12.2026: „Podczas
	holdowania itemu powinno się podświetlać miejsce gdzie mogę umieścić ten item”). Używają go okno ekwipunku
	(przedmioty i umiejętności) i okno petów.

	Złota pulsująca ramka leży NAD slotem jako osobna, pusta ramka w korzeniu ScreenGui — slotów i ich obrysów nie
	zmienia. Gdy przedmiot jest nad pasującym miejscem, ta jedna ramka robi się zielona. Położenie liczone co klatkę
	(przewijanie plecaka), a zamknięcie okna chowa wszystko samo.

		Cel to GuiObject albo lista GuiObjectów (jedna ramka wokół całej grupy, np. slotów plecaka).
		C.przytrzymanie(gui, () -> { Cel })        -- wciśnięcie: podświetl, jeśli palec / przycisk trzyma dłużej niż PRZYTRZYMANIE_S
		C.pokaz(gui, { Cel }, coKlatke?)           -- od razu (początek przeciągania); coKlatke: np. chowanie karty przedmiotu
		C.nad(pos: Vector2)                        -- pozycja wskaźnika (jak InputObject.Position)
		C.schowaj()                                -- puszczenie
]]
local GuiService = game:GetService("GuiService")
local RunService = game:GetService("RunService")

local C = {}

local PRZYTRZYMANIE_S = 0.15 -- krótsze wciśnięcie to zwykłe kliknięcie albo dwuklik: bez migania ramek
local ZLOTY = Color3.fromRGB(255, 214, 64)
local ZIELONY = Color3.fromRGB(92, 224, 96)
local ZINDEX = 45 -- nad oknem, pod duchem przedmiotu (50)

export type Cel = GuiObject | { GuiObject }
type Ramka = { cel: Cel, f: Frame, obrys: UIStroke, zapas: number }
local ramki: { Ramka } = {}
local okno: ScreenGui? = nil
local wskaznik: Vector2? = nil
local naKlatke: (() -> ())? = nil
local petla: RBXScriptConnection? = nil
local numer = 0

function C.schowaj()
	numer += 1
	if petla then
		petla:Disconnect()
		petla = nil
	end
	for _, r in ramki do
		r.f:Destroy()
	end
	table.clear(ramki)
	okno, wskaznik, naKlatke = nil, nil, nil
end

local function widoczny(g: GuiObject, korzen: Instance): boolean
	local o: Instance? = g
	while o and o ~= korzen do
		if o:IsA("GuiObject") and not o.Visible then
			return false
		end
		o = o.Parent
	end
	return o == korzen
end

-- lewy górny róg i rozmiar celu; grupa: prostokąt wokół widocznych elementów (nil = nic nie widać)
local function prostokat(cel: Cel, korzen: Instance): (Vector2?, Vector2)
	if typeof(cel) == "Instance" then
		return if widoczny(cel :: GuiObject, korzen) then (cel :: GuiObject).AbsolutePosition else nil, (cel :: GuiObject).AbsoluteSize
	end
	local a: Vector2?, b = nil, Vector2.zero
	for _, g in cel :: { GuiObject } do
		if widoczny(g, korzen) then
			local p, k = g.AbsolutePosition, g.AbsolutePosition + g.AbsoluteSize
			a = if a then a:Min(p) else p
			b = if b == Vector2.zero then k else b:Max(k)
		end
	end
	return a, if a then b - a else Vector2.zero
end

local function krok()
	local g = okno
	if not g or not g.Enabled then
		C.schowaj()
		return
	end
	if naKlatke then
		naKlatke()
	end
	-- AbsolutePosition liczy się pod paskiem Robloxa, a okna ignorują jego wysokość (jak przy duchu przedmiotu)
	local wciecie = if g.IgnoreGuiInset then GuiService:GetGuiInset() else Vector2.zero
	local puls = 0.5 + 0.5 * math.sin(os.clock() * 7)
	for _, r in ramki do
		local rog, z = prostokat(r.cel, g)
		local p = rog or Vector2.zero
		local m = r.zapas -- ramka wystaje poza slot, bo unoszony przedmiot (×1,12) zakrywałby ją na telefonie
		r.f.Position = UDim2.fromOffset(p.X + wciecie.X - m, p.Y + wciecie.Y - m)
		r.f.Size = UDim2.fromOffset(z.X + 2 * m, z.Y + 2 * m)
		r.f.Visible = rog ~= nil
		local w = wskaznik
		local pod = w ~= nil and w.X >= p.X and w.X <= p.X + z.X and w.Y >= p.Y and w.Y <= p.Y + z.Y
		local kol = if pod then ZIELONY else ZLOTY
		r.obrys.Color, r.f.BackgroundColor3 = kol, kol
		r.obrys.Transparency = if pod then 0 else 0.25 * (1 - puls)
		r.f.BackgroundTransparency = if pod then 0.5 else 0.8 - 0.2 * puls
	end
end

function C.pokaz(gui: ScreenGui, cele: { Cel }, coKlatke: (() -> ())?)
	local w = wskaznik
	C.schowaj()
	if #cele == 0 and not coKlatke then
		return
	end
	okno, wskaznik, naKlatke = gui, w, coKlatke
	for _, cel in cele do
		local _, z = prostokat(cel, gui)
		local bok = math.min(z.X, z.Y)
		local f = Instance.new("Frame")
		f.Name = "CelPrzeciagania"
		f.BorderSizePixel = 0
		f.Active = false
		f.ZIndex = ZINDEX
		local rog = Instance.new("UICorner")
		rog.CornerRadius = UDim.new(0, math.clamp(math.round(bok * 0.18), 6, 22))
		rog.Parent = f
		local o = Instance.new("UIStroke")
		o.Thickness = math.clamp(bok * 0.07, 4, 7)
		o.LineJoinMode = Enum.LineJoinMode.Round
		o.Parent = f
		table.insert(ramki, { cel = cel, f = f, obrys = o, zapas = math.clamp(math.round(bok * 0.06), 3, 5) })
	end
	krok()
	for _, r in ramki do
		r.f.Parent = gui
	end
	petla = RunService.RenderStepped:Connect(krok)
end

function C.przytrzymanie(gui: ScreenGui, cele: () -> { Cel })
	C.schowaj()
	local moj = numer
	task.delay(PRZYTRZYMANIE_S, function()
		if numer == moj and gui.Enabled then
			C.pokaz(gui, cele())
		end
	end)
end

function C.nad(pos: Vector2)
	wskaznik = pos
end

return C
