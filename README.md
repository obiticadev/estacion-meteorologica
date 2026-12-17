# Estación meteorológica

Programa de consola en Python que consulta la previsión de siete días de varias ciudades con [Open-Meteo](https://open-meteo.com/). Muestra un ranking por temperatura media, resúmenes de lluvia y dos gráficos con matplotlib.

## Instalación

Necesitas Python con pip, conexión a internet y un entorno gráfico para abrir las ventanas. Probado con Python 3.14.8.

```bash
git clone https://github.com/obiticadev/estacion-meteorologica.git
cd estacion-meteorologica
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

En Windows, crea el entorno con `py -m venv .venv` y actívalo en PowerShell con `.\.venv\Scripts\Activate.ps1`.

El programa solo importa `requests` y `matplotlib`. `requirements.txt` se ha generado con `pip freeze` e incluye las dependencias que ambas instalan automáticamente.

### Ventanas de matplotlib en Linux

Hace falta un backend gráfico disponible. Para utilizar el habitual basado en Tk, Python debe tener soporte para tkinter. En Arch Linux/Omarchy, si falta la biblioteca Tk:

```bash
sudo pacman -S tk
```

No se instala desde pip ni forma parte de `requirements.txt`. En un entorno sin interfaz gráfica pueden guardarse los PNG, pero no abrirse sus ventanas.

## Uso

Con el entorno activado:

```bash
python estacion_meteorologica.py
```

1. Pulsa Enter para consultar Santiago de Compostela, Madrid, Barcelona, Sevilla y Bilbao, o añade nombres separados por comas.
2. Se limpian espacios, mayúsculas y nombres repetidos. El máximo es de ocho ciudades en total. Las adicionales que excedan ese límite se omiten con un aviso.
3. El programa consulta cada ciudad y muestra su posición, temperatura media, extremos semanales y lluvia acumulada.
4. Escribe un fragmento del tiempo, como `NUBO`, para buscar días en la ciudad más cálida. Enter muestra todos sus días.
5. Después del resumen se guardan y muestran los dos gráficos. Cierra ambas ventanas para terminar.

Los archivos se generan en la carpeta desde la que ejecutes el programa:

- `comparativa.png`: temperaturas medias ordenadas de mayor a menor.
- `detalle_<nombre>.png`: máximas, mínimas y lluvia diaria de la ciudad más cálida.

Una nueva ejecución sobrescribe las imágenes con el mismo nombre. Si una ciudad falla, se avisa y se continúa con las demás. Si no se obtiene ninguna, el programa termina sin calcular el ranking ni generar gráficos.

## Pruebas

Las entradas y salidas completas están en [docs/pruebas.txt](docs/pruebas.txt). Los valores dependen del momento de la consulta.

| Caso | Entrada de ciudades | Resultado comprobado |
| --- | --- | --- |
| Normal | Enter | Cinco ciudades, informe y dos PNG. |
| Con ruido | `  Sevilla , MADRID,, A Coruña , ciudadinventada` | Seis ciudades, sin repetir Madrid ni Sevilla, y aviso de ciudad inexistente. |
| Sin red | Enter | Avisos, mensaje `ERROR:` y salida normal sin generar gráficos. |

La prueba sin red se realizó aislando el proceso con `unshare -Urn`, sin desconectar el equipo. Las pruebas gráficas usaron el backend Agg para guardar y revisar las imágenes, comprobando la llamada final a `show()` sin abrir ventanas. En el equipo de prueba falta Tk, por lo que queda pendiente comprobar las ventanas con esa dependencia instalada. Para el vídeo, repetir también el caso sin conexión desactivando la conexión del equipo, como pide el enunciado.

Estas imágenes corresponden a la ejecución normal del 17/12/2026:

![Temperatura media de las cinco ciudades](docs/img/comparativa.png)

![Temperaturas y lluvia de Sevilla](docs/img/detalle_Sevilla.png)

## Datos

Se utilizan los servicios de [localización](https://open-meteo.com/en/docs/geocoding-api) y [previsión](https://open-meteo.com/en/docs) de Open-Meteo, sin clave de acceso y para uso no comercial. Cada ejecución solicita una localización y, si tiene éxito, una previsión por ciudad. Los códigos del tiempo no reconocidos se muestran como `Sin descripción`.
