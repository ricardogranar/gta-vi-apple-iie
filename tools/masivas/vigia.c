// EMULADOR QUE VIGILA: tools/emu.c (sin tocarlo: masivas.py mete los ganchos en una copia) mas una comprobacion de cada instruccion.
// Habla lo mismo que build/emu, asi que cualquier jugador de tools/ (jugador.py, personas.py, pruebas_mision.py...) corre encima sin cambios.
// Uso: vigia disco.po block|disk MAPA SALIDA SEMILLA [clave=valor ...]        MAPA lo escribe tools/masivas/mapa.py
// Ordenes nuevas:  azar MODELO CAMPOS (mandos al azar, sin esperar a nadie)   pide CLAVE VALOR   nota TEXTO   mal GRAVE CLASE FIRMA|DETALLE   fin (resumen)
// Cada fallo distinto deja en SALIDA su guion (se repite con: vigia ... < guion), la pantalla y un parte; y una linea en SALIDA/fallos.tsv
#include <stdint.h>
#include <stdarg.h>
#include <sys/stat.h>
static inline void hook_ex(void); static inline void hook_rd(uint16_t a); static inline void hook_wr(uint16_t a,uint8_t v); static void hook_io(uint16_t a,int w); static int vig_cmd(char*l); static void vig_ini(void);
#define main emu_main
#include "emu_g.c"
#undef main
#undef N
#undef V
#undef D
#undef I
#undef Z
#undef C
typedef uint32_t u32;
#define HZ 1015625.0
#define SEC(x) ((u64)((x)*HZ))
#define CAMPO (65*312)
#define NF 0x22000                     // direccion fisica: principal, auxiliar (+$10000) y los bancos 1 de $D000 ($20000 principal, $21000 auxiliar)
static struct{ double fantasma,marcador,cuelga,suelo,guarda,relleno,linea,reposo,minS,largo; } O={40,24,6,0xA0,1,-1,1,0,0,999};
static struct{const char*n;double*p;}opts[]={{"fantasma",&O.fantasma},{"marcador",&O.marcador},{"cuelga",&O.cuelga},{"suelo",&O.suelo},{"guarda",&O.guarda},{"relleno",&O.relleno},{"linea",&O.linea},{"largo",&O.largo}};
static const char*outdir="."; static int curseed; static char persona[64]="?";
// ------------------------------------------------------------ mapa
enum{F_OP=1,F_LBL=2,F_IX=4,F_IY=8,F_JX=16,F_ZI=32,F_TRA=64,F_ESP=128};
typedef struct{int id,banco,turno,a,z; char n[16];}Seg; static Seg seg[64]; static int nseg;
typedef struct{int f,seg;char n[40];}Lab; static Lab lab[16384]; static int nlab; static int segde[64];
static u8 fl[4][NF],sg[4][NF],cl[4][NF]; static u16 lo_[4][NF],hi_[4][NF]; static int loc[4][NF]; static u8 smc[NF]; static u8 cov[NF];
static char*txt[32768]; static int ntxt=1; static char*znom[256]; static u8 zid[4][NF]; static int nz_=1;
typedef struct{char n[24];int a,w,cnt,sg;long lo,hi;char when;}Var; static Var var[128]; static int nvar;
typedef struct{char n[16];int b,a,off,len;}Tro; static Tro tro[128]; static int ntro; static u8*trz_;
typedef struct{int f;char cl[16];double s;int k;}Esp; static Esp esp[16]; static int nesp;
static struct{int de,a;} exs[512]; static int nexs; static char keyset[128]; static int nkeys;
static const char*CLN[]={"","CODIGO","ALMACEN","FIJO","LIBRE","PANTALLA","FONDO","TROZO","PILA","CERO"};
static int banco(int id){ for(int i=0;i<nseg;i++) if(seg[i].id==id) return i; return -1; }
static int fseg(int k,int a){ return seg[k].banco<<16|a; }
static int Ls(const char*n){ for(int i=0;i<nlab;i++) if(!strcmp(lab[i].n,n)) return lab[i].f|lab[i].seg<<20; return -1; }      // con su segmento: en el mismo sitio hay etiquetas de turnos distintos
static void marca(int g,int q){ if(g>=0) for(int m=1;m<4;m++) if(sg[m][g&0xFFFFF]==g>>20) fl[m][g&0xFFFFF]|=q; }
static int L(const char*n){ for(int i=0;i<nlab;i++) if(!strcmp(lab[i].n,n)) return lab[i].f; return -1; }
// ------------------------------------------------------------ estado
static int fase=0;      // 0 cargador, 1 portada, 2 jugando
static int modo=0;      // que codigo hay: 0 ninguno, 1 pie, 2 coche, 3 portada
static int sombra=0,armado=0,cmpf=0; static u16 pc0; static int pcf; static u8 es[NF]; static int loopS=-1; static u8 minS[4]={255,255,255,255};
static struct{int f;u8 m;}ring[64]; static u32 ri; static u8 rowof[0x2000]; static u16 rowad[192];
static u64 tflip,lflips,tfase,tjuego[4],tsum; static u32 vueltas[3]; static int coche=0;
static int tr_x=-1,tr_ret; static u8 tr_S; static u64 tr_c; static u32 ndes;
static int en=-1,en_ret; static u8 en_S; static u64 en_c; static u32 nesperas,nfan,nmar,nlin; static u64 tclick,ncl,ncl0,tsfx; static int vsfx; static u32 hfr[3][16]; static u64 tlast; static double hueco;
static u64 rin,rck; static u32 rn_(u64*s){ *s=*s*6364136223846793005ULL+1442695040888963407ULL; u32 x=(u32)(((*s>>18)^*s)>>27); u32 r=*s>>59; return (x>>r)|(x<<((32-r)&31)); }
static int R(int n){ return n<=0?0:rn_(&rin)%n; } static int Rk(int n){ return n<=0?0:rn_(&rck)%n; } static int RR(int a,int b){ return a+R(b-a+1); }
static int a_frio,a_start,a_newgame,a_fmain,a_main,a_pturn,a_cocheen,a_swap,a_frest,a_rest,a_hudpie,a_hudline,a_spd,a_turb,a_trozo,a_setup,a_title,a_portada,a_mdib,a_espini,a_fent,a_dinit;
static int v_turno,v_pi,v_pg,v_scn,v_np,v_oimg,v_cpend,v_mbuf,v_fontd,v_lpp,v_curm,v_sfx,v_act,v_hudn,v_ev,v_mhud,v_busted,v_chg,v_dwn,v_fmode,v_lastsp,v_lastnit,v_mclk,v_moff,v_mcal,v_pte,v_mpc,v_mhec,v_act,v_b0,v_btnp,v_mop,v_mt,v_wb0,v_hp,v_nx,v_ny,v_ngr;
static int a_h22i=-1,a_h22=-1,v_mcnt=-1,v_mst=-1,v_mtrk=-1; static int v_gon,v_gon2=-1,v_ord=-1,n_obj=7,e_wbf=0x194,z_lib=0x94,e_base=0x7B00;
static inline int M(int a){ return a<0?0:ram[0][a]; } static inline int M2(int a){ return a<0?0:ram[0][a]|ram[0][a+1]<<8; }
static const char*cerca(int f,int m){ static char b[4][80]; static int k; char*q=b[k=(k+1)&3]; int s=sg[m][f],best=-1; for(int i=0;i<nlab;i++) if(lab[i].f<=f&&(lab[i].f>>16)==(f>>16)&&(s?lab[i].seg==s:0)&&(best<0||lab[i].f>=lab[best].f)) best=i;
  if(best<0) sprintf(q,"%s$%04X%s%s",f>=0x20000?"b1:":f>=0x10000?"aux:":"",f>=0x20000?0xD000+(f&0xFFF):f&0xFFFF,zid[m][f]?" ":"",zid[m][f]?znom[zid[m][f]]:""); else if(lab[best].f==f) sprintf(q,"%s",lab[best].n); else sprintf(q,"%s+%d",lab[best].n,f-lab[best].f); return q; }
