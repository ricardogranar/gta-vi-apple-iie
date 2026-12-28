import numpy as np, random
from PIL import Image, ImageDraw
import mock, font
from idioma import T,INGLES; import idioma; idioma.escribe()
HOR=85; N=75
o=open('build/assets.inc','w'); o.write('.segment "COCHE"\n')   # tablas y coches: solo al volante
def by(name,b):
    b=[int(v)&255 for v in b]; o.write(name+':\n')
    for i in range(0,len(b),16): o.write(' .byte '+','.join('$%02X'%v for v in b[i:i+16])+'\n')
def pack(a):  # filas -> bytes hi-res (bit0 = izquierda)
    h,w=a.shape; W=(w+6)//7; p=np.zeros((h,W*7),int); p[:,:w]=a
    return [sum(int(p[y,c*7+k])<<k for k in range(7)) for y in range(h) for c in range(W)],W
# carretera: i=0..74 (y=85+i); unidades de 2 px con origen 58
import motor
zs=[min(255,max(0,2400/(i+.5)-32)) for i in range(N)]
motor.ytab([min(74,round(2400/(z+32))) for z in range(256)])
col=[];bit=[]
for u in range(256):
    p=(u-58)*2
    if p<0: col.append(255);bit.append(0)
    elif p>=280: col.append(40);bit.append(0)
    else: col.append(p//7);bit.append(p%7)
by('DM',[(1<<b) for b in range(7)]); by('DW',[min(127,(7<<b)&127) for b in range(7)])
by('sdn',[0 if i<8 else min(4,1+i//14) for i in range(N)])   # columnas de pared lateral
import motor
motor.emit(by,o,col,bit,[int(z) for z in zs],[max(1,round(i*1.15/7)) for i in range(N)])   # tablas del motor de dibujo (src/motor.s)
import coches
[o.write(f'GL_{c}={font.ORDER.index(c)}\n') for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ']
_x=open('build/sprites.inc','w'); coches.emite(by,o,_x); _x.close(); motor.coche([coches.jugador(t)[1] for t in coches.TIPOS[:4]],col)   # coches y adornos de la carretera (src/adornos.s)
by('tcsel',[0 if i<12 else 1 if i<20 else 2 if i<32 else 3 if i<50 else 4 for i in range(N)])
f=[]
for ch in font.ORDER:
    if ch in font.F7: f+=[sum((b=='#')<<k for k,b in enumerate(q)) for q in font.F7[ch]]+[0]; continue
    R=font.rows(ch); f+= [sum(b<<(k+1) for k,b in enumerate(q)) for q in R]+[0]
by('dnom',[c for t in ('CENTRO','PLAYA','PUERTO','HABANA','AEROPUERTO','FARO') for c in font.enc(T(t).center(10))])   # nombres de los distritos
o.write('.code\n'); by('fontd',f)   # fuente y musica: nucleo residente
def st(n,t): by(n,font.enc(t)+[255])
import music as _m
_m.emit(by, o)   # notas y tablas de la musica de fondo, en el nucleo; las del motor de la portada, en TONO
o.close()
# ---- parte a pie ----
import scenes, sprites
def trozo(n,b): open(f'build/t_{n}.bin','wb').write(b)      # trozos del almacen (tools/trozos.py)
import escenas; escenas.main()      # las pantallas a pie: datos de src/escenas.s. Los guiones, que van al final, los reparte tools/ciudad.py por distritos
_f='build/escenas_datos.inc'; _s=open(_f).read(); open(_f,'w').write(_s[:_s.index('guiones:\n')]+'guiones: .byte $FF\n')
_o=o; o=open('build/horizonte.inc','w')   # horizontes de la carretera (src/horizonte.s)
import horizontes; _d,_p=horizontes.emite(by); by('hmapa',_d); o.write('hmapd: .addr '+','.join(f'hmapa+{p}' for p in _p)+'\n')
for i,h in enumerate(horizontes.D): by(f'hg{i}',h.bytes())
o.close(); o=_o
o=open('build/foot_assets.inc','w')
oa=open('build/aux2_assets.inc','w')     # textos y cajas: memoria auxiliar de a pie (src/lucha.s)
def msg(t): t=T(t); assert len(t)<=38,(t,len(t)); return font.enc(t)+[255]
# Los textos salen en los dos turnos (showmsg es del nucleo) y cada uno lleva los suyos en su memoria auxiliar
AMBOS=[('MPAUSA','PAUSA   ESC: SEGUIR   Q: SALIR'),
 ('MRADIO','VICE RADIO: APAGADA       M: ENCENDER'),('','VICE RADIO: FLOWER   R:BUCLE  M:MUDO'),('','VICE RADIO: AMANECE  R:BUCLE  M:MUDO'),('','VICE RADIO: EOO      R:BUCLE  M:MUDO'),
 ('','EN BUCLE: FLOWER     R:OTRA   M:MUDO'),('','EN BUCLE: AMANECE    R:OTRA   M:MUDO'),('','EN BUCLE: EOO        R:OTRA   M:MUDO')]   # radmsg (src/musica.s): MRADIO, +1 a +3 y, en bucle, +4 a +6
APIE=[('MDET','¡HERIDO! TÓCALO PARA LEVANTARLO'),('MCAIDO','¡HAS CAÍDO! VUELVES A INTENTARLO'),('MMANDO','BOTÓN 0/Z: DISPARA  BOTÓN 1/ESP: USA'),
 ('MCAJ','BALAS DE PISTOLA: +12'),('','¡METRALLETA! MANTÉN PULSADO BOTÓN 0/Z'),('','¡ESCOPETA! TUMBA DE UN SOLO TIRO'),('','BOTIQUÍN: VIDA AL MÁXIMO'),('','DINERO: +$100'),
 ('MAPUN','¡TE APUNTA! SALTA LA BALA O DISPARA'),('MLLEGA','CUIDADO: LLEGA LA POLICÍA'),('MFUERA','¡FUERA! TIENES UN RESPIRO'),('MSIN','SIN BALAS: PEGA DE CERCA O BUSCA CAJAS'),
 ('MBAI','CADA FLECHA, CUANDO PASE POR LA MARCA'),('MPINT','PINTURA NUEVA: YA NO TE BUSCAN'),('MLIMP','EL COCHE ESTÁ COMO NUEVO: NO TE BUSCAN'),
 ('MCON','RAY: ABAJO PONE QUÉ HACER. LÉELO.'),('','JEFA: BAILA, QUE ASÍ NO TE BUSCAN.'),('','CUBANO: EL DOMINÓ ES COSA SERIA.'),('','CAPITÁN: ¿Y MI BARCO? ESTABA AHÍ.'),('','REGINA: ¿SIGUES AQUÍ?')]
ACOCHE=[('MPATR','¡PATRULLA FUERA! +$100'),('MCIVIL','¡ERA UN CIVIL! ASÍ NO SE COBRA'),('MGOLPE','¡OTRO GOLPE Y TE QUEDAS SIN COCHE!'),
 ('MROTO','¡COCHE DESTROZADO! SALTA A OTRO'),('MSALTA','BOTÓN 1: SALTAR A ESE COCHE'),('MSIGUE','¡TE SIGUE LA POLICÍA! BOTÓN 0/Z: TURBO'),('MPERDI','¡LOS HAS DESPISTADO!'),('MALTO','¡ALTO! ARRANCA O BÁJATE (BOTÓN 1):'),
 ('MCONI','¡CONTROL! PASA POR LA IZQUIERDA'),('','¡CONTROL! PASA POR LA DERECHA'),('','¡CONTROL! PASA POR UN LADO'),('MESTR','¡PATRULLA ESTRELLADA! +$100'),('MHELI','¡HELICÓPTERO! ESQUIVA EL FOCO'),
 ('MCAMU','COCHE PATRULLA: NADIE SOSPECHA'),('MNUEVO','¡COCHE NUEVO!'),('MLADO','¡PATRULLA ENCIMA! BOTÓN 1: DISPARA'),('MRODEA','¡TE DETIENEN! BOTÓN 1: ROBA SU COCHE'),('MIRREC','¡COCHE NUEVO! YA NO TE RECONOCEN'),('MPREMIO','¡PREMIO! TURBO LLENO Y UN GOLPE MENOS')]
MS=[t for _,t in AMBOS+APIE+ACOCHE]
def by2(name,b): global o; q=o; o=oa; by(name,b); o=q
SOLOPIE=set(range(len(AMBOS),len(AMBOS)+len(APIE))); SOLOCOCHE=set(range(len(AMBOS)+len(APIE),len(MS)))
by2('ms',[255]); [by2(f'ms{i}',msg(t)) for i,t in enumerate(MS) if i not in SOLOCOCHE]
for i,(n,_) in enumerate(AMBOS+APIE+ACOCHE):
    if n: o.write(f'{n}={i}\n')
oa.write('.define MSL '+','.join('ms' if i in SOLOCOCHE else f'ms{i}' for i in range(len(MS)))+'\nmsl: .lobytes MSL\nmsh: .hibytes MSL\n')
with open('build/cmsg_assets.inc','w') as oc:   # copia para el turno del volante, sin los que solo salen a pie (src/textos.s); esos quedan en blanco
    q=o; o=oc; by('cms',[255]); [by(f'cms{i}',msg(t)) for i,t in enumerate(MS) if i not in SOLOPIE]; o=q
    oc.write('.define CMSL '+','.join('cms' if i in SOLOPIE else f'cms{i}' for i in range(len(MS)))+'\ncmsl: .lobytes CMSL\ncmsh: .hibytes CMSL\n')
o.write(f"GCORA={font.ORDER.index('f')}\nGSTAR={font.ORDER.index('s')}\n"); st('s_hud2',T('SE BUSCA').ljust(8)); st('s_kmh',T('KM/H     T')); o.write('.segment "COCHE"\n'); st('s_dano',T('DAÑO ').ljust(5)[:5]); o.write('.segment "PIE"\n'); st('s_bus',T('BUSCA')); o.write(f"HBUS={33-len(T('BUSCA'))}\n"); INGLES and st('s_bus2',T('BUSCA2')); st('s_ayu',T('0/Z:TIRO  1/ESPACIO:USAR'))
by('s_rot',[x for t in ('VIDA','LUCÍA','JASON') for x in font.enc(T(t).ljust(7))+[255]])     # 8 bytes cada uno (hudjug)
ARMAS=['PISTOLA','METRALLETA','ESCOPETA','PUÑOS']
for i,t in enumerate(ARMAS): st(f's_arm{i}',T(t).ljust(10))
for k,c in (('l','<'),('h','>')): o.write(f'arm{k}: .byte '+','.join(f'{c}s_arm{i}' for i in range(4))+'\n')
# cajas de armas (src/lucha.s): 21x16 puntos, van tal cual sobre el fondo. '#' = negro
def caja(*f):
    a=np.ones((16,21),int); a[0]=a[-1]=0; a[:,0]=a[:,-1]=0; h=len(f); w=max(map(len,f)); y0=(16-h)//2; x0=(21-w)//2
    for y,q in enumerate(f):
        for x,c in enumerate(q): a[y0+y,x0+x]=c!='#'
    return pack(a)[0]
CAJAS=[caja('..#.....#.....#..','.###...###...###.','.###...###...###.','.................','.###...###...###.','.###...###...###.','.###...###...###.','.###...###...###.','.................','.###...###...###.'),
 caja('..............#..','################.','#################','################.','.####.##.##......','##....##..##.....','......##...##....','......##....#....','......##.........'),
 caja('......###########','#################','#################','######.#####.....','#####...#........','###..............'),
 caja('......#####......','......#####......','......#####......','.###############.','.###############.','.###############.','.###############.','......#####......','......#####......','......#####......'),]
b=np.ones((12,21),int); b[0]=b[-1]=0; b[:,0]=b[:,-1]=0; b[2,2:19]=b[9,2:19]=0; b[2:10,2]=b[2:10,18]=0
for y,q in enumerate(('..#..','.####','#.#..','.###.','..#.#','####.')): 
    for x,c in enumerate(q): b[3+y,8+x]=c!='#'
CAJAS.append(pack(b)[0])
CAJAS.append(caja('........#........','.......###.......','......#.#.#......','.....#..#..#.....','#################','#.......#.......#','#.......#.......#','#.......#.......#','#.......#.......#','#.......#.......#','#################'))   # paquete de la mision
b=np.zeros((16,21),int)                                          # senal de "aqui": una flecha hacia abajo, en blanco sobre negro
for y in range(16):
    w=4 if y<7 else max(0,10-(y-7)*5//4)
    if y<15 and w: b[y,10-w+1:10+w]=1
CAJAS.append(pack(b)[0])
oc=oa; oa=open('build/caja_assets.inc','w')
for i,c in enumerate(CAJAS): by2(f'caja{i}',c)
o.write('.segment "PIE"\n')
for k,c in (('l','<'),('h','>')): o.write(f'cic{k}: .byte '+','.join(f'{c}caja{i}' for i in range(len(CAJAS)))+'\n')
o.write('.code\n'); o.close(); oa.close(); oa=oc
np.save('build/cajas.npy',np.array([list(c)+[-1]*(48-len(c)) for c in CAJAS]))     # -1: la del dinero tiene cuatro filas menos
  # SE BUSCA neutro (Lucia/Jason); T etiqueta barra turbo
# personajes (formato en tools/sprites.py): diccionario y filas en la tarjeta de lenguaje, fichas y saltos en CODE
IM,PAR,CLS,ESP=sprites.build(); assert len(PAR)<=256
print(f'  personajes: {len(PAR)} de 256 parejas mascara/borde')
NLC=2*sprites.NLC; pr=[sprites.preparada(m) for m in IM]     # desfases, clases y celdas, seguidos. Los espejos solo tienen sitio: los crea "espejos" (render.s)
RELL=70             # relleno maximo para no cruzar paginas, que sale del sitio libre de la tarjeta de lenguaje. El de los espejos es lo que falte para empezar en pagina justa (tools/pack.py)
o=open('build/lc_assets.inc','w'); by('imcel',[m['cel'] for m in IM])
for i,hueco in sprites.colocar([IM[i] for i in range(0,NLC,2)],RELL):
    if hueco: o.write(f' .res {hueco}\n')
    by(f'im{2*i}',pr[2*i])
o.write('.segment "ESPEJOS"\n'); q=sum(len(pr[i]) for i in range(1,NLC,2)); ORGE=0xF900-q&~255; RELE=0xF900-ORGE-q     # acaban en $F8FF; por debajo sigue el codigo de la tarjeta
for i,hueco in sprites.colocar([IM[i] for i in range(1,NLC,2)],RELE,ORGE-0xD000):
    if hueco: o.write(f' .res {hueco}\n')
    o.write(f'im{2*i+1}: .res {len(pr[2*i+1])}\n')
o.write('.segment "SPRLC"\n'); o.close(); open('build/espejos.txt','w').write(f'__ESPEJOS__=0x{ORGE:X}'); print(f'  espejos: ${ORGE:X}-$F8FF, {0xF900-ORGE} bytes que al volante son codigo (segmento COCHELC)')
np.savez('build/espejos.npz',**{f'im{i}':np.array(pr[i]) for i in range(len(IM))})      # para tools/pack.py y las pruebas
d2=[]; IMB=0xB800; dirs=[]        # las del combate (trozo COMBATE): sin espejo, seguidas; detras, el sitio de sus espejos
for k in (0,1):
    for i in range(NLC+k,len(IM),2): dirs.append((i,IMB+len(d2))); d2+=pr[i] if k==0 else [0]*len(pr[i])
    if k==0: DB=d2[:]; assert len(d2)<=768
assert len(d2)<=2048; print(f'  dibujos del combate: ${IMB:X}, {len(d2)} bytes con sus espejos')
oa.close()
o=open('build/par_assets.inc','w')
by('tM0',[m for m,e in PAR]+[0]*(256-len(PAR))); by('tE0',[e for m,e in PAR]+[0]*(256-len(PAR))); o.close()
trozo('combate',bytes(int(v) for v in DB))
o=open('build/spr_assets.inc','w'); o.write(f'IMLEN={len(d2)}\nKY={sprites.KY}\nNCL={len(CLS)}\nNIM={len(IM)}\nNIMLC={NLC}\nIMB=${IMB:X}\n'+''.join(f'im{i}=${a:X}\n' for i,a in dirs)+f'IMORG=${sprites.IMORG:X}\n')
by('imh1',[m['h']-1 for m in IM]); by('imxo',[m['xo'] for m in IM]); by('imal',[m['al'] for m in IM])
by('imwt',[m['wt'] for m in IM]); by('imn',[2*m['n']-2 for m in IM])
for k,c in (('l','<'),('h','>')): o.write(f'imd{k}:\n'); o.write(''.join(f' .byte {c}(im{i})\n' for i in range(len(IM))))
o.write(f'NCAB={len(sprites.CABS[0])}\n'); by('cabt',[v for c in sprites.CABS for v in c]); by('cabi',[i*len(sprites.CABS[0]) for i in range(len(sprites.CABS))])     # cabezas de los enemigos (render.s, cabeza)
for k,c in (('l','<'),('h','>')): o.write(f'cab{k}:\n'+''.join(f' .byte {c}(im{i}+{2*IM[i]["h"]+len(IM[i]["data"])-len(sprites.CABS[0])})\n' if i<40 or i>43 else ' .byte 0\n' for i in range(32,46)))
by('clsn',[v for c,e in zip(CLS,ESP) for v in (c[0],e)])   # por clase*2: celdas de la fila, clase del espejo

def cfila(n,j,k,s):      # ciclos de una fila en render.s (cuerpo de "fila" mas la variante que toca)
    F,L=j+s<7,k+s>=7
    if s==0: return 57+25*n
    return 2+(0 if L else 2)+((66 if L else 47)+33*n if F else (55 if L else 36)+33*n if n>1 else 86)
def costes(S):           # unidades de 16 ciclos por clase que menos error dejan al acabar cada figura con el desplazamiento S (reloj de la musica)
    A=np.array([np.bincount([c//2 for c in m['cod']],minlength=len(CLS)) for m in IM for s in S],float); y=np.array([sum(cfila(*CLS[c//2],s) for c in m['cod']) for m in IM for s in S])/16
    t=np.array([round(np.mean([cfila(*c,s) for s in S])/16) for c in CLS],float); e=A@t-y
    for _ in range(20):
        for i in range(len(CLS)):
            for d in (-1,1):
                if ((e+d*A[:,i])**2).sum()<(e**2).sum() and abs(t[i]+d-np.mean([cfila(*CLS[i],s) for s in S])/16)<1.6: t[i]+=d; e=e+d*A[:,i]
    print(f'  reloj de la musica, desplazamiento {S[0]}: error por figura {16*e.std():.0f} ciclos (peor {16*np.abs(e).max():.0f})'); return t
cst=[costes([s]) for s in (1,2,3,4,5,6,0)]+[np.zeros(len(CLS))]
for i in range(4): by(f'cst{i}',[v for q in zip(cst[2*i],cst[2*i+1]) for v in q])   # por clase*2: dos desplazamientos en cada tabla
o.write('jt:\n')      # clase -> variante, una tabla por desplazamiento
for s in range(7):
    v=[]
    for n,j,k in CLS:
        F,L=j+s<7,k+s>=7; v.append(f'c0_{n}' if s==0 else f'l{int(L)}_{n}' if F else f'f{int(L)}_{n}' if n>1 else 'f1_1')
    o.write(' .addr '+','.join(v)+'\n')
o.close()
o=open('build/hue_assets.inc','w')   # filas vacias por arriba de cada columna de pantalla (7 desplazamientos x 8 columnas por imagen sin espejo; las de los espejos salen de ellas)
by('ahue',[q for m in IM[:NLC:2] for q in m['hue']])
for k,c in (('l','<'),('h','>')): o.write(f'aht{k}: .byte '+','.join(f'{c}(ahue+{i*56})' for i in range(NLC//2))+'\n')
o.close()

# ---- creditos y portada (la musica polifonica vive en CODE para sonar en todas las fases) ----
o=open('build/title_assets.inc','w')
def hgr(im):
    b=scenes.enc(im); m=bytearray(8192)
    for y in range(192):
        a=((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40; m[a:a+40]=b[y*40:y*40+40]
    return bytes(m)
trozo('dibujo',hgr(scenes.s_title())); trozo('logo',hgr(scenes.s_splash()))
TM=['>1 JUGADOR   2 JUGADORES    <> LUCÍA','>1 JUGADOR   2 JUGADORES    <> JASON','1  >2 JUG.  LUCÍA: JOY  JASON: TECLAS','1  >2 JUG.  JASON: JOY  LUCÍA: TECLAS','BOTÓN:JUGAR  R:RADIO  M:MUDO  G:GRABAR','BOTÓN:SEGUIR N:NUEVA R/M:RADIO G:DISCO','G:GRABAR ANTES DE JUGAR   BOTÓN: JUGAR','CONECTA LA PALANCA PARA EL JUGADOR 1']
for i,t in enumerate(map(T,TM)): assert len(t)<=38,(t,len(t)); by(f's_tm{i}',font.enc(t.center(40))+[255])
# opcion GRABAR EN DISQUETE: parejas de filas (graba.s, gmsg)
GM=['PON UN DISQUETE EN LA UNIDAD 1','SE BORRARÁ ENTERO   G: SÍ   ESC: NO','GRABANDO: NO ABRAS LA UNIDAD','¡LISTO! APAGA Y ARRANCA CON ÉL','NO ENCUENTRO LA UNIDAD DE DISCO','DISQUETE PROTEGIDO CONTRA ESCRITURA','','FALLO: ¿HAY DISQUETE? PRUEBA CON OTRO','G: REPETIR   ESC: VOLVER','SE GRABARÁ SIN EL DIBUJO DE PORTADA',' ']
for i,t in enumerate(map(T,GM)): assert len(t)<=38,(t,len(t)); by(f's_gm{i}',([0]*2+[54]*35+[0]*3 if not t else font.enc(t.center(40)))+[255])
o.write('.define GML '+','.join(f's_gm{i}' for i in range(len(GM)))+'\ngml: .lobytes GML\ngmh: .hibytes GML\n')
o.close()
