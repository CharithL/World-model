#include <algorithm>
#include <cmath>
#include <random>
#include <numeric>
#include <cstdio>
#include <cstdlib>
using namespace std;
const int K=6,H=6,P=32,G=60,T=64;
struct Gene{float v[H*(K+H+3)+H+K+6+K*K];};
constexpr int O=H*(K+H+3);
struct Brain{
 const float *a;float h[H]={},dw[K]={},e[K]={};
 float leak,base,mod,retain,trace; float shared[K]={},feat[K];bool extra;int last=0,signal=0;
 Brain(const Gene& g,int arm,int test):a(g.v){
 extra=arm==1;auto p=a+O+H+K;
 leak=.5f+.45f*tanhf(p[0]);base=(arm==2||test==1)?0:.65f*tanhf(p[1]);
 mod=(test==1)?0:1.6f*tanhf(p[2]);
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
 if(extra)for(int j=0;j<K;j++){feat[j]=x*tanhf(a[108+j*K+k]);s+=shared[j]*feat[j];}
 int m=s>=0?1:-1;last=reset?0:m;
 for(int j=0;j<K;j++)e[j]=trace*e[j]+(j==k?x*m:0);
 if(extra)for(int j=0;j<K;j++)feat[j]*=m;return m;
 }
 void feedback(int r,bool reset){
 signal=reset?0:r;
 if(extra)for(int j=0;j<K;j++)shared[j]=clamp(retain*shared[j]+(base+mod*r)*feat[j],-4.f,4.f);
 for(int j=0;j<K;j++)dw[j]=clamp(retain*dw[j]+(base+mod*r)*e[j],-4.f,4.f);
 }
};
int group(int env,int k){return env==1?k:env==2?k%2:0;}
int sign(int k){return (k==1||k==2||k==5)?-1:1;}
struct Scene{int k[T],x[T],right[T],cost[T];};
int bit(mt19937& r){return r()%2?1:-1;}
void build(Scene& z,int env,mt19937& r){
 int state[K],pol[K];
 for(int k=0;k<K;k++){state[k]=bit(r);int p=bit(r);pol[k]=env==3?p:sign(k);}
 for(int t=0;t<T;t++){
 for(int&v:state)if(r()%10==0)v=-v;
 int k=z.k[t]=r()%K;z.x[t]=bit(r);z.cost[t]=r()%2;
 z.right[t]=state[group(env,k)]*pol[k]*z.x[t];
 }
}
int play(const Gene&g,int arm,const Scene&z,int test){
 Brain b(g,arm,test);int energy=12;
 for(int t=0;t<T;t++){
 int a=b.act(z.k[t],z.x[t],test==2),hit=a==z.right[t];
 b.feedback(hit?1:-1,test==2);
 energy+=(hit?1:-2)-z.cost[t];if(energy<=0)return t+1;
 }
 return T;
}
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char filename[64];sprintf(filename,"runs/%02d.bin",seed);FILE*save=fopen(filename,"wb");
 for(int env=0;env<4;env++)for(int arm=0;arm<2;arm++){
 mt19937 r(1000+seed),world(6000+seed),tie(8000+seed);normal_distribution<float> normal;
 Gene pop[P],next[P];for(auto&g:pop)for(auto&v:g.v)v=.55f*normal(r);
 fwrite(pop,sizeof(Gene),8,save);
 for(int gen=0;gen<G;gen++){
 int score[P]={},idx[P];iota(idx,idx+P,0);
 for(int l=0;l<16;l++){Scene z;build(z,env,world);for(int j=0;j<P;j++)score[j]+=play(pop[j],arm,z,0);}
 shuffle(idx,idx+P,tie);stable_sort(idx,idx+P,[&](int i,int j){return score[i]>score[j];});
 for(int j=0;j<P;j++){next[j]=pop[idx[j%8]];for(float&v:next[j].v)if(r()%100<15)v+=.35f*normal(r);}
 copy(next,next+P,pop);
 }
 fwrite(pop,sizeof(Gene),8,save);
 }
 fclose(save);return 0;
}
