#include <algorithm>
#include <random>
#include <cstdio>
#include <cmath>
#include <numeric>
using namespace std;
const int H=7,I=5,O=4,P=36,G=70,T=48,J=4;
constexpr int M=H*(H+I)+H*O+I*O+5;
struct DNA{float w[M];};
struct Brain{
 const float*w;
 float h[H]={},trace[I][O]={},delta[I][O]={},rate,decay,retain,leak;
 int last=0;
 Brain(const DNA&g,int lesion):w(g.w){
 rate=lesion==1?0:.36f*tanhf(w[M-1]);decay=.5f+.49f*tanhf(w[M-2]);retain=.88f+.119f*tanhf(w[M-3]);leak=.5f+.49f*tanhf(w[M-4]);}
 int act(int side,int cue,int other,int lesion=0,bool block=false){
 float x[I]={1.f,float(side),float(cue),float(other),float(last)};
 float y[H];
 for(int j=0;j<H;j++){
 auto a=w+j*(H+I);float z=0;
 for(int i=0;i<I;i++)z+=a[i]*x[i];
 for(int i=0;i<H;i++)z+=.35f*a[i+I]*h[i];
 y[j]=h[j]+leak*(z/(1+abs(z))-h[j]);
 }
 int best=-1;float hi=-1e8;
 for(int j=block?2:0;j<O;j++){
 auto a=w+H*(H+I)+j*H;float v=0;
 for(int i=0;i<H;i++)v+=a[i]*y[i];
 for(int i=0;i<I;i++)v+=(w[H*(H+I+O)+i*O+j]+delta[i][j])*x[i];
 if(v>hi){hi=v;best=j;}
 }
 if(lesion!=2){copy(y,y+H,h);last=best<2?best*2-1:0;}
 if(rate!=0)for(int i=0;i<I;i++)for(int j=0;j<O;j++)trace[i][j]=decay*trace[i][j]+x[i]*(best==j);
 return best;
 }
 void outcome(int r){
 if(rate!=0)for(int i=0;i<I;i++)for(int j=0;j<O;j++)delta[i][j]=clamp(retain*delta[i][j]+rate*r*trace[i][j],-3.f,3.f);
 }
};
struct Patch{int good,marker,visible,other,ok[J],noise[J];};
int sign(mt19937&r){return r()%2?1:-1;}
struct World{Patch z[T];int map;
 void make(mt19937&r){map=sign(r);for(auto&v:z){
 v.good=sign(r);v.marker=sign(r);v.visible=r()%100<35;v.other=sign(r);
 for(int i=0;i<J;i++){v.ok[i]=r()%4!=0;v.noise[i]=sign(r);}
 }}
};
struct Stat{double blank=0,visible=0,touch=0,known=0,right=0,total=0,hit=0,timeout=0,cost=0,early=0,late=0,ne=0,nl=0;};
int play(const DNA&g,const World&z,int env,int test,Stat*stats=nullptr){
 Brain b(g,test);float energy=18;int end=T;
 for(int t=0;t<T;t++){
 auto &v=z.z[t];int cue=v.visible?v.good:0;
 int map=env==1?z.map:1;
 if(test==5)map=-1;
 if(test==6&&t>=T/2)map=-map;
 int useful=map*v.marker;
 int reward=-1;
 for(int i=0;i<=J;i++){
 int m=b.act(v.marker,cue,v.other,test,test==3);
 if(!i&&stats){
 if(cue){stats->visible++;stats->known+=m<2;}
 else{
 stats->blank++;stats->touch+=m<2;stats->right+=m<2&&2*m-1==useful;
 if(m<2&&t<12){stats->ne++;stats->early+=2*m-1==useful;}
 if(m<2&&t>=36){stats->nl++;stats->late+=2*m-1==useful;}
 }}
 if(m>=2){reward=(m==3?1:-1)==v.good?1:-1;break;}
 if(i==J){if(stats)stats->timeout++;break;}
 energy-=test==7?2.5f:.65f;
 if(stats)stats->cost++;
 bool valid=(2*m-1==useful&&env!=2&&test!=4);
 cue=v.ok[i]?(valid?v.good:v.noise[i]):0;
 }
 b.outcome(reward);energy+=reward==1?.25f:-3.75f;
 if(stats){stats->hit+=reward==1;stats->total++;}
 if(energy<=0&&end==T){end=t+1;if(!stats)return end;}
 }
 return end;
}
#ifndef AUDIT
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char path[80];sprintf(path,"runs/%02d.bin",seed);FILE*f=fopen(path,"wb");
 for(int env=0;env<4;env++){
 mt19937 r(300+seed),w(700+seed),tie(1000+seed);normal_distribution<float> n;
 DNA pop[P],next[P];for(auto&g:pop)for(auto&v:g.w)v=.55f*n(r);
 fwrite(pop,sizeof(DNA),6,f);
 for(int generation=0;generation<G;generation++){
 int score[P]={},idx[P];iota(idx,idx+P,0);
 for(int j=0;j<12;j++){World z;z.make(w);for(int i=0;i<P;i++)score[i]+=play(pop[i],z,env,0);}
 shuffle(idx,idx+P,tie);
 if(env!=3)stable_sort(idx,idx+P,[&](int a,int b){return score[a]>score[b];});
 for(int i=0;i<P;i++){next[i]=pop[idx[i%6]];for(auto&v:next[i].w)if(r()%100<12)v+=.3f*n(r);}
 copy(next,next+P,pop);
 }
 fwrite(pop,sizeof(DNA),6,f);
 }
 fclose(f);
}
#endif
