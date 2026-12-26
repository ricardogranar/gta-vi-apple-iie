import numpy as np, math
from PIL import Image, ImageDraw
def person(ph,mode='run',guard=False,Kk=4,zoom=1,hero=0,dress=0):
    im=Image.new('L',(44*Kk,50*Kk),0); d=ImageDraw.Draw(im); S=lambda p:(p[0]*Kk,p[1]*Kk)
    def limb(a,b,w,v=255):
        d.line([S(a),S(b)],fill=v,width=int(w*Kk)); q=w/2
        for p in(a,b): d.ellipse([*S((p[0]-q,p[1]-q)),*S((p[0]+q,p[1]+q))],fill=v)
    run=mode in('run','walk'); amp=.95 if mode=='run' else (.62 if hero else .5); t=ph/8*2*math.pi
    bob=abs(math.sin(t))*(2 if mode=='run' else 1) if run else 0
    hip=(21,28-bob); sh=(hip[0]+(3.2 if mode=='run' else .8),15-bob)
    j=lambda p,a,l:(p[0]+math.sin(a)*l,p[1]+math.cos(a)*l)
    def leg(o):
        if mode=='jump': a,k=(1.15,1.5) if o==0 else (-.35,.9)
        elif run: a=amp*math.sin(t+o); k=.3+(1.3 if mode=='run' else .7)*max(0,math.cos(t+o+.35))
        else: a,k=(.12,.05) if o==0 else (-.12,.05)
        kn=j(hip,a,9.6); an=j(kn,a-k,9.4); return kn,an,(an[0]+3.6,an[1]+.5)
    def arm(o):
        if mode=='jump': a,b=(1.9,.5) if o==0 else (-1.2,.5)
        elif run: a=-amp*math.sin(t+o); b=1.35 if mode=='run' else .5
        else: a,b=.05,.2
        e=j(sh,a,6.6); return e,j(e,a+b,6.2)
    for o,v in((math.pi,150),(0,255)):
        kn,an,to=leg(o); e,h=arm(o)
        if o: limb(sh,e,3,v);limb(e,h,2.2,v)
        limb(hip,kn,4.4,v);limb(kn,an,3.2,v);limb(an,to,2.4,v)
    w=1 if guard else (.7 if hero else 0)
    if dress==0:  # torso completo
        d.polygon([S((sh[0]-4-w,sh[1]-2)),S((sh[0]+3.6+w,sh[1]-2)),S((hip[0]+3.6+w,hip[1]+1)),S((hip[0]-3.6-w,hip[1]+1))],fill=255)
    elif dress==1:  # torso solo hasta la cintura (bailarina a media ropa)
        d.polygon([S((sh[0]-4-w,sh[1]-2)),S((sh[0]+3.6+w,sh[1]-2)),S((hip[0]+3.6+w,hip[1]-6)),S((hip[0]-3.6-w,hip[1]-6))],fill=255)
    hx,hy=sh[0]+1.2,sh[1]-7.4; d.ellipse([*S((hx-4,hy-4.6)),*S((hx+4,hy+4.4))],fill=255)
    if guard:
        d.rectangle([*S((hx-4.5,hy-1.4)),*S((hx+6.5,hy-.4))],fill=0); d.rectangle([*S((hx-4.5,hy-5.6)),*S((hx+4.5,hy-1.6))],fill=255); d.rectangle([*S((hx+3,hy-2.6)),*S((hx+7,hy-1.6))],fill=255)
        d.rectangle([*S((hip[0]-5,hip[1]-2.2)),*S((hip[0]+5,hip[1]-1))],fill=0)
    else:
        d.rectangle([*S((hx+1.4,hy-1)),*S((hx+4,hy))],fill=0)
        if hero==0:  # Lucia: coleta y bandolera
            limb((hx-3.4,hy-1),(hx-(9 if mode!='idle' else 5.5),hy+(1 if mode!='idle' else 7)),2.2)
            d.line([S((sh[0]+2.8,sh[1]-1)),S((hip[0]-3,hip[1]-1.5))],fill=0,width=Kk)
            limb((hip[0]-4.5,hip[1]-3),(hip[0]-4.5,hip[1]),3)
        else:        # Jason: pelo corto (sin coleta), barba sutil y pistola en guardia baja en reposo
            d.rectangle([*S((hx+1.2,hy+1.8)),*S((hx+3.6,hy+3.4))],fill=0)
            if mode=='idle':
                e,h=arm(0)
                d.line([S((sh[0]+2,sh[1]+4)),S((sh[0]+7.5,sh[1]+5.5))],fill=255,width=int(2.2*Kk))
                d.line([S((sh[0]+7,sh[1]+5.5)),S((sh[0]+11.5,sh[1]+4.5))],fill=255,width=int(1.6*Kk))
    e,h=arm(0); limb(sh,e,4.6,0); limb(sh,e,2.8); limb(e,h,2.2)
    a=np.asarray(im.resize((round(44*zoom),round(50*zoom)),Image.BOX)); g=np.indices(a.shape).sum(0)%2
    return ((a>170)|((a>75)&(g==0))).astype(int)
FR=[person(i) for i in range(8)]  # carrera Lucia 0-7
FR += [person(0,'idle'),person(0,'jump'),person(0,'idle',hero=1),person(0,'jump',hero=1)]  # idle/salto Lucia 8-9, Jason 10-11
FR += [person(i,'walk',hero=1) for i in (0,2,4,6)]  # carrera Jason 12-15 (4 fases)
FR += [person(i,'walk',True) for i in(0,2,4,6)]  # guardias 16-19
_f=np.zeros((50,44),int)
for y,r in enumerate(('0010100','0111110','1111111','0111110','0010100')):
    for x,c in enumerate(r): _f[y+20,18+x]=int(c)
FR.append(_f)
FR.append(person(0,'idle',zoom=.5,dress=1))  # bailarina Malibu (frame 21, a escala 0.5: 104 bytes)
def pack(a):
    m=a.copy()
    for dy in(-1,0,1):
        for dx in(-1,0,1): m|=np.roll(np.roll(a,dy,0),dx,1)
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]; y0,y1,x0,x1=ys[0],ys[-1],xs[0],xs[-1]
    w=(x1-x0+7)//7; out=[w,y1-y0+1,21-x0,y1-y0]
    for y in range(y0,y1+1):
        for c in range(w):
            for s in(m,a):
                v=0
                for k in range(7):
                    x=x0+c*7+k
                    if x<=x1 and s[y,x]: v|=1<<k
                out.append(v)
    return out
