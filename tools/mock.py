# Bocetos a resolucion real (280x192, 1 bit) y sprite trasero del deportivo de GTA VI / VICE CITY
import numpy as np, math, random
from PIL import Image, ImageDraw
from font import rows
W,H=280,192; HOR=84; BOT=160
def text(d,s,x,y,v=1,k=1):
    for ch in s:
        for r,row in enumerate(rows(ch)):
            for c,b in enumerate(row):
                if b: d.rectangle([x+c*k,y+r*k,x+c*k+k-1,y+r*k+k-1],fill=v)
        x+=6*k
def hud(d,obj,bars):
    d.rectangle([0,BOT,W,H],fill=0); d.line([0,BOT,W,BOT],fill=1)
    text(d,obj,6,BOT+5); text(d,'€0350',6,BOT+18); text(d,'SEÑAL',150,BOT+18)
    for i in range(5):
        b=[186+i*9,BOT+25-i*3,191+i*9,BOT+25]; d.rectangle(b,fill=1 if i<bars else 0,outline=1)
def car_rear():
    # Deportivo 80s estilo Cheetah/Testarossa (62x34): carroceria ancha, aleron, rejilla y doble escape
    im=Image.new('1',(62,34),0); d=ImageDraw.Draw(im); m=Image.new('1',(62,34),0); q=ImageDraw.Draw(m)
    body=[(2,15),(9,11),(17,3),(44,3),(52,11),(59,15),(61,19),(61,28),(0,28),(0,19)]
    for p in (d,q):
        p.polygon(body,fill=1)
        p.rectangle([4,11,57,13],fill=1)  # aleron trasero ancho
    for x in (3,48):
        q.rectangle([x,27,x+10,33],fill=1); d.rectangle([x,29,x+10,33],fill=1); d.rectangle([x+2,29,x+8,31],fill=0)
    d.polygon([(19,5),(42,5),(46,11),(15,11)],fill=0)  # luneta con lamas 80s
    for yy in (7,9): d.line([(17,yy),(44,yy)],fill=1)
    d.line([2,15,59,15],fill=0)
    for x in (3,42):  # pilotos traseros anchos con rejilla
        d.rectangle([x,17,x+16,22],fill=0); d.rectangle([x+2,18,x+14,21],fill=1)
        for lx in (x+6,x+10): d.line([lx,18,lx,21],fill=0)
    d.rectangle([23,18,38,23],fill=0); d.rectangle([25,19,36,22],fill=1)  # matricula
    d.line([1,25,60,25],fill=0)
    for x in (15,43): d.rectangle([x,26,x+3,28],fill=0)  # doble escape
    return im,m