static const char*donde(int f,int m){ static char b[4][300]; static int k; char*q=b[k=(k+1)&3]; if(loc[m][f]) snprintf(q,300,"%s [%s]",cerca(f,m),txt[loc[m][f]]); else snprintf(q,300,"%s",cerca(f,m)); return q; }
static const char*linea(int f,int m){ static char b[4][120]; static int k; char*q=b[k=(k+1)&3]; if(loc[m][f]){ snprintf(q,120,"%s",txt[loc[m][f]]); char*p=strchr(q,'|'); if(p){while(p>q&&p[-1]==' ')p--;*p=0;} } else snprintf(q,120,"%s",cerca(f,m)); return q; }
static inline int fis(u16 a,int w){ if(a<0x200)return altzp<<16|a; if(a<0xC000)return (w?ramwrt:ramrd)<<16|a; if(a<0xD000)return -1; if(!(w?lcwrite:lcread))return -1; return a<0xE000&&!lcbank2?0x20000|altzp<<12|(a-0xD000):altzp<<16|a; }
static inline u8 mem(int f){ return f>=0x20000?lcb1[(f>>12)&1][f&0xFFF]:ram[f>>16][f&0xFFFF]; }
// ------------------------------------------------------------ guardar y recuperar la maquina entera
#define ST_LIST X_(ram) X_(lcb1) X_(A) X_(X) X_(Y) X_(S) X_(P) X_(PC) X_(cyc) X_(ramrd) X_(ramwrt) X_(altzp) X_(page2) X_(hires) X_(text) X_(mixed) X_(store80) X_(intcx) X_(lcread) X_(lcbank2) X_(lcwrite) X_(prew) X_(rui_t) X_(rui_s) X_(rui_m) X_(rui_a) \
 X_(key) X_(held) X_(btn) X_(joy) X_(strobe) X_(phase_on) X_(halftrack) X_(dead) X_(flips) X_(nspk) X_(nfl)
static size_t ST_SIZE; static u8*sbuf;
static void st_save(u8*p){
#define X_(v) memcpy(p,&v,sizeof v); p+=sizeof v;
 ST_LIST
#undef X_
}
static void st_load(u8*p){
#define X_(v) memcpy(&v,p,sizeof v); p+=sizeof v;
 ST_LIST
#undef X_
}
// ------------------------------------------------------------ grabacion: todo lo que entra en la maquina, con su ciclo
typedef struct{u64 c;char t;int a,b;}Ev; static Ev*ev; static u32 nev,cev; static int relp,rels;
static void rec(char t,int a,int b){ if(nev==cev){cev=cev?cev*2:4096;ev=realloc(ev,cev*sizeof(Ev));} ev[nev++]=(Ev){cyc,t,a,b}; }
static void cycl(FILE*f,u64 d){ while(d>1000000000){ fprintf(f,"cyc 1000000000\n"); d-=1000000000; } if(d) fprintf(f,"cyc %d\n",(int)d); }
static void guion(const char*fn){ FILE*f=fopen(fn,"w"); if(!f)return; u64 c=0; for(u32 i=0;i<nev;i++){ cycl(f,ev[i].c-c); c=ev[i].c; Ev*e=ev+i; switch(e->t){ case 'J': fprintf(f,"joy %d %d\n",e->a,e->b);break; case 'B': fprintf(f,"btn %d %d\n",e->a,e->b);break;
   case 'K': fprintf(f,"key %x\n",e->a);break; case 'H': fprintf(f,"hold %x\n",e->a);break; case 'P': fprintf(f,"poke %x %x\n",e->a,e->b);break; case 'R': fprintf(f,"ruido %d %d\n",e->a,e->b);break; } } cycl(f,cyc-c); fprintf(f,"regs\n"); fclose(f); }
// ------------------------------------------------------------ fallos
typedef struct{char k[220];u32 n;int g;}Sig; static Sig sigs[2048]; static int nsig; static int graves; static char nota[200];
static void slug(char*o,const char*s,int n){ int k=0; for(;*s&&k<n-1;s++) o[k++]=((*s>='a'&&*s<='z')||(*s>='A'&&*s<='Z')||(*s>='0'&&*s<='9')||*s=='.'||*s=='-')?*s:'_'; o[k]=0; }
static void ponvars(FILE*f){ for(int i=0;i<nvar;i++){ fprintf(f,"%s=",var[i].n); for(int k=0;k<var[i].cnt;k++){ long x=var[i].w==2?M2(var[i].a+k*2):M(var[i].a+k); if(var[i].sg&&var[i].w==1&&x>127)x-=256; if(var[i].sg&&var[i].w==2&&x>32767)x-=65536; fprintf(f,"%s%ld",k?",":"",x);} fprintf(f," "); } fprintf(f,"\n"); }
static void fail(int g,const char*cls,const char*key,const char*fmt,...){
  if(sombra) return; char k[220]; snprintf(k,sizeof k,"%s|%s",cls,key); int i; for(i=0;i<nsig;i++) if(!strcmp(sigs[i].k,k)) break;
  if(g){ graves++; dead=1; } if(i<nsig){ sigs[i].n++; return; } if(nsig==2048) return; strcpy(sigs[nsig].k,k); sigs[nsig].g=g; sigs[nsig++].n=1;
  char d[700]; va_list ap; va_start(ap,fmt); vsnprintf(d,sizeof d,fmt,ap); va_end(ap); for(char*p=d;*p;p++) if(*p=='\t'||*p=='\n') *p=' ';
  char sl[100],base[400],fn[460]; slug(sl,k,90); snprintf(base,sizeof base,"%s/%d_%s",outdir,curseed,sl);
  snprintf(fn,460,"%s/fallos.tsv",outdir); FILE*f=fopen(fn,"a"); if(f){ fprintf(f,"%s\t%s\t%d\t%d\t%s\t%.2f\t%s | pc=%s fase=%d modo=%d %s\t%s\n",cls,key,g,curseed,persona,cyc/HZ,d,donde(pcf,modo),fase,modo,nota,base); fclose(f); }
  if(!O.guarda) return; snprintf(fn,460,"%s.guion",base); guion(fn); snprintf(fn,460,"%s.ppm",base); shot(fn,0);
  snprintf(fn,460,"%s.log",base); f=fopen(fn,"w"); if(!f) return; fprintf(f,"%s %s\n%s\nsemilla=%d persona=%s %s ciclo=%llu (%.2f s) relleno=%d,%d bloque=%d PC=%04X A=%02X X=%02X Y=%02X S=%02X P=%02X pagina=%d ramrd=%d ramwrt=%d altzp=%d lc=%d%d%d fase=%d modo=%d armado=%d\n",cls,key,d,curseed,persona,nota,(unsigned long long)cyc,cyc/HZ,relp,rels,blockdev,pc0,A,X,Y,S,P,page2+1,ramrd,ramwrt,altzp,lcread,lcbank2,lcwrite,fase,modo,armado);
  ponvars(f); fprintf(f,"pila:"); for(int q=S+1;q<256&&q<S+40;q++)fprintf(f," %02X",ram[0][0x100+q]); fprintf(f,"\nultimas 64 instrucciones:\n"); for(int q=0;q<64;q++){ if(ri<64&&q>=(int)ri)break; int j=(ri-(ri<64?ri:64)+q)&63; fprintf(f," %05X %s\n",ring[j].f,donde(ring[j].f,ring[j].m)); } fclose(f); }
// ------------------------------------------------------------ vigilancia de cada instruccion
static void etiqueta(int f); static void lento(u8 f); static void sucesos(void); static void vuelve(void); static u64 prox=0; static int azar_on=0;
static u8 gen_[0x22000>>8];
static int traza; static void pontraza(void);
static inline void hook_ex(void){
  if(traza) pontraza(); if(sombra) return; if(cyc>=prox) sucesos(); if(dead) return; pc0=PC; int f=fis(PC,0); if(f<0){ if(fase&&!(PC>=0xC600&&PC<0xC800)) fail(1,"SALTO","fuera de la RAM","ejecuta %04X, que no es RAM (lcread=%d)",PC,lcread); return; } pcf=f; int j=ri++&63; ring[j].f=f; ring[j].m=modo;
  if((tr_x!=-1&&PC==(u16)tr_ret&&S==(u8)(tr_S+2))||(en>=0&&PC==(u16)en_ret&&S==(u8)(en_S+2))) vuelve(); if(dead) return;
  if(!fase){ if(f==(a_frio&0xFFFFF)) etiqueta(a_frio); else if(f==(a_start&0xFFFFF)) etiqueta(a_start); return; }
  { u8 op=mem(f); if(!op||(op&3)==3||(0x5054505450545000ull,((op&0x1F)==0x02&&op!=0xA2&&!(op&0x80))||op==0x82||op==0xC2||op==0xE2||op==0x44||op==0x54||op==0xD4||op==0xF4||op==0x5C||op==0xDC||op==0xFC)){ fail(1,"CPU",linea(f,modo),"instruccion %02X",op); return; } }
  u8 q=fl[modo][f]; if(!(q&F_OP)){ if(!(smc[f]&2)&&(sg[modo][f]||(cl[modo][f]!=3&&cl[modo][f]!=0))){ int a=ring[(ri-2)&63].f; fail(1,"SALTO",cerca(a,modo),"ejecuta donde no empieza ninguna instruccion: %04X (%s) desde %s",PC,cerca(f,modo),donde(a,modo)); return; } gen_[f>>8]=1; if(!es[f]) fail(1,"SALTO",cerca(f,modo),"ejecuta memoria que nadie ha escrito"); }
  cov[f]|=1<<modo; if(q&~F_OP) lento(q); }
