--[[
	TelemetriaKlient — mówi serwerowi raz, że ekran ładowania się zamknął i ile sekund minęło od startu gry na tym
	urządzeniu (D-023). Serwer (TelemetriaStart) liczy z tego krok 2 lejka i średni czas ładowania. Nic więcej nie
	wysyła i niczego nie zmienia w grze.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local gracz = Players.LocalPlayer
if not gracz:GetAttribute("LoadingDone") then
	gracz:GetAttributeChangedSignal("LoadingDone"):Wait()
end
local sekundy = time()
local ev = RS:WaitForChild("TelemetriaKlienta", 60)
if ev and ev:IsA("RemoteEvent") then
	ev:FireServer(sekundy)
end
