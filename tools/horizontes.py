# Horizontes de los seis distritos, como guiones de unos 200 bytes que dibuja el 65C02 (src/horizonte.s) en la memoria auxiliar.
# compone() es el mismo algoritmo en Python: sirve para verlos y para comprobar que el juego dibuja exactamente lo mismo.
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
F0,F1=22,85            # filas que cambian; las de arriba son cielo liso y el retrovisor
# tramas: 4 filas de 2 columnas de 7 puntos (bit 0 = izquierda)
def b(s): return sum((c=='#')<<i for i,c in enumerate(s))
def P(*f): return [v for r in f for v in ((b(r[:7]),b(r[7:14])) if len(r)==14 else (b(r),b(r)))]
PAT=dict(
 NEGRO=P(*['.......']*4), BLANCO=P(*['#######']*4),
 MEDIO=P('#.#.#.#.#.#.#.','.#.#.#.#.#.#.#','#.#.#.#.#.#.#.','.#.#.#.#.#.#.#'),
 CUARTO=P('#...#...#...#.','..............','..#...#...#...','..............'),
 OCTAVO=P('#......#......','..............','...#......#...','..............'),
 CLARO=P('.###.###.###.#','##############','##.###.###.###','##############'),
 VENT=P('.......','.##.##.','.##.##.','.......'),
 VENR=P('..............','.##......##...','.##......##...','..............'),
 PISOS=P('#######','.......','.#.#.#.','.......'),
 BANDAS=P('#######','#######','.......','.......'),
 CHAPA=P(*['#.#.#.#']*4),
 MAR=P('..............','.....####.....','..............','##.........###'),
 ARENA=P('#######','##.####','#######','#####.#'),
 DIAV=P('#######','#..#..#','#..#..#','#######'),
 DIAR=P('##############','###..#####..##','###..#####..##','##############'),
 SOL=P('#######','#######','#######','.......'),
 CELOSIA=P('#..#..#','.##.##.','#..#..#','.##.##.'),
 REFLEJO=P('..#####.#####.','.......','.####...####..','.......'),
)
PN={n:i for i,n in enumerate(PAT)}
# mapas de bits: filas de texto; el ancho se redondea a columnas de 7
BM={}
def bm(n,*f): BM[n]=f
bm('palma','......###...###......','...######.#######....','..###..#####...###...','.##..#########...##..','##.###..##..####..#..','#.##...###....##..#..','..#...#.##.....#.....','.....#..##......#....','........##...........','........##...........','.......##............','.......##............','.......##............','......##.............','......##.............','......##.............','......##.............','.....##..............')
bm('barco','..................#...........................#...','..................#...........................#...','..............#########.......................#...','..............#.#.#.#.#.......................#...','..............#########...###.###.###.###.....#...','..............#.#.#.#.#...###.###.###.###.....#...','..............#########...###.###.###.###...######','##################################################','#################################################.','.###############################################..','..#############################################...','...###########################################....')
bm('torre','.....##.......','.....##.......','.....##.......','...########...','..##########..','..#.#.##.#.#..','..#.#.##.#.#..','..##########..','...########...','.....####.....','.....#..#.....','.....####.....','.....#..#.....','.....####.....','.....#..#.....','.....####.....','.....#..#.....','.....####.....','.....#..#.....','.....####.....','....######....','....######....')
bm('faro','.....####.....','....######....','...#......#...','...#.####.#...','...#.####.#...','...########...','....######....','.....####.....','.....####.....','.....#..#.....','....##..##....','....######....','....######....','....######....','....#....#....','....#....#....','...########...','...########...','...########...','...########...','...#......#...','...#......#...','..##########..','..##########..','..##########..')
bm('cupula','......#.......','......#.......','.....###......','...#######....','..#########...','..#########...','.###########..','.#.#.#.#.#.#..','.###########..','.#.#.#.#.#.#..','.###########..','.###########..')
bm('cipres','...#...','...#...','..###..','..###..','..###..','..###..','.#####.','.#####.','.#####.','.#####.','.#####.','#######','.#####.','#######','...#...','...#...')
bm('vela','......#.......','.....###......','....#.###.....','...##.####....','..###.#####...','.####.######..','......#.......','.############.','..##########..')
BN={n:i for i,n in enumerate(BM)}
# guiones
FIN,FONDO,TRAP,RECT,EDIF,MAPA,PUNTOS,DISCO=range(8)
def u(x): return int(x//2)        # las x se dan en puntos y se guardan en parejas
class H:
    def __init__(s,nombre,tapa): s.n=nombre; s.tapa=tapa; s.o=[]     # tapa: byte de las filas 0..21
    def fondo(s,*bandas):               # (hasta que fila, trama)
        s.o.append([FONDO]+[v for f,p in bandas for v in (f,PN[p])]); assert bandas[-1][0]==F1; return s
    def trap(s,y,n,xl,xr,dl,dr,p):      # xl..xr (incluidos) y lo que se mueve cada lado por fila, en puntos
        q=lambda d:int(round(d*16))&255; s.o.append([TRAP,y,n,u(xl),u(xr),q(dl),q(dr),PN[p]]); return s
    def rect(s,y,n,xl,xr,p): s.o.append([RECT,y,n,u(xl),u(xr),PN[p]]); return s
    def edif(s,xl,xr,y,p):              # tejado, un canto negro a cada lado y ventanas hasta el horizonte; en columnas enteras
        c=round(xl/7); s.o.append([EDIF,c,max(2,round((xr+1)/7)-c),y,PN[p]|(p[:3]=='DIA')<<7]); return s
    def mapa(s,n,c,y,inv=0): s.o.append([MAPA,BN[n]|inv<<7,c,y]); return s     # columna de 7 puntos
    def puntos(s,n,semilla,hasta=54): s.o.append([PUNTOS,n,semilla,hasta]); return s
    def disco(s,cx,y,g,p): s.o.append([DISCO,u(cx),y,g,PN[p]]); return s       # g=1 radio 20, g=2 radio 10
    def bytes(s): return bytes(v for o in s.o for v in o)+b'\0'
CIRC=[max(1,round((20*20-(k-19.5)**2)**.5/2)) for k in range(20)]    # medio ancho (en parejas) de cada fila de un cuarto de circulo
def compone(g):    # -> 85 filas de 40 bytes
    M=[[0]*40 for _ in range(F1)]; pats=list(PAT.values()); pts=list(BM.values())
    for y in range(F0): M[y]=[g.tapa]*40
    def hl(y,l,r,p):    # l y r en parejas de puntos, incluidos; se recorta a la pantalla y a las filas utiles
        if not F0<=y<F1 or r<0 or l>139 or r<l: return
        l=max(l,0); r=min(r,139); pr=pats[p][2*(y&3):][:2]
        for x in range(2*l,2*r+2):
            c,k=divmod(x,7); M[y][c]=M[y][c]&~(1<<k)|pr[c&1]&(1<<k)
    for o in g.o:
        k,a=o[0],o[1:]
        if k==FONDO:
            y=F0
            for f,p in zip(a[::2],a[1::2]):
                while y<f: hl(y,0,139,p); y+=1
        elif k in(TRAP,RECT):
            if k==RECT: a=a[:4]+[0,0]+a[4:]
            y,n,l,r,dl,dr,p=a; s=lambda v:v-256*(v>127); l=l*32+16; r=r*32+16
            for _ in range(n): hl(y,l>>5,r>>5,p); l+=s(dl); r+=s(dr); y+=1
        elif k==EDIF:
            c,n,t,p=a; M[t-1][c:c+n]=[0]*n; M[t][c:c+n]=[0 if p&128 else 127]*n; assert c+n<=40
            for y in range(t+1,F1): M[y][c:c+n]=[pats[p&127][2*(y&3)+(x&1)]&(126 if x==c else 63 if x==c+n-1 else 127) for x in range(c,c+n)]
        elif k==MAPA:
            f=pts[a[0]&127]; W=(len(f[0])+6)//7
            for j,row in enumerate(f):
                for c in range(W):
                    v=b(row[c*7:c*7+7]); y=a[2]+j
                    if F0<=y<F1 and 0<=a[1]+c<40: M[y][a[1]+c]=M[y][a[1]+c]&~v if a[0]&128 else M[y][a[1]+c]|v
        elif k==PUNTOS:
            n,s,h=a
            def rn():
                nonlocal s; s=(s<<1)^(0x11D if s&128 else 0); return s
            for _ in range(n):
                y=F0+(rn()&31); c=rn()&63; v=1<<(rn()&7)
                if y<h and c<40 and v<128: M[y][c]^=v
        elif k==DISCO:
            cx,y,g_,p=a
            for q in range(0,40,g_):
                w=CIRC[q if q<20 else 39-q]//g_; hl(y,cx-w,cx+w-1,p); y+=1
    return M
D=[]
def dist(n,tapa=0): h=H(n,tapa); D.append(h); return h
# 0 CENTRO: rascacielos de noche, luna
h=dist('CENTRO').fondo((66,'NEGRO'),(74,'OCTAVO'),(80,'CUARTO'),(85,'MEDIO')).puntos(40,77)
h.disco(222,24,2,'BLANCO').disco(214,22,2,'NEGRO')
for x0,x1,t in ((0,16,62),(34,52,58),(70,86,66),(108,126,60),(150,166,64),(188,204,58),(232,248,66),(262,279,60)): h.edif(x0,x1,t,'VENR')
h.edif(14,34,44,'VENT').edif(52,72,50,'PISOS').edif(86,108,36,'VENR').rect(28,8,96,97,'BLANCO').edif(126,150,46,'VENT').edif(166,188,38,'CHAPA').rect(32,6,172,181,'BLANCO').rect(27,5,176,177,'BLANCO').edif(204,232,52,'VENT').edif(248,266,42,'PISOS')
# 1 PLAYA: el sol en el mar, hoteles art deco a la derecha y palmeras
h=dist('PLAYA').fondo((40,'NEGRO'),(56,'OCTAVO'),(64,'CUARTO'),(72,'MEDIO'),(85,'MAR')).disco(112,33,1,'SOL').rect(72,13,0,279,'MAR').rect(73,12,92,131,'REFLEJO').rect(72,1,0,279,'BLANCO')
h.edif(196,216,56,'PISOS').rect(50,6,204,207,'BLANCO').edif(218,244,48,'BANDAS').rect(40,8,228,233,'BLANCO').edif(246,262,58,'VENT').edif(262,279,52,'PISOS')
h.rect(82,3,0,279,'BLANCO').mapa('palma',1,48).trap(66,19,8,10,0,0,'BLANCO').mapa('palma',24,55).trap(73,12,170,172,0,0,'BLANCO').mapa('vela',8,65)
# 2 PUERTO: gruas portico, carguero y agua
h=dist('PUERTO').fondo((62,'NEGRO'),(72,'OCTAVO'),(85,'MAR')).puntos(26,19,48)
def grua(h,x,y,l):   # patas, pluma y tirantes
    h.trap(y,85-y,x,x+3,0,0,'BLANCO').trap(y,85-y,x+22,x+25,0,0,'BLANCO').rect(y,3,x-l,x+40,'BLANCO').rect(y+12,2,x,x+25,'BLANCO').trap(y-12,12,x+11,x+11+l//12,-(l+11)/12,-(l+11)/12,'BLANCO').trap(y-12,12,x+11,x+13,29/12,29/12,'BLANCO').rect(y-12,12,x+11,x+13,'BLANCO').rect(y+3,9,x-l//2,x-l//2+1,'BLANCO').rect(y+12,6,x-l//2-6,x-l//2+7,'CHAPA')
h.mapa('barco',12,64).rect(74,2,70,160,'NEGRO')
grua(h,44,44,38); grua(h,214,40,52)
for x0,t in ((0,76),(0,68),(232,77),(248,77),(240,70)): h.rect(t,8,x0,x0+15,'BLANCO').rect(t+1,6,x0+1,x0+14,'CHAPA')
h.rect(84,1,0,279,'BLANCO')
# 3 LA HABANA: de dia, casas bajas, cupula y nubes
h=dist('LA HABANA',0x7F).fondo((85,'BLANCO'))
h.trap(30,5,40,60,-3,4,'CLARO').trap(35,3,26,80,2,-2,'CLARO').trap(38,4,170,190,-4,5,'CLARO').trap(42,3,152,214,3,-3,'CLARO')
h.trap(58,27,0,60,0,2.4,'MEDIO').trap(64,21,190,279,-3,0,'MEDIO')
h.edif(119,146,58,'DIAV')
for x0,x1,t,p in ((0,22,66,'DIAV'),(24,50,72,'DIAR'),(52,70,64,'DIAV'),(72,98,74,'DIAR'),(98,118,69,'DIAV'),(147,168,71,'DIAR'),(170,188,65,'DIAV'),(190,216,73,'DIAR'),(218,240,67,'DIAV'),(242,262,72,'DIAR'),(262,279,66,'DIAV')):
    h.edif(x0,x1,t+1,p)
h.mapa('palma',9,52,1).mapa('palma',32,50,1).mapa('cupula',18,46,1).rect(84,1,0,279,'NEGRO')
# 4 AEROPUERTO: torre de control, pista con luces y cipreses del pantano
h=dist('AEROPUERTO').fondo((58,'NEGRO'),(70,'OCTAVO'),(78,'CUARTO'),(85,'NEGRO')).puntos(44,140)
h.rect(66,19,184,262,'NEGRO').trap(62,5,190,256,-2,2,'BLANCO').rect(67,14,182,264,'PISOS').rect(80,5,182,264,'CHAPA').mapa('torre',23,44).rect(66,19,166,169,'BLANCO')
for c,y in ((0,66),(1,69),(3,64),(4,68),(6,67),(9,69),(10,66),(12,69)): h.mapa('cipres',c,y)
h.rect(82,1,0,279,'CUARTO').rect(84,1,0,279,'BLANCO').rect(58,3,206,239,'BLANCO').rect(55,3,214,231,'CHAPA')
# 5 FARO: atardecer, puente colgante y faro sobre las rocas
h=dist('EL FARO').fondo((46,'NEGRO'),(58,'OCTAVO'),(66,'CUARTO'),(74,'MEDIO'),(85,'MAR')).disco(150,62,2,'BLANCO').rect(74,11,0,279,'MAR').rect(75,10,138,163,'REFLEJO')
h.rect(70,3,64,279,'BLANCO').rect(71,1,64,279,'NEGRO')
for x in (108,212): h.rect(38,46,x,x+5,'BLANCO').rect(46,3,x-1,x+6,'BLANCO')
for x in (108,212):   # cables: dos tramos por lado, mas tendidos cerca del tablero
    for q in (-1,1): h.trap(38,16,x+2,x+4,q*1.1,q*1.1,'BLANCO').trap(54,16,x+1+q*18,x+4+q*18,q*1.9,q*1.9,'BLANCO')
for x,t in ((78,63),(90,53),(100,44),(120,44),(130,53),(142,62),(182,63),(194,53),(204,44),(224,44),(234,53),(246,62)): h.rect(t,70-t,x,x+1,'BLANCO')
h.trap(62,23,18,44,-1.2,2,'NEGRO').trap(63,22,20,42,-1.2,2,'CUARTO').mapa('faro',4,39).rect(84,1,0,279,'BLANCO')
def ver(M,esc=3):
    from PIL import Image
    im=Image.new('L',(280,len(M)),0)
    for y,f in enumerate(M):
        for x in range(280):
            if f[x//7]>>(x%7)&1: im.putpixel((x,y),255)
    return im.resize((280*esc,len(M)*esc),0)
def emite(by):      # -> datos para el ensamblador (memoria auxiliar)
    by('hpat',[v for p in PAT.values() for v in p]); by('hcirc',CIRC)
    d=[]; pos=[]
    for f in BM.values():
        W=(len(f[0])+6)//7; pos.append(len(d)); d+=[W,len(f)]+[b(r[c*7:c*7+7]) for r in f for c in range(W)]
    return d,pos
if __name__=='__main__':
    from PIL import Image
    o=Image.new('L',(2*848,3*263),90)
    for i,h in enumerate(D): print(h.n,len(h.bytes()),'bytes,',len(h.o),'trazos'); o.paste(ver(compone(h)),((i%2)*848,(i//2)*263))
    print('tramas',8*len(PAT),'mapas',sum(2+len(f)*((len(f[0])+6)//7) for f in BM.values()))
    os.makedirs('build/t',exist_ok=True); o.save('build/t/horizontes.png')
