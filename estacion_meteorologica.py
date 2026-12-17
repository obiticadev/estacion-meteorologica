"""Consulta la previsión semanal de varias ciudades mediante Open-Meteo."""

import requests
import matplotlib.pyplot as plt


# Servicios y datos de partida de la previsión.
URL_GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"
URL_PREVISION = "https://api.open-meteo.com/v1/forecast"
CIUDADES_INICIALES = [
    "Santiago de Compostela",
    "Madrid",
    "Barcelona",
    "Sevilla",
    "Bilbao",
]
DIAS_PREVISION = 7
MAX_CIUDADES = 8
DESCRIPCION_TIEMPO = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nuboso",
    3: "Nublado",
    45: "Niebla",
    51: "Llovizna",
    61: "Lluvia débil",
    63: "Lluvia moderada",
    65: "Lluvia fuerte",
    80: "Chubascos",
    95: "Tormenta",
}


def main():
    """Inicia el programa sin recibir parámetros; devuelve None."""
    print("ESTACIÓN METEOROLÓGICA")
    print(f"Previsión de {DIAS_PREVISION} días · Open-Meteo")
    return None


if __name__ == "__main__":
    main()