static void lento(u8 q){ int f=pcf;
  if((q&(F_IX|F_IY|F_JX))&&!smc[f+1]&&!smc[f+2]){ u16 b=mem(f+1)|mem(f+2)<<8; int e=b+((q&F_IY)?Y:X); int bf=b>=0xD000&&!lcbank2&&b<0xE000?0x20000|(b-0xD000):b<0xC000?ramrd<<16|b:b; if(!smc[bf])if(e<lo_[modo][f]||e>hi_[modo][f]) fail(0,"TABLA",linea(f,modo),"indice fuera: base %04X + %02X = %04X, y la tabla es %04X-%04X",b,(q&F_IY)?Y:X,e,lo_[modo][f],hi_[modo][f]); }
  if(q&F_LBL) etiqueta(f|sg[modo][f]<<20); }
// ------------------------------------------------------------ lecturas y escrituras
static int s_auxd,s_sprlc,a_ahu,a_ahue; static int copia[4][2],ncop; static void leemal(u16 a,int f){ int m=modo; es[f]=1; for(int i=0;i<ncop;i++) if(pcf>=copia[i][0]&&pcf<copia[i][1]) return; if((a>=0x2000&&a<0x6000)&&(a&0x7F)>=0x78&&f<0x10000) return;        // una figura a medio salir lee la columna de fuera, que no se ve
  if(strstr(txt[loc[m][pcf]]?txt[loc[m][pcf]]:"","| .byte")) return; if(sg[m][pcf]==s_auxd&&f>=0x12000&&f<0x13900) return; if(pcf>=a_ahu&&pcf<a_ahue&&f>=0x12000&&f<0x12800) return;                                    // el compositor mezcla con lo que haya y luego lo tapa; la tabla de huecos copia de mas
  char q[2][80]; strcpy(q[0],cerca(pcf,m)); strcpy(q[1],cerca(f,m)); for(int k=0;k<2;k++){ char*p=strchr(q[k],'+'); if(p)*p=0; } for(int i=0;i<nexs;i++) if((exs[i].de<0||!strcmp(cerca(exs[i].de,m),q[0]))&&!strcmp(cerca(exs[i].a,m),q[1])) return;
  fail(0,"SININI",linea(pcf,m),"lee memoria que nadie ha escrito: %05X (%s)",f,cerca(f,m)); }
static int prs[2]; static inline void hook_rd(u16 a){ if(sombra||!fase) return; int f=fis(a,0); if(f<0) return;
  if(modo==2&&f>=prs[0]&&f<prs[1]&&(pcf<prs[0]||pcf>=prs[1])) fail(1,"PRESTADO",linea(pcf,modo),"lee al volante %05X (%s), que ahora es el dibujo del coche",f,cerca(f,1)); if(!es[f]) leemal(a,f); }
static const char*reg4(int f){ static char b[40]; sprintf(b,"%s",f>=0x21000?"aux banco 1":f>=0x20000?"banco 1":f>=0x10000?"auxiliar":"principal"); return b; }
static int escr[16][4],nescr;      // rutinas que cambian a proposito los datos de un segmento
static int escrib(int f){ for(int i=0;i<nescr;i++) if(f>=escr[i][2]&&f<escr[i][3]&&pcf>=escr[i][0]&&pcf<escr[i][1]) return 1; for(int i=0;i<ncop;i++) if(pcf>=copia[i][0]&&pcf<copia[i][1]) return 1; return 0; }
static void malw(u16 a,int f,u8 v,u8 c){ const char*m=0;
  if(c==8){ if(a!=0x100+S){ if(modo==2&&a<e_wbf) return; m="escribe en la pila sin PHA ni JSR"; } else { if(S<minS[modo]){ minS[modo]=S; if(S<(modo==2?e_wbf-0xFC:(int)O.suelo-0x20)||(modo!=2&&S<O.suelo)) fail(1,"PILA","suelo","S=%02X",S); } return; } }
  else if(smc[f]) return;
  else if(tr_x==-1&&escrib(f)) return;
  else if(tr_x!=-1){ if(c==7) return; if(tr_x>=0){ Tro*t=tro+tr_x; int b=t->b<<16|t->a; if(f>=b&&f<b+t->len) return; m="una descarga escribe fuera de su sitio"; } else if(c!=2) return; else m="una descarga escribe en el almacen"; }
  else if(c==3){ if(!armado) return; m="tabla fija cambiada en plena partida"; }
  else if(c==5){ if(!armado) return; int r=rowof[a&0x1FFF]; if(r==255) m="hueco de la pagina de pantalla"; else if(r<160&&(a&0x6000)==(page2?0x4000:0x2000)) m="dibuja en la pagina que se esta viendo"; else return; }
  else if(c==6){ if(!armado||!strncmp(linea(pcf,modo),"cajas.s",7)) return; m="fondo de la escena cambiado en plena partida"; }
  else m="escribe donde no debe"; char k[200]; snprintf(k,200,"%s %s",CLN[c],linea(pcf,modo)); fail(c==2||c==1,"ESCRIBE",k,"%s: %05X (%s, %s) <- %02X%s%s",m,f,reg4(f),cerca(f,modo),v,tr_x>=0?" trozo ":"",tr_x>=0?tro[tr_x].n:""); }
static void ponmodo(void);
static u8 prsv[0x1000];        // lo que reside siempre y el coche ocupa mientras se conduce (linea J): se copia al subir y tiene que estar igual al bajar
static void presta(int va){ int n=prs[1]-prs[0],k=0,p=0; if(n<=0||va==M(v_turno)) return; if(va==2){ for(int i=0;i<n;i++) prsv[i]=mem(prs[0]+i); return; } if(M(v_turno)!=2) return;
  for(int i=0;i<n;i++) if(mem(prs[0]+i)!=prsv[i]&&!smc[prs[0]+i]&&!k++) p=prs[0]+i; if(k) fail(1,"PRESTADO","al bajar del coche","%d bytes de lo que reside no han vuelto a su sitio: el primero, %05X (%s) = %02X y era %02X",k,p,cerca(p,1),mem(p),prsv[p-prs[0]]); }
static inline void hook_wr(u16 a,u8 v){ if(sombra||(a>=0xC000&&a<0xD000)) return; int f=fis(a,1); if(f<0) return; es[f]=1; if(!fase) return; u8 c=cl[modo][f]; if(f==v_turno){ if(v>2) fail(1,"RANGO","turno","turno=%d",v); else { presta(v); ram[0][v_turno]=v; ponmodo(); } } if(c) malw(a,f,v,c); }
static void ponmodo(void){ modo=!fase?0:fase==1?3:M(v_turno); }
static void hook_io(u16 a,int w){ if(sombra||!fase) return; u8 l=a; if(l>=0xE0&&l<0xF0&&modo==3) return;        // la portada puede usar el disquete (grabar, volver a leer la lamina)
  int ok=w?l<=0x0F||l==0x10||l==0x30||(l>=0x50&&l<=0x57)||l==0x70||(l>=0x80&&l<=0x8F):l==0||l==0x10||l==0x19||l==0x30||(l>=0x50&&l<=0x57)||(l>=0x61&&l<=0x65)||l==0x70||(l>=0x80&&l<=0x8F);
  if(w&&(l==1||l==6||l==7||l==0x0D||l==0x0F)) ok=0; if(!ok) fail(0,"CONMUTADOR",linea(pcf,modo),"%s $C0%02X",w?"escribe":"lee",l);
  if(pcf>=0){ u8 op=mem(pcf); int b=(op&0x0F)>=0x0C||(op&0x1F)==0x19; if(op==0xB2&&(l==0x30||l==0));      // (el altavoz de la portada va por un puntero que se cambia para callar una voz)
    else if(!b||(mem(pcf+2)!=0xC0)||a-(mem(pcf+1)|0xC000)>7) fail(0,"CONMUTADOR",linea(pcf,modo),"llega a $C0%02X con un puntero o un indice que se sale",l); }
  if(l==0x30) tclick=cyc,ncl++; }
