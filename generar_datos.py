"""
Genera datos SINTÉTICOS (simulados) del embudo de reserva de Linaje Tattoo App.

Salida: linaje_eventos.csv

Cómo leer el archivo:
- Cada fila es UNA VISITA de una sesión a una pantalla (no una sesión completa).
- Una sesión recorre las pantallas en orden y termina cuando la persona abandona.
  Por eso 500 sesiones generan menos de 2.500 filas (5 pasos x 500).
- 'abandono' vale 1 solo en la última fila de una sesión que abandona;
  en cualquier otra fila vale 0.

Los datos no corresponden a usuarios reales: sirven para practicar el método de análisis.
"""

import csv
import random

# Semilla fija: garantiza que cada ejecución genere exactamente el mismo archivo.
random.seed(42)

NUM_SESIONES = 500
DISPOSITIVOS = ["Android", "iOS"]

# Pantallas del flujo de reserva, en orden.
PANTALLAS = [
    "Inicio",
    "Buscar tatuador",
    "Perfil del tatuador",
    "Elegir fecha",
    "Confirmar cita",
]

# Probabilidad PROGRAMADA de abandonar en cada pantalla (en el mismo orden).
# Los porcentajes observados en los datos varían de forma aleatoria alrededor de estos valores.
PROB_ABANDONO = [0.05, 0.20, 0.25, 0.40, 0.10]

ARCHIVO_SALIDA = "linaje_eventos.csv"

with open(ARCHIVO_SALIDA, "w", newline="", encoding="utf-8") as f:
    escritor = csv.writer(f)
    escritor.writerow(
        ["sesion_id", "paso", "pantalla", "dispositivo", "duracion_seg", "abandono"]
    )

    for numero_sesion in range(1, NUM_SESIONES + 1):
        # El dispositivo se asigna al azar, igual para toda la sesión.
        dispositivo = random.choice(DISPOSITIVOS)

        for indice, pantalla in enumerate(PANTALLAS):
            # Tiempo en la pantalla, al azar entre 5 y 90 segundos (igual para todas).
            duracion = random.randint(5, 90)
            abandona = random.random() < PROB_ABANDONO[indice]

            escritor.writerow(
                [
                    f"S{numero_sesion:04d}",
                    indice + 1,
                    pantalla,
                    dispositivo,
                    duracion,
                    int(abandona),
                ]
            )

            # Si abandona, la sesión termina en esta pantalla.
            if abandona:
                break

print(f"Archivo generado: {ARCHIVO_SALIDA}")
