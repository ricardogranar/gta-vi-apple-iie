# EMPEZAR UNA PARTIDA DONDE HAGA FALTA, para las pruebas: antes de pulsar el boton en la portada se escribe la misma foto que deja el juego al
# volver a ella (fval, fotoa y fotoz de src/mision.s). A partir de ahi no se toca nada: es el camino de "seguir la partida".
#   g=en(k, scn=.., pc=.., two=..)       desde el titulo de la mision k (0...), o desde el paso pc
#   g=a_pie(scn, two=..)                 en esa pantalla, sin nadie, con un objetivo que no se cumple alli
import os,sys,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mundo as m
from driver import G
B=None
def guion():
    global B
    if B is None: B=m.compila()
    return B
def mision_de(pc): b=guion(); return min(b.nm,max(k for k,i in enumerate(b.ini) if i<=pc))
def pasos(k):
    "pasos de la mision k: (direccion, orden, argumentos, punto de control)"
    b=guion(); pc=b.ini[k]; fin=b.ini[k+1] if k+1<len(b.ini) else len(b.guion); r=[]
    while pc<fin: op,a,t,x,pt,s=m.lee(b,pc); r.append((pc,op,a,pt)); pc=s
    return r
def foto(g,pc,k=None,scn=0,hora=2,cash=500,marcas=0,ronda=0,sig=0,arma=0,bal=0,pis=12,arma2=0,bal2=0,pis2=12,coche=None,seg=0,regla=0,gl=m.NADA,gt=0,gv=1,ga=0,gb=1):
    k=mision_de(pc) if k is None else k
    e=[pc&255,pc>>8,regla,hora,marcas,gl,gt,gv,k,ronda,ga,gb,coche or 0,*(int(c) for c in f'{cash:04d}')]; z=[sig,arma,bal,pis,arma2,bal2,pis2,int(coche is not None),scn,seg]
    assert len(e)==g.L['fval']-g.L['estado'] and len(z)==g.L['mop']-g.L['fotoz'],'ha cambiado el estado que se guarda (src/mision.s)'
    for i,v in enumerate(e): g.po(g.L['fotoa']+i,v)
    for i,v in enumerate(z): g.po(g.L['fotoz']+i,v)
    [g.po(g.L['emis']+i,i) for i in range(3)]; g.po('fval',0xA5)      # (las emisoras, como al empezar: musini las respeta si hay partida)
def arranca(g,two=False,jason=False,tecla=False):
    if two: g.c('key 32','run 30')
    if jason: g.c('key 15','run 30')
    g.c(*(('hold 20','run 6','hold 0') if tecla else ('btn 1 1','run 6','btn 1 0')),'run 60'); g.fl(3); return g
def en(k=None,pc=None,two=False,jason=False,clase=G,modo='block',**e):
    g=clase(modo); g.c('run 400' if modo=='block' else 'run 900'); foto(g,guion().ini[k] if pc is None else pc,k=k,**e); return arranca(g,two,jason)
def libre(scn):     # un paso IR que no se cumple en esa pantalla
    b=guion(); return next(pc for k in range(b.nm) for pc,op,a,pt in pasos(k) if op==m.O_IR and a[0]!=scn and pt and k in (0,4))
def a_pie(scn=1,two=False,jason=False,foto_={},**v):
    "a pie en la pantalla scn, sin nadie y sin que pueda venir nadie, con el jugador 1 en x=60"
    g=en(pc=libre(scn),scn=scn,two=two,jason=jason,**foto_); vacia(g); g.po2('nx',60); g.po2('nx2',90)
    for n,x in v.items(): (g.po2 if n in ('nx','nx2') else g.po)(n,x)
    g.fl(1); return g
def saliendo(par=0,**e):
    "acaba de pulsar en la portada para seguir una partida que se dejo al volante; hay que esperar a la etiqueta que haga falta"
    g=G(); g.c('run 400'); foto(g,libre(m.PARADA[par]),scn=m.PARADA[par],**dict(dict(coche=0,seg=2*par),**e)); g.c('btn 1 1','run 6','btn 1 0'); return g
def alvolante(par=0,sig=0,two=False,tipo=0,**v):
    "al volante, saliendo de la parada par (0-23), con el coche tipo y un paso IR que no molesta"
    g=G(); g.c('run 400'); two and g.c('key 32','run 30'); foto(g,libre(m.PARADA[par]),scn=m.PARADA[par],coche=tipo,seg=2*par,sig=sig); g.c('btn 1 1','run 6','btn 1 0',f"until {g.L['main']:x} 300"); r=g.rd(); assert r.startswith('hit'),r
    g.fl(3); assert g.pk('fmode')==1
    for n,x in v.items(): g.po(n,x)
    return g
SITIOS=dict(calle='CEN1',club='CLUB',puerto='PUE1',playa='PLA1')
def guardia(g,x,modo=1,mira=1,descanso=0,**v):    # pone un guardia entero en x
    for n,k in dict(dict(gy=148,gdir=mira,gmode=modo,gst=0,ghp=2,gcad=descanso,gcl=0,gli=0,gld=140,grf=0,gve=0,gtr=0,gon=1),**v).items(): g.po(n,k)
    g.po2('gx',x)
def situacion(q):
    "una de las de medir la musica, que va en bucle: calle|club|puerto|playa[_2][_guardia][_corre...], coche[_eN][_...] (N, la emisora)"
    p=q.split('_'); two='2' in p
    if p[0]!='coche':
        g=a_pie(m.IDS.index(SITIOS[p[0]]),two=two); g.po('nx',80); g.po('nx2',120); 'guardia' in p and guardia(g,200,descanso=99); g.fl(2); g.tap(ord('R')); return g
    e=[int(x[1]) for x in p if len(x)==2 and x[0]=='e']
    g=alvolante(4 if 'viaducto' in p else 0,two=two)
    g.tap(ord('R'))
    while e and g.pk('mtrk')!=e[0]: g.tap(ord('R'))
    return g
def vacia(g): g.po('gon',0); g.po(g.L['g2blk']+g.L['gon']-g.L['gblk'],0); g.po('grsp',255)
def linea(g,pag=0x2000,y0=163,col=1,n=38):     # lo que se lee en la linea de texto (filas 163-170), de una de las dos paginas
    import font
    L={tuple(g.pk(g.L['fontd']+8*i,8)):c for i,c in enumerate(font.ORDER)} if not hasattr(g,'letras') else g.letras; g.letras=L
    f=[g.pk(pag+((y0+i)&7)*1024+((y0+i>>3)&7)*128+(y0+i>>6)*40,40) for i in range(8)]; return ''.join(L.get(tuple(f[i][col+c] for i in range(8)),'~') for c in range(n))