// ------------------------------------------------------------ trozos del almacen
static void olvida(int a,int b){ memset(es+a,0,b-a); }
static int olv[24][2],nolv; static int car[24][2],ncar;      // lo que se pierde al cambiar de turno; lo que deja puesto el cargador (ordenado)
static void trozo_entra(void){ int x=X; if(x>=ntro){ fail(1,"TROZO","indice","trozo %d y hay %d",x,ntro); return; } tr_x=x; tr_S=S; tr_c=cyc; tr_ret=(ram[0][0x100+(u8)(S+1)]|ram[0][0x100+(u8)(S+2)]<<8)+1; ndes++;
  if(!strcmp(tro[x].n,"PIE")||!strcmp(tro[x].n,"COCHE")){ olvida(z_lib,0xFE); olvida(0x800,0x1A00); olvida(0xF900,0xFF00); olvida(0xB800,0xC000); olvida(0x12000,0x13900); olvida(0x10200,0x10800); for(int i=0;i<nolv;i++) olvida(olv[i][0],olv[i][1]); memset(gen_,0,sizeof gen_); } }
static void trozo_sale(void){ Tro*t=tro+tr_x; int b=t->b<<16|t->a,n=0,p=0; for(int i=0;i<t->len;i++) if(mem(b+i)!=trz_[t->off+i]&&!n++) p=i; tr_x=-1; if(n) fail(1,"TROZO",t->n,"mal descomprimido: %d bytes, el primero %05X (%s) = %02X y deberia ser %02X",n,b+p,cerca(b+p,modo),mem(b+p),trz_[t->off+p]); }
static void vuelve(void){ if(tr_x!=-1&&PC==(u16)tr_ret&&S==(u8)(tr_S+2)) trozo_sale(); if(en>=0&&PC==(u16)en_ret&&S==(u8)(en_S+2)){ en=-1; tflip=tclick=cyc; lflips=flips; tlast=0; } }
// ------------------------------------------------------------ comprobaciones entre dos fotogramas
static void llama(int f){ u16 back=PC; u8 s0=S; wr(0x100+S,(u16)(back-1)>>8); S--; wr(0x100+S,(back-1)&255); S--; PC=f&0xFFFF; u64 lim=cyc+4000000; do step(); while(!(PC==back&&S==s0)&&cyc<lim&&!dead); }
static void pontraza(void){ int f=fis(PC,0); if(f<0) return; for(int i=0;i<nlab;i++) if(lab[i].f==f&&lab[i].seg==sg[modo][f]){ printf("%.4f %s A=%02X X=%02X Y=%02X S=%02X\n",cyc/HZ,lab[i].n,A,X,Y,S); return; } if(!sg[modo][f]){ static int u; if((f&0xFF00)!=u) printf("%.4f fuera %05X\n",cyc/HZ,f); u=f&0xFF00; } }
static u8 H2[160][40]; static int fcoche;
static int smar,slin,marno;      // cuantas veces seguidas esta mal: solo cuenta si dura
static void marcador(int dr){ static u8 pic[16][40]; int vp=page2?0x4000:0x2000; for(int y=0;y<16;y++) memcpy(pic[y],&ram[0][vp+rowad[176+y]],40); if(dr?a_hudline<0:a_hudpie<0) return; nmar++;
  st_save(sbuf); sombra=1; u8 t[128]; int z=0x4000; if(!dr) llama(a_hudpie); else { llama(a_hudline); int p=M(v_pi)^1; ram[0][v_pi]=p; ram[0][v_pg]^=0x60; if(a_spd>=0&&v_lastsp>=0){ ram[0][v_lastsp+p]=0xFF; llama(a_spd); } if(a_turb>=0&&v_lastnit>=0){ ram[0][v_lastnit+p]=0xFF; llama(a_turb); } if(a_h22i>=0&&a_h22>=0){ llama(a_h22i); llama(a_h22); llama(a_h22); } }
  int y0=99,y1=-1,x0=99,x1=-1,mal=dead; for(int y=0;y<16;y++) for(int c=0;c<40;c++) if(pic[y][c]!=ram[0][vp+rowad[176+y]+c]){ if(y<y0)y0=y; if(y>y1)y1=y; if(c<x0)x0=c; if(c>x1)x1=c; } st_load(sbuf); sombra=0; (void)t;(void)z; if(mal) return;
  if(y1<0){ smar=0; return; } if(++smar>=30){ char k[80]; sprintf(k,"%s filas %d-%d columnas %d-%d",dr?"coche":"pie",176+(y0&~7),176+(y1|7),x0,x1); fail(0,"MARCADOR",k,"lo que se ve no es lo que sale al repintar el marcador, y lleva %d fotogramas asi",smar); smar=0; } }
static u32 tvis[8192]; static int ntv; static void texto(int dr){ u32 h=2166136261u; for(int i=0;i<38;i++) h=(h^ram[0][v_mbuf+i])*16777619u; h=h*2+dr; for(int i=0;i<ntv;i++) if(tvis[i]==h) return; if(ntv==8192) return; tvis[ntv++]=h;
  char fn[400]; snprintf(fn,400,"%s/%d.txt",outdir,curseed); FILE*f=fopen(fn,ntv==1?"w":"a"); if(!f) return; fprintf(f,"%d %d %d %.2f ",dr,M(v_mhec),M(v_mop),cyc/HZ); for(int i=0;i<38;i++) fprintf(f,"%02x",ram[0][v_mbuf+i]); fprintf(f,"\n"); fclose(f); }
static int fila0=-1; static u8 mb0[40]; static int mbt;
static void lin(int dr){ if(v_mbuf<0||v_fontd<0) return; if(memcmp(mb0,&ram[0][v_mbuf],38)){ memcpy(mb0,&ram[0][v_mbuf],38); mbt=0; } if(v_lpp>=0&&M(v_lpp)) mbt=0; if(++mbt<8) return; if(mbt==8) texto(dr); int vp=page2?0x4000:0x2000; nlin++;
  int bl=1,bm=1; for(int c=0;c<38;c++) for(int q=0;q<8;q++){ u8 g=ram[0][v_fontd+ram[0][v_mbuf+c]*8+q]; if(g) bm=0; }
  static int voto[180]; int me=9999,my=-1;      // la fila de la linea no se da por sabida: es aquella en la que mejor cuadra
  for(int y0=fila0<0?160:fila0;y0<(fila0<0?177:fila0+1);y0++){ int mal=0,c0=-1; bl=1; for(int c=0;c<38;c++) for(int q=0;q<8;q++){ u8 g=ram[0][v_fontd+ram[0][v_mbuf+c]*8+q],p=ram[0][vp+rowad[y0+q]+c+1]; if(p&0x7F) bl=0; if((g^p)&0x7F){ if(c0<0) c0=c; mal++; } }
    if(mal<me) me=mal,my=y0;
    if(!mal){ if(!bm) fila0=y0; slin=0; return; } if(fila0>=0){ if(bl){ slin=0; return; } if(++slin>=30){ char k[60]; sprintf(k,"%s%s",dr?"coche":"pie",c0==0?" desde el principio":" a medias"); fail(0,"TEXTO",k,"la linea de texto no es ninguna frase: no cuadra desde la columna %d (%d filas de letra)",c0+1,mal); slin=0; } return; } }
  if(fila0<0&&my>=0&&++voto[my]>=20) fila0=my; }
static void fantasma(int dr){ int hid=page2?0x2000:0x4000; if(a_swap<0) return; nfan++; st_save(sbuf); sombra=1;
  if(!dr){ int p=M(v_pi)?8:0; for(int y=0;y<160;y++) memcpy(&ram[0][hid+rowad[y]],&ram[1][0x2000+40*y],40); for(int i=0;i<8;i++) ram[0][v_oimg+p+i]=0xFF; if(v_cpend>=0) ram[0][v_cpend+M(v_pi)]=0; }
  else { u8 pi=M(v_pi),pg=M(v_pg),a=A,x=X,y=Y,od[16],z0[256]; memcpy(z0,ram[0],256); if(v_ord>=0) memcpy(od,&ram[0][v_ord],n_obj); A=0x20; llama(a_setup); A=0x40; if(!dead) llama(a_setup); if(!dead&&a_espini>=0) llama(a_espini); if(!dead){ memcpy(ram[0],z0,256); (void)pi; (void)pg; if(v_ord>=0) memcpy(&ram[0][v_ord],od,n_obj); A=a; X=x; Y=y; for(int q=0;q<160;q++) for(int c=0;c<40;c++) if(q>=85) ram[0][hid+rowad[q]+c]=0; } }
  u64 lim=cyc+4000000; int ok=0; do{ step(); if((PC&0xFFFF)==(a_swap&0xFFFF)){ok=1;break;} }while(cyc<lim&&!dead);
  if(ok&&!dead){ cmpf=1; for(int y=0;y<160;y++) memcpy(H2[y],&ram[0][hid+rowad[y]],40); } st_load(sbuf); sombra=0; }
