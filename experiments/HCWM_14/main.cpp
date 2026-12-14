#include <algorithm>
#include <cmath>
#include <random>
#include <numeric>
#include <cstdio>
#include <cstdlib>
using namespace std;
const int K=6,H=6,P=32,G=60,T=64;
struct Gene{float v[H*(K+H+3)+H+K+6];};
constexpr int O=H*(K+H+3);
struct Brain{
 const float *a;float h[H]={},dw[K]={},e[K]={};
 float leak,base,mod,retain,trace; int last=0,signal=0;
 Brain(const Gene& g,int arm,int test):a(g.v){
 auto p=a+O+H+K;
 leak=.5f+.45f*tanhf(p[0]);base=(arm==2||test==1)?0:.65f*tanhf(p[1]);
 mod=(arm!=0||test==1)?0:1.6f*tanhf(p[2]);
 retain=.5f+.5f*tanhf(p[3]);trace=.5f+.5f*tanhf(p[4]);
 }
 int act(int k,int x,bool reset){
 float y[H],s=(a[O+H+k]+dw[k])*x+a[O+H+K+5];
 for(int i=0;i<H;i++){
 auto w=a+i*(K+H+3);
 float v=x*w[k]+w[K]*last+w[K+1]*signal+w[K+2];
 for(int j=0;j<H;j++)v+=.65f*w[K+3+j]*h[j];
 y[i]=h[i]+leak*(v/(1+abs(v))-h[i]);s+=a[O+i]*y[i];
 }
 if(!reset)copy(y,y+H,h);
 int m=s>=0?1:-1;last=reset?0:m;
 for(int j=0;j<K;j++)e[j]=trace*e[j]+(j==k?x*m:0);
 return m;
 }
 void feedback(int r,bool reset){
 signal=reset?0:r;
 for(int j=0;j<K;j++)dw[j]=clamp(retain*dw[j]+(base+mod*r)*e[j],-4.f,4.f);
 }
};
struct Scene{int k[T],x[T],right[T],fake[T],cost[T];};
void build(Scene& z,int env,mt19937& r){
 int good[K];for(int &v:good){int b=r()%2;v=env==0?1:(b?1:-1);}
 for(int i=0;i<T;i++){
 int k=r()%K;z.k[i]=env==1?0:k;
 z.x[i]=r()%2?1:-1;z.right[i]=good[z.k[i]]*z.x[i]*((env==3&&i>=32)?-1:1);
 z.fake[i]=r()%2?1:-1;z.cost[i]=r()%2;
 }
}
struct Stats{double life=0,hits[T]={},seen[2]={},ok[2]={};};
int play(const Gene& g,int arm,const Scene& z,int test,Stats *out=nullptr){
 Brain b(g,arm,test);int energy=12,end=T,prior=0;bool seen[K]={};
 for(int t=0;t<T;t++){
 int k=z.k[t],a=b.act(k,z.x[t],test==2),hit=(a==z.right[t]);
 int r=2*hit-1;
 b.feedback(test==3?z.fake[t]:test==4?prior:r,test==2);prior=r;
 energy+=(hit?1:-2)-z.cost[t];
 if(energy<=0&&end==T){end=t+1;if(!out)return end;}
 if(out){out->hits[t]+=hit;if(t<32){out->seen[seen[k]]++;out->ok[seen[k]]+=hit;seen[k]=true;}}
 }
 return end;
}
int main(int argc,char**argv){
 int seed=atoi(argv[1]);
 char name[64];sprintf(name,"runs/%02d.csv",seed);FILE*f=fopen(name,"w");
 sprintf(name,"runs/%02d.bin",seed);FILE*save=fopen(name,"wb");
 for(int env=0;env<4;env++)for(int arm=0;arm<3;arm++){
 mt19937 r(1000+seed),world(6000+seed),tie(8000+seed);normal_distribution<float> normal;
 Gene pop[P],next[P];for(auto&g:pop)for(auto&v:g.v)v=.55f*normal(r);
 Gene orig[8];copy(pop,pop+8,orig);
 for(int gen=0;gen<G;gen++){
 int score[P]={},idx[P];iota(idx,idx+P,0);
 for(int l=0;l<16;l++){Scene z;build(z,env,world);for(int j=0;j<P;j++)score[j]+=play(pop[j],arm,z,0);}
 shuffle(idx,idx+P,tie);stable_sort(idx,idx+P,[&](int i,int j){return score[i]>score[j];});
 for(int j=0;j<P;j++){next[j]=pop[idx[j%8]];for(float&v:next[j].v)if(r()%100<15)v+=.35f*normal(r);}
 copy(next,next+P,pop);
 }
 fwrite(pop,sizeof(Gene),8,save);
 for(int test=0;test<7;test++){
 Stats u;mt19937 eval(50000+seed);
 for(int j=0;j<256;j++){Scene z;build(z,test==6?2:env,eval);for(int i=0;i<8;i++)u.life+=play(test==5?orig[i]:pop[i],arm,z,test,&u);}
 fprintf(f,"%d,%d,%d,%d,%.8f,%.8f,%.8f",seed,env,arm,test,u.life/2048,u.ok[0]/u.seen[0],u.ok[1]/u.seen[1]);
 for(auto v:u.hits)fprintf(f,",%.8f",v/2048);
 fprintf(f,"\n");
 }
 }
 fclose(save);fclose(f);
}
