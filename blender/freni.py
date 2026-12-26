"""Punti dell'impianto freni: attacchi di pompa e centralina ABS, percorsi dei tubi rigidi e dei cavi. Coordinate del gioco, mm."""
from auto import PUNTI, lungo, morbida, punto
from mathutils import Vector

DX, SU, AVANTI = Vector((0, 1, 0)), Vector((-1, 0, 0)), Vector((0, 0, -1))
SERVO = punto("servofreno")          # sulla paratia, asse del servofreno
CORPO_SERVO = 106.0                  # dalla paratia alla flangia della pompa
POMPA = SERVO + AVANTI * CORPO_SERVO
USCITE_POMPA = [POMPA + AVANTI * u + DX * 27.0 for u in (52.0, 104.0)]
ABS = punto("abs")
MEZZI_ABS = (38.0, 48.0, 24.0)
MEZZERIA = PUNTI["mezzeria"]

# --- Depressione ------------------------------------------------------------------------------------------------------
# Valvola di ritegno sulla faccia davanti del servofreno, in alto a destra; il tubo passa sopra il cambio e arriva al polmone.
_fuori = SU * 0.5 + DX * 0.866
SEDE_VALVOLA = SERVO + _fuori * 74.0 + AVANTI * 101.1       # sulla lamiera
ASSE_VALVOLA = (_fuori * 12 + AVANTI * 39).normalized()     # perpendicolare alla lamiera
BECCO_VALVOLA = (_fuori + AVANTI).normalized()
FORO_VALVOLA = 10.5


def linea_depressione():
    """Asse del tubo, dal becco della valvola al polmone. Percorso trovato con strumenti/percorsi_elettrici.py: 20 mm liberi attorno."""
    from motore import ATTACCO_DEPRESSIONE, POSTO, VERSO_DEPRESSIONE as v
    a, c = SEDE_VALVOLA + ASSE_VALVOLA * 9, POSTO + ATTACCO_DEPRESSIONE
    return morbida([a + BECCO_VALVOLA * 18, a + BECCO_VALVOLA * 62, (-485, -793, 116), (-470, -735, 86), (-468, -612, 58), c + v * 62, c + v * 22.5], 32.0, 5.0)


POST = punto("posteriore")


def porta_abs(i, dietro):
    """i = 0..2 da sinistra a destra; dietro = fila verso la paratia."""
    return ABS + Vector((-MEZZI_ABS[0], 30.0 * (i - 1), 11.0 if dietro else -11.0))


def specchio(p):
    return Vector((p[0], 2 * MEZZERIA - p[1], p[2]))


def _s(v):
    return Vector((v[0], -v[1], v[2]))


# Attacchi dei flessibili sulla scocca: bocca del tubo e verso in cui prosegue il tubo rigido.
ANT_DX, V_ANT_DX = punto("scocca_tubo_ant"), punto("scocca_tubo_ant_verso").normalized()
ANT_SX, V_ANT_SX = specchio(ANT_DX), _s(V_ANT_DX)
POST_DX, V_POST_DX = punto("tubo_post_scocca") + POST, punto("tubo_post_scocca_verso").normalized()
POST_SX, V_POST_SX = specchio(POST_DX), _s(V_POST_DX)
# Davanti il raccordo con 60 mm di tubo e' gia' un pezzo a parte: qui il tubo comincia dove finisce lui.
SPEZZONE = 60.05 - 9.1


