# Pruebas de la carretera nueva (distritos, persecucion, robo de coches en marcha, objetivos). Las corre tambien tools/pruebas.py.
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from driver import G
import partida,mundo as m
from partida import a_pie
from idioma import P
T=[]
def t(f): T.append(f); return f
def hasta(g,e,n=60): g.c(f'until {g.a(e):x} {n}'); assert g.rd().startswith('hit'),'no pasa por '+str(e)
def aux(g,a,k): g.c(f'peekaux {g.a(a):x} {k}'); return [int(x,16) for x in g.rd().split()]
@t
def horizontes():
    "el 65C02 dibuja los seis horizontes exactamente igual que tools/horizontes.py"
    import horizontes as h
    for d,x in enumerate(h.D):
        g=partida.saliendo(); hasta(g,'hentero',300); a=g.regs()[0]; g.po('dis',d); hasta(g,'genax'); b=g.regs()[0]
        v=aux(g,0x2000+40*22,40*63); m=[c for f in h.compone(x)[22:] for c in f]
        mal=[(22+i//40,i%40,hex(p),hex(q)) for i,(p,q) in enumerate(zip(v,m)) if p!=q]
        assert not mal,(x.n,len(mal),mal[:6]); g.close()
def alvolante(par=0,sig=1,**k): return partida.alvolante(par,sig,**k)      # conduciendo desde la parada par
def pantalla(g): return [g.pk(p+a,40) for p in (0x2000,0x4000) for y in range(192) for a in [((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40]]
BSS='spf pxf avf nif pxl ov ozf pbaj oxt fct csg tick vz vix vto vbo vbp vjp vfin vnj invv hpre_ pst persec psf pcx psd pnh ptm sigt emp empd bz bzf bx bvv tregua visto pfr eck ecn ecc vengo tdet ctu robable rob robx inmune avr ctl ctm ctq hel hcol_ hfx hfd obst h2d h2g avc avr_ avt disf medad tlad dis pte dsig txn campos vfu zfl em tx0 hgp hb hop hq dia anf dhp mtmr crash gunt kturb cst cfl cpe ctv zn sn_ jfz mbj obok obst obj_t obj_a obj_b obj_n mcop mcn mcq mcd'.split()
@t
def nada_sin_inicializar():
    "subir al coche con las variables llenas de basura da exactamente lo mismo que con ceros"
    import random; r=[]
    for k in range(3):
        g=partida.saliendo(); q=random.Random(k); hasta(g,'cocheentra',300)
        for n in BSS: g.po(n,q.randrange(256) if k else 0)
        hasta(g,'physics',200); g.fl(2); hasta(g,'physics'); f=g.regs()[1]
        for _ in range(3): g.joy(127,0); g.fl(20); 
        r.append((pantalla(g),[g.pk(n) for n in ('pst','persec','spd','px','seg','pos','hits')])); g.regs(); g.close()
    assert r[1][1]==r[0][1]==r[2][1],[x[1] for x in r]; assert r[0][0]==r[1][0]==r[2][0],'pantallas distintas'
def filas(g,p): return [g.pk(p+((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40,40) for y in range(160)]
def limpia(g,**k):
    "carretera vacia y parada: lo que quede en la pantalla es fondo"
    for _ in range(8):
        for n in range(8): g.po(g.L['ok']+n,0)
        for a,v in dict(spd=0,sig=0,pst=0,px=0,curve=0,ctgt=0,pos=0,crash=0,nit=50,hits=0,hel=0,robable=0,vfin=0,avt=99,fct=48,**k).items(): g.po(a,v)
        g.joy(127,127); g.fl(1)
def fondo(g,e,que='',otro=False):
    "vacia la escena y la compara con el modelo (cielo) y con una partida recien empezada en ese distrito (carretera). otro = el coche no es el de salida: no se mira donde esta. Cierra g"
    import horizontes as h
    limpia(g,seg=e*8+1); m=h.compone(h.D[e]); q=[filas(g,p) for p in (0x2000,0x4000)]; g.close()
    for p in q:
        mal=[(y,x) for y in range(85) for x in range(40) if p[y][x]!=m[y][x] and not (y<21 and 14<=x<26)]; assert not mal,(que,h.D[e].n,len(mal),mal[:6])
    g=alvolante(e*4,0); limpia(g,seg=e*8+1); r=[filas(g,p) for p in (0x2000,0x4000)]; g.close()
    for p,z in zip(q,r):
        mal=[(y,x,p[y][x],z[y][x]) for y in range(160) for x in range(40) if p[y][x]!=z[y][x] and not (otro and y>=122 and 13<=x<27)]; assert not mal,(que,h.D[e].n,'carretera o espejo',len(mal),mal[:6])
@t
def cambio_de_distrito():
    "se cruzan los seis limites conduciendo: el horizonte queda igual que el modelo en las dos paginas y la carretera, igual que si se empieza alli"
    from piloto import piloto
    for d in range(6):
        e=(d+1)%6; g=alvolante(d*4,0); g.po('seg',d*8+5); est=[]; n=0
        while g.pk('dis')!=e or g.pk('pte'):
            piloto(g); g.po('hits',0); g.po('sig',0); n+=1; assert n<260,(d,'no cambia',g.pk('pte'),g.pk('seg'))
            est+=[p for p in [g.pk('pte')] if p not in est[-1:]]
        assert est[-5:]==[1,2,3,4,0],(d,est)
        fondo(g,e,'cambio')
@t
def repetir_tras_cambiar_de_distrito():
    "si se falla la mision al volante despues de cruzar un viaducto, el arcen con el que se vuelve a empezar es el de ese distrito"
    from piloto import piloto
    for d in (5,2):
        g=alvolante(d*4,0); g.po('seg',d*8+5); n=0
        while g.pk('dis')==d or g.pk('pte'): piloto(g); g.po('hits',0); g.po('sig',0); n+=1; assert n<260,(d,'no cambia')
        g.po('busted',1); hasta(g,'driveinit',900); hasta(g,'physics',300); g.fl(3); assert g.pk('fmode')==1 and g.pk('dis')==d,(d,g.pk('dis'))
        fondo(g,d,'repetir')
@t
def luces_en_el_borde():
    "una patrulla que asoma por la izquierda lleva las luces en su sitio, y al irse no queda ningun bloque blanco en el asfalto"
    def quieta(g,n,**k):
        for _ in range(n): vacia(g); g.po('spd',0); g.po('px',42); g.po('nit',50); g.po('hits',0); g.po('hel',0); [g.po(a,v) for a,v in k.items()]; g.fl(1)
    def mira(g): return [[f[x]&127 for x in range(13)] for p in (0x2000,0x4000) for f in filas(g,p)[122:]]
    g=alvolante(0,3); quieta(g,6,pst=0); pon(g,7,ok=0); quieta(g,4,pst=0); a=mira(g); vistas=0
    for x,b in [(x,b) for b in (0,20,28) for x in range(-66,-30,4)]:       # b: lo que ha bajado al adelantarte, hasta el asfalto de abajo del todo
        for _ in range(4): pon(g,7,ok=3,otyp=3,oz=4,ozf=0,pbaj=b); quieta(g,1,pst=2,pcx=x&255,fct=4); vistas+=mira(g)!=a
        pon(g,7,ok=0); quieta(g,4,pst=0); c=mira(g)
        mal=[(122+i%38,x_,hex(p),hex(q)) for i,(u,v) in enumerate(zip(a,c)) for x_,(p,q) in enumerate(zip(u,v)) if p!=q]; assert not mal,(x,b,len(mal),mal[:6])
    assert vistas>8,vistas; g.close()
@t
def cartel_y_dibujos_tras_el_viaducto():
    "el cartel del viaducto lleva el nombre entero del distrito, y escribirlo no pisa ningun dibujo de la auxiliar (helicoptero, avion, tablas)"
    from piloto import piloto; import pruebas; T={}
    for d in range(6):
        e=(d+1)%6; g=alvolante(d*4,0); g.po('seg',d*8+5); a=pruebas.fijo(g); n=0
        while g.pk('dis')!=e or g.pk('pte'): piloto(g); g.po('hits',0); g.po('sig',0); n+=1; assert n<260,(d,'no cambia')
        pruebas.compara(a,pruebas.fijo(g),d); r=aux(g,'ROT',70); q=[tuple(r[35*(c//5)+c%5+5*f]&127 for f in range(7)) for c in range(10)]
        if not T: T.update({tuple(v&127 for v in g.pk(g.L['fontd']+8*font.ORDER.index(ch),7)):ch for ch in font.ORDER})
        t=''.join(T.get(x,'?') for x in q).strip(); m=''.join(font.ORDER[i] for i in g.pk(g.L['dnom']+10*e,10)).strip(); assert t==m and len(m)>3,(d,t,m); g.close()
@t
def sin_rastro():
    "con cinco barras (helicoptero, controles, patrullas, saltos y tiros) no queda nada mal borrado en ningun distrito"
    from piloto import piloto
    import random; sal=0
    for d in range(6):
        g=alvolante(d*4,5); g.po('seg',d*8+1); q=random.Random(d); al=0
        for k in range(330):
            g.po('sig',5); g.po('hits',0); g.po('busted',0); g.po('pte',0); g.po('seg',d*8+1+(k//40)%4); b=q.random()<.3; g.po('inmune',9*b); g.c(f'btn 1 {int(b)}'); g.po('spd',max(26,g.pk('spd')))
            if q.random()<.1: g.joy(q.choice((0,255)),0); g.fl(3)
            else: piloto(g,turbo=q.random()<.3)
            if k%45==30 and not g.pk('rob'): pon(g,4,ok=3,otyp=k//45%4,oz=5,ozf=0,pbaj=0,ov=g.pk('spd'),avr=0,ox=30,oxt=30); g.po('ctl',0); g.po('crash',0); g.po('emp',0); g.po('spd',40); g.po('inmune',30); g.po('gunt',0); g.c('btn 1 0'); g.fl(1); g.c('btn 1 1'); g.fl(2)
            al+=g.pk('rob')>0; assert g.pk('fmode')==1,(d,k,g.pk('fmode'),g.pk('spd'),g.pk('scn'),g.pk('busted'),g.pk('hits'),g.pk('tdet'),g.pk('robable'))
        g.c('btn 1 0','btn 0 0'); g.fl(20); assert g.pk('tipoc')<4
        for _ in range(3): g.po('hel',0); g.po('rob',0); g.fl(1)
        fondo(g,d,('rastro',al),g.pk('tipoc')!=0); sal+=al
    assert sal>20,sal
def pon(g,i,**k): [g.po(g.L[n]+i,v) for n,v in k.items()]
def vacia(g,sin_patrulla=False):
    "sin trafico ni controles de por medio"
    pon(g,4,ok=0); g.po('ctl',0); g.po('ctm',30)
    if sin_patrulla: pon(g,7,ok=0)
def sigue(g,n,v,cond=lambda:False,**k):
    "n fotogramas a velocidad v por una carretera vacia"
    for j in range(n):
        vacia(g,g.pk('pst')<2); g.po('spd',v); g.po('px',0); g.po('curve',0); g.po('ctgt',0); g.po('seg',1); g.po('pte',0); [g.po(a,b) for a,b in k.items()]; g.fl(1)
        if cond(): return j+1
    return 0
@t
def persecucion():
    "con busqueda sale una patrulla por detras; despacio te alcanza, se pone al lado y embiste; deprisa la pierdes y baja una barra"
    for s in range(1,6):
        g=alvolante(0,0); sigue(g,30,40); assert g.pk('pst')==0,'patrulla sin busqueda'
        g.po('sig',s); assert sigue(g,120,40,lambda:g.pk('pst')==1),'no sale'; p=g.pk('persec'); assert p>150
        n=sigue(g,400,30,lambda:g.pk('pst')==2); assert n,(s,'no alcanza',g.pk('persec')); assert n>=24,(s,'demasiado pronto',n)
        a=g.pk('px'); n=sigue(g,90,40,lambda:g.pk('emp')>0); assert n,(s,'no embiste',g.pk('pst')); d=g.sg('empd'); i=g.sg(g.L['pcx']); assert d*i<0,'empuja hacia ella'
        for _ in range(4): g.fl(1)
        assert g.sg('px')*d>4,(s,'no empuja',g.sg('px'),d); g.close()
        g=alvolante(0,s); assert sigue(g,120,40,lambda:g.pk('pst')==1); n=sigue(g,200,62,lambda:g.pk('sig')==s-1,visto=0); assert n and g.pk('mmsg')==g.L.get('MPERDI',g.pk('mmsg')),(s,'no se la despista',g.pk('persec'),g.pk('pst')); assert n/16<14,n; g.close()
@t
def patrulla_contra_trafico():
    "si pasas rozando un coche con la patrulla pegada, se lo come ella"
    for lado,cae in ((0,1),(30,1),(90,0)):
        g=alvolante(0,2); assert sigue(g,120,40,lambda:g.pk('pst')==1); g.po('persec',30); g.po('pcx',0); c=g.pk('cash',4)
        g.po('bz',1); g.po('bzf',0); g.po('bx',lado//2); g.po('bvv',25); g.po('spd',48); n=0
        for n in range(24):
            vacia(g,True); g.po('px',0); g.po('spd',44); g.fl(1)
            if g.pk('pst')==5: break
        assert (g.pk('pst')==5)==bool(cae),(lado,g.pk('pst'),g.pk('bz')); assert (g.pk('sig')==1)==bool(cae) and (g.pk('cash',4)!=c)==bool(cae); g.close()
@t
def parar_perseguido():
    "parado con la patrulla encima: cuenta atras y detenido; si arrancas, se anula; sin nadie detras no pasa nada"
    g=alvolante(0,2); assert sigue(g,120,40,lambda:g.pk('pst')==1); g.po('persec',20); v=[]
    a=g.regs()[0]
    for _ in range(140):
        vacia(g); g.joy(127,127); g.po('spd',0); g.fl(1); v+=[x for x in [g.pk('tdet')] if x not in v[-1:]]
        if g.pk('fmode')==0 or g.pk('busted'): break
    t=(g.regs()[0]-a)/1015625; assert v[:5]==[5,4,3,2,1] and 3.5<t<8,(v,t); g.close()
    g=alvolante(0,2); assert sigue(g,120,40,lambda:g.pk('pst')==1); g.po('persec',20)
    for _ in range(30): vacia(g); g.po('spd',0); g.fl(1)
    assert 0<g.pk('tdet')<5; sigue(g,3,30); assert g.pk('tdet')==0 and not g.pk('busted'); g.close()
    g=alvolante(0,2); g.po('pst',0); g.po('ptm',200)
    for _ in range(120): vacia(g,True); g.po('ptm',200); g.po('spd',0); g.fl(1); assert g.pk('tdet')==0
    assert g.pk('fmode')==1; g.close()
@t
def bajarse_perseguido():
    "al bajar entran por tu lado los que te seguian, antes cuanto mas cerca venian; si los habias perdido, nadie"
    for s,p,cu in ((2,200,1),(2,20,1),(3,60,2),(5,60,3),(2,None,0)):
        g=alvolante(8,s); g.po('tregua',0); vacia(g,True); g.po('spd',0); g.po('pst',1 if p else 0); g.po('persec',p or 255); g.po('ptm',9); g.btn(); assert g.pk('fmode')==0
        n=g.pk('siguen'); assert n==cu,(s,p,n)
        if not cu: g.fl(150); assert not g.pk('gmode') and not g.pk('siguen'),'aparece alguien'; g.close(); continue
        l=g.pk('llegan'); assert abs(l-(p//2+45))<9,(p,l); b=g.pk('blado'); g.po('gon',0); g.fl(l-3 if l>3 else 1)
        if l>6: assert g.pk('gon')==0,'antes de tiempo'
        g.fl(8); assert g.pk('gon') and g.pk('gmode'),'no llega'; x=g.w('gx'); assert (x>180) if b else (x<90),(b,x); g.close()
@t
def robar_en_marcha():
    "boton 1 junto a un coche: cambio de coche entero y con turbo; una barra menos solo si no te ven; la patrulla robada da tregua"
    for tipo in range(4):
        for visto in (0,1):
            g=alvolante(0,2); sigue(g,6,36,pst=0,ptm=9); vacia(g,True); g.po('hits',4); g.po('nit',3); g.po('spd',36); g.po('disf',0); g.po('pst',visto); g.po('persec',60); g.po('ptm',9)
            pon(g,4,ok=3,otyp=tipo,oz=4,ozf=0,pbaj=0,ov=34,avr=0,ox=30,oxt=30); g.po('gunt',0); g.fl(1); assert g.pk('robable')==5,(tipo,g.pk('robable'))
            for _ in range(8): pon(g,4,oz=4,ozf=0,pbaj=0,ov=34,ox=30); g.po('spd',36); g.po('hits',4); g.po('nit',3); g.fl(1)
            assert g.pk('robable')==5; c=g.pk('cash',4); g.c('btn 1 1'); g.fl(2); g.c('btn 1 0'); assert g.pk('rob') and not g.pk('gunt'),'dispara en vez de saltar'
            g.joy(127,0)
            for _ in range(12): g.fl(1)
            assert g.pk('tipoc')==tipo and g.pk('hits')==0 and g.pk('nit')>40,(tipo,g.pk('tipoc'),g.pk('hits'),g.pk('nit')); assert g.pk('sig')==(2 if visto and tipo!=3 or visto else 1),(tipo,visto,g.pk('sig'))
            assert (g.pk('tregua')>15)==(tipo==3),g.pk('tregua'); assert g.pk('cash',4)==c; assert g.pk('spd')>=34,('el salto frena',g.pk('spd'))
            if tipo==3: assert not sigue(g,200,20,lambda:g.pk('pst')>0),'te persiguen con el coche patrulla'
            g.close()
    v=[]
    for tipo in range(4):       # los cuatro corren, aceleran y aguantan distinto
        g=alvolante(0,0); g.po('tipoc',tipo); r=[]
        for k in range(150):
            vacia(g,True); g.po('px',0); g.po('curve',0); g.po('ctgt',0); g.po('seg',1); g.po('pte',0); g.joy(127,0); g.fl(1)
            if k in (30,149): r.append(g.pk('spd'))
        v.append(tuple(r)); g.close()
    assert len(set(v))==4,v
@t
def controles():
    "los controles se avisan y siempre dejan paso, en los seis distritos y en las tres posiciones; con 4 barras, patrulla cruzada"
    from piloto import piloto
    for d in range(6):
        for q in range(3 if d in (0,1,4) else 2):   # en el centro, solo donde la calle es ancha
            g=alvolante(d*4,4); g.po('seg',d*8+1); v=0; av=0; ch=0
            for k in range(330):
                g.po('pst',0); g.po('ptm',99); g.po('pte',0); g.po('seg',d*8+1); g.po('hel',0); g.po('visto',0)
                if g.pk('ctl')==0: g.po('ctm',0 if k<5 else 1)
                if g.pk('ctl')==1: g.po('ctq',q); av+=1
                piloto(g,vmax=44,lejos=170)   # (la patrulla cruzada se ve desde tan lejos como las vallas)
                if g.pk('ctl')==2: v+=1; ch|=g.pk(g.L['ok']+7)==3 and g.pk(g.L['otyp']+7)==3
                elif v: break
            assert av>=10 and v>10,(d,q,'no sale',av,v); assert g.pk('hits')==0,(d,q,'choca',g.pk('hits')); assert not ch or g.pk(0xD30+74)>=58; g.close()
@t
def helicoptero():
    "con 4 barras el foco va y viene por delante; si te coge, la patrulla se acerca aunque corras; con 3 no hay"
    g=alvolante(0,3); sigue(g,60,40); assert not g.pk('hel'); g.po('sig',4); sigue(g,3,40,ptm=9,pst=0); assert g.pk('hel'); x=[]; vi=0
    for _ in range(140): sigue(g,1,40,pst=0,ptm=9); x.append(g.sg('hfx')); vi+=g.pk('visto')>0
    assert min(x)<-35 and max(x)>35 and 20<vi<135,(min(x),max(x),vi)
    r=[]
    for vis in (0,30): g.po('pst',1); g.po('persec',150); g.po('psf',0); sigue(g,30,46,visto=vis,hfx=60 if not vis else 0); r.append(g.pk('persec'))
    assert r[1]<r[0]-20,r; g.po('sig',2); g.fl(2); assert not g.pk('hel'); g.close()
@t
def coche_marcado():
    "el coche de EMBESTIR y SEGUIR va segun lo que corre el tuyo (con los cuatro se le alcanza), espera de lejos y no se pierde aunque te quedes parado; al destrozarlo se para"
    from piloto import piloto
    for op in (m.O_SEGUIR,m.O_EMBESTIR):
        pc=next(p for k in range(15) for p,o,*_ in partida.pasos(k) if o==op)
        for tipo in range(4):
            g=partida.en(pc=pc,coche=tipo,seg=2); g.po('tipoc',tipo); g.joy(127,0); n=0
            while not g.pk('obst'): vacia(g) if g.pk('oz',8)[4]<60 else None; g.fl(1); n+=1; assert n<60,'no sale'
            for _ in range(130): g.po('spd',0); g.po('hits',0); g.po('mfue',0); g.fl(1); assert g.pk('ok',8)[4]==3 and g.pk('obst')
            z0=g.pk('oz',8)[4]; assert z0>200,(op,tipo,z0); n=0
            while g.pk('oz',8)[4]>(60 if op==m.O_SEGUIR else 12): g.po('px',216); g.po('mfue',0); g.po('hits',0); g.po('nit',0); g.po('curve',0); g.po('ctgt',0); pon(g,7,ok=0); g.po('mt',99); g.joy(127,0); g.fl(1); n+=1; assert n<1200,(op,tipo,'no se le alcanza',g.pk('oz',8)[4],g.pk('spd'))
            g.close()
@t
def veinticuatro_paradas():
    "se puede bajar en las 24 y se entra en la pantalla y junto al coche; al volver a subir se sale de una parada de esa misma calle"
    from jugador import fichas,sitio_propio
    for p in range(24):
        g=alvolante(p,0); assert g.pk('parada')==p,(p,g.pk('parada')); vacia(g,True); g.po('spd',0); g.po('mavt',0); g.btn(); g.fl(2); t=m.compila().parada[g.pk('msit')]&31; n=m.PARADA[t if p>=t and p//4==t//4 else p]; assert g.pk('fmode')==0 and g.pk('scn')==n,(p,g.pk('scn'))
        x=2*(fichas()[n][10] or sitio_propio(n) or 0); assert x==0 or abs(g.w('nx')-x)<=24,(p,m.IDS[n],g.w('nx'),x)
        if x:
            g.po('gon',0); g.po('sig',0); g.sube(); assert m.PARADA[g.pk('seg')//2]==n,(p,'no sale de la misma',g.pk('seg'))
        g.close()
@t
def dos_en_el_coche():
    "con dos jugadores el boton 1 de la palanca salta al otro coche y el teclado dispara con mira y fogonazo"
    g=alvolante(0,0,two=True); assert g.pk('np') and g.pk('fmode')==1
    def al_lado(): g.po('sig',0); g.po('pst',0); g.po('spd',40); pon(g,7,ok=0); pon(g,4,ok=3,otyp=1,oz=5,ozf=0,pbaj=0,ov=40,avr=0,ox=30,oxt=30)
    al_lado(); g.fl(2); al_lado(); assert g.pk('robable')==5; g.po('aim',0); a=g.regs()[0]; g.c('hold 20'); g.fl(1); g.c('hold 0'); assert g.pk('gunt')>0 and not g.pk('rob'),'el teclado no dispara'; g.fl(8)
    al_lado(); g.fl(1); g.c('btn 1 1'); g.fl(2); g.c('btn 1 0'); assert g.pk('rob') and not g.pk('gunt'),'la palanca no salta'; g.fl(12); assert g.pk('tipoc')==1
    x=[]                 # la mira se ve y se mueve
    for k in (0x08,0x15):
        g.c(f'hold {k:x}'); g.fl(12); g.c('hold 0'); pon(g,4,ok=0); g.fl(3); x.append((g.sg('aim'),filas(g,0x2000)[101:110]))
    assert x[0][0]<x[1][0]-30 and x[0][1]!=x[1][1]; g.close()
@t
def ritmo():
    "3 campos por fotograma casi siempre; con una patrulla detras, mas de 13 imagenes por segundo de media, y 5 campos o mas solo de vez en cuando fuera de los viaductos (sin musica en el coche no pasaban de 20 de 250; con ella, de 32)"
    from piloto import piloto
    for par in range(0,24,4):
        g=alvolante(par,2); c=[]; v=[]
        for _ in range(30): piloto(g)
        for _ in range(250): a=g.regs()[0]; g.po('sig',2); g.po('hits',0); g.po('busted',0); piloto(g); (v if g.pk('pte')>2 else c).append(round((g.regs()[0]-a)/20280))
        assert min(c)>=2 and sum(c+v)/250<3.9 and sum(x>4 for x in c)<32 and max(c)<8,(par,min(c),max(c),sum(c+v)/250,sum(x>4 for x in c),sum(x>4 for x in v)); g.close()
@t
def acelera_sin_turbo():
    "mientras se llena el deposito del turbo el coche sigue acelerando hasta su punta"
    g=alvolante(0,0); g.po('nit',2); g.po('spd',20); g.joy(127,0)
    for _ in range(70): vacia(g,True); g.po('px',0); g.po('curve',0); g.po('ctgt',0); g.po('seg',1); g.po('pte',0); g.fl(1)
    assert g.pk('spd')==48 and 10<g.pk('nit')<45,(g.pk('spd'),g.pk('nit')); g.close()
# --- segunda vuelta: lo que encontro la revision ---
import re,font
MSJ=[P(t) for _,t in re.findall(r"\('(\w*)','((?:[^'])*)'\)",re.search(r"^AMBOS=.*?^MS=",open('tools/assets.py').read(),re.S|re.M)[0])]; assert len(MSJ)>40
linea=lambda g,p: partida.linea(g,p).rstrip()      # lo que se lee en la linea de mensajes de la pagina p
def pedido(g): return ''.join(font.ORDER[c] for c in g.pk('mbuf',38)).rstrip()      # lo que se ha mandado escribir (mbuf)
def entero(t):
    "un mensaje, o un mensaje con su numero al final"
    return any(t==q or t[:36].rstrip()==q and re.fullmatch(r' ?\d?\d',t[36:]) for q in MSJ)
@t
def mensajes_sin_mezclar():
    "en ningun fotograma de ninguna de las dos paginas se lee mezcla de dos mensajes, conduzca quien conduzca"
    import conductores as c,random; vistos=set()
    for sem,(p,two) in enumerate((('medio',0),('torpe',0),('prudente',0),('ladron',0),('medio',1),('torpe',1))):
        q=random.Random(sem); g=c.alvolante(q.randrange(24),q.randrange(1,6),q.randrange(1,255),two=bool(two)); d=c.C(g,p,q); d.hw=60; hay=['']
        for k in range(330):
            v=d.paso(); g.po('busted',0); vistos.add(v('curm'))
            if v('fmode')==0: break
            if v('sig')<2: g.po('sig',4)
            hay=[pedido(g),*hay[:3]]; assert g.pk('curm')>=0xF0 or entero(hay[0]),(p,k,hay[0],g.pk('curm'))
            for t in {linea(g,0x2000),linea(g,0x4000)}: assert t in hay,(p,k,t,hay)
        g.close()
    assert len(vistos)>9,vistos
@t
def controles_con_trafico():
    "con el trafico y la policia de verdad, quien va atento pasa todos los controles: el otro coche nunca ocupa el hueco, no hay patrulla al lado, y una valla rota no se vuelve a chocar"
    import conductores as c,random; n=ch=0
    for sem in range(8):
        q=random.Random(sem); g=c.alvolante(q.randrange(24),3+sem%3,q.randrange(1,255)); d=c.C(g,'fondo',q); a=None
        for k in range(1100):
            if k%4==0: d.hw=g.pk(0xD30+74)
            v=d.paso(); g.po('sig',3+sem%3); g.po('busted',0); g.po('inmune',0) if v('hits') else 0; g.po('hits',0); e=(v('ctl'),v('hits'),v('ok',4) and v('otyp',4)==4 and v('oz',4)<14)
            if a:
                n+=a[0]<2 and e[0]==2; ch+=e[0]==3 and a[0]==2
                if e[0]==2: assert v('pst') not in (2,3,4),'patrulla al lado en un control'; assert v('ok',7)!=3 or v('otyp',7)==3,'coche en el hueco'
            a=e
        g.close()
    assert n>15 and ch<=1,(n,ch)
    g=alvolante(8,3); g.po('pst',0); g.po('ptm',99); g.po('pte',0); [pon(g,i,ok=0) for i in (4,7)]; g.po('ctl',1); g.po('ctq',2); g.po('ctm',0)   # avisado en el centro y puesto en una calle estrecha
    assert g.pk('pxl')<46; g.fl(1); assert g.pk('ctl')==2 and g.pk('ctq')==0 and g.pk('ox',8)[4]==32,'en la calle estrecha la valla del centro no deja paso'
    for _ in range(14): g.po('spd',30); g.po('pst',1); g.po('persec',20); g.po('mtmr',0); g.po('hits',0); g.fl(1)
    assert linea(g,0x2000)==[m for m in MSJ if m.startswith(P('¡CONTROL! PASA POR LA IZ'))][0],('con la valla delante manda por donde se pasa',linea(g,0x2000)); g.close()
    g=alvolante(0,3); g.po('spd',44); pon(g,7,ok=0); g.po('ctl',2); g.po('pst',0); g.po('ptm',99); pon(g,4,ok=3,otyp=4,oz=20,ozf=0,ov=0,avr=1,pbaj=0,ox=0,oxt=0)
    for _ in range(70): g.po('pst',0); g.po('ptm',99); g.po('sig',3); g.po('px',0); g.po('ctm',30); g.po('curve',0); g.po('ctgt',0); g.joy(127,0); pon(g,7,ok=0); g.fl(1); (g.pk('ok',8)[4]==3 and g.pk('otyp',8)[4]!=4) and pon(g,4,ok=0)
    assert g.pk('hits')==2,('la valla cuenta doble una sola vez',g.pk('hits')); g.close()
def junta(g,**k):
    "la patrulla a tu lado, esperando"
    vacia(g); pon(g,7,ok=3,otyp=3,oz=1,ozf=0,pbaj=0,ov=g.pk('spd'),avr=0); g.po('px',0); g.po('pcx',35); g.po('psd',0); g.po('pst',2); g.po('ptm',90); g.po('curve',0); g.po('ctgt',0); g.po('gunt',0); [g.po(a,v) for a,v in k.items()]
@t
def patrulla_al_lado_se_dispara():
    "con la patrulla al lado el boton 1 (con uno y con dos jugadores) le dispara y no salta a ella; aguanta mas cuantas mas barras; y el mensaje lo dice"
    for two in (0,1):
        for s,tiros in ((1,2),(3,4),(5,5)):
            g=alvolante(0,s,two=bool(two)); g.po('spd',40); junta(g); g.po('dhp',0); g.po('pst',0); g.po('ptm',1)
            for _ in range(20):
                vacia(g,True); g.po('spd',40); g.fl(1)
                if g.pk('pst')==1: break
            assert g.pk('dhp')==tiros,(s,g.pk('dhp')); g.po('mtmr',0); g.po('spd',40); junta(g); c=g.pk('cash',4)
            for n in range(1,tiros+1):
                g.po('spd',40); junta(g); assert not g.pk('robable'); g.c('btn 1 1'); g.fl(1); g.c('btn 1 0'); g.fl(1); assert not g.pk('rob') and g.pk('fmode')==1,'salta'; assert g.pk('pst')==(5 if n==tiros else 2),(two,s,n,g.pk('pst'),g.pk('dhp'))
                if n<tiros:
                    for _ in range(22): g.po('spd',40); junta(g,ptm=90); g.fl(1)
                    assert linea(g,0x2000)==[m for m in MSJ if m.startswith(P('¡PATRULLA ENC'))][0],linea(g,0x2000)
            assert g.pk('sig')==s-1 and g.pk('cash',4)!=c; g.close()
@t
def pasajero():
    "a dos, el del teclado abre un control a tiros y le da a la pancarta de premio (turbo lleno, un golpe menos); con un jugador, el tiro las atraviesa"
    for two in (True,False):
        for ty in (4,5):
            g=alvolante(4,0,two=two); vacia(g); g.joy(127,0); g.fl(20); g.po('obj_t',0); g.po('sig',3 if ty==4 else 0); g.po('ctl',2 if ty==4 else 0); g.po('hits',2); g.po('nit',5); g.po('gunt',0)
            i=4 if ty==4 else 7; pon(g,11-i,ok=0); pon(g,i,ok=3,otyp=ty,oz=90,ozf=0,pbaj=0,ov=0,avr=1,ox=g.pk('aim') if two else 0,oxt=g.pk('aim') if two else 0); g.po('px',0)
            if two: g.tap(0x20)
            else: g.btn(1,1)
            dado=g.pk('ctl')!=2 and not (g.pk('ok',8)[4]==3 and g.pk('otyp',8)[4]==4 and g.pk('ov',8)[4]==0) if ty==4 else g.pk('nit')>=45 and g.pk('hits')==1
            assert dado==two,(two,ty,g.pk('ctl'),g.pk('nit'),g.pk('hits')); g.fl(30); g.regs(); g.close()
@t
def avisos_en_cola():
    "empujar a la patrulla, dispararle o pasar una pancarta con otros avisos sonando no toca las ranuras de los demas (era un cuelgue: beep perdia X)"
    for que in ('empujon','tiro','pancarta'):
        for n in range(8):               # avisos ya en la cola (caben 7)
            g=alvolante(0,3); g.fl(3); g.po('spd',40); junta(g,dhp=5,inmune=0)
            if que=='empujon': g.po('pcx',12)
            if que=='tiro': g.c('btn 1 1')
            if que=='pancarta': g.po('pst',0); g.po('ptm',99); pon(g,7,ok=3,otyp=5,oz=8,ozf=0,ov=0,avr=1,pbaj=0,ox=0,oxt=0)
            [g.po(g.L['efb']+3*i+k,v) for i in range(n) for k,v in enumerate((0x84,200,0))]; g.po('efw',3*min(n,7)); g.po('efn',9*(n>0))
            t=g.pk('otyp',7); o=g.pk('ox',7); z=g.pk('oz',7); g.fl(1); g.c('btn 1 0'); q=[i for i in range(7) if i!=4 and g.pk('oz',7)[i]<=z[i] and (g.pk('otyp',7)[i],g.pk('ox',7)[i])!=(t[i],o[i])]; assert not q,(que,n,'ranuras tocadas',q)
            if que=='pancarta': assert g.pk('ok',8)[7]!=3 or g.pk('oz',8)[7]>100,(n,'la pancarta sigue ahi')
            else: p=g.sg('pcx'); assert p>(35 if que=='tiro' else 12) and g.sg(g.L['ox']+7)==min(63,2*p*130>>8),(que,n,p,g.sg(g.L['ox']+7))
            g.close()
@t
def tiro_hacia_atras():
    "un jugador: con la patrulla pegada detras el tiro es para ella aunque haya un civil delante; si viene lejos, no le llega"
    for per,da in ((40,1),(120,0)):
        g=alvolante(0,2); assert sigue(g,120,40,lambda:g.pk('pst')==1); g.po('pfr',0); g.po('persec',per); g.po('dhp',4); pon(g,4,ok=3,otyp=0,oz=60,ozf=0,pbaj=0,ov=40,avr=0,ox=0,oxt=0); pon(g,7,ok=0); g.po('px',0); g.po('spd',40); g.po('gunt',0); g.po('robable',0); s=g.pk('sig'); g.c('btn 1 1'); g.fl(1); g.c('btn 1 0'); g.fl(1)
        assert (g.pk('dhp')==3 and g.pk('sig')==s) if da else (g.pk('dhp')==4 and g.pk('sig')==max(s,min(2,s+1))),(per,g.pk('dhp'),g.pk('sig')); g.close()
@t
def rodeado():
    "destrozado y con la patrulla al lado: cuenta atras y detenido; saltar a su coche, bajarse o cambiar de coche la cortan; en pleno salto no corre"
    def ini():
        g=alvolante(0,3); g.po('hits',6); g.po('spd',20); junta(g); g.fl(1); return g
    def sigue_(g,n,f=lambda:0):
        for k in range(n):
            if g.pk('pst') in (2,3): vacia(g); g.po('px',0); g.po('curve',0); g.po('ctgt',0)
            g.joy(127,0); g.fl(1)
            if f(): return k+1
    g=ini(); a=g.regs()[0]; v=[]; assert sigue_(g,140,lambda:(v.append(g.pk('tdet')),g.pk('fmode')==0 or g.pk('busted'))[1]),'no te detienen'; t=(g.regs()[0]-a)/1015625; assert 3.5<t<8 and max(v)==5 and all(x in v for x in (4,3,2,1)),(t,v); g.close()
    g=ini(); sigue_(g,30); assert 0<g.pk('tdet')<5 and g.pk('robable')==8,(g.pk('tdet'),g.pk('robable')); assert linea(g,0x2000).startswith([m for m in MSJ if m.startswith(P('¡TE DETIENEN'))][0]),linea(g,0x2000)
    g.po('tdet',1); g.po('csg',0); g.c('btn 1 1'); g.fl(1); g.c('btn 1 0'); assert g.pk('rob'); sigue_(g,14); assert g.pk('fmode')==1 and not g.pk('busted') and g.pk('tipoc')==3 and g.pk('hits')==0 and g.pk('tregua')>15 and g.pk('sig')==3 and not g.pk('tdet'),[g.pk(n) for n in ('fmode','busted','tipoc','hits','tregua','sig','tdet')]
    g.po('hits',8); g.po('tregua',0); g.po('spd',20); junta(g); g.fl(3); g.c('btn 1 1'); g.fl(1); g.c('btn 1 0'); sigue_(g,14); assert g.pk('hits')<2 and not g.pk('tregua'),'de patrulla a patrulla no hay tregua'; g.close()
    g=ini(); sigue_(g,20); 
    for _ in range(6): g.joy(127,255); g.fl(1)
    g.joy(127,127); assert g.pk('spd')<14; g.btn(); assert g.pk('fmode')==0 and g.pk('siguen')==2 and not g.pk('busted'); g.close()
@t
def una_barra_por_patrulla():
    "cambiando de coche sin que te vean baja una barra, pero no otra hasta que salga otra patrulla; ni antes de que haya salido la primera"
    g=alvolante(0,4); r=[]
    for d in (None,0,None):
        if d is not None: g.po('disf',d)
        g.po('sig',4); g.po('hits',0); g.po('pst',0); g.po('ptm',99); vacia(g,True); g.po('spd',36); g.po('inmune',0)
        for _ in range(9): pon(g,4,ok=3,otyp=1,oz=4,ozf=0,pbaj=0,ov=34,avr=0,ox=30,oxt=30); g.po('spd',36); g.po('px',0); g.fl(1)
        assert g.pk('robable')==5; g.c('btn 1 1'); g.fl(1); g.c('btn 1 0'); g.fl(12); r.append(4-g.pk('sig'))
    assert r==[0,1,0],r; g.close()
@t
def pausa_con_la_tecla_mantenida():
    "ESC para y ESC sigue aunque se tarde en soltar la tecla (antes, al seguir, volvia a parar)"
    for pie in (0,1):
        g=a_pie(0) if pie else alvolante(0,0)
        for n in (3,6,12,30):
            g.fl(2); g.c('hold 1b',f'run {n}','hold 0','run 20'); a=g.regs()[1]; g.c('run 20'); assert g.regs()[1]==a,('no para',pie,n); g.c('hold 1b',f'run {n}','hold 0','run 30'); a=g.regs()[1]; g.c('run 30'); assert g.regs()[1]>a,('no sigue',pie,n)
        g.close()
@t
def dificultad():
    "con una barra se escapa cualquiera; con 4 o 5, quien va a fondo sin turbo ni tiros acaba destrozado y detenido muchas veces, y quien usa lo que tiene suele librarse (tools/conductores.py)"
    import conductores as c
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex: r={(p,s):list(ex.map(lambda i:c.persigue(p,s,40+i,100),range(n))) for p,s,n in (('torpe',1,8),('medio_nt',5,48),('medio',4,8))}     # (en medio_nt detienen a la mitad: con 16 partidas bajaba de 4 por puro azar)
    f=lambda k,z:sum(x['fin']==z for x in r[k])
    assert f(('torpe',1),'libre')>=7,[x['fin'] for x in r['torpe',1]]; assert f(('medio_nt',5),'detenido')>=12 and f(('medio_nt',5),'libre')<=18,[x['fin'] for x in r['medio_nt',5]]
    assert f(('medio',4),'libre')>=4 and sum(x['golpes'] for x in r['medio',4])>=16,[(x['fin'],x['golpes']) for x in r['medio',4]]
if __name__=='__main__':
    import pruebas; pruebas.T[:]=T; pruebas.main()
