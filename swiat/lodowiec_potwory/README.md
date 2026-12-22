# Potwory Lodowca — modele, klipy i efekty (bez Studia)

Status: **piątka zatwierdzona (D-322, Paweł 22.12.2026), budowa w Studio po otwarciu Gór**. Nic nie jest wgrane do Roblox. Plan: `B&C/Gra/Lodowiec — plan krainy (propozycja).md`.

| Plik | Co |
|---|---|
| `podglad/przeciwnicy.jpg` | pięciu przeciwników: przód, bok, ruch, umiejętności, słabość |
| `podglad/skala.jpg` | jedna skala z graczem i Kamiennym Pasterzem |
| `podglad/sylwetki.jpg` | same sylwetki obok 25 dotychczasowych potworów |
| `omszala_zgraja.py`, `zorzoskop.py`, `glazomlot.py`, `narwal_wiertlorog.py`, `mamut_mrozokiel.py` | Mossball Pack, Auroscope, Slabhammer, Drillhorn Narwhal, Frosttusk Mammoth: `zbuduj()` zwraca `Stwor` |
| `lod.py` | język brył rodziny: `bryla`, `kra`, `sloje`, `zorza`, `sopel`, `znacznik`, `lina` i paleta |
| `render.py`, `render_blender.py`, `plansze.py` | rendery i plansze |
| `klipy/<id>.py` | klipy potwora (30 kl./s), `CHWILE` = klatka trafienia, `KROK_STUDY` = droga jednego cyklu ruchu |
| `do_gry/EfektyLodowca.luau` | 12 efektów umiejętności na silniku `swiat/test_walki2/zrodla/Efekty3D.luau` |
| `do_gry/walka.py` | umiejętność → klip i efekt, robocze liczby, tabela wygranych |
| `swiat_luau.py`, `szkielet.py`, `klatki_blender.py` | uruchamiają prawdziwy kod Luau w Pythonie i rysują go w Blenderze |
| `podglad/klipy_<id>.mp4`, `podglad/efekty_<id>.mp4` | filmy klipów i umiejętności |

    python -B swiat/lodowiec_potwory/render.py robocze [id]     # ujęcia robocze do folderu tymczasowego
    python -B swiat/lodowiec_potwory/render.py plansza <id,id>  # tylko wskazane potwory i wspólna skala, potem plansze
    python -B swiat/lodowiec_potwory/render.py zloz             # same plansze z gotowych renderów
    python -B swiat/lodowiec_potwory/podglad_klipu.py arkusz|film|ziemia|wymiary [id]
    python -B swiat/lodowiec_potwory/podglad_efektu.py arkusz|film [id]
    python -B swiat/lodowiec_potwory/do_gry/walka.py [ziaren | sprawdz]
    python -B swiat/lodowiec_potwory/testy/test_efektow.py      # ok. pół minuty: koszt, sprzątanie, unik, twarz celu

**Nie sprawdzone:** Play, telefon, cząsteczki. Podgląd z Blendera ich nie pokazuje.

**Zasady rodziny:** pierścienie słojów lodu (Pustynia ma zygzak, Góry spiralę), różowe oczy jak zorza, jeden pomarańczowy ślad wyprawy na każdym potworze.

**Mamut, szkic 2:** Paweł odrzucił szkic 1 (przód mamuta wystający z góry lodowej). Mamut jest zwykły i cały, lód ma tylko na grzbiecie.