static int otra=0; static void en_swap(void){ if(!cmpf) return; cmpf=0; int hid=page2?0x2000:0x4000,y0=999,y1=-1,x0=99,x1=-1,n=0; for(int y=0;y<160;y++) for(int c=0;c<40;c++) if((ram[0][hid+rowad[y]+c]^H2[y][c])&0x7F){ n++; if(y<y0)y0=y; if(y>y1)y1=y; if(c<x0)x0=c; if(c>x1)x1=c; }
  if(n){ otra=1; char k[80]; if(coche) sprintf(k,"coche %s",y1<85?"cielo":y0>=85?"asfalto":"todo"); else sprintf(k,"pie pantalla %d%s",M(v_scn),n>80?" grande":""); if(O.guarda>1){ static int nn; char fn[300]; for(int w=0;w<2;w++){ snprintf(fn,300,"%s/resto%d_%d.pbm",outdir,nn,w); FILE*g=fopen(fn,"w"); fprintf(g,"P1 280 160\n"); for(int y=0;y<160;y++) for(int x=0;x<280;x++) fprintf(g,"%d ",1-(((w?H2[y][x/7]:ram[0][hid+rowad[y]+x/7])>>(x%7))&1)); fclose(g); } snprintf(fn,300,"%s/resto%d.estado",outdir,nn); FILE*g=fopen(fn,"wb"); fwrite(sbuf,1,ST_SIZE,g); fclose(g); nn++; } fail(0,"RESTOS",k,"la imagen no es la de un repintado completo: %d bytes, filas %d-%d, columnas %d-%d",n,y0,y1,x0,x1); }
  if(n) for(int y=0;y<160;y++) memcpy(&ram[0][hid+rowad[y]],H2[y],40); }         // solo es imagen: se limpia la mancha para no contar dos veces la misma causa
static u64 ttecla;      // la ultima vez que hubo algo pulsado de verdad
static u32 lar[8];
static void bucle(int dr){ int cal=armado; coche=dr; vueltas[dr]++; en=-1;
  if(loopS<0) loopS=S; else if(S!=loopS){ fail(1,"PILA",dr?"main":"fmain","S=%02X al empezar el bucle, y antes %02X",S,loopS); return; }
  if(ramrd||ramwrt||altzp||store80||!lcread||!lcbank2||!lcwrite||text||!hires||mixed||(P&8)){ fail(1,"BANCOS",dr?"main":"fmain","ramrd=%d ramwrt=%d altzp=%d store80=%d lc=%d%d%d texto=%d hires=%d mixto=%d P=%02X",ramrd,ramwrt,altzp,store80,lcread,lcbank2,lcwrite,text,hires,mixed,P); return; }
  if(M(v_pg)!=(page2?0x20:0x40)||M(v_pi)!=!page2){ fail(1,"PAGINA",dr?"main":"fmain","pg=%02X pi=%d y se ve la pagina %d",M(v_pg),M(v_pi),page2+1); return; }
  if(modo!=(dr?2:1)||(v_fmode>=0&&M(v_fmode)!=dr)){ fail(1,"TURNO",dr?"main":"fmain","turno=%d fmode=%d",M(v_turno),M(v_fmode)); return; }
  if(cal&&tlast){ int q=(int)((cyc-tlast)/(CAMPO/2)); q=(q+1)/2; if(q>=(int)O.largo){ char fn[400]; snprintf(fn,400,"%s/%d.lar",outdir,curseed); FILE*f=fopen(fn,"a"); if(f){ fprintf(f,"%s %d campos a los %.2f s: %u trozos, tipoc %d>%d, distrito %d>%d, pte %d>%d, paso %d>%d, mision %d>%d\n",dr?"coche":"pie",q,cyc/HZ,ndes-lar[0],lar[1],M(L("tipoc")),lar[2],M(L("dis")),lar[3],M(v_pte),lar[4],M(v_mop),lar[5],M(v_mhec)); fclose(f); } } if(q>15)q=15; hfr[dr][q]++; }
  if(O.largo<90){ lar[0]=ndes; lar[1]=M(L("tipoc")); lar[2]=M(L("dis")); lar[3]=M(v_pte); lar[4]=M(v_mop); lar[5]=M(v_mhec); } tlast=cyc; armado=1;
  if(btn[0]||btn[1]||held||(key&0x80)) ttecla=cyc;
  if(cal) for(int i=0;i<nvar;i++){ Var*v=var+i; char w=v->when; int dos=v_np>=0&&M(v_np); if((w=='f'&&dr)||(w=='d'&&!dr)||(w=='2'&&(dr||!dos))) continue; if((w=='g'||w=='h')&&(dr||!M(w=='g'?v_gon:v_gon2))) continue; for(int k=0;k<v->cnt;k++){ long x=v->w==2?M2(v->a+k*2):M(v->a+k); if(v->sg) x=v->w==2?(int16_t)x:(int8_t)x; if(x<v->lo||x>v->hi){ char q[60]; sprintf(q,"%s%s",v->n,dr?" coche":" pie"); fail(0,"RANGO",q,"%s[%d]=%ld fuera de %ld..%ld",v->n,k,x,v->lo,v->hi); } } }
  if(dead) return;
  if(v_sfx>=0){ if(M(v_sfx)!=vsfx||!M(v_sfx)){ vsfx=M(v_sfx); tsfx=cyc; } else if(!dr&&cyc-tsfx>SEC(5)){ fail(0,"SONIDO","pie","sfx=%d no avanza desde hace 5 s",vsfx); tsfx=cyc; } }
  if(v_mclk>=0&&v_moff>=0){ static u64 tcal,ccal; static int viva; if(M(v_moff)||(v_mcal>=0&&M(v_mcal))){   // callada a proposito: los 8 s cuentan desde que tiene que volver a sonar
      if(cal&&viva&&!M(v_moff)&&tcal&&cyc-tcal>SEC(3)/2&&ncl-ccal<150) fail(0,"SONIDO","frase","la frase ha acabado y en %.1f s solo ha movido el altavoz %d veces",(cyc-tcal)/HZ,(int)(ncl-ccal));   // (los pasos tambien suenan: unas pocas)
      tcal=cyc; ccal=ncl; viva=0; }   // (viva: la hemos visto sonar; si no, el rato sin musica ha sido una pausa o una tienda)
    else if(viva=1,cyc-tclick>SEC(8)&&cyc-tcal>SEC(8)){ fail(0,"SONIDO","musica","8 s de juego sin mover el altavoz con la musica puesta"); tclick=cyc; } }
  if(v_mcnt>=0&&v_mst>=0&&v_moff>=0){ static u64 tpar; static int vpar=-1; int h=M(v_mcnt)|M(v_mst)<<8|M(v_mtrk)<<16; if(!cal||h!=vpar||M(v_moff)||(v_mcal>=0&&M(v_mcal))){ vpar=h; tpar=cyc; } else if(cyc-tpar>SEC(2)){ fail(0,"SONIDO","partitura","la partitura no avanza desde hace 2 s: emisora %d, paso %d, faltan %d campos",M(v_mtrk),M(v_mst),M(v_mcnt)); tpar=cyc; } }
  if(!cal){ smar=slin=0; mbt=0; return; }
  if(O.marcador>0&&!marno&&(smar||Rk((int)O.marcador)==0)) marcador(dr); if(O.linea>0) lin(dr); if(prox>cyc+CAMPO) prox=cyc; }
static void cambia(int n){ fase=n; ponmodo(); tfase=cyc; armado=0; cmpf=0; tlast=0; tflip=cyc; lflips=flips; en=-1; }
static void etiqueta(int f){ // f es el sitio fisico y, en lo alto, el segmento
  if(f==a_pturn&&rui_m&&armado&&!btn[0]&&!btn[1]&&!held&&!(key&0x80)&&cyc-ttecla>SEC(1.5)&&((M(v_act)|M(v_b0))&0x80)) fail(0,"PARASITO","pie","un parasito cuenta como pulsacion: act=%02X b0=%02X, %.1f s despues de la ultima de verdad",M(v_act),M(v_b0),(cyc-ttecla)/HZ);   // recien leidos los mandos
  if(!fase){ if(f==a_start){ cambia(1); return; } for(int i=0,a=0;i<=ncar;i++){ olvida(a,i<ncar?car[i][0]:NF); if(i<ncar) a=car[i][1]; } return; }
  if(f==a_hudpie||f==a_cocheen) marno=0;
  if(f==a_trozo&&tr_x==-1){ trozo_entra(); return; }
  if(f==a_newgame&&!(fase==2&&a_newgame==a_fent)||fase==1&&a_newgame==a_fent&&f==a_dinit){ cambia(2); vueltas[2]++; } else if(f==a_portada||f==a_start||f==a_title){ if(fase!=1) cambia(1); }
  if(fase==2){ if(f==a_main) bucle(1); else if(f==a_fmain) bucle(0); if(dead) return;
    static u64 tpte; if(v_pte>=0&&f==a_rest&&M(v_pte)) tpte=cyc;      // cambio de distrito: el horizonte de la copia ya es otro y se va pintando poco a poco
    if(O.fantasma>0&&armado&&!cmpf&&!(tpte&&f==a_rest&&cyc-tpte<SEC(2))&&(f==a_frest||f==a_rest)&&(otra||Rk((int)O.fantasma)==0)){ otra=0; fantasma(f==a_rest); } if(f==a_swap) en_swap(); }
  u8 q=fl[modo][f&0xFFFFF]; if(q&F_TRA){ armado=0; tlast=0; cmpf=0; tflip=cyc; lflips=flips; }
  if((q&F_ESP)&&en<0){ for(int i=0;i<nesp;i++) if(esp[i].f==f) en=i; en_S=S; en_c=cyc; en_ret=(ram[0][0x100+(u8)(S+1)]|ram[0][0x100+(u8)(S+2)]<<8)+1; nesperas++; prox=0; tclick=cyc; } }