def linee():
    """{nome: (punti, bocche)}: bocche = [(punto, verso)] dei raccordi di questo tubo."""
    def esce(p, v, d=30.0):
        return [lungo(p, v, 0.2 - 9.1), lungo(p, v, d)]
    a0, a1, f0, f1, d0, d1 = porta_abs(0, False), porta_abs(1, False), porta_abs(0, True), porta_abs(2, True), porta_abs(1, True), porta_abs(2, False)
    u0, u1 = USCITE_POMPA
    out = {}
    # Girano attorno alla batteria, che sta sopra il cambio: di fianco a destra, poi davanti, fino al gruppo ABS.
    out["mandata_a"] = (esce(u1, DX, 32) + [(-438, -776, 80), (-438, -776, -176), (-415, -1010, -200), (-415, a1.y, a1.z)] + esce(a1, SU, 32)[::-1], [(u1, DX), (a1, SU)])
    out["mandata_b"] = (esce(u0, DX, 44) + [(-456, -776, 95), (-456, -776, -176), (-460, -1010, -190), (-460, a0.y, a0.z)] + esce(a0, SU, 32)[::-1], [(u0, DX), (a0, SU)])
    q = lungo(ANT_SX, V_ANT_SX, SPEZZONE)
    out["ant_sx"] = (esce(f0, SU, 40) + [(-425, -1085, -40), (-425, -1085, 105), lungo(q, V_ANT_SX, 40), q], [(f0, SU)])
    q = lungo(ANT_DX, V_ANT_DX, SPEZZONE)
    out["ant_dx"] = (esce(d1, SU, 60) + [(-622, d1.y, d1.z), (-622, -1030, 180), (-622, -1030, 285), (-622, -330, 285), (-420, -270, 200), lungo(q, V_ANT_DX, 40), q], [(d1, SU)])
    giu, z0, z1 = 25.0, 285.0, 1770.0
    out["post_sx"] = (esce(d0, SU, 70) + [(-455, -1060, 60), (-455, -1099, z0), (giu, -1099, z0), (giu, -1099, z1), (-150, POST_SX.y + 72, z1 + 40), (-150, POST_SX.y + 72, z1 + 215)] + esce(POST_SX, V_POST_SX, 34)[::-1], [(d0, SU), (POST_SX, V_POST_SX)])
    # Il destro attraversa davanti al serbatoio della benzina e gli passa di fianco, sotto il bocchettone.
    out["post_dx"] = (esce(f1, SU, 82) + [(-470, -1045, 60), (-470, -1085, z0 + 14), (giu, -1085, z0 + 14), (giu, -1085, 1545), (-40, -1040, 1572), (-40, POST_DX.y - 72, 1572), (-40, POST_DX.y - 72, 1880), (-150, POST_DX.y - 72, 1965), (-150, POST_DX.y - 72, z1 + 215)] + esce(POST_DX, V_POST_DX, 34)[::-1], [(f1, SU), (POST_DX, V_POST_DX)])
    return {k: (morbida(p, 22.0), b) for k, (p, b) in out.items()}


# --- Freno a mano -----------------------------------------------------------------------------------------------------
PERNO_LEVA = punto("leva_perno")
ATTACCO_LEVA = PERNO_LEVA + Vector((45.0, 0, 4.0))       # il tirante, sotto il perno
BILANCIERE = ATTACCO_LEVA + Vector((0, 0, 78.0))
SCARTO = 20.0                                            # dal centro del bilanciere a ogni cavo


def fine_nel_freno(lato):
    """Dove il pezzo `cavo_freno_mano_post` esce dal piatto, e la direzione. lato = 1 destra, -1 sinistra."""
    from cavo_freno_mano_post import linea
    p = [Vector((x, z, -y)) for x, y, z in linea()]
    dentro = sum((b_ - a).length for a, b_ in zip(p[:-6], p[1:-6]))  # fune scoperta, dentro il freno
    coperto = sum((b_ - a).length for a, b_ in zip(p[-7:], p[-6:]))
    v = (p[-1] - p[-2]).normalized()
    s = p[-1] + v * (p[-1] - p[-2]).length + POST
    return (s, v, dentro, coperto + (p[-1] - p[-2]).length) if lato > 0 else (specchio(s), _s(v), dentro, coperto + (p[-1] - p[-2]).length)


# Fascette dei due tubi che corrono sotto il pianale verso le ruote dietro: z di ognuna.
FASCETTE_TUBI = (470.0, 760.0, 1050.0, 1340.0)


def fascette():
    """(centro tra i due tubi, mezza distanza, faccia bassa del pianale)"""
    from scocca import SU_DAVANTI, quote as q
    l = linee()
    y = [next(p.y for p in l[n][0] if p.z > 330) for n in ("post_dx", "post_sx")]
    x = next(p.x for p in l["post_dx"][0] if p.z > 330)
    return Vector((x, sum(y) / 2, 0)), abs(y[0] - y[1]) / 2, SU_DAVANTI - q("pianale")["spessore"]


def cavo(lato, totale, guaina):
    """Linea della guaina dal freno alla scocca e punto dove si aggancia la fune. Le lunghezze sono quelle di catalogo."""
    from auto import lunghezza
    s, v, dentro, coperto = fine_nel_freno(lato)
    aggancio = BILANCIERE + Vector((0, SCARTO * lato, -12.1))  # il fermacavo spinge sulla faccia davanti
    fermo = aggancio + Vector((0, 0, totale - guaina - dentro))
    y = lambda d: s.y - lato * d  # noqa: E731

    def linea(pancia):
        return morbida([s, s + v * 22, (-10, y(62), s.z - 70), (-60, y(92), s.z - 170), (-102, y(118), s.z - 262), (-98, y(185), s.z - 330), (6, y(250), s.z - 420 + pancia * 0.4),
                        (22, y(470) + lato * pancia, s.z - 560 + pancia), (fermo.x, fermo.y, fermo.z + 90), fermo], 70.0, 8.0)
    basso, alto = -200.0, 260.0
    for _ in range(40):
        m = (basso + alto) / 2
        basso, alto = (m, alto) if lunghezza(linea(m)) < guaina - coperto else (basso, m)
    return linea(m), fermo, aggancio
