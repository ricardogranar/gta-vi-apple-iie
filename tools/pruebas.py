# Bateria de regresion: cada fallo encontrado alguna vez tiene aqui su prueba. Uso: pruebas.py [filtro... | desde-hasta]
import sys,os,re,subprocess; sys.path.insert(0,os.path.dirname(__file__))
from driver import G,turnos,disco,mutables,cabezas
from partida import en,guardia,alvolante,a_pie as _a_pie,vacia,arranca,libre,foto,linea
from jugador import fichas
from almacen import bloques,mini
from idioma import P
T=[]
def t(f): T.append(f); return f
RIGHT,LEFT,SPC,ESC=0x15,0x08,0x20,0x1B
def coche(g,scn=None):  # de la calle al volante
    n=g.pk('scn') if scn is None else scn; g.po('gon',0); g.po('sig',0); g.po('mgua',0); g.po2('nx',2*(g.pk('escd',48)[10] or fichas()[n][10])); g.po('ny',148); g.po('ngr',1); g.fl(2); g.c('btn 1 1','run 10','btn 1 0'); hasta(g,'main'); g.c('run 38')
def hasta(g,n,f=300):
    g.c(f'until {g.L[n]:x} {f}'); r=''
    while r not in ('hit','timeout'): r=g.rd().strip()      # (las ordenes de disco del emulador fiel tambien contestan)
    assert r=='hit',n
MRADIO=int(re.search(r'^MRADIO=(\d+)',open('build/foot_assets.inc').read(),re.M)[1])
MCAIDO=int(re.search(r'^MCAIDO=(\d+)',open('build/foot_assets.inc').read(),re.M)[1])
def callar(g,b=1): g.fl(3)   # (antes habia que cortar la sintonia; la musica ya no para nada)
ZONA=(0,7,13,18)     # calles donde te dejan las paradas de zona()
def zona(g,z): g.po('seg',(2,8,22,24)[z]); g.po('spd',0); g.po('mavt',0); g.fl(1)      # paradas de CEN1, PLA1, PUE1 y HAB1
def patrulla(g,**k):   # la patrulla a tu lado (ranura 7)
    for n,v in dict(ok=3,otyp=3,oz=5,ozf=0,pbaj=0,ov=g.pk('spd'),avr=0,**k).items(): g.po(g.L[n]+7,v)
    g.po('pst',2); g.po('ptm',60); g.po('pcx',g.pk('px')+35); g.po('psd',0)
def civil(g,z=60,lado=0): i=4; g.po(g.L['ok']+7,0); g.po('robable',0); [g.po(g.L[n]+i,v) for n,v in dict(ok=3,otyp=0,oz=z,pbaj=0,avr=0,ox=lado,oxt=lado).items()]
def codigo(g):  # bytes de codigo cambiados en el nucleo y en el turno que hay puesto
    T=turnos(); c=[]
    for n in ('nucleo',{1:'pie',2:'coche'}[g.pk('turno')]):
        a,m=T[n]; r=[]
        for k in range(0,len(m),4096): r+=g.pk(a+k,min(4096,len(m)-k))
        c+=[n+' '+hex(a+i) for i in range(len(m)) if r[i]!=m[i] and not (n=='pie' and a+i in mutables(g.L))]
    if g.pk('turno')==2: m=open('build/cochelc.bin','rb').read(); a=g.L['__ESPEJOS__']; r=[]; [r.extend(g.pk(a+k,min(4096,len(m)-k))) for k in range(0,len(m),4096)]; c+=['cochelc '+hex(a+i) for i in range(len(m)) if r[i]!=m[i]]
    return c
def a_pie(k=1,two=False,**v): return _a_pie(k,two=two,**v)   # a pie en la pantalla k, sin nadie, con el jugador 1 en x=60
def otra(g,k): vacia(g); g.po('msit',next(q for q in (31,6,12) if q not in (k,g.pk('scn')))); g.po('chg',k); g.fl(3); vacia(g)
def sube(two=False,**v): g=_a_pie(0,two=two,**v); coche(g); return g
def texto(g,fila,col,n):  # lee letras de la pantalla
    import font; T={}
    for ch in font.ORDER: T[tuple(g.pk(g.L['fontd']+8*font.ORDER.index(ch),7))]=ch
    a=0x2000+((fila*8>>3)&7)*128+(fila*8>>6)*40; return ''.join(T.get(tuple(g.pk(a+col+c+k*1024)&127 for k in range(7)),'?') for c in range(n))
@t
def techo():
    "saltar desde lo mas alto de cada pantalla no escribe fuera de ella"
    for n,F in fichas().items():
        alto=[(F[i],F[i+1],F[i+2]) for i in range(16,34,3) if F[i]]
        if not alto: continue
        y,a,b=min(alto); g=a_pie(n); g.po('ny',y); g.po('ngr',1); g.po2('nx',max(12,min(266,a+b)))
        for h in (0,2): g.po('hero',h); g.joy(127,0); g.fl(30); g.joy(); g.fl(4)
        g.regs(); assert not codigo(g),(n,codigo(g)[:4]); g.close()
@t
def bajar_buscado():
    "bajarse del coche con la policia detras no es una detencion inmediata: llega por donde venias, y al cabo de un rato"
    for s in (2,4):
        for j in (127,255):
            g=sube(); callar(g); zona(g,0); g.po('sig',s); g.po('pst',1); g.po('persec',90); g.btn(); assert g.pk('fmode')==0,'no bajo'
            assert g.pk('siguen')==1+(s>3) and not g.pk('gon'),(g.pk('siguen'),g.pk('gon')); g.joy(j); g.fl(20); g.joy(); assert g.pk('mrep')==0 and g.pk('hp')>=4,(s,j,g.pk('hp')); g.po2('nx',120); g.fl(77); assert g.pk('gon') and g.pk('gmode'),'no llega'; g.close()
@t
def pistola():
    "dos balas tumban al guardia: retrocede, cae, queda en el suelo, suelta algo y desaparece; sube la busqueda"
    g=a_pie(sig=0); guardia(g,170,descanso=99); g.c('btn 0 1'); x=[]
    for i in range(9): g.fl(1); g.c('btn 0 0'); x.append(g.w('gx'))
    assert g.pk('ghp')==1 and g.pk('gmode')==3 and x[-1]-min(x)>=10,('no retrocede',x)
    s0=g.pk('sig'); g.fl(3); g.btn(0,2); g.fl(4); assert g.pk('gmode')==4 and g.pk('sig')==s0+1 and g.pk('pis')==10; g.fl(8); assert g.pk(g.L['cest']+3)>128,'no suelta nada'
    g.fl(20); assert g.pk('gon'); g.fl(20); assert g.pk('gon')==0,'el cuerpo no desaparece'; g.regs(); assert texto(g,22,24,3)==' 10',texto(g,22,24,3); g.close()
@t
def sin_balas():
    "sin balas se pega de cerca; el contador no pasa de cero y el marcador lo dice"
    g=a_pie(pis=1,gon=0); g.btn(0,2); g.fl(8); assert g.pk('pis')==0; guardia(g,86,descanso=99); g.btn(0,2); g.fl(1); assert g.pk('ghp')==1 and g.pk('pis')==0; assert texto(g,22,14,5)==P('PUÑOS'),texto(g,22,14,5)
    guardia(g,130,descanso=99); g.fl(9); g.btn(0,2); g.fl(3); assert g.pk('ghp')==2,'pega de lejos'; g.close()
def caja_tipo(n,i):      # tabla ctt0-ctt2 de tools/ciudad.py
    s=open('build/ciudad.inc').read(); v=re.search(rf'^ctt{i}: *\n?((?: *\.byte [^\n]*\n)+)',s,re.M).group(1); return [int(q) for q in re.findall(r'\d+',v.replace('.byte',''))][n] if fichas()[n][40+2*i] else 7
@t
def marcador():
    "el marcador dice siempre el arma y las balas que se llevan: al empezar, al recoger, al repetir la escena y con dos jugadores"
    def mira(g,fila,p):
        g.fl(5); a,b,n=g.pk('arm'+p),g.pk('bal'+p),g.pk('pis'+p); t=texto(g,fila,14,13); q=P(('PISTOLA' if n else 'PUÑOS','METRALLETA','ESCOPETA')[a]); n=b if a else n
        assert t[:10].strip()==q and t[10:]==(f'{n:3d}' if n else '   '),(t,q,n)
        for k in range(7):
            f=0x2000+((fila*8>>3)&7)*128+(fila*8>>6)*40+k*1024; assert g.pk(f,40)==g.pk(f+0x2000,40),'las dos paginas no dicen lo mismo'
    def ve(g,x):
        for _ in range(90):
            d=x-g.w('nx')
            if abs(d)<5: break
            g.joy(255 if d>0 else 0,127); g.fl(1)
        g.joy()
    F=fichas(); import mundo; tipos=lambda n: g.pk('ctip',3); cen=lambda n,i: 2*F[n][40+2*i]
    g=a_pie(0); mira(g,22,''); assert texto(g,22,24,3)==' 12'
    i=next(i for i in range(3) if F[0][40+2*i] and g.pk('ctip',3)[i]==0); ve(g,cen(0,i)); mira(g,22,''); assert texto(g,22,24,3)==' 24'; g.po('arm',1); g.po('bal',30); g.po('ev',255); mira(g,22,''); assert texto(g,22,14,13)==f"{P('METRALLETA'):11s}30"
    otra(g,1); g.po('hp',1); mira(g,22,''); guardia(g,g.w('nx')+60)
    for _ in range(80):
        g.fl(1)
        if g.pk('dwn'): break
    else: assert 0,'no cae'
    g.fl(60); assert g.pk('hp')==6; mira(g,22,''); g.close()
    g=a_pie(0,True); mira(g,22,''); mira(g,23,'2'); ve(g,cen(0,0)); mira(g,22,''); mira(g,23,'2'); g.close()
    n,i=next((n,i) for n in range(33) for i in range(3) if caja_tipo(n,i)==0); g=a_pie(n); g.po(g.L['ctip']+i,2); g.po2('nx',cen(n,i)); g.po('ny',F[n][41+2*i]); g.po('ngr',1); g.fl(4); assert g.pk('arm')==2,('no coge la escopeta',n,i); mira(g,22,''); g.close()
@t
def metralleta():
    "dispara mientras se mantiene el boton y al acabarse vuelve la pistola con sus balas"
    g=a_pie(arm=1,bal=8); g.c('btn 0 1'); g.fl(9); assert g.pk('bal')<=6,g.pk('bal'); g.fl(50); g.c('btn 0 0'); assert (g.pk('arm'),g.pk('bal'))==(0,0) and g.pk('pis')>=11,(g.pk('arm'),g.pk('bal'),g.pk('pis')); g.close()
@t
def escopeta():
    "mata de un tiro de cerca y no alcanza de lejos"
    g=a_pie(arm=2,bal=6); guardia(g,130,descanso=99); g.btn(0,2); g.fl(5); assert g.pk('gmode')==4; g.close()
    g=a_pie(arm=2,bal=6); guardia(g,230,descanso=99,gmode=0); g.btn(0,2); g.fl(8); assert g.pk('ghp')==2 and g.pk('bal')==5; g.close()
