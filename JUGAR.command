#!/bin/sh
# Doble clic: abre GTA VI / Vice City en un Apple IIe emulado (Apple2TS) en el navegador. En ingles: PLAY.command
cd "$(dirname "$0")" || exit 1
PORT=${PORT:-6502}; L=${IDIOMA:-es}
di() { if [ "$L" = en ]; then echo "$2"; else echo "$1"; fi; }
[ -f emulador/index.html ] || { di "Falta la carpeta emulador/ (la prepara tools/setup.sh)" "The emulador/ folder is missing (tools/setup.sh creates it)"; exit 1; }
D=web/$L/gta-$L.dsk; mkdir -p emulador/juego; V=$L-$(stat -f %m "$D"); cp "$D" "emulador/juego/gta-$V.dsk"   # nombre nuevo: evita la cache
URL="http://localhost:$PORT/?machine=iie&boot=1&color=white&s6d1=http%3A%2F%2Flocalhost%3A$PORT%2Fjuego%2Fgta-$V.dsk"
di "Jugando en: $URL" "Playing at: $URL"
di "Portada: 1/2 jugadores, flechas eligen a Lucia o Jason, R cambia la musica, M la calla y ESPACIO empieza." "Title: 1/2 players, arrows pick Lucia or Jason, R changes the music, M mutes it and SPACE starts."
di "A pie: flechas para correr, arriba salta, abajo se descuelga, ESPACIO roba o usa, Z dispara. ESC: pausa." "On foot: arrows to run, up jumps, down climbs down, SPACE steals or uses, Z fires. ESC: pause."
di "Musica: en cada sitio suena un trozo. R: en bucle (otra vez R, otra cancion). M: silencio." "Music: each place plays one phrase. R: loop it (R again, next song). M: mute."
di "Coche: arriba acelera, abajo frena, izquierda/derecha giran, Z turbo, ESPACIO dispara (casi parado, baja)." "Car: up accelerates, down brakes, left/right steer, Z turbo, SPACE shoots (almost stopped, gets out)."
if curl -s -o /dev/null -f "http://localhost:$PORT/juego/gta-$V.dsk"; then
  di "El servidor ya estaba abierto: uso ese." "The server was already running: using it."; [ -n "$NO_OPEN" ] || open "$URL"; exit 0
fi
if curl -s -o /dev/null "http://localhost:$PORT/"; then di "Otro programa usa el puerto $PORT. Prueba: PORT=6503 ./JUGAR.command" "Another program is using port $PORT. Try: PORT=6503 ./PLAY.command"; exit 1; fi
di "Para terminar, cierra esta ventana o pulsa CTRL+C." "To quit, close this window or press CTRL+C."
[ -n "$NO_OPEN" ] || (sleep 1; open "$URL") &
exec python3 -m http.server $PORT --bind localhost --directory emulador 2>/dev/null
