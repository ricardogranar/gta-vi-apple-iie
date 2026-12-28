# Maneja el emulador (tools/emu.c, o tools/hw/emuhw.c con EMU=build/hw/emuhw) desde Python.
import os,re,subprocess
def turnos():      # (direccion, bytes) de cada trozo de codigo en la memoria principal: nucleo y los dos turnos
    R=lambda n: open(f'build/{n}.bin','rb').read()
    k=len(R('main')); b=(0x6000+k+255)&~255
    return {'nucleo':(0x6000,R('nucleo')[:k]),'pie':(b,R('pie')[b-0x6000-k:]),'coche':(b,R('coche')[b-0x6000-k:])}
def mutables(L): return {L[n]+i for n in ('ed1','ed2','ec1','ec2','ex1','ex2') for i in (1,2)}|{L['rephf']+1}|({L['cabe']+i for i in range(14)} if 'cabe' in L else set())      # operandos automodificables del turno de a pie, y la cabeza que lleva cada imagen de enemigo (render.s)
def cabezas(L):      # octetos de las imagenes de enemigo que cambian con su clase (render.s, cabeza)
    t=open('build/spr_assets.inc').read(); n=int(re.search(r'NCAB=(\d+)',t)[1]); return {L[a]+int(b)+i for a,b in re.findall(r'<\((im\d+)\+(\d+)\)',t) if a in L for i in range(n)}
def disco(f,jugado=False):   # en que difiere un disquete grabado con G de build/golpe.po. Tras jugar pueden cambiar los operandos de render.s, las variables del coche que hay detras de MUNDO2, lo que tapan las cajas, el relleno entre los
    a,b=(open(x,'rb').read() for x in (f,'build/golpe.po')); d=[i for i in range(len(b)) if a[i]!=b[i]] if len(a)==len(b) else [-1]     # espejos (queda codigo del coche) y la portada, si no es la lamina
    if jugado and d!=[-1]:
        import numpy as np; from almacen import nblk,quita,mini
        L={n:int(x,16) for x,n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)',open('build/main.lbl').read())}; N=nblk(); k=4096*(1+N['NNUC'])-0xD000; E=np.load('build/espejos.npz'); ok=set(range(k+L['lcini'],k+L['imcel']))|set(range(k+L['__ESPEJOS__'],k+0xF900))|set(range(k+0xF700+L['__BCO_START__'],k+0xFF00))
        for n in E.files:
            if L.get(n,0)>=L['__ESPEJOS__']: ok-=set(range(k+L[n],k+L[n]+len(E[n])))
        ok|={k+x for x in cabezas(L) if x>=0xD000}      # ftables las repone cada vez que se vuelve a pie
        ok|=set(range(k+L['__ESPEJOS__']+0x200+mini()[2],k+L['__ESPEJOS__']+0x400))
        p=4096*(4+N['NNUC']+N['NALM']); assert quita(a[p:p+8192])==a[p:p+8192] and a[p+8184:p+8192]==b[p+8184:p+8192],'portada grabada con el menu, o sin firma'
        d=[i for i in d if i not in ok and not p<=i<p+8192]
    return d
