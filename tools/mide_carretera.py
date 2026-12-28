# Imagenes por segundo de la carretera en situaciones fijas, y como se reparten. Uso: mide_carretera.py [imagen.po etiquetas.lbl] [situacion...]
# Sirve para comparar dos compilaciones (con musica y sin ella): las situaciones se fuerzan igual en las dos.
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
import driver
A=sys.argv[1:]
if A and A[0].endswith('.po'): f=driver.G.__init__; f.__defaults__=(f.__defaults__[0],A[0],f.__defaults__[2],A[1],*f.__defaults__[4:]); A=A[2:]
from pruebas_carretera import alvolante,vacia,pon,junta
from piloto import piloto
def fijo(g,seg,**k):
    for a,v in dict(px=0,curve=0,ctgt=0,seg=seg,pte=0,hits=0,busted=0,spd=44,**k).items(): g.po(a,v)
def centro(g,k): vacia(g,True); fijo(g,1,sig=0)
def habana(g,k): vacia(g,True); fijo(g,25,sig=0)
def curva(g,k): vacia(g,True); fijo(g,9,sig=0); g.po('curve',14); g.po('ctgt',14)
def parado(g,k): vacia(g,True); fijo(g,1,sig=0); g.po('spd',0)
def patrulla(g,k): g.po('spd',44); junta(g); fijo(g,1,sig=2)
def detras(g,k): vacia(g,True); fijo(g,1,sig=2,pst=1,persec=60,ptm=9)
def helicoptero(g,k): vacia(g,True); fijo(g,1,sig=4,pst=0,ptm=9)
def trafico(g,k):
    fijo(g,1,sig=0); g.po('ctl',0); g.po('ctm',30); pon(g,4,ok=3,otyp=0,oz=5,ozf=0,pbaj=0,ov=44,avr=0,ox=30,oxt=30); pon(g,7,ok=0)
def valla(g,k):       # un control que llega, pasando por el hueco: la valla y la patrulla que tapa el otro lado, con tres barras
    vacia(g,True); fijo(g,1,sig=3,pst=0,ptm=9); g.po('px',216); g.po('ctl',2); z=100-k%30*3
    pon(g,4,ok=3,otyp=4,oz=z,ozf=0,ov=0,avr=1,pbaj=0,ox=0,oxt=0); pon(g,7,ok=3,otyp=3,oz=z,ozf=0,ov=0,avr=1,pbaj=0,ox=48,oxt=48)
def conduce(g,k): piloto(g); g.po('hits',0); g.po('busted',0); g.po('sig',2)
def conduce5(g,k): piloto(g); g.po('hits',0); g.po('busted',0); g.po('sig',5)
def puente(g,k):      # el viaducto a media distancia, quieto
    n=0
    while g.pk("pte")!=3: piloto(g); g.po("hits",0); g.po("sig",0); n+=1; assert n<400
    vacia(g,True); g.po('sig',0); g.po('spd',44); g.po('px',0); g.po('vz',60+k%40); [pon(g,i,ok=0) for i in (4,7)]
def viaducto(g,k): piloto(g); g.po('hits',0); g.po('busted',0); g.po('sig',0)
S=dict(centro=centro,habana=habana,curva=curva,parado=parado,trafico=trafico,patrulla=patrulla,detras=detras,helicoptero=helicoptero,valla=valla,conduce=conduce,conduce5=conduce5,puente=puente,viaducto=viaducto)
def mide(n):
    r=[]
    for par in (range(1,24,2) if n[:3] in ('con','via') else (2,) if n=='puente' else (0,)):
        g=alvolante(par,0); g.joy(127,0)
        for k in range(30): S[n](g,k); g.fl(1)
        a=g.regs()[0]
        for k in range(160 if par>2 or n[:3] in ('con','via') else 400):
            S[n](g,k)
            if n[:3]!='con' and n[:3]!='via': g.fl(1)
            b=g.regs()[0]
            if n!='viaducto' or g.pk('pte')>2: r.append((b-a)/20280)
            a=b
        g.close()
    q=[round(x) for x in r]; return f'{n:12s} {50.08*len(r)/sum(r):5.2f} imagenes/s   campos por imagen: '+' '.join(f'{i}:{100*q.count(i)/len(q):.0f}%' for i in sorted(set(q)))
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex:
        for x in ex.map(mide,A or S): print(x,flush=True)
