-- Pojedynek gra na zwykłym boisku (prośba Pawła z 24.12.2026), więc nie ma własnego świata ani lustrzanej posadzki.
-- Dawne światy: Crycket11/odlozone/. Pola pytają o to obrony: LUSTRO (czy rysować odbicia pod podłogą), KSIEZYC (czy jest co barwić).
local CF = CFrame.new
local S = { LUSTRO = false, KSIEZYC = false }
function S.odbij(cf)
	local x, y, z, a, b, c, d, e, f, g, h, i = cf:GetComponents()
	return CF(x, -y, z, a, -b, c, -d, e, -f, g, -h, i)
end
return S
