#!/bin/sh
# Doble clic: abre GTA VI / Vice City en un Apple IIe emulado (Apple2TS) en el navegador
cd "$(dirname "$0")" || exit 1
PORT=${PORT:-6502}
[ -f emulador/index.html ] || { echo "Falta la carpeta emulador/"; exit 1; }
mkdir -p emulador/juego; V=$(stat -f %m web/gta.dsk); cp web/gta.dsk "emulador/juego/gta-$V.dsk"   # nombre nuevo: evita la cache
URL="http://localhost:$PORT/?machine=iie&boot=1&color=white&s6d1=http%3A%2F%2Flocalhost%3A$PORT%2Fjuego%2Fgta-$V.dsk"
echo "Jugando en: $URL"
echo "Portada: 1/2 jugadores, flechas eligen a Lucia o Jason, R cambia la musica y ESPACIO empieza."
echo "A pie: flechas para correr, arriba salta, abajo se descuelga, ESPACIO roba o usa, Z dispara. ESC: pausa. M: musica, R: otra emisora."
echo "Coche: arriba acelera, abajo frena, izquierda/derecha giran, Z turbo, ESPACIO dispara (casi parado, baja)."
if curl -s -o /dev/null -f "http://localhost:$PORT/juego/gta-$V.dsk"; then
  echo "El servidor ya estaba abierto: uso ese."; [ -n "$NO_OPEN" ] || open "$URL"; exit 0
fi
if curl -s -o /dev/null "http://localhost:$PORT/"; then echo "Otro programa usa el puerto $PORT. Prueba: PORT=6503 ./JUGAR.command"; exit 1; fi
echo "Para terminar, cierra esta ventana o pulsa CTRL+C."
[ -n "$NO_OPEN" ] || (sleep 1; open "$URL") &
exec python3 -m http.server $PORT --bind localhost --directory emulador 2>/dev/null
