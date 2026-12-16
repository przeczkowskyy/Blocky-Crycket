--!strict
--[[
	GwiazdkiPetow — gwiazdki łączenia i przycisk MERGE w oknie petów (D-286, Karol 16.12.2026, pytanie 207 a).

	Osobny moduł agenta Karola, żeby nie przebudowywać okna Pawła: src/client/OknoPetowClient.client.luau woła tylko
	trzy funkcje. Dane przychodzą z src/server/OknoPetow.server.luau — wiersz peta ma gwiazdki (0..3) i
	polacz = { moze, potrzeba, maks }; o wszystkim decyduje serwer petów (Workspace/PetyProba), klient prosi tylko id.

	  M.prosba(polacz, powiedz)  — raz przy starcie: polacz(pet) woła serwer, powiedz(tekst) pisze komunikat okna
	  M.kafel(kafel, n)          — rząd n gwiazdek nad kafelkiem peta (obraz Kit.Kuznia.Gwiazdka); 0 chowa
	  M.karta(owned, p, guzik, pen) — D-292: duży guzik pod kartą (dawny EQUIP) to MERGE z ceną w Rybkach (zielony:
	                               można; szary „MERGE 2/3”: brakuje kopii albo Rybek; ukryty przy maksimum gwiazdek);
	                               wiersz IN PET PEN pokazuje Rybki/s teraz i po połączeniu
	  M.kliknij()                — klik w ten guzik; dwa kliknięcia — pierwsze pyta „SURE?” (cena i zysk zagrody)
	  M.gotowy(kafel, tak)       — D-292: zielony „!” na kafelku peta, którego można teraz połączyć

	Łączenie: trzy kopie tego samego peta → +1 gwiazdka gatunku (zabiera dwie kopie), najwyżej trzy. Gwiazdki mnożą
	Rybki z zagrody (od D-292: ×2, ×3, ×4.5); premie do statystyk się nie zmieniają. Od D-292 (Karol 16.12 wieczór)
	łączenie kosztuje Rybki (cena w danych petów, pobiera serwer).
]]
local RS = game:GetService("ReplicatedStorage")

local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local Liczby = require(RS:WaitForChild("Shared"):WaitForChild("Liczby")) :: any

local M = {}

-- gwiazdka z kuźni (złota, 128×124); bez niej ikona gwiazdy z HUD — moduł nie może wywrócić okna Pawła
local function obrazGwiazdki(): string
	local k = Kit.Kuznia
	local g = if type(k) == "table" then k.Gwiazdka else nil
	if type(g) == "table" and type(g[1]) == "string" then
		return g[1]
	end
	local i = Kit.Ikona
	return if type(i) == "table" and type(i.Gwiazda) == "string" then i.Gwiazda else ""
end
local GWIAZDKA = obrazGwiazdki()
local POTWIERDZENIE_S = 3
local ZIELONY = Color3.fromHex("3FBF4A")
local SZARY = Color3.fromHex("A9B6C4")
local OBRYS = Color3.fromHex("100E14")
local LITERY = Font.new("rbxasset://fonts/families/LuckiestGuy.json")

local polaczFn: ((string) -> ())? = nil
local powiedzFn: ((string) -> ())? = nil
local biezacy: any = nil -- pet pokazany teraz na karcie (wiersz z serwera)
local potwierdzenie = { pet = "", do_ = 0 }

function M.prosba(polacz: (string) -> (), powiedz: (string) -> ())
	polaczFn = polacz
	powiedzFn = powiedz
end

------------------------------------------------------------------ gwiazdki nad kafelkiem
function M.kafel(kafel: Instance, n: any)
	local ile = if type(n) == "number" then math.clamp(math.floor(n), 0, 5) else 0
	local rzad = kafel:FindFirstChild("Gwiazdki") :: Frame?
	if ile == 0 then
		if rzad then
			rzad.Visible = false
		end
		return
	end
	if not rzad then
		local f = Instance.new("Frame")
		f.Name = "Gwiazdki"
		f.BackgroundTransparency = 1
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.Position = UDim2.fromScale(0.5, 0.04)
		f.Size = UDim2.fromScale(0.95, 0.26)
		f.ZIndex = 9
		local l = Instance.new("UIListLayout")
		l.FillDirection = Enum.FillDirection.Horizontal
		l.HorizontalAlignment = Enum.HorizontalAlignment.Center
		l.VerticalAlignment = Enum.VerticalAlignment.Center
		l.SortOrder = Enum.SortOrder.Name
		l.Padding = UDim.new(-0.03, 0)
		l.Parent = f
		f.Parent = kafel
		rzad = f
	end
	local r = rzad :: Frame
	r.Visible = true
	for i = 1, 5 do
		local nazwa = "G" .. i
		local g = r:FindFirstChild(nazwa) :: ImageLabel?
		if i <= ile and not g then
			local im = Instance.new("ImageLabel")
			im.Name = nazwa
			im.BackgroundTransparency = 1
			im.Image = GWIAZDKA
			im.ScaleType = Enum.ScaleType.Fit
			im.SizeConstraint = Enum.SizeConstraint.RelativeYY
			im.Size = UDim2.fromScale(1, 1)
			im.ZIndex = 9
			im.Parent = r
			g = im
		end
		if g then
			g.Visible = i <= ile
		end
	end
