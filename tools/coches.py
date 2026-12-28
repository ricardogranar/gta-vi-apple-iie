# Sprites de la carretera: cuatro coches vistos por detras, barrera de control, puerta de paso, palmera, cipres, senal, helicoptero.
# Los de trafico van en celdas opacas (7 puntos por byte) en la memoria auxiliar; el del jugador, con silueta, se compila al subir.
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw
import mock
from idioma import INGLES
def lienzo(): im=Image.new('1',(62,34),0); m=Image.new('1',(62,34),0); return im,m,ImageDraw.Draw(im),ImageDraw.Draw(m)
def ruedas(d,q,xs,w=10,y=27):
    for x in xs: q.rectangle([x,y,x+w,33],fill=1); d.rectangle([x,y+2,x+w,33],fill=1); d.rectangle([x+2,y+2,x+w-2,31],fill=0)
def taxi():
    im,m,d,q=lienzo(); body=[(4,14),(14,12),(19,5),(43,5),(48,12),(58,14),(59,18),(59,28),(3,28),(3,18)]
    for p in (d,q): p.polygon(body,fill=1); p.rectangle([22,0,40,5],fill=1)     # rotulo del techo
    d.rectangle([23,1,39,4],fill=0)
    for i,t in enumerate(('###.###.#.#.#','.#..#.#..#..#','.#..###.#.#.#')):
        for j,c in enumerate(t):
            if c=='#': d.point((25+j,1+i),1)
    ruedas(d,q,(5,47),9); d.polygon([(21,7),(41,7),(45,12),(17,12)],fill=0)
    for x in range(4,58,4): d.rectangle([x,16,x+1,17],fill=0); d.rectangle([x+2,18,x+3,19],fill=0)   # damero
    for x in (5,50): d.rectangle([x,21,x+7,24],fill=0); d.rectangle([x+1,22,x+6,23],fill=1)
    d.rectangle([24,21,38,25],fill=0); d.rectangle([26,22,36,24],fill=1); d.line([4,26,58,26],fill=0); return im,m
def furgoneta():
    im,m,d,q=lienzo()
    for p in (d,q): p.rectangle([9,1,53,29],fill=1); p.rectangle([8,3,54,29],fill=1)
    ruedas(d,q,(10,43),9); d.line([31,2,31,26],fill=0)                      # dos puertas
    for x in (13,35): d.rectangle([x,5,x+14,12],fill=0); d.line([x+2,11,x+6,6],fill=1)
    d.rectangle([26,16,28,18],fill=0); d.rectangle([34,16,36,18],fill=0)
    for x in (10,49): d.rectangle([x,16,x+3,23],fill=0); d.rectangle([x+1,17,x+2,22],fill=1)
    d.rectangle([13,20,28,23],fill=0); d.rectangle([34,20,49,23],fill=0); d.line([9,26,53,26],fill=0); return im,m
def patrulla():
    im,m,d,q=lienzo(); body=[(3,15),(13,13),(19,6),(43,6),(49,13),(59,15),(60,19),(60,28),(2,28),(2,19)]
    for p in (d,q): p.polygon(body,fill=1); p.rectangle([15,1,47,5],fill=1)     # puente de luces
    d.rectangle([16,2,46,4],fill=0); d.rectangle([17,2,25,4],fill=1); d.rectangle([37,2,45,4],fill=1); d.line([30,3,32,3],fill=1)
    ruedas(d,q,(4,47),10); d.polygon([(21,8),(41,8),(45,13),(17,13)],fill=0)
    d.rectangle([2,16,60,24],fill=0)                                       # maletero negro, letrero blanco
    for i,t in enumerate(('###.###.#...#.###.###','#.#.#.#.#...#.#...#..','###.#.#.#...#.#...###','#...#.#.#...#.#...#..','#...###.###.#.###.###') if INGLES else
                         ('###.###.#...#.###.#.###','#.#.#.#.#...#.#...#.#.#','###.#.#.#...#.#...#.###','#...#.#.#...#.#...#.#.#','#...###.###.#.###.#.#.#')):      # POLICE o POLICIA
        for j,c in enumerate(t):
            if c=='#': d.point((20+INGLES+j,18+i),1)
    for x in (4,49): d.rectangle([x,17,x+9,21],fill=1); d.line([x+3,17,x+3,21],fill=0); d.line([x+6,17,x+6,21],fill=0)
    d.line([3,26,59,26],fill=0); return im,m
