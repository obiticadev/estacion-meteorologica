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


def temperatura_media(ficha):
    """
    Calcula la media semanal de las temperaturas medias diarias.

    Recibe una ficha con días y devuelve la media redondeada a un decimal.
    """
    total = 0
    for dia in ficha["dias"]:
        total += (dia["tmax"] + dia["tmin"]) / 2
    return round(total / len(ficha["dias"]), 1)


def extremos_semana(ficha):
    """
    Busca los extremos de temperatura de la semana.

    Recibe una ficha con días y devuelve la tupla (mínima, máxima).
    """
    minima = ficha["dias"][0]["tmin"]
    maxima = ficha["dias"][0]["tmax"]
    for dia in ficha["dias"]:
        if dia["tmin"] < minima:
            minima = dia["tmin"]
        if dia["tmax"] > maxima:
            maxima = dia["tmax"]
    return minima, maxima


def lluvia_total(ficha):
    """
    Suma la lluvia de la semana.

    Recibe una ficha y devuelve los milímetros acumulados con un decimal.
    """
    total = 0
    for dia in ficha["dias"]:
        total += dia["lluvia"]
    return round(total, 1)


def dia_mas_lluvioso(ficha):
    """
    Busca el día con más lluvia de una ficha con días.

    Devuelve la tupla (fecha, lluvia). En caso de empate, conserva el primer día.
    """
    mas_lluvioso = ficha["dias"][0]
    for dia in ficha["dias"]:
        if dia["lluvia"] > mas_lluvioso["lluvia"]:
            mas_lluvioso = dia
    return mas_lluvioso["fecha"], round(mas_lluvioso["lluvia"], 1)


def agrupar_por_tiempo(ficha):
    """
    Agrupa las fechas de una ficha según la descripción del tiempo.

    Devuelve un diccionario con una lista de fechas para cada descripción.
    """
    grupos = {}
    for dia in ficha["dias"]:
        descripcion = dia["tiempo"]
        if descripcion not in grupos:
            grupos[descripcion] = []
        grupos[descripcion].append(dia["fecha"])
    return grupos


def ranking(ciudades):
    """
    Ordena las fichas recibidas de mayor a menor temperatura media.

    Devuelve una lista nueva y deja intacta la lista original.
    """
    return sorted(ciudades, key=temperatura_media, reverse=True)


def buscar_dias(ficha, texto):
    """
    Busca un fragmento en las descripciones del tiempo de una ficha.

    Recibe la ficha y el texto y devuelve (hay_resultados, lista_de_dias).
    La búsqueda ignora mayúsculas y un texto vacío encuentra todos los días.
    """
    resultados = []
    texto = texto.strip().lower()
    for dia in ficha["dias"]:
        if texto in dia["tiempo"].lower():
            resultados.append(dia)
    return len(resultados) > 0, resultados


def mostrar_ranking(ordenadas):
    """
    Muestra las fichas recibidas en el orden de su ranking.

    Recibe la lista ordenada e imprime sus cálculos semanales. Devuelve None.
    """
    print("\nRANKING POR TEMPERATURA MEDIA DE LA SEMANA")
    print("-" * 96)
    for i in range(len(ordenadas)):
        ficha = ordenadas[i]
        minima, maxima = extremos_semana(ficha)
        posicion = str(i + 1) + ". "
        nombre = ficha["nombre"].ljust(25)
        media = str(temperatura_media(ficha)).rjust(5)
        minima = str(minima).rjust(5)
        maxima = str(maxima).rjust(5)
        lluvia = str(lluvia_total(ficha)).rjust(5)
        print(f"{posicion}{nombre} media {media} °C | mín {minima} | máx {maxima} | lluvia {lluvia} mm")
    return None


def mostrar_resumen(ordenadas, no_encontradas):
    """
    Muestra las ciudades destacadas y la agrupación del tiempo de la más cálida.

    Recibe el ranking no vacío y los nombres fallidos. Devuelve None.
    """
    calida = ordenadas[0]
    fria = ordenadas[-1]
    lluviosa = ordenadas[0]
    for ficha in ordenadas:
        if lluvia_total(ficha) > lluvia_total(lluviosa):
            lluviosa = ficha
    fecha, lluvia = dia_mas_lluvioso(lluviosa)

    print("\nRESUMEN")
    print(f"Obtenidas: {len(ordenadas)} | No encontradas: {no_encontradas}")
    print(f"Más cálida: {calida['nombre']} ({temperatura_media(calida)} °C)")
    print(f"Más fría: {fria['nombre']} ({temperatura_media(fria)} °C)")
    print(f"Más lluviosa: {lluviosa['nombre']} ({lluvia_total(lluviosa)} mm)")
    print(f"Día más lluvioso en {lluviosa['nombre']}: {fecha} ({lluvia} mm)")

    print(f"\nTIEMPO DURANTE LA SEMANA EN {calida['nombre'].upper()}")
    grupos = agrupar_por_tiempo(calida)
    for descripcion in grupos:
        print(f"{descripcion}: {', '.join(grupos[descripcion])}")
    return None


