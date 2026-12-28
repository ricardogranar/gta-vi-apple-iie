# DISEÑO — la ciudad grande (26-12-2026)

Lo pide el usuario tras jugar la prueba 2 en su Apple IIe: «hay muy pocos escenarios», «no veo que voy escapando a
nadie», «siempre me encuentro en los mismos escenarios», «no encuentro el club», «coger armas que disparen de diferente
manera», «las melodías duran nada», «las misiones parecen todas iguales», «quiero que sea el mejor juego de Apple II».

## 1. Mapa: 6 distritos, 33 pantallas
Una pantalla tiene 280x160. Se pasa de una a otra andando por el borde, por una puerta (botón 1) o subiendo.
`<` y `>` son los vecinos de la misma calle.

| Id | Clave | Pantalla | Qué la hace distinta al jugar |
|---|---|---|---|
| 0 | CEN1 | Calle de VICE RADIO (la actual) | coche aparcado, puerta al estudio |
| 1 | CEN2 | Banco: columnas, escalinata, cajero | atraco; furgón blindado |
| 2 | CEN3 | Comisaría: farolas de globo, patrullas aparcadas | aquí apareces tras una detención; robar una patrulla |
| 3 | CEN4 | Callejón: escalera de incendios de 3 niveles, contenedores de basura | sube a las azoteas |
| 4 | CEN5 | Azoteas: depósito de agua, antenas, dos huecos | caerse hace daño; persecución |
| 5 | CEN6 | Obra: vigas a 3 alturas, grúa, hormigonera | emboscada por oleadas |
| 6 | RADIO | Estudio de VICE RADIO (interior): mesa, discos, micrófono | contacto: Ray |
| 7 | PLA1 | Ocean Drive: hoteles art déco con neones | paseo, descapotable |
| 8 | PLA2 | MALIBU CLUB por fuera: rótulo enorme, marquesina, portero | puerta al club |
| 9 | PLA3 | Playa DE DÍA: torre de socorrista, sombrillas, mar | arena; cajas en la torre |
| 10 | PLA4 | Paseo: chiringuito, bicis, palmeras | contacto de carreras |
| 11 | CLUB | MALIBU CLUB por dentro: stripclub, barras con bailarinas, cabina de G.RICH DJ | suena EoO; bailar baja la búsqueda |
| 12 | DESP | Despacho del club: caja fuerte, ventanal, mesa | robo sin que salte la alarma |
| 13 | PUE1 | Contenedores y grúa (la actual) | trepar |
| 14 | PUE2 | Muelle: casco de un carguero, pasarela, norays | caer al agua |
| 15 | PUE3 | Aduana y nave por fuera: persianas, focos | puerta a la nave |
| 16 | NAVE | Nave MALIBU 04 (la actual) | sigilo, copiar la cinta |
| 17 | BARCO | Cubierta del carguero: escotillas, chimenea, 3 alturas | recoger cajas bajo fuego |
| 18 | HAB1 | Calle 8 DE DÍA: cafetería, toldos, mesa de dominó | contacto: el Cubano |
| 19 | HAB2 | Armería por fuera | puerta a la tienda |
| 20 | HAB3 | Taller de pintura | repintar el coche quita la búsqueda (cuesta dinero) |
| 21 | HAB4 | Motel de dos pisos con pasarela y neón | cobro de deudas en el piso de arriba |
| 22 | ARMAS | Armería por dentro: mostrador, armas en la pared | comprar armas y munición |
| 23 | AER1 | Terminal: torre de control, cola de un avión | |
| 24 | AER2 | Hangar con avioneta | huida contrarreloj |
| 25 | PAN1 | Pantano: cipreses, aerodeslizador, pasarela de madera con huecos | caer al agua; buscar bultos |
| 26 | PAN2 | Cabaña sobre pilotes | botín |
| 27 | FAR1 | Faro al atardecer (la actual) | entregas |
| 28 | FAR2 | Marina: yates, pantalán con huecos | puerta al yate |
| 29 | FAR3 | Bajo el puente: pilares, cables, ciudad al fondo | intercambio |
| 30 | FAR4 | Mansión: verja, columnas, estatuas, fuente | asalto; puerta al salón |
| 31 | YATE | Cubierta del yate: 2 alturas, helipuerto | tiroteo |
| 32 | SALON | Salón de la mansión: doble escalera, lámpara | jefe final |

Calles: CEN `3 0 1 2 5` (3 sube a 4); PLA `7 8 9 10`; PUE `13 14 15`; HAB `18 19 20 21`; AER `23 24`, PAN `25 26`; FAR `27 28 29 30`.
Puertas: 0→6, 8→11, 11→12, 14→17, 15→16, 19→22, 28→31, 30→32.

**Hora del día** (`hora`): 0 noche, 1 atardecer, 2 día. Cambia con las misiones. El mismo guion de escena se dibuja con otro
cielo y otras ventanas encendidas; de día el cielo es claro. Los interiores no cambian.

## 2. Pantalla a pie: reglas fijas
- Suelo a y=148. Alturas de plataforma: 120, 92 y 64 (se salta de una a la siguiente; 28 px). Nada pisable por encima de 64.
- Hueco horizontal salvable: hasta 40 px. Bajo un hueco sin suelo hay agua o vacío.
- El personaje mide unos 41 px de alto y el coche 104x34 (rueda apoyada en la acera).

