"""Mobiletto centrale: misure comuni al mobiletto e a cio' che ci sta sopra (la presa P50 lo segue da sola). su = altezza, z = indietro, y = lati."""
CIMA, DAVANTI_TORRE, DIETRO_TORRE, LATI = 357.2, 760.0, 921.0, (-761.0, -612.0)     # altezza, inizio e fine della torretta della leva, i suoi due fianchi: tra i sedili
VASCHETTA_Y, VASCHETTA_Z, VASCHETTA_SU = (-760.0, -598.0), (590.0, 775.0), (116.0, 176.0)     # vaschetta davanti alla torretta (dietro arriva la leva del freno a mano): fianchi, inizio e fine, fondo e bordo
Z_PRESA = VASCHETTA_Z[0] + 38.0                                      # la mostrina con la presa copre la parte davanti della vaschetta
