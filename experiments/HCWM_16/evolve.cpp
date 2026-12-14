#include <cmath>
#include <algorithm>
#include <random>
#include <cstdio>
#include <numeric>
using namespace std;
constexpr int D=100,H=16,T=192,P=16,G=24;
struct Gene{float w,rate,decay,gate,carry,inhibit;};
int width(Gene g){return clamp(int(roundf(g.w)),1,H);}
struct World{
 float x[T][D],init[H][D];int q[T];
 void make(mt19937&r,int k){
 normal_distribution<float> n;float load[D][8];
 for(auto&v:load){float s=0;for(float&z:v)z=n(r);for(int i=0;i<k;i++)s+=v[i]*v[i];for(float&z:v)z/=sqrtf(s);}
 for(auto&v:init)for(float&z:v)z=n(r)*.01f;
 for(int t=0;t<T;t++){
 float y[8];for(auto&v:y)v=n(r);
 for(int i=0;i<D;i++){float v=.45f*n(r);for(int j=0;j<k;j++)v+=y[j]*load[i][j];x[t][i]=v*.1f;}
 q[t]=r()%D;
 }
 }
};
struct Result{int life,hit;float expense;};
float dot(float*a,float*b){float z=0;for(int i=0;i<D;i++)z+=a[i]*b[i];return z;}
Result life(Gene g,World&world,int cost,bool frozen=false){
 int h=width(g);float w[H][D],tr[H]={},e=23,expense=0;int end=T,hit=0;
 for(int j=0;j<h;j++)copy(world.init[j],world.init[j]+D,w[j]);
 for(int t=0;t<T;t++){
 float* x=world.x[t];int q=world.q[t];float act[H],err[D],pred=0;
 copy(x,x+D,err);
 for(int j=0;j<h;j++){
 err[q]=0;float masked=dot(err,w[j]);err[q]=x[q];act[j]=dot(x,w[j]);
 pred+=masked*w[j][q];
 }
 int ok=(pred>=0)==(x[q]>=0);hit+=ok;
 for(int j=0;j<h;j++)for(int i=0;i<D;i++)err[i]-=g.inhibit*act[j]*w[j][i];
 float update=0;
 if(!frozen)for(int j=0;j<h;j++){
 tr[j]=g.carry*tr[j]+(1-g.carry)*act[j];
 float a=g.rate*(1+g.gate*(ok?1:-1))*tr[j];
 for(int i=0;i<D;i++){
 float v=a*err[i]-g.rate*g.decay*w[j][i];
 w[j][i]+=v;update+=abs(v);
 }
 float norm=dot(w[j],w[j]);if(norm>2){float f=sqrtf(2/norm);for(float&v:w[j])v*=f;}
 }
 float charge=cost*(.016f*h+.018f*update);
 expense+=charge;e+=(ok?.50f:-1.f)-charge;
 if(e<=0&&end==T)end=t+1;
 }
 return {end,hit,expense};
}
void bound(Gene&g){
 g.w=clamp(g.w,1.f,16.f);g.rate=clamp(g.rate,.005f,.42f);g.decay=clamp(g.decay,.001f,.07f);
 g.gate=clamp(g.gate,-.8f,.8f);g.carry=clamp(g.carry,0.f,.9f);g.inhibit=clamp(g.inhibit,.55f,1.4f);
}
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char path[80];sprintf(path,"finalruns/%02d.csv",seed);FILE*f=fopen(path,"w");
 for(int k:{1,3,8})for(int cost:{0,1}){
 mt19937 r(500+seed),world(600+seed);normal_distribution<float> n;Gene pop[P],next[P],found[4];
 for(auto &g:pop){g={float(r()%16+1),.16f+.07f*n(r),.025f+.02f*n(r),.3f*n(r),.3f+.25f*n(r),1+.15f*n(r)};bound(g);}
 copy(pop,pop+4,found);
 World w;
 for(int gen=0;gen<G;gen++){
 int score[P]={},ix[P];iota(ix,ix+P,0);
 for(int a=0;a<4;a++){w.make(world,k);for(int i=0;i<P;i++)score[i]+=life(pop[i],w,cost).life;}
 shuffle(ix,ix+P,r);stable_sort(ix,ix+P,[&](int a,int b){return score[a]>score[b];});
 for(int i=0;i<P;i++){
 Gene g=pop[ix[i%4]];g.w+=n(r)*1.3f;g.rate+=n(r)*.032f;g.decay+=n(r)*.005f;g.gate+=n(r)*.08f;g.carry+=n(r)*.07f;g.inhibit+=n(r)*.06f;bound(g);next[i]=g;
 }
 copy(next,next+P,pop);
 }
 for(int test=0;test<3;test++)for(int i=0;i<4;i++){
 Gene g=test==2?found[i]:pop[i];mt19937 eval(2000+seed);float duration=0,accuracy=0,expense=0;
 for(int a=0;a<24;a++){w.make(eval,k);auto u=life(g,w,cost,test==1);duration+=u.life;accuracy+=u.hit;expense+=u.expense;}
 fprintf(f,"%d,%d,%d,%d,%d,%d,%f,%f,%f,%f,%f,%f,%f,%f\n",seed,k,cost,test,i,width(g),g.rate,g.decay,g.gate,g.carry,g.inhibit,duration/24,accuracy/(24*T),expense/(24*T));
 }
 }
 fclose(f);
}