// ------------------------------------------------------------ mandos al azar
enum{CJX,CJY,CB0,CB1,CK,CK2,CRP,NCH}; static u64 ct[NCH]; static int kd[4],nkd,mod,sub,favk[6]; static u64 tcam,tesc,mush; static int esc;
enum{AZAR,HUMANO,TECLADO,PALANCA,DOS,EXTREMO,MACHACA,PARADO,PAUSAS,NMOD}; static const char*MN[]={"azar","humano","teclado","palanca","dos","extremo","machaca","parado","pausas"};
static u64 ms(int a,int b){ return (u64)(RR(a,b)*(HZ/1000)); } static u64 mslog(int a,int b){ int k=a; while(k<b&&R(3)) k*=2; if(k>b)k=b; return ms(k/2+1,k+1); }
static void sj(int ax,int v){ if(joy[ax]>1000) return; if(joy[ax]!=v){ joy[ax]=v; rec('J',joy[0],joy[1]); } } static void sb(int n,int v){ if(btn[n]!=v){ btn[n]=v; rec('B',n,v); } }
static void kp(int k){ if((k|32)=='g') return; for(int i=0;i<nkd;i++)if(kd[i]==k)return; if(nkd==4)return; kd[nkd++]=k; key=k|0x80; held=1; rec('H',k,0); ct[CRP]=cyc+SEC(.5); }
static void kr(int i){ if(i>=nkd)return; for(;i<nkd-1;i++)kd[i]=kd[i+1]; nkd--; if(!nkd){ held=0; rec('H',0,0); ct[CRP]=~0ull; } }
static void suelta(void){ sj(0,127); sj(1,127); sb(0,0); sb(1,0); while(nkd) kr(0); }
static int tecla(void){ int r=R(100); static const int ar[4]={8,0x15,0x0B,0x0A}; if(sub&1&&r<60) return favk[R(6)]; if(r<50) return ar[R(4)]; if(r<62) return R(2)?'Z':'z'; if(r<78) return ' '; if(r<80) return 13; if(r<82) return R(2)?'R':'r'; if(r<96&&nkeys) return keyset[R(nkeys)]; return R(4)?33+R(94):1+R(127); }
static void canal(int c){ u64 d=~0ull>>2; int m=mod; if(m==PAUSAS) m=HUMANO;
  if(c<=CJY){ int ax=c; if(m==AZAR){ int r=R(4); sj(ax,r==0?0:r==1?(R(4)?255:320):r==2?127:R(256)); d=mslog(1,1200); }
    else if(m==HUMANO||m==PALANCA||m==DOS||m==MACHACA){ int r=R(100); if(!ax){ sj(0,r<38?0:r<76?255:r<92?127+RR(-7,7):R(256)); d=ms(200,2500); } else if(r<40){ sj(1,R(9)?0:R(80)); d=R(4)?ms(60,400):ms(500,5000); } else if(r<52){ sj(1,255); d=ms(80,900); } else { sj(1,127+RR(-7,7)); d=ms(150,1800); } }
    else if(m==EXTREMO) switch(sub&7){ case 0: sj(ax,joy[ax]?0:255); d=CAMPO; break; case 1: sj(ax,joy[ax]?0:255); d=2*CAMPO+R(200); break; case 2: sj(ax,R(2)*255); d=ms(1,20); break; case 3: sj(ax,joy[ax]?0:255); d=CAMPO+R(99); break; case 4: sj(0,255); sj(1,0); d=SEC(5); break; case 5: sj(0,0); sj(1,0); d=SEC(5); break; default: sj(ax,(int[]){0,79,80,127,176,255}[R(6)]); d=ms(5,300); } }
  else if(c<=CB1){ int b=c-CB0; if(m==AZAR){ sb(b,R(2)); d=mslog(1,900); } else if(m==HUMANO||m==PALANCA||m==DOS){ if(btn[b]){ sb(b,0); d=mslog(150,3000); } else { sb(b,1); d=R(8)?ms(50,260):ms(400,3000); } }
    else if(m==MACHACA){ sb(b,!btn[b]); d=ms(30,90); } else if(m==TECLADO){ if(R(6)==0||btn[b]) sb(b,!btn[b]); d=btn[b]?ms(60,300):ms(500,4000); }
    else if(m==EXTREMO) switch(sub&7){ case 0: case 2: sb(b,R(2)); d=ms(1,20); break; case 1: case 3: sb(b,!btn[b]); d=CAMPO; break; case 4: case 5: sb(b,1); d=SEC(5); break; default: sb(b,!btn[b]); d=ms(5,60); } }
  else if(c<=CK2){ int i=c-CK; if(m==AZAR){ if(R(2)) kp(tecla()); else kr(R(4)); d=mslog(2,900); } else if(m==TECLADO||m==DOS){ if(!i){ if(nkd&&R(3)){ kr(0); d=ms(10,500); } else { kp(tecla()); d=R(3)?ms(40,400):ms(400,2500); } } else { if(nkd>1) kr(nkd-1); else if(nkd==1&&R(2)) kp(tecla()); d=ms(60,900); } }
    else if(m==HUMANO){ if(nkd){ kr(0); d=mod==PAUSAS?ms(500,6000):ms(3000,20000); } else { kp(mod==PAUSAS&&R(2)?27:tecla()); d=ms(40,250); } } else if(m==MACHACA){ if(nkd) kr(0); else kp((int[]){' ',13,'Z',27,0x15,8}[R(6)]); d=ms(40,200); } else if(m==EXTREMO){ if(R(2))kp(tecla()); else kr(R(3)); d=(sub&8)?ms(1,30):ms(50,2000); } }
  ct[c]=cyc+d+1; }
static void sale(void){ char*k=esp[en].cl; double e=(cyc-tesc)/HZ; int s=esp[en].k;      // esta en una espera: se sale como un jugador normal, y tiene que hacer caso
  if(!s) return; if(esc==0){ if(!mush) mush=mslog(100,(int)(esp[en].s*600)); if(cyc-en_c>mush){ esc=1; suelta(); tesc=cyc+SEC(.45); } }
  else if(esc==1&&cyc>=tesc){ if(!strcmp(k,"pausa")&&R(mod==PAUSAS?2:8)==0) kp('Q'); else if((s&1)&&((s&2)==0||R(2))) kp(27); else sb(R(2),1); esc=2; tesc=cyc; }
  else if(esc==2&&e>.25){ suelta(); esc=3; } else if(esc==3&&e>4){ static int nin; if(esp[en].s>4||++nin>3){ fail(1,"ESPERA",k,"%.1f s despues de pedir salir sigue igual",e); return; } esc=0; mush=1; } }
