# Dibuja las escenas EN EL EMULADOR con el codigo de verdad (src/escenas.s) y monta laminas PNG ampliadas x2.
# Uso: ver_escenas.py [PANTALLA...] [--hora noche|tarde|dia|todas] [--marcas] [--limpia] [--suelta] [-o fichero.png]
#   sin nombres: todas las que haya.   --hora: por defecto, todas en las calles y una en los interiores
#   --marcas: anade el personaje, los puestos, las puertas y las plataformas y huecos de la ficha
#   --limpia: solo la escena, sin personaje.   Sin ninguna de las dos: la escena con el personaje de pie
#   --suelta: ademas, un PNG x2 por pantalla en build/esc/   -v: tamanos detallados
# Deja las laminas en build/esc/lamina*.png (6 dibujos por lamina) y escribe ciclos, bytes y fallos de cada una.
import sys,os,subprocess,argparse,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw
import escenas as E, font
os.chdir(E.RAIZ); HORAS=['noche','tarde','dia']; CPS=1015625
def emulador():     # tools/emu.c con ordenes de prueba: cargar ficheros, saltar, leer en bruto y mapa de escrituras
    s=open('tools/emu.c').read()
    for a,b in (("static void wr(u16 a,u8 v){","static u8 wm[2][0x10000];\nstatic void wr(u16 a,u8 v){ wm[(a>=0x200&&a<0xC000)?ramwrt:0][a]=1;"),
        ('    else if(!strncmp(l,"regs",4))','''    else if(sscanf(l,"carga %d %x %255s",&k,&n,a)==3){ FILE*g=fopen(a,"rb"); if(g){ int z=fread(ram[k]+n,1,0x10000-n,g); (void)z; fclose(g); } }
    else if(sscanf(l,"pokeaux %x %x",&n,&m)==2) ram[1][n]=m;
    else if(sscanf(l,"empieza %x",&n)==1){ PC=n; S=0xFF; dead=0; lcread=1; ramrd=ramwrt=altzp=0; }
    else if(sscanf(l,"bin %d %x %d",&k,&n,&m)==3) fwrite(ram[k]+n,1,m,stdout);
    else if(!strncmp(l,"wclr",4)) memset(wm,0,sizeof wm);
    else if(!strncmp(l,"wmap",4)) fwrite(wm,1,sizeof wm,stdout);
    else if(sscanf(l,"ensucia %x",&n)==1) memset(ram[1]+0x2000,n,0x1900);
    else if(!strncmp(l,"regs",4))''')):
        assert s.count(a)==1,('tools/emu.c ha cambiado',a); s=s.replace(a,b)
    f='build/tools/emu_e.c'; os.makedirs('build/tools',exist_ok=True)
    if not os.path.exists('build/tools/emu_e') or not os.path.exists(f) or open(f).read()!=s:
        open(f,'w').write(s); subprocess.check_call(['clang','-O2','-w','-o','build/tools/emu_e',f])
