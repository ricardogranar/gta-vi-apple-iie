# Tema original de GOLPE ATLANTICO. Corcheas; '.'=mantener
N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
hz=lambda n:440*2**((N.index(n[:-1])+12*(int(n[-1])+1)-69)/12)
LEAD='''A4 . C5 E5 . D5 C5 .|B4 . C5 . A4 . . .|F4 A4 C5 . E5 . D5 .|B4 . D5 . G5 . F5 E5
E5 . . C5 D5 . B4 .|C5 . A4 . G4 A4 . .|D5 . F5 . A5 . G5 F5|E5 . . . G#4 . B4 .
A5 . G5 F5 . C5 F5 .|G5 . F5 D5 . B4 D5 .|E5 . D5 B4 . G4 B4 .|C5 . B4 . A4 . E4 .
A4 C5 F5 . E5 C5 . A4|B4 D5 G5 . F5 D5 . B4|G#4 B4 E5 . D5 . B4 .|E5 . . . . . E4 G#4'''
ROOT='A2 A2 F2 G2 A2 A2 D3 E2 F2 G2 E2 A2 F2 G2 E2 E2'.split()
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