def color_temperatura(temperatura):
    """
    Elige un color según una temperatura recibida en grados Celsius.

    Devuelve un nombre de color reconocido por matplotlib.
    """
    if temperatura >= 30:
        return "red"
    elif temperatura >= 20:
        return "orange"
    elif temperatura >= 10:
        return "green"
    else:
        return "deepskyblue"


def grafico_comparativo(ciudades):
    """
    Prepara el gráfico de barras con la temperatura media de cada ciudad.

    Recibe las fichas y guarda comparativa.png sin mostrar ventanas. Devuelve None.
    """
    nombres = []
    medias = []
    colores = []
    for ficha in ranking(ciudades):
        media = temperatura_media(ficha)
        nombres.append(ficha["nombre"])
        medias.append(media)
        colores.append(color_temperatura(media))

    plt.figure(figsize=(10, 6))
    plt.bar(nombres, medias, color=colores, width=0.6)
    plt.title("Temperatura media de la semana", loc="left", fontweight="bold", pad=18)
    plt.ylabel("Temperatura media (°C)")
    plt.xticks(rotation=20, ha="right")
    plt.grid(axis="y", alpha=0.2)
    plt.gca().set_axisbelow(True)
    plt.tight_layout()
    plt.savefig("comparativa.png", dpi=150)
    return None


def grafico_detalle(ficha):
    """
    Prepara las temperaturas y la lluvia diaria de una ciudad.

    Recibe una ficha y guarda detalle_<nombre>.png sin mostrar ventanas.
    Devuelve None.
    """
    fechas = []
    maximas = []
    minimas = []
    lluvia = []
    for dia in ficha["dias"]:
        fechas.append(dia["fecha"][:5])
        maximas.append(dia["tmax"])
        minimas.append(dia["tmin"])
        lluvia.append(dia["lluvia"])

    # Compartir las fechas y separar las escalas de temperatura y precipitación.
    figura, eje_temperatura = plt.subplots(figsize=(10, 6))
    eje_temperatura.plot(fechas, maximas, color="red", marker="o", label="Máxima")
    eje_temperatura.plot(fechas, minimas, color="blue", marker="o", label="Mínima")
    eje_temperatura.set_ylabel("Temperatura (°C)")
    eje_temperatura.margins(y=0.25)
    eje_temperatura.grid(axis="y", alpha=0.2)
    eje_temperatura.set_axisbelow(True)
    eje_temperatura.legend(loc="upper left")

    eje_lluvia = eje_temperatura.twinx()
    eje_lluvia.bar(fechas, lluvia, color="deepskyblue", alpha=0.3, label="Lluvia")
    eje_lluvia.set_ylabel("Lluvia (mm)")
    eje_lluvia.set_ylim(bottom=0)
    eje_lluvia.legend(loc="upper right")

    latitud, longitud = ficha["coordenadas"]
    ubicacion = ficha["pais"]
    if ficha["region"]:
        ubicacion = ficha["region"] + ", " + ubicacion
    eje_temperatura.set_title(
        f"Previsión semanal de {ficha['nombre']}\n{ubicacion} · {latitud}, {longitud}",
        loc="left", fontweight="bold", pad=18,
    )
    figura.tight_layout()
    plt.savefig(f"detalle_{ficha['nombre']}.png", dpi=150)
    return None


def main():
    """
    Consulta las ciudades y coordina el informe de sus previsiones.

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

    # Presentar los cálculos y buscar sobre la ciudad que encabeza el ranking.
    ordenadas = ranking(ciudades)
    mostrar_ranking(ordenadas)
    calida = ordenadas[0]
    texto = input(f"\nBuscar tiempo en {calida['nombre']} (Enter para ver todos los días): ").strip()
    hay_resultados, dias = buscar_dias(calida, texto)
    if hay_resultados:
        fechas = []
        for dia in dias:
            fechas.append(dia["fecha"])
        print(f"Búsqueda «{texto}» en {calida['nombre']}: {len(dias)} día(s) → {', '.join(fechas)}")
    else:
        print(f"AVISO: no hay días que coincidan con «{texto}» en {calida['nombre']}.")
    mostrar_resumen(ordenadas, no_encontradas)

    # Guardar las figuras antes de abrir sus ventanas, después del informe.
    grafico_comparativo(ciudades)
    grafico_detalle(calida)
    print(f"\nGráficos guardados: comparativa.png y detalle_{calida['nombre']}.png.")
    plt.show()
    return None


if __name__ == "__main__":
    main()
