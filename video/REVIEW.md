# REVIEW — «¿Quién acierta el tiempo?» (promo LinkedIn)

**Duración:** 1:43,7 · 1920×1080 · 30 fps · subtítulos quemados · voz sintética «Narrador VozPropia».

## Decisiones creativas
- Storyline A, «La pregunta del pincho». Se descartaron:
  - B, «Siete días antes»: una cuenta atrás hacia el 9 de abril;
  - C, «Seis contra la atmósfera»: los modelos como una liga deportiva.
- El usuario pidió en mitad del trabajo que no salieran capturas enteras de la app con letra pequeña. Por eso no se usa ninguna captura: la carrera, el mapa de ganadores y la máquina del tiempo se han redibujado a tamaño grande con los datos reales de `app/web/data`.
- Colores de la app: azul cielo, colores por modelo y acento #ff4a2b. La terracota del bar abre el vídeo y vuelve en la escena de Claude y en la del coste.
- La voz no pronunciaba bien «AEMET», así que se dice «estaciones oficiales de medición» y AEMET aparece en pantalla. «Pincho» y «Claude» se regeneraron hasta sonar bien.

## Qué se midió y qué solo se miró
- `hyperframes check`: sin errores.
- Narración: cada frase se volvió a transcribir con Whisper (`work/words.py`) y coincide con el guion. Whisper escribe «Cloud» por «Claude»; el subtítulo está corregido.
- El sonido se midió, no se escuchó. Lo que sale de esa medición está en `audio --json` sobre el MP4.
- Se revisaron los fotogramas de cada escena, de cada corte y la hoja para móvil.

## Plano más débil
- El final es sobrio: título y dos líneas.
- Con más tiempo pondría ahí la carrera animada de fondo, o el plato del pincho cerrando el círculo.

## Avisos que se mantienen a propósito
- `contrast_aa_failure` en la pregunta del gancho. Las palabras empiezan en gris claro y pasan a tinta según se dicen; el gris es el estado de espera.
- `line_unread` en tres sitios. Los tres textos se leen a la vez que la voz los dice, y el subtítulo los repite:
  - «y en cada uno calcula…»;
  - el mensaje real tecleado;
  - «Lo que pasó de verdad».

## Cómo regenerar
1. `python work/narracion.py assets/voice` genera la voz. Necesita VozPropia en 127.0.0.1:3900.
2. `python work/words.py` saca los tiempos por palabra.
3. `python work/timing.py` reconstruye `work/timing.json` con las pausas de EXTRA.
4. `python work/gen.py` genera las composiciones e index.html.
5. Se renderiza con `hyperframes render --quality delivery`.

## Audio de terceros
La música (`assets/music/track.wav`) y los efectos (`assets/sfx/`) vienen del catálogo de HeyGen, con licencia de uso en vídeos.
No están en el repositorio. Para volver a renderizar, obtenlos con `hyperframes media-use resolve`:
- música: `--type bgm`, «upbeat modern product-launch track, 122 BPM»;
- efectos: los siete que lista `SFX` en `work/gen.py`.
