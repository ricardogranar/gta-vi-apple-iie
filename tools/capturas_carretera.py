# Hojas de capturas ampliadas de la carretera (distritos, persecucion, controles, saltos, objetivos). Salen en build/capturas.
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from PIL import Image
from pruebas_carretera import *
from piloto import piloto
_alv=alvolante
def alvolante(par=0,sig=1,**k):
    "como el de las pruebas, pero con el marcador SE BUSCA pintado de verdad: subir al coche suma una barra y lo repinta"
    boot=G.boot
    def b(s,*a,**z): r=boot(s,*a,**z); s.po('sig',max(0,sig-1)); return r
    G.boot=b
    try: return _alv(par,sig,**k)
    finally: G.boot=boot
D='build/capturas'; os.makedirs(D,exist_ok=True); F=[]
def foto(g,n): g.shot(f'{D}/{n}.ppm'); F.append(f'{D}/{n}.ppm')
def hoja(n,cols=2,esc=3):
    ims=[Image.open(f).convert('L').resize((280,192),0) for f in F]; r=(len(ims)+cols-1)//cols; o=Image.new('L',(cols*(280*esc+6),r*(192*esc+6)),90)
    for i,m in enumerate(ims): o.paste(m.resize((280*esc,192*esc),0),((i%cols)*(280*esc+6),(i//cols)*(192*esc+6)))
    o.save(f'{D}/{n}.png'); [os.remove(f) for f in F]; F.clear(); print(f'{D}/{n}.png')
def distritos():
    for d in range(6):
        g=alvolante(d*4+1,0)
        for _ in range(55): piloto(g); g.po('pte',0); g.po('seg',d*8+2)
        g.po('sig',0); foto(g,f'd{d}'); g.close()
    hoja('distritos')
def viaducto():
    g=alvolante(12,0); g.po('seg',29); n=0; k=0
    while len(F)<6 and n<300:
        piloto(g); n+=1; p=g.pk('pte'); z=g.pk('vz'); k+=1
        if p==3 and k>7 and z<250 or p==4 and k>1: foto(g,f'v{len(F)}'); k=0
        if not p and n>90: break
    g.fl(3); foto(g,'v9'); g.close(); hoja('viaducto')
def persecucion():
    g=alvolante(1,2); assert sigue(g,120,44,lambda:g.pk('pst')==1); fs=[(150,'lejos'),(70,'cerca'),(20,'encima')]
    for v,n in fs: sigue(g,300,30,lambda:g.pk('persec')<=v); foto(g,n)
    sigue(g,200,38,lambda:g.pk('pst')==2); sigue(g,12,38); foto(g,'junto'); sigue(g,200,38,lambda:g.pk('emp')>0); g.fl(2); foto(g,'embiste')
    sigue(g,900,38,lambda:g.pk('pst')==4 and g.pk('oz',8)[7]>12,hits=0); foto(g,'corta'); g.close()
    g=alvolante(17,2); assert sigue(g,120,44,lambda:g.pk('pst')==1); sigue(g,300,30,lambda:g.pk('pst')==2); g.po('dhp',1); sigue(g,25,38)
    g.po('aim',g.sg(g.L['ox']+7)); g.po('pst',4); g.po('psd',0); g.po(g.L['oz']+7,48); g.po('px',g.pk('pcx')); g.fl(1); g.po('aim',g.sg(g.L['ox']+7)); g.c('btn 1 1'); g.fl(1); g.c('btn 1 0'); g.fl(7); print('pst',g.pk('pst')); foto(g,'estrellada'); g.close()
    g=alvolante(5,2); assert sigue(g,120,40,lambda:g.pk('pst')==1); g.po('persec',9); g.po('pfr',0)
    for _ in range(45): vacia(g,g.pk('pst')<2); g.joy(127,255 if g.pk('spd')>3 else 127); g.fl(1)
    foto(g,'alto'); g.close(); hoja('persecucion')
def controles_():
    for d,q in ((0,2),(1,0),(2,0),(3,1),(4,2),(5,0)):
        g=alvolante(d*4,4); g.po('seg',d*8+1)
        for k in range(400):
            g.po('pst',1); g.po('pfr',0); g.po('persec',60); g.po('pte',0); g.po('seg',d*8+1); g.po('hits',0)
            if g.pk('ctl')==0: g.po('ctm',0 if k<5 else 1)
            if g.pk('ctl')==1: g.po('ctq',q)
            piloto(g,vmax=44)
            if g.pk('ctl')==2 and g.pk('oz',8)[4]<(35 if d%2 else 60): break
        foto(g,f'c{d}'); g.close()
    hoja('controles_y_helicoptero')
def salto():
    for t in (1,2,3):
        g=alvolante(4*t,2); sigue(g,6,36,pst=0,ptm=9); vacia(g,True)
        for _ in range(9): g.po('pst',0); g.po('spd',36); pon(g,4,ok=3,otyp=t,oz=6,ozf=0,pbaj=0,ov=36,avr=0,ox=30,oxt=30); g.fl(1)
        foto(g,f's{t}a'); g.c('btn 1 1'); g.fl(1); g.c('btn 1 0'); g.joy(127,0); g.fl(4); foto(g,f's{t}b'); g.fl(9); foto(g,f's{t}c'); g.close()
    hoja('salto_de_coche',3,2)
def objetivos_():
    for t,a,b,s,par,z in ((1,4,2,0,1,45),(2,3,0,60,5,40),(4,30,3,0,12,255),(5,18,0,60,17,255)):
        g=alvolante(par,0); [g.po(n,v) for n,v in dict(obj_t=t,obj_a=a,obj_b=b,obj_s=s,obj_n=a,obst=0,obnu=255,obj_r=0).items()]
        for k in range(200):
            piloto(g,busca=4 if t==1 else None); i=4 if t==1 else 7
            if k>40 and (t>2 or g.pk('ok',8)[i] and 12<g.pk('oz',8)[i]<z and g.pk('otyp',8)[i]==(b if t==1 else 5) and g.pk('fct')&4): break
        foto(g,f'o{t}'); g.close()
    hoja('objetivos')
def otros():
    g=partida.alvolante(9,two=True)
    sigue(g,20,40,sig=0); pon(g,4,ok=3,otyp=1,oz=45,ozf=0,pbaj=0,ov=40,avr=0,ox=28,oxt=28); g.c('hold 15'); g.fl(6); g.c('hold 20'); g.fl(1); g.c('hold 0'); g.fl(1); foto(g,'dos'); g.close()
    g=alvolante(2,3); vacia(g,True); g.po('spd',0); g.po('pst',1); g.po('persec',20); g.po('ptm',9); g.po('mis',5); g.btn(); g.po2('nx',200); g.fl(g.pk('llegan')+22); foto(g,'llega'); g.close()
    g=alvolante(17,0)
    for _ in range(62): g.po('spd',0); g.po('avt',min(1,g.pk('avt'))); g.fl(1)
    foto(g,'avion'); g.close(); g=alvolante(20,0)
    for _ in range(90):
        g.po('spd',0); g.fl(1)
        if g.pk('fct')&63==36: break
    foto(g,'faro'); g.close(); hoja('dos_jugadores_llegada_avion_faro')
def rodeado_():
    "patrulla al lado, tiro de lado, embestida, coche destrozado con la cuenta atras, salto a la patrulla y tregua"
    g=alvolante(1,3); assert sigue(g,120,44,lambda:g.pk('pst')==1); sigue(g,300,30,lambda:g.pk('pst')==2); g.po('mtmr',0); sigue(g,30,38,ptm=9); foto(g,'r0')
    g.po('gunt',0); g.c('btn 1 1'); sigue(g,1,38,ptm=9); g.c('btn 1 0'); foto(g,'r1'); sigue(g,60,38,lambda:g.pk('emp')>0); sigue(g,2,38); foto(g,'r2')
    g.po('hits',6); sigue(g,60,20,lambda:g.pk('tdet')==3); sigue(g,6,20); foto(g,'r3'); g.po('spd',20); g.c('btn 1 1'); g.fl(1); g.c('btn 1 0'); g.joy(127,0); g.fl(4); foto(g,'r4'); g.fl(16); foto(g,'r5'); g.close(); hoja('rodeado')
if __name__=='__main__':
    for f in (distritos,viaducto,persecucion,rodeado_,controles_,salto,objetivos_,otros):
        if len(sys.argv)<2 or sys.argv[1] in f.__name__: f()
