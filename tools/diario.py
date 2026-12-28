# DIARIO DE UNA PARTIDA: un jugador con ritmo de persona juega la historia y se apunta, segundo a segundo, que tiene delante y que hace.
#   diario.py [-m N] [-2] [-t] [-s semilla] [-p persona] [--fotos SEG] [-o carpeta]
# Personas (tools/personas.py): normal, torpe, impaciente, ... Sale una linea por cosa que cambia, un resumen por minuto (que hace el jugador,
# cuantas pantallas, tiros, avisos) y, con --fotos, una captura cada SEG segundos de juego en hojas de 24.
import sys,os,argparse,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import mundo as m
from jugador import Atasco
from personas import hace
def hoja(fs,out,cols=6):
    from PIL import Image,ImageDraw
    H=212; r=(len(fs)+cols-1)//cols; o=Image.new('RGB',(cols*284,r*H),(70,70,70)); d=ImageDraw.Draw(o)
    for i,(f,t) in enumerate(fs):
        a=Image.open(f).convert('L').resize((280,192),Image.BOX).point(lambda v:255 if v>100 else 0); x,y=(i%cols)*284,(i//cols)*H; o.paste(a.convert('RGB'),(x,y)); d.text((x+2,y+194),t,fill=(255,255,0))
    o.save(out)
def main():
    a=argparse.ArgumentParser(); a.add_argument('-m',type=int,default=15); a.add_argument('-2',dest='dos',action='store_true'); a.add_argument('-t',action='store_true'); a.add_argument('-s',type=int,default=1); a.add_argument('-p',default='normal'); a.add_argument('--fotos',type=float,default=0); a.add_argument('-o',default='build/t/diario'); a.add_argument('--desde',type=float,default=0); a.add_argument('--hasta',type=float,default=1e9); A=a.parse_args(); os.makedirs(A.o,exist_ok=True)
    j=hace(A.p,two=A.dos,tecla=A.t,semilla=A.s); j.empieza(); fs=[]; prox=[A.desde]; ult=[None]; hojas=[0]; M=collections.defaultdict(collections.Counter)
    def saca():
        if fs: hoja(fs,f'{A.o}/h{hojas[0]:02d}.png'); [os.remove(f) for f,_ in fs]; fs.clear(); hojas[0]+=1
    def mira(s):
        t=s.reloj(); q='COCHE' if s.fmode else m.IDS[s.scn]; que='parado' if m.O_TITULO<=s.mop<=m.O_ELIGE or s.v('mavt') else 'conduce' if s.fmode else 'pelea' if s.enemigos() else 'anda'
        c=M[int(t//60)]; c[que]+=1; c['@'+q]+=1; k=(s.mhec,s.mpc,q,s.sig>0)
        if A.fotos and A.desde<=t<=A.hasta and t>=prox[0]:
            prox[0]=t+A.fotos; f=f'{A.o}/f{len(fs)}.ppm'; s.shot(f); fs.append((f,f'{t:.0f}s M{s.mhec+1} {m.OPS[s.mop]} {q} v{s.hp} b{s.sig}'))
            if len(fs)==24: saca()
        if k!=ult[0]: ult[0]=k; print(f'{int(t//60):2d}:{t%60:04.1f} M{s.mhec+1:<2d} {m.OPS[s.mop]:9s} {q:6s} vida {s.hp} busca {s.sig} dinero {"".join(map(str,s.v("cash",4)))} arma {s.v("arm")}/{s.v("bal") if s.v("arm") else s.v("pis")}',flush=True)
        return s.mhec>=A.m
    r=0
    try: j.juega(mira,5400); print(f'ACABADA en {j.reloj()/60:.1f} min, {j.fallos} fallos')
    except (Atasco,RuntimeError) as e: print('ATASCO',e); j.shot(f'{A.o}/atasco.ppm'); r=1
    saca()
    for k in sorted(M):
        c=M[k]; n=sum(v for q,v in c.items() if q[0]!='@'); print(f'minuto {k+1:2d}: '+', '.join(f'{q} {100*v//n}%' for q,v in c.most_common() if q[0]!='@')+' | '+' '.join(q[1:] for q in c if q[0]=='@'))
    j.close(); sys.exit(r)
if __name__=='__main__': main()
