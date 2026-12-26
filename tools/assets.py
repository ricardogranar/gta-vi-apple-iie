import numpy as np, random
from PIL import Image, ImageDraw
import mock, font
HOR=85; N=75
o=open('build/assets.inc','w')
def by(name,b):
    b=[int(v)&255 for v in b]; o.write(name+':\n')
    for i in range(0,len(b),16): o.write(' .byte '+','.join('$%02X'%v for v in b[i:i+16])+'\n')
def pack(a):  # filas -> bytes hi-res (bit0 = izquierda)
    h,w=a.shape; W=(w+6)//7; p=np.zeros((h,W*7),int); p[:,:w]=a
    return [sum(int(p[y,c*7+k])<<k for k in range(7)) for y in range(h) for c in range(W)],W
# cielo
import scenes as S_
im,d=S_.new(); S_.dusk(im,84); im=im.crop((0,0,280,HOR)); d=ImageDraw.Draw(im); r=random.Random(4); S_.volcano(d,78,84,74,60)

for yy in range(6,36):
    for xx in range(212,250):
        if (xx-234)**2+(yy-21)**2<140 and (xx-228)**2+(yy-18)**2>110: im.putpixel((xx,yy),S_.W)
x=150
while x<280:
    w=r.choice([14,14,21]); h=r.choice([12,18,26,34]); d.rectangle([x,84-h,x+w,84],fill=S_.K); d.line([x,84-h,x+w,84-h],fill=S_.W)
    for yy in range(84-h+3,82,4):
        for xx in range(x+2,x+w-2,4):
            if r.random()<.6: d.rectangle([xx,yy,xx+1,yy+1],fill=S_.W)
    x+=w
