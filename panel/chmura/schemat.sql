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

-- Wspólny pokój: kto jest w panelu i w rozmowie, krótkie wiadomości zestawiające połączenie głosowe, wspólna scena.
CREATE TABLE IF NOT EXISTS pokoj_osoby (
  kto TEXT PRIMARY KEY,
  widziany INTEGER NOT NULL,          -- czas ostatniego znaku życia (ms)
  w_rozmowie INTEGER NOT NULL DEFAULT 0,
  prowadzi INTEGER NOT NULL DEFAULT 0  -- u tej osoby działa przewodnik głosowy
);
CREATE TABLE IF NOT EXISTS pokoj_sygnaly (
  nr INTEGER PRIMARY KEY AUTOINCREMENT,
  czas INTEGER NOT NULL,
  od TEXT NOT NULL,
  do TEXT NOT NULL,
  dane TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS pokoj_sygnaly_adresat ON pokoj_sygnaly (do, nr);
CREATE TABLE IF NOT EXISTS pokoj_scena (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  wersja INTEGER NOT NULL,
  kto TEXT,
  sprawa TEXT,
  pokoj TEXT,
  czas INTEGER
);
