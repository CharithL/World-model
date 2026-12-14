#include "core.hpp"
// The same binary task evidence, with a context sign. No damage flags.
struct Monitor{
 float h[H]={},weight[3]={},track[2]={};int past=0,r=0;
 const float*w;int arm;
 Monitor(Gene &g,int a):w(g.w),arm(a){}
 int decide(int context,int answer){
 float x[I]={1.f,float(context),float(answer),float(r),float(past==1),float(past==2)};
 if(arm==1)x[1]=0;
 float y[H];
 for(int j=0;j<H;j++){
 auto p=w+j*(I+H);float v=0;
 for(int i=0;i<I;i++)v+=p[i]*x[i];
 for(int i=0;i<H;i++)v+=.48f*p[i+I]*h[i];
 y[j]=v/(1+abs(v));
 }
 copy(y,y+H,h);float best=-1e8;int m=0;
 for(int j=0;j<3;j++){
 auto p=w+(H+j)*(I+H);float z=weight[j];
 for(int i=0;i<I;i++)z+=p[i]*x[i];
 for(int i=0;i<H;i++)z+=p[i+I]*y[i];
 if(z>best){best=z;m=j;}
 }return m;
 }
 void learn(int a,int reward){
 past=a;r=reward;
 for(int j=0;j<3;j++)weight[j]=(.7f+.28f*tanhf(w[N-2]))*weight[j]+1.5f*tanhf(w[N-1])*reward*(j==a);
 }
};
struct Block{
 int c[12],answer[12],wrong[12],cause;
 void make(mt19937&r,int mode=0){
 cause=r()%3;int local=bit(r);
 int idx[12];iota(idx,idx+12,0);shuffle(idx,idx+12,r);
 for(int j=0;j<12;j++){
 int t=idx[j];c[t]=j<6?local:-local;
 wrong[t]=0;answer[t]=bit(r);
 }
 // random placement of three errors. Same total in both classes.
 if(cause==1){for(int j=0;j<3;j++)wrong[idx[j]]=1;}
 if(cause==2){wrong[idx[0]]=wrong[idx[1]]=wrong[idx[6]]=1;}
 }};
struct Life{Block b[9];void make(mt19937&r){for(auto&z:b)z.make(r);}};
int predict(Monitor&m,const Block&b,int gap=0){
 for(int j=0;j<12;j++){m.decide(b.c[j],b.answer[j]);m.learn(0,b.wrong[j]?-1:1);}
 for(int j=0;j<gap;j++){m.decide(0,1);m.learn(0,1);}
 return m.decide(0,b.answer[0]);
}
int play2(Gene&g,const Life&life,int arm){
 // During a foraging trip, 12 cheap calibration outcomes precede one consequential choice.
 int e=6;
 for(int i=0;i<9;i++){
 Monitor m(g,arm);int action=predict(m,life.b[i]);
 if(action!=life.b[i].cause)e-=2;
 if(e<=0)return i+1;
 }return 9;
}
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char s[80];sprintf(s,"runs/%02d.scope",seed);auto f=fopen(s,"w");sprintf(s,"runs/%02d.scopebin",seed);auto save=fopen(s,"wb");
 for(int arm=0;arm<2;arm++){
 mt19937 r(1400+seed),tie(3600+seed),world(2100+seed);
 normal_distribution<float> n;Gene pop[P],next[P];for(auto&g:pop)for(auto&v:g.w)v=.6*n(r);
 for(int gen=0;gen<90;gen++){
 int sc[P]={},ix[P];iota(ix,ix+P,0);
 for(int j=0;j<14;j++){Life l;l.make(world);for(int i=0;i<P;i++)sc[i]+=play2(pop[i],l,arm);}
 shuffle(ix,ix+P,tie);stable_sort(ix,ix+P,[&](int i,int j){return sc[i]>sc[j];});
 for(int j=0;j<P;j++){next[j]=pop[ix[j%8]];for(auto&v:next[j].w)if(r()%100<14)v+=.36f*n(r);}
 copy(next,next+P,pop);
 }
 fwrite(pop,sizeof(Gene),8,save);mt19937 eval(73000+seed);
 int counts[3][2][3]={};
 for(int i=0;i<1024;i++){
 Block b;b.make(eval);int ids[12];iota(ids,ids+12,0);shuffle(ids,ids+12,eval);int sign=bit(eval);
 for(int j=0;j<12;j++){b.c[ids[j]]=j<6?sign:-sign;b.wrong[ids[j]]=j<3;}
 // matched histories. Exchange context only, including one previous error.
 for(int k=0;k<2;k++){
 for(int j=0;j<8;j++)for(int gap=0;gap<3;gap++){
 Monitor m(pop[j],arm);counts[gap][k][predict(m,b,gap==2?4:gap)]++;
 }
 swap(b.c[ids[2]],b.c[ids[6]]);
 }
 }
 for(int gap=0;gap<3;gap++)for(int k=0;k<2;k++)fprintf(f,"%d,%d,%d,%d,%d,%d\n",arm,gap,k,counts[gap][k][0],counts[gap][k][1],counts[gap][k][2]);
 }
 fclose(f);fclose(save);
}
