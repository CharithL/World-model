#include "brain.hpp"
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char path[80];sprintf(path,"runs/%02d.bin",seed);FILE*in=fopen(path,"rb");
 Gene pop[3][2][8];if(fread(pop,sizeof(Gene),48,in)!=48)return 1;fclose(in);
 sprintf(path,"runs/%02d.temp",seed);FILE*f=fopen(path,"w");
 sprintf(path,"runs/%02d.tmp",seed);FILE*save=fopen(path,"wb");
 sprintf(path,"runs/%02d.outputs",seed);FILE*diag=fopen(path,"w");
 for(int env=0;env<3;env++){
 // Pair 16 equally long histories. Replay all current sensory signs, prices and energy levels.
 mt19937 r(90000+seed);
 for(int rep=0;rep<256;rep++){
 int y[16],pa[16],pb[16],pr[16];
 for(int t=0;t<16;t++){y[t]=bit(r);pa[t]=r()%100;pb[t]=r()%100;pr[t]=bit(r);}
 for(auto&g:pop[env][1]){
 Brain high(g,env==1),low(g,env==1);
 for(int mode:{0,1}){
 Brain&b=mode==0?high:low;
 for(int t=0;t<16;t++){
 int level=mode==0?97:55;int a=pa[t]<level?y[t]:-y[t],c=pb[t]<level?y[t]:-y[t];
 auto o=b.decide(a,c,pr[t],0);int m=o.sample?y[t]:o.answer;
 b.feedback(a,c,m,m==y[t]?1:-1);
 }}
 for(int mode=0;mode<4;mode++){
 Brain b=mode==0||mode==2?high:low;
 if(mode>=2){Brain&donor=mode==2?low:high;for(int k=0;k<2;k++){b.fast[k]=donor.fast[k];b.slow[k]=donor.slow[k];}}
 for(int same:{0,1})for(int price:{-1,1})for(int reserve:{-1,1}){
 for(int a:{-1,1}){
 Brain tmp=b;auto o=tmp.decide(a,same?a:-a,price,reserve*.7f);
 float v[]={o.go,o.look};fwrite(v,sizeof(float),2,diag);
 }
 }
 }
 }}
 }
 fclose(f);fclose(save);fclose(diag);
}
