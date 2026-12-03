import csv
import random

# Semilla para garantizar reproducibilidad
random.seed(42)

pantallas = [
    "Inicio",
    "Buscar tatuador",
    "Perfil del tatuador",
    "Elegir fecha",
    "Confirmar cita"
]
prob_abandono = [0.05, 0.20, 0.25, 0.40, 0.10]

with open("linaje_eventos.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["sesion_id", "paso", "pantalla", "dispositivo", "duracion_seg", "abandono"])

    for s in range(1, 501):
        dispositivo = random.choice(["Android", "iOS"])
        for i, pantalla in enumerate(pantallas):
            duracion = random.randint(5, 90)
            abandona = random.random() < prob_abandono[i]
            writer.writerow([f"S{s:04d}", i + 1, pantalla, dispositivo, duracion, int(abandona)])
            if abandona:
                break
