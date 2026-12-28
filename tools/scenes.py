# Escenarios a pie de GTA VI / VICE CITY (Leonida) en hi-res de color (280x160). Arte original; geometría y plataformas sin cambios.
import numpy as np, math, random
from pathlib import Path
from PIL import Image, ImageDraw
from font import rows
from idioma import T
K,W,G,V,O,B,L,D=range(8); GY=148  # W blanco; L 75%, V 50%, G rayado, O 25%, B lineas, D 12%
def new(c=K):
    im=Image.new('P',(280,160),c); return im,ImageDraw.Draw(im)
def text(d,s,x,y,c=W,k=1):
    for ch in s:
        for r,row in enumerate(rows(ch)):
            for i,b in enumerate(row):
                if b: d.rectangle([x+i*k,y+r*k,x+i*k+k-1,y+r*k+k-1],fill=c)
        x+=6*k
def centro(d,s,y,p=6):  # texto centrado, p puntos por letra
    x=(280-len(s)*p+1)//2
    for i,ch in enumerate(s): text(d,ch,x+i*p,y)
def dith(im,box,c,f):
    p=im.load()
    for y in range(box[1],box[3]+1):
        for x in range(box[0],box[2]+1):
            if f(x,y): p[x,y]=c
BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def bayer(n):
    m=np.array([[0]])
    while m.shape[0]<n: m=np.block([[4*m,4*m+2],[4*m+3,4*m+1]])
    return (m+.5)/(n*n)
BY=bayer(8)
def dusk(im,h=110,lo=.0,hi=.62):  # degradado fino: noche arriba, claridad en el horizonte
    p=im.load(); r=random.Random(11)
    for y in range(h):
        t=lo+(hi-lo)*(y/h)**1.7
        for x in range(280): p[x,y]=W if BY[y%8][x%8]<t else K
    for _ in range(46):
        x,y=r.randrange(280),r.randrange(int(h*.42)); p[x,y]=W
