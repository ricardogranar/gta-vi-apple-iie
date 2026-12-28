# Laminas finales de las 33 pantallas, dibujadas en el emulador: laminas/1-centro.png ... 6-faro.png (tres horas por pantalla),
# laminas/las33.png (una de cada, a tamano real x2 reducido) y laminas/marcas.png (plataformas, huecos, puertas, puestos, cajas y coche).
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ver_escenas as V, escenas as E
from PIL import Image,ImageDraw,ImageFont
NOM=dict(CEN='1-centro',PLA='2-playa',PUE='3-puerto',HAB='4-habana',AER='5-aeropuerto-y-pantano',FAR='6-faro')
def letra(n):
    try: return ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',n)
    except OSError: return ImageFont.load_default()
def main(numeros=False):
    os.makedirs('laminas',exist_ok=True); C=E.compila(); a=V.Apple(C); D={}; T=[]
    for e in C.esc:
        for h in V.horas(e.id,'todas'):
            im,g,t,m=a.dibuja(e.n,h); D[e.id,h]=(im,g); T.append((e.id,h,t)); assert not m,(e.id,h,m)
    a.cierra(); by={e.id:len(b) for e,b in zip(C.esc,C.be)}
    for d,l in E.DISTRITOS.items():
        l=l.split(); inte=[q for q in l if q in E.INTERIORES]; ext=[q for q in l if q not in inte]; f=len(ext)+(len(inte)+2)//3; o=Image.new('RGB',(3*568+8,f*346+4),(50,50,70)); w=ImageDraw.Draw(o)
        P=[(q,h,i,h) for i,q in enumerate(ext) for h in range(3)]+[(q,0,len(ext)+j//3,j%3) for j,q in enumerate(inte)]
        for q,h,y,x in P:
            im,g=D[q,h]; o.paste(V.imagen(im,g),(8+x*568,24+y*346)); t=next(t for k,j,t in T if (k,j)==(q,h))
            w.text((10+x*568,5+y*346),f'{q}  {E.Escena.todas[q].nom}  {"interior" if q in inte else V.HORAS[h]}   {t/V.CPS:.2f} s   {by[q]} bytes',fill=(255,255,160),font=letra(14))
        o.save(f'laminas/{NOM[d]}.png')
    for n,modo in (('las33','gente'),('marcas','marcas')):
        o=Image.new('RGB',(6*(568 if modo=='gente' else 568)+8,6*346+4),(50,50,70)); w=ImageDraw.Draw(o)
        for j,q in enumerate(E.IDS):
            h=0 if q in E.INTERIORES else (E.IDS.index(q)*2)%3; im,g=D[q,h]; o.paste(V.imagen(im,g,modo),(8+j%6*568,24+j//6*346)); w.text((10+j%6*568,4+j//6*346),str(j+1) if numeros else f'{q}  {E.Escena.todas[q].nom}',fill=(255,255,160),font=letra(16))
        o=o.resize((o.width//2,o.height//2),Image.LANCZOS) if numeros and modo=='gente' else o
        o.save(f'build/agy/numeros.png' if numeros else f'laminas/{n}.png')
        if numeros: break
    lentas=[(q,V.HORAS[h],round(t/V.CPS,3)) for q,h,t in T if t>.7*V.CPS]; print('  laminas hechas;',len(T),'dibujos; el mas lento',max((t/V.CPS,q,V.HORAS[h]) for q,h,t in T),'; lentas:',lentas or 'ninguna')
main('numeros' in sys.argv)
