# LAS FIGURAS: Lucia, Jason, el policia y lo que lanzan. Todo a tamano real (44x50 puntos), con tres valores por punto:
#   0 = no se pinta (se ve el fondo)    1 = blanco    2 = negro que tapa el fondo (pelo, vaquero, cazadora)
# El contorno negro de un punto que rodea a la figura lo pone tools/sprites.py. Los cuerpos salen de un esqueleto cuyas articulaciones
# se dan a mano en cada fotograma; las cabezas son dibujos escritos punto a punto. Lo negro lleva siempre un filo blanco por dentro:
# asi se lee igual sobre una fachada clara, de dia, que sobre el cielo de la noche.
import numpy as np, math
from PIL import Image, ImageDraw
W,H,Q=44,50,8       # ancho, alto y submuestras por punto
def vecinos(a,ocho=True):   # los puntos y los que los tocan
    m=a.copy()
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if ocho or not (dx and dy):
                r=np.zeros_like(a); r[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=a[max(0,-dy):H+min(0,-dy),max(0,-dx):W+min(0,-dx)]; m|=r
    return m
def forma(*partes,corte=.5):    # union de poligonos [(x,y)...] y capsulas (a,b,ancho en a,ancho en b) -> puntos
    im=Image.new('L',(W*Q,H*Q),0); d=ImageDraw.Draw(im); P=lambda p:(p[0]*Q,p[1]*Q)
    for p in partes:
        if len(p)==4 and isinstance(p[2],(int,float)):
            a,b,u,v=p; n=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; x,y=(b[1]-a[1])/n,-(b[0]-a[0])/n
            d.polygon([P((a[0]+x*u/2,a[1]+y*u/2)),P((b[0]+x*v/2,b[1]+y*v/2)),P((b[0]-x*v/2,b[1]-y*v/2)),P((a[0]-x*u/2,a[1]-y*u/2))],fill=255)
            for q,r in ((a,u/2),(b,v/2)): d.ellipse([*P((q[0]-r,q[1]-r)),*P((q[0]+r,q[1]+r))],fill=255)
        else: d.polygon([P(q) for q in p],fill=255)
    return np.asarray(im.resize((W,H),Image.BOX))>=255*corte
class Fig:
    def __init__(s): s.a=np.zeros((H,W),int)
    def pon(s,f,tinta,sep=True):     # tinta: 'b' blanco, 'n' negro con filo blanco, 'k' negro a secas, 't' tramado con filo
        if tinta=='m':      # manga negra sobre cuerpo negro: filo solo donde da al aire y por delante, para no llenarlo de rayas
            aire=vecinos(s.a==0,False); der=np.zeros_like(f); der[:,:-1]=~f[:,1:]; q=f&(aire|der); s.a[f]=2; s.a[q&vecinos(~f,False)]=1; return
        if sep: s.a[vecinos(f)&~f&(s.a>0)]=2         # una raya negra lo separa de lo que tiene detras
        dentro=~vecinos(~f,False); dentro[[0,-1]]=0; dentro[:,[0,-1]]=0
        if tinta=='b': s.a[f]=1
        elif tinta=='k': s.a[f]=2
        else: s.a[f]=1; s.a[f&dentro]=2
        if tinta=='u':       # uniforme: el filo de delante, doble, para que se vea de noche
            g=np.zeros_like(f); g[:,:-2]=~f[:,2:]; s.a[f&dentro&g]=1
        if tinta=='t': g=np.indices((H,W)).sum(0)%2; s.a[f&dentro&(g==0)]=1
    def mapa(s,x,y,*filas,sep=True):    # dibujo punto a punto: '#' blanco, 'o' negro, '.' nada
        f=np.zeros((H,W),bool); v=np.zeros((H,W),int)
        for j,r in enumerate(filas):
            for i,c in enumerate(r):
                if c in '#o' and 0<=y+j<H and 0<=x+i<W: f[y+j,x+i]=1; v[y+j,x+i]=1 if c=='#' else 2
        if sep: s.a[vecinos(f)&~f&(s.a>0)]=2
        s.a[f]=v[f]
def rodilla(c,t,l1,l2,lado=1):  # articulacion de en medio de una pierna (lado=1: dobla hacia delante) o un brazo (-1)
    dx,dy=t[0]-c[0],t[1]-c[1]; d=max(1e-6,min(math.hypot(dx,dy),l1+l2-.01)); k=(l1*l1-l2*l2+d*d)/(2*d); h=math.sqrt(max(0,l1*l1-k*k)); n=math.hypot(dx,dy) or 1; dx/=n; dy/=n
    return (c[0]+dx*k+dy*h*lado, c[1]+dy*k-dx*h*lado)
# --- cabezas: miran a la derecha. La fila de abajo es el cuello ---
LUCIA=('....####..',
       '..##oooo#.',
       '.#ooooooo#',
       '#oooooo##.',
       '#oooo##o#.',
       '#ooo######',
       '.#oo#####.',
       '..#o###oo.',
       '...#####..',
       '....###...')
JASON=('..oooooo..',       # pelo corto y negro con un solo brillo, y barba: con mas blanco arriba parecia una capucha o una gorra
       '.ooo##ooo.',
       '.oo#ooooo.',
       '.oooo####.',
       '.ooo##oo#.',
       '.oo#######',
       '.o#######.',
       '..oooo##o.',
       '..#oooooo.',
       '...#oooo..')
POLI=('..#######..',     # gorra de plato: copa ancha con la chapa, cinta negra y visera
      '.#########.',
      '.#####oo###',
      '..####oo##.',
      '..oooooooo.',
      '..#oo######',
      '..o##oooooo',
      '..#o#######',
      '..#######..',
      '...######..',
      '....####...')
# Las otras dos cabezas del policia: mismo cuerpo, y src/render.s cambia solo las filas de arriba. Tienen que caber dentro de la suya
# (contorno incluido) y acabar en las mismas dos filas de cuello; tools/sprites.py lo comprueba.
MATON=('...##.##...',     # sombrero de fieltro y bigote
       '..#######..',
       '..#######..',
       '..#######..',
       '..ooooooo..',
       '###########',
       '..oo##oo#..',
       '..#o#######',
       '..###oooo..',
       '...######..',
       '....####...')
REGINA=('...#####...',    # la jefa: melena rubia
        '..#######..',
        '.##o######.',
        '.#o####o##.',
        '.#o###o##..',
        '.#o##o#o##.',
        '.#o##o#####',
        '.##o#o####.',
        '..#o#o#oo..',
        '...######..',
        '....####...')
CABEZAS=dict(l=LUCIA,j=JASON,p=POLI,m=MATON,r=REGINA)
L_QUIETA=('.......####.......',      # desde (12,4): peso en la pierna de atras, mano en la cadera
          '.....##oooo#......',
          '...##ooooooo#.....',
          '..#o##ooooo##.....',
          '.#ooo#ooo##o#.....',
          '.#ooo#oo######....',
          '.#ooo.#o#####.....',
          '.#oo#.#o###oo.....',
          '.#oo#..#####......',
          '.#ooo#..###.......',
          '..#oo#ooooo.......',
          '..#oo####o##oo....',
          '..#o######o###o...',
          '...#o#####o####o..',
          '...oo####oo###o##.',
          '..oo####o#####o##.',
          '.oo###oo######o##.',
          'oo###oo.#####oo##.',
          '####oo..#####oo##.',
          '####o...#####oo##.',
          'o####ooo####oo##..',
          '.o#####oooooo##...',
          '..oo###o#ooooo#...',
          '....ooo#oooooo#...',
          '....#oooooooooo#..',
          '....#ooooooooooo#.',
          '....#ooooo#oooo#..',
          '....#oooo#ooooo#..',
          '....#oooo#oooo#...',
          '....#oooo#oooo#...',
          '....#oooo#oooo#...',
          '....#oooo#oooo#...',
          '....#oooo#oooo#...',
          '....#ooo#o#ooo#...',
          '....#ooo#o#ooo#...',
          '....#ooo#.#ooo#...',
          '....#ooo#.#ooo#...',
          '....#ooo#.#ooo#...',
          '....ooooo.ooooo...',
          '....####o.####o...',
          '....####o.####o...',
          '....#####o#####o..',
          '...#######o######.',
          '...#######o#######')
BOTA=((-1.9,-1.9),(1.7,-1.9),(1.9,.2),(4.3,1.3),(4.5,3),(-2.1,3))
ZAPA=((-2.1,-1.3),(1.9,-1.3),(4.7,.8),(4.9,3),(-2.3,3))
TOCADO=('.oo###....',       # la cabeza se va hacia atras, con la boca abierta
        'ooo####.#.',
        'oooo##o##.',
        'oo#o#####.',
        'ooo####oo.',
        '.oo#####..',
        '...###o...',
        '....###...')
def cuerpo(quien,hip,sh,piernas,brazos,cab,cola=None,extra=None,l=9.2):
    "piernas=((tobillo,punta)...), brazos=(codo,mano)...: primero lo del lado lejano y luego lo cercano"
    f=Fig(); luc=quien=='l'; jas=quien=='j'
    gl=(5.6,4.8,3.9) if luc else (5.8,4.9,4.4)
    dx,dy=hip[0]-sh[0],hip[1]-sh[1]
    def brazo(b,lejos):
        if not b: return
        co,ma=b; o=(sh[0]+(1.4 if lejos else -.8),sh[1]+.6)
        if luc: f.pon(forma((o,co,3.2,2.9),(co,ma,2.8,2.4),(ma,ma,3.2,3.2)),'b')
        elif jas: f.pon(forma((co,ma,3,2.8)),'b'); f.pon(forma((o,co,4.8,4.4)),'n' if lejos else 'm')
        else:
            f.pon(forma((o,co,4.4,4),(co,ma,3.4,2.8),(ma,ma,3.4,3.4)),'b')
            if lejos: return
            m=forma((o,co,4.4,4)); q=forma((co,ma,3.4,2.8))&vecinos(m,False)&~m; f.a[q]=2      # la manga corta acaba en el codo
    brazo(brazos[0],True)
    for i,(t,p) in enumerate(piernas):
        t=(t[0],hip[1]+(t[1]-hip[1])*.95)
        c=(hip[0]+(.9 if i==0 else -.6),hip[1]); ro=rodilla(c,t,l,l); a=math.radians(p); co,si=math.cos(a),math.sin(a)
        seg=[(c,ro,gl[0],gl[1]),(ro,t,gl[1],gl[2])]; pie=[[(t[0]+x*co-y*si,t[1]+x*si+y*co) for x,y in (BOTA if luc else ZAPA)]]
        if i==1: seg.append([(hip[0]-3.5,hip[1]-3),(hip[0]+3.2,hip[1]-3),(hip[0]+3,hip[1]+1.5),(hip[0]-3.4,hip[1]+1.5)])
        f.pon(forma(*seg),'n' if luc else 'b'); f.pon(forma(*pie),'b' if luc or jas else 'n')
        if jas and i==1: x,y=int(hip[0]),int(hip[1]); f.a[y,x+1]=f.a[y+1,x]=f.a[y+2,x-1]=2       # bolsillo
    if luc: f.pon(forma([(sh[0]-3.2,sh[1]-1.2),(sh[0]+2.4,sh[1]-1.2),(sh[0]+3.8+dx*.3,sh[1]+dy*.34),(hip[0]+2.5,hip[1]-2.4),(hip[0]-2.9,hip[1]-2.4),(sh[0]-3.4+dx*.2,sh[1]+dy*.3)]),'b')
    elif jas:
        f.pon(forma([(sh[0]-4.8,sh[1]-1.2),(sh[0]+3.8,sh[1]-1.2),(sh[0]+4.8+dx*.3,sh[1]+dy*.35),(hip[0]+3.4,hip[1]-1.6),(hip[0]-3.7,hip[1]-1.6),(sh[0]-5+dx*.2,sh[1]+dy*.3)]),'n')
        f.pon(forma([(sh[0]+.8,sh[1]-1.2),(sh[0]+3.8,sh[1]-1.2),(sh[0]+4.8+dx*.3,sh[1]+dy*.35),(hip[0]+3.4,hip[1]-2),(hip[0]+1,hip[1]-2)]),'b')
    else:       # camisa o traje claro, cinturon con hebilla y pistolera
        q=forma([(sh[0]-4.6,sh[1]-1.2),(sh[0]+3.8,sh[1]-1.2),(sh[0]+4.6+dx*.3,sh[1]+dy*.35),(hip[0]+3.4,hip[1]-1.2),(hip[0]-3.9,hip[1]-1.2),(sh[0]-4.8+dx*.2,sh[1]+dy*.3)]); f.pon(q,'b')
        y=round(hip[1]-2.4); x=round(hip[0]); f.a[y:y+2][q[y:y+2]]=2; f.a[y:y+2,x+2]=1; f.a[y+2:y+5,x-2:x]=2
    if cola: x,y=cab; g=(3.2,4.4,2.4); p=[(x+a,y+b) for a,b in cola]; f.pon(forma((p[0],p[1],g[0],g[1]),(p[1],p[2],g[1],g[2])),'n')
    f.mapa(cab[0],cab[1],*(CABEZAS.get(quien) or TOCADO))
    if cola: x,y=round(p[0][0]),round(p[0][1]); f.a[y-1:y+1,x-2:x+1]=1       # la goma del pelo une la coleta a la cabeza
    brazo(brazos[1],False)
    if extra: extra(f)
    return f.a
def caido():        # boca arriba, un brazo flojo y una rodilla doblada. Vale para todos: enemigos y jugadores
    f=Fig()
    f.pon(forma(((25,44),(30,45.4),4.6,3.8),((30,45.4),(34,45.6),3.8,3.4)),'b'); f.mapa(34,41,'.##.','#oo#','#oo#','#oo#','#oo#','###.')       # pierna estirada, la punta del pie hacia arriba
    f.pon(forma(((25,43.4),(28.8,36.4),5.4,4.6),((28.8,36.4),(30,44),4.6,4)),'b'); f.mapa(28,43,'#oo#.','#ooo#','#####')                     # rodilla en alto
    f.pon(forma([(13,41),(19,39.4),(26,40.8),(26,47),(13,47)]),'b'); f.a[41:47,23:25][f.a[41:47,23:25]>0]=2                                  # tronco y cinturon
    f.pon(forma(((15.4,43),(21,44.6),3.4,3),((21,44.6),(20.6,46.4),2.6,2)),'b')
    f.mapa(5,37,'....##...','.######..','##o#o###.','#oo####..','#ooo###o#','#oooo####','.#ooo###.','..#oo##..')      # la cara mira al cielo
    return f.a
def ciclo(quien,K,n,cab,colas=(None,)):      # media zancada en K; la otra media es la misma con los lados cambiados
    out=[]
    for i in range(n):
        hip,sh,l,c,bl,bc=K[i%len(K)]
        if i>=len(K): l,c=c,l; bl,bc=(bc,bl) if bl else (bl,bc)
        out.append(cuerpo(quien,hip,sh,(l,c),(bl,bc),(round(sh[0]+cab[0]),round(sh[1]+cab[1])),colas[i%len(colas)]))
    return out
ANCLA={}; OTRAS={}   # fotograma del policia -> columna de su cabeza; y el mismo fotograma con las otras dos cabezas
def figuras():
    #      cadera      hombros     (tobillo,punta) lejos        cerca                brazo lejos (codo,mano)      cerca
    F=ciclo('l',[((20.5,27.4),(24,16),((11.5,38),65),((29.2,44.4),-14),((28.8,20.6),(32.8,16.4)),((16.4,19.6),(15.8,25))),       # 0 contacto: el talon llega delante
       ((20.5,28.8),(24.4,17.8),((14.8,40),55),((24.4,45.6),0),((28.6,22.8),(32.6,19.2)),((16.4,22.6),(16.8,28))),        # 1 apoyo: la rodilla recoge el peso, lo mas bajo
       ((20.5,27),(24,15.6),((24.2,40),20),((18.6,45.4),10),None,((22.8,21.6),(27.4,24))),                                 # 2 paso: la otra rodilla sube
       ((20.5,25.2),(24.4,13.8),((30.8,36.6),-12),((11.4,42.4),50),((15.8,17.4),(15.2,22.8)),((29,18.4),(31.6,14.2)))],8,(-2.6,-11.6),  # 3 vuelo: el pie de atras acaba de empujar
       [((1,3),(-4,2),(-8,4.6)),((1,3),(-3.4,1.2),(-6.6,.6)),((1,3),(-3.4,3),(-6.6,1.2)),((1,3),(-4,3.6),(-7.2,6.2))])
    def hecho(x,y,*m): f=Fig(); f.mapa(x,y,*m); return f.a
    F.append(hecho(12,4,*L_QUIETA))
    F.append(cuerpo('l',(20,25),(23.2,13.8),(((11.5,39),55),((28,35.4),8)),(((29,15),(32.6,10.4)),((17,17.4),(12.6,20))),(21,2),((1,3),(-4,1.4),(-7,5))))
    F.append(cuerpo('j',(20.8,26.4),(20.6,15.2),(((26,44.8),0),((16,44.8),0)),(((27,20.4),(28.2,25.8)),((14,20.8),(14.4,26.8))),(16,4)))
    F.append(cuerpo('j',(20,25),(23.2,13.8),(((11.5,39),55),((28,35.4),8)),(((29,15),(32.6,10.4)),((17,17.4),(12.6,20))),(20,1)))
    F+=ciclo('j',[((20.5,27.4),(24.2,16),((11.4,38.8),62),((29.2,44.4),-14),((28.4,20.6),(32.2,17)),((17.8,20.8),(17,26.4))),    # 0 contacto
       ((20.5,26.8),(23.8,15.2),((25,38.4),12),((19.6,45.4),8),None,((21.4,21.6),(28.4,22.2)))],4,(-4.2,-11.4))                       # 1 paso: la otra rodilla, arriba
    P=[((20.5,27.8),(21.4,16.4),((13.2,43.6),32),((28.2,44.8),-12),((26.2,21.2),(30.2,24.8)),((15.8,21),(13.6,26))),      # 32 puntos por ciclo: 8 por dibujo, lo que anda mientras se ve
       ((20.5,27),(21.4,15.4),((15.4,41.4),40),((21,45.4),0),None,((18.6,21.6),(19.4,27.2)))]
    F+=ciclo('p',P,4,(-4.6,-11.6))
    for i in range(4): ANCLA[16+i]=round(P[i&1][1][0]-4.6); OTRAS[16+i]=[ciclo(q,P,4,(-4.6,-11.6))[i] for q in 'mr']
    F.append(hecho(18,20,'#..#..#','.#.#.#.','..###..','#######','..###..','.#.#.#.','#..#..#'))      # 20 chispa
    F.append(hecho(20,20,'#'))        # 21 sin uso (antes, la bailarina): nadie la dibuja
    def arma(f): f.mapa(31,17,'.########','.########','.##......','.##......')
    F.append(None); OTRAS[22]=[cuerpo(q,(17.4,27.4),(17.6,16.2),(((25,45.6),0),((12.6,45.6),0)),(((25,18.6),(31,18.8)),((24.4,19),(31,18.8))),(14,3),extra=arma) for q in 'pmr']
    F[22]=OTRAS[22].pop(0); ANCLA[22]=14        # 22 apunta
    F.append(cuerpo('t',(21.4,28.2),(16.6,17.6),(((28.4,43.6),-20),((20.4,45.6),0)),(((25,16),(31.6,11.6)),((11.4,22),(5,19.6))),(8,6)))       # 23 alcanzado (cualquiera de los enemigos: sin gorra)
    F.append(caido())       # 24
    F.append(hecho(22,20,               # 25 brazo con pistola y fogonazo (encima del jugador que dispara)
 '...............#...',
 '###.........#..#..#',
 '#####ooooooo.#.#.#.',
 '######o#####..###..',
 '######o#####.######',
 '.#####o##.....###..',
 '..###oo##....#.#.#.',
 '............#..#..#',
 '...............#...'))
    F.append(hecho(22,20,               # 26 punetazo
 '..........###.',
 '####.....#####',
 '#########o####',
 '.########o####',
 '..........###.'))
    F.append(hecho(17,20,'##########','##########'))    # 27 bala
    F.append(hecho(15,20,               # 28 perdigones
 '.......##...',
 '..##.......#',
 '.....##..#..',
 '##.......##.',
 '....##......',
 '........##..'))
    return F
