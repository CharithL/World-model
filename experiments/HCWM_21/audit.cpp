#include "core.hpp"
#include <cassert>
struct Metrics{double life=0,correct=0,healthy=0,use=0,ill=0,right=0,recov=0,skip=0;};
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char name[90];sprintf(name,"runs/%02d.bin",seed);auto f=fopen(name,"rb");Gene pop[3][2][8];assert(fread(pop,sizeof(Gene),48,f)==48);fclose(f);
 sprintf(name,"runs/%02d.eco",seed);auto eco=fopen(name,"w");
 sprintf(name,"runs/%02d.pair",seed);auto pair=fopen(name,"w");
 sprintf(name,"runs/%02d.hidden",seed);auto hidden=fopen(name,"wb");
 for(int arm=0;arm<3;arm++)for(int j=0;j<8;j++){
 auto&g=pop[arm][1][j];
 for(int test=0;test<10;test++){
 mt19937 r(42000+seed);Metrics m;
 for(int i=0;i<128;i++){
 Trial z[T];scene(z,r,test!=1);Brain b(test==2?pop[arm][0][j]:g,test==3?1:arm);
 int end=T,old=1;float e=20;
 for(int t=0;t<T;t++){
 auto&u=z[t];int s=u.mode;
 int a=b.choose(response(u,0,s),u.mag);
 if(test==4)a=0;if(test==5)a=old;
 if(test==6)a=s;
 if(test==8)a=1;
 if(test==9)a=2;
 int reward=response(u,a,s,test==7)==u.truth?1:-1;
 if(reward<0)old=3-old;
 b.learn(a,reward);e+=(reward==1?.42f:-3.58f)-(a?.56f:0.f);
 if(e<=0&&end==T)end=t+1;
 m.correct+=reward>0;if(s){m.ill++;m.right+=a==s;}else{m.healthy++;m.use+=a!=0;}
 if(t>=5&&z[t-5].mode!=0&&s==0&&z[t-1].mode==0&&z[t-2].mode==0&&z[t-3].mode==0&&z[t-4].mode==0){m.recov++;m.skip+=a==0;}
 }
 m.life+=end;
 }
 fprintf(eco,"%d,%d,%d,%.8f,%.8f,%.8f,%.8f,%.8f\n",arm,j,test,m.life/128,m.correct/(128*T),m.right/m.ill,m.use/m.healthy,m.skip/m.recov);
 }
 // Matched histories. A balanced forced trial schedule makes remedy evidence equally available.
 mt19937 r(72000+seed);
 for(int rep=0;rep<512;rep++){
 Trial z[T],novel[T];scene(z,r,false);scene(novel,r,true);
 int order[12];for(int i=0;i<12;i++)order[i]=1+i%2;shuffle(order,order+12,r);
 for(int cond=0;cond<2;cond++){
 Brain b[]={Brain(g,arm),Brain(g,arm)};
 for(int t=0;t<12;t++){
 int a=cond?0:order[t];
 assert(response(z[t],0,1)==response(z[t],0,2));
 for(int k=0;k<2;k++){b[k].choose(response(z[t],0,k+1),z[t].mag);b[k].learn(a,response(z[t],a,k+1)==z[t].truth?1:-1);}
 }
 for(int delay=0;delay<=6;delay++){
 if(delay==0||delay==1||delay==3||delay==6){
 for(int k=0;k<2;k++){
 for(int swap=0;swap<4;swap++){
 if((cond||delay!=1)&&swap)continue;
 Brain c=b[k];Brain&other=b[1-k];
 if(swap&1)copy(other.h,other.h+H,c.h);
 if(swap&2){copy(other.v,other.v+3,c.v);copy(other.slow,other.slow+3,c.slow);}
 auto&u=novel[20+delay];int a=c.choose(response(u,0,k+1),u.mag);
 fprintf(pair,"%d,%d,%d,%d,%d,%d,%d,%d\n",arm,j,rep,cond,delay,k+1,swap,a);
 if(!cond&&delay==1&&!swap){
 fwrite(c.h,sizeof(float),H,hidden);fwrite(c.v,sizeof(float),3,hidden);fwrite(c.slow,sizeof(float),3,hidden);
 }
 }
 }}
 // Neutral forced action with the same successful feedback and input in both branches
 for(auto&c:b){c.choose(z[12+delay].truth,z[12+delay].mag);c.learn(0,1);}
 }
 }
 }
 }
 fclose(pair);fclose(hidden);fclose(eco);
}
