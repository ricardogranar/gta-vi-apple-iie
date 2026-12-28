# TODO LO QUE SE VE: juega la historia (tools/personas.py) y guarda una captura cada vez que cambia la linea de texto, la pantalla, el modo o el
# estado (caido, pausa), y otra si lleva SEG segundos sin cambiar nada. Saca hojas ampliadas para mirarlas una a una y el texto leido de la pantalla.
#   vista.py [-2] [-t] [-j] [-e izq|der] [-m N] [-s semilla] [-p persona] [-n encargos] [--cada SEG] [-o carpeta]
import sys,os,argparse,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import font,mundo as m
from jugador import Atasco
from personas import hace
from PIL import Image,ImageDraw
def lee(f,letras,y0=163,col=1,n=38):       # texto de la fila 21 de una captura
    a=Image.open(f).convert('L').resize((280,192),Image.NEAREST).point(lambda v:v>100 and 1); p=a.load(); r=''
    for c in range(n):
        x=(col+c)*7; g=tuple(sum(p[x+k,y0+i]<<k for k in range(7)) for i in range(8)); r+=letras.get(g,'~')
    return r
def hoja(fs,out,cols=3):
    H=404; r=(len(fs)+cols-1)//cols; o=Image.new('RGB',(cols*568,r*H),(70,70,90)); d=ImageDraw.Draw(o)
    for i,(f,t) in enumerate(fs): x,y=(i%cols)*568,(i//cols)*H; o.paste(Image.open(f).convert('RGB'),(x,y)); d.text((x+4,y+388),t,fill=(255,255,0))
    o.save(out)
def main():
    a=argparse.ArgumentParser(); a.add_argument('-m',type=int,default=15); a.add_argument('-2',dest='dos',action='store_true'); a.add_argument('-t',action='store_true'); a.add_argument('-j',action='store_true'); a.add_argument('-e',default=''); a.add_argument('-s',type=int,default=1); a.add_argument('-p',default='normal'); a.add_argument('--cada',type=float,default=6); a.add_argument('--por',type=int,default=9); a.add_argument('-o',default='build/t/vista'); a.add_argument('--sin',default='',help='texto.txt de otra vuelta: no repite las lineas que ya salieron alli'); A=a.parse_args()
    os.makedirs(A.o,exist_ok=True); k={} if not A.e else dict(elige=(lambda h:0) if A.e=='izq' else (lambda h:1))
    j=hace(A.p,two=A.dos,tecla=A.t,jason=A.j,semilla=A.s,**k); L={tuple(b&127 for b in j.pk(j.L['fontd']+8*i,8)):c for i,c in enumerate(font.ORDER)} if 0 else None; j.empieza()
    L={tuple(b&127 for b in j.pk(j.L['fontd']+8*i,8)):c for i,c in enumerate(font.ORDER)}
    ya={re.sub(r'\d+','n',l.split('|')[1].strip()) for l in open(A.sin)} if A.sin else set(); fs=[]; vis=set(); st={'k':None,'t':0,'n':0,'h':0,'fr':0}; tx=open(f'{A.o}/texto.txt','w')
    def saca():
        if fs: hoja(fs,f'{A.o}/h{st["h"]:03d}.png'); [os.remove(f) for f,_ in fs]; fs.clear(); st['h']+=1
    def toma(s,q,t):
        f=f'{A.o}/f{len(fs)}.ppm'; s.shot(f); l=lee(f,L).rstrip()
        if A.sin and re.sub(r'\d+','n',l.strip()) in ya: os.remove(f); return
        ya.add(re.sub(r'\d+','n',l.strip())); fs.append((f,f'{t:.0f}s M{s.mhec+1} {m.OPS[s.mop]} {q} v{s.hp} b{s.sig} | {l}'.encode('latin1','replace').decode('latin1'))); print(f'h{st["h"]:03d}/{len(fs)} {t:7.1f} M{s.mhec+1} {m.OPS[s.mop]:9s} {q:6s} |{l}|',file=tx,flush=True)
        if len(fs)==A.por: saca()
    mod=j.modal
    def modal():
        if j.mop==m.O_ELIGE: j.suelta(); j.f1(20); toma(j,'ELIGE',j.reloj())
        return mod()
    j.modal=modal
    def mira(s):
        st['fr']+=1; t=s.reloj(); q='COCHE' if s.fmode else m.IDS[s.scn]; k=(s.mhec,s.mpc,q,s.v('curm'),s.v('mavt'),bool(s.dwn),s.hp==0)
        if k!=st['k']: st.update(k=k,n=0,t=t)
        st['n']+=1; cl=k
        if st['n']==3 and cl not in vis: vis.add(cl); toma(s,q,t); st['t']=t
        elif t-st['t']>A.cada: st['t']=t; toma(s,q,t)
        return s.mhec>=A.m
    r=0
    try: j.juega(mira,5400); j.f1(30); toma(j,'FIN',j.reloj()); print(f'ACABADA en {j.reloj()/60:.1f} min, {j.fallos} fallos, {st["h"]} hojas')
    except (Atasco,RuntimeError) as e: print('ATASCO',e); toma(j,'ATASCO',0); r=1
    saca(); j.close(); sys.exit(r)
if __name__=='__main__': main()
