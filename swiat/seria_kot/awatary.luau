-- Awatary graczy do serii „Day N of turning you into a cat”: szablony w ReplicatedStorage.FilmAktorzy (Awatar_<id>)
-- w osobnym miejscu filmowym (tryb Edit, uruchamia wdroz.py --awatary). Rzeczy ubrane na awatara to publiczne,
-- darmowe przedmioty z katalogu Roblox (konto „Roblox”) — nie strój konkretnego gracza. Dla nicka z komentarza
-- wdroz.py podaje opis pobrany z publicznego profilu (UserId) i ten sam kod robi z niego szablon.
-- __LISTA__ = { { id = "boczek", glowa = "EAB892", ..., wlosy = "63690008", czapka = "", koszulka = 0, spodnie = 0, uzytkownik = 0 }, ... }
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local dom = RS:FindFirstChild("FilmAktorzy") or Instance.new("Folder")
dom.Name = "FilmAktorzy"
dom.Parent = RS
local wynik = {}
for _, a in __LISTA__ do
	local ok, blad = pcall(function()
		local d: HumanoidDescription
		if (a.uzytkownik or 0) > 0 then
			d = Players:GetHumanoidDescriptionFromUserIdAsync(a.uzytkownik)
			-- bez marek, broni i rzeczy strasznych: numery przedmiotów z pola `usun` nie trafiają do szablonu
			if a.usun then
				local zostaje = {}
				for _, q in d:GetAccessories(true) do
					if not table.find(a.usun, q.AssetId) then
						table.insert(zostaje, q)
					end
				end
				d:SetAccessories(zostaje, true)
				if table.find(a.usun, d.GraphicTShirt) then
					d.GraphicTShirt = 0
				end
				if table.find(a.usun, d.Shirt) then
					d.Shirt = 0
				end
				if table.find(a.usun, d.Head) then
					d.Head = 0
				end
			end
			if a.tulow then -- kolor zamiast zdjętej koszulki
				d.TorsoColor = Color3.fromHex(a.tulow)
				d.LeftArmColor, d.RightArmColor = Color3.fromHex(a.rece or a.tulow), Color3.fromHex(a.rece or a.tulow)
			end
		else
			d = Instance.new("HumanoidDescription")
			d.HeadColor = Color3.fromHex(a.glowa)
			d.LeftArmColor, d.RightArmColor = Color3.fromHex(a.rece), Color3.fromHex(a.rece)
			d.TorsoColor = Color3.fromHex(a.tulow)
			d.LeftLegColor, d.RightLegColor = Color3.fromHex(a.nogi), Color3.fromHex(a.nogi)
			d.HairAccessory = a.wlosy or ""
			d.HatAccessory = a.czapka or ""
			d.Shirt = a.koszulka or 0
			d.Pants = a.spodnie or 0
		end
		local m = Players:CreateHumanoidModelFromDescriptionAsync(d, Enum.HumanoidRigType.R15)
		m.Name = "Awatar_" .. a.id
		m:SetAttribute("Nick", a.nick)
		m:SetAttribute("Kot", a.kot) -- opis kota (JSON): kolory, gag, dodatki — czyta go Zmiana.postac
		local hrp = m:FindFirstChild("HumanoidRootPart") :: BasePart
		m.PrimaryPart = hrp
		hrp.Transparency = 1
		for _, x in m:GetDescendants() do
			if x:IsA("LuaSourceContainer") or x:IsA("Animator") or x:IsA("Sound") or x:IsA("ParticleEmitter") or x:IsA("Trail")
				or x:IsA("Fire") or x:IsA("Sparkles") or x:IsA("Smoke") or x:IsA("Beam") then
				x:Destroy()
			end
		end
		local h = m:FindFirstChildOfClass("Humanoid") :: Humanoid
		h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		h.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		h.BreakJointsOnDeath, h.RequiresNeck, h.AutomaticScalingEnabled = false, false, false
		h.EvaluateStateMachine = false
		-- stawy: nowe awatary mają AnimationConstraint, film porusza Motor6D (Transform)
		local zamienione, motory = 0, 0
		for _, x in m:GetDescendants() do
			if x:IsA("AnimationConstraint") then
				local a0, a1 = x.Attachment0 :: Attachment, x.Attachment1 :: Attachment
				if a0 and a1 then
					local j = Instance.new("Motor6D")
					j.Name = x.Name
					j.Part0, j.Part1 = a0.Parent :: BasePart, a1.Parent :: BasePart
					j.C0, j.C1 = a0.CFrame, a1.CFrame
					j.Parent = a1.Parent
					zamienione += 1
				end
				x:Destroy()
			elseif x:IsA("Motor6D") then
				motory += 1
			elseif x:IsA("BallSocketConstraint") or x:IsA("NoCollisionConstraint") then
				x:Destroy()
			end
		end
		for _, x in m:GetDescendants() do
			if x:IsA("BasePart") then
				x.Anchored = x == hrp
				x.CanCollide, x.CanTouch, x.CanQuery, x.Massless = false, false, false, x ~= hrp
			end
		end
		local stary = dom:FindFirstChild(m.Name)
		if stary then
			stary:Destroy()
		end
		m.Parent = dom
		local czesci, akc = {}, {}
		for _, x in m:GetChildren() do
			if x:IsA("BasePart") then
				table.insert(czesci, x.Name)
			elseif x:IsA("Accessory") then
				local u = x:FindFirstChild("Handle") :: BasePart?
				table.insert(akc, x.Name .. (if u then string.format("(%s %.2f×%.2f×%.2f)", u.ClassName, u.Size.X, u.Size.Y, u.Size.Z) else "(bez uchwytu)"))
			end
		end
		local gl = m:FindFirstChild("Head") :: BasePart
		table.insert(wynik, string.format("%s: części %d, motory %d + zamienione %d, głowa %s %.2f×%.2f×%.2f, dodatki [%s], koszulka %s, spodnie %s",
			a.id, #czesci, motory, zamienione, gl.ClassName, gl.Size.X, gl.Size.Y, gl.Size.Z, table.concat(akc, ", "),
			tostring(m:FindFirstChildOfClass("Shirt") ~= nil), tostring(m:FindFirstChildOfClass("Pants") ~= nil)))
	end)
	if not ok then
		table.insert(wynik, a.id .. ": BŁĄD " .. tostring(blad))
	end
end
return table.concat(wynik, "\n")
