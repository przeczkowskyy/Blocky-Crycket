-- Podgląd strojów na kocie (Paweł 29.11): Workspace/KotyZestawyPodglad — koty na postumentach w przykładowych zestawach
-- z modułu src/shared/StrojeKota.luau (Uczeń — Mag, Tropiciel — Zwiadowca) i te same koty bez stroju dla porównania.
-- Uruchamia tools/studio/koty_zestawy_podglad.py (wkleja moduł w miejsce znacznika niżej). Tylko własny kontener,
-- koty to kopie wzorów z ReplicatedStorage.KotyRasSwiat (wzory bez zmian). Ctrl+Z cofa.
local StrojeKota = (function()
--@MODUL@
end)()

local CHS = game:GetService("ChangeHistoryService")
local RS = game:GetService("ReplicatedStorage")
local ok, rec = pcall(function()
	return CHS:TryBeginRecording("Podgląd strojów na kocie")
end)

local NAZWA = "KotyZestawyPodglad"
local X0, Z0, ODSTEP = 898, -372, 8 -- na zachód od „dalekiego wzgórza” tła miasteczka (x > 965)
local stary = workspace:FindFirstChild(NAZWA)
if stary then
	if stary:GetAttribute("Wygenerowane") ~= true then
		error("Workspace." .. NAZWA .. " istnieje i nie jest wygenerowany — nie ruszam")
	end
	stary:Destroy()
end
local kontener = Instance.new("Model")
kontener.Name = NAZWA
kontener:SetAttribute("Wygenerowane", true)
kontener:SetAttribute("Zrodlo", "tools/studio/koty_zestawy_podglad.py + src/shared/StrojeKota.luau (Paweł 29.11, podgląd)")

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.FilterDescendantsInstances = { kontener }
local traf = workspace:Raycast(Vector3.new(X0 + ODSTEP * 1.5, 60, Z0), Vector3.new(0, -200, 0), params)
local ZIEMIA = if traf then traf.Position.Y else 0

local koty = RS:FindFirstChild("KotyRasSwiat")
local bronie = RS:FindFirstChild("BronieKlas")

local function napis(rodzic: Instance, tekst: string, podtytul: string, wys: number)
	local b = Instance.new("BillboardGui")
	b.Name = "Tabliczka"
	b.Size = UDim2.fromScale(7, 1.5)
	b.StudsOffset = Vector3.new(0, wys, 0)
	b.MaxDistance = 90
	b.Parent = rodzic
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Size = UDim2.fromScale(1, 0.6)
	t.Text = tekst
	t.TextScaled = true
	t.Font = Enum.Font.LuckiestGuy
	t.TextColor3 = Color3.fromHex("FFF3C4")
	t.TextStrokeTransparency = 0
	t.TextStrokeColor3 = Color3.fromHex("23180F")
	t.Parent = b
	local p = t:Clone()
	p.Position = UDim2.fromScale(0, 0.6)
	p.Size = UDim2.fromScale(1, 0.4)
	p.Text = podtytul
	p.TextColor3 = Color3.new(1, 1, 1)
	p.Font = Enum.Font.GothamBold
	p.Parent = b
end