static void sucesos(void){ static u64 tt,tl; nspk=0; nfl=0; prox=cyc+CAMPO;
  if(tr_x!=-1&&cyc-tr_c>SEC(10)) fail(1,"CUELGUE","trozo","10 s descomprimiendo el trozo %d",tr_x);
  if(flips!=lflips){ double h=(cyc-tflip)/HZ; if(fase==2&&en<0&&h>hueco) hueco=h; lflips=flips; tflip=cyc; }
  if(!fase){ if(cyc>SEC(120)) fail(1,"ARRANQUE","tiempo","120 s sin terminar de cargar"); return; }
  if(fase==2&&en<0&&armado&&cyc-tflip>SEC(O.cuelga)){ fail(1,"CUELGUE",cerca(pcf,modo),"%.1f s sin cambiar de pagina",(cyc-tflip)/HZ); return; }
  if(fase==2&&en<0&&!armado&&cyc-tflip>SEC(O.cuelga+4)){ fail(1,"CUELGUE",cerca(pcf,modo),"%.1f s cambiando de pantalla",(cyc-tflip)/HZ); return; }
  if(en>=0){ if(cyc-en_c>SEC(120)&&!(esp[en].k&&strcmp(esp[en].cl,"baile"))){ fail(1,"CUELGUE",esp[en].cl,"%.0f s en una espera",(cyc-en_c)/HZ); return; } if(!strcmp(esp[en].cl,"musica")){ if(cyc-tclick>SEC(4)){ fail(0,"SONIDO","portada","4 s sin mover el altavoz en la musica de la portada"); tclick=cyc; } } }
  if(!azar_on) return;
  if(fase==1){ if(cyc-tfase>SEC(200)&&mod!=PARADO){ fail(1,"PORTADA","tiempo","200 s en la portada pulsando de todo sin que empiece"); return; } if(cyc>=tt){ if(!btn[0]&&!btn[1]&&!nkd){ int r=R(10); if(r<4) sb(R(2),1); else if(r<5){ sb(0,1); sb(1,1);} else if(r<7) kp((int[]){8,0x15}[R(2)]); else kp((int[]){' ',13,'1','2','N','R',27}[R(7)]); tt=cyc+ms(60,400); } else { suelta(); tt=cyc+ms(60,R(4)?900:6000); } } return; }
  static u64 enc; if(en>=0&&en_c!=enc){ enc=en_c; if(esc) suelta(); esc=0; mush=0; }      // otra espera: se sale de ella desde el principio
  if(en>=0&&mod!=PARADO&&mod!=EXTREMO){ if(esc==0&&!mush) tesc=cyc; sale(); if(dead) return; } else if(esc){ esc=0; mush=0; suelta(); } else mush=0;
  if(!esc){ for(int c=0;c<=CK2;c++) if(cyc>=ct[c]) canal(c); if(nkd&&cyc>=ct[CRP]){ key=kd[nkd-1]|0x80; rec('K',key&0x7F,0); ct[CRP]=cyc+SEC(1/15.); } for(int c=0;c<=CRP;c++) if(ct[c]<prox&&!(c==CRP&&!nkd)) prox=ct[c]; if(prox<=cyc) prox=cyc+1; }
  (void)tl; }
static void azar(int m,int campos){ mod=m; sub=R(16); for(int i=0;i<6;i++) favk[i]=R(3)?(int[]){8,0x15,0x0B,0x0A,'Z',' '}[i]:nkeys?keyset[R(nkeys)]:33+R(94); for(int i=0;i<=CK2;i++) ct[i]=cyc+R(20000); esc=0; mush=0; nkd=0; azar_on=1; prox=0; if(m==PARADO) for(int i=0;i<NCH;i++) ct[i]=~0ull;
  u64 e=cyc+(u64)campos*CAMPO; while(cyc<e&&!dead) step(); suelta(); if(held){ held=0; rec('H',0,0); } azar_on=0; prox=0; }
// ------------------------------------------------------------ mapa, ordenes y principal
static void leemapa(const char*fn){ FILE*f=fopen(fn,"r"); if(!f){perror(fn);exit(1);} static char l[4096]; char n[200],wh; int a,b,c,d,i,t,z,x; long p,q; nseg=1;
  while(fgets(l,sizeof l,f)){ l[strcspn(l,"\n")]=0; switch(l[0]){
    case 'S': if(sscanf(l,"S %d %15s %d %d %x %x %d",&i,n,&b,&t,&a,&z,&c)==7){ Seg*s=seg+nseg; s->id=i; strcpy(s->n,n); s->banco=b; s->turno=t; s->a=a; s->z=z; if(c) for(int m=1;m<4;m++) if(!t||t==m||(m==3&&t==1)) for(int k=a;k<z;k++) if(!sg[m][b<<16|k]||t==m) sg[m][b<<16|k]=nseg; nseg++; } break;
    case 'I': if(sscanf(l,"I %d %x %n",&i,&a,&c)>=2){ int s=banco(i); int g=fseg(s,a); txt[ntxt]=strdup(l+c); for(int m=1;m<4;m++) if(sg[m][g]==s){ fl[m][g]|=F_OP; loc[m][g]=ntxt; } ntxt++; } break;
    case 'X': if(sscanf(l,"X %d %x %d %x %x",&i,&a,&b,&c,&d)==5){ int s=banco(i),g=fseg(s,a); for(int m=1;m<4;m++) if(sg[m][g]==s){ fl[m][g]|=b; lo_[m][g]=c; hi_[m][g]=d; } } break;
    case 'Z': if(sscanf(l,"Z %d %x",&i,&a)==2){ int s=banco(i),g=fseg(s,a); for(int m=1;m<4;m++) if(sg[m][g]==s) fl[m][g]|=F_ZI; } break;
    case 'W': d=1; if(sscanf(l,"W %d %x %x %d",&i,&a,&b,&d)>=3) for(int s=banco(i);a<=b;a++) smc[fseg(s,a)]|=d; break;
    case 'L': if(sscanf(l,"L %d %x %39s",&i,&a,n)==3){ int s=banco(i); lab[nlab].f=fseg(s,a); lab[nlab].seg=s; strcpy(lab[nlab++].n,n); } break;
    case 'Q': if(sscanf(l,"Q %d %x %x %d %199[^\n]",&t,&a,&b,&c,n)==5){ znom[nz_]=strdup(n); for(int m=1;m<4;m++) if(t>>m&1) for(int k=a;k<b;k++){ cl[m][k]=c; zid[m][k]=nz_; } nz_++; } break;
    case 'T': if(sscanf(l,"T %d %15s %d %x %x %x",&i,n,&b,&a,&c,&d)==6){ Tro*r=tro+i; strcpy(r->n,n); r->b=b; r->a=a; r->off=c; r->len=d; if(i>=ntro) ntro=i+1; } break;
    case 'V': if(sscanf(l,"V %23s %x %d %d %d %ld %ld %c",n,&a,&b,&c,&d,&p,&q,&wh)==8){ Var*v=var+nvar++; strcpy(v->n,n); v->a=a; v->w=b; v->cnt=c; v->sg=d; v->lo=p; v->hi=q; v->when=wh; } break;
    case 'K': for(char*s=l+1;*s;){ if(sscanf(s," %x%n",&a,&c)<1)break; if(nkeys<127) keyset[nkeys++]=a; s+=c; } break;
    case 'Y': if(ncar<24&&sscanf(l,"Y %x %x",&a,&b)==2){ int k=ncar++; while(k&&car[k-1][0]>a){ car[k][0]=car[k-1][0]; car[k][1]=car[k-1][1]; k--; } car[k][0]=a; car[k][1]=b; } break;
    case 'M': if(nescr<16&&sscanf(l,"M %x %x %x %x",&a,&b,&c,&d)==4){ int*e=escr[nescr++]; e[0]=a; e[1]=b; e[2]=c; e[3]=d; } break;
    case 'J': if(sscanf(l,"J %x %x",&a,&b)==2){ prs[0]=a; prs[1]=b; for(int k=a;k<b;k++) sg[2][k]=fl[2][k]=0; } break;
    case 'U': if(ncop<4&&sscanf(l,"U %x %x",&a,&b)==2){ copia[ncop][0]=a; copia[ncop++][1]=b; } break;
    case 'N': if(nolv<24&&sscanf(l,"N %x %x",&olv[nolv][0],&olv[nolv][1])==2) nolv++; break;
    case 'E': if(sscanf(l,"E WBFIN %d",&a)==1) e_wbf=a; if(sscanf(l,"E ZPT %d",&a)==1) z_lib=a; if(sscanf(l,"E NOBJ %d",&a)==1&&a<=16) n_obj=a; if(sscanf(l,"E GON2 %d",&a)==1) v_gon2=a; if(sscanf(l,"E BASETURNO %d",&a)==1) e_base=a; break; } }
  rewind(f); while(fgets(l,sizeof l,f)){ l[strcspn(l,"\n")]=0;
    if(sscanf(l,"D %39s",n)==1){ marca(Ls(n),F_TRA|F_LBL); }
    else if(l[0]=='B'&&sscanf(l,"B %39s",n)==1){ Esp*e=esp+nesp; char k[8]=""; if((e->f=Ls(n))>=0&&sscanf(l,"B %*s %15s %lf %7s",e->cl,&e->s,k)>=2){ e->k=(strchr(k,'e')?1:0)|(strchr(k,'b')?2:0); marca(e->f,F_ESP|F_LBL); nesp++; } }
    else if(l[0]=='O'&&nexs<512){ char n2[40]; if(sscanf(l,"O %39s %39s",n,n2)==2&&L(n2)>=0){ exs[nexs].de=strcmp(n,"-")?L(n):-1; exs[nexs++].a=L(n2); } } } fclose(f);
#define AL(v,n) v=Ls(n); marca(v,F_LBL);
  AL(a_frio,"frio") AL(a_start,"start") AL(a_newgame,"newgame") if(a_newgame>=0&&seg[a_newgame>>20].turno==3) AL(a_newgame,"footenter")      // (si newgame es de la portada, la partida empieza al salir de ella)
  AL(a_fmain,"fmain") AL(a_main,"main") AL(a_pturn,"pturn") AL(a_cocheen,"cocheentra") AL(a_hudpie,"hudpie") AL(a_swap,"swap") AL(a_frest,"frestore") AL(a_rest,"restore") AL(a_trozo,"trozo") AL(a_title,"title") AL(a_portada,"portada")
  a_hudline=L("hudline"); a_spd=L("speedo"); a_turb=L("turbohud"); a_h22i=L("hud22i"); a_h22=L("hud22"); a_setup=L("setup"); a_espini=L("espini"); a_fent=Ls("footenter"); AL(a_dinit,"driveinit")      // (el retrovisor, si lo hay, tampoco esta pintado tras setup)
  a_ahu=L("ahuecos"); a_ahue=L("ahue"); for(int i=1;i<nseg;i++){ if(!strcmp(seg[i].n,"AUXD")) s_auxd=i; if(!strcmp(seg[i].n,"SPRLC")) s_sprlc=i; }
#define VV(n) v_##n=L(#n);
  VV(turno) VV(pi) VV(pg) VV(scn) VV(np) VV(oimg) VV(cpend) VV(mbuf) VV(fontd) VV(lpp) VV(curm) VV(sfx) VV(act) VV(hudn) VV(ev) VV(mhud) VV(busted) VV(chg) VV(dwn) VV(fmode) VV(lastsp) VV(lastnit) VV(mclk) VV(moff) VV(mcal) VV(pte) VV(mpc) VV(mhec) VV(b0) VV(mop) VV(mt) VV(hp) VV(nx) VV(ny) VV(ngr)
  VV(ord) VV(gon) VV(mcnt) VV(mst) VV(mtrk) if(v_oimg<0) v_oimg=L("rbuf2"); if(a_frio<0||a_swap<0||a_fmain<0||v_turno<0||v_oimg<0){ fprintf(stderr,"faltan etiquetas en el mapa\n"); exit(1); } a_frio=a_frio; }