class Apple:
    "un Apple con el compositor cargado: dibuja(pantalla, hora) -> imagen, ficha, ciclos, fallos"
    def __init__(s,C):
        os.makedirs('build/esc',exist_ok=True); emulador(); s.C=C; E.emite(C,'build/esc/escenas_datos.inc',[C.esc[0].id])   # en memoria, solo el guion que se dibuja: caben todos los que se escriban
        open('build/esc/fuente.bin','wb').write(bytes(v for ch in font.ORDER for v in [sum(b<<(k+1) for k,b in enumerate(q)) for q in font.rows(ch if ch in font.F else ' ')]+[0]))
        subprocess.check_call('ca65 -g -I build/esc -I build --bin-include-dir build/esc -I src -o build/esc/solo.o src/escsolo.s && ld65 -C src/escsolo.cfg -Ln build/esc/solo.lbl build/esc/solo.o',shell=True)
        s.L={l.split()[2][1:]:int(l.split()[1],16) for l in open('build/esc/solo.lbl')}
        if not os.path.exists('build/golpe.po'): open('build/esc/vacio.po','wb').write(bytes(143360))
        s.p=subprocess.Popen(['build/tools/emu_e','build/golpe.po' if os.path.exists('build/golpe.po') else 'build/esc/vacio.po','block'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        for k,a,f in ((0,0x6000,'main'),(0,0xE000,'lc'),(1,0x3900,'aux')): s.c(f'carga {k} {a:x} build/esc/{f}.bin')
        s.motor=s.L['escfin']-0x3900+os.path.getsize('build/esc/lc.bin'); s.fijo=os.path.getsize('build/esc/aux.bin')-len(E.lista(C,[C.esc[0].id]))
    def c(s,x): s.p.stdin.write((x+'\n').encode())
    def linea(s): s.p.stdin.flush(); return s.p.stdout.readline().decode(errors='replace')
    def bin(s,b,a,n): s.c(f'bin {b} {a:x} {n}'); s.p.stdin.flush(); return s.p.stdout.read(n)
    def cic(s): s.c('regs'); l=s.linea(); assert 'cyc=' in l,l; return int(l.split('cyc=')[1].split()[0])
    def lista(s,b):
        'cambia la lista de guiones, como hara el juego al cambiar de distrito'
        for i,v in enumerate(b): s.c(f'pokeaux {s.L["guiones"]+i:x} {v:x}')
    def dibuja(s,n,h,pon=True):
        "dibuja dos veces, sobre dos fondos sucios distintos: lo que cambie es que nadie lo pinta"
        if pon: s.lista(E.lista(s.C,[E.IDS[n]]))
        a,g,t,m=s._dibuja(n,h,0xAA); b=s._dibuja(n,h,0xD5)[0]; q=np.argwhere(a!=b)
        if len(q): m.append(f'sin pintar {len(q)} puntos: x {q[:,1].min()}-{q[:,1].max()}, y {q[:,0].min()}-{q[:,0].max()}')
        return a,g,t,m
    def _dibuja(s,n,h,sucio=0xAA):
        L=s.L; s.c(f'ensucia {sucio:x}'); s.c(f'poke {L["hesc"]+1:x} {n:x}'); s.c(f'poke {L["hhor"]+1:x} {h:x}'); s.c('wclr'); s.c(f'empieza {L["solo"]:x}'); a=s.cic(); s.c(f'until {L["sofin"]:x} 150'); r=s.linea(); mal=[]
        if r.strip()!='hit': raise RuntimeError(f'el compositor no acaba en {E.IDS[n]}: {r.strip()} {s.linea() if "BRK" in r or "ILEGAL" in r else ""}')
        t=s.cic()-a; s.c('wmap'); s.p.stdin.flush(); w=np.frombuffer(s.p.stdout.read(0x20000),np.uint8).reshape(2,-1); ok=np.zeros((2,0x10000),bool)
        ok[0,:0x200]=1; ok[0,0xC000:0xC100]=1; ok[0,L['escd']:L['escd']+48]=1; ok[1,0x200:0x800]=1; ok[1,0x2000:0x3900]=1; ok[1,L['compon']:L['escfin']]=1
        b=np.argwhere((w>0)&~ok)
        if len(b): mal.append('escribe fuera de sitio: '+' '.join(f'{x}:{y:04X}' for x,y in b[:6]))
        z=s.bin(0,0,256)
        if any(z[i]!=(i if i else 1) for i in range(256)): mal.append('no devuelve la pagina cero')
        d=s.bin(1,0x2000,6400)
        if any(v&128 for v in d): mal.append('deja el bit 7 puesto en %d bytes'%sum(v>>7 for v in d))
        g=[*s.bin(0,L['escd'],48)]; e=E.IDS[n]
        if e in E.Escena.todas and g!=E.Escena.todas[e].ficha(): mal.append(f'ficha distinta: {g} en vez de {E.Escena.todas[e].ficha()}')
        a=np.unpackbits(np.frombuffer(d,np.uint8).reshape(160,40,1),axis=2,bitorder='little')[:,:,:7].reshape(160,280)
        return a,g,t,mal
    def cierra(s): s.p.kill()
def monigote(a,x,y,f=8,izq=False,contorno=True):   # como lo dibuja src/render.s
    import sprites
    s=sprites.FR[f]; m=sprites.mask(s)
    ys,xs=np.where(m); y1=ys.max()
    for yy,xx in zip(ys,xs):
        px=x+(21-xx if izq else xx-21); py=y-y1+yy
        if 0<=px<280 and 0<=py<160: a[py,px]=s[yy,xx]==1
def imagen(a,g=None,modo='gente',x=None):
    a=a.copy()
    if modo!='limpia':
        x=x or next((q for q in (60,130,200,96,170,240) if all(abs(q-2*v)>20 for v in (g[4],g[7])) and not any(2*g[i]-24<q<2*g[i+1]+24 for i in (12,14) if g[i+1]) and (not g[10] or abs(q-2*g[10])>66)),60); monigote(a,x,148)
        if modo=='marcas':
            for i in range(3):
                if g[34+2*i]: monigote(a,2*g[34+2*i],g[35+2*i],16,True)
    im=Image.fromarray((a*255).astype(np.uint8)).resize((560,320),0).convert('RGB')
    if modo=='marcas':
        d=ImageDraw.Draw(im)
        for i in range(16,34,3):
            if g[i]: d.rectangle([g[i+1]*4,g[i]*2,g[i+2]*4-1,g[i]*2+2],fill=(255,60,60))
        for i in (12,14):
            if g[i+1]: d.rectangle([g[i]*4,296,g[i+1]*4-1,319],outline=(60,160,255),width=3)
        for i in (4,7):
            if g[i+2]!=255: d.rectangle([g[i]*4-26,g[i+1]*2-84,g[i]*4+26,g[i+1]*2-1],outline=(80,255,80),width=2)
        for i in range(40,46,2):
            if g[i]: d.rectangle([g[i]*4-10,g[i+1]*2-18,g[i]*4+10,g[i+1]*2-1],outline=(255,220,0),width=3)
        if g[10]: d.rectangle([g[10]*4-104,224,g[10]*4+104,300],outline=(255,120,255),width=2)
        if g[46]: d.rectangle([g[46]*4-20,210,g[46]*4+20,296],outline=(0,255,255),width=2)
    return im
def horas(e,pide):
    if pide in HORAS: return [HORAS.index(pide)]
    return [0] if e in E.INTERIORES else [0,1,2]
def catalogo(que):
    "piezas, muebles y tramas sueltos, con su nombre, sus bytes y sus ciclos: build/esc/catalogo.png y catalogo2.png"
    E.carga(); ims=[]
    def tanda(Q,recorte):               # Q: [(nombre, funcion, bytes(C))]
        for i in range(0,len(Q),32):
            E.Escena.todas.clear(); L=[('vacio',lambda: None,lambda C: 0)]+Q[i:i+32]; esc=[]
            for j,(n,f,b) in enumerate(L):
                def g(f=f): E.rect(0,0,280,160,E.GRIS1); E.tinta(E.GRIS4); f()
                e=E.Escena(E.IDS[j],g,nombre='X'); e.reglas=lambda: None
            C=E.compila(); a=Apple(C); vacio=a.dibuja(0,0)[2]
            for j,(n,f,b) in enumerate(L[1:],1):
                im,g,t,m=a.dibuja(j,0); m=[q for q in m if 'ficha' not in q]; ims.append((f'{n}: {b(C)} bytes, {(t-vacio+500)//1000}k ciclos '+' '.join(m),imagen(im,modo='limpia').crop(recorte)))
            a.cierra()
    def lamina(f,W,H,co):
        o=Image.new('RGB',(co*W+8,(len(ims)+co-1)//co*H+8),(70,70,90)); d=ImageDraw.Draw(o)
        for j,(t,im) in enumerate(ims): x=8+j%co*W; y=18+j//co*H; o.paste(im,(x,y)); d.text((x+2,y-13),t,fill=(255,255,160))
        o.save(f); print('  ->',f,len(ims)); ims.clear()
    def pz(n,p):
        g=p.compila().g; gr=any(o[0]==0xEE for o in g.o); return n,(lambda: p(0,120) if gr else p(140,120)),lambda C: next(len(b) for q,b in zip(C.pie,C.bp) if q is p)
    tanda([pz(n,p) for n,p in E.Pieza.todas.items() if not que or n in que],(120,20,440,310)); lamina('build/esc/catalogo.png',328,308,6)
    if que: return
    tanda([(n,(lambda m=m: m(100,40,60,m.alto or 60)),lambda C,m=m: 4*len(m.f)) for n,m in E.Mueble.todos.items()],(170,60,360,220)); tanda([(n,(lambda t=t: E.rect(100,40,60,50,t)),lambda C: 8) for n,t in [(f'GRIS {i}',i) for i in range(9)]+list(E.Trama.todas.items())],(190,70,330,190)); lamina('build/esc/catalogo2.png',200,180,8)
def tiempos(id,h):
    "lo que cuesta cada orden de una pantalla, en ciclos y en bytes"
    C=E.compila(); e=E.Escena.todas[id]; a=Apple(C); b=C.be[C.esc.index(e)]; org=a.L['guiones']+2; p=6; ant=None; o0=[]
    def nom(o):
        v=o[0]
        if isinstance(v,tuple): return f'{v[0]} {getattr(v[1],"nombre",v[1])}'
        for lo,hi,n in ((0xC0,4,'rect'),(0xC4,4,'disco'),(0xC8,4,'poligono'),(0xCC,4,'dibujo'),(0xD0,8,'linea'),(0xD8,8,'polilinea'),(0xE0,8,'si')):
            if lo<=v<lo+hi: return n
        return {0xE8:'repite',0xE9:'texto',0xEA:'cielo',0xEB:'ciudad',0xEC:'mar',0xED:'semilla',0xEF:'plataforma',0xF0:'hueco',0xF1:'puerta',0xF2:'puestos'}.get(v,'coche')
    L=[]; k=0
    while k<len(e.g.o):                 # un "si" o un "repite" se mide junto con lo que gobierna
        o=e.g.o[k]; k+=1; n=len(C.cod(o)); t=nom(o)
        if o[0] in (0xE8,0xEF,0xF0): t+=' '+nom(e.g.o[k]); n+=len(C.cod(e.g.o[k])); k+=1
        elif isinstance(o[0],int) and 0xE0<=o[0]<0xE8:
            m=C.cod(o)[1]; t+=' '+'/'.join(HORAS[h] for h in range(3) if o[0]>>h&1)
            while m>0: t+=' + '+nom(e.g.o[k]); m-=len(C.cod(e.g.o[k])); n+=len(C.cod(e.g.o[k])); k+=1
        L.append((t,n))
    q=[p]
    for _,n in L: q.append(q[-1]+n)
    t=[]
    for k in q: a.lista(E.lista(C,[id])); a.c(f'pokeaux {org+k:x} 0'); t.append(a._dibuja(e.n,h)[2])
    print(f'  {"arranque":40s} {t[0]:7d} ciclos')
    for (o,n),c0,c1 in zip(L,t,t[1:]): print(f'  {o:40s} {c1-c0:7d} ciclos {n:4d} bytes')
    print(f'  {"total":40s} {t[-1]:7d} ciclos {len(b):4d} bytes'); a.cierra()
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('que',nargs='*'); ap.add_argument('--hora',default='todas'); ap.add_argument('--marcas',action='store_true'); ap.add_argument('--limpia',action='store_true'); ap.add_argument('--suelta',action='store_true'); ap.add_argument('--catalogo',action='store_true'); ap.add_argument('--tiempos',action='store_true'); ap.add_argument('-o'); ap.add_argument('-x',type=int); ap.add_argument('-v',action='store_true'); A=ap.parse_args()
    if A.catalogo: return catalogo(A.que)
    if A.tiempos: return tiempos(A.que[0],HORAS.index(A.hora) if A.hora in HORAS else 0)
    try: C=E.compila()
    except E.Mal as e: print('ESCENAS:',e); sys.exit(1)
    ap_=Apple(C); ims=[]; mal=0; tam={e.id:len(b) for e,b in zip(C.esc,C.be)}; modo='marcas' if A.marcas else 'limpia' if A.limpia else 'gente'
    for e in A.que or [e.id for e in C.esc]:
        if e not in tam: print('no esta escrita:',e); mal+=1; continue
        for h in horas(e,A.hora):
            a,g,t,m=ap_.dibuja(E.IDS.index(e),h); im=imagen(a,g,modo,A.x); ims.append((f'{e} {HORAS[h]}',im)); lento=t>.7*CPS
            print(f'  {e:6s} {HORAS[h]:6s} {t:7d} ciclos ({t/CPS:.2f} s)  {tam[e]:4d} bytes'+('  LENTA' if lento else '')+''.join('  FALLO: '+q for q in m)); mal+=len(m)+lento
            if A.suelta: im.save(f'build/esc/{e}-{HORAS[h]}.png')
    n=0
    for i in range(0,len(ims),6):
        L=ims[i:i+6]; co=min(2,len(L)); o=Image.new('RGB',(co*568+8,(len(L)+co-1)//co*342+4),(70,70,90)); d=ImageDraw.Draw(o)
        for j,(t,im) in enumerate(L): x=8+j%co*568; y=20+j//co*342; o.paste(im,(x,y)); d.text((x+2,y-14),t,fill=(255,255,160))
        n+=1; f=A.o if A.o and len(ims)<=6 else (A.o[:-4]+f'-{n}.png' if A.o else f'build/esc/lamina{n}.png'); o.save(f); print('  ->',f)
    E.resumen(C,A.v); fijo=ap_.fijo; d={k:len(E.lista(C,l.split())) for k,l in E.DISTRITOS.items()}; m=max(d,key=d.get)
    print(f'  motor {ap_.motor} bytes. Todo a la vez: {fijo+len(E.lista(C,E.IDS))} de {E.LIMITE}. Con los guiones por distritos: {fijo} fijos + {d[m]} ({m}) = {fijo+d[m]} de {E.LIMITE}'+('  NO CABE' if fijo+d[m]>E.LIMITE else '')); ap_.cierra(); sys.exit(mal>0)
if __name__=='__main__': main()
