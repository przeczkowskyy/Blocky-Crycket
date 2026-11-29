-- Jajka Bagna i Dżungli na swoje gniazda (Paweł 29.11: „przenieść jajko dżungli na miejsce, gdzie ma stać, w tym
-- inkubatorze… jajko bagna też”). Jajka stały 13–16 studów obok gniazd, bo 25.11 na gniazdach były jeszcze stare
-- inkubatory z klocków; po decyzji D-160 (Karol 26.11: stare inkubatory usunięte, nowe jajka w 100%) gniazda są puste.
-- Kontener Workspace/JajkaBiomowPodglad jest Karola (swiat/jajka_biomow) — skrypt niczego w nim nie przebudowuje:
-- przesuwa model jajka i jego punkt podpowiedzi o ten sam wektor na środek „Gniazdo dno” swojego stanowiska.
-- Jeden punkt cofania (Ctrl+Z). W swiat/jajka_biomow/studio_skrypty.py PRZESUNIECIE obu jajek ustawione na zero.
local CHS = game:GetService("ChangeHistoryService")
local kont = workspace:FindFirstChild("JajkaBiomowPodglad")
if not kont then
	return "Brak Workspace/JajkaBiomowPodglad"
end
local PARY = {
	{ jajko = "Jajko Bagna", punkt = "Punkt Jajko Bagna", pas = "BagnoPas" },
	{ jajko = "Jajko Dżungli", punkt = "Punkt Jajko Dżungli", pas = "DzunglaPas" },
}
local rec = CHS:TryBeginRecording("Jajka Bagna i Dżungli na gniazda")
local out = {}
for _, p in ipairs(PARY) do
	local jajko = kont:FindFirstChild(p.jajko)
	local punkt = kont:FindFirstChild(p.punkt)
	local pas = workspace:FindFirstChild(p.pas)
	local st = pas and pas:FindFirstChild("Punkty") and pas.Punkty:FindFirstChild("StanowiskoJajka")
	local dno = st and st:FindFirstChild("Gniazdo dno")
	if jajko and jajko:IsA("Model") and dno and dno:IsA("BasePart") then
		local cf, rozmiar = jajko:GetBoundingBox()
		local d = dno.CFrame
		local pol = math.abs(d.XVector.Y) * dno.Size.X / 2 + math.abs(d.YVector.Y) * dno.Size.Y / 2 + math.abs(d.ZVector.Y) * dno.Size.Z / 2
		local wierzch = dno.Position.Y + pol
		local spod = cf.Position.Y - rozmiar.Y / 2
		local delta = Vector3.new(dno.Position.X - cf.Position.X, wierzch - spod, dno.Position.Z - cf.Position.Z)
		if delta.Magnitude < 0.3 then
			table.insert(out, p.jajko .. ": już na gnieździe")
		elseif delta.Magnitude > 40 then
			table.insert(out, p.jajko .. ": za daleko od gniazda (" .. math.floor(delta.Magnitude) .. " st) — nie ruszam")
		else
			jajko:PivotTo(jajko:GetPivot() + delta)
			if punkt and punkt:IsA("BasePart") then
				punkt.Position += delta
			end
			table.insert(out, string.format("%s: przesunięte o (%.1f; %.1f; %.1f) na gniazdo (%.1f; %.1f)", p.jajko, delta.X, delta.Y, delta.Z, dno.Position.X, dno.Position.Z))
		end
	else
		table.insert(out, p.jajko .. ": brak modelu albo gniazda — nie ruszam")
	end
end
if rec then
	CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
end
return table.concat(out, "; ")
