# Repaso de arte: una hoja por pantalla con las tres horas y las marcas, ampliadas x2 (build/dir/ID.png), y hojas por distrito.
# Uso: repaso.py [PANTALLA...]        hojas de 2x2: noche, atardecer, dia y marcas (los interiores: limpia y marcas)
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ver_escenas as V, escenas as E
from PIL import Image,ImageDraw
def main():
    C=E.compila(); a=V.Apple(C); os.makedirs('build/dir',exist_ok=True); tam={e.id:len(b) for e,b in zip(C.esc,C.be)}
    for e in sys.argv[1:] or [e.id for e in C.esc]:
        n=E.IDS.index(e); L=[]
        for h in V.horas(e,'todas'):
            im,g,t,m=a.dibuja(n,h); L.append((f'{e} {V.HORAS[h]} {t/V.CPS:.3f} s {tam[e]} bytes '+' '.join(m),V.imagen(im,g))); u=(im,g)
            print(e,V.HORAS[h],t,f'{t/V.CPS:.3f}','LENTA' if t>.7*V.CPS else '',*m)
        L.append(('marcas',V.imagen(u[0],u[1],'marcas')))
        o=Image.new('RGB',(1144,(len(L)+1)//2*342+4),(70,70,90)); d=ImageDraw.Draw(o)
        for j,(t,im) in enumerate(L): x=8+j%2*568; y=20+j//2*342; o.paste(im,(x,y)); d.text((x+2,y-14),t,fill=(255,255,160))
        o.save(f'build/dir/{e}.png')
    a.cierra()
main()
