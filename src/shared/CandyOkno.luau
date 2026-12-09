--!strict
--[[
	Okna w stylu Candy Sky (D-249) są zbudowane w pikselach projektu: ekran 1920 × 1080, panel okna 1740 × 1000
	(tools/candy_ui.py). Do prawdziwego ekranu zmniejsza je jeden UIScale na panelu — razem z oknem chudną wtedy
	obrysy (UIStroke), rogi i ramki 9-polowe, więc ramki są tak cienkie jak na makietach także na telefonie (D-257).

	Użycie w skrypcie okna:  CandyOkno.dopasuj(gui:WaitForChild("Panel"))
]]
local CandyOkno = {}

CandyOkno.EKRAN = Vector2.new(1920, 1080)

-- ile razy ekran gracza jest mniejszy (albo większy) od ekranu projektu
function CandyOkno.skala(): number
	local kamera = workspace.CurrentCamera
	local v = if kamera then kamera.ViewportSize else CandyOkno.EKRAN
	if v.X < 2 or v.Y < 2 then
		return 1
	end
	return math.min(v.X / CandyOkno.EKRAN.X, v.Y / CandyOkno.EKRAN.Y)
end

-- pilnuje UIScale panelu przy każdej zmianie wielkości ekranu (obrót telefonu, zmiana okna)
function CandyOkno.dopasuj(panel: Instance)
	local s = panel:FindFirstChild("UIScale")
	if not (s and s:IsA("UIScale")) then
		return
	end
	local uiScale: UIScale = s
	local polaczenie: RBXScriptConnection? = nil
	local function ustaw()
		uiScale.Scale = CandyOkno.skala()
	end
	local function podepnij()
		if polaczenie then
			polaczenie:Disconnect()
			polaczenie = nil
		end
		local kamera = workspace.CurrentCamera
		if kamera then
			polaczenie = kamera:GetPropertyChangedSignal("ViewportSize"):Connect(ustaw)
		end
		ustaw()
	end
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(podepnij)
	podepnij()
end

return CandyOkno
