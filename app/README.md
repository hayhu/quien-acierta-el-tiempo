# ¿Quién acierta el tiempo?

App divulgativa que compara qué modelo meteorológico acierta más en 27 ciudades de España
a 1, 3, 5 y 7 días de antelación.

## Cómo funciona

1. **Previsiones pasadas**: [Open-Meteo Previous Runs API](https://open-meteo.com/en/docs/previous-runs-api)
   guarda lo que cada modelo predijo 1–7 días antes para cada hora.
2. **Lo que pasó**: reanálisis ERA5 (vía Open-Meteo). Pendiente: estaciones de AEMET OpenData.
3. **Puntuación**: error medio de máxima y mínima, acierto de lluvia sí/no (≥ 1 mm), detección y falsas alarmas,
   comparado con "hará como hoy" (persistencia). Mismos días para todos los modelos en cada comparación.

## Carpetas

- `pipeline/config.py`: puntos, modelos y plazos.
- `pipeline/fetch.py`: descarga (`backfill` = histórico desde 2025-03-01, reanudable; `update` = últimos 21 días + previsión de hoy).
- `pipeline/build.py`: calcula las puntuaciones y escribe `web/data/`.
- `pipeline/actualizar.py`: lo que hay que ejecutar cada día (update + build).
- `pipeline/geo.py`: contornos del mapa (Natural Earth 1:50m vía world-atlas).
- `data/store/`: valores diarios acumulados por punto. `data/runs/`: previsión a 10 días guardada cada día
  (servirá para verificar los plazos de 8–10 días).
- `web/`: la app (index.html + app.js + data/).

## Uso

```powershell
cd D:\codexprojects\meteo\app\pipeline
python fetch.py backfill   # una vez (tarda ~1,5 h para respetar los límites gratuitos)
python actualizar.py       # cada día
python -m http.server 8765 --directory ..\web   # ver la app en http://localhost:8765
```

## Límites de la API gratuita de Open-Meteo

10.000 llamadas/día, 5.000/hora y 600/minuto, ponderadas por nº de variables y semanas pedidas.
Un punto con 6 modelos × 4 plazos × 2 variables y casi 2 años "pesa" ~225 llamadas. La actualización diaria pesa ~150 en total.
Uso no comercial.
