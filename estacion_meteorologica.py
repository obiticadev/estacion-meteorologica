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


def formatear_fecha(fecha_iso):
    """
    Cambia el orden de los componentes de una fecha.

    Recibe una cadena año-mes-día y devuelve la cadena día/mes/año.
    """
    anio, mes, dia = fecha_iso.split("-")
    return dia + "/" + mes + "/" + anio


def construir_ficha(ciudad, prevision):
    """
    Transforma los diccionarios de ciudad y previsión en una ficha propia.

    Devuelve la ficha con sus días o None si faltan datos de la previsión.
    """
    datos = prevision.get("daily") or {}
    fechas = datos.get("time") or []
    if not fechas:
        return None

    # Las listas deben tener un valor por fecha antes de recorrerlas por índice.
    for clave in [
        "weather_code", "temperature_2m_max", "temperature_2m_min", "precipitation_sum"
    ]:
        valores = datos.get(clave) or []
        if len(valores) != len(fechas) or None in valores:
            return None

    dias = []
    for i in range(len(fechas)):
        dia = {
            "fecha": formatear_fecha(fechas[i]),
            "tmax": datos["temperature_2m_max"][i],
            "tmin": datos["temperature_2m_min"][i],
            "lluvia": datos["precipitation_sum"][i],
            "tiempo": DESCRIPCION_TIEMPO.get(datos["weather_code"][i], "Sin descripción"),
        }
        dias.append(dia)

    return {
        "nombre": ciudad["name"],
        "pais": ciudad.get("country", "Desconocido"),
        "region": ciudad.get("admin1", ""),
        "coordenadas": (round(ciudad["latitude"], 2), round(ciudad["longitude"], 2)),
        "dias": dias,
    }


def main():
    """
    Pide las ciudades y reúne las fichas de sus previsiones.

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

    # Consultar cada ciudad una sola vez y conservar también los nombres fallidos.
    ciudades = []
    no_encontradas = []
    for nombre in nombres:
        ciudad = buscar_ciudad(nombre)
        ficha = None
        if ciudad is not None:
            prevision = descargar_prevision(ciudad["latitude"], ciudad["longitude"])
            if prevision is not None:
                ficha = construir_ficha(ciudad, prevision)
        if ficha is None:
            no_encontradas.append(nombre)
            print(f"AVISO: no se ha podido obtener la previsión de '{nombre}'.")
        else:
            ciudades.append(ficha)

    if not ciudades:
        print("ERROR: no se ha obtenido ninguna ciudad. Comprueba la conexión e inténtalo de nuevo.")
        return None

    print(f"\nObtenidas: {len(ciudades)} | No encontradas: {no_encontradas}")
    for ficha in ciudades:
        print(f"{ficha['nombre']}: {len(ficha['dias'])} días de previsión.")
    return None


if __name__ == "__main__":
    main()
