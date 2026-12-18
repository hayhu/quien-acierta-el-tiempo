# Meteo: ¿qué modelo acierta más el tiempo en España?

Proyecto personal para comparar el acierto de los modelos meteorológicos (ECMWF IFS, ECMWF AIFS, GFS, ICON, UKMO y GEM)
a 1, 3, 5 y 7 días en 27 ciudades de España.

- `estudio/`: análisis inicial (qué existe, qué datos hay) y piloto con 10 ciudades.
- `piloto/`: scripts y resultados del piloto.
- `app/`: la app «¿Quién acierta el tiempo?»: descarga de datos, cálculo de puntuaciones y web. Ver [app/README.md](app/README.md).

Datos: [Open-Meteo](https://open-meteo.com/) (previsiones pasadas y reanálisis ERA5 de Copernicus), uso no comercial. Mapa: Natural Earth.
Hecho con Claude Code el 18-12-2026.
