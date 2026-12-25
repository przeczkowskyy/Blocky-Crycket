--[[
	GraczeBezZderzen — postacie graczy przechodzą przez siebie (Karol 25.12.2026, zadanie: wielki przegląd przed
	premierą; propozycja D-349).

	Po co: samouczek i teleport stawiają wszystkich w tym samym punkcie. Przy zderzeniach dwie postacie wchodzą w siebie
	i silnik rozrzuca je na boki, a w tłumie jeden gracz może zastawić przejście. Bez zderzeń nikt też nie przeskoczy bramy
	krainy po głowach innych.

	Przepis z dokumentacji Roblox (Collisions → Disable character collisions): wszystkie części postaci są w jednej grupie
	kolizji, która nie zderza się sama ze sobą. Z mapą, NPC i resztą świata (grupa Default) postać zderza się jak dotąd.

	Wyłączenie: atrybut Workspace.ZderzeniaGraczy = true ustawiony przed startem serwera.
	Próba w Studio: python -B tools/proba_zderzen.py
]]
local Players = game:GetService("Players")

local GRUPA = "Gracze"

if workspace:GetAttribute("ZderzeniaGraczy") == true then
	return
end

if not workspace:IsCollisionGroupRegistered(GRUPA) then
	workspace:RegisterCollisionGroup(GRUPA)
end
workspace:CollisionGroupSetCollidable(GRUPA, GRUPA, false)

local function czesc(d: Instance)
	if d:IsA("BasePart") then
		d.CollisionGroup = GRUPA
	end
end

local function postac(model: Model)
	model.DescendantAdded:Connect(czesc) -- akcesoria i części awatara dochodzą po czasie
	for _, d in model:GetDescendants() do
		czesc(d)
	end
end

local function wszedl(gracz: Player)
	gracz.CharacterAdded:Connect(postac)
	if gracz.Character then
		postac(gracz.Character)
	end
end

Players.PlayerAdded:Connect(wszedl)
for _, gracz in Players:GetPlayers() do
	wszedl(gracz)
end
