# -*- coding: utf-8 -*-
"""Lektor odcinka 3 „Ktoś zjada nam dom”: ten sam głos i to samo przyspieszenie co w odcinkach 1 i 2, inne cięcia.

    python -B swiat/film_patryk/lektor4.py <opowiesc.mp3> <okrzyki.mp3 z filmu 2> <folder wav> [--barwa 1.32] [--tempo 1.16]

Nagranie z 2.01.2027: Higgsfield, elevenlabs_v4_turbo, głos „Mark”, stability 0.6, jedna wypowiedź, 13 zdań z przerwami.
Okrzyk k1 to zapas na wypadek wyciszenia oryginalnego dźwięku.
"""
import lektor3

lektor3.CIECIA = {"a1": [(.15, 2.31)], "a2": [(2.69, 4.28)], "a3": [(4.88, 6.63)], "a4": [(6.98, 7.87)], "a5": [(8.45, 9.59)], "a6": [(10.08, 11.32)], "a7": [(11.70, 13.14)],
                  "a8": [(13.50, 14.96)], "a9": [(15.34, 16.99)], "a10": [(17.33, 18.27)], "a11": [(18.70, 20.52)], "a12": [(20.94, 22.16)], "a13": [(22.58, 25.56)], "k1": [(32.97, 34.36)]}

if __name__ == "__main__":
    lektor3.main()
