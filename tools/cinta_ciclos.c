// Mide en ciclos lo que tarda src/tape.s en procesar cada sector (tools/cinta.py calcula con ello las pausas) y
// comprueba que entregandole todos los sectores el juego queda en memoria y salta a $6000.
// Uso: cinta_ciclos tape.bin sectores.bin memoria.bin ok caza proc sum [orden...]   (direcciones en hexadecimal)
// Salida: ciclos de preparacion y, por linea, "bloque sector ciclos". Las llamadas a la ROM no cuentan (RTS).
#define main emu_main
#include "emu.c"
#undef main
static u64 hasta(int a,int b){ u64 c=cyc; while(PC!=a&&PC!=b&&!dead&&cyc-c<60000000)step(); return cyc-c; }
int main(int c,char**v){ static u8 s[1<<20],m[0x22000]; if(c<8)return 1;
  FILE*f=fopen(v[1],"rb"); for(int i=0;i<0x10000;i++){ram[0][i]=(i*7)^(i>>8);ram[1][i]=0xFF^(i*3);} fread(ram[0]+0x801,1,0x700,f); fclose(f);
  f=fopen(v[2],"rb"); int n=fread(s,1,sizeof s,f)/262; fclose(f); f=fopen(v[3],"rb"); fread(m,1,sizeof m,f); fclose(f);
  int ok=strtol(v[4],0,16),caza=strtol(v[5],0,16),proc=strtol(v[6],0,16),sum=strtol(v[7],0,16);
  lcwrite=0; P|=I; PC=ok; printf("%llu\n",(unsigned long long)hasta(caza,-1)); if(PC!=caza)return 2;
  for(int k=0;k<(c>8?c-8:n);k++){ int i=c>8?atoi(v[8+k]):k; if(i<0||i>=n)continue; memcpy(ram[0]+0xFFA,s+262*i,262); u8 t=0; for(int j=0;j<262;j++)t+=s[262*i+j]+1; ram[0][sum]=t; PC=proc;
    u64 q=hasta(caza,0x6000); printf("%d %d %llu\n",s[262*i+3],s[262*i+4]&15,(unsigned long long)q); if(PC==0x6000)break; if(PC!=caza||dead)return 2; }
  if(PC!=0x6000){ puts("incompleto"); return 3; }
  int mal=0; for(int b=0;b<2;b++)for(int a=0x2000;a<0x10000;a++) if(m[b<<16|a]&&ram[b][a]!=m[b<<16|a]&&(b||(a&0xF3FF)<0x5350||(a&0xF3FF)>0x5377))if(mal++<8)fprintf(stderr,"%d %04X %02X %02X\n",b,a,ram[b][a],m[b<<16|a]); // salvo la barra
  for(int b=0;b<2;b++)for(int a=0;a<0x1000;a++) if(m[0x20000|b<<12|a]&&lcb1[b][a]!=m[0x20000|b<<12|a])if(mal++<8)fprintf(stderr,"banco 1 %d %04X\n",b,a+0xD000);
  printf("%s\n",mal?"MEMORIA MAL":"memoria exacta"); return mal?4:0; }
