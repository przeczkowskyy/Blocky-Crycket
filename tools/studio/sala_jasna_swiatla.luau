-- Światła jasnej sali wyboru klasy — od 10.12.2026 sali w grze (Workspace/WyborKlasy, generator swiat/wybor_klasy_jasna;
-- Paweł: „zamieniamy starą salkę”). Model „Efekty” (trwały przy streamingu): ClassSelectClient szuka w nim świateł
-- z atrybutem Migot. Grupy sali też dostają ModelStreamingMode = Persistent (sala stoi daleko od gracza).
-- Sala jest zamknięta stropem, więc bez własnych świateł oświetla ją tylko chłodne światło otoczenia miejsca
-- (Lighting.EnvironmentDiffuseScale = 1 przy niebieskim niebie daje niebieski odcień — w grze ekran wyboru klasy
-- i tak ustawia własny nastrój u gracza, ClassData.Scene.mood). Dokłada folder „Swiatla”: ciepłe lampy, snop
-- światła nad podestem i pyłki — wyłącznie w kontenerze podglądu; Lighting bez zmian.
--   Uruchomienie: python tools/studio_mcp.py luau tools/studio/sala_jasna_swiatla.luau   (ponowne = odbudowa)
local CHS = game:GetService("ChangeHistoryService")
local k = workspace:FindFirstChild("WyborKlasy")
if not (k and k:GetAttribute("Wygenerowane")) then return "brak kontenera WyborKlasy (Wygenerowane)" end
local X0, Y0, Z0 = 0, 400, 4000
CHS:SetWaypoint("Sala jasna: swiatla przed")
for _, n in ipairs({ "Swiatla", "Efekty" }) do
	local stary = k:FindFirstChild(n)
	if stary then stary:Destroy() end
end
for _, m in ipairs(k:GetChildren()) do
	if m:IsA("Model") then m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent end
end
local f = Instance.new("Model")
f.Name = "Efekty"
f.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
local function kotwica(nazwa, x, y, z)
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Transparency = true, false, false, false, 1
	p.Size = Vector3.new(0.4, 0.4, 0.4)
	p.Position = Vector3.new(X0 + x, Y0 + y, Z0 + z)
	p.Parent = f
	return p
end
local function punkt(nazwa, x, y, z, zasieg, jasnosc, kolor)
	local l = Instance.new("PointLight")
	l.Range, l.Brightness, l.Color, l.Shadows = zasieg, jasnosc, kolor, false
	l.Parent = kotwica(nazwa, x, y, z)
end
-- Lampy wypełniające: słabe i prawie białe (odrobinę chłodne) — światło otoczenia miejsca jest tu ciepłe i mocne,
-- więc kolory części wychodzą takie jak w palecie generatora. Silnik przelicza światła z opóźnieniem: zrzut rób
-- najwcześniej sekundę po uruchomieniu tego skryptu (wcześniejsze zrzuty wychodziły niebieskie i ciemne).
local JASNOSC = 0.09
local cieple, slonce = Color3.fromRGB(222, 230, 250), Color3.fromRGB(232, 236, 250)
punkt("Srodek", 0, 12.5, 3, 50, 2.2 * JASNOSC, slonce)
punkt("Okno", 0, 9, -10, 36, 1.6 * JASNOSC, slonce)
punkt("Lewa tyl", -13, 10, -7, 38, 2.0 * JASNOSC, cieple)
punkt("Prawa tyl", 13, 10, -5, 38, 2.0 * JASNOSC, cieple)
punkt("Lewa przod", -13, 9, 8, 38, 1.8 * JASNOSC, cieple)
punkt("Prawa przod", 13, 9, 8, 38, 1.8 * JASNOSC, cieple)
punkt("Przod", 0, 9, 16, 42, 1.6 * JASNOSC, slonce)
punkt("Kominek", 12.6, 3.5, -8.4, 16, 0.5, Color3.fromRGB(255, 160, 70))
f:FindFirstChild("Kominek"):FindFirstChildOfClass("PointLight"):SetAttribute("Migot", 0.18) -- ogień migocze (ClassSelectClient)
-- reflektor z góry na podest (bohaterowie)
do
	local p = kotwica("Reflektor podestu", 0, 14.2, 3)
	p.CFrame = CFrame.lookAt(p.Position, Vector3.new(X0, Y0 + 4.5, Z0))
	local s = Instance.new("SpotLight")
	s.Face, s.Angle, s.Range, s.Brightness, s.Color, s.Shadows = Enum.NormalId.Front, 62, 34, 0.14, Color3.fromRGB(255, 244, 225), true
	s.Parent = p
end
-- snop światła nad podestem: wstęgi zwrócone do kamery, jaśniejsze u góry (jak w dzisiejszej sali)
for _, d in ipairs({ { "Snop wąski", 2.5, 8.0, 0.80 }, { "Snop średni", 4.5, 11.0, 0.88 }, { "Snop szeroki", 6.5, 14.0, 0.94 } }) do
	local a, b = kotwica(d[1], 0, 14.3, 0.5), kotwica(d[1] .. " dół", 0, 2.2, 0.5)
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Parent, a1.Parent = a, b
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = a0, a1
	beam.Width0, beam.Width1 = d[2], d[3]
	beam.FaceCamera, beam.Segments = true, 1
	beam.Color = ColorSequence.new(Color3.fromRGB(255, 240, 190))
	beam.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, d[4]),
		NumberSequenceKeypoint.new(0.7, d[4] + (1 - d[4]) * 0.4),
		NumberSequenceKeypoint.new(1, 1),
	})
	beam.LightEmission, beam.LightInfluence = 1, 0
	beam.Parent = a
end
do -- pyłki-iskierki w snopie
	local p = kotwica("Pyłki w snopie", 0, 3.0, 0.5)
	p.Size = Vector3.new(11, 0.4, 11)
	local pe = Instance.new("ParticleEmitter")
	pe.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	pe.Rate, pe.Lifetime, pe.Speed = 5, NumberRange.new(4, 7), NumberRange.new(0.5, 1.1)
	pe.EmissionDirection, pe.SpreadAngle = Enum.NormalId.Top, Vector2.new(20, 20)
	pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.2, 0.55),
		NumberSequenceKeypoint.new(0.8, 0.4), NumberSequenceKeypoint.new(1, 0) })
	pe.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.1),
		NumberSequenceKeypoint.new(0.8, 0.3), NumberSequenceKeypoint.new(1, 1) })
	pe.Color = ColorSequence.new(Color3.fromRGB(255, 240, 180))
	pe.LightEmission, pe.LightInfluence = 1, 0
	pe.Parent = p
end
f.Parent = k
CHS:SetWaypoint("Sala jasna: swiatla po")
return "ok: swiatla, snop i pylki w " .. f:GetFullName()
