-- Start serwera. Postać gracza to niewidoczny znacznik z Humanoidem: rudego kotka rysuje klient (Postac.luau), a ruch liczy skrypt Gra.
-- Znacznik jest zakotwiczony, więc nie spada i o nic nie zawadza; Humanoid jest potrzebny tylko po to, żeby działało
-- domyślne sterowanie na klawiaturze, telefonie i padzie (Humanoid.MoveDirection).
local Players = game:GetService("Players")
local StarterPlayer = game:GetService("StarterPlayer")
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")

local lobby = Crycket:FindFirstChild("LobbyDane")
local miejsce = require(if lobby then lobby else Crycket:WaitForChild("BoiskoDane")) -- oba mają CF i START
local START = miejsce.CF * CFrame.new(miejsce.START + Vector3.new(0, 3, 0))

local postac = Instance.new("Model")
postac.Name = "StarterCharacter"
local hrp = Instance.new("Part")
hrp.Name, hrp.Size, hrp.Transparency, hrp.Anchored, hrp.CanCollide = "HumanoidRootPart", Vector3.new(2, 4, 2), 1, true, false
hrp.CFrame = START
hrp.Parent = postac
postac.PrimaryPart = hrp
local h = Instance.new("Humanoid")
h.RigType, h.HipHeight, h.RequiresNeck, h.BreakJointsOnDeath = Enum.HumanoidRigType.R15, 1, false, false
h.UseJumpPower, h.JumpHeight, h.AutoRotate = false, 0, false
h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
h.Parent = postac
postac.Parent = StarterPlayer

local function wejscie(gracz)
	gracz:LoadCharacterAsync() -- Roblox stawia nową postać w swoim miejscu odrodzenia, więc potem wraca na START
	if gracz.Character then gracz.Character:PivotTo(START) end
end
Players.PlayerAdded:Connect(wejscie)
for _, g in Players:GetPlayers() do task.spawn(wejscie, g) end

require(script.Parent:WaitForChild("Siec")).start()