d.line([0,84,280,84],fill=S_.W)
by('sky',S_.enc(im))
# carretera: i=0..74 (y=85+i); unidades de 2 px con origen 58
by('hw',[4+i*0.80 for i in range(N)])
zs=[min(255,max(0,2400/(i+.5)-32)) for i in range(N)]; by('zt',zs)
by('ytab',[min(74,round(2400/(z+32))) for z in range(256)])
by('texA',[(0x22,0x08)[(i>>1)&1] for i in range(N)]); by('texB',[(0x55,0x2A)[(i>>1)&1] for i in range(N)])
col=[];bit=[]
for u in range(256):
    p=(u-58)*2
    if p<0: col.append(255);bit.append(0)
    elif p>=280: col.append(40);bit.append(0)
    else: col.append(p//7);bit.append(p%7)
by('colT',col);by('bitT',bit)
by('LM',[(1<<b)-1 for b in range(7)]); by('EW',[(7<<b)&127 for b in range(7)]); by('RM',[127&~((8<<b)-1) for b in range(7)])
by('DM',[(1<<b) for b in range(7)]); by('DW',[min(127,(7<<b)&127) for b in range(7)])
by('bw',[max(1,round(i*1.3/7)) for i in range(N)]); by('bh',[min(150,round(i*1.9)+4) for i in range(N)]); by('bo',[min(120,(4+i*.8)*1.28+1) for i in range(N)])
BO=[min(120,(4+i*.8)*1.28+1) for i in range(N)]; BH=[min(150,round(i*1.9)+4) for i in range(N)]
by('sdn',[0 if i<8 else min(4,1+i//14) for i in range(N)]); by('sds',[max(1,round((BH[i]-i)*7/(2*BO[i]))) for i in range(N)]); by('sdb',[max(1,round(i*7/(2*BO[i]))) for i in range(N)])
by('lh',[round(i*1.35) for i in range(N)])
# coches (vista trasera): datos y mascara
s,m=mock.car_rear()
def spr(name,f):
    z=(max(4,round(62*f)),max(3,round(34*f)))
    a=np.asarray(s.convert('L').resize(z,Image.BOX))>120; b=np.asarray(m.convert('L').resize(z,Image.BOX))>90
    b=np.pad(b,1); e=b.copy()
    for dy in(-1,0,1):
        for dx in(-1,0,1): e|=np.roll(np.roll(b,dy,0),dx,1)
    a=np.pad(a,1); D,W=pack(a.astype(int)); K,_=pack(e.astype(int)); h=a.shape[0]
    M=[(~k)&0x7F|0x80 for k in K]; o.write(f'{name}_w={W}\n{name}_h={h}\n')
    if name!='pc': by(name+'_d',D); by(name+'_m',M)
    return D,M,W
for k,f in enumerate((.12,.2,.32,.5,.75)): spr(f'tc{k}',f)
PC=spr('pc',1.0)
o.write('pcdraw:\n')
D,K,W=PC
for y in range(len(D)//W):
    o.write(' jsr pcline\n'); last=None; pend=0
    for c in range(W):
        k=K[y*W+c]&127; v=D[y*W+c]
        if k==127: pend+=1; continue
        o.write(' iny\n'*pend); pend=0
        if k==0:
            if last!=v: o.write(f' lda #${v:02X}\n')
            last=v
        else: o.write(f' lda (dp),y\n and #${k|128:02X}\n ora #${v:02X}\n'); last=None
        o.write(' sta (dp),y\n'); pend=1
o.write(' rts\n')
o.write('.define SPL '+','.join(f'tc{k}_d' for k in range(5))+'\n.define SPM '+','.join(f'tc{k}_m' for k in range(5))+'\n')
by('tcsel',[0 if i<12 else 1 if i<20 else 2 if i<32 else 3 if i<50 else 4 for i in range(N)])
f=[]
for ch in font.ORDER:
    R=font.rows(ch); f+= [sum(b<<(k+1) for k,b in enumerate(q)) for q in R]+[0]
by('fontd',f)
def st(n,t): by(n,font.enc(t)+[255])
st('s_obj','LLEVA LA CINTA AL FARO'); st('s_hud','€0350      KM/H 000'); o.close()  # s_obj: sin uso en main.s/foot.s (revisado)
# ---- parte a pie ----
import scenes, sprites, world
o=open('build/foot_assets.inc','w')
for n,f in scenes.SC: by('sc_'+n,world.lz4(scenes.enc(f())))
def msg(t): assert len(t)<=38,(t,len(t)); return font.enc(t.ljust(38))+[255]
MS=['ROBA UN AUTO Y ESCAPA','CONDUCE A MALIBU CLUB','JASON: INFILTRA EL ALMACÉN','SUBE: COPIA LA CINTA','¡ESCAPA! ROBA OTRO COCHE','LLEVA LA CINTA AL FARO','MISIÓN COMPLETA: +€2000','MODO LIBRE: LEONIDA ES TUYA',
 'BOTÓN 1: ROBAR EL COCHE','BOTÓN 1: COPIAR LA CINTA','¡TE HAN PILLADO!','DOWNTOWN: FRENA Y PULSA BOTÓN 1','MALIBU: FRENA Y PULSA BOTÓN 1','FARO: FRENA Y PULSA BOTÓN 1','COPIANDO...']
for i,t in enumerate(MS): by(f'ms{i}',msg(t))
o.write('.define MSL '+','.join(f'ms{i}' for i in range(len(MS)))+'\n')
st('s_hud2','BUSCADA'); st('s_kmh','KM/H     '); st('s_ben','BENGALAS '); o.close()  # BUSCADA: las 5 barras se leen como estrellas de búsqueda
o=open('build/lc_assets.inc','w'); n=len(sprites.FR)
for i,a in enumerate(sprites.FR): by(f'fr{i}',sprites.pack(a))
o.write('.define FRL '+','.join(f'fr{i}' for i in range(n))+'\nsprlo: .lobytes FRL\nsprhi: .hibytes FRL\n'); o.close()

# ---- portada y música: adaptación Apple IIe de «Flower in a Hurricane» (Justice feat. Tame Impala, SZA y King Gizzard & The Lizard Wizard, GTA VI) ----
import music
o=open('build/title_assets.inc','w')
b=scenes.enc(scenes.s_title()); m=bytearray(8192)
for y in range(192):
    a=((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40; m[a:a+40]=b[y*40:y*40+40]
by('tpic',world.lz4(bytes(m))); music.emit(by); o.close()
