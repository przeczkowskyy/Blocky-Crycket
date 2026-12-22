# Potwory Lodowca — szkice (Blender, bez Higgsfielda)

Status: **propozycja, szkice do oceny Pawła (22.12.2026, pytanie 276)**. Bez klipów, bez Studia. Plan: `B&C/Gra/Lodowiec — plan krainy (propozycja).md`.

| Plik | Co |
|---|---|
| `podglad/przeciwnicy.jpg` | pięciu przeciwników: przód, bok, ruch, umiejętności, słabość |
| `podglad/skala.jpg` | jedna skala z graczem i Kamiennym Pasterzem |
| `podglad/sylwetki.jpg` | same sylwetki obok 25 dotychczasowych potworów |
| `omszala_zgraja.py`, `zorzoskop.py`, `glazomlot.py`, `narwal_wiertlorog.py`, `mamut_mrozokiel.py` | Mossball Pack, Auroscope, Slabhammer, Drillhorn Narwhal, Frosttusk Mammoth: `zbuduj()` zwraca `Stwor` |
| `lod.py` | język brył rodziny: `bryla`, `kra`, `sloje`, `zorza`, `sopel`, `znacznik`, `lina` i paleta |
| `render.py`, `render_blender.py`, `plansze.py` | rendery i plansze |

    python -B swiat/lodowiec_potwory/render.py robocze [id]     # ujęcia robocze do folderu tymczasowego
    python -B swiat/lodowiec_potwory/render.py plansza <id,id>  # tylko wskazane potwory i wspólna skala, potem plansze
    python -B swiat/lodowiec_potwory/render.py zloz             # same plansze z gotowych renderów

**Zasady rodziny:** pierścienie słojów lodu (Pustynia ma zygzak, Góry spiralę), różowe oczy jak zorza, jeden pomarańczowy ślad wyprawy na każdym potworze.

**Mamut, szkic 2:** Paweł odrzucił szkic 1 (przód mamuta wystający z góry lodowej). Mamut jest zwykły i cały, lód ma tylko na grzbiecie.