def barrera():
    im,m,d,q=lienzo()
    for p in (d,q): p.rectangle([0,10,61,21],fill=1)
    d.rectangle([1,11,60,20],fill=0)
    for x in range(-8,62,12):
        d.polygon([(x,20),(x+6,20),(x+15,11),(x+9,11)],fill=1)
    d.rectangle([0,10,0,21],fill=1); d.rectangle([61,10,61,21],fill=1)
    for x in (8,50): d.rectangle([x,22,x+3,33],fill=1); d.line([x-4,33,x+7,33],fill=1); d.rectangle([x-1,2,x+4,9],fill=1); d.rectangle([x+1,4,x+2,6],fill=0)
    return im,m
def puerta():        # punto de paso: dos banderas con pancarta
    im,m,d,q=lienzo()
    d.rectangle([0,0,2,33],fill=1); d.rectangle([59,0,61,33],fill=1); d.rectangle([3,0,58,9],fill=1)
    for x in range(4,58,8): d.rectangle([x,1,x+3,4],fill=0); d.rectangle([x+4,5,x+7,8],fill=0)
    return im,m
TIPOS=[mock.car_rear,taxi,furgoneta,patrulla,barrera,puerta]
ESC=(.12,.2,.32,.5,.75)
def celdas(a):       # matriz de puntos -> filas de celdas
    h,w=a.shape; W=(w+6)//7; i=(W*7-w)//2; p=np.zeros((h,W*7),int); p[:,i:i+w]=a
    return W,[[sum(int(p[y,c*7+k])<<k for k in range(7)) for c in range(W)] for y in range(h)]
def escala(s,f):     # reducida y con un punto negro alrededor
    z=(max(4,round(62*f)),max(3,round(34*f))); a=np.asarray(s.convert('L').resize(z,Image.BOX))>118; return np.pad(a,1).astype(int)
def trafico(): return [[celdas(escala(t()[0],f)) for f in ESC] for t in TIPOS]
def jugador(t):      # 36 filas de 10 columnas: dibujo y silueta (por fila, primer y ultimo punto)
    s,m=t(); s=np.pad(np.asarray(s).astype(int),1); m=np.pad(np.asarray(m).astype(int),1); e=m.copy()
    for dy in(-1,0,1):
        for dx in(-1,0,1): e|=np.roll(np.roll(m,dy,0),dx,1)
    W,F=celdas(s); assert (W,len(F))==(10,36); i=3
    ex=[(int(np.nonzero(r)[0][0])+i,int(np.nonzero(r)[0][-1])+i) if r.any() else (70,69) for r in e]
    return F,ex
def txt(*f): w=max(map(len,f)); return np.array([[c=='#' for c in r.ljust(w,'.')] for r in f],int)
PALMA=[txt('...##...###...','.####.######..','##..###...###.','...##.##....#.','..##...##.....','..#.....#.....'),
 txt('.......####...####..........','....#########.######........','..######..######..#####.....','.####..##########....###....','.##...###.####.###....##....','.#...###...###...###...#....','....###....###....###.......','....##.....###.....##.......','....#.......##......#.......','............##..............')]
def palma3():
    im=Image.new('1',(49,22),0); d=ImageDraw.Draw(im); o=(24,9)
    for dx,dy,ex,ey in ((-12,-7,-23,2),(-9,-9,-19,-6),(-9,0,-15,11),(12,-7,23,2),(9,-9,19,-6),(9,0,16,11),(0,-9,-6,-9),(1,-9,8,-9),(-4,3,-7,12),(4,3,7,12)):
        for k in range(17):
            t=k/16; x=o[0]+2*t*(1-t)*dx+t*t*ex; y=o[1]+2*t*(1-t)*dy+t*t*ey; w=2.4*(1-t)+.7; d.ellipse([x-w,y-w*.8,x+w,y+w*.8],fill=1)
            if k%3==1 and k>4: d.line([x,y,x+(-1 if ex<0 else 1),y+4],fill=1)
    d.ellipse([20,7,28,13],fill=1); return np.asarray(im).astype(int)