@t
def guardia_ataca():
    "avisa medio segundo, dispara y hiere; saltar a tiempo o subir dos pisos lo evita; de cerca pega"
    g=a_pie(); guardia(g,150); n=0; g.fl(1)
    while g.pk('gmode')==2: g.fl(1); n+=1
    assert 11<=n<=16,('aviso',n); assert g.pk(g.L['blf']+2),'no dispara'; g.fl(14); assert g.pk('hp')==5; g.close()
    g=a_pie(); guardia(g,150)
    while not g.pk(g.L['blf']+2): g.fl(1)
    g.joy(127,0); g.fl(2); g.joy(); g.fl(20); assert g.pk('hp')==6,'la bala da al que salta'; g.close()
    g=a_pie(2,nx=200,ny=92); guardia(g,120); g.fl(80); assert g.pk('hp')==6,'alcanza al que esta dos pisos mas arriba'; g.close()      # a un piso si: las balas suben y bajan 28 puntos
    g=a_pie(); guardia(g,82); g.fl(20); assert g.pk('hp')==5 and not g.pk(g.L['blf']+2),'de cerca no pega'; g.close()
@t
def quieto_muere():
    "quedarse quieto delante del guardia es morir en menos de 20 s; se repite desde el punto de control, con la historia, el dinero menos la multa y las balas"
    g=a_pie(1,foto_=dict(pis=20)); guardia(g,200); d=g.pk('cash',4); r=0
    for i in range(50):
        g.fl(10); r=r or g.pk('dwn')>0
        if g.pk('mrep'): break
    assert r and i<50,'no muere'; g.c('run 200'); g.fl(3); assert (g.pk('scn'),g.pk('mhec'),g.pk('hp'),g.pk('dwn'),g.pk('pis'))==(1,0,6,0,20),(g.pk('scn'),g.pk('hp'),g.pk('pis')); assert g.pk('cash',4)==[0,2,0,0]!=d,(d,g.pk('cash',4)); g.close()
