#include <cstdio>
#include <algorithm>
#include <numeric>
#include <cmath>
#include <random>
using namespace std;
constexpr int H=8,I=6,P=32,G=72,T=72,N=H*(I+H)+3*(H+I)+4;
struct Gene{float w[N];};
struct Brain{
 const float *w;float h[H]={},v[3]={},slow[3]={};int prev=0,r=0,arm;float eta,alpha,beta,mix;
 Brain(const Gene&g,int k):w(g.w),arm(k){
 eta=arm==0?3*tanhf(w[N-1]):0;alpha=.5f+.47f*tanhf(w[N-2]);beta=.82f+.17f*tanhf(w[N-3]);mix=.5f+.49f*tanhf(w[N-4]);}
 int choose(int m,int strength,float *out=nullptr){
 float x[I]={1.f,m*strength/3.f,float(r),float(prev==0),float(prev==1),float(prev==2)},y[H];
 for(int j=0;j<H;j++){
 auto a=w+j*(I+H);float z=0;
 for(int i=0;i<I;i++)z+=x[i]*a[i];
 for(int i=0;i<H;i++)z+=.48f*a[i+I]*h[i];
 y[j]=z/(1+abs(z));
 }
 if(arm!=2)copy(y,y+H,h);
 int best=0;float hi=-1e9;
 for(int j=0;j<3;j++){
 auto a=w+(H+j)*(I+H);float z=eta*(mix*v[j]+(1-mix)*slow[j]);
 for(int i=0;i<I;i++)z+=x[i]*a[i];
 for(int i=0;i<H;i++)z+=y[i]*a[i+I];
 if(out)out[j]=z;
 if(z>hi){hi=z;best=j;}
 }
 return best;
 }
 void learn(int action,int reward){
 prev=action;r=reward;
 for(int j=0;j<3;j++){
 v[j]=alpha*v[j]+(1-alpha)*(j==action)*reward;
 slow[j]=beta*slow[j]+(1-beta)*(j==action)*reward;
 }}
};
struct Trial{int task,truth,mag,flip,base,mode;};
int bit(mt19937&r){return r()%2?1:-1;}
void scene(Trial*z,mt19937&r,bool held){
 int mode=r()%3;
 for(int t=0;t<T;t++){
 if(r()%100<8)mode=(mode+1+r()%2)%3;
 int x=bit(r)*(1+r()%3),y=bit(r)*(1+r()%3),b=bit(r),k=r()%4;
 if(held)k=4;
 int u=k==0?x:k==1?x+y:k==2?x-y:k==3?(b>0?x:y):x*y;
 if(!u)u=b;
 z[t]={k,u>0?1:-1,min(3,abs(u)),r()%100<57,r()%100<3,mode};
 }}
// Stream of task evidence -> sensory transmission -> single delay register -> answer.
int response(const Trial&t,int a,int state,int remap=0){
 if(remap&&a)a=3-a;
 int sensory=t.truth*((state==1&&t.flip&&a!=1)?-1:1);
 int stored=sensory*((state==2&&t.flip&&a!=2)?-1:1);
 return t.base?-stored:stored;
}
int run(const Gene&g,int arm,Trial*z){
 Brain b(g,arm);float e=20;
 for(int t=0;t<T;t++){
 auto&u=z[t];int a=b.choose(response(u,0,u.mode),u.mag);
 int reward=response(u,a,u.mode)==u.truth?1:-1;b.learn(a,reward);
 e+=(reward==1?.42f:-3.58f)-(a?.56f:0.f);if(e<=0)return t+1;
 }return T;
}
