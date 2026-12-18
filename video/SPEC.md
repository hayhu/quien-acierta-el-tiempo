# SPEC — «¿Quién acierta el tiempo?» (promo LinkedIn)

GOAL:    el espectador entiende qué es un modelo meteorológico, que nadie comprobaba cuál acierta en su ciudad,
         que se lo encargué a Claude en la pausa del pincho y que la IA del ECMWF gana a 7 días; quiere ver la app.
OUTPUT:  HyperFrames 1920×1080, 30 fps, subtítulos quemados (LinkedIn arranca sin sonido).
TIME:    103,7 s × 30 = 3111 frames. Música 122 BPM (pista del vídeo VozPropia, desde 7,8 s) → 14,75 frames/beat.
         La voz (Narrador VozPropia, 17 frases, work/timing.json) es el reloj.
LOOK:    los colores de la propia app: cielo #0b3f97→#1d6fd6 (bandas y fondos azules), blanco #ffffff, tinta #0c1a2e,
         acento #ff4a2b (solo tachados, el número final y la marca). Colores por modelo de la app:
         AIFS #e0301e, IFS #1565c0, GFS #c98200, ICON #0f8a7b, UKMO #7046c4, GEM #5f6b7b, "hará como hoy" #9aa5b4.
         Display: Barlow Condensed 800, 120–320 px, tracking −1 %. Texto: Barlow 600/700, ≥ 40 px.
         Mundo 1 (bar): azulejo terracota #c9472b con juntas, mostrador de madera #8a5a35, plato blanco, pincho dibujado.
         Mundo 2 (mapa): mar #cfe3f7, tierra #f4ead7, costa #9fb6cf (Natural Earth, mismo mapa que la app).
OBJECTS: reloj digital 13:07; pincho de tortilla (cuña amarilla #f3c24b, borde tostado #c98a2e, palillo);
         la malla de cuadrados sobre la Península; tarjeta de previsión con nube y gotas / sol;
         el mensaje real del usuario (con sus erratas) en una burbuja; barras de la carrera; mapa con 27 puntos.
MOTION:  llegada expo.out 0,35–0,5 s; salida power3.in 0,2 s; cámara power2.inOut 0,7 s; pops back.out(1.6) en puntos;
         palabras 0,07 s; motion blur de render activado. Transiciones: zoom a través del plato, inundación de color,
         whip, el mapa se transforma, iris desde el punto de Madrid.
SHOTS:   hook 0–9,2 · malla 9,2–27,5 · fallo 27,5–41 · claude 41–48,6 · como 48,6–61,2 · piezas 61,2–70,8 ·
         payoff 70,8–83,2 · coste 83,2–96,3 · final 96,3–103,7. Cada pieza nombrada aparece cuando la voz la dice.
BANNED:  pantallas completas de la app con letra pequeña (petición del usuario); vacío oscuro con cosas flotando;
         glow/partículas; tres tarjetas en fila; logo en esquina; todo con fade+slide; texto que se mueve mientras se lee;
         títulos sobre capturas oscurecidas.
QA:      2 s (reloj + pincho), 15 s (malla), 24 s (nombres de modelos), 37 s (17 °C tachado vs 25,6 °C),
         43 s (mensaje real), 57 s (contadores), 63 s (carrera), 66 s (mapa ganadores), 76 s (2,0 °C),
         86 s (coste), 100 s (marca final).
