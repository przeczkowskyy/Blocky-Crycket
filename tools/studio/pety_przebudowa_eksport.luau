-- Eksport petów z podglądu Pawła (pet_lasu_podglad.luau, pety_bagna_podglad.luau) do danych modeli w grze
-- (swiat/postacie/przebudowa_dane/<id>.json) — Karol 29.11.2026: „niechaj wgra wszystkie te pety… pamiętaj o naszym
-- pipelinie z Blendera”. Ten kod NIE jest uruchamiany sam: tools/pety_przebudowa_eksport.py wkleja go przed źródłem
-- podglądu i podmienia w nim cztery miejsca, tak że podgląd buduje się POZA Workspace (kontener z Parent = nil,
-- bez punktów historii, bez szukania i usuwania kontenera Pawła), a na końcu zamiast podsumowania zwraca JSON:
--   { pety = { { nazwa, unoszenie, czesci = { { n, k, p, r, s, c, m, t, glowa, anim } } } } }
-- Układ części: względem pivotu modelu (przód +Z, lewa strona peta +X), walec Roblox (oś X) przeliczony na walec
-- stojący (oś Y) — tak samo jak tools/studio/pety_dzungli_eksport.luau. Tylko odczyt: nic w miejscu się nie zmienia.
local __Http = game:GetService("HttpService")
local function __z(v: number): number
	return math.round(v * 1000) / 1000
end
local function __EKSPORT(kont: Instance): string
	local wynik = {}
	local pety = kont:FindFirstChild("Pety")
	for _, m in ipairs(pety and pety:GetChildren() or {}) do
		if m:IsA("Model") then
			local os_ = m:GetPivot()
			local czesci = {}
			for _, c in ipairs(m:GetDescendants()) do
				if c:IsA("BasePart") then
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
						p = { __z(rel.X), __z(rel.Y), __z(rel.Z) },
						r = { __z(math.deg(rx)), __z(math.deg(ry)), __z(math.deg(rz)) },
						s = { __z(rozmiar.X), __z(rozmiar.Y), __z(rozmiar.Z) },
						c = c.Color:ToHex():upper(),
						m = if c.Material == Enum.Material.Neon then "swiecacy" elseif c.Material == Enum.Material.Glass then "poswiata" else "zwykly",
						t = __z(c.Transparency),
						glowa = c:GetAttribute("Glowa") == true,
						anim = c:GetAttribute("Anim") or "",
					})
				end
			end
			table.insert(wynik, { nazwa = m.Name, unoszenie = m:GetAttribute("Unoszenie") or 0, czesci = czesci })
		end
	end
	local json = __Http:JSONEncode({ pety = wynik })
	kont:Destroy()
	return json
end
