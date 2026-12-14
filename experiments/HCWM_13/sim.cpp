#include <cmath>
#include <algorithm>
#include <random>
#include <numeric>
#include <vector>
using namespace std;
constexpr int H=10,I=21,L=9,P=32,G=60,N=H*(I+H)+H*3+6;
struct DNA{float w[N];};
static_assert(sizeof(DNA)==4*N);
int wrap(int x){return (x+90)%9;}
struct Net{
 float h[H]={},d[H][H]={},trace[H]={},leak,eta,decay,inhib,rec,keep;
 const float *w;
 Net(const DNA &g,bool plastic):w(g.w){
 auto a=w+N-6;
 leak=.5f+.45f*tanhf(a[0]);eta=plastic?.16f*tanhf(a[1]):0;
 decay=.5f+.48f*tanhf(a[2]);inhib=.5f+.5f*tanhf(a[3]);rec=.95f+.85f*tanhf(a[4]);keep=.85f+.145f*tanhf(a[5]);
 }
 int step(int f,int p,int m,bool vis){
 float y[H],avg=0;
 for(int i=0;i<H;i++){
 auto a=w+i*(I+H);
 float v=a[20]+m*a[18]+vis*a[19];
 if(vis)v+=a[f]+a[p+9];
 float z=0;
 for(int j=0;j<H;j++)z+=(a[I+j]+d[i][j])*h[j];
 y[i]=v+.32f*rec*z;avg+=y[i];
 }
 for(int i=0;i<H;i++){
 float u=y[i]-inhib*avg/H;
 y[i]=h[i]+leak*(u/(1+abs(u))-h[i]);
 }
 if(eta!=0){
 for(int j=0;j<H;j++)trace[j]=decay*trace[j]+(1-decay)*h[j];
 for(int i=0;i<H;i++)for(int j=0;j<H;j++)d[i][j]=clamp(keep*d[i][j]+eta*y[i]*trace[j],-1.f,1.f);
 }
 copy(y,y+H,h);
 float best=-1e9;int move=0;
 for(int k=0;k<3;k++){float s=0;for(int j=0;j<H;j++)s+=h[j]*w[H*(I+H)+k*H+j];if(s>best){best=s;move=k-1;}}
 return move;
 }
};
float life(const DNA &g,int seed,bool plast,int gap){
 mt19937 rng(seed);Net net(g,plast);
 int f=1+rng()%8,p=1+rng()%8,m=0,e=30;
 int v=rng()%2?1:-1,b=rng()%2?1:-1,phase=rng()%(4+gap);
 for(int t=0;t<100;t++){
 m=net.step(f,p,m,(t+phase)%(4+gap)<4);
 f=wrap(f+v-m);p=wrap(p+b-m);
 e--;
 if(!f){e+=9;f=1+rng()%8;v=rng()%2?1:-1;}
 if(!p){e-=10;p=1+rng()%8;b=rng()%2?1:-1;}
 if(e<=0)return t+1;
 }
 return 100;
}
extern "C" void evolve(int seed,int arm,DNA *out,float *log){
 mt19937 r(13000+seed),env(18000+seed),pick(21000+seed);
 normal_distribution<float> norm;
 DNA a[P],c[P];for(auto &g:a)for(auto &v:g.w)v=norm(r);
 copy(a,a+P,out);
 for(int t=0;t<G;t++){
 int seeds[16];for(auto &v:seeds)v=env();
 float fit[P]={};int ids[P];iota(ids,ids+P,0);
 for(int i=0;i<P;i++)for(auto v:seeds)fit[i]+=life(a[i],v,arm!=2,3)/16;
 log[t]=accumulate(fit,fit+P,0.f)/P;
 shuffle(ids,ids+P,pick);
 if(arm!=1)stable_sort(ids,ids+P,[&](int i,int j){return fit[i]>fit[j];});
 for(int i=0;i<P;i++){
 c[i]=a[ids[i%8]];
 for(auto &v:c[i].w)if(r()%100<12)v+=.32f*norm(r);
 }
 copy(c,c+P,a);
 }
 copy(a,a+P,out+P);
}
extern "C" float evaluate(DNA *g,int seed,int plast,int gap){
 float sum=0;for(int i=0;i<256;i++)sum+=life(*g,seed+i,plast,gap);return sum/256;
}
extern "C" void replay(DNA *g,int *x,int n,int steps,int plast,float *out){
 for(int i=0;i<n;i++){
 Net net(*g,plast);
 for(int t=0;t<steps;t++,x+=4)net.step(x[0],x[1],x[2],x[3]);
 for(auto v:net.h)*out++=v;
 }
}
