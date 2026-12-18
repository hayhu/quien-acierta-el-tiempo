"""Configuración común: puntos, modelos y plazos."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = os.path.join(ROOT, "data", "store")      # datos diarios por punto (se van acumulando)
RUNS = os.path.join(ROOT, "data", "runs")        # previsión completa guardada cada día (para 8-10 días en el futuro)
WEB_DATA = os.path.join(ROOT, "web", "data")     # lo que lee la web

START = "2025-03-01"   # desde aquí hay archivo de todos los modelos (la AIFS empieza a principios de 2025)
LEADS = [1, 3, 5, 7]

MODELS = [
    # id Open-Meteo, nombre corto, país, tipo, resolución aprox., plazo máx. archivado (días)
    dict(id="ecmwf_ifs025", name="ECMWF IFS", who="Centro Europeo (ECMWF)", kind="física", res="25 km", maxlead=7),
    dict(id="ecmwf_aifs025_single", name="ECMWF AIFS", who="Centro Europeo (ECMWF)", kind="inteligencia artificial", res="25 km", maxlead=7),
    dict(id="gfs_global", name="GFS", who="Estados Unidos (NOAA)", kind="física", res="25 km", maxlead=7),
    dict(id="icon_global", name="ICON", who="Alemania (DWD)", kind="física", res="13 km", maxlead=6),
    dict(id="ukmo_global_deterministic_10km", name="UKMO", who="Reino Unido (Met Office)", kind="física", res="10 km", maxlead=6),
    dict(id="gem_global", name="GEM", who="Canadá (ECCC)", kind="física", res="15 km", maxlead=7),
]

# id, nombre, lat, lon, zona, zona horaria
POINTS = [
    ("madrid", "Madrid", 40.41, -3.70, "Meseta", "Europe/Madrid"),
    ("valladolid", "Valladolid", 41.65, -4.72, "Meseta", "Europe/Madrid"),
    ("salamanca", "Salamanca", 40.96, -5.66, "Meseta", "Europe/Madrid"),
    ("burgos", "Burgos", 42.34, -3.70, "Meseta", "Europe/Madrid"),
    ("albacete", "Albacete", 38.99, -1.86, "Meseta", "Europe/Madrid"),
    ("barcelona", "Barcelona", 41.39, 2.17, "Mediterráneo", "Europe/Madrid"),
    ("valencia", "Valencia", 39.47, -0.38, "Mediterráneo", "Europe/Madrid"),
    ("alicante", "Alicante", 38.35, -0.48, "Mediterráneo", "Europe/Madrid"),
    ("murcia", "Murcia", 37.98, -1.13, "Mediterráneo", "Europe/Madrid"),
    ("almeria", "Almería", 36.84, -2.46, "Mediterráneo", "Europe/Madrid"),
    ("malaga", "Málaga", 36.72, -4.42, "Mediterráneo", "Europe/Madrid"),
    ("bilbao", "Bilbao", 43.26, -2.93, "Cantábrico", "Europe/Madrid"),
    ("santander", "Santander", 43.46, -3.80, "Cantábrico", "Europe/Madrid"),
    ("oviedo", "Oviedo", 43.36, -5.85, "Cantábrico", "Europe/Madrid"),
    ("coruna", "A Coruña", 43.36, -8.41, "Cantábrico", "Europe/Madrid"),
    ("sevilla", "Sevilla", 37.39, -5.98, "Sur interior", "Europe/Madrid"),
    ("cordoba", "Córdoba", 37.88, -4.78, "Sur interior", "Europe/Madrid"),
    ("granada", "Granada", 37.18, -3.60, "Sur interior", "Europe/Madrid"),
    ("badajoz", "Badajoz", 38.88, -6.97, "Sur interior", "Europe/Madrid"),
    ("zaragoza", "Zaragoza", 41.65, -0.88, "Valle del Ebro", "Europe/Madrid"),
    ("lleida", "Lleida", 41.62, 0.62, "Valle del Ebro", "Europe/Madrid"),
    ("pamplona", "Pamplona", 42.81, -1.64, "Valle del Ebro", "Europe/Madrid"),
    ("navacerrada", "Navacerrada", 40.78, -4.01, "Montaña", "Europe/Madrid"),
    ("teruel", "Teruel", 40.34, -1.11, "Montaña", "Europe/Madrid"),
    ("palma", "Palma", 39.57, 2.65, "Islas", "Europe/Madrid"),
    ("laspalmas", "Las Palmas", 28.10, -15.41, "Islas", "Atlantic/Canary"),
    ("tenerife", "S. C. de Tenerife", 28.46, -16.25, "Islas", "Atlantic/Canary"),
]
