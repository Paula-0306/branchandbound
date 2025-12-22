from copy import deepcopy


# Definición del problema


ASIGNATURAS = ["EDA", "ED", "CAL", "GEO"]

MEJOR = "aprobable"
MEDIA = "dudosa"
MAL = "suspensa"

DECISIONES = [
    "estudiar_fuerte",
    "estudiar_normal",
    "lol",
    "cafe",
    "procrastinar",
    "fiesta"
]

ESTRES = {
    "estudiar_fuerte": 2,
    "estudiar_normal": 1,
    "lol": 2,
    "cafe": 3,
    "procrastinar": 1,
    "fiesta": 2
}



# Estado del sistema


class Estado:
    def __init__(self, semana, materias, estres=0, cooldown=False):
        self.semana = semana
        self.materias = materias
        self.estres = estres
        self.cooldown = cooldown  # tras estudiar fuerte

    def copy(self):
        return Estado(
            self.semana,
            deepcopy(self.materias),
            self.estres,
            self.cooldown
        )



# Funciones auxiliares


def mejorar(m):
    if m == MAL:
        return MEDIA
    if m == MEDIA:
        return MEJOR
    return MEJOR


def empeorar(m):
    if m == MEJOR:
        return MEDIA
    return MAL


def contar_suspensos_finales(materias):
    return sum(1 for m in materias.values() if m != MEJOR)


def cota_inferior(estado):
    """
    Mínimo número de suspensos inevitables,
    suponiendo decisiones perfectas a partir de aquí.
    """
    semanas = estado.semana
    no_aprobadas = sum(1 for m in estado.materias.values() if m != MEJOR)

    # Máximo de mejoras posibles:
    max_mejoras = semanas * 1 + (1 if semanas > 0 else 0)

    inevitables = max(0, no_aprobadas - max_mejoras)

    # EDA II nunca puede suspenderse
    if estado.materias["EDA"] == MAL:
        return float("inf")

    return inevitables



# Aplicar decisiones


def aplicar_decision(estado, decision):
    nuevo = estado.copy()
    nuevo.semana -= 1
    nuevo.estres += ESTRES[decision]

    if estado.cooldown and decision == "estudiar_fuerte":
        return None  # inválido

    if decision == "estudiar_fuerte":
        for m in ASIGNATURAS:
            if nuevo.materias[m] != MEJOR:
                nuevo.materias[m] = mejorar(nuevo.materias[m])
                break
        for m in ASIGNATURAS:
            if nuevo.materias[m] != MEJOR:
                nuevo.materias[m] = mejorar(nuevo.materias[m])
                break
        nuevo.cooldown = True

    elif decision == "estudiar_normal":
        for m in ASIGNATURAS:
            if nuevo.materias[m] != MEJOR:
                nuevo.materias[m] = mejorar(nuevo.materias[m])
                break
        nuevo.cooldown = False

    elif decision == "fiesta":
        for m in ASIGNATURAS[::-1]:
            nuevo.materias[m] = empeorar(nuevo.materias[m])
            break
        nuevo.cooldown = False

    elif decision == "cafe":
        for m in ASIGNATURAS:
            if nuevo.materias[m] != MEJOR:
                nuevo.materias[m] = mejorar(nuevo.materias[m])
                break
        nuevo.cooldown = False

    else:
        nuevo.cooldown = False

    return nuevo



# Branch and Bound


mejor_solucion = {
    "suspensos": float("inf"),
    "estres": float("inf"),
    "ruta": None
}


def branch_and_bound(estado, ruta):
    global mejor_solucion

    if cota_inferior(estado) >= mejor_solucion["suspensos"]:
        return  # poda

    if estado.semana == 0:
        suspensos = contar_suspensos_finales(estado.materias)

        if estado.materias["EDA"] != MEJOR:
            return

        if (suspensos < mejor_solucion["suspensos"] or
            (suspensos == mejor_solucion["suspensos"] and estado.estres < mejor_solucion["estres"])):
            mejor_solucion = {
                "suspensos": suspensos,
                "estres": estado.estres,
                "ruta": ruta
            }
        return

    for d in DECISIONES:
        nuevo = aplicar_decision(estado, d)
        if nuevo:
            branch_and_bound(nuevo, ruta + [d])


# Estado inicial


estado_inicial = Estado(
    semana=4,
    materias={
        "EDA": MEDIA,
        "ED": MEDIA,
        "CAL": MEDIA,
        "GEO": MEDIA
    }
)

branch_and_bound(estado_inicial, [])


# Resultado


print("MEJOR ESTRATEGIA ENCONTRADA")
print("---------------------------")
print("Suspensos finales:", mejor_solucion["suspensos"])
print("Estrés acumulado:", mejor_solucion["estres"])
print("Decisiones:")
for i, d in enumerate(mejor_solucion["ruta"], 1):
    print(f"  Semana {i}: {d}")
