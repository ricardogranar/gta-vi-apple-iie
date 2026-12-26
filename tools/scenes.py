# Escenarios a pie de GTA VI / VICE CITY (Leonida) en hi-res de color (280x160). Arte original; geometría y plataformas sin cambios.
import numpy as np, math, random
from PIL import Image, ImageDraw
from font import rows
K,W,G,V,O,B,L,D=range(8); GY=148  # W blanco; L 75%, V 50%, G rayado, O 25%, B lineas, D 12%
def new(c=K):
    im=Image.new('P',(280,160),c); return im,ImageDraw.Draw(im)
def text(d,s,x,y,c=W,k=1):
    for ch in s:
        for r,row in enumerate(rows(ch)):
            for i,b in enumerate(row):
                if b: d.rectangle([x+i*k,y+r*k,x+i*k+k-1,y+r*k+k-1],fill=c)
        x+=6*k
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
def volcano(d,x,y,w,h):
    d.polygon([(x-w,y),(x-w*.35,y-h*.62),(x-w*.12,y-h),(x+w*.1,y-h*.96),(x+w*.4,y-h*.55),(x+w,y)],fill=K)
    d.line([(x-w*.12,y-h),(x-2,y-h+3),(x+w*.1,y-h*.96)],fill=W)
    
    q=random.Random(6)
    for i in range(-9,10):  # laderas iluminadas
        x1=x+i*w*.018; x2=x+i*w*.085
        if i>1: d.line([(x1,y-h*.9),(x1+(x2-x1)*.5,y-h*.5),(x2,y-h*q.uniform(.12,.3))],fill=V)
    d.line([(x-1,y-h+3),(x+3,y-h*.75),(x-2,y-h*.5),(x+5,y-h*.3)],fill=W,width=2)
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
def car(d,x,y,c):  # vista lateral, 104x34
    d.polygon([(x,y+20),(x+2,y+14),(x+20,y+11),(x+34,y),(x+66,y),(x+82,y+11),(x+101,y+14),(x+104,y+20),(x+104,y+27),(x,y+27)],fill=K,outline=K)
    d.polygon([(x+2,y+19),(x+4,y+15),(x+22,y+12),(x+36,y+2),(x+65,y+2),(x+81,y+12),(x+99,y+15),(x+102,y+20),(x+102,y+25),(x+2,y+25)],fill=c)
    d.line([(x+36,y+2),(x+65,y+2)],fill=W); d.line([(x+4,y+15),(x+22,y+13),(x+81,y+13),(x+99,y+15)],fill=W); dith_car(d,x,y); d.rectangle([x+2,y+21,x+102,y+21],fill=K)
    d.polygon([(x+27,y+12),(x+37,y+4),(x+49,y+4),(x+49,y+12)],fill=K); d.polygon([(x+53,y+12),(x+53,y+4),(x+64,y+4),(x+76,y+12)],fill=K)
    d.line([x+31,y+11,x+38,y+5],fill=W); d.line([x+58,y+11,x+63,y+5],fill=W)
    d.line([x+51,y+13,x+51,y+24],fill=K,width=2); d.rectangle([x+55,y+16,x+61,y+17],fill=W)
    d.rectangle([x+97,y+16,x+102,y+19],fill=W); d.rectangle([x+2,y+16,x+6,y+19],fill=K)
    for q in (x+21,x+82):
        d.ellipse([q-11,y+14,q+11,y+36],fill=K); d.ellipse([q-9,y+16,q+9,y+34],fill=W); d.ellipse([q-7,y+18,q+7,y+32],fill=K); d.ellipse([q-4,y+21,q+4,y+29],fill=W); d.ellipse([q-1,y+24,q+1,y+26],fill=K)
def street(im,d,y=132):
    d.rectangle([0,y,279,159],fill=K); d.rectangle([0,y,279,y+1],fill=W); dith(im,(0,y+3,279,GY+1),W,lambda x,yy:(yy%4==3 and (x+yy*3)%14<1) or (x+yy*2)%56==0)
    d.rectangle([0,GY+3,279,GY+5],fill=W); d.line([0,GY+4,279,GY+4],fill=K)
def lamp(d,x,y=GY-4):
    d.rectangle([x-1,52,x+4,y+1],fill=K); d.rectangle([x,52,x+2,y],fill=W); d.rectangle([x-4,y-3,x+6,y],fill=W); d.line([x+1,52,x+16,47],fill=W,width=2)
    d.rectangle([x+12,46,x+24,50],fill=W); d.rectangle([x+14,51,x+22,52],fill=O)
