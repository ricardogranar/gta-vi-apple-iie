# Adaptacion Apple IIe de "Flower in a Hurricane" (Justice feat. Tame Impala, SZA y
# King Gizzard & The Lizard Wizard, GTA VI). 128 corcheas = 16 compases de 8.
# Coro sobre G#-F#-E-C# en C#m; bajo generado desde ROOT (un acorde por compas).
# '.' = mantener la nota anterior.
N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
hz=lambda n:440*2**((N.index(n[:-1])+12*(int(n[-1])+1)-69)/12)
LEAD='''C#5 . . . G#5 . F#5 .|C#5 . D#5 . F#5 . G#5 .|A5 . G#5 . F#5 . E5 .|C#5 . . . B4 . A4 .
G#4 G#4 G#4 F#4 F#4 F#4 E4 .|G#4 G#4 G#4 F#4 F#4 F#4 E4 .|G#4 G#4 G#4 F#4 F#4 F#4 E4 E4|G#4 G#4 B4 D#5 D#5 E4 D#4 C#4
F#4 E4 F#4 E4 F#4 E4 F#4 G#4|F#4 E4 . . A4 . B4 F#4|G#4 G#4 G#4 F#4 F#4 F#4 E4 .|G#4 G#4 G#4 F#4 F#4 F#4 E4 .
G#4 G#4 G#4 F#4 F#4 F#4 E4 E4|G#4 B4 D#5 D#5 D#5 E5 D#5 C#5|D#5 C#5 C#5 . . . . .|C#5 . . G#5 . F#5 E5 C#5'''
ROOT='C#2 C#2 B1 A1 C#2 C#2 C#2 F#2 C#2 A1 C#2 C#2 C#2 F#2 A1 C#2'.split()
CY=80; CLK=1015625
def data():
    lead=LEAD.replace('|',' ').split(); bass=[]
    up=lambda n,k:N[(N.index(n[:-1])+k)%12]+str(int(n[-1])+(N.index(n[:-1])+k)//12)
    for r in ROOT: bass+=[r,'.',up(r,12),r,'.',r,up(r,12),up(r,7)]
    assert len(lead)==len(bass)==128,(len(lead),len(bass))
    notes=['.']+sorted({n for n in lead+bass if n!='.'},key=hz)
    return lead,bass,notes
def emit(by):
    l,b,n=data(); inc=[0]+[round(hz(x)*65536*CY/CLK) for x in n[1:]]
    by('mlead',[n.index(x) for x in l]); by('mbass',[n.index(x) for x in b]); by('nlo',[i&255 for i in inc]); by('nhi',[i>>8 for i in inc])
    by('env1',[max(10,int(112*.93**i)) for i in range(48)]); by('env2',[max(6,int(80*.90**i)) for i in range(48)])