def drive():
    im=Image.new('1',(W,H),0); d=ImageDraw.Draw(im); r=random.Random(4)
    for _ in range(45): d.point((r.randrange(W),r.randrange(50)),1)
    d.ellipse([222,10,246,32],fill=1); d.ellipse([216,7,238,28],fill=0)
    volc=[(0,HOR),(48,52),(70,34),(80,38),(90,33),(112,54),(168,HOR)]
    d.polygon(volc,fill=0); d.line(volc,fill=1)
    for y in range(36,HOR,3):
        for x in range(80+(y-36)//3,80+int((y-34)*1.6)):
            if (x+y)%4==0: d.point((x,y),1)
    x=150
    while x<W:
        w=r.choice([9,12,15]); h=r.choice([12,18,26,34]); d.rectangle([x,HOR-h,x+w,HOR],fill=0,outline=1)
        for yy in range(HOR-h+3,HOR-2,4):
            for xx in range(x+2,x+w-1,3):
                if r.random()<.55: d.line([xx,yy,xx,yy+1],fill=1)
        x+=w
    d.line([0,HOR,W,HOR],fill=1)
    def cen(y): t=(BOT-y)/(BOT-HOR); return 140+46*t*t*t
    def hw(y): return 5+(y-HOR)*1.62
    px=im.load()
    for y in range(HOR+1,BOT):
        z=900/(y-HOR+3); b=int(z*.45)%2; c,h=cen(y),hw(y)
        for x in range(W):
            o=abs(x-c)
            if o<h: v=o<max(.6,h*.018) and int(z*.7)%2==0
            elif o<h*1.06+1: v=1
            else: v=((x+y*2)%4==0) if b else ((x*3+y*2)%8==0 and y%2==0)
            px[x,y]=1 if v else 0
    for y,side,ht in ((97,-1,30),(97,1,34),(108,1,58),(112,-1,64),(128,1,110),(134,-1,112)):
        c,h=cen(y),hw(y); w=(y-HOR)*1.3; top=max(2,y-ht)
        xa=c+side*(h*1.25); xb=xa+side*w; a,b=sorted((xa,xb))
        d.rectangle([a,top,b,y],fill=0,outline=1); s=max(3,(y-HOR)//5)
        yy=top+s
        while yy<y-s*1.6:
            xx=a+s*.8
            while xx<b-s*.8:
                if r.random()<.7: d.rectangle([xx,yy,xx+s*.5,yy+s*.6],fill=1)
                xx+=s*1.25
            yy+=s*1.4
    s,m=car_rear()
    for f,x,y in ((.36,164,97),(1,112,122)):
        z=(max(1,int(62*f)),max(1,int(34*f))); im.paste(s.resize(z),(x,y),m.resize(z))
    hud(d,'LLEVA EL ORDENADOR A LA RADIO',2); return im
def limb(d,a,b,w,v=1):
    d.line([a,b],fill=v,width=w); q=w/2-.5
    for p in (a,b): d.ellipse([p[0]-q,p[1]-q,p[0]+q,p[1]+q],fill=v)
def nora(ph,run=True):  # esqueleto: 8 fases de carrera
    K=4; im=Image.new('L',(36*K,48*K),0); d=ImageDraw.Draw(im); S=lambda p:(p[0]*K,p[1]*K)
    t=ph/8*2*math.pi; bob=abs(math.sin(t))*2 if run else 0
    hip=(17,27-bob); sh=(20 if run else 17.5,14.5-bob)
    def j(p,a,l): return (p[0]+math.sin(a)*l,p[1]+math.cos(a)*l)
    def leg(o):
        a=.95*math.sin(t+o) if run else .1*(1 if o else -1); k=(.35+1.25*max(0,math.cos(t+o+.35))) if run else 0
        kn=j(hip,a,9.5); an=j(kn,a-k,9.5); return kn,an,(an[0]+3.6,an[1]+.4)
    def arm(o):
        a=-1.0*math.sin(t+o) if run else .05; e=j(sh,a,6.5); return e,j(e,a+(1.35 if run else .15),6)
    for o,sh_ in ((math.pi,150),(0,255)):
        kn,an,to=leg(o); e,ha=arm(o)
        if o: limb(d,S(sh),S(e),3*K,sh_); limb(d,S(e),S(ha),2*K,sh_)
        limb(d,S(hip),S(kn),4*K,sh_); limb(d,S(kn),S(an),3*K,sh_); limb(d,S(an),S(to),2*K,sh_)
    d.polygon([S((sh[0]-4,sh[1]-2)),S((sh[0]+3.5,sh[1]-2)),S((hip[0]+3.5,hip[1]+1)),S((hip[0]-3.5,hip[1]+1))],fill=255)
    hx,hy=sh[0]+1.2,sh[1]-7.2; d.ellipse([*S((hx-4,hy-4.4)),*S((hx+4,hy+4.4))],fill=255)
    d.line([S((hx+1,hy-.6)),S((hx+4,hy-.6))],fill=0,width=K)
    limb(d,S((hx-3.5,hy)),S((hx-8 if run else hx-5,hy+(1 if run else 6))),2*K)
    d.line([S((sh[0]+2.5,sh[1]-1)),S((hip[0]-3,hip[1]-1))],fill=0,width=K)
    e,ha=arm(0); limb(d,S(sh),S(e),4*K,0); limb(d,S(sh),S(e),2*K+2); limb(d,S(e),S(ha),2*K)
    a=np.asarray(im.resize((36,48),Image.BOX)); g=np.indices(a.shape).sum(0)%2
    return Image.fromarray((((a>175)|((a>75)&(g==0)))*255).astype(np.uint8)).convert('1')
def car_side(d,x,y):
    d.polygon([(x,y+16),(x+3,y+11),(x+22,y+9),(x+33,y),(x+62,y),(x+76,y+10),(x+94,y+13),(x+96,y+23),(x,y+23)],fill=1)
    d.polygon([(x+27,y+9),(x+35,y+2),(x+46,y+2),(x+46,y+9)],fill=0); d.polygon([(x+49,y+9),(x+49,y+2),(x+61,y+2),(x+70,y+9)],fill=0)
    d.line([x+47,y+11,x+47,y+21],fill=0); d.line([x+51,y+13,x+56,y+13],fill=0)
    for c in (x+19,x+76): d.ellipse([c-9,y+14,c+9,y+32],fill=0); d.ellipse([c-7,y+16,c+7,y+30],fill=1); d.ellipse([c-3,y+20,c+3,y+26],fill=0)
def foot():
    im=Image.new('1',(W,H),0); d=ImageDraw.Draw(im); r=random.Random(7)
    for _ in range(30): d.point((r.randrange(W),r.randrange(22)),1)
    for x,w,top in ((0,92,20),(92,104,8),(196,84,28)):
        d.rectangle([x,top,x+w,132],fill=0,outline=1); d.rectangle([x,top,x+w,top+4],fill=1)
        for yy in range(top+12,78,24):
            for xx in range(x+9,x+w-14,23):
                d.rectangle([xx,yy,xx+13,yy+15],outline=1); lit=r.random()<.45
                for a in range(xx+2,xx+12):
                    for b in range(yy+2,yy+14):
                        if lit or (a+b)%4==0: d.point((a,b),1)
                d.line([xx+6,yy,xx+6,yy+15],fill=0 if lit else 1); d.line([xx-2,yy+17,xx+15,yy+17],fill=1)
    d.rectangle([98,84,190,97],fill=1); text(d,'RADIO BRASA',111,87,0)
    d.rectangle([130,102,154,132],fill=0,outline=1); d.rectangle([133,105,151,120],outline=1); d.point((150,124),1)
    for x0 in (8,204):
        d.rectangle([x0,92,x0+66,132],outline=1)
        for y in range(95,131,4): d.line([x0+2,y,x0+64,y],fill=1)
    d.rectangle([0,133,W,BOT],fill=0); d.line([0,133,W,133],fill=1)
    for y in range(135,144,2):
        for x in range((y*3)%8,W,8): d.point((x,y),1)
    d.rectangle([0,145,W,146],fill=1)
    d.rectangle([88,60,90,140],fill=1); d.rectangle([84,137,94,140],fill=1); d.line([90,60,102,56],fill=1); d.rectangle([100,55,110,58],fill=1)
    car_side(d,176,122)
    n=nora(1); m=np.asarray(n); mm=np.zeros_like(m)
    for a in(-1,0,1):
        for b in(-1,0,1): mm|=np.roll(np.roll(m,a,0),b,1)
    im.paste(n,(112,97),Image.fromarray((mm*255).astype(np.uint8)).convert('1'))
    hud(d,'ENTRA EN EL COCHE',0); return im
if __name__=='__main__':
    o=Image.new('1',(W*4+16,H*2+16+48*3),0); big=lambda i,k:i.resize((i.width*k,i.height*k),Image.NEAREST)
    o.paste(big(drive(),2),(0,0)); o.paste(big(foot(),2),(W*2+16,0))
    for i in range(8): o.paste(big(nora(i),3),(i*124+4,H*2+12))
    o.convert('L').save('build/mock.png')
