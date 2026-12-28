# EN QUE IDIOMA SALE EL JUEGO. Los textos se escriben en espanol donde siempre (guion.py, mundo.py, assets.py, ciudad.py, escenas/) y pasan por T();
# en ingles, T() los busca en tools/ingles.py y se para si falta alguno: no puede quedar una frase en espanol sin que se note.
#   IDIOMA=en tools/build.sh      compila en ingles (sin nada, en espanol) y lo apunta en build/idioma
# Las pruebas no necesitan que se les diga nada: van en el idioma de lo que haya compilado en build/.
import os,sys
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _lee():
    q=os.environ.get('IDIOMA')
    if not q:
        f=os.path.join('build' if os.path.isdir('build') else RAIZ+'/build','idioma'); q=open(f).read().strip() if os.path.exists(f) else 'es'
    if q not in ('es','en'): sys.exit(f'IDIOMA={q}: solo hay es y en')
    os.environ['IDIOMA']=q; return q      # para lo que se lance desde aqui
IDIOMA=_lee(); INGLES=IDIOMA=='en'
# lo que se entrega (tools/release.sh): cada idioma en su carpeta, con los ficheros llamados en ese idioma
WEB={'es':dict(dir='web/es',dsk='gta-es.dsk',po='gta-es.po',rapido='gta-es-jugar-rapido.wav',seguro='gta-es-jugar-seguro.wav',grabar='gta-es-grabar-disquete.wav',fotos=('portada.png','calle.png','coche.png')),
     'en':dict(dir='web/en',dsk='gta-en.dsk',po='gta-en.po',rapido='gta-en-play-fast.wav',seguro='gta-en-play-safe.wav',grabar='gta-en-make-floppy.wav',fotos=('cover.png','street.png','car.png'))}
def web(que='dir',q=None):
    "ruta de un fichero de la entrega, desde la raiz del proyecto"
    w=WEB[q or IDIOMA]; return w['dir'] if que=='dir' else w['dir']+'/'+w[que]
usados=set()
def T(t):
    "el texto t en el idioma que toca"
    usados.add(t)
    if not INGLES or not any(c.isalpha() for c in t): return t
    from ingles import EN,IGUAL
    if t in IGUAL: return t
    if t not in EN: raise SystemExit(f'falta en ingles (tools/ingles.py): {t!r}')
    return EN[t]
def P(t):
    "para las pruebas: el texto t, o un trozo de frase, tal como sale en la pantalla"
    if not INGLES: return t
    from ingles import EN,IGUAL,PRUEBAS
    return t if t in IGUAL else PRUEBAS[t] if t in PRUEBAS else EN[t]
def escribe():
    "build/idioma, y build/idioma.inc para el ensamblador: INGLES"
    os.makedirs('build',exist_ok=True); open('build/idioma','w').write(IDIOMA+'\n'); open('build/idioma.inc','w').write(f'INGLES={int(INGLES)}\n')
if __name__=='__main__':      # sin nada, lo apunta; idioma.py dsk (po, rapido, dir...): la ruta de ese fichero
    print(web(sys.argv[1])) if len(sys.argv)>1 else escribe()
