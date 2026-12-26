# Revisión para Claude (solo lectura, sin gastar contexto en el resto)

No ejecutes nada, no edites nada, no compiles. Lee solo lo que se pide y responde en
español, máximo 25 líneas, con formato: `OK` / `FALTA` / `MEJORA` por punto, y al final
la lista de cambios sugeridos (sin aplicarlos).

## Contexto mínimo
Juego para Apple IIe Enhanced PAL 128 KB, monocromo 280×192, 65C02. Conversión de
*GOLPE ATLÁNTICO* a **GTA VI / VICE CITY (Leonida)**: Lucía Caminos + Jason Duval,
Malibu Club, almacén Malibu 04, faro. Música de portada: «Flower in a Hurricane»
(Justice feat. Tame Impala, SZA, King Gizzard), 16 compases en `tools/music.py`.
Motor sin tocar: geometría, plataformas, `mis`, `mstep`. Estado verificado:
CODE 21971/24320, LC 5927/8186, TITLE 4910/8192; bot `floppy` y `block`:
MISION COMPLETA, a pie 23,8 FPS, conduciendo 11,3–11,6 FPS.

## Qué revisar (y solo esto)
1. `build/revision/00-hoja-contacto.png` (portada + 22 capturas del bot) y
   `build/revision/01-portada.png`: ¿se lee «GTA VI» / «VICE CITY»?
   ¿Parece una portada de 1982–85? ¿Qué falta para que parezca que la hizo Rockstar?
   Mira también `build/scenes.png` (las 4 escenas a pie): letreros VICE RADIO /
   MALIBU / MALIBU 04, coherencia visual, y qué escena se ve peor.
2. `tools/assets.py` (`MS`, `s_hud2`): ¿los 15 mensajes encajan con el lore y se
   leen bien en 38 caracteres? ¿BUSCADA + 5 barras vende «estrellas de búsqueda»?
3. `tools/music.py` + `tools/scenes.py` (logo): ¿la partitura es de 128 corcheas y
   el logo cabe en 280 px? No re-investigues la canción: solo comprueba la forma.
4. `README.md` y `web/index.html`: ¿algún resto de GOLPE ATLÁNTICO / OMNIA /
   isla volcánica que no sea historia? (Confirmado: `tools/mock.py` y
   `tools/world.py` tienen restos, pero solo aportan `car_rear()` y `lz4()` al build.)
5. Un solo riesgo real de juego: ¿el bucle de ~30 s de la portada es demasiado
   largo frente a la costumbre 5–20 s de la época? Di si recortarías y dónde.

## No hacer
No tocar `src/main.s`, `src/foot.s`, `tools/music.py` ni geometría. No proponer
nombres nuevos sin avisar: el usuario quiere GTA VI, no otra cosa.
