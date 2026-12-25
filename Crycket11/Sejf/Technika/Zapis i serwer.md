---
status: propozycja
tags: [technika]
---
# Zapis i serwer

- Serwer trzyma stan gracza i liczy wszystko, co ma wartość: siłę, monety, gole, losowania. Klient tylko rysuje i prosi.
- Szczęście nabija się u klienta, a serwer przycina je do tego, co dało się wybiegać.
- Zapis w DataStore z UserId w kluczu. Prototyp otwierany z pliku nie ma DataStore, więc postęp żyje tylko do końca sesji.
- Nazwy akcji i pola stanu: [[Umowa agentów]].

## Kiedy zapis zacznie działać
Dopiero po umieszczeniu gry na Roblox jako osobnego miejsca. To wymaga osobnej zgody Pawła.
