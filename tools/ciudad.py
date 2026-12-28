# LA CIUDAD: lo que hay entre las pantallas del compositor (tools/escenas.py) y el juego (src/mundo.s).
#   ciudad.py                  comprueba las fichas con lo que piden las misiones y escribe build/t_gui0-5.bin (los guiones de cada distrito),
#                              build/ciudad.inc (tablas de src/mundo.s) y build/mision_textos.inc
#   ciudad.py mira [F.json]    solo comprueba (por defecto, build/escenas.json)
# Coordenadas en puntos. La ficha es la de docs/DISENO.md: 48 bytes.
import sys,os,json
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(AQUI); sys.path.insert(0,AQUI)
import mundo as m, font
from idioma import T
I=m.IDS.index; NO=255; HUECO=254        # HUECO: lo que cabe de guion en la auxiliar (GUIMAX de src/mundo.s, con numero y largo)
def cajas_de(id,b):
    "tipo de las cajas fijas de cada sitio: 0 balas, 3 botiquin, 7 ninguna. Las armas buenas no estan por el suelo: se compran, se ganan o se le quitan a quien las lleva"
    if id in ('RADIO','CLUB'): return [3,7,7]
    if id=='ARMAS': return [7,7,7]                 # aqui se paga
    k=I(id); r=[[0,7,3],[7,0,7],[3,7,0],[0,7,7]][(k*7+k//5)%4]
    if id=='CEN1': r=[0,7,7]
    if id in ('BARCO','YATE','CEN6','CEN5','SALON','AER2','HAB4','FAR4','CEN2'): r=[0,3,0]      # donde se pelea en serio hay con que seguir: lo dificil no es quedarse sin nada
    return [t if b[40+2*i] else 7 for i,t in enumerate(r)]
def sitio_coche(b):
    "donde se deja el coche con el que se llega a una pantalla que no trae ninguno: lejos de huecos, puertas y plataformas bajas"
    mejor=None
    for x in range(56,226,2):
        if any(z and a*2<x+54 and z*2>x-54 for a,z in ((b[12],b[13]),(b[14],b[15]))): continue
        c=sum(max(0,min(z*2,x+52)-max(a*2,x-52))*(3 if y==120 else 1) for y,a,z in zip(b[16:34:3],b[17:34:3],b[18:34:3]) if y>=92)
        c+=sum(400 for p in (4,7) if b[p+2]!=NO and b[p+1]==148 and abs(2*b[p]-x)<62)+abs(x-140)/8
        if mejor is None or c<mejor[0]: mejor=(c,x)
    return mejor[1]//2 if mejor else 0
def mira(F,todo=True):
    "F: {id: ficha}. Lo que las misiones necesitan de cada pantalla. Devuelve la lista de faltas"
    nec=m.necesita(); mal=[]
    for id,b in F.items():
        x=lambda t: mal.append(f'{id}: {t}'); suelo=[(148,0,140)]; pl=[(b[i],b[i+1],b[i+2]) for i in range(16,34,3) if b[i]]; hu=[(b[i],b[i+1]) for i in (12,14) if b[i+1]]
        for h in hu:
            if h[1]-h[0]>20: x(f'hueco de {2*(h[1]-h[0])} puntos: no se salta')
            if h[0]<16 or h[1]>124: x('hueco pegado al borde: se cae al entrar')
        pisa=lambda q,y: any(y==Y and a<=q<=z for Y,a,z in suelo+pl) and not (y==148 and any(a<=q<z for a,z in hu))
        alc={148}                                                   # alturas a las que se llega
        for _ in range(4):
            for Y,a,z in pl:
                if any((Y2-Y<=28) and Y2 in alc and (Y2==148 or any(q[0]==Y2 and a-20<=q[2] and z+20>=q[1] for q in pl)) for Y2 in {148,120,92,64} if Y2>=Y): alc.add(Y)
        cajas=[(b[i],b[i+1]) for i in (40,42,44)]; ene=[(b[i],b[i+1]) for i in (34,36,38)]; n=nec[id]
        for k,(q,y) in enumerate(cajas):
            if q and (not pisa(q,y) or y not in alc): x(f'caja {k} en el aire o sin camino ({2*q},{y})')
        for q,y in ene:
            if q and not pisa(q,y): x(f'enemigo en el aire ({2*q},{y})')
        falta=max(n['cajas'],1 if I(id) in m.PARADA else 0)
        if any(not cajas[k][0] for k in range(falta)): x(f'necesita {falta} sitios de caja')
        if (n['enemigos'] or I(id) in m.PARADA) and not any(q for q,_ in ene): x('necesita un puesto de enemigo')
        dest=[b[i] for i in (6,9)]; pad=m.PADRE.get(id); hijo=[q for q,r in m.PADRE.items() if r==id and q not in m.ARRIBA]
        for h in hijo:
            if I(h) not in dest: x('falta la puerta a '+h)
        if pad and id not in m.ARRIBA and I(pad) not in dest: x('falta la puerta de salida')
        if id in m.COCHES:
            if not b[10]: x('las misiones cuentan con un coche aparcado ('+m.NTIPO[m.COCHES[id]]+')')
            elif b[11]!=m.COCHES[id]: x(f'el coche es {m.NTIPO[b[11]]} y las misiones piden {m.NTIPO[m.COCHES[id]]}')
        if 'CEN4'==id and (64 not in alc or b[3]!=I('CEN5')): x('para subir a la azotea hace falta una plataforma a 64')
        for i in (4,7):
            if b[i+2]!=NO and not pisa(b[i],b[i+1]): x('puerta en el aire')
    return mal
# --- textos cortos del motor (src/mision.s, mc_pue y mc_mod). Los verbos llevan un blanco al final si detras va el sitio
VERBOS=[('ENTRAR','ENTRAR '),('SALIR','SALIR '),('SUBIR','SUBIR '),('BAJAR','BAJAR '),('ARMAS','VER LAS ARMAS'),('PINTAR','PINTURA NUEVA, $400'),('BAILAR','BAILAR'),('HABLAR','HABLAR'),('ROBAR','ROBAR EL COCHE'),('TUYO','SUBIR A TU COCHE'),('CALLE','SALIR A LA CALLE')]
VERBOS=[(n,T(t)) for n,t in VERBOS]
def textos():
    o=['; hecho por tools/ciudad.py: no tocar']+[f'{n}={font.ORDER.index(c)}' for n,c in (('MTIZQ','<'),('MTDER','>'),('MTPUNTO','.'))]
    by=lambda n,d: o.append(f'{n}: .byte '+','.join(map(str,d)))
    B1=T('BOTÓN 1: '); by('mbot',font.enc(B1)); o.append(f'NBOT={len(B1)}'); by('menc',font.enc(T('ENCARGO:'))+[0]); at=0; b=[]
    for n,t in VERBOS: o.append(f'VB{n}={at}'); assert len(t)+len(B1)+(max(len(v) for v in m.NOMBRE.values()) if t[-1]==' ' else 0)<=38; b+=font.enc(t)+[255]; at+=len(t)+1
    by('mverb',b); return '\n'.join(o)+'\n'
def servicios():
    "textos y dibujos de src/servicios.s: el mostrador, la pista de baile y los creditos"
    o=['; hecho por tools/ciudad.py: no tocar']; by=lambda n,d: o.append(f'{n}: .byte '+','.join(map(str,d)))
    def rot(n,l):                                    # fila, columna, texto, 255; ... 255 (rotulos, en src/servicios.s)
        b=[]
        for f,c,t in l: assert c+len(t)<=40; b+=[f,c]+font.enc(t)+[255]
        by(n,b+[255])
    M=lambda f,t: (f,(40-len(t))//2,t)
    rot('strot',[M(4,T('LA ARMERÍA'))]+[(6+i,9,f'{t:17}${c*100}') for i,(c,_,t) in enumerate(m.TIENDA)]+[(6+len(m.TIENDA),9,T('SALIR')),M(12,T('ARRIBA/ABAJO   BOTÓN 1: SÍ'))])
    C=['VICE CITY','UN JUEGO DE RICARDO GRAÑA','','POR ORDEN DE DEUDAS:','RAY, LA JEFA, EL CUBANO Y TITO','EL CAPITÁN, QUE SE MAREA','EL BECARIO, SIN COBRAR','REGINA, A SU PESAR','LA MADRE DE RAY, OYENTE NÚMERO 1','','GRACIAS POR JUGAR','','LA CIUDAD SIGUE: HAY ENCARGOS','BOTÓN 1: VOLVER A LA CALLE']
    rot('scrot',[(3+i,(40-len(t))//2,t) for i,t in enumerate(map(T,C)) if t]); o.append(f'NART={len(m.TIENDA)}')
    iz=['.....##.......','....###.......','...####.......','..#############','.##############','###############','###############','.##############','..#############','...####.......','....###.......','.....##.......']
    iz=[(q+'.'*14)[:14] for q in iz]; ar=['......##......','.....####.....','....######....','...########...','..##########..','.############.','.....####.....','.....####.....','.....####.....','.....####.....','.....####.....','.....####.....']
    F=[iz,[q[::-1] for q in iz],ar,ar[::-1]]; by('bflec',[sum(1<<k for k in range(7) if q[7*c+k]=='#') for f in F for q in f for c in (0,1)])
    return '\n'.join(o)+'\n'
def main():
    import escenas
    C=escenas.compila(); F={e.id:e.ficha() for e in C.esc}; G={e.id:b for e,b in zip(C.esc,C.be)}; mal=mira(F)
    if mal: sys.exit('FICHAS: '+'; '.join(mal))
    falta=[q for q in m.IDS if q not in F]; assert not falta,('pantallas sin dibujar',falta)
    op=[]; cx=[]
    for e in C.esc:
        b=G[e.id]; at=len(e.cab); k=0; tipo=None
        for o in e.g.o:
            if isinstance(o[0],int) and 0xF4<=o[0]<=0xF7: k=at; tipo=o[0]-0xF4
            at+=len(C.cod(o))
        assert at==len(b)-1 and (not k or (b[k]==0xF4+tipo and 2*b[k+1]==2*F[e.id][10])),e.id
        hay=I(e.id) in m.PARADA; x=0
        if not k and hay: k=len(b)-1; x=sitio_coche(F[e.id])
        assert len(b)+4<=HUECO,(e.id,len(b)); op.append(k+2 if k and (x or F[e.id][10]) else 0); cx.append(x)
    tp=[cajas_de(q,F[q]) for q in m.IDS]
    lim=[]
    for k,(d,l) in enumerate(escenas.DISTRITOS.items()):
        l=l.split(); n=[I(q) for q in l]; assert n==list(range(n[0],n[0]+len(n))),'los distritos van seguidos'; lim.append(n[0])
        open(f'{RAIZ}/build/t_gui{k}.bin','wb').write(bytes(v for q in l for v in (I(q),len(G[q]),*G[q]))+b'\xff')
    o=['; hecho por tools/ciudad.py: no tocar']; by=lambda n,d: (o.append(n+':'),o.extend(' .byte '+','.join(f'${v:02X}' for v in d[i:i+16]) for i in range(0,len(d),16)))
    by('dlim',lim); by('cocho',op); by('cochx',cx)
    for i in range(3): by(f'ctt{i}',[t[i] for t in tp])
    open(RAIZ+'/build/ciudad.inc','w').write('\n'.join(o)+'\n'); open(RAIZ+'/build/mision_textos.inc','w').write(textos()); open(RAIZ+'/build/servicios_textos.inc','w').write(servicios())
    P=escenas.Guion('portada',False); escenas._g.append(P)      # el rotulo de la portada que sale al volver de una partida (src/portada.s)
    escenas.rect(14,5,252,42,escenas.NEGRO,escenas.FILO_CONTORNO); escenas.texto('GTA VI',22,12,escenas.LISO,3,4); escenas.texto('VICE CITY',146,13,escenas.NEON,2,2); escenas.texto('BY RICARDOSTUDIO.COM',138,33)
    escenas._g.pop(); q=[v for r in P.o for v in C.cod(r)]+[0]; open(RAIZ+'/build/portada_assets.inc','w').write('; hecho por tools/ciudad.py: no tocar\nprot: .byte '+','.join(map(str,q))+f'\nNPROT={len(q)}\n')
    print(f'  ciudad: {len(F)} pantallas; el guion mas largo, {max(map(len,G.values()))} bytes; coche propio en '+' '.join(f'{q}:{2*x}' for q,x in zip(m.IDS,cx) if x))
if __name__=='__main__':
    if sys.argv[1:2]==['mira']:
        d=json.load(open((sys.argv[2:] or [RAIZ+'/build/escenas.json'])[0])); r=mira({k:v['ficha'] for k,v in d.items()}); print('\n'.join(r) or 'todo lo que piden las misiones esta'); sys.exit(bool(r))
    main()
