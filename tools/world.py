import numpy as np, math, random
from font import rows
rnd=random.Random(1985)
MW,MH=64,40; CW,CH=256,160
FREE,SOLID,WATER,GRASS,COVER=0,1,2,3,4
# ---------- plano por metatiles ----------
M=[['~']*MW for _ in range(MH)]
for y in range(MH):
    for x in range(MW):
        d=((x-31.5)/29)**2+((y-19.5)/17)**2+0.07*math.sin(x*.9)+0.06*math.sin(y*1.1+x*.35)
        if d<1: M[y][x]='g'
for y in range(MH):
    for x in range(MW):
        if M[y][x]!='g': continue
        dv=math.hypot(x-18,(y-12)*1.1)
        if dv<1.6: M[y][x]='l'
        elif dv<4.6: M[y][x]='m'
        elif x<21 and y>17: M[y][x]='f'
        elif 24<=x<=48 and 17<=y<=33: M[y][x]='B'
        elif x>48 or (x>26 and y<17): M[y][x]='H'
for y in range(26,34):
    for x in range(25,34):
        if M[y][x]=='B': M[y][x]='W'
for y in range(1,MH-1):
    for x in range(1,MW-1):
        if M[y][x]!='~' and any(M[y+a][x+b]=='~' for a in(-1,0,1) for b in(-1,0,1)): M[y][x]='b'
def H(y,a,b):
    for x in range(a,b+1): M[y][x]='R'
def Vv(x,a,b):
    for y in range(a,b+1): M[y][x]='R'
H(5,24,46); H(10,24,56); H(14,30,57); H(18,6,58); H(22,24,58); H(26,8,57); H(30,24,50); H(34,18,44)
Vv(6,14,18); H(14,6,11); Vv(11,6,14); H(6,11,24); Vv(24,5,34); Vv(8,18,26); Vv(14,18,26); Vv(18,26,34)
Vv(30,5,18); Vv(36,5,14); Vv(29,18,34); Vv(34,18,30); Vv(39,14,34); Vv(44,18,34); Vv(46,5,18); Vv(50,10,30); Vv(57,14,26); Vv(56,10,14); Vv(52,7,10)
# muelles
for y in range(35,39):
    for x in (26,27,32,33): M[y][x]='D'
for x in range(26,34): M[35][x]='D'
def put(x,y,s):  # edificios especiales 1x1
    M[y][x]=s
SPEC={}
def special(name,x,y): SPEC[name]=(x,y); M[y][x]='S'+name
special('TALLER',26,24); special('RADIO',12,20); special('ANT1',22,7); special('ANT2',52,17); special('ANT3',42,8); special('ANT4',14,9)
special('FARO',52,6); special('OMNIA',41,20); special('PUERTO',30,33)
# ---------- tiles ----------
tiles=[];index={}
def add(px,attr,hb=0):
    k=(bytes(np.asarray(px,np.uint8).flatten()),attr,hb)
    if k not in index: index[k]=len(tiles); tiles.append((np.asarray(px,np.uint8).reshape(8,7),attr,hb))
    return index[k]
def tex(f,cx,cy,attr,hb=0):
    return add([[1 if f((cx&1)*7+x,(cy&1)*8+y) else 0 for x in range(7)] for y in range(8)],attr,hb)