PALMA.append(palma3())
def cipres(w,h):
    a=np.zeros((h,w),int); r=np.random.RandomState(3)
    for y in range(h):
        k=(w/2)*min(1,.18+1.1*y/h) if y<h*.86 else w*.09
        for x in range(w):
            if abs(x-(w-1)/2)<=k-(.9 if y%4==3 and y<h*.86 else 0): a[y,x]=1 if y>=h*.86 or (x*3+y*5)%7!=0 or w<8 else 0
    return a
CIPRES=[cipres(7,12),cipres(14,28),cipres(28,60)]
SENAL=[txt('#######','#.#.#.#','#######','#######'),txt('##############','##..##..##..##','##...##..##..#','##..##..##..##','##############','##############'),
 txt(*(['#'*21]+['##.'+''.join('#' if (x-abs(y-4))%6<3 else '.' for x in range(15))+'.##' for y in range(9)]+['#'*21]))]
HELI=[txt('#############################..............','.............#..............................','........#########.......................##..','......#####...#####...................####..','.....####.....#########################.....','.....############################.....#.....','......#############...................#.....','........#########...........................','.......#.......#............................','.....#############..........................'),
 txt('......................#####################.','.............#..............................','........#########.......................##..','......#####...#####...................##.#..','.....####.....#########################.....','.....############################.......#...','......#############...................#.....','........#########...........................','.......#.......#............................','.....#############..........................')]