def palm(d,x,y,h=56):
    # Palmera de Vice City visible sobre cielo oscuro: tronco curvado + hojas en arco con filo blanco
    d.line([(x,y),(x-4,y-h//2),(x-7,y-h)],fill=K,width=4)
    d.line([(x+1,y),(x-3,y-h//2),(x-6,y-h+2)],fill=W,width=1)
    tx,ty=x-7,y-h
    for dx,dy,dx2,dy2 in ((-18,-5,-26,3),(-13,-10,-21,-4),(-6,-12,-11,-8),(7,-11,13,-6),(14,-8,22,0),(18,-2,25,6)):
        d.line([(tx,ty),(tx+dx,ty+dy),(tx+dx2,ty+dy2)],fill=K,width=3)
        d.line([(tx,ty-1),(tx+dx,ty+dy-1),(tx+dx2,ty+dy2-1)],fill=W,width=1)
    d.ellipse([tx-2,ty-3,tx+2,ty+1],fill=W,outline=K)
def skyline(d,x,y,w,rng):
    xx=x
    while xx<x+w:
        bw=rng.choice([8,11,14,17]); bh=rng.choice([10,18,26,36,46])
        d.rectangle([xx,y-bh,xx+bw,y],fill=K); d.line([xx,y-bh,xx+bw,y-bh],fill=W)
        for wy in range(y-bh+3,y-2,5):
            for wx in range(xx+2,xx+bw-1,4):
                if rng.random()<.4: d.rectangle([wx,wy,wx+1,wy+1],fill=W)
        xx+=bw+1
def window(d,x,y,w,h,lit,frame=W):
    d.rectangle([x-1,y-1,x+w+1,y+h+1],fill=K); d.rectangle([x,y,x+w,y+h],outline=frame,fill=W if lit else K)
    d.line([x+w//2,y,x+w//2,y+h],fill=K,width=2); d.line([x,y+h//2,x+w,y+h//2],fill=K); d.rectangle([x-3,y+h+2,x+w+3,y+h+3],fill=frame)
def facade(im,d,x,top,w,c,r,bot=132,sty=0):
    d.rectangle([x,top,x+w,bot],fill=c); d.rectangle([x,top,x,bot],fill=K); d.rectangle([x+w-1,top,x+w,bot],fill=K)
    if sty==0: # ladrillo
        for y in range(top+8,bot,6):
            d.line([x,y,x+w,y],fill=K)
            for q in range(x+(8 if (y//6)%2 else 2),x+w,14): d.line([q,y,q,y+5],fill=K,width=2)
    d.rectangle([x-2,top-5,x+w+1,top+1],fill=W); d.line([x-2,top-2,x+w+1,top-2],fill=K); d.rectangle([x,top+2,x+w,top+3],fill=K)
def dith_car(d,x,y):
    d.rectangle([x+3,y+22,x+101,y+25],fill=V)
def car(d,x,y,c):  # deportivo cupe 80s (vista lateral, 104x34)
    d.polygon([(x,y+21),(x+3,y+13),(x+18,y+11),(x+35,y+2),(x+63,y+2),(x+84,y+12),(x+102,y+16),(x+104,y+21),(x+104,y+27),(x,y+27)],fill=K,outline=K)
    d.polygon([(x+2,y+20),(x+5,y+14),(x+20,y+12),(x+37,y+4),(x+62,y+4),(x+82,y+13),(x+100,y+17),(x+102,y+21),(x+102,y+25),(x+2,y+25)],fill=c)
    d.polygon([(x+1,y+11),(x+15,y+11),(x+13,y+13),(x+3,y+13)],fill=W,outline=K)  # aleron trasero
    d.line([(x+37,y+4),(x+62,y+4)],fill=W); d.line([(x+5,y+14),(x+20,y+13),(x+82,y+14),(x+100,y+17)],fill=W); dith_car(d,x,y); d.rectangle([x+2,y+21,x+102,y+21],fill=K)
    d.polygon([(x+26,y+12),(x+38,y+6),(x+50,y+6),(x+50,y+12)],fill=K); d.polygon([(x+53,y+12),(x+53,y+6),(x+62,y+6),(x+76,y+12)],fill=K)
    d.line([x+31,y+11,x+39,y+7],fill=W); d.line([x+58,y+11,x+63,y+7],fill=W)
    d.line([x+51,y+13,x+51,y+24],fill=K,width=2); d.rectangle([x+55,y+16,x+61,y+17],fill=W)
    d.line([x+36,y+17,x+48,y+17],fill=K); d.line([x+36,y+19,x+48,y+19],fill=K)  # toma de aire lateral
    d.rectangle([x+97,y+18,x+102,y+20],fill=W); d.rectangle([x+2,y+16,x+6,y+19],fill=K)
    for q in (x+21,x+82):
        d.ellipse([q-11,y+14,q+11,y+36],fill=K); d.ellipse([q-9,y+16,q+9,y+34],fill=W); d.ellipse([q-7,y+18,q+7,y+32],fill=K); d.ellipse([q-4,y+21,q+4,y+29],fill=W); d.ellipse([q-1,y+24,q+1,y+26],fill=K)
def street(im,d,y=132):
    d.rectangle([0,y,279,159],fill=K); d.rectangle([0,y,279,y+1],fill=W); dith(im,(0,y+3,279,GY+1),W,lambda x,yy:(yy%4==3 and (x+yy*3)%14<1) or (x+yy*2)%56==0)
    d.rectangle([0,GY+3,279,GY+5],fill=W); d.line([0,GY+4,279,GY+4],fill=K)
def lamp(d,x,y=GY-4):
    d.rectangle([x-1,52,x+4,y+1],fill=K); d.rectangle([x,52,x+2,y],fill=W); d.rectangle([x-4,y-3,x+6,y],fill=W); d.line([x+1,52,x+16,47],fill=W,width=2)
    d.rectangle([x+12,46,x+24,50],fill=W); d.rectangle([x+14,51,x+22,52],fill=O)
def s_calle():
    im,d=new(); r=random.Random(3); dusk(im); skyline(d,150,128,130,r); palm(d,196,126,52); palm(d,228,128,40)
    facade(im,d,0,34,62,B,r); facade(im,d,64,14,98,O,r); facade(im,d,244,52,40,B,r,sty=1)
    # Remate Art Deco escalonado sobre VICE RADIO
    d.rectangle([82,8,144,12],fill=K,outline=W); d.rectangle([98,4,128,8],fill=K,outline=W); d.line([113,1,113,4],fill=W)
    for x in (9,36):
        for y in (46,72): window(d,x,y,14,16,r.choice((0,0)))
    for i,x in enumerate((74,102,132)):
        for j,y in enumerate((26,52)): window(d,x,y,16,16,2 if (i+j)%2 else 0)
    window(d,254,66,14,16,0)
    d.rectangle([68,74,160,92],fill=K,outline=W); d.rectangle([70,76,158,90],fill=K,outline=W); text(d,'VICE RADIO',84,80)  # emisora de Leonida
    d.rectangle([104,95,126,132],fill=K,outline=W); d.rectangle([108,99,122,113],fill=B,outline=W); d.rectangle([120,117,122,119],fill=W)
    for x in (72,132): d.rectangle([x,98,x+24,122],fill=K,outline=W); d.polygon([(x+4,120),(x+14,100),(x+20,100),(x+10,120)],fill=B)
    d.rectangle([6,96,56,132],fill=K,outline=W)
    for y in range(99,131,4): d.rectangle([8,y,54,y+1],fill=W)
    for i in range(4): d.line([150,20-i*0,150,4],fill=W)
    d.line([142,8,158,8],fill=W); d.line([145,4,155,4],fill=W)
    street(im,d); lamp(d,172); car(d,170,118,W); return im
def cont(d,x,y,w,h,c):
    d.rectangle([x,y,x+w,y+h],fill=c); d.rectangle([x,y,x+w,y+1],fill=W)
    for q in range(x+7,x+w-3,7): d.rectangle([q,y+4,q+1,y+h-3],fill=K)
    d.rectangle([x,y,x+1,y+h],fill=K); d.rectangle([x+w-1,y,x+w,y+h],fill=K); d.rectangle([x,y+h-1,x+w,y+h],fill=K)
def s_puerto():
    im,d=new(); r=random.Random(5); dusk(im); skyline(d,0,116,110,r)
    for y in range(116,132):
        for x in range(280):
            im.putpixel((x,y),W if y%3==0 and (x*2+y*13)%23<9 else K)
    # Lancha deportiva en la bahia + palmera en el muelle (sin cortarse en x=0)
    d.polygon([(10,123),(50,123),(56,119),(16,119)],fill=W,outline=K)
    d.polygon([(22,119),(30,114),(42,114),(45,119)],fill=K,outline=W)
    palm(d,68,132,46); d.rectangle([64,128,72,132],fill=W,outline=K)
    d.rectangle([232,20,240,132],fill=K); d.rectangle([234,20,238,132],fill=O)
    for y in range(24,130,12): d.line([234,y,238,y+11],fill=K,width=2)
    d.rectangle([225,24,244,34],fill=K,outline=W); d.rectangle([228,26,235,31],fill=W)  # cabina de grua
    d.rectangle([120,14,279,24],fill=K); d.rectangle([122,16,279,22],fill=O)
    for x in range(126,278,12): d.line([x,16,x+6,22],fill=K,width=2)
    d.line([150,24,150,52],fill=W); d.line([170,24,170,52],fill=W); d.rectangle([140,53,182,54],fill=W)
    d.line([161,54,161,58],fill=W); d.line([161,58,158,60],fill=W)  # gancho sobre contenedor
    street(im,d)
    cont(d,84,120,56,28,B); cont(d,140,120,63,28,O); cont(d,140,92,63,28,G); cont(d,203,120,63,28,V); cont(d,203,92,63,28,B); cont(d,203,64,63,28,O)
    d.rectangle([150,99,192,111],fill=K,outline=W); text(d,'MALIBU',154,102,W)  # Malibu Club
    # Pista de la discoteca (plataforma y=120 ya existente): tarima y rotulo al lado (la bailarina es el sprite 21, dibujado por fdraw)
    d.rectangle([42,116,70,119],fill=K,outline=W); d.rectangle([42,115,70,116],fill=W)
    d.rectangle([2,101,39,113],fill=K,outline=W); text(d,'DISCO',3,104,W)
    return im
def s_almacen():
    im,d=new(); r=random.Random(9)
    for y in range(0,148,8):
        for x in range(-14,280,28):
            q=x+(14 if (y//8)%2 else 0)
            if r.random()<.42: d.rectangle([q+1,y+1,q+26,y+6],fill=O if y<92 else D)
            else: d.line([q+1,y+7,q+26,y+7],fill=O if y<92 else D)
    # Cercha metalica superior
    d.line([0,6,279,6],fill=W); d.line([0,1,279,1],fill=O)
    for x in range(0,280,16): d.line([x,1,x+8,6],fill=O); d.line([x+8,6,x+16,1],fill=O)
    for x in (14,132,252):
        d.rectangle([x,0,x+16,148],fill=K); d.rectangle([x+3,0,x+13,148],fill=W); d.rectangle([x+6,0,x+7,148],fill=K); d.rectangle([x-1,0,x+17,6],fill=W); d.rectangle([x-1,140,x+17,148],fill=W)
    def slab(x0,x1,y): d.rectangle([x0,y,x1,y+9],fill=K); d.rectangle([x0,y,x1,y+2],fill=W); dith(im,(x0,y+4,x1,y+7),W,lambda x,yy:(x+yy*2)%8<4); d.rectangle([x0,y+9,x1,y+9],fill=W)
    slab(0,104,92); slab(168,279,92)
    cont(d,105,120,28,28,O); cont(d,140,120,28,28,O)
    # Rack izquierdo (datos) y magnetofono de bobina abierta derecho (COPIA LA CINTA)
    d.rectangle([188,50,210,91],fill=K,outline=W)
    for y in range(54,88,6): d.rectangle([191,y,201,y+2],fill=G); d.rectangle([204,y,206,y+2],fill=W if (y//6)%2 else O)
    d.rectangle([214,48,240,91],fill=K,outline=W)
    for cx in (221,233):  # dos carretes de cinta magnetica
        d.ellipse([cx-5,52,cx+5,62],fill=W,outline=K); d.ellipse([cx-2,55,cx+2,59],fill=K)
    d.line([221,63,233,63],fill=W); d.rectangle([218,68,236,75],fill=G); d.rectangle([218,80,224,84],fill=W); d.rectangle([227,80,235,84],fill=O)
    # Consola izquierda con REC y barras de nivel
    d.rectangle([40,56,78,91],fill=K,outline=W); d.rectangle([44,60,74,80],fill=K,outline=W); text(d,'REC',50,62,W)
    for bx,bh in ((47,6),(51,9),(55,5),(59,10),(63,7),(67,8),(71,4)): d.rectangle([bx,79-bh,bx+1,78],fill=W)
    d.rectangle([38,84,80,86],fill=W)
    for x in (92,190): d.line([x,0,x,14],fill=W); d.polygon([(x-10,20),(x-4,14),(x+4,14),(x+10,20)],fill=W); d.rectangle([x-7,21,x+7,22],fill=O)
    d.rectangle([180,104,240,118],fill=K,outline=W); text(d,'MALIBU 04',187,108)
    d.rectangle([0,148,279,159],fill=K); d.rectangle([0,148,279,150],fill=W); dith(im,(0,152,279,157),W,lambda x,y:(x+y*2)%8<3); return im
def s_mirador():
    im,d=new(); dusk(im); r=random.Random(2)
    # Haces de luz del faro barriendo el cielo nocturno
    d.polygon([(33,15),(116,4),(124,18),(33,19)],fill=D)
    d.polygon([(23,15),(0,6),(0,20),(23,19)],fill=D)
    d.ellipse([110,60,170,120],fill=V); d.ellipse([113,63,167,117],fill=W)
    for yy,h in ((80,1),(84,2),(89,2)): d.rectangle([110,yy,170,yy+h-1],fill=K)  # franjas OutRun en el sol
    for y in range(92,132):
        for x in range(280):
            s_=abs(x-140)<16+(y-92)*.7
            im.putpixel((x,y),W if (s_ and y%2==0 and (x*3+y*7)%11<8) or (not s_ and y%3==0 and (x*2+y*13)%23<7) else K)
    d.polygon([(0,92),(0,70),(30,66),(48,80),(70,92)],fill=K)
    palm(d,14,72,22)  # palmera en el acantilado
    d.polygon([(20,66),(23,26),(33,26),(36,66)],fill=W); d.rectangle([24,38,32,44],fill=O); d.rectangle([22,52,34,57],fill=O); d.rectangle([20,22,36,26],fill=W); d.rectangle([24,12,32,21],fill=K,outline=W); d.rectangle([26,14,30,19],fill=W); d.polygon([(22,12),(28,5),(34,12)],fill=W)
    street(im,d); 
    for x in range(0,280,20): d.rectangle([x,114,x+2,132],fill=W)
    d.rectangle([0,113,279,115],fill=W); d.rectangle([0,122,279,123],fill=W); lamp(d,64)
    car(d,160,118,L); return im
def _load_1bit(name):
    src=Image.open(Path(__file__).with_name(name)).convert('1')
    assert src.size==(280,192),src.size
    a=(np.asarray(src)!=0).astype(np.uint8)
    im=Image.new('P',(280,192),K); im.putdata(a.ravel().tolist())
    return im
def s_splash():
    # Creditos: logo de ricardostudio.com a tamano real (229x17). Las dos barras, naranjas en el original, van a rayas.
    # Debajo, de quien es cada cosa: es un homenaje sin animo de lucro. Las filas 180-183 quedan libres para la barra de carga (src/barra.inc).
    im=Image.new('P',(280,192),K); d=ImageDraw.Draw(im); g=np.asarray(Image.open(Path(__file__).with_name('ricardostudio.png')).convert('L'))
    for y,x in zip(*np.nonzero(g)): im.putpixel(((280-g.shape[1])//2+int(x),22+int(y)),W)
    centro(d,'RICARDOSTUDIO.COM',46,7); centro(d,T('PRESENTA'),62); centro(d,T('UN JUEGO DE RICARDO GRAÑA "G.RICH"'),76); d.line([26,94,253,94],fill=W)
    for i,t in enumerate(('HOMENAJE NO OFICIAL, HECHO POR UN FAN,','BASADO EN GRAND THEFT AUTO DE ROCKSTAR GAMES.','SIN RELACIÓN CON ROCKSTAR NI TAKE-TWO.','MARCAS, PERSONAJES Y MÚSICA: DE SUS DUEÑOS.','PROYECTO ABIERTO Y GRATUITO. NO SE VENDE.')):
        t=T(t); assert len(t)<=46,(len(t),t); centro(d,t,104+12*i+(4 if i>1 else 0)+(4 if i>3 else 0))
    return im
def s_title():
    # Portada 1-bit 280x192 de GTA VI / Vice City (Apple IIe Hi-Res) guardada en tools/title_art.png
    im=_load_1bit('title_art.png'); d=ImageDraw.Draw(im); d.rectangle([0,0,279,9],fill=K); centro(d,'BY RICARDOSTUDIO.COM',1,7)
    return im
SC=[('calle',s_calle),('puerto',s_puerto),('almacen',s_almacen),('mirador',s_mirador)]
def pat(p,x,y):
    if p<2: return p
    return (p==L and not(x%2==0 and y%2==0)) or (p==V and (x+y)%2==0) or (p==G and (x+y)%4<2) or (p==O and x%2==0 and y%2==0) or (p==B and (x+2*y)%4==0) or (p==D and x%4==0 and y%4==(0 if (x//4)%2 else 2))
def enc(im):
    a=np.asarray(im); h=a.shape[0]; out=bytearray()
    for y in range(h):
        for c in range(40): out.append(sum(1<<k for k in range(7) if pat(a[y,c*7+k],c*7+k,y)))
    return bytes(out)
PAL=np.array([[40,210,30],[200,60,230],[235,110,30],[40,140,250]],np.uint8)
def view(b,color=False):
    h=len(b)//40; o=np.zeros((h,280,3),np.uint8)
    for y in range(h):
        px=[0]+[(b[y*40+x//7]>>(x%7))&1 for x in range(280)]+[0]
        for x in range(280):
            hb=b[y*40+x//7]>>7; on=px[x+1]
            if not color: o[y,x]=255 if on else 0
            elif on: o[y,x]=255 if px[x] or px[x+2] else PAL[hb*2+(0 if x&1 else 1)]
            elif px[x] and px[x+2]: o[y,x]=PAL[hb*2+(1 if x&1 else 0)]
    return Image.fromarray(o)
if __name__=='__main__':
    from pack import comprime
    o=Image.new('RGB',(280*4+8,160*4+8))
    for i,(n,f) in enumerate(SC):
        b=enc(f()); print(n,'comprimida',len(comprime(b))); v=view(b); o.paste(v.resize((560,320),0),((i%2)*568,(i//2)*328))
    o.save('build/scenes.png')
    b=enc(s_title()); print('portada comprimida',len(comprime(b))); view(b).resize((1120,768),0).save('build/title.png')