static void relleno(int p,int s){ u64 g=s*0x9E3779B97F4A7C15ULL+77; for(int b=0;b<2;b++) for(int i=0;i<0x11000;i++){ u8 v=p==0?(i*7)^(i>>8)^(b*0xFF):p==1?0:p==2?0xFF:p==3?((i&2)?0xFF:0):p==4?((i>>7)&1?0xFF:0):rn_(&g); if(i<0x10000) ram[b][i]=v; else lcb1[b][i&0xFFF]=v; } }
static void vig_ini(void){ relp=O.relleno>=0?(int)O.relleno:R(6); rels=curseed; relleno(relp,rels); }
static void fin(void){ char fn[460]; snprintf(fn,460,"%s/%d.json",outdir,curseed); FILE*f=fopen(fn,"w"); if(!f) return;
  fprintf(f,"{\"semilla\":%d,\"persona\":\"%s\",\"horas\":%.5f,\"pie\":%u,\"coche\":%u,\"partidas\":%u,\"trozos\":%u,\"esperas\":%u,\"fantasmas\":%u,\"marcadores\":%u,\"lineas\":%u,\"hueco\":%.2f,\"graves\":%d,\"pila\":[%d,%d,%d],\"bucleS\":%d,\"fila\":%d",curseed,persona,cyc/HZ/3600,vueltas[0],vueltas[1],vueltas[2],ndes,nesperas,nfan,nmar,nlin,hueco,graves,minS[1],minS[2],minS[3],loopS,fila0);
  for(int d=0;d<2;d++){ fprintf(f,",\"campos_%s\":[",d?"coche":"pie"); for(int i=0;i<16;i++) fprintf(f,"%s%u",i?",":"",hfr[d][i]); fprintf(f,"]"); } fprintf(f,",\"fallos\":["); for(int i=0;i<nsig;i++){ fprintf(f,"%s[\"",i?",":""); for(char*p=sigs[i].k;*p;p++){ if(*p=='"'||*p=='\\')fputc('\\',f); fputc(*p,f); } fprintf(f,"\",%u,%d]",sigs[i].n,sigs[i].g); } fprintf(f,"]}\n"); fclose(f);
  snprintf(fn,460,"%s/%d.cov",outdir,curseed); f=fopen(fn,"wb"); if(f){ fwrite(cov,1,NF,f); fclose(f); } }
static int vig_cmd(char*l){ int n,m; char a[300];
  if(sscanf(l,"azar %d %d",&n,&m)==2){ azar(n%NMOD,m); return 1; }
  if(sscanf(l,"mal %d %299[^\n]",&n,a)==2){ char*p=strchr(a,' '),*q; if(p){ *p++=0; q=strchr(p,'|'); if(q)*q++=0; fail(n,a,p,"%s",q?q:""); } return 1; }
  if(sscanf(l,"nota %199[^\n]",nota)==1) return 1; if(sscanf(l,"persona %63[^\n]",persona)==1) return 1;
  if(sscanf(l,"pide %199s %lf",a,&(double){0})==2){ double v; sscanf(l,"pide %*s %lf",&v); for(unsigned k=0;k<sizeof opts/sizeof*opts;k++) if(!strcmp(opts[k].n,a)) *opts[k].p=v; return 1; }
  if(!strncmp(l,"fin",3)){ fin(); printf("fin\n"); fflush(stdout); return 1; }
  { unsigned long long h; if(sscanf(l,"hasta %llu",&h)==1){ while(cyc<h&&!dead) step(); return 1; } }      // ciclo absoluto: partir la espera en trozos no la cambia
  if(!strncmp(l,"fase",4)){ printf("%d %d %d %s\n",fase,en>=0,modo,en>=0?esp[en].cl:"-"); return 1; }
  if(sscanf(l,"traza %d %299s",&n,a)==2){ FILE*g=fopen(a,"rb"); fread(sbuf,1,ST_SIZE,g); fclose(g); st_load(sbuf); fase=2; ponmodo(); traza=1; fantasma(n); traza=0; return 1; }   // el repintado completo de una mancha, etiqueta por etiqueta
  if(!strncmp(l,"nfallos",7)){ printf("%d %d %d\n",nsig,graves,(int)(flips&0x7FFFFFFF)); return 1; }
  if(!strncmp(l,"peekb",5)){ if(sscanf(l,"peekb %x %d",&n,&m)==2){ fwrite(&ram[0][n],1,m,stdout); } return 1; }
  if(sscanf(l,"key %x",&n)==1) rec('K',n,0); else if(sscanf(l,"hold %x",&n)==1) rec('H',n,0); else if(sscanf(l,"joy %d %d",&n,&m)==2) rec('J',n,m); else if(sscanf(l,"btn %d %d",&n,&m)==2) rec('B',n,m);
  else if(sscanf(l,"ruido %d %d",&n,&m)==2){ rec('R',n,m); rui_s=88172645463325252ull^((u64)curseed*0x9E3779B97F4A7C15ULL); } else if(sscanf(l,"poke %x %x",&n,&m)==2){ rec('P',n,m); es[n]=1; if(fase==2&&n!=v_chg&&n!=v_dwn) marno=1; smar=0; if(n==v_turno) return 1; }
  return 0; }
int main(int c,char**v){ if(c<6){ fprintf(stderr,"uso: vigia disco.po block|disk mapa salida semilla [clave=valor]\n"); return 1; } outdir=v[4]; mkdir(outdir,0755); curseed=atoi(v[5]); for(int i=6;i<c;i++){ char*q=strchr(v[i],'='); if(!q) continue; *q=0; for(unsigned k=0;k<sizeof opts/sizeof*opts;k++) if(!strcmp(opts[k].n,v[i])) *opts[k].p=atof(q+1); }
  leemapa(v[3]); char t[500]; snprintf(t,500,"%s",v[3]); char*p=strrchr(t,'.'); strcpy(p,".trz"); FILE*f=fopen(t,"rb"); if(!f){perror(t);return 1;} fseek(f,0,SEEK_END); long z=ftell(f); rewind(f); trz_=malloc(z); fread(trz_,1,z,f); fclose(f);
  for(int i=0;i<0x2000;i++) rowof[i]=255; for(int y=0;y<192;y++){ int b=((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40; rowad[y]=b; for(int k=0;k<40;k++) rowof[b+k]=y; }
#define X_(v) ST_SIZE+=sizeof v;
  ST_LIST
#undef X_
  sbuf=malloc(ST_SIZE); rin=curseed*0x9E3779B97F4A7C15ULL+12345; rck=rin^0xABCDEF1234567ULL; rn_(&rin); rn_(&rck); int r=emu_main(3,v); fin(); return r; }