**Ficha de escena** `escd`, 48 bytes en BSS principal; la escribe el compositor al dibujar:
| Desp. | Contenido |
|---|---|
| 0 | banderas: 1 interior, 2 agua bajo los huecos (si no, caída con daño), 4 hay policía de ronda |
| 1, 2, 3 | pantalla de la izquierda, de la derecha y de arriba ($FF = no hay) |
| 4-6, 7-9 | dos puertas: x/2, y, pantalla de destino ($FF = no hay). Destino $80+n = servicio (0 armería, 1 taller, 2 bailar, 3 contacto) |
| 10, 11 | coche aparcado: x/2 (0 = no hay) y tipo (0 deportivo, 1 taxi, 2 furgoneta, 3 patrulla) |
| 12-15 | hasta 2 huecos sin suelo: x0/2, x1/2 |
| 16-33 | hasta 6 plataformas: y, x0/2, x1/2 (y=0 = fin) |
| 34-39 | 3 puestos de enemigo: x/2, y |
| 40-45 | 3 sitios de caja: x/2, y |
| 46 | x/2 del contacto (0 = no hay) |
| 47 | nombre de la calle (índice de texto) |

## 3. Carretera: anillo de 48 tramos (6 distritos x 8)
Orden: CENTRO, PLAYA, PUERTO, HABANA, AEROPUERTO, FARO. Cada 2 tramos es una pantalla distinta donde bajarse:
`parada[24] = 3,0,1,2 | 7,8,9,10 | 13,14,15,13 | 18,19,20,21 | 23,24,25,26 | 27,28,29,30` (5 se alcanza a pie desde 2).
- Cada distrito tiene su horizonte, sus objetos de arcén y un panel con su nombre al entrar.
- **Te persiguen de verdad:** retrovisor con las patrullas acercándose, luces y sirena según la distancia; se ponen a tu
  lado y embisten; con 3 barras, controles que cortan carriles; con 4 o más, helicóptero con foco.
- **Parar tiene consecuencias:** si te seguían de cerca, llegan contigo a la pantalla a pie; si los habías perdido, no.
- **Robar otro coche en marcha:** ponerse al lado o justo detrás y botón 1. Coche nuevo: sin golpes, turbo lleno y una
  barra de búsqueda menos si no te ven. Tipos con distinta velocidad, agarre y aguante.

## 4. Misiones: datos, no código
Una misión es una lista de pasos de 2 a 4 bytes. Pasos: IR (pantalla), IR_T (con tiempo), ROBAR (tipo de coche), HABLAR (textos),
COGER (caja en pantalla), ELIMINAR (n, pantalla), AGUANTAR (segundos u oleadas), USAR (mantener botón), SIGILO (falla si te ven),
PERDER (quitarse la búsqueda), EMBESTIR (coche objetivo), META (puntos de paso), BUSCADO (sube la señal), HORA, PREMIO.

| # | Misión | Lo que la hace distinta |
|---|---|---|
| 1 | Primer golpe | robar un coche y llegar al club |
| 2 | La cinta | sigilo en la nave y huida al faro |
| 3 | Deudas | tiroteo en el piso alto del motel |
| 4 | Ocean Drive | carrera por puntos de paso contra el reloj |
| 5 | Carga | recoger 3 cajas por la cubierta del carguero |
| 6 | El soplón | embestir un coche hasta pararlo |
| 7 | El banco | aguantar oleadas, huir con 4 barras y repintar |
| 8 | Azoteas | persecución saltando huecos con tiempo |
| 9 | Pantano | buscar 3 bultos sin caer al agua |
| 10 | La caja fuerte | entrar en el despacho sin que te vean |
| 11 | Avioneta | llegar al hangar antes de que despegue |
| 12 | Emboscada | sobrevivir a oleadas en la obra |
| 13 | El yate | asalto a dos alturas |
| 14 | Cerco | cruzar la ciudad con 5 barras, controles y helicóptero |
| 15 | La mansión | asalto, jefe final y créditos |

Después, encargos sin fin (taxi, reparto, patrullas, cobros) con dificultad creciente. El dinero sirve para armas, botiquín y taller.

## 5. Memoria
- **Código por turnos.** `CODE` (núcleo común, siempre) + `PIE` o `COCHE` en el mismo hueco de memoria principal; se descomprime
  del almacén al cambiar de modo. Datos auxiliares por turnos en $3900-$5FFF: `AUXPIE` (compositor, guiones, tablas de sprites) o
  `AUXCOCHE` (horizontes, curvas).
- **A pie**, aux $2000-$38FF es el fondo limpio (40x160 lineal): ahí dibuja el compositor.
- **Almacén** de bloques comprimidos de 4 KB: el tope del juego entero. Sirve para volver a la portada, cambiar de modo y
  grabar el disquete.

## 6. Límites de contenido
El club es un stripclub: bailarinas en barras, cabina de G.RICH DJ con gorra pinchando y misiones dentro. Explícito, en 1-bit.
Las tres canciones que ya hay suenan en vueltas completas, sin cortarse, a pie y en coche. No se añade más música hasta que el
usuario lo pida (26-12-2026).