AVION=txt('..............................#..','.............................##..','..##########################.##..','.##.#.#.#.#.#.#.#.#.#.#.#######..','################################.','..##########################.....','.........#######.................','............#####................')
SALTO=txt('...##.........','...##....##...','....####.##...','.....#####....','....####......','...#####......','..##.###......','.##..####.....','......####....','......##.##...','.....##...##..','....##.....##.','...##.........','..##..........')
ESTRE=txt('......#.......','..#...#...#...','...#..#..#....','....#####.....','.############.','....#####.....','...#..#..#....','..#...#...#...','......#.......')
CRUZ=txt('......##......','......##......','..##......##..','..#........#..','##..........##','..#........#..','..##......##..','......##......','......##......')
FLECHA=txt('....######....','....#....#....','....#....#....','....#....#....','..###....###..','...#......#...','....#....#....','.....#..#.....','......##......')
def prev():
    esc=5; o=Image.new('L',(64*esc*6+40,34*esc+30*esc*2+60),70)
    for i,t in enumerate(TIPOS):
        s,m=t(); o.paste(s.convert('L').resize((62*esc,34*esc),0),(i*64*esc+4,4)); x=i*64*esc+4
        for f in ESC[::-1]:
            W,F=celdas(escala(s,f)); im=Image.new('L',(W*7,len(F)),0)
            for y,r in enumerate(F):
                for k in range(W*7):
                    if r[k//7]>>(k%7)&1: im.putpixel((k,y),255)
            im=im.resize((W*7*2,len(F)*2),0); o.paste(im,(x,34*esc+16+(0 if f in(.75,.5) else 80))); x+=W*14+6 if f!=.5 else -((ESC[4]==.75)*(7*14+6))
    o.save('build/t/coches.png')
    q=Image.new('L',(1100,330),70); x=6
    for a in PALMA+CIPRES:
        im=Image.fromarray((np.array(a)*255).astype('uint8')); im=im.resize((im.width*4,im.height*4),0)
        if x+im.width>1090: break
        q.paste(im,(x,6)); x+=im.width+8
    x=6
    for a in HELI+[AVION]+SENAL: im=Image.fromarray((np.array(a)*255).astype('uint8')); im=im.resize((im.width*4,im.height*4),0); q.paste(im,(x,262)); x+=im.width+8
    q.save('build/t/adornos.png')
def emite(by,o,ox):   # by/o: tablas para el codigo; ox: fichero de la memoria auxiliar
    def bx(n,v): ox.write(n+':\n'+''.join(' .byte '+','.join('$%02X'%(q&255) for q in v[i:i+16])+'\n' for i in range(0,len(v),16)))
    def pl(n,l): o.write(''.join(f'{n}{k}:\n'+''.join(f' .byte {c}({x})\n' for x in l) for k,c in (('l','<'),('h','>'))))
    op=lambda F: [c or (128 if any(r[:i]) and any(r[i:]) else 0) for r in F for i,c in enumerate(r)]      # el negro de dentro se pinta; lo de fuera, transparente
    T=trafico(); dirs=[]
    for i,t in enumerate(T):
        v=[c for W,F in t for c in op(F)]; bx(f'spc{i}',v); p=0
        for W,F in t: dirs.append(f'spc{i}+{p}'); p+=W*len(F)
    pl('spc',dirs); by('scw',[W for W,F in T[0]]); by('sch',[len(F) for W,F in T[0]])
    d=[]; W_=[]; H=[]; X=[]; S=[]
    for n,l in (('pal',PALMA),('cip',CIPRES),('sen',SENAL)):
        for i,a in enumerate(l):
            W,F=celdas(a); bx(f'{n}{i}',[c for r in F for c in r]); d.append(f'{n}{i}'); W_.append(W); H.append(len(F)); X.append(W//2); S.append(int(n=='pal'))
        d.append('0'); W_.append(0); H.append(0); X.append(0); S.append(0)
    pl('ad',d); by('adw',W_); by('adhh',H); by('adx',X); by('adsn',S)
    hs=[celdas(a) for a in HELI]; bx('helis',[c for W,F in hs for r in F for c in r]); o.write(f'HELW={hs[0][0]}\nHELH={len(hs[0][1])}\n')
    W,F=celdas(AVION); bx('avion',[c for r in F for c in r]); o.write(f'AVIW={W}\nAVIH={len(F)}\n')
    for n,a,k in (('saltd',SALTO,'SALH'),('estre',ESTRE,'ESTH'),('cruz',CRUZ,'CRUH'),('flecha',FLECHA,'FLEH')):
        W,F=celdas(a); assert W==2; bx(n,[c for r in F for c in r]); o.write(f'{k}={len(F)}\n')
    j=[]
    for i,t in enumerate(TIPOS[:4]):   # coche del jugador: 36x10 celdas y silueta (columna*8+bit), a 512 bytes
        F,ex=jugador(t); K=[[sum(1<<b for b in range(7) if not l<=c*7+b<=r) for c in range(10)] for l,r in ex]
        v=[x&~k for f,q in zip(F,K) for x,k in zip(f,q)]+[p//7*8+p%7 for e in ex for p in e]
        by(f'cju{i}',v); j.append(f'cju{i}')
        comprueba([x for f,q in zip(F,K) for x,k in zip(f,q) for x in (x&~k,)],[k for q in K for k in q],t.__name__)
    pl('cj',j)
def comprueba(D,K,n):    # el codigo que mueve el coche una fila cabe en 1 KB por pagina, y el que lo pinta en sus tres trozos
    c=lambda v,r,x: (D[(r-v)*10+x],K[(r-v)*10+x]) if 0<=r-v<36 else (0,127)
    q=[(c(0,r,x)[0],c(1,r,x)[0]) for r in range(38) for x in range(10)]; q=[z for z in q if z[0]!=z[1]]
    t=sum(3*len(q)+2*len({z[k] for z in q}-{0})+1 for k in (0,1)); assert t<=1024 and len(q)<256,(n,t)
if __name__=="__main__":
    os.makedirs('build/t',exist_ok=True); prev(); T=trafico(); print([sum(W*len(F) for W,F in t) for t in T],[(W,len(F)) for W,F in T[0]])
