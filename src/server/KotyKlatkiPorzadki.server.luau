--[[
	KotyKlatkiPorzadki — porządki przy starcie serwera (agent Karola, 10.12.2026, optymalizacja na telefon).

	Modele kotów w ReplicatedStorage (KotyRasSwiat, WyborKlasyModele) niosą AnimSaves: ok. 91 tys. obiektów Pose /
	Keyframe, które płyną do każdego gracza przy wejściu (z ok. 103 tys. wszystkich). Poza Studio nikt ich nie użyje:
	KeyframeSequenceProvider działa tylko w Studio, a klipy kota grają z danych (ReplicatedStorage.Shared.KlipyKota).
	Dlatego w prawdziwej grze usuwamy je od razu przy starcie serwera, zanim wejdzie pierwszy gracz.

	W Studio zostają — są źródłem narzędzia tools/studio/klipy_kota_z_animsaves.py i dawnej drogi przez Animator.
	Próba w Studio: atrybut Workspace.BezAnimSaves = true usuwa je także w Play (tylko w kopii gry na czas Play).
]]
local RunService = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")

if RunService:IsStudio() and workspace:GetAttribute("BezAnimSaves") ~= true then
	return
end

local usuniete = 0
for _, nazwa in { "KotyRasSwiat", "WyborKlasyModele" } do
	local folder = RS:FindFirstChild(nazwa)
	if folder then
		for _, model in folder:GetChildren() do
			local zapis = model:FindFirstChild("AnimSaves")
			if zapis then
				usuniete += #zapis:GetDescendants() + 1
				zapis:Destroy()
			end
		end
	end
end
print("[KotyKlatkiPorzadki] usunięte obiekty AnimSaves: " .. usuniete)
