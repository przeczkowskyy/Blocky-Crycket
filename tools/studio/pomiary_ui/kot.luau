-- Kontrola kota po poprawce: model bez AnimSaves, klip spoczynku gra (stawy się ruszają), po zmianie stroju nowy model
-- też gra i ma części stroju; czas klatki przy przebudowie.
local RunService = game:GetService("RunService")
local HS = game:GetService("HttpService")
local p = game:GetService("Players").LocalPlayer
local lok = workspace:FindFirstChild("KotyRasSwiatLokalne")
local function opis()
	local kot = lok and lok:FindFirstChild(p.Name)
	if not kot then return { brak = true } end
	local stawy = {}
	for _, d in kot:GetDescendants() do if d:IsA("Motor6D") then table.insert(stawy, d) end end
	local a = {}
	for i, s in stawy do a[i] = s.Transform end
	task.wait(0.6)
	local ruch = 0
	for i, s in stawy do if s.Parent and (s.Transform.Position - a[i].Position).Magnitude + select(2, s.Transform:ToObjectSpace(a[i]):ToAxisAngle()) > 1e-4 then ruch += 1 end end
	local mesh, widoczne = 0, 0
	for _, d in kot:GetDescendants() do if d:IsA("BasePart") then mesh += 1 if d.Transparency < 1 then widoczne += 1 end end end
	return { elementow = #kot:GetDescendants(), animsaves = kot:FindFirstChild("AnimSaves") ~= nil, stawow = #stawy, stawow_w_ruchu = ruch,
		czesci = mesh, widocznych = widoczne, stroj = kot:FindFirstChild("StrojKota") ~= nil or kot:FindFirstChild("Stroj") ~= nil,
		dzieci = (function() local t = {} for _, c in kot:GetChildren() do if not c:IsA("BasePart") then table.insert(t, c.ClassName .. ":" .. c.Name) end end return t end)(),
		id = tostring(kot):sub(1, 0) .. kot:GetDebugId() }
end
local w = { przed = opis() }
local klatki, ost = {}, os.clock()
local c = RunService.RenderStepped:Connect(function() local t = os.clock() table.insert(klatki, math.floor((t - ost) * 1000)) ost = t end)
local przedAtr = p:GetAttribute("StrojKotaProba")
p:SetAttribute("StrojKotaProba", "uczen")
task.wait(0.5)
w.po_zmianie = opis()
p:SetAttribute("StrojKotaProba", przedAtr)
task.wait(0.5)
w.po_powrocie = opis()
c:Disconnect()
table.sort(klatki)
w.najdluzsza_klatka_ms = klatki[#klatki] w.mediana_ms = klatki[math.ceil(#klatki / 2)]
local wz = game:GetService("ReplicatedStorage").KotyRasSwiat:FindFirstChild("Race_" .. tostring(p:GetAttribute("Race")))
w.wzor_elementow = wz and #wz:GetDescendants()
return HS:JSONEncode(w)
