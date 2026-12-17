--!strict
--[[
	Okna w stylu Candy Sky (D-249) są zbudowane w pikselach projektu: ekran 1920 × 1080, panel okna 1740 × 1000
	(tools/candy_ui.py). Do prawdziwego ekranu zmniejsza je jeden UIScale na panelu — razem z oknem chudną wtedy
	obrysy (UIStroke), rogi i ramki 9-polowe, więc ramki są tak cienkie jak na makietach także na telefonie (D-257).

	Użycie w skrypcie okna:  CandyOkno.dopasuj(gui:WaitForChild("Panel"))

	Karol 17.12.2026 (zadanie: napisy w oknach na telefonie co najmniej ok. 11 px — pytanie 246, wariant a): okno, które
	woła CandyOkno.dopasuj(panel, true), na małym ekranie (CandyOkno.telefon(): skala < PROG_TELEFONU) wypełnia ekran
	WŁASNYM rozmiarem panelu zamiast ekranu projektu 1920 × 1080 — np. ekwipunek (panel 1620 × 872) na Galaxy A06 ma
	skalę 0,37 zamiast 0,31, więc wszystko w nim (także napisy) rośnie o ok. 1/6. Bez drugiego argumentu bez zmian.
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

CandyOkno.PROG_TELEFONU = 0.45 -- skala okna: iPhone 14 0,36, Galaxy A06 0,31, iPad 0,53 i więcej
CandyOkno.ZAPAS_TELEFONU = Vector2.new(0.97, 0.95) -- część ekranu na panel przy ciasnym dopasowaniu

-- mały ekran (telefon w poziomie): okna mają tam układ z większymi napisami
function CandyOkno.telefon(): boolean
	return CandyOkno.skala() < CandyOkno.PROG_TELEFONU
end

-- skala panelu: ekran projektu; na telefonie przy ciasno = true — własny rozmiar panelu (w pikselach projektu)
function CandyOkno.skalaPanelu(panel: Instance, ciasno: boolean?): number
	local s = CandyOkno.skala()
	if ciasno and s < CandyOkno.PROG_TELEFONU and panel:IsA("GuiObject") then
		local w, h = panel.Size.X.Offset, panel.Size.Y.Offset
		local kamera = workspace.CurrentCamera
		local v = if kamera then kamera.ViewportSize else CandyOkno.EKRAN
		if w > 0 and h > 0 and v.X > 2 and v.Y > 2 then
			s = math.max(s, math.min(v.X * CandyOkno.ZAPAS_TELEFONU.X / w, v.Y * CandyOkno.ZAPAS_TELEFONU.Y / h))
		end
	end
	return s
end

-- pilnuje UIScale panelu przy każdej zmianie wielkości ekranu (obrót telefonu, zmiana okna)
function CandyOkno.dopasuj(panel: Instance, ciasno: boolean?)
	local s = panel:FindFirstChild("UIScale")
	if not (s and s:IsA("UIScale")) then
		return
	end
	local uiScale: UIScale = s
	local polaczenie: RBXScriptConnection? = nil
	local function ustaw()
		uiScale.Scale = CandyOkno.skalaPanelu(panel, ciasno)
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
