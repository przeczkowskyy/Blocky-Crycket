--!strict
-- Przesunięcie ikon umiejętności (Hex*) tak, żeby główny rysunek stał na środku heksa (Paweł 15.12: „niektóre dalej są
-- słabo ułożone te ikonki, np. rękawica”). W kilku obrazkach drobinki przy krawędzi (iskry, kreski) rozpychają ramkę,
-- więc obrazek jest „wyśrodkowany”, a sam rysunek nie. Liczby: { dx, dy } jako ułamek boku ikony, o tyle przesunąć ikonę;
-- policzone z plików assets/processed (ramka głównego rysunku bez drobinek < 3% największej części).
return {
	HexBarrier = { 0.007, -0.021 },
	HexBattleRhythm = { -0.093, 0.006 },
	HexColossus = { -0.021, 0.001 },
	HexCrushingBlow = { -0.078, -0.003 },
	HexPowerSlash = { 0.002, -0.012 },
	HexRender = { -0.072, -0.005 },
	HexStoneSkin = { -0.123, 0.001 },
	HexWarCry = { 0.068, -0.024 },
}
