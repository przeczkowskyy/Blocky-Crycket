-- Własne chwile obrony „Tidal Claw” (reszta w Czas.luau): czyta je Obrona.luau i Bramkarz.luau.
local Czas = require(script.Parent.Czas)
return {
	MOON = 2.62, -- księżyc robi się turkusowy, wielkie krople odrywają się od dachu
	FALA = 2.90, -- za bramką rośnie fala
	PELNA = 4.28, -- fala stoi rozwinięta w łapę
	WIADRO = if Czas.GOL then 12.85 else 1e3, -- (gol) wiadro wody spada na bramkarza
}
