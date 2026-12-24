-- Postać gracza: niewidoczny znacznik z Humanoidem. Rudego kotka rysuje klient (Postac.luau), a ruch liczy Gra.client.luau.
-- Znacznik jest zakotwiczony, więc nie spada i o nic nie zawadza; Humanoid jest potrzebny tylko po to, żeby działało
-- domyślne sterowanie na klawiaturze, telefonie i padzie (Humanoid.MoveDirection).
local Players = game:GetService("Players")
local StarterPlayer = game:GetService("StarterPlayer")
local Boisko = require(game:GetService("ReplicatedStorage").Crycket.BoiskoDane)

local postac = Instance.new("Model")
postac.Name = "StarterCharacter"
local hrp = Instance.new("Part")
hrp.Name, hrp.Size, hrp.Transparency, hrp.Anchored, hrp.CanCollide = "HumanoidRootPart", Vector3.new(2, 4, 2), 1, true, false
hrp.CFrame = Boisko.CF * CFrame.new(Boisko.START + Vector3.new(0, 3, 0))
hrp.Parent = postac
postac.PrimaryPart = hrp
local h = Instance.new("Humanoid")
h.RigType, h.HipHeight, h.RequiresNeck, h.BreakJointsOnDeath = Enum.HumanoidRigType.R15, 1, false, false
h.UseJumpPower, h.JumpHeight, h.AutoRotate = false, 0, false
h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
h.Parent = postac
postac.Parent = StarterPlayer

local function wejscie(gracz)
	gracz:LoadCharacterAsync()
end
Players.PlayerAdded:Connect(wejscie)
for _, g in Players:GetPlayers() do task.spawn(wejscie, g) end
