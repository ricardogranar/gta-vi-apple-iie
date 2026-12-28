; ALMACEN: donde vive cada bloque de 4 KB de trozos comprimidos (docs/MEMORIA.md). No se toca nunca mientras se juega.
; Pagina de destino: <$C0 = RAM auxiliar; >=$D0 = tarjeta de lenguaje auxiliar. Bit 0 = su banco 1; bit 1 = en la memoria principal
; (la ultima es el banco 1 de la tarjeta principal, que no usa nadie mas).
; Primero las de la tarjeta auxiliar, que se leen algo mas despacio: ahi caen los trozos de la portada (orden en tools/trozos.py).
.define RANURAS $E0,$F0,$D0,$D1,$10,$60,$70,$80,$90,$A0,$B0,$D3
NRAN=12
; Ademas, una ranura menuda en la auxiliar, $0900 y siguientes, para unos cuantos trozos pequenos. Hace de bloque numero NRAN, viaja en la tarjeta de lenguaje
; detras del cargador de disco (sitio de los espejos) y la portada la pone en su sitio la primera vez.
PMINI=$08         ; su pagina, como si fuera un bloque de los otros: empieza un cuarto de KB mas arriba
MINI=320
PPLC=$FE          ; pagina cero auxiliar: puntero (2) con el que upon lee las ranuras de la tarjeta. Lo demas de esa pagina y toda la pila auxiliar
                  ; guardan el cargador de disco, para la tecla G (portada.s, graba.s)
