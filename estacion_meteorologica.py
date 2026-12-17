"""
Consulta la previsión semanal de varias ciudades mediante Open-Meteo.
"""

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


def normalizar_ciudades(texto):
    """
    Limpia los nombres de las ciudades.

    Recibe texto separado por comas y devuelve una lista en minúsculas sin repetidos.
    """
    nombres = []
    for nombre in texto.split(","):
        nombre = nombre.strip().lower()
        if nombre and nombre not in nombres:
            nombres.append(nombre)
    return nombres


def buscar_ciudad(nombre):
    """
    Localiza una ciudad mediante Open-Meteo.

    Recibe su nombre y devuelve el primer resultado o None si no se puede obtener.
    """
    parametros = {"name": nombre, "count": 1, "language": "es"}
    try:
        respuesta = requests.get(URL_GEOCODING, params=parametros, timeout=10)
        if respuesta.status_code == 200:
            resultados = respuesta.json().get("results")
            if resultados:
                return resultados[0]
    except requests.exceptions.RequestException:
        return None
    return None


def descargar_prevision(latitud, longitud):
    """
    Descarga los datos diarios de la previsión semanal.

    Recibe latitud y longitud y devuelve el diccionario de la API o None si falla.
    """
    parametros = {
        "latitude": latitud,
        "longitude": longitud,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "auto",
        "forecast_days": DIAS_PREVISION,
    }
    try:
        respuesta = requests.get(URL_PREVISION, params=parametros, timeout=10)
        if respuesta.status_code == 200:
            return respuesta.json()
    except requests.exceptions.RequestException:
        return None
    return None


def main():
    """
    Pide las ciudades y prepara la consulta.

    No recibe parámetros y devuelve None.
    """
    print("ESTACIÓN METEOROLÓGICA")
    print(f"Previsión de {DIAS_PREVISION} días · Open-Meteo")

    # Unificar los nombres antes de añadir ciudades y comprobar el límite.
    texto = input("\nCiudades adicionales (separadas por comas; Enter para omitir): ")
    adicionales = normalizar_ciudades(texto)
    print(f"Ciudades adicionales limpias: {adicionales}")
    nombres = normalizar_ciudades(",".join(CIUDADES_INICIALES))
    for nombre in adicionales:
        if nombre not in nombres:
            if len(nombres) < MAX_CIUDADES:
                nombres.append(nombre)
            else:
                print(f"AVISO: se omite '{nombre}'; el máximo es {MAX_CIUDADES} ciudades.")
    print(f"Ciudades a consultar: {', '.join(nombres)}")
    return None


if __name__ == "__main__":
    main()
