-- Skrzynka panelu w chmurze: decyzje o raportach i odpowiedzi na pytania zapisane przez adres w chmurze.
-- Panel na komputerze odbiera wpisy z odebrano = 0, zapisuje je w sejfie z podpisem osoby i oznacza jako odebrane.
CREATE TABLE IF NOT EXISTS skrzynka (
  id TEXT PRIMARY KEY,
  czas TEXT NOT NULL,
  kto TEXT NOT NULL,
  typ TEXT NOT NULL,          -- decyzja | odpowiedz
  cel TEXT NOT NULL,          -- identyfikator raportu albo numer pytania
  dane TEXT NOT NULL,         -- JSON: {wartosc, komentarz} albo {tekst}
  odebrano INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS skrzynka_nieodebrane ON skrzynka (odebrano, czas);