@t
def tiros_inclinados():
    "a un piso de distancia los tiros salen inclinados y llegan: del jugador al enemigo, y de uno subido o en el suelo al jugador; saltando se esquivan"
    P=[(n,2*(F[i+1]+F[i+2])//2) for n,F in fichas().items() for i in range(16,34,3) if F[i]==120 and F[i+2]-F[i+1]>=30][:8]; assert len(P)>5
    def uno(n,x,y,gy,quien,salta=0):
        gx=x+90 if x<160 else x-90; g=a_pie(n,nx=x,ny=y,pis=60); incl=n1=0; ult={}
        for f in range(200):
            guardia(g,gx,gy=gy,modo=g.pk('gmode') if g.pk('gon') else 1,gst=g.pk('gst'),ghp=2 if quien=='el' else g.pk('ghp') if f else 2,gcad=min(g.pk('gcad'),9) if quien=='el' else 99,mira=int(gx>x),gld=140)
            if quien=='yo': g.joy(255 if gx>x else 0) if g.pk('face')!=(gx<x) else g.joy(); g.c('btn 0 %d'%(f%8<2))
            g.fl(1); g.po('ny',y) if quien=='yo' else None
            for i in range(4):
                if g.pk('blf',4)[i]: b=g.pk('byy',4)[i]; incl+=i in ult and ult[i]!=b; ult[i]=b
                else: ult.pop(i,None)
            if quien=='yo' and (g.pk('ghp')<2 or g.pk('gmode') in (3,4)): break
            if quien=='el':
                if g.pk('hp')<6: break
                d=abs(g.pk('bxl',4)[2]+256*g.pk('bxh',4)[2]-g.w('nx'))
                if salta and g.pk('blf',4)[2] and d<salta: g.joy(127,0); g.fl(2); g.joy(); g.fl(20); break
        else: assert 0,('nadie hiere a nadie',n,x,y,gy,quien)
        h=g.pk('hp'); g.close(); return h,incl
    for n,x in P:
        assert uno(n,x,148,120,'yo')[1],('el tiro hacia arriba no sube',n); uno(n,x,120,148,'yo')
        for y,gy in ((148,120),(120,148)):
            h,i=uno(n,x,y,gy,'el'); assert h==5 and i,('no sale inclinado',n,y,gy,h,i)
    v=[uno(n,x,120,148,'el',d)[0] for n,x in P[:3] for d in (60,52,44,36)]; assert v.count(6)>5,('no se esquiva saltando',v)
@t
def clases_de_enemigo():
    "cada clase dispara lo suyo tras un solo aviso (policia 1, maton ninguno, metralleta 3, escopeta 1, jefe 2); los de una banda no suben la busqueda; con mas barras llega antes el siguiente policia"
    for cl,n in enumerate((1,0,3,1,2)):
        g=a_pie(1,nx=60); guardia(g,120,gcl=cl,gtr=1); T=[]; a=0
        for f in range(45):
            b=g.pk('blf',4)[2]
            if b>a: T.append(f)
            a=b; g.po('hp',6); g.po('inv',9); g.po2('gx',120); g.po2('nx',60); g.fl(1)
        assert len(T)==n and (n<2 or T[-1]-T[0]<25),(cl,T)
        g.po('sig',2); guardia(g,120,gcl=cl,gtr=1,ghp=1); g.po('arm',2); g.po('bal',9); g.po('cad',0); g.joy(); g.po('face',0); g.fl(1); g.btn(0,1); g.fl(5); assert g.pk('gmode')==4 and g.pk('sig')==2,(cl,g.pk('gmode'),g.pk('sig')); g.close()
    r=[]
    for s in range(1,6): g=a_pie(1); g.po('mhec',0); guardia(g,120,modo=4,gst=3); g.po('sig',s); g.fl(4); assert not g.pk('gon'); r.append(g.pk('grsp')); g.close()
    assert r==sorted(r,reverse=True) and r[0]>r[3]>r[4],r
@t
def aparcado_no_ataca():
    "en la primera calle, el primer objetivo se lee y nadie ataca a quien se queda quieto leyendo: medio minuto"
    from pruebas_mision import quita
    g=G().boot(); quita(g); g.fl(750); assert g.pk('hp')==6 and g.pk('mrep')==0,(g.pk('hp'),g.pk('mrep')); g.close()
@t
def aviso_palanca():
    "dos jugadores sin palanca: la portada lo avisa y no empieza; al conectarla, o con un jugador, si"
    lin=lambda g: [g.pk(0x43D0+k*1024,40) for k in range(8)]      # ultima linea de la portada
    g=G(); g.joy(255,255); g.c('run 400','key 32','run 30'); a=lin(g); g.c('key 31','run 30'); b=lin(g); g.c('key 32','run 30'); assert lin(g)==a!=b,'no avisa'
    for k in ('key 20','btn 1 1'): g.c(k,'run 60','btn 1 0','run 60'); assert lin(g)==a and 0x2000<=g.regs()[2]<0x4000,'empieza sin mandos para el jugador 1'
    from pruebas_mision import quita
    g.joy(127,127); g.c('key 20','run 120'); g.fl(3); quita(g); assert g.pk('np')==1 and g.pk('njoy')==0; x=g.w('nx'); g.joy(255); g.fl(5); assert g.w('nx')>x; g.close()
    g=G(); g.joy(255,255); g.c('run 400','key 32','run 30','key 31','run 30','key 20','run 120'); g.fl(3); quita(g); assert g.pk('np')==0 and g.pk('njoy')==1; x=g.w('nx'); g.c(f'hold {RIGHT:x}'); g.fl(5); assert g.w('nx')>x; g.close()
@t
def respiro():
    "tras caer uno, tarda en venir otro; con mas busqueda llega antes, y entra por el borde mas lejano"
    r=[]
    for s in (2,5):
        g=a_pie(sig=s); guardia(g,120,modo=4,gst=3); g.fl(4); assert g.pk('gon')==0; n=0
        while not g.pk('gon'): g.fl(5); n+=5; assert n<700,'no viene nadie'
        assert g.w('gx')>250 or g.w('gx')>65000,g.w('gx'); r.append(n); g.close()
    assert r[0]>=450 and 150<=r[1]<=260,r
    g=a_pie(0); g.po('grsp',0); g.fl(200); assert g.pk('gon')==0,'policia en la calle sin buscarte'; g.close()
@t
def cajas():
    "las cajas de las 33 pantallas se cogen, hacen lo suyo y vuelven; la vida llena no gasta el botiquin"
    F=fichas(); n0=0
    for k in range(33):
        g=a_pie(k); lejos=next(q for q in range(14,266,4) if all(abs(q-2*F[k][40+2*i])>24 for i in range(3)) and not any(a and 2*a-10<=q<=2*b+10 for a,b in (F[k][12:14],F[k][14:16])))
        for i in range(3):
            x,y=2*F[k][40+2*i],F[k][41+2*i]; tipo=caja_tipo(k,i); e=g.L['cest']+i
            if tipo==7: assert g.pk(e)==0,(k,i); continue
            assert tipo<=3 and g.pk('ctip',3)[i]==tipo,(k,i,tipo,g.pk('ctip',3)); n0+=1
            if g.pk(e)!=128: g.po2('nx',lejos); g.po('ny',148); g.po('ngr',1); g.po(e,1); g.fl(9)          # estaba donde aparece el jugador y ya se la ha llevado
            g.po('arm',0); g.po('pis',12); g.po2('nx',x); g.po('ny',y); g.po('ngr',1); g.po('hp',2); g.fl(2)
            assert g.pk(e)<128,('no se coge',k,i); assert (g.pk('pis')==24 if tipo==0 else (g.pk('arm'),g.pk('bal'))==(tipo,(30,6)[tipo-1]) if tipo<3 else g.pk('hp')==6),(k,i,tipo,g.pk('pis'),g.pk('arm'),g.pk('bal'),g.pk('hp'))
            g.po2('nx',lejos); g.po('ny',148); g.po(e,1); g.fl(9); assert g.pk(e)==128,('no vuelve',k,i)
            if tipo==3: g.po('hp',6); g.po2('nx',x); g.po('ny',y); g.po('ngr',1); g.fl(3); assert g.pk(e)==128,'botiquin gastado con la vida llena'
        g.regs(); g.close()
    assert n0>40,n0
@t
def ko_espalda():
    "por la espalda y sin que te vea, un guardia cae de un golpe y no sube la busqueda; de frente, no"
    g=a_pie(nx=170); guardia(g,192,modo=0,mira=0); g.btn(); g.fl(1); assert g.pk('gmode')==4 and g.pk('sig')==0; g.close()
    g=a_pie(nx=170); guardia(g,192,modo=0,mira=1,descanso=99); g.btn(1,1); assert g.pk('gmode')!=4; g.close()
@t
def sin_palanca():
    "sin joystick conectado no se mueve solo y el teclado funciona"
    g=G(); g.joy(255,255); g.c('run 400'); foto(g,libre(0)); arranca(g,tecla=True); g.fl(20); x=g.w('nx'); g.fl(20); assert g.w('nx')==x and g.pk('njoy')==1
    g.c(f'hold {RIGHT:x}'); g.fl(6); g.c('hold 0'); assert g.w('nx')>x; g.close()
@t
def trafico_variado():
    "el trafico no es siempre el mismo"
    r=set()
    for k in (400,413,431):
        g=G(); g.c(f'run {k}'); foto(g,libre(0)); arranca(g); g.fl(3+k%7); coche(g); callar(g); g.joy(127,0); g.fl(60); r.add(tuple(g.pk('otyp',7)+g.pk('ox',7))); g.close()
    assert len(r)>1
@t
def parasitos_botones():
    "ruido electrico en los botones: la portada no se va sola y en la partida no hay disparos fantasma"
    for m,a in ((200000,30),(50000,300),(20280,10140)):
        g=G(); g.c('run 400',f'ruido {m} {a}','run 3000'); f=g.regs()[1]; assert f<4,('la portada se va sola',m,a,f)
        g.c('ruido 0 0','btn 1 1','run 4','btn 1 0','run 130'); assert g.regs()[1]>f+5,'un toque de 80 ms no empieza'; g.close()      # con 60 ms falla 1 de cada 40, segun el punto de la musica
    g=a_pie(0); b=g.pk('pis'); x=g.pk('scn'); g.c('ruido 60000 100'); g.fl(250); assert (g.pk('pis'),g.pk('scn'),g.pk('fmode'))==(b,x,0),'disparo fantasma'
    g.c('ruido 0 0','btn 0 1','run 3','btn 0 0'); g.fl(3); assert g.pk('pis')==b-1,'no dispara con un toque de 60 ms'; g.close()
@t
def dos_jugadores():
    "menu, movimiento a la vez, cada uno su vida y sus balas, levantar al caido y repetir la escena si caen los dos"
    g=a_pie(1,True); assert g.pk('np')==1 and g.pk('hero')!=g.pk('hero2')
    a,b=g.w('nx'),g.w('nx2'); g.joy(255); g.c(f'hold {RIGHT:x}'); g.fl(8); g.joy(); g.c('hold 0'); assert g.w('nx')>a+30 and g.w('nx2')>b+30
    a=g.w('nx'); g.c(f'hold {LEFT:x}'); g.fl(5); g.c('hold 0'); g.fl(2); assert abs(g.w('nx')-a)<6,'el teclado mueve al 1'
    y=g.pk('ny2'); g.c('hold b'); g.fl(4); g.c('hold 0'); assert g.pk('ny2')<y and g.pk('ny')==148; g.fl(14)
    g.po2('nx',60); g.po2('nx2',90); g.fl(2); p=g.pk('pis'),g.pk('pis2'); g.tap(0x5A); g.fl(3); assert (g.pk('pis'),g.pk('pis2'))==(p[0],p[1]-1); g.btn(0,2); g.fl(3); assert (g.pk('pis'),g.pk('pis2'))==(p[0]-1,p[1]-1)
    def caer(): [g.po(g.L['cest']+i,120) for i in range(3)]; g.po2('nx',60); g.po2('nx2',150); g.po('ny2',148); g.po('hp2',1); g.po('inv2',0); guardia(g,215); g.fl(40)
    caer(); assert g.pk('dwn2')>0 and g.pk('dwn')==0 and g.pk('hp')==6,'no cae el 2'; g.po('gon',0); g.po('grsp',255); g.joy(255)
    for _ in range(80):
        g.fl(1)
        if g.pk('dwn2')==0: break
        if g.w('nx')>=138: g.joy()
    g.joy(); assert g.pk('dwn2')==0 and g.pk('busted')==0 and g.pk('hp2')==3,'no lo levanta'
    caer(); assert g.pk('dwn2'); g.po('hp',1); g.po2('nx',100); g.po('inv',0); guardia(g,60,mira=0); g.fl(60); g.c('run 200'); g.fl(3); assert (g.pk('scn'),g.pk('mrep'),g.pk('dwn'),g.pk('dwn2'),g.pk('hp'),g.pk('hp2'))==(1,1,0,0,6,6),'los dos caidos no repite la escena'; g.close()
@t
def caido_caduca():
    "si nadie levanta al caido en 10 s, se repite la escena"
    g=a_pie(1,True); g.po('dwn2',125); g.fl(240); assert g.pk('dwn2')>0; g.fl(20); g.c('run 200'); g.fl(3); assert g.pk('dwn2')==0 and g.pk('mrep')==1 and g.pk('hp2')==6; g.close()
@t
def caja_vieja():
    "si cae otro guardia antes de recoger lo que solto el anterior, la caja vieja desaparece del fondo y de las dos paginas"
    g=a_pie(1,nx=20,pis=60); [g.po(g.L['cest']+i,120) for i in range(3)]; g.fl(4)
    def zona(c): return [g.pk(p*0x2000+(y&7)*1024+(y>>3&7)*128+(y>>6)*40+c,3) for p in (1,2) for y in range(137,149)]
    def mata(x): guardia(g,x,modo=4,gst=45); g.fl(48); g.po('grsp',255); return g.pk('ccol',4)[3]
    antes={c:zona(c) for c in range(8,36)}; a=mata(140); assert g.pk(g.L['cest']+3)>128 and zona(a)!=antes[a],'no suelta nada'
    b=mata(230); assert a!=b and zona(b)!=antes[b] and zona(a)==antes[a],('queda pintada la caja vieja',a,b); g.close()
@t
def caja_al_borde():
    "lo que suelta un guardia junto a una caja fija cabe siempre en la pantalla y se puede coger (pegada al borde derecho iba a la columna 40: otra fila)"
    F=fichas(); n0=0
    for k in range(33):
        g=a_pie(k); [g.po(g.L['cest']+i,120) for i in range(3)]; C=g.pk('ccol',4); Y=g.pk('cfil',4); g.po('pis',60)
        for i in range(3):
            if caja_tipo(k,i)==7 or 5<C[i]<31: continue
            g.po2('nx',140); g.po('ny',148); g.po('ngr',1); guardia(g,7*C[i]+12,modo=4,gst=45); g.po('gy',Y[i]); g.fl(48); g.po('grsp',255); c=g.pk('ccol',4)[3]; n0+=1
            assert g.pk(g.L['cest']+3)>128 and 0<c<38 and abs(c-C[i])>2,(k,i,C[i],c)
            g.po2('nx',7*c+10); g.po('ny',Y[i]); g.po('ngr',1); g.fl(3); assert g.pk(g.L['cest']+3)<128,('no se coge',k,i,c)
        g.close()
    assert n0>=4,n0
@t
def hueco_pasado_de_largo():
    "si al caer por un hueco te pasas de su borde, vuelves al borde de ese hueco y no a uno que no existe (x=500, fuera de la pantalla)"
    F=fichas(); n0=0
    for n in range(33):
        for h in (12,14):
            a,b=F[n][h],F[n][h+1]
            if not b: continue
            for x in (2*a-8,2*b+8):
                g=a_pie(n); [g.po(g.L['cest']+i,120) for i in range(3)]; g.po('hp',6); g.po('face',x<2*a); g.po2('nx',x); g.po('ny',160); g.po('ngr',0); g.po('vy',6); g.fl(12)
                q=g.w('nx'),g.pk('ny'),g.pk('hp'),g.pk('scn'); assert q==(q[0],148,5,n) and 0<abs(q[0]-(2*b if x<2*a else 2*a))<20,(n,h,x,q,2*a,2*b); g.close(); n0+=1
    assert n0>=12,n0
@t
def tiro_y_golpe():
    "disparar en el mismo fotograma en que te dan actualiza tambien las balas del marcador"
    for d in (0,1,2):
        for two in (False,True):
            g=a_pie(1,two,face=1,face2=1); g.po2('nx2',250); guardia(g,82)
            while g.pk('gmode')!=2 or g.pk('gst')>d+1: g.fl(1)
            g.c('btn 0 1'); g.fl(1); g.c('btn 0 0'); g.fl(12); assert g.pk('hp')==5 and texto(g,22,24,3)==f"{g.pk('pis'):3d}",(d,two,g.pk('hp'),texto(g,22,24,3),g.pk('pis')); g.close()
@t
def apunta_a_la_vista():
    "el guardia que llega no ataca hasta que se le ve, aunque haya un jugador pegado al borde"
    for x1,x2 in ((60,262),(200,12)):
        g=a_pie(1,True,sig=5); g.po2('nx',x1); g.po2('nx2',x2); g.po('grsp',1)
        for _ in range(60):
            g.fl(1)
            if g.pk('gon') and g.pk('gmode')==2: break
        assert g.pk('gmode')==2 and 8<=g.w('gx')<=272,(x2,g.w('gx')); g.close()
@t
def dos_por_la_derecha():
    "dos jugadores que entran por la derecha y caen: vuelven los dos a la pantalla del punto de control, dentro de ella"
    g=a_pie(2,True); otra(g,1); g.po('entm',1); g.po('dwn',5); g.po('dwn2',5); g.po('hp',0); g.po('hp2',0); g.fl(1); g.fl(1); assert g.pk('curm')==MCAIDO,'no avisa de que han caido'
    g.c('run 250'); g.fl(3); x=(g.w('nx'),g.w('nx2')); assert (g.pk('scn'),g.pk('hp'),g.pk('hp2'))==(2,6,6) and all(10<=q<=269 for q in x),(g.pk('scn'),x); g.close()
@t
def juntos():
    "dos jugadores pegados no son inmortales: al caido no se le levanta hasta pasado un segundo"
    g=a_pie(1,True,nx=100,nx2=104); g.po('dwn2',125); g.po('hp2',0); g.fl(20); assert g.pk('dwn2'); g.fl(14); assert g.pk('dwn2')==0 and g.pk('hp2')==3; g.close()
@t
def salto_propio():
    "si el segundo jugador pide saltar en el aire, no salta el primero"
    g=a_pie(1,True)
    for _ in range(2): g.c('hold b'); g.fl(1); g.c('hold 0'); g.fl(3)
    assert g.pk('ny2')<148
    for _ in range(8): g.fl(1); assert g.pk('ny')==148,'salta el primero'
    g.close()
@t
def caido_visible():
    "con un jugador, al caer se le ve en el suelo hasta que vuelve a empezar la escena"
    g=a_pie(hp=1,nx=60); guardia(g,82); n=0
    while not g.pk('dwn'): g.fl(1)
    g.fl(1)
    while g.pk('dwn') and not g.pk('mrep'): o=g.pk(g.L['rbuf2'],16); assert o[3]!=255 and o[11]!=255 or n<2,n; g.fl(1); n+=1
    assert 35<=n<=60,n; g.close()
@t
def fluidez():
    "25 fotogramas por segundo en pleno tiroteo"
    g=a_pie(3,arm=1,bal=90); guardia(g,200); g.joy(255); g.fl(4); g.c('btn 0 1'); v=g.fps(30); g.joy(0); w=g.fps(25); assert v>24.4 and w>24.4,(v,w); g.close()
@t
def azar_combate():
    "cinco minutos de mandos al azar, uno y dos jugadores: el estado siempre es posible; el codigo y el almacen quedan intactos"
    import random
    def una(k):
        R=random.Random(k); g=a_pie(R.randrange(33),bool(k&1)); mus=0
        for n in range(190):
            if n%60==0 and g.pk('fmode'): g.joy(); g.c('hold 0'); callar(g); zona(g,R.randint(0,3)); g.btn(1,2); g.c('run 90'); callar(g,0)     # iba en coche: que se baje
            if n%30==0 and not g.pk('fmode') and g.pk('mop')>=14 and not g.pk('dwn')|g.pk('dwn2'): otra(g,R.randrange(33)); g.po('sig',R.randint(0,5)); g.po('grsp',R.randint(1,60))
            g.joy(R.choice((0,127,255,255)),R.choice((0,127,127,255))); g.c(f'btn 0 {R.randint(0,1)}',f'btn 1 {int(R.random()<.2)}',f'hold {R.choice((0x15,8,0x5a,0x0b,0x0a,0x20,0)):x}'); g.fl(4); g.c('btn 1 0','run 2')
            for _ in range(60):          # mientras se dibuja una pantalla, la pagina cero es del compositor
                g.c('regs'); q=int(re.search(r'PC=(\w+)',g.rd()).group(1),16); m=0x3900<=q<0x6000 or 0x200<=q<0x800 or g.L["escena"]<=q<g.L["escena"]+40
                if not m: break
                g.c('run 1')
            if g.pk('turno')==1 and not g.pk('fmode'): g.c(f'until {g.L["fmain"]:x} 250'); g.rd()      # con el turno de a pie a medio preparar, tampoco vale lo que se lea (en la tienda o el baile no pasa por ahi)
            v=dict(zip(('hp','arm','bal','pis','cad','inv','bfl'),g.pk('hp',7))); w=dict(zip(('hp','arm','bal','pis','cad','inv','bfl'),g.pk('hp2',7)))
            for q in (v,w): assert q['hp']<=6 and q['arm']<=2 and q['bal']<=90 and q['pis']<=99 and q['cad']<=15 and q['inv']<=40 and q['bfl']<=11,(k,n,q)
            assert g.pk('sig')<=5,(k,n)      # lo del guardia comparte sitio con lo del coche
            if g.pk('turno')==1 and not g.pk('fmode'): assert g.pk('gmode')<=5 and (g.w('gx')<=292 or g.w('gx')>=0xFFF0) and (g.pk('gmode')==4 or g.pk('ghp')<=5),(k,n,g.w('gx'),g.pk('gmode'),g.pk('ghp'),g.pk('gcl'),g.pk('gst'),g.pk('gon'))
            g.regs(); pie[0]+=not g.pk('fmode')
        assert not codigo(g),codigo(g)[:4]
        m=g.mem(); n=g.L['ESCDATOS']-0x3900 if 'ESCDATOS' in g.L else 0xB00; assert g.pk('turno')!=1 or m[0x13900:0x13900+n]==ax[:n],'codigo auxiliar pisado'
        for i,(a,b) in enumerate(bloques()): assert m[a:a+4096]==b,('almacen pisado',i+1)
        g.close()
    ax=open('build/auxpie.bin','rb').read(); pie=[0]
    for k in range(8): una(k)
    assert pie[0]>800,('casi todo el rato en coche',pie)
@t
def pausa_y_portada():
    "ESC pausa a pie y al volante; Q vuelve a la portada, que queda como estaba, y se puede volver a jugar"
    g=a_pie(0); f=g.regs()[1]; g.c(f'key {ESC:x}','run 40'); f=g.regs()[1]; g.c('run 40'); assert g.regs()[1]==f,'no pausa'; assert linea(g)==linea(g,0x4000) and P('PAUSA') in linea(g),linea(g); g.c(f'key {ESC:x}','run 40'); assert g.regs()[1]>f+5
    ref=fijo(g); g.c(f'key {ESC:x}','run 30','key 51','run 290','btn 1 1','run 6','btn 1 0','run 60'); g.fl(3); compara(ref,fijo(g),'tras salir a la portada desde la calle'); otra(g,0)
    for _ in range(3):
        coche(g,0); callar(g); g.c(f'key {ESC:x}','run 30'); f=g.regs()[1]; g.c('run 30'); assert g.regs()[1]==f; g.c('key 51','run 290');
        m=open('build/title.bin','rb').read(); assert g.pk(0x2000,len(m))==list(m),'portada mal restaurada'
        g.c('btn 1 1','run 6','btn 1 0','run 60'); g.fl(3); assert g.pk('fmode')==0 and g.pk('mhec')==0,(g.pk('fmode'),g.pk('mhec')); otra(g,0)
    assert not codigo(g); g.close()
@t
def tablas_tras_la_portada():
    "volver a la portada desde la calle y empezar otra vez deja las tablas del dibujo como estaban (relee.s usa parte de bufer, y quedaban motas por donde pasaba el jugador)"
    g=G().boot(); T=lambda: bytes(g.mem()[0x800:0x1A00]); a=T()
    g.c(f'key {ESC:x}','run 40','key 51','run 600'); assert g.pk('jugado')==0,'no ha vuelto a leer la lamina: la prueba no prueba nada'
    g.c('btn 1 1','run 6','btn 1 0','run 100'); g.fl(3); b=T(); assert g.pk('turno')==1 and a==b,(g.pk('turno'),sum(x!=y for x,y in zip(a,b))); g.close()
def fijo(g):   # lo que tiene que estar siempre igual en cada turno: (nombre, trozo de memoria)
    m=bytearray(g.mem()); L=g.L; A=0x10000; pie=g.pk('turno')==1; T=turnos(); b=T['pie'][0]; r=[('nucleo',0x6000,b)]
    for q in mutables(L) if pie else (): m[q]=0
    r+=[('turno',b,b+len(T['pie' if pie else 'coche'][1])),('auxiliar',A+0x3900,A+(0x3900+os.path.getsize('build/auxpie.bin') if pie else 0x3900+os.path.getsize('build/auxcoche.bin'))),('almacen',A+0x6000,A+0xC000),('almacen LC',A+0xD000,A+0x10000),('almacen LC1',0x21000,0x22000),
        ('tarjeta',0xD000 if pie else 0xD5C0,L['lcini']),('imagenes y tarjeta',L['imcel'] if pie else 0xD5C0,0xF900),('tarjeta, final',0xFF00,0x10000),('cargador de disco, pagina cero auxiliar',A,A+0xFE),('cargador de disco, pila auxiliar',A+0x100,A+0x200),('ranura menuda',A+0x900,A+0x900+mini()[2]),('almacen $1000',A+0x1000,A+0x2000),('almacen, banco 1 principal',0x20000,0x21000),('mundo',0x200,L['__BCO_START__'])]
    if pie: r+=[('dibujos del combate',0xB800,0xB800+2*os.path.getsize('build/t_combate.bin')),('tablas de a pie',0x800,0x1A00),('tablas de a pie, tarjeta',0xF900,0xFF00),('reposicion 1',A+0x200,A+0x5C1),('reposicion 2',A+0xC00,A+0xFC1)]
    else: r+=[('codigo del coche',0xB800,0xBF90),('dibujo del coche',0xD000,0xD000+finc(g.pk('tipoc'))),('lo que tapa el dibujo del coche',A+0x5B00,A+0x6000),('y el resto',A+0xA40,A+0xB00)]
    for q in relleno(L) if pie else (): m[q]=0      # entre los espejos queda codigo del coche
    for q in () if pie else [q for q in {*cabezas(L),*range(L['lcini'],L['imcel'])} if 0xD000<=q<0xD5C0]: m[A+(q-0xD000+0x5B00 if q<0xD500 else q-0xD500+0xA40)]=0      # (las cabezas de los enemigos y los operandos de render.s cambian al jugar)
    if not pie:         # texturas del arcen de cada distrito y su reloj: se calculan al subir (distritos.s)
        for q,k in (('xcu',76),('xib',128),('ROT',70)): m[A+L[q]:A+L[q]+k]=bytes(k)
        for k in range(8): m[A+L[f'pmod{k}']+1]&=0xBF      # en cada distrito se leen de una de las dos copias (atxcam)
        m=bytes(m)
    return {n:m[a:z] for n,a,z in r}
FINC={}
def finc(t):         # octetos que ocupa en $D000 el dibujo del coche t: lo de detras son restos (del turno de a pie o del coche anterior)
    if t not in FINC: g=alvolante(0,tipo=t); m=g.mem(); g.close(); o=m[0x15B00:0x16000]+m[0x10A40:0x10B00]; FINC[t]=max(i for i in range(0x5C0) if m[0xD000+i]!=o[i])+1
    return FINC[t]
def relleno(L):      # octetos de la zona de los espejos que no son de ningun dibujo
    import numpy as np; E=np.load('build/espejos.npz'); return set(range(L['__ESPEJOS__'],0xF900))-{q for n in E.files if L.get(n,0)>=L['__ESPEJOS__'] for q in range(L[n],L[n]+len(E[n]))}
def firme(g): return {n:v[:g.L['guiones']-0x3900] if n=='auxiliar' and g.pk('turno')==1 else v for n,v in fijo(g).items()}      # sin la ventana del guion, donde queda el final de otro mas largo
def compara(a,b,q): mal=[n for n in a if a[n]!=b[n]]; assert not mal,(q,mal,[next(i for i in range(len(a[n])) if a[n][i]!=b[n][i]) for n in mal])
@t
def cien_idas_y_vueltas():
    "200 cambios de turno seguidos dejan siempre la memoria identica"
    g=a_pie(0); ref={}
    for k in range(200):
        if k&1: zona(g,k//2%4); g.po('sig',0); g.btn(1,2)
        else: g.fl(2); coche(g,ZONA[(k//2-1)%4] if k else 0)
        for _ in range(9):              # hasta que se mueve otra vez, cortando la sintonia si suena
            if g.pk('turno')==(1 if k&1 else 2) and g.pk('fmode')==1-(k&1): g.c('btn 0 1','run 12','btn 0 0','run 4'); g.fl(2); break
            g.c('run 60')
        assert g.pk('fmode')==1-(k&1) and g.pk('turno')==1+g.pk('fmode'),(k,g.pk('fmode'),g.pk('turno'),g.pk('scn')); vacia(g) if k&1 else None; f=fijo(g)
        q=(k&1,k//2%4 if k&1 else g.pk('tipoc')); compara(ref.setdefault(q,f),f,k)
    g.close()
@t
def turnos_en_todos_los_casos():
    "subir y bajar del coche con dos jugadores, justo despues de una pausa y con la musica sonando"
    for two in (0,1):
        g=a_pie(0,bool(two)); ref={}
        for k in range(12):
            if k%3==0: g.c(f'key {ESC:x}','run 30'); f=g.regs()[1]; g.c('run 20'); assert g.regs()[1]==f,'no pausa'; g.c(f'key {ESC:x}','run 8')
            if k%3==1: g.tap(ord('M')); g.c('run 25'); g.tap(ord('R'))            # musica fuera y dentro a medias
            if k&1: zona(g,k//2%4); g.po('sig',0); g.btn(1,2)
            else: g.fl(2); coche(g,ZONA[(k//2-1)%4] if k else 0)
            for _ in range(9):
                if g.pk('turno')==(1 if k&1 else 2) and g.pk('fmode')==1-(k&1): g.c('btn 0 1','run 12','btn 0 0','run 4'); g.fl(2); break
                g.c('run 60')
            assert g.pk('turno')==(1 if k&1 else 2) and g.pk('np')==two,k; f=fijo(g); q=(k&1,k//2%4 if k&1 else g.pk('tipoc')); compara(ref.setdefault(q,f),f,(two,k)); assert not codigo(g)
        g.close()
@t
def disparo_coche():
    "2 jugadores: el del teclado apunta y dispara; la patrulla cae y da dinero; un civil sube la busqueda, como mucho a dos barras, y no paga"
    g=sube(True); callar(g); g.joy(127,0); g.fl(30); c0=g.pk('cash',4); s=g.pk('sig')
    def pone(pol):
        g.po('ctl',0); g.po('ctm',9)
        if pol: patrulla(g,ox=g.pk('aim')); g.po('pst',4); g.po('psd',0); g.po(g.L['oz']+7,30); g.po(g.L['ok']+4,0); g.po('pcx',g.pk('aim'))
        else: civil(g,60,g.pk('aim'))
    pone(0); g.tap(SPC); assert g.pk('sig')==max(s,min(2,s+1)),(s,g.pk('sig')); assert g.pk('cash',4)==c0
    g.fl(8); g.po('sig',2); pone(0); g.tap(SPC); assert g.pk('sig')==2,g.pk('sig'); assert g.pk('mmsg')==g.L['MCIVIL'] if 'MCIVIL' in g.L else True
    for _ in range(4):
        g.po('hits',0); g.fl(8); g.po('dhp',max(1,g.pk('dhp')) if g.pk('dhp')<9 else 1); pone(1); a=g.pk('dhp'); g.tap(SPC)
        if g.pk('pst')==5: break
    else: assert 0,'la patrulla no cae'
    a=g.sg('aim'); g.c(f'hold {LEFT:x}'); g.fl(4); g.c('hold 0'); assert g.sg('aim')<a; g.close()
@t
def dinero():
    "la suma lleva acarreo y se queda en 9999"
    for ini,fin in (([0,9,5,0],[1,0,5,0]),([9,9,5,0],[9,9,9,9])):
        g=sube(); g.joy(127,0); g.fl(46)
        for i,v in enumerate(ini): g.po(g.L['cash']+i,v)
        g.po('ctl',0); g.po('ctm',30); g.po('px',0); patrulla(g,ox=0); g.po('pst',4); g.po('psd',0); g.po('pcx',0); g.po(g.L['oz']+7,70); g.po(g.L['ok']+4,0); g.po('dhp',1); g.po('robable',0); g.btn(1,1); g.fl(2); assert g.pk('cash',4)==fin,(ini,g.pk('cash',4)); g.close()
@t
def memoria():
    "el cargador deja en memoria lo que se empaqueto"
    subprocess.check_output([sys.executable,'tools/checkmem.py'])
@t
def nada_sin_iniciar():
    "ninguna variable se lee sin haberla escrito antes, jugando al azar a pie y al volante"
    subprocess.check_output([sys.executable,'tools/sin_iniciar.py','4'])
def mision(*m): o=subprocess.run([sys.executable,'tools/historia.py',*m],capture_output=True,text=True).stdout; assert 'HISTORIA COMPLETA' in o,(m,o[-300:])
@t
def mision_bloques():
    "las cuatro primeras misiones se completan con los mandos, desde la portada, arrancando como la A2Pico"
    mision('-m','4')
@t
def mision_disquete():
    "las tres primeras misiones se completan con los mandos, desde la portada, arrancando del Disk II"
    mision('-m','3','--modo','floppy')
@t
def velocimetro():
    "el velocimetro no se queda en blanco al cambiar la busqueda"
    g=sube(); callar(g); g.joy(127,0); g.fl(60); g.po('sig',1); g.po('pst',1); g.po('persec',255); g.po('spd',48); g.po('sigt',2); g.po('pfr',0); g.fl(20); assert g.pk('sig')==0
    a=[g.pk(0x2000+p*0x2000+0x3D0+27,3) for p in (0,1)]; assert all(any(x) for x in a),a; g.close()
@t
def arcenes():
    "los dos arcenes frenan igual"
    r=[]
    for px in (46,-46):
        g=sube(); callar(g); g.joy(127,0); g.po('spd',46)
        for _ in range(14): g.po('px',px); g.po('curve',0); g.po('ctgt',0); g.fl(1)
        r.append(g.pk('spd')); g.close()
    assert r[0]<40 and abs(r[0]-r[1])<4,r
@t
def patrulla_justa():
    "sin barras de busqueda no hay patrulla; parado, te alcanza siempre y te detiene"
    g=sube(); callar(g); g.po('sig',0); g.joy(127,0); g.po('spd',40); g.fl(120); assert g.pk('pst')==0; g.close()
    for s in (1,3,5):
        g=sube(); callar(g); g.joy(); g.po('spd',0); g.po('kgas',0); g.po('sig',s); g.po('pst',1); g.po('persec',200); v=0
        for _ in range(22): g.fl(10); v=max(v,g.pk('tdet')); g.pk('fmode') or None
        assert v>=4 and not g.pk('fmode'),(s,v,g.pk('pst'),g.pk('persec')); g.close()
@t
def toques_cortos():
    "un toque de tecla mas corto que un fotograma no se pierde"
    for k in range(8):
        g=sube(); callar(g); g.po('kgas',0); g.c(f'cyc {k*11000}','hold b','cyc 30000','hold 0'); g.fl(3); assert g.pk('kgas')>127,k; g.close()
@t
def toque_palanca():
    "un golpe corto de palanca hacia arriba salta siempre, con el guardia en pantalla"
    n=0
    for k in range(10):
        g=a_pie(1); g.fl(4); guardia(g,200); g.po('gst',255); g.c(f'cyc {k*9000}','joy 127 0','cyc 100000','joy 127 127'); g.fl(2); n+=g.pk('ngr')==0; g.close()
    assert n==10,n
@t
def reset_en_frio():
    "Ctrl-Reset arranca de cero"
    g=G().boot(); assert g.pk(0x3F4)!=g.pk(0x3F3)^0xA5; g.close()
HW='build/hw/emuhw'
def hw(img,modo,ordenes): return subprocess.run([HW,img,modo],input='\n'.join(ordenes)+'\n',capture_output=True,text=True,timeout=170).stdout
def graba(caso,*pre):   # graba en un disquete virtual a nivel de flujo magnetico, con la ROM real de la controladora
    if not os.path.exists(HW): return
    f=f'build/t/grabado-{caso}.po'; o=hw('build/golpe.po','block',[*pre,'run 500','key 47','run 60','key 47','run 2900','disk save '+f,'key 1b','run 60','btn 1 1','run 10','btn 1 0','run 200','regs'])
    assert '560/560' in o,(caso,o[-200:]); assert open(f,'rb').read()==open('build/golpe.po','rb').read(),caso+': distinto'; assert 'dead=0' in o and int(o.split('flips=')[1].split()[0])>10,'despues no se puede jugar'
    return f
@t
def grabar_normal():
    "G graba un disquete identico al original, que arranca con la ROM real del Disk II"
    f=graba('normal','disk blank')
    if f: o=hw(f,'floppy',['run 1100','btn 1 1','run 10','btn 1 0','run 200','regs']); assert 'dead=0' in o and int(o.split('flips=')[1].split()[0])>10,o
@t
def grabar_despues_de_jugar():
    "tras jugar a pie y al volante y volver a la portada, G graba un disquete bueno, que arranca y se juega"
    if not os.path.exists(HW): return
    g=G(emu=HW); g.c('run 400'); foto(g,libre(0)); arranca(g); coche(g); callar(g); g.joy(127,0); g.fl(40); g.joy(); g.po('sig',0); zona(g,1); g.btn(); g.c('run 110'); g.fl(2); assert (g.pk('fmode'),g.pk('scn'))==(0,7)
    g.c(f'key {ESC:x}','run 30','key 51','run 400','disk blank','key 47','run 60','key 47','run 2900','disk save build/t/jugado.po'); o=''
    while 'sectores' not in o: o=g.rd()
    assert '560/560' in o,o; d=disco('build/t/jugado.po',True); assert not d,(len(d),hex(d[0])); f=g.regs()[1]; g.c('key 1b','run 60','btn 1 1','run 10','btn 1 0','run 200'); assert g.regs()[1]>f+10,'despues no se puede jugar'; g.close()
    g=G('floppy','build/t/jugado.po',emu=HW); g.c('run 900'); foto(g,libre(0)); arranca(g); coche(g); callar(g); g.joy(127,0); v=[]
    for _ in range(6): g.fl(6); v.append(g.pk('spd'))      # el trafico es al azar: puede haber un golpe
    assert max(v)>12,v; g.joy(); g.po('sig',0); zona(g,2); g.btn(); g.c('run 110'); g.fl(2); assert g.pk('fmode')==0; assert not codigo(g); g.close()
@t
def grabar_unidad_rapida():
    "graba bien con la unidad girando un 2,5% deprisa"
    graba('rapida','disk blank','disk rpm 2.5')
@t
def grabar_unidad_lenta():
    "graba bien con la unidad girando un 2,5% despacio"
    graba('lenta','disk blank','disk rpm -2.5')
@t
def grabar_con_ruido():
    "graba bien con ruido de lectura y sobre un disquete usado"
    graba('ruido','disk load build/golpe.po','disk jitter 250')
@t
def grabar_protegido():
    "un disquete protegido no se toca y se avisa"
    if os.path.exists(HW): o=hw('build/golpe.po','block',['disk blank','disk wp 1','run 500','key 47','run 60','key 47','run 400','disk pos','key 1b','run 60','btn 1 1','run 10','btn 1 0','run 200','regs']); assert 'escritos=0' in o and int(o.split('flips=')[1].split()[0])>10,o
@t
def grabar_sin_controladora():
    "G sin tarjeta Disk II avisa y deja la tarjeta de lenguaje como estaba, que es donde vive el descompresor"
    if not os.path.exists(HW): return
    import shutil; d='build/t/sindisco'; os.makedirs(d,exist_ok=True); shutil.copy('build/hw/apple2e_enh.rom',d); open(d+'/disk2_p5a.rom','wb').write(bytes(256))
    for k in range(400,424,4):
        g=G(emu=HW,args=('--roms',d)); g.c(f'run {k}','key 47','run 30','key 47','run 60','key 1b','run 60','sw'); s=g.rd()
        assert 'lcread=1 lcbank2=1 lcwrite=1' in s,(k,s); g.c('btn 1 1','run 6','btn 1 0','run 60'); g.fl(13); assert g.pk('turno')==1 and not codigo(g); g.close()
@t
def lamina_vuelve():
    "al salir de una partida la lamina se vuelve a leer del disco del que vino el juego; sin el, con otro, en blanco o por cinta sale una pantalla de la ciudad. Siempre se puede seguir jugando"
    if not os.path.exists(HW): return
    from almacen import quita; lam=open('build/lamina.bin','rb').read(); po=open('build/golpe.po','rb').read(); otro='build/t/otro.po'; open(otro,'wb').write(po[:4096*16]+bytes(143360-4096*16))
    from concurrent.futures import ThreadPoolExecutor
    def f(q):
        modo,orden,ori,bien=q; g=G(modo,emu=HW); hasta(g,'playtitle',4000); T=lambda: [g.c('run 60','btn 1 1','run 6','btn 1 0','run 60'),g.fl(3)]
        if ori is not None: g.po('origen',ori)
        assert quita(g.mem()[0x4000:0x6000])==lam,(q,'al arrancar'); T(); mu=g.mem()[0x200:g.L['__BCO_START__']]; ref=firme(g)
        if orden: g.c(orden)
        for k in range(2):
            g.c(f'key {ESC:x}','run 30','key 51'); hasta(g,'portada'); a=g.regs()[0]; hasta(g,'playtitle',400); t=(g.regs()[0]-a)/1015625; g.c('run 15'); m=g.mem(); p=quita(m[0x4000:0x6000])
            assert (p==lam)==bien and (g.pk('jugado')==0)==bien and p[-8:]==lam[-8:] and m[0x200:g.L['__BCO_START__']]==mu and t<3.6,(q,k,p==lam,g.pk('jugado'),t); T(); assert g.pk('fmode')==0 and g.pk('jugado')==255 and not codigo(g),(q,k); compara(ref,firme(g),(q,k))      # sin subir al coche: relee pisa las tablas de desplazamiento
        g.close()
    for x in ThreadPoolExecutor(2).map(f,[('floppy','',None,True),('floppy','disk rpm 2',None,True),('floppy','disk eject',None,False),('floppy','disk load '+otro,None,False),('floppy','disk blank',None,False),('floppy','disk blank cero',None,False),('block','',None,True),('block','',0,False)]): pass
@t
def portada_de_la_ciudad():
    "por cinta, al volver de jugar hay una pantalla de la ciudad al azar con el rotulo y el menu, siempre entera, y nada de lo que tiene que durar cambia"
    g=a_pie(0); g.po('origen',0); ref=None; V=set()
    for k in range(14):
        g.po('rnd',1+k*18); g.c(f'key {ESC:x}','run 30','key 51'); hasta(g,'portada'); hasta(g,'playtitle'); g.c('run 10'); m=g.mem(); p=m[0x4000:0x6000]; V.add(hash(p)); assert g.pk('jugado')==255 and sum(b!=0 for b in p)>2500,k
        assert P('JUGADORES') in linea(g,0x4000,176,0,40) and P('SEGUIR') in linea(g,0x4000,184,0,40),'menu ilegible'
        if k==3: g.c('key 47','run 20'); assert P('SE GRABARÁ SIN EL DIBUJO DE PORTADA') in linea(g,0x4000,168,0,40); g.c(f'key {ESC:x}','run 20')      # y con G se avisa
        f=fijo(g); f={n:v[:g.L['guiones']-0x3900] if n=='auxiliar' else v for n,v in f.items() if 'reposicion' not in n}; ref=ref or f; compara(ref,f,k); g.c('btn 1 1','run 6','btn 1 0','run 60'); g.fl(3)
    assert len(V)>6 and not codigo(g),len(V); g.close()
@t
def reset_en_cualquier_momento():
    "Ctrl-Reset a mitad de la carga, de un cambio de turno, de la vuelta a la portada o grabando: vuelve a arrancar y la memoria queda exacta"
    if not os.path.exists(HW): return
    import random; L=G().L; toque=['btn 1 1','run 6','btn 1 0']
    for k in range(24):
        r=random.Random(k); fl=k%2; q=k//2%5; c=lambda a,b=0: f'cyc {r.randrange(b,a)}'; o=['until 6000 2500']
        if q==0: o=[c(11000000,2000000 if fl else 400000)]              # antes, la ROM aun esta con el sector de arranque
        elif q==1: o+=['run 200',*toque,c(900000)]
        elif q==2: o+=['run 200',*toque,'run 60',f'poke {L["nx"]:x} d6',f'poke {L["nx"]+1:x} 0','run 8',*toque,c(2000000)]
        elif q==3: o+=['run 200',*toque,'run 60','key 1b','run 30','key 51',c(2500000)]
        else: o=o if fl else o+['run 200','disk blank','key 47','run 60','key 47',c(30000000),'disk eject']
        s=hw('build/golpe.po','floppy' if fl else 'block',[*o,'reset','cyc 200000','until 6000 2500','cmpmem 6000 build/nucleo.bin','cmpmem d000 build/lcprep.bin','run 250',*toque,'run 120','regs'])
        assert s.count('IGUAL')==2 and 'dead=0' in s and int(s.split('flips=')[1].split()[0])>15,(k,s[-300:])
@t
def reset_por_cinta():
    "si el juego vino por cinta, Ctrl-Reset en cualquier momento (portada, calle, coche, cambios de turno, grabando) vuelve a la portada sin cargar otra vez, con la lamina si aun no se ha jugado, la partida guardada y la memoria exacta; y se puede jugar, conducir y grabar"
    if not os.path.exists(HW): return
    import random; from almacen import quita; from concurrent.futures import ThreadPoolExecutor
    lam=open('build/lamina.bin','rb').read()
    def nuevo():      # como si lo hubiera traido la cinta: sin tarjeta de origen
        g=G(emu=HW); hasta(g,'start',2500); g.po('origen',0); hasta(g,'playtitle',4000); return g
    def baja(g): g.joy(127,0); g.fl(40); g.joy(); g.po('sig',0); zona(g,1); g.c('btn 1 1'); hasta(g,'devuelc'); g.c('btn 1 0')
    g=nuevo(); g.c('run 30'); foto(g,libre(0)); arranca(g); ref=firme(g); coche(g); refc=firme(g); baja(g); t0=g.regs()[0]; hasta(g,'ftables'); t0=g.regs()[0]-t0; g.close()      # t0: lo que tarda en volver el turno de a pie
    def f(k):
        r=random.Random(k); q=k%8; c=lambda b,a=0: g.c(f'cyc {r.randrange(a,b)}') or 1; g=nuevo(); jug=True; foto_=q>1
        if q==0: c(3000000); jug=False                                            # en la portada
        elif q==1: g.c('disk blank','run 20','key 47','run 30','key 47'); c(30000000); jug=False    # grabando
        else:
            g.c('run 20'); foto(g,libre(0)); g.c('btn 1 1','run 6','btn 1 0')
            if q==2: c(1200000)                                                   # empezando
            else:
                g.c('run 60'); g.fl(3)
                if q==3: g.joy(r.choice((0,127,255)),r.choice((0,127,255))); c(4000000); g.joy()   # en la calle
                elif q==4: g.po2('nx',2*fichas()[0][10]); g.fl(2); g.c('btn 1 1','run 10','btn 1 0'); c(2600000)    # subiendo al coche
                elif q==5: coche(g); g.joy(r.choice((60,127,200)),0); c(5000000); g.joy()          # conduciendo
                elif q==6: coche(g); baja(g); c(2600000) if r.random()<.5 else c(t0,t0-30000)      # bajando, y justo cuando lo que llega tapa la copia
                else: r.random()<.5 and coche(g); g.c('key 1b','run 30','key 51'); c(1500000)     # volviendo a la portada
        for v in range(1+k%3):
            g.c('reset','disk eject'); hasta(g,'playtitle',400); g.c('run 15'); m=g.mem(); p=m[0x4000:0x6000]; jug=jug and g.pk('jugado')!=0
            assert m[0x3F4]==m[0x3F3]^0xA5 and (quita(p)==lam)==(not jug),(k,v,'portada',jug); assert P('JUGADORES') in linea(g,0x4000,176,0,40) and (P('SEGUIR') in linea(g,0x4000,184,0,40))==foto_,(k,v,'menu')
        if not foto_: foto(g,libre(0))
        arranca(g); assert g.pk('fmode')==0 and not codigo(g),(k,codigo(g)[:4]); compara(ref,firme(g),k); coche(g); compara(refc,firme(g),(k,'coche'))
        if k%8 in (1,5):      # y grabar despues sale bien
            g.c('reset'); hasta(g,'playtitle',400); d=f'build/t/reset{k}.po'; g.c('disk blank','run 20','key 47','run 60','key 47','run 2900','disk save '+d); o=''
            while 'sectores' not in o: o=g.rd()
            x=disco(d,True); assert '560/560' in o and not x,(k,o,len(x),x[:3])
        g.close()
    with ThreadPoolExecutor(2) as x: list(x.map(f,range(int(os.environ.get('N',32)))))
@t
def encendido_al_azar():
    "arranca con cualquier contenido de RAM y de la pila al encender, con la ROM real, desde disquete y como A2Pico"
    if not os.path.exists(HW): return
    from concurrent.futures import ThreadPoolExecutor
    def f(k):
        ram=['00','ff','dram'][k] if k<3 else f'rnd{k}'
        o=subprocess.run([HW,'build/golpe.po','floppy' if k%3 else 'block','--ram',ram,'--semilla',str(k)],input='until 6000 2500\ncmpmem 6000 build/nucleo.bin\ncmpmem d000 build/lcprep.bin\nrun 200\nregs\n',capture_output=True,text=True,timeout=100).stdout
        return None if o.startswith('hit') and o.count('IGUAL')==2 and 'dead=0' in o else (ram,o[-160:])
    with ThreadPoolExecutor(3) as ex: mal=[r for r in ex.map(f,range(60)) if r]
    assert not mal,(len(mal),mal[0])
# --- musica de fondo ---
def suena(g,campos=60):   # chasquidos del altavoz en ese tiempo
    g.c('wav0',f'cyc {campos*20280}'); g.c('clics build/t/s%d.cl'%id(g)); g.regs(); return sum(1 for _ in open('build/t/s%d.cl'%id(g)))
CLUB=11
def al_club(g): otra(g,CLUB)
def bucle(g):   # R: en bucle, como hace falta para medir la musica sin que se acabe la frase
    if not g.pk('mbuc'): g.tap(ord('R'))
    assert g.pk('mbuc')==1 and g.pk('moff')==0 and g.pk('mcal')==0; return g
def nota(g,campos=90):   # suena alguna nota de la melodia
    for _ in range(campos//2):
        if g.pk('mns')==0x80: return True
        g.c('run 2')
    return False
def calla(g,tope=420):   # campos que tarda en acabar la frase que suena
    g.c(f'until {g.L["musfr"]:x} 60'); g.rd(); a=g.regs()[0]
    while not g.pk('mcal'):
        g.c('run 5'); assert (g.regs()[0]-a)/20280<tope,'la frase no se acaba'
    return (g.regs()[0]-a)/20280
@t
def musica_una_frase():
    "lo normal: al llegar a cada sitio suena una frase entera de su cancion y se calla; en el siguiente suena la que viene detras; quedarse no la repite"
    import music
    g=a_pie(0); vacia(g); assert g.pk('mbuc')==0 and g.pk('moff')==0; F={a:(b,n) for a,b,n in music.frases(0)}; assert len(F)>2; de=0
    for v,k in enumerate((3,16,24,1,0,3,16)):
        d=calla(g); a,n=F[de]; assert g.pk('mst')==a,('no es la frase que toca',v,de,g.pk('mst'),F)
        assert d<=(n+1)*music.CAMPOS[0]+6,(d,n); g.po('mtmr',0); g.fl(3); assert suena(g,150)==0 and g.pk('mst')==a,'no se calla'; de=a
        otra(g,k); assert g.pk('mcal')==0 and suena(g,30)>20,('no suena al llegar',k)
    otra(g,CLUB); assert g.pk('mtrk')==2 and suena(g,30)>20; calla(g); assert g.pk('mst') in [b for _,b,_ in music.frases(2)] and suena(g,60)==0
    otra(g,0); coche(g); assert g.pk('mtrk')==1 and g.pk('mcal')==0 and nota(g),'al volante no suena nada'; calla(g); g.joy(127,0); g.fl(20); assert g.pk('mson')<128 and suena(g,30)>0 and not nota(g),'al volante, acabada la frase, el motor'
    d=g.pk('dis'); g.po('seg',5); n=0      # y en cada barrio, la frase siguiente
    while g.pk('dis')==d: assert g.pk('mcal'),(n,'suena antes de tiempo'); [g.po(g.L['ok']+i,0) for i in range(8)]; g.po('px',0); g.po('sig',0); g.po('spd',44); g.fl(1); n+=1; assert n<400,g.pk('seg')
    assert g.pk('mcal')==0 and nota(g),'en el barrio nuevo no suena nada'; calla(g); g.po('spd',0); g.po('kgas',0); g.joy(); g.po('gunt',0); g.btn(); hasta(g,'fmain',400); assert g.pk('mcal')==0 and nota(g),'al bajar no suena nada'; g.close()
    for que in ('caer','detenido'):
        g=a_pie(1) if que=='caer' else sube(); calla(g)
        if que=='caer': guardia(g,g.w('nx')+60); g.po('hp',1)
        else: g.po('busted',1)
        hasta(g,'mentra',900); g.c('run 60'); g.fl(3)
        assert g.pk('mcal')==0 and nota(g),(que,'no suena nada al volver a empezar'); g.close()
@t
def musica_no_para():
    "con la musica puesta el juego no se detiene ni un instante, en la calle, en el club y en coche"
    for sitio in ('calle','club','coche'):
        for dos in (False,True):
            if sitio=='coche' and dos: continue
            g=a_pie(0,two=dos)
            if sitio=='club': al_club(g)
            if sitio=='coche': coche(g)
            if sitio!='coche': g.po('gon',0); g.po('grsp',255)
            bucle(g); g.joy(127,0) if sitio=='coche' else g.joy(255); g.fl(20); assert g.pk('moff')==0 and suena(g,30)>30; c=[]; g.po2('nx',120) if sitio!='coche' else 0
            for i in range(120):
                if i%40==20 and sitio!='coche': g.joy(0 if i%80<40 else 255)
                g.fl(1); c.append(g.regs()[0])
            d=[(b-a)/20280 for a,b in zip(c,c[1:])]; assert max(d)<(9 if sitio=='coche' else 3.5),(sitio,dos,max(d)); con=(c[-1]-c[0])/119
            if sitio!='coche': assert con<(40700 if not dos else 41800),(sitio,dos,con)
            g.close()
@t
def musica_tecla_m():
    "M calla la musica en cualquier momento, sin parar, y se recuerda al cambiar de sitio; otra vez M vuelve a lo normal, y R la pone en bucle aunque este quitada"
    g=a_pie(0); g.fl(3); assert suena(g)>100
    def letrero(n): g.po('mtmr',0); g.po('mavt',0); g.po('chs',0); g.fl(3); assert g.pk('curm')==MRADIO+n,('el letrero no dice la verdad',n,g.pk('curm')-MRADIO)
    g.tap(ord('M')); g.fl(2); assert g.pk('moff')==1 and suena(g)==0; letrero(0); g.fl(3); g.tap(ord('M')); letrero(1); g.tap(ord('R')); letrero(4); g.tap(ord('M')); letrero(0)
    al_club(g); assert suena(g)==0,'vuelve sola al cambiar de sitio'; otra(g,0)
    coche(g); assert g.pk('fmode')==1 and g.pk('moff')==1 and g.pk('mson')<128
    g.tap(ord('m')); g.fl(2); assert g.pk('moff')==0 and g.pk('mbuc')==0 and suena(g)>100; f=g.regs()[1]; g.c('run 100'); assert g.regs()[1]>f+10
    g.tap(ord('M')); g.fl(1); assert g.pk('moff')==1; g.po('spd',0); g.po('kgas',0); g.po('gunt',0); g.btn(); g.fl(3); assert g.pk('fmode')==0 and g.pk('moff')==1 and suena(g)==0
    g.tap(ord('M')); g.fl(1); assert g.pk('moff')==0 and suena(g)>100; calla(g); assert suena(g)==0
    g.tap(ord('M')); g.tap(ord('R')); g.fl(1); assert (g.pk('moff'),g.pk('mbuc'),g.pk('mtrk'))==(0,1,0) and suena(g)>100
    g.tap(ord('M')); g.fl(6); g.tap(ord('M')); g.fl(1); assert (g.pk('moff'),g.pk('mbuc'))==(0,0),'M no quita el bucle'      # (dos toques de la misma tecla en menos de 4 fotogramas son un rebote: kbd); g.close()
@t
def musica_tecla_r():
    "R pone en bucle la cancion del sitio; otra vez R, la siguiente. Sin parar el juego, cada sitio recuerda la suya, el bucle sigue al cambiar de sitio y sale el nombre unos segundos"
    g=a_pie(0); assert g.pk('mtrk')==0,'en la calle, Flower'; base=g.pk('emis',3); assert base==[0,1,2]; calla(g); assert suena(g,30)==0
    for k in (0,1,2,0,1):
        f=g.regs()[1]; g.tap(ord('R')); assert g.regs()[1]-f<=4; g.fl(2); assert g.pk('mbuc')==1 and g.pk('mtrk')==k and suena(g,30)>30; g.po('mtmr',0); g.fl(2); assert g.pk('curm')==MRADIO+4+k,(k,g.pk('curm'))
    g.fl(80); assert g.pk('curm')!=MRADIO+5,'el letrero no se quita'
    al_club(g); assert g.pk('mtrk')==2 and g.pk('mbuc')==1,'en el club, EOO'
    otra(g,3); assert g.pk('mtrk')==1; g.tap(ord('R')); g.tap(ord('R')); assert g.pk('mtrk')==0
    otra(g,0); coche(g); assert g.pk('mtrk')==1 and g.pk('mbuc')==1,'al volante, Amanece'; g.tap(ord('r')); g.fl(1); assert g.pk('mtrk')==2 and g.pk('fmode')==1; g.close()
@t
def musica_sin_huecos():
    "en bucle, tres minutos seguidos: ni un silencio de mas de 0,8 s, a pie y en coche (entre vueltas toca el bajo solo)"
    for em in (0,1,2,'coche'):
        g=a_pie(0)
        if em=='coche': coche(g); bucle(g)
        else: [g.tap(ord('R')) for _ in range(em+1)]; assert g.pk('mtrk')==em
        g.po('gon',0) if em!='coche' else 0; g.c('wav0'); a=g.regs()[0]; b=0
        for i in range(30): g.c('run 300'); g.po('hits',0); g.po('grsp',255) if em!='coche' else [g.po(n,0) for n in ('sig','pst','tdet')]     # (en el coche, que no lleguen a detenerte)
        f='build/t/hue%s.cl'%em; g.c('clics '+f); z=g.regs()[0]; c=[a]+[int(x) for x in open(f)]+[z]; d=max(y-x for x,y in zip(c,c[1:]))/1015625; assert z-a>170*1015625 and d<.8,(em,d); g.close()
@t
def musica_letrero():
    "el letrero de la radio espera a que se haya leido el objetivo y no tapa avisos ni la charla; pedido con R sale tambien delante de un coche, y la oferta vuelve despues"
    N=MRADIO+7; g=a_pie(0); otra(g,CLUB); g.po2('nx',80); g.po('chs',0); v=[]
    for _ in range(420): g.po('mtmr',0); g.fl(1); g.po('grsp',255); v.append(g.pk('curm'))
    R=MRADIO+3; assert v[0]>=0xF0 and R in v and v.index(R)>20 and 40<v.count(R)<120 and v[-1]>=0xF0,v
    for q in ('mavt','chs'):
        g.po('mtmr',0); g.po('mavt',0); g.po('chs',0); g.po(q,40 if q=='mavt' else 1); g.tap(ord('R')); g.fl(1); assert not MRADIO<=g.pk('curm')<N,(q,g.pk('curm')); g.po(q,0)
    g.close(); g=a_pie(0); g.po('mtmr',0); g.po2('nx',2*fichas()[0][10]); g.fl(6); b=g.pk('curm'); assert b>=0xF0 and b!=0xF0,b; g.tap(ord('R')); g.fl(2); assert MRADIO<=g.pk('curm')<N,(b,g.pk('curm')); n=next((i for i in range(200) if (g.fl(1),g.pk('curm')==b)[1]),None); assert n is not None and n>10,('la oferta no vuelve',b,g.pk('curm')); g.close()
def en_portada(g,k):   # pulsa la tecla k en la portada y deja un segundo
    g.c(f'key {ord(k):x}','run 50')
@t
def musica_portada():
    "en la portada M calla y vuelve a poner la musica, R la pone aunque este quitada, y si se empieza callada la partida empieza callada"
    for dos in (False,True):
        g=G(); hasta(g,'playtitle',3000); g.c('run 60'); assert suena(g)>100
        en_portada(g,'M'); assert g.pk('moff')==1 and suena(g)==0; en_portada(g,'M'); assert g.pk('moff')==0 and suena(g)>100
        en_portada(g,'M'); en_portada(g,'R'); assert g.pk('moff')==0 and suena(g)>100; en_portada(g,'m'); assert g.pk('moff')==1
        g.c('key 32','run 30') if dos else 0; g.c('btn 1 1','run 6','btn 1 0','run 60'); g.fl(20); assert g.pk('fmode')==0 and g.pk('np')==dos and g.pk('moff')==1 and suena(g)==0,(g.pk('np'),g.pk('moff'))
        g.tap(ord('M')); g.fl(1); assert g.pk('moff')==0 and suena(g)>100; g.close()
    if not os.path.exists(HW): return
    g=G(emu=HW); g.c('run 400',f'hold {ord("M"):x}'); v=[]      # con la repeticion del teclado de verdad: mantenida, una sola vez
    for _ in range(12): g.c('run 10'); v.append(g.pk('moff'))
    g.c('hold 0','run 30'); assert g.pk('moff')==1 and sum(a!=b for a,b in zip([0]+v,v+[1]))==1,v; g.close()
@t
def musica_sale_del_bucle():
    "si se deja un sitio en bucle y a medias del bajo solo, y luego se quita el bucle, al volver suena la melodia"
    g=a_pie(0); vacia(g); bucle(g); g.po('mpau',1); g.po('mst',44); al_club(g); g.tap(ord('M')); g.fl(6); g.tap(ord('M')); assert (g.pk('mbuc'),g.pk('moff'))==(0,0)
    otra(g,0); assert g.pk('mtrk')==0 and g.pk('mpau')==0; v=set()
    for _ in range(60): g.c('run 2'); v.add(g.pk('mns'))
    assert 0x80 in v,v; g.close()
@t
def creditos_principio():
    "los creditos del principio esperan unos 5 s cuando el juego arranca de golpe, y una tecla los quita"
    def tarda(**k): g=G(**k); hasta(g,'playtitle',3000); c=g.regs()[0]/1015625; g.close(); return c
    a,b=tarda(creditos=True),tarda(); assert 4<a-b<7,(a,b)
@t
def palanca_y_sonidos():
    "disparar no cambia lo que se lee de la palanca: se sigue corriendo y frenando con ella a medio recorrido"
    for v,u,op in ((215,176,1),(212,200,1),(60,80,0)):
        g=a_pie(0); al_club(g); g.joy(v,v); r=[]
        for i in range(40): g.po2('nx',100); g.po('pis',60); g.c(f'btn 0 {i&1}'); g.fl(1); r+=g.pk('rjx',2)
        r=r[4:]; assert min(r)>=u if op else max(r)<u,(v,min(r),max(r)); g.close()
@t
def musica_botones():
    "ningun boton, palanca ni tecla de juego corta la musica"
    for sitio in ('calle','coche'):
        g=a_pie(0); 
        if sitio=='coche': coche(g)
        else: g.po('gon',0); g.po('grsp',255)
        bucle(g); g.fl(3); c0=g.regs()[0]; g.c(f'traza {g.L["mst"]:x}')
        for i in range(30):
            if sitio=='calle': g.po2('nx',120); g.po('hp',6); g.po('pis',30)
            else: g.po('spd',30); g.po('crash',0); g.po('hits',0); g.po('busted',0)
            g.c(f'btn 0 {i&1}'); g.c(f'btn 1 {i>>1&1}') if sitio=='calle' else None; g.joy((0,127,255)[i%3],(127,0,255)[i//3%3]); g.c(f'hold {(0x20,0x15,0x0B,0x44,0x5A,8)[i%6]:x}'); g.fl(3)
        g.c('btn 0 0','btn 1 0','hold 0'); g.joy(); g.fl(3); assert g.pk('fmode')==(sitio=='coche') and g.pk('moff')==0
        c1=g.regs()[0]; g.c('dumptraza build/t/bot_%s.tr'%sitio); g.regs(); p=[int(l.split()[0]) for l in open('build/t/bot_%s.tr'%sitio)]
        d=[(b-a)/20280 for a,b in zip(p,p[1:])]; q=(12,8)[sitio=='coche']; assert len(d)>8 and all(abs(x-q)<2.5 for x in d),(sitio,d); assert suena(g)>60; g.close()
@t
def musica_compas_y_afinacion():
    "medida sobre el altavoz con el juego en marcha: afinada, con su energia en la nota y al compas, con 1 y 2 jugadores"
    import afina
    for q,fps,c,e,p,pd in (('calle_corre',24.9,10,.85,239.6,2),('calle_corre_2',24.6,12,.75,239.6,4),('club_guardia',24.5,18,.75,294.6,18),('club_corre_2',24.3,20,.7,294.6,18),('coche',9,25,.6,159.7,12)):
        r=afina.graba(q,8,wav=False,habla=False); assert r and r['notas']>=r['total']-1,(q,r); assert r['fps']>fps and abs(r['cents'])<c and r['energia']>e and abs(r['paso']/p-1)<.03 and r['desv']<pd,(q,{k:round(float(v),2) for k,v in r.items()})
@t
def musica_en_los_cambios():
    "en bucle, una carga (otra pantalla, subir al coche, bajar) es una pausa y nada mas: suena enseguida la misma nota, por donde iba, y no se pierde ningun paso de la partitura"
    def oye(g): return g.pk('mtrk'),g.pk('mst'),g.pk('mcnt'),g.pk('mns')&0x82,g.pk('mni')
    for d in (3,16,24,1):
        g=a_pie(0); vacia(g); bucle(g); g.fl(8)
        while not g.pk('mns') or g.pk('mcnt')<4: g.fl(1)
        a=oye(g); g.po('chg',d); hasta(g,'loadscene'); b=oye(g); hasta(g,'fmain',400); g.c('run 2'); c=oye(g); assert g.pk('scn')==d and a[0]==b[0]==c[0] and b[1]==c[1] and b[2]-3<=c[2]<=b[2] and b[3:]==c[3:],(d,a,b,c); assert suena(g,3)>3; g.close()
@t
def cada_emisora_sigue():
    "en bucle, al subir al coche, bajar y entrar en el club cambia la emisora, pero cada una sigue por la nota en la que se quedo"
    def oye(g): return g.pk('mtrk'),g.pk('mst'),g.pk('mcnt'),g.pk('mvue'),g.pk('mpau'),g.pk('mni'),g.pk('mnf')
    g=a_pie(0); vacia(g); bucle(g); g.fl(150); v={}
    def cambia(que,lista):
        que(); hasta(g,'mguar',400); a=oye(g); hasta(g,lista,900); g.c('cyc 60'); b=oye(g); assert a[0]!=b[0]; v[a[0]]=a
        if b[0] in v: w=v[b[0]]; assert b[1]==w[1] and b[3:]==w[3:] and w[2]-3<=b[2]<=w[2],('no sigue por donde iba',w,b)
        return b
    def subir(): x=g.pk('escd',48)[10]; g.po2('nx',2*x); g.po('ny',148); g.po('ngr',1); g.fl(2); g.c('btn 1 1','run 8','btn 1 0')
    def bajar(): g.po('spd',0); g.c('btn 1 1','run 10','btn 1 0')
    for _ in range(3):
        cambia(subir,'main'); g.fl(90); g.joy(); g.po('spd',0); g.fl(3); cambia(bajar,'fmain'); vacia(g); g.fl(60)
    assert set(v)=={0,1} and v[0][1]!=0,v; g.close()
@t
def musica_efectos():
    "un disparo y un salto se oyen por encima de la musica y esta sigue sin perder el compas"
    g=a_pie(0); al_club(g); bucle(g); g.fl(4); g.c(f'traza {g.L["mson"]:x}'); g.btn(0,2); g.fl(12); g.c('dumptraza build/t/efe.tr'); g.regs(); v=[int(l.split()[2]) for l in open('build/t/efe.tr')]
    assert 0xC0 in v and v[-1] in (0,0x80) and g.pk('efn')==0,v[:9]
    g.c(f'traza {g.L["mst"]:x}')
    for i in range(12): g.po('pis',20); g.btn(0,2); g.joy(127,0); g.fl(2); g.joy(); g.fl(6)
    g.c('dumptraza build/t/efe.tr'); g.regs(); p=[int(l.split()[0]) for l in open('build/t/efe.tr')]; m=(p[-1]-p[0])/(len(p)-1)/20280; assert abs(m/14.75-1)<.03,m; g.close()
@t
def efectos_del_combate():
    "los once efectos suenan, son distintos entre si, tapan la nota solo mientras duran y la musica no pierde el compas"
    g=a_pie(0); al_club(g); bucle(g); g.fl(6); v={}; g.c(f'traza {g.L["mst"]:x}')
    for n in range(1,12):
        g.po('sfx',n); q=[]; g.po('grsp',255)
        while g.pk('sfx'): g.c('cyc 2000')
        assert g.pk('efn'),('no empieza',n)
        for k in range(24):
            q.append((g.pk('mson'),g.pk('mpi')))
            if g.pk('efn')==0: break
            g.c('run 1')
        assert 1<=len(q)<=23 and g.pk('mson') in (0,1,2,0x80),(n,q); v[n]=tuple(q[:-1]); g.fl(8)
    assert len(set(v.values()))==11 and min(len(x) for x in v.values())>=2,{n:len(x) for n,x in v.items()}
    f=f'build/t/efc{id(g)}.tr'; g.c('dumptraza '+f); g.regs(); p=[int(l.split()[0]) for l in open(f)]; m=(p[-1]-p[0])/(len(p)-1)/20280; assert abs(m/14.75-1)<.03,m
    g.po('sfx',8); g.fl(1); a=g.pk('efp',2); g.joy(127,0); g.fl(1); g.joy(); g.fl(1); assert g.pk('ngr')==0 and g.pk('efn') and (g.pk('efp')-a[0])%256<10,'el salto tapa el aviso'; g.close()
@t
def musica_quitada_motor():
    "con la musica quitada se oye el motor, mas agudo cuanto mas deprisa; a pie, silencio"
    g=a_pie(0); coche(g); g.tap(ord('M')); g.joy(); n=[]
    for v in (12,30,48): g.po('spd',v); g.po('kgas',0); g.joy(127,0 if v==48 else 127); g.fl(2); g.po('spd',v); n.append(suena(g,12))
    assert 0<n[0]<n[2],n; g.close()
def corre(f):
    try: f(); return f,None
    except Exception as e: return f,f'{type(e).__name__} {str(e)[:300]}'
def main():   # cada prueba lleva su propio emulador: seis a la vez (o las que diga J)
    from concurrent.futures import ThreadPoolExecutor
    bad=0; q=[f for i,f in enumerate(T) if len(sys.argv)<2 or any(a in f.__name__ or a.count('-')==1 and a.replace('-','').isdigit() and int(a.split('-')[0])<=i<int(a.split('-')[1]) for a in sys.argv[1:])]
    if not q: sys.exit('ninguna prueba se llama asi')
    with ThreadPoolExecutor(int(os.environ.get('J',6))) as ex:
        for f,e in ex.map(corre,q):
            bad+=e is not None; print('  ok   ' if e is None else '  FALLO',f.__name__,'-',f.__doc__,*(['\n        '+e] if e else [])); sys.stdout.flush()
    print('TODO CORRECTO' if not bad else f'{bad} FALLOS'); sys.exit(bad>0)
if __name__=='__main__':
    import pruebas_carretera,pruebas_musica_coche; T+=pruebas_carretera.T+pruebas_musica_coche.T
    main()