def s_calle():
    im,d=new(); r=random.Random(3); dusk(im); volcano(d,196,118,92,78)
    facade(im,d,0,34,62,B,r); facade(im,d,64,14,98,O,r); facade(im,d,244,52,40,B,r,sty=1)
    for x in (9,36):
        for y in (46,72): window(d,x,y,14,16,r.choice((0,0)))
    for i,x in enumerate((74,102,132)):
        for j,y in enumerate((26,52)): window(d,x,y,16,16,2 if (i+j)%2 else 0)
    window(d,254,66,14,16,0)
    d.rectangle([70,76,158,91],fill=K,outline=W); text(d,'VICE RADIO',82,80)  # emisora de Leonida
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
    im,d=new(); r=random.Random(5); dusk(im); volcano(d,60,116,70,56)
    for y in range(116,132):
        for x in range(280):
            im.putpixel((x,y),W if y%3==0 and (x*2+y*13)%23<9 else K)
    d.rectangle([232,20,240,132],fill=K); d.rectangle([234,20,238,132],fill=O)
    for y in range(24,130,12): d.line([234,y,238,y+11],fill=K,width=2)
    d.rectangle([120,14,279,24],fill=K); d.rectangle([122,16,279,22],fill=O)
    for x in range(126,278,12): d.line([x,16,x+6,22],fill=K,width=2)
    d.line([150,24,150,52],fill=W); d.line([170,24,170,52],fill=W); d.rectangle([140,53,182,54],fill=W)
    street(im,d)
    cont(d,84,120,56,28,B); cont(d,140,120,63,28,O); cont(d,140,92,63,28,G); cont(d,203,120,63,28,V); cont(d,203,92,63,28,B); cont(d,203,64,63,28,O)
    d.rectangle([153,99,188,111],fill=K,outline=W); text(d,'MALIBU',154,102,W); return im  # Malibu Club
