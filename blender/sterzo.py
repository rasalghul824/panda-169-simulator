"""Geometria comune di scatola, albero e piantone: assi, centri dei due giunti cardanici, dentatura."""
import math

from auto import PUNTI, punto
from minuteria import quote
from mathutils import Vector

Q = quote("scatola_sterzo_ant")
CREMAGLIERA = punto("cremagliera")
_i, _s = math.radians(PUNTI["inclinazione_pignone"]), math.radians(PUNTI["sbandamento_pignone"])
PIGNONE = Vector((-math.cos(_i) * math.cos(_s), -math.sin(_s), math.sin(_i) * math.cos(_s)))  # verso l'alto
NORMALE = -Vector((math.sin(_i), 0, math.cos(_i)))  # dalla cremagliera al pignone: davanti, altrimenti le ruote girerebbero al contrario del volante
DENTE = NORMALE.cross(PIGNONE).normalized()        # direzione in cui spinge il dente
DENTE = DENTE if DENTE.y > 0 else -DENTE
PASSO = Q["corsa"] / Q["giri_volante"] * DENTE.y / Q["denti_pignone"]  # passo normale: 3 giri = 152 mm
RAGGIO = PASSO * Q["denti_pignone"] / (2 * math.pi)
PIANO = 8.2  # dall'asse della cremagliera alla linea di contatto
CENTRO = Vector((CREMAGLIERA.x, PUNTI["pignone_y"], CREMAGLIERA.z)) + NORMALE * (PIANO + RAGGIO)
PUNTA_PIGNONE = CENTRO + PIGNONE * 101.0
GIUNTO_BASSO = CENTRO + PIGNONE * 125.0
GIUNTO_ALTO = punto("piantone_basso")
VOLANTE = punto("volante")
PIANTONE = (VOLANTE - GIUNTO_ALTO).normalized()     # verso il volante
ALBERO = (GIUNTO_ALTO - GIUNTO_BASSO).normalized()
# Perni delle crociere a ruote dritte: ogni crociera ne ha due ad angolo retto, uno per forcella.
# I due dell'albero di mezzo stanno nel piano della piega: cosi' il secondo giunto compensa gli scatti del primo.
PERNO_1 = PIGNONE.cross(ALBERO).normalized()
PERNO_2 = ALBERO.cross(PERNO_1).normalized()
PERNO_3 = ALBERO.cross(ALBERO.cross(PIANTONE)).normalized()
PERNO_4 = PIANTONE.cross(PERNO_3).normalized()