end

------------------------------------------------------------------ „!” na kafelku peta, którego można teraz połączyć
-- D-292 (Karol 16.12 wieczór: wykrzyknik, „kiedy można to zrobić”): mały zielony znaczek w lewym górnym rogu kafelka
function M.gotowy(kafel: Instance, tak: boolean)
	local z = kafel:FindFirstChild("GotowyMerge") :: Frame?
	if not tak then
		if z then
			z.Visible = false
		end
		return
	end
	if not z then
		local f = Instance.new("Frame")
		f.Name = "GotowyMerge"
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.Position = UDim2.fromScale(0.06, 0.1)
		f.Size = UDim2.fromScale(0.3, 0.3)
		f.SizeConstraint = Enum.SizeConstraint.RelativeYY
		f.BackgroundColor3 = ZIELONY
		f.ZIndex = 10
		local r = Instance.new("UICorner")
		r.CornerRadius = UDim.new(0.5, 0)
		r.Parent = f
		local o = Instance.new("UIStroke")
		o.Color = OBRYS
		o.Thickness = 2
		o.Parent = f
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency = 1
		t.Size = UDim2.fromScale(1, 1)
		t.FontFace = LITERY
		t.Text = "!"
		t.TextColor3 = Color3.new(1, 1, 1)
		t.TextScaled = true
		t.ZIndex = 11
		t.Parent = f
		f.Parent = kafel
		z = f
	end
	local widoczny = z :: Frame
	widoczny.Visible = true
end

------------------------------------------------------------------ przycisk MERGE na karcie (miejsce dawnego EQUIP)
-- D-292 (Karol 16.12 wieczór): pety zakłada się przeciąganiem, więc duży zielony guzik pod kartą to teraz MERGE z ceną
-- w Rybkach („MERGE 150” i rybka); szary, gdy brakuje kopii („MERGE 1/3”) albo Rybek; schowany przy maksimum gwiazdek.
-- Dwa kliknięcia — pierwsze pyta i pokazuje, ile Rybek na sekundę da zagroda po połączeniu.
local guzik: ImageButton? = nil
local RYBKA = "rbxassetid://92474194471064" -- ikona Rybek z kafelków plecaka (IncomeIcon)

local function rybkaGuzika(b: ImageButton): ImageLabel
	local r = b:FindFirstChild("Rybka") :: ImageLabel?
	if r then
		return r
	end
	local im = Instance.new("ImageLabel")
	im.Name = "Rybka"
	im.BackgroundTransparency = 1
	im.Image = RYBKA
	im.ScaleType = Enum.ScaleType.Fit
	im.AnchorPoint = Vector2.new(1, 0.5)
	im.Position = UDim2.fromScale(0.93, 0.47)
	im.Size = UDim2.fromScale(0.17, 0.62)
	im.ZIndex = 8
	im.Parent = b
	return im
end

-- D-292: szary guzik to szara pigułka z CandyKit — barwa mnożona na zielonej grafice dawała tylko ciemniejszą zieleń
-- (próba 16.12: „MERGE 1/3” wyglądał na gotowy); kawałki L/M/R przeliczone z proporcji zielonych na rozmiar szarej
local function pigulka(nazwa: string): any
	local m = Kit.Male
	local p = if type(m) == "table" and type(m.Pigulka) == "table" then m.Pigulka[nazwa] else nil
	return if type(p) == "table" and type(p[1]) == "string" then p else nil
end
local SZARA = pigulka("Szara")
local oryginal: any = setmetatable({}, { __mode = "k" })

