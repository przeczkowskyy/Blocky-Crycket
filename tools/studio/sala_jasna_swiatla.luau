-- Światła podglądu jasnej sali wyboru klasy (Workspace/WyborKlasyJasnaPodglad, generator swiat/wybor_klasy_jasna).
-- Sala jest zamknięta stropem, więc bez własnych świateł oświetla ją tylko chłodne światło otoczenia miejsca.
-- Dokłada folder „Swiatla” z niewidocznymi punktami (PointLight) — wyłącznie w kontenerze podglądu; Lighting bez zmian.
--   Uruchomienie: python tools/studio_mcp.py luau tools/studio/sala_jasna_swiatla.luau   (ponowne = odbudowa)
local CHS = game:GetService("ChangeHistoryService")
local k = workspace:FindFirstChild("WyborKlasyJasnaPodglad")
if not k then return "brak kontenera WyborKlasyJasnaPodglad" end
local X0, Y0, Z0 = 0, 400, 4200
local stary = k:FindFirstChild("Swiatla")
CHS:SetWaypoint("Sala jasna: swiatla przed")
if stary then stary:Destroy() end
local f = Instance.new("Folder")
f.Name = "Swiatla"
local function punkt(nazwa, x, y, z, zasieg, jasnosc, kolor)
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Transparency = true, false, false, false, 1
	p.Size = Vector3.new(0.4, 0.4, 0.4)
	p.Position = Vector3.new(X0 + x, Y0 + y, Z0 + z)
	local l = Instance.new("PointLight")
	l.Range, l.Brightness, l.Color, l.Shadows = zasieg, jasnosc, kolor, false
	l.Parent = p
	p.Parent = f
end
local cieple, dzien = Color3.fromRGB(255, 226, 178), Color3.fromRGB(255, 244, 222)
punkt("Srodek", 0, 12.5, 2, 46, 1.5, dzien)
punkt("Okno", 0, 9, -11, 34, 1.3, Color3.fromRGB(222, 240, 255))
punkt("Lewa", -12, 10, -4, 36, 1.2, cieple)
punkt("Prawa", 12, 10, -4, 36, 1.2, cieple)
punkt("Przod", 0, 9, 14, 40, 1.1, dzien)
punkt("Kominek", 13, 3.5, -8.5, 16, 1.0, Color3.fromRGB(255, 170, 80))
f.Parent = k
CHS:SetWaypoint("Sala jasna: swiatla po")
return "ok: 6 swiatel w " .. f:GetFullName()