sea=lambda x,y:(x%2==0) and ((y==2 and x%14<9) or (y==10 and x%14>4))
def seaf(x,y): return x%2==0 and ((y==2 and x<8) or (y==3 and 8<=x<12) or (y==10 and x>=6) or (y==11 and 2<=x<6))
def grassf(x,y): return (x,y) in {(1,2),(3,1),(9,5),(11,4),(5,10),(3,11),(11,13),(13,12)}
def beachf(x,y): return x%2==1 and (x+y*3)%4==1 and y%2==0
def treef(x,y):
    d=math.hypot((x-6.5),(y-7.5)*.92)
    return 5.6<d<6.8 or (d<=5.6 and x%2==1 and (y+x//2)%2==0)
def walkf(x,y): return y%4==1 and x%4==(1 if (y//4)%2 else 3)
def rockf(x,y):
    return (abs((x%14)-6.5)+0.0<=((y%8)*.9) and (abs((x%14)-6.5)>((y%8)*.9-1.2))) or (x%14>7 and (x+y)%3==0 and abs((x%14)-6.5)<(y%8)*.9)
def lavaf(x,y): return x%2==1 and (x*3+y*5)%7<4
def plankf(x,y): return y%4==3 or (x==0 and (y//4)%2==0) or (x==7 and (y//4)%2)
def styl(s,x,y):
    if s==0: return (x+y*2)%8==0 and y%2==0
    if s==1: return y%2==0 and x%2==0
    if s==2: return (x+y)%2==0
    if s==3: return True
    if s==4: return y%3==0
C=np.zeros((CH,CW),int)
A=np.zeros((CH,CW),int)
kind=[['']*CW for _ in range(CH)]
for y in range(CH):
    for x in range(CW): kind[y][x]=M[y//4][x//4][0]
isR=lambda x,y:0<=x<MW and 0<=y<MH and M[y][x]=='R'
EX=[[ (1 if isR(x,y-1) else 0)|(2 if isR(x+1,y) else 0)|(4 if isR(x,y+1) else 0)|(8 if isR(x-1,y) else 0) if M[y][x]=='R' else 0 for x in range(MW)] for y in range(MH)]
roadc=lambda x,y:0<=x<CW and 0<=y<CH and kind[y][x]=='R'
# acera
walk=np.zeros((CH,CW),bool); bld=np.zeros((CH,CW),bool)
for y in range(CH):
    for x in range(CW):
        k=kind[y][x]
        if k in 'BHWS':
            if k!='S' and any(roadc(x+a,y+b) for a in(-1,0,1) for b in(-1,0,1)): walk[y,x]=True
            elif k!='S': bld[y,x]=True
own=np.zeros((CH,CW),int); B={}
nb=0
for y in range(CH):
    for x in range(CW):
        if not bld[y,x] or own[y,x]: continue
        k=kind[y][x]
        if k=='H': tw,th=rnd.choice([(3,3),(4,3),(3,4)])
        elif k=='W': tw,th=rnd.choice([(7,4),(5,6),(8,5)])
        else: tw,th=rnd.choice([(4,4),(5,5),(6,4),(4,6),(3,5)])
        ok=lambda xx,yy: xx<CW and yy<CH and bld[yy,xx] and not own[yy,xx] and kind[yy][xx]==k
        w=0
        while ok(x+w,y) and w<tw: w+=1
        r=0
        while ok(x+w+r,y) and r<3: r+=1
        if r and r<3: w+=r
        h=1
        while h<th and all(ok(x+i,y+h) for i in range(w)): h+=1
        r=0
        while r<3 and all(ok(x+i,y+h+r) for i in range(w)): r+=1
        if r and r<3: h+=r
        nb+=1; own[y:y+h,x:x+w]=nb
        st={'H':[1,1,2,0],'W':[4,4,0],'B':[0,2,3,2,0]}[k]
        B[nb]=(x,y,w,h,rnd.choice(st) if w>1 and h>1 else -1,k)
def btile(n,x,y):
    bx,by,w,h,s,k=B[n]
    if s<0: return None
    L,Rr,T,Bo=x==bx,x==bx+w-1,y==by,y==by+h-1
    if k=='H' and (Rr or Bo) and w>2 and h>2: return tex(grassf,x,y,GRASS)
    if k=='H' and w>2 and h>2: Rr,Bo=x==bx+w-2,y==by+h-2
    px=np.zeros((8,7),int)
    for j in range(8):
        for i in range(7): px[j,i]=1 if styl(s,(x&1)*7+i,(y&1)*8+j) else 0
    det=(x-bx,y-by)
    if s in(0,2) and w>3 and h>3 and det==(1,1): px[:]=0; px[1:7,1:6]=1; px[3:5,2:5]=0
    if s==3:
        if det==(1,1): px[2:6,1:6]=0; px[3:5,2:5]=1
        if det==(w-2,h-2): px[1:7,3:5]=0; px[3:5,1:6]=0
    if s==4 and det==(w//2,h//2): px[:]=0; px[1:7,1]=1;px[1:7,5]=1;px[1,1:6]=1;px[6,1:6]=1
    if L: px[:,0:3]=0; px[:,1]=1
    if Rr: px[:,4:]=0; px[:,5]=1
    if T: px[0:3,:]=0; px[1,(1 if L else 0):(6 if Rr else 7)]=1
    if Bo: px[5:,:]=0; px[5:7,(1 if L else 0):(6 if Rr else 7)]=1; px[7]=0
    if L: px[:,0]=0
    if Rr: px[:,6]=0
    if T: px[0]=0
    return add(px,SOLID)
def walktile(x,y):
    px=np.array([[1 if walkf((x&1)*7+i,(y&1)*8+j) else 0 for i in range(7)] for j in range(8)])
    if roadc(x,y-1): px[0,:]=1
    if roadc(x,y+1): px[7,:]=1
    if roadc(x-1,y): px[:,0:2]=1
    if roadc(x+1,y): px[:,5:7]=1
    return add(px,FREE)
def roadtile(x,y):
    e=EX[y//4][x//4]; cx,cy=x&3,y&3; px=np.zeros((8,7),int); mx,my=x//4,y//4
    cnt=lambda a,b: bin(EX[b][a]).count('1') if isR(a,b) else 0
    if e==10:
        if (cnt(mx+1,my)>2 and cx==3) or (cnt(mx-1,my)>2 and cx==0): px[[1,2,5,6],1:6]=1
        elif cy==1: px[7,1:5]=1
    elif e==5:
        if (cnt(mx,my+1)>2 and cy==3) or (cnt(mx,my-1)>2 and cy==0): px[1:7,1:3]=1; px[1:7,5:7]=1
        elif cx==1: px[1:5,5:7]=1
    # borde si linda con campo
    n=lambda a,b: 0<=x+a<CW and 0<=y+b<CH and kind[y+b][x+a] in 'gfbml~D'
    if n(0,-1): px[0,:]=1
    if n(0,1): px[7,:]=1
    if n(-1,0): px[:,0:2]=1
    if n(1,0): px[:,5:7]=1
    return add(px,FREE)
# edificios especiales: arte 28x32
def text(px,s,x,y):
    for ch in s:
        for r,row in enumerate(rows(ch)):
            for c,v in enumerate(row): px[y+r,x+c]=v
        x+=6
def frame(px,a,b,c,d,v=1): px[b,a:c+1]=v;px[d,a:c+1]=v;px[b:d+1,a]=v;px[b:d+1,c]=v
def spart(name):
    p=np.zeros((32,28),int)
    if name=='TALLER':
        frame(p,1,1,26,30);frame(p,2,1,25,30); 
        for y in range(4,28):
            for x in range(4,24): p[y,x]=y%3==0
        p[9:23,6:22]=0; frame(p,6,9,21,22); p[12:14,9:19]=1; p[14:20,13:15]=1
    elif name=='RADIO':
        frame(p,1,1,26,30)
        for r in(4,8,12):
            for a in range(0,360,3):
                y=int(16+r*math.sin(math.radians(a))); x=int(13.5+r*math.cos(math.radians(a)))
                if abs(math.cos(math.radians(a)))>.5: p[y,x]=1
        p[13:19,12:16]=1
    elif name.startswith('ANT'):
        frame(p,1,1,26,30,1)
        for i in range(24): p[4+i,2+i]=1;p[4+i,3+i]=1;p[4+i,25-i]=1;p[4+i,24-i]=1
        p[10:22,8:20]=0; frame(p,8,10,19,21); p[13:19,11:17]=1; p[15:17,13:15]=0
    elif name=='FARO':
        for y in range(32):
            for x in range(28):
                d=math.hypot(x-13.5,(y-15.5)*.9)
                p[y,x]=1 if (11.5<d<13.5) or d<4 or (6<d<11 and (math.degrees(math.atan2(y-15.5,x-13.5))//30)%2==0) else 0
    elif name=='OMNIA':
        p[1:31,1:27]=1
        for y in range(32):
            for x in range(28):
                if 6<math.hypot(x-13.5,(y-15.5)*.9)<10: p[y,x]=0
        p[14:18,12:16]=0
    elif name=='PUERTO':
        frame(p,1,1,26,30); frame(p,3,3,24,28); text(p,'P',11,12); 
        for i in range(5,23,3): p[5:9,i]=1;p[23:27,i]=1
    return p
arts={n:spart(n) for n in SPEC}
for y in range(CH):
    for x in range(CW):
        k=kind[y][x]
        if k=='R': t=roadtile(x,y)
        elif k=='S':
            n=M[y//4][x//4][1:]; cx,cy=x&3,y&3; t=add(arts[n][cy*8:cy*8+8,cx*7:cx*7+7],SOLID)
        elif walk[y,x]: t=walktile(x,y)
        elif k in 'BHW':
            t=btile(own[y,x],x,y)
            if t is None: t=tex(walkf,x,y,FREE)
        elif k=='~': t=tex(seaf,x,y,WATER,1)
        elif k=='b': t=tex(beachf,x,y,GRASS,1)
        elif k=='g': t=tex(grassf,x,y,GRASS)
        elif k=='f': t=tex(treef,x,y,COVER)
        elif k=='m': t=tex(rockf,x,y,SOLID)
        elif k=='l': t=tex(lavaf,x,y,SOLID,1)
        elif k=='D': t=tex(plankf,x,y,FREE)
        C[y,x]=t
assert len(tiles)<255,len(tiles)
def render():
    img=np.zeros((CH*8,CW*7),np.uint8)
    for y in range(CH):
        for x in range(CW): img[y*8:y*8+8,x*7:x*7+7]=tiles[C[y,x]][0]*255
    return img
def lz4(d):  # compresor LZ4 (bloque) codicioso con hash de 4 bytes
    out=bytearray();i=0;anc=0;n=len(d);tab={}
    def emit(lit,ml,off):
        l=len(lit);t=(min(l,15)<<4)|(min(ml-4,15) if ml else 0);out.append(t)
        if l>=15:
            l-=15
            while l>=255:out.append(255);l-=255
            out.append(l)
        out.extend(lit)
        if ml:
            out.extend((off&255,off>>8));m=ml-4
            if m>=15:
                m-=15
                while m>=255:out.append(255);m-=255
                out.append(m)
    while i<n-4:
        k=d[i:i+4];best=0;bo=0
        for p in reversed(tab.get(k,[])[-64:]):
            l=4
            while i+l<n and d[p+l]==d[i+l]:l+=1
            if l>best:best=l;bo=i-p
        if best>=4:
            emit(d[anc:i],best,bo)
            for q in range(i,min(i+best,n-4)):tab.setdefault(d[q:q+4],[]).append(q)
            i+=best;anc=i
        else:tab.setdefault(k,[]).append(i);i+=1
    emit(d[anc:n],0,0);return bytes(out)
if __name__=='__main__':
    from PIL import Image
    z=lz4(bytes(C.astype(np.uint8).flatten())); print('tiles',len(tiles),'mapa lz4',len(z))
    im=Image.fromarray(render()); im.save('build/world.png'); im.resize((896,640),Image.BOX).save('build/world_s.png'); im.crop((24*28,17*32,24*28+560,17*32+400)).resize((1120,800)).save('build/world_c.png')