class G:
    def __init__(s,mode='block',img='build/golpe.po',emu=None,lbl='build/main.lbl',args=(),creditos=False):
        s.L={n:int(a,16) for a,n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)',open(lbl).read())}
        q=s.L["p2blk"]; s.L.update(hp2=q+13,arm2=q+14,bal2=q+15,pis2=q+16,cad2=q+17,inv2=q+18,bfl2=q+19,nx2=q,ny2=q+2,vy2=q+3,face2=q+4,hero2=q+5,ngr2=q+6,nfr2=q+7,btnp2=q+9,b0p2=q+11,dwn2=q+12)
        if 'g2blk' in s.L: s.L.update({'g2'+n[1:]:s.L['g2blk']+s.L[n]-s.L['gblk'] for n in ('gx','gy','gdir','gon','gmode','gfr','gst','ghp','gcad','gcl','gli','gld','grf','gve','gtr')})   # el otro enemigo
        s.p=subprocess.Popen([emu or os.environ.get('EMU','build/emu'),img,mode,*args],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        if creditos or mode!='block' or 'credito' not in s.L: return
        if 'hw' in os.path.basename(s.p.args[0]):      # con la ROM de verdad la tecla hay que darla despues de encender: la borra al arrancar
            s.c(f'until {s.L["credito"]:x} 600')
            while not s.rd().startswith(('hit','timeout')): pass
        s.c('key 20')      # los creditos del principio no esperan sus 5 s (credito, en turnos.s)
    def c(s,*a):
        for x in a: s.p.stdin.write(x+'\n')
        s.p.stdin.flush()
    def rd(s):
        l=s.p.stdout.readline()
        if not l or 'BRK' in l or 'ILEGAL' in l or 'DISK' in l: raise RuntimeError('emulador: '+l+s.p.stdout.readline()+s.p.stdout.readline())
        return l
    def a(s,n): return s.L[n] if isinstance(n,str) else n
    def pk(s,n,k=1): s.c(f'peek {s.a(n):x} {k}'); v=[int(x,16) for x in s.rd().split()]; return v[0] if k==1 else v
    def po(s,n,v): s.c(f'poke {s.a(n):x} {v&255:x}')
    def po2(s,n,v): s.po(n,v); s.po(s.a(n)+1,v>>8)
    def w(s,n): v=s.pk(n,2); return v[0]+256*v[1]
    def sg(s,n): v=s.pk(n); return v-256*(v>127)
    def regs(s):
        s.c('regs'); l=s.rd(); d=dict(re.findall(r'(\w+)=(\w+)',l)); 
        if d['dead']!='0': raise RuntimeError('maquina parada: '+l)
        return int(d['cyc']),int(d['flips']),int(d['PC'],16),int(d['S'],16)
    def fl(s,k): s.c(f'flips {k} {k*12+60}')
    def tap(s,k,n=1): s.c(f'hold {k:x}'); s.fl(n); s.c('hold 0'); s.fl(1)
    def btn(s,b=1,n=2): s.c(f'btn {b} 1'); s.fl(n); s.c(f'btn {b} 0'); s.fl(1)
    def joy(s,x=127,y=127): s.c(f'joy {x} {y}')
    def shot(s,f): s.c(f'shot {f}','regs'); return s.rd()
    def fps(s,k=30): a=s.regs(); s.fl(k); b=s.regs(); return (b[1]-a[1])*1015625/(b[0]-a[0])
    def boot(s,two=False,jason=False):  # portada -> calle, sin musica pendiente
        s.c(f'until {s.L["playtitle"]:x} 3000'); r=s.rd(); assert r.startswith('hit'),r      # el disquete tarda segun lo que ocupe el juego
        s.c('run 60')
        if two: s.c('key 32','run 30')
        if jason: s.c('key 15','run 30')
        s.c('btn 1 1','run 6','btn 1 0','run 60'); s.fl(3); return s
    def sube(s):             # de la calle al volante: junto al coche que haya en la pantalla y boton 1; espera lo que tarde en traer el turno
        x=s.pk('escd',48)[10]
        if not x: raise RuntimeError('aqui no hay coche')
        s.po2('nx',2*x); s.po('ny',148); s.po('ngr',1); s.fl(2); s.c('btn 1 1','run 10','btn 1 0')
        for _ in range(30):
            s.c('run 10')
            if s.pk('fmode')==1: s.fl(3); return s
        raise RuntimeError('no sube al coche')
    def mem(s):    # volcado entero: 64 KB principales, 64 auxiliares y los bancos 1 de $D000 (4 y 4)
        import tempfile; f=tempfile.mktemp(dir='build/t'); s.c(f'dumpmem {f}'); s.regs(); b=open(f,'rb').read(); os.remove(f); return b
    def close(s): s.p.kill()
def sheet(fs,out,cols=3):
    from PIL import Image
    ims=[Image.open(f) for f in fs]; r=(len(ims)+cols-1)//cols; W,H=ims[0].size
    o=Image.new('RGB',(cols*(W+8),r*(H+8)),(60,60,60))
    for i,m in enumerate(ims): o.paste(m,((i%cols)*(W+8),(i//cols)*(H+8)))
    o.save(out)
