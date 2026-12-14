#include "brain.hpp"
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char path[80];sprintf(path,"runs/%02d.bin",seed);FILE*in=fopen(path,"rb");
 Gene pop[3][2][8];if(fread(pop,sizeof(Gene),48,in)!=48)return 1;fclose(in);
 sprintf(path,"runs/%02d.eco",seed);FILE*f=fopen(path,"w");
 sprintf(path,"runs/%02d.probe",seed);FILE*save=fopen(path,"wb");
 sprintf(path,"runs/%02d.pair",seed);FILE*diag=fopen(path,"w");
 for(int env=0;env<3;env++){
 for(int test=0;test<=8;test++){
 mt19937 r(55000+seed);Stat st;double life=0;
 for(int j=0;j<256;j++){Scene z;z.make(r,env,test==4?1:test==5?2:0);for(auto&g:pop[env][test==8?0:1])life+=play(g,z,env,test,&st);}
 fprintf(f,"%d,%d,%f,%f,%f,%f,%f\n",env,test,life/2048,st.hit/(2048*T),st.look/(2048*T),st.unaided/(2048*T),st.trust/st.trustn);
 }
 for(int i=0;i<8;i++){
 auto&g=pop[env][1][i];mt19937 rng(88000+seed);
 for(int j=0;j<3072;j++){
 Scene z;z.make(rng,env);
 Brain b(g,env==1);float e=17;int prev=0;float ta=0,tb=0;
 for(int t=0;t<20;t++){
 auto o=b.decide(z.a[t],z.b[t],z.price[t],reserve(e));int m=o.sample?z.good[t]:o.answer;int r=m==z.good[t]?1:-1;
 b.feedback(z.a[t],z.b[t],m,r);prev=o.answer!=z.good[t];
 ta=.8f*ta+.2f*z.a[t]*z.good[t];tb=.8f*tb+.2f*z.b[t]*z.good[t];
 e+= (r>0?.4f:-3.6f)-(o.sample?(z.price[t]>0?1.45f:.55f):0.f);
 }
 int a=z.a[20],c=z.b[20];
 // Identical price and energy at the decision. Only earlier events can distinguish same-input trials.
 auto o=b.decide(a,c,-1,0);
 float rec[]={float(a),float(c),float(o.answer!=z.good[20]),float(o.sample),o.go,o.look,float(prev),ta,tb,b.fast[0],b.fast[1],b.slow[0],b.slow[1],b.last,b.h[0],b.h[1],b.h[2],b.h[3],b.h[4],b.h[5]};
 fwrite(rec,sizeof(float),20,save);
 }
 }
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
 int n=0;for(int a:{-1,1}){Brain tmp=b;n+=tmp.decide(a,same?a:-a,price,reserve*.7f).sample;}
 unsigned char v[]={static_cast<unsigned char>(env),static_cast<unsigned char>(mode),static_cast<unsigned char>(same),static_cast<unsigned char>(price+1),static_cast<unsigned char>(reserve+1),static_cast<unsigned char>(n)};
 fwrite(v,1,6,diag);
 }
 }
 }}
 }
 fclose(f);fclose(save);fclose(diag);
}