local function wyglad(b: ImageButton, gotowe: boolean)
	for _, n in { "ArtL", "ArtM", "ArtR" } do
		local a = b:FindFirstChild(n)
		if not (a and a:IsA("ImageLabel")) then
			continue
		end
		local o = oryginal[a]
		if not o then
			o = { a.Image, a.ImageRectOffset, a.ImageRectSize }
			oryginal[a] = o
		end
		if gotowe or not SZARA or o[3].Y <= 0 then
			a.Image, a.ImageRectOffset, a.ImageRectSize = o[1], o[2], o[3]
			a.ImageColor3 = if gotowe then Color3.new(1, 1, 1) else SZARY
		else
			local w, h = SZARA[2], SZARA[3]
			local skala = h / o[3].Y
			a.Image, a.ImageColor3 = SZARA[1], Color3.new(1, 1, 1)
			if n == "ArtM" then
				local x = math.floor(o[2].X * skala + 0.5)
				a.ImageRectOffset, a.ImageRectSize = Vector2.new(x, 0), Vector2.new(w - 2 * x, h)
			else
				local k = math.floor(o[3].X * skala + 0.5)
				a.ImageRectOffset = Vector2.new(if n == "ArtR" then w - k else 0, 0)
				a.ImageRectSize = Vector2.new(k, h)
			end
		end
	end
end

local function napisPrzycisku()
	local b, p = guzik, biezacy
	local pol = p and p.polacz
	if not (b and pol) then
		return
	end
	local label = b:FindFirstChild("Label") :: TextLabel?
	local ryba = rybkaGuzika(b)
	local cena = if type(pol.cena) == "number" then pol.cena else 0
	local gotowe = pol.moze and pol.stac ~= false
	if label then
		label.Size = UDim2.fromScale(if pol.moze and cena > 0 then 0.68 else 0.86, label.Size.Y.Scale)
		if pol.moze and potwierdzenie.pet == p.pet and os.clock() < potwierdzenie.do_ then
			label.Text = "SURE?"
		elseif pol.moze then
			label.Text = if cena > 0 then "MERGE " .. Liczby.skrot(cena) else "MERGE"
		else
			label.Text = string.format("MERGE %d/%d", math.min(p.kopie or 0, pol.potrzeba or 3), pol.potrzeba or 3)
		end
	end
	ryba.Visible = pol.moze and cena > 0
	wyglad(b, gotowe)
end

function M.kliknij()
	local p = biezacy
	local pol = p and p.polacz
	if not (p and pol) or pol.maks then
		return
	end
	if not pol.moze then
		if powiedzFn then
			powiedzFn(string.format("Merge needs %d copies of the same pet", pol.potrzeba or 3))
		end
		return
	end
	local cena = if type(pol.cena) == "number" then pol.cena else 0
	if pol.stac == false then
		if powiedzFn then
			powiedzFn(string.format("You need %s fish to merge", Liczby.skrot(cena)))
		end
		return
	end
	if potwierdzenie.pet == p.pet and os.clock() < potwierdzenie.do_ then
		potwierdzenie.do_ = 0
		if polaczFn then
			polaczFn(p.pet)
		end
		return
	end
	potwierdzenie.pet = p.pet
	potwierdzenie.do_ = os.clock() + POTWIERDZENIE_S
	napisPrzycisku()
	if powiedzFn then
		local zysk = if type(pol.rybkiPo) == "string" then string.format(" Pen: %s > %s.", p.rybki or "", pol.rybkiPo) else ""
		powiedzFn(string.format("Merge %d copies for %s fish?%s Tap again", pol.potrzeba or 3, Liczby.skrot(cena), zysk))
	end
	task.delay(POTWIERDZENIE_S + 0.05, napisPrzycisku)
end

-- owned: wiersz OWNED karty (stary mały MERGE z rana 16.12 chowamy), b: guzik pod kartą (dawny EQUIP), pen: wiersz
-- IN PET PEN — dopisujemy, ile da zagroda po połączeniu
function M.karta(owned: Frame, p: any, b: ImageButton?, pen: Frame?)
	biezacy = p
	guzik = b
	local stary = owned:FindFirstChild("MergeButton")
	if stary and stary:IsA("GuiObject") then
		stary.Visible = false
	end
	local pol = p and p.polacz
	if b then
		b.Visible = pol ~= nil and not pol.maks
	end
	if pol and not pol.maks then
		napisPrzycisku()
	end
	local t = pen and pen:FindFirstChild("Text") :: TextLabel?
	if t and pol and not pol.maks and type(pol.rybkiPo) == "string" and type(p.rybki) == "string" then
		t.Text = string.format("%s > %s after MERGE", p.rybki, pol.rybkiPo)
	end
end

return M