def s_almacen():
    im,d=new(); r=random.Random(9)
    for y in range(0,148,8):
        for x in range(-14,280,28):
            q=x+(14 if (y//8)%2 else 0)
            if r.random()<.42: d.rectangle([q+1,y+1,q+26,y+6],fill=O if y<92 else D)
            else: d.line([q+1,y+7,q+26,y+7],fill=O if y<92 else D)
    for x in (14,132,252):
        d.rectangle([x,0,x+16,148],fill=K); d.rectangle([x+3,0,x+13,148],fill=W); d.rectangle([x+6,0,x+7,148],fill=K); d.rectangle([x-1,0,x+17,6],fill=W); d.rectangle([x-1,140,x+17,148],fill=W)
    def slab(x0,x1,y): d.rectangle([x0,y,x1,y+9],fill=K); d.rectangle([x0,y,x1,y+2],fill=W); dith(im,(x0,y+4,x1,y+7),W,lambda x,yy:(x+yy*2)%8<4); d.rectangle([x0,y+9,x1,y+9],fill=W)
    slab(0,104,92); slab(168,279,92)
    cont(d,105,120,28,28,O); cont(d,140,120,28,28,O)
    for x in (188,214):
        d.rectangle([x,50,x+22,91],fill=K,outline=W)
        for y in range(54,88,6): d.rectangle([x+3,y,x+13,y+2],fill=G); d.rectangle([x+16,y,x+18,y+2],fill=W if (y//6+x)%2 else O)
    d.rectangle([40,58,76,91],fill=K,outline=W); d.rectangle([44,62,72,80],fill=G); d.rectangle([47,65,69,77],fill=K); text(d,'OK',52,68,W); d.rectangle([38,84,78,86],fill=W)
    for x in (92,190): d.line([x,0,x,14],fill=W); d.polygon([(x-10,20),(x-4,14),(x+4,14),(x+10,20)],fill=W); d.rectangle([x-7,21,x+7,22],fill=O)
    d.rectangle([180,104,240,118],fill=K,outline=W); text(d,'MALIBU 04',187,108)
    d.rectangle([0,148,279,159],fill=K); d.rectangle([0,148,279,150],fill=W); dith(im,(0,152,279,157),W,lambda x,y:(x+y*2)%8<3); return im
def s_mirador():
    im,d=new(); dusk(im); r=random.Random(2)
    d.ellipse([110,60,170,120],fill=V); d.ellipse([113,63,167,117],fill=W)
    for y in range(92,132):
        for x in range(280):
            s_=abs(x-140)<16+(y-92)*.7
            im.putpixel((x,y),W if (s_ and y%2==0 and (x*3+y*7)%11<8) or (not s_ and y%3==0 and (x*2+y*13)%23<7) else K)
    d.polygon([(0,92),(0,70),(30,66),(48,80),(70,92)],fill=K)
    d.polygon([(20,66),(23,26),(33,26),(36,66)],fill=W); d.rectangle([24,38,32,44],fill=O); d.rectangle([22,52,34,57],fill=O); d.rectangle([20,22,36,26],fill=W); d.rectangle([24,12,32,21],fill=K,outline=W); d.rectangle([26,14,30,19],fill=O); d.polygon([(22,12),(28,5),(34,12)],fill=W)
    street(im,d); 
    for x in range(0,280,20): d.rectangle([x,114,x+2,132],fill=W)
    d.rectangle([0,113,279,115],fill=W); d.rectangle([0,122,279,123],fill=W); lamp(d,64)
    car(d,160,118,L); return im
class Z:  # dibuja escalado
    def __init__(s,d,k,ox,oy): s.d,s.k,s.o=d,k,(ox,oy)
    def m(s,p):
        if isinstance(p[0],(tuple,list)): return [(q[0]*s.k+s.o[0],q[1]*s.k+s.o[1]) for q in p]
        return [v*s.k+s.o[i%2] for i,v in enumerate(p)]
    def __getattr__(s,n):
        def g(p,**k):
            if n=='line': k['width']=max(1,round(k.get('width',1)*s.k))
            return getattr(s.d,n)(s.m(p),**k)
        return g
def logo(im,t,x,y,kx,ky,slant=.28):
    H=7*ky; p=im.load(); q=[]
    for i,ch in enumerate(t):
        R=rows({'\u00c1':'A'}.get(ch,ch))
        for r in range(7):
            for c in range(5):
                if R[r][c]:
                    for a in range(ky):
                        for b in range(kx):
                            yy=r*ky+a; q.append((x+i*(6*kx+2)+c*kx+b+int((H-yy)*slant),y+yy,yy))
        if ch=='\u00c1':
            for a in range(5):
                for b in range(8): q.append((x+i*(6*kx+2)+2*kx+b+a*-1+int((H+8-a)*slant)+3,y-7+a,0))
    for X,Y,_ in q:
        for a in range(-2,5):
            for b in range(-2,4):
                if 0<=X+a<280 and 0<=Y+b<192: p[X+a,Y+b]=K
    for X,Y,_ in q:
        for a in(2,3):
            if 0<=X+a<280 and Y+2<192: p[X+a,Y+2]=V
    for X,Y,yy in q:
        if 0<=X<280: p[X,Y]=K if yy==int(H*.64) else W
def s_title():
    import sprites
    im=Image.new('P',(280,192),K); d=ImageDraw.Draw(im); dusk(im,128,.0,.7); r=random.Random(8)
    volcano(d,150,128,120,74)
    for i in range(130):  # penacho de ceniza y chispas
        a=r.uniform(-.9,.9); l=r.uniform(3,34); x=int(149+math.sin(a)*l*.9); y=int(53-math.cos(a)*l*.55)
        if r.random()<.6: im.putpixel((x,y),W)
    x=0
    while x<96:
        w=r.choice([10,13,16]); h=r.choice([16,24,34,44]); d.rectangle([x,128-h,x+w,128],fill=K); d.line([x,128-h,x+w,128-h],fill=W); d.line([x+w,128-h,x+w,128],fill=V)
        for yy in range(131-h,126,4):
            for xx in range(x+2,x+w-2,3):
                if r.random()<.55: d.rectangle([xx,yy,xx,yy+1],fill=W)
        x+=w+1
    for y in range(128,150):
        for x in range(280): im.putpixel((x,y),W if (y%3==0 and (x*2+y*13)%23<8) else K)
    d.line([0,128,279,128],fill=W)
    d.polygon([(0,192),(0,150),(279,146),(279,192)],fill=K); d.line([(0,150),(279,146)],fill=W,width=2)
    dith(im,(0,153,279,191),W,lambda x,y:(x+y*3)%16==0 and y%2==0)
    for x in range(-10,280,44): d.polygon([(x,176),(x+22,175),(x+20,178),(x-3,179)],fill=W)
    car(Z(d,1.5,18,124),0,0,W)
    a=sprites.person(0,'idle',Kk=8,zoom=2.05); h,w=a.shape; m=a.copy()
    for dy in(-2,-1,0,1,2):
        for dx in(-2,-1,0,1,2): m|=np.roll(np.roll(a,dy,0),dx,1)
    for y in range(h):
        for x in range(w):
            if m[y,x] and 0<=y+78<182 and x+196<280: im.putpixel((x+196,y+78),W if a[y,x] else K)
    logo(im,'GTA VI',54,3,5,4,.18); logo(im,'VICE CITY',18,42,4,3,.18)
    d.rectangle([0,184,279,191],fill=K); text(d,'PULSA UN BOT\u00d3N',98,184); return im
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
    from world import lz4
    o=Image.new('RGB',(280*4+8,160*4+8))
    for i,(n,f) in enumerate(SC):
        b=enc(f()); print(n,'lz4',len(lz4(b))); v=view(b); o.paste(v.resize((560,320),0),((i%2)*568,(i//2)*328))
    o.save('build/scenes.png')
    b=enc(s_title()); print('portada lz4',len(lz4(b))); view(b).resize((1120,768),0).save('build/title.png')
