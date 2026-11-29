-- Eksport jednego peta z podglądu Workspace/PetyDzungliPodglad do danych dla swiat/postacie/przebudowa_pawla.py
-- (Paweł 29.11: „zaimplementuj zmienione pety do gry”). Tylko odczyt, tryb Edit (w Play części się ruszają).
-- Uruchamia to tools/pety_dzungli_eksport.py, podstawiając nazwę modelu za __PET__.
-- Wynik: JSON { nazwa, czesci = { { n, k, p, r, s, c, m, kosc } } } w układzie peta (początek = wierzch postumentu,
-- przód +Z, lewa strona peta +X — tak samo jak w modelach swiat/postacie). Pomijane: części efektów (atrybut Efekt)
-- i niewidoczne (powieki, kotwice dymków). Walec Roblox (oś X) jest przeliczany na walec stojący (oś Y).
local HttpService = game:GetService("HttpService")
local kont = workspace:FindFirstChild("PetyDzungliPodglad")
local m = kont and kont:FindFirstChild("Pety") and kont.Pety:FindFirstChild("__PET__")
if not m then
	return "BLAD: brak modelu __PET__ w Workspace/PetyDzungliPodglad/Pety"
end
local function z(v: number): number
	return math.round(v * 1000) / 1000
end
local os_ = m:GetPivot()
local czesci = {}
for _, c in ipairs(m:GetChildren()) do
	if c:IsA("BasePart") and not c:GetAttribute("Efekt") and c.Transparency < 0.99 then
		local rel = os_:ToObjectSpace(c.CFrame)
		local rozmiar = c.Size
		local ksztalt = "blok"
		if c:IsA("WedgePart") then
			ksztalt = "klin"
		elseif c:FindFirstChildOfClass("SpecialMesh") then
			ksztalt = "kula"
		elseif c:IsA("Part") and c.Shape == Enum.PartType.Cylinder then
			ksztalt = "walec"
			rel = rel * CFrame.Angles(0, 0, -math.pi / 2)
			rozmiar = Vector3.new(rozmiar.Y, rozmiar.X, rozmiar.Z)
		elseif c:IsA("Part") and c.Shape == Enum.PartType.Ball then
			ksztalt = "kula"
		end
		local rx, ry, rz = rel:ToOrientation()
		table.insert(czesci, {
			n = c.Name,
			k = ksztalt,
			p = { z(rel.X), z(rel.Y), z(rel.Z) },
			r = { z(math.deg(rx)), z(math.deg(ry)), z(math.deg(rz)) },
			s = { z(rozmiar.X), z(rozmiar.Y), z(rozmiar.Z) },
			c = c.Color:ToHex():upper(),
			m = if c.Material == Enum.Material.Neon then "swiecacy" elseif c.Material == Enum.Material.Glass then "poswiata" else "zwykly",
			kosc = c:GetAttribute("Kosc") or "Tulow",
		})
	end
end
return HttpService:JSONEncode({ nazwa = m.Name, czesci = czesci })
