#include <algorithm>
#include <random>
#include <cmath>
#include <numeric>
#include <cstdio>
using namespace std;
const int H=8,I=7,T=64,P=32,G=72,N=H*(I+H)+H+4;
struct Gene{float w[N];};
struct Trial{int task,truth,price,sign[4],mag;};
int bit(mt19937&r){return r()%2?1:-1;}
float solve(int k,float*x){
 switch(k){
 case 0:return x[0]+x[1]+x[2]; // food evidence
 case 1:return max(x[0],x[1])-max(x[2],x[3]); // comparative threat
 case 2:return x[3]-x[0]; // displacement
 case 3:return x[0]+x[1]-x[2]-x[3]; // route difference
 case 4:return x[2]>0?x[0]:x[1]; // conditional recall
 default:return x[0]*x[1]; // polarity matching
 }
}
void scene(Trial*z,int k,mt19937&r){
 normal_distribution<float> n;
 for(int t=0;t<T;t++){
 auto&v=z[t];v.task=k<0?r()%5:k;v.price=bit(r);
 float x[4];for(auto &u:x)u=n(r);
 v.truth=solve(v.task,x)>=0?1:-1;
 float sd=r()%2?.22f:.83f;
 for(int j=0;j<4;j++){
 float a[4];for(int l=0;l<4;l++)a[l]=x[l]+sd*n(r);
 float y=solve(v.task,a);v.sign[j]=y>=0?1:-1;
 if(!j)v.mag=1+(abs(y)>.45f)+(abs(y)>1.3f);
 }
 }}
struct Net{
 const float*w;float h[H]={},dw[H]={},last=0,eta,retain;
 Net(const Gene&g,bool off=false):w(g.w){eta=off?0:.15f*tanhf(w[N-1]);retain=.8f+.19f*tanhf(w[N-2]);}
 float decide(const Trial&v,int arm){
 float x[I]={1.f,v.sign[0]*v.mag/3.f,float(v.price),last,0,0,0};
 if(!arm)for(int i=0;i<3;i++)x[4+i]=v.sign[i+1];
 float y[H];float look=w[N-4]+w[N-3]*v.price;
 for(int i=0;i<H;i++){
 auto a=w+i*(H+I);float u=0;
 for(int j=0;j<I;j++)u+=x[j]*a[j];
 for(int j=0;j<H;j++)u+=.35f*h[j]*a[I+j];
 y[i]=u/(1+abs(u));look+=(w[H*(I+H)+i]+dw[i])*y[i];
 }
 copy(y,y+H,h);return look;
 }
 void update(bool ask,int reward){
 last=reward;for(int i=0;i<H;i++)dw[i]=clamp(retain*dw[i]+eta*h[i]*(ask?1:-1)*reward,-1.f,1.f);
 }
};
float cost(int p){return p>0?1.35f:.65f;}
int life(const Gene&g,Trial*z,int arm){
 float energy=22;Net b(g);for(int t=0;t<T;t++){
 auto &v=z[t];bool ask=b.decide(v,arm)>0;bool ok=ask||v.sign[0]==v.truth;
 energy+=(ok?.25f:-3.75f)-(ask?cost(v.price):0.f);
 b.update(ask,ok?1:-1);if(energy<=0)return t+1;
 }return T;
}
