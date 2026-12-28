; pagina cero de la conduccion (ritmo.s, distritos.s, policia.s)
.segment "ZPCOCHE": zeropage
campos: .res 1     ; campos (1/50 s) que ha durado el fotograma anterior: 3, 4 o 5
em: .res 1          ; $7F = blit en negativo
tx0: .res 4        ; texturas del arcen: dos claras (pareja impar, par) y dos oscuras
tx1=tx0+1
tx2=tx0+2
tx3=tx0+3
.macro CAMPO        ; cuenta los cambios del borrado vertical (vfa): tiene que pasar por aqui al menos cada 7000 ciclos
 lda vfa          ; (par: borrado; impar: zona visible. Tambien los cuenta mclicp, en musica.s) Destruye A y C
 lsr
 ror
 eor $C019
 bpl *+5
 jsr vcam
.endmacro
.macro PUNT         ; dp y dp2 = lineas de la pareja X
 lda rlo,x
 sta dp
 sta dp2
 lda rh1,x
 sta dp+1
 lda rh2,x
 sta dp2+1
.endmacro
hgp: .res 2         ; compositor de horizontes (horizonte.s): guion, trazo en curso y fila
hb: .res 2         ; direccion de la fila hy (o dibujo del mapa de bits)
hl_: .res 2        ; lado izquierdo y derecho, en 1/32 de pareja de puntos
hr_: .res 2
hdl: .res 1
hdr: .res 1
hy: .res 1
hn: .res 1         ; filas que le quedan al trazo
hpt: .res 1        ; trama * 8
hop: .res 1        ; trazo en curso (indice de la tabla de saltos)
hq: .res 1         ; presupuesto
dia: .res 1        ; $7F = de dia: los adornos se dibujan en negativo
anf: .res 1        ; $80 = bcam vuelve tras una pareja
.zeropage
