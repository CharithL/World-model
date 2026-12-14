#include <algorithm>
#include <cmath>
#include <cstdio>
#include <numeric>
#include <random>
using namespace std;
const int H=6,I=6,T=64,P=32,G=64,M=H*(I+H)+2*(I+H)+4;
struct Gene{float w[M];};
struct Brain{
 const float *w;float h[H]={},fast[2]={},slow[2]={},last=0,eta,alpha,beta,mix;
 Brain(const Gene&g,bool off=false):w(g.w){
 eta=off?0:2*tanhf(w[M-1]);alpha=.5f+.48f*tanhf(w[M-2]);beta=.86f+.135f*tanhf(w[M-3]);mix=.5f+.5f*tanhf(w[M-4]);
 }
 struct Output{float go,look;int answer;bool sample;};
 Output decide(int a,int b,int price,float reserve){
 float x[I]={1.f,float(a),float(b),float(price),reserve,last},y[H];
 for(int j=0;j<H;j++){
 auto p=w+j*(I+H);float v=0;
 for(int i=0;i<I;i++)v+=p[i]*x[i];
 for(int i=0;i<H;i++)v+=p[i+I]*h[i]*.42f;
 y[j]=v/(1+abs(v));
 }
 copy(y,y+H,h);
 float out[2]={};
 for(int j=0;j<2;j++){
 auto p=w+(H+j)*(I+H);
 for(int i=0;i<I;i++)out[j]+=p[i]*x[i];
 for(int i=0;i<H;i++)out[j]+=p[I+i]*h[i];
 }
 for(int i=0;i<2;i++)out[0]+=x[i+1]*eta*(mix*fast[i]+(1-mix)*slow[i]);
 // Opponent food outputs are +go and -go. Look competes with both.
 return {out[0],out[1],out[0]>=0?1:-1,out[1]>abs(out[0])};
 }
 void feedback(int a,int b,int action,int reward){
 last=reward;
 for(int i=0;i<2;i++){
 float local=(i?b:a)*action*reward;
 fast[i]=alpha*fast[i]+(1-alpha)*local;
 slow[i]=beta*slow[i]+(1-beta)*local;
 }}
};
int bit(mt19937&r){return r()%2?1:-1;}
struct Scene{
 int a[T],b[T],good[T],price[T],ra[T],rb[T];
 void make(mt19937&r,int env,int shift=0){
 int u=bit(r),v=bit(r);
 for(int t=0;t<T;t++){
 int aa=r()%100,bb=r()%100;
 if(aa<(env==2?50:6))u=-u;
 if(bb<(env==2?50:6))v=-v;
 int hi=shift==1?86:97,lo=shift==1?62:shift==2?15:55;
 ra[t]=u;rb[t]=v;
 good[t]=bit(r);price[t]=bit(r);
 a[t]=r()%100<(u==1?hi:lo)?good[t]:-good[t];
 b[t]=r()%100<(v==1?hi:lo)?good[t]:-good[t];
 }}
};
float reserve(float e){return clamp((e-14)/14,-1.f,1.f);}
struct Stat{double hit=0,look=0,unaided=0,trust=0,trustn=0;};
int play(const Gene&g,Scene&z,int env,int test,Stat*st=nullptr){
 Brain b(g,env==1||test==1);float e=17;int end=T;
 for(int t=0;t<T;t++){
 auto o=b.decide(z.a[t],z.b[t],z.price[t],reserve(e));
 bool l=test==2?false:test==3?true:test==6?z.a[t]!=z.b[t]:o.sample;
 int m=l?z.good[t]:o.answer;int r=m==z.good[t]?1:-1;
 if(st){st->hit+=r>0;st->look+=l;st->unaided+=o.answer==z.good[t];
 if(z.a[t]!=z.b[t]&&z.ra[t]!=z.rb[t]){st->trustn++;st->trust+=o.answer==(z.ra[t]>0?z.a[t]:z.b[t]);}}
 b.feedback(z.a[t],z.b[t],m,r);
 if(test==7){fill(b.h,b.h+H,0.f);b.last=0;}
 e+=(r>0?.4f:-3.6f)-(l?(z.price[t]>0?1.45f:.55f):0.f);
 if(e<=0&&end==T){end=t+1;if(!st)return end;}
 }
 return end;
}
