# Post de LinkedIn — ¿Quién acierta el tiempo?

> Publicado en LinkedIn el 18-12-2026 hacia las 16:05: https://www.linkedin.com/feed/update/urn:li:activity:7539706831514931201/
> Vídeo subido: `video/renders/quien-acierta-el-tiempo_linkedin.mp4` (el mismo, recomprimido a 6,8 MB). Texto tal cual, sin negritas.
> Con enlace al repositorio público (código, datos y vídeo; la música y los efectos de HeyGen no se incluyen).
> Cifras comprobadas en `app/web/data/summary.json`, generado el 18-12-2026.

---

A la una y siete, en la pausa del pincho de tortilla, salió la pregunta de siempre: ¿qué modelo meteorológico acierta más? A las tres menos cinco ya tenía la respuesta en una app.

Sigo los modelos como aficionado: el GFS, el europeo, el británico… Nunca había visto una comparación sencilla de cuál acierta de verdad en cada ciudad. Así que se lo encargué a Claude Code.

🌦️ Qué es un modelo
• Es un programa que simula la atmósfera en un superordenador. Divide el planeta en cuadrados de 10 a 25 km y calcula qué tiempo hará en cada uno.
• Los grandes son el europeo (ECMWF) y su versión con inteligencia artificial (AIFS), el americano GFS, el alemán ICON, el británico UKMO y el canadiense GEM.

⚙️ Cómo se hizo
• Primero investigó si ya existía algo así para España, ciudad por ciudad. No lo encontró.
• Después encontró un archivo abierto (Open-Meteo) con lo que dijo cada modelo hasta 7 días antes. Lo comparó con lo que pasó de verdad, según el reanálisis ERA5 de Copernicus.
• Empezó con un piloto de 10 ciudades. Luego hizo la app: 27 ciudades y 6 modelos, desde marzo de 2025.
• La app tiene:
  – una carrera entre modelos;
  – un mapa con el ganador de cada ciudad;
  – una «máquina del tiempo» para ver qué decía cada modelo cualquier día;
  – una vista mes a mes;
  – los episodios extremos.
• Se actualiza sola cada mañana con una tarea programada en mi PC.

📊 Lo que sale con la temperatura máxima
• A 1 día, todos aciertan parecido: entre 1,3 y 1,5 °C de error medio.
• A 7 días gana la inteligencia artificial del centro europeo (AIFS): falla 2,0 °C de media y es la mejor en 21 de las 27 ciudades.
• Decir «hará como hoy» falla 3,3 °C a 7 días. Esa es la vara de medir: el modelo que no la supera no aporta.
• Un ejemplo real: siete días antes del 9 de abril, el europeo clásico daba 17 °C y lluvia en Madrid. Hizo 25,6 °C y sol.

⚠️ Con cautela: la «verdad» es el reanálisis ERA5, que hace el propio centro europeo y puede favorecer a sus modelos. El siguiente paso es comparar con las estaciones de AEMET.

🎬 El vídeo
También lo ha hecho Claude:
• el guion;
• los gráficos, con los datos reales;
• la voz sintética, la misma del vídeo de esta mañana, hecha con VozPropia;
• la música, los efectos y el montaje, con HyperFrames.

⏱️ La app, unas dos horas. El vídeo, unos 35 minutos. Datos: 0 €, todos abiertos. Yo no he escrito ni una línea de código.

💡 Lo que me llevo
1. La pregunta de un aficionado puede acabar en una herramienta en lo que dura una sobremesa.
2. Antes de construir, investigar: lo primero que hizo Claude fue comprobar si ya existía.
3. Gracias a los datos abiertos (Open-Meteo, Copernicus, Natural Earth), todo esto no cuesta ni un euro.

🔗 El código y los datos están en abierto: https://github.com/hayhu/quien-acierta-el-tiempo

#IA #ClaudeCode #Meteorología #DatosAbiertos #ECMWF #Copernicus #Divulgación

---

## Comprobación de cifras

| Dato | Fuente |
|---|---|
| Petición a las 13:07; app completa a las 14:56 | Inicio de la sesión (12:07:58Z) y hora de la versión de la app con 27 ciudades |
| 27 ciudades, 6 modelos, desde el 6-3-2025 | `summary.json` → points, models, period (2025-03-06 a 2026-12-12) |
| A 1 día, error de la máxima entre 1,33 (ICON) y 1,46 (GFS) | `scores.all["1"].tmax` |
| A 7 días: AIFS 1,99; GEM 2,31; IFS 2,42; GFS 2,49; «hará como hoy» 3,30 | `scores.all["7"].tmax` (días comunes a todos los modelos) |
| AIFS es el mejor en 21 de 27 ciudades (máxima, 7 días) | `scores[ciudad]["7"].tmax`, el de menor error en cada una |
| Madrid, 9-4-2026: ECMWF IFS a 7 días daba 17,1 °C y 7,3 mm; observado 25,6 °C y 0 mm | `series/madrid.json` |
| 300.618 previsiones comparadas (máxima: modelo × antelación × día) | Recuento del build |
| Vídeo: ≈ 35 min (15:02–15:37) | Horas de los ficheros de `video/` |