local RZAD_Z = 0 -- przesunięcie bieżącego rzędu w głąb (kolejne rzędy stoją za pierwszym)
local function postaw(nr: number, rasa: string, zestaw: string?, bron: string?, tytul: string, podtytul: string)
	local wzor = koty and koty:FindFirstChild("Race_" .. rasa)
	if not (wzor and wzor:IsA("Model")) then
		warn("brak wzoru kota Race_" .. rasa)
		return 0
	end
	local m = wzor:Clone()
	m.Name = tytul
	for _, d in m:GetDescendants() do
		if d:IsA("KeyframeSequence") or d:IsA("AnimationController") or d:IsA("Humanoid") then
			d:Destroy()
		end
	end
	local saves = m:FindFirstChild("AnimSaves")
	if saves then
		saves:Destroy()
	end
	local hrp = m:FindFirstChild("HumanoidRootPart") :: BasePart
	local wys = wzor:GetAttribute("WysHRP") or 0.75
	local x = X0 + (nr - 1) * ODSTEP
	-- przód kota (−Z) w stronę południa — tam staje kamera podglądu
	m:PivotTo(CFrame.new(x, ZIEMIA + 0.6 + wys, Z0 + RZAD_Z) * CFrame.Angles(0, math.rad(15), 0))
	local ile = 0
	if zestaw then
		ile = #StrojeKota.zalozListe(m, zestaw, 1)
	end
	local zaczep = m:FindFirstChild("RightGripAttachment", true)
	local a = bron and bronie and bronie:FindFirstChild(bron)
	local h = a and a:FindFirstChild("Handle")
	local za = h and (h:FindFirstChild("RightGripAttachment") or h:FindFirstChild("LeftGripAttachment"))
	if zaczep and h and za then
		local k = h:Clone()
		k.Name = "Bron"
		local doZaczepu = k.CFrame:ToObjectSpace(k.CFrame * (za :: Attachment).CFrame)
		-- broń pionowo w łapie (oś broni = +Y), jak na planszach
		k.CFrame = CFrame.new((zaczep :: Attachment).WorldPosition) * m:GetPivot().Rotation * doZaczepu:Inverse().Rotation
		k.CFrame = k.CFrame + ((zaczep :: Attachment).WorldPosition - (k.CFrame * (za :: Attachment).CFrame).Position)
		k.Parent = m
	end
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide = true, false
		end
	end
	local post = Instance.new("Part")
	post.Name = "Postument"
	post.Shape = Enum.PartType.Cylinder
	post.Size = Vector3.new(0.6, 5.2, 5.2)
	post.CFrame = CFrame.new(x, ZIEMIA + 0.3, Z0 + RZAD_Z) * CFrame.Angles(0, 0, math.pi / 2)
	post.Anchored = true
	post.Color = Color3.fromHex(if zestaw then "E9D9A6" else "9AA3B5")
	post.Material = Enum.Material.SmoothPlastic
	post.Parent = m
	napis(post, tytul, podtytul, 6.2)
	m.Parent = kontener
	return ile
end

local raport = {}
-- trzy rzędy: zestawy Maga, zestawy Zwiadowcy (rudy kot), a z tyłu te same stroje na innych rasach
local RZEDY = {
	{ { "Human", "mag1", "mag_rozdzka_z_patyka" }, { "Human", "mag2", "mag_kostur_z_miotly" }, { "Human", "mag3", "mag_walek_czarodziejski" },
		{ "Human", "mag4", "mag_rozdzka_ze_swieczki" }, { "Human", "uczen", "mag_kostur_ucznia" } },
	{ { "Human", "zwiad1", "zwiad_proca_z_galezi" }, { "Human", "zwiad2", "zwiad_luk_z_wieszaka" }, { "Human", "zwiad3", "zwiad_noz_do_masla" },
		{ "Human", "zwiad4", "zwiad_sztylet_z_szyszki" }, { "Human", "tropiciel", "zwiad_luk_tropiciela" } },
	{ { "Elf", "uczen" }, { "Demon", "mag3" }, { "DarkElf", "mag4" }, { "Goblin", "zwiad4" }, { "Orc", "zwiad2" }, { "Demigod", "zwiad1" },
		{ "Elf", "tropiciel" }, { "Human" } },
}
for nrRzedu, rzad in ipairs(RZEDY) do
	RZAD_Z = (nrRzedu - 1) * 11
	for i, r in ipairs(rzad) do
		local nazwa = if r[2] then string.upper(StrojeKota.nazwyZestawow[r[2]] or r[2]) .. " SET" else "NO GEAR"
		local klasa = if r[2] then (StrojeKota.klasaGry[StrojeKota.przedmioty[StrojeKota.zestawy[r[2]][1]].klasa] or "") else ""
		table.insert(raport, r[1] .. "/" .. tostring(r[2]) .. ": " .. postaw(i, r[1], r[2], r[3], nazwa, klasa .. " · " .. r[1] .. " cat"))
	end
end

local kontur = Instance.new("Highlight")
kontur.Name = "Kontur"
kontur.FillTransparency = 1
kontur.OutlineColor = Color3.fromHex("23180F")
kontur.OutlineTransparency = 0.25
kontur.DepthMode = Enum.HighlightDepthMode.Occluded
kontur.Enabled = false -- limit 31 Highlightów silnika: włącz ręcznie do zdjęcia
kontur.Parent = kontener

kontener.Parent = workspace
if ok and rec then
	CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
end
local czesci = 0
for _, d in kontener:GetDescendants() do
	if d:IsA("BasePart") then
		czesci += 1
	end
end
return string.format("KotyZestawyPodglad: %s; części %d; ziemia y=%.2f; środek (%d, %d)", table.concat(raport, ", "), czesci,
	ZIEMIA, X0 + ODSTEP * 1.5, Z0)
