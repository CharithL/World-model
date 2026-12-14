#define main original
#include "sim.cpp"
#undef main
struct Params{float p[6];};
struct Agent{
 float recent[K]={},memory[K]={},last[K]={},links[K][K]={};
 float trace,retention,gain,decay,own,lrate;int mode;
 Agent(Params g,int a):mode(a){
 trace=.5+.5*tanhf(g.p[0]);retention=.5+.5*tanhf(g.p[1]);gain=4*tanhf(g.p[2]);decay=.5+.5*tanhf(g.p[3]);own=2*tanhf(g.p[4]);lrate=tanhf(g.p[5]);}
 int act(int k,int x){
 float z=own*last[k];for(int j=0;j<K;j++)z+=gain*links[k][j]*memory[j];return x*z>=0?1:-1;
 }
 void observe(int k,int x,int choice,int reward){
 float y=x*choice*reward;
 for(int j=0;j<K;j++){
 if(mode!=1&&j!=k){
 float u=clamp(retention*links[k][j]+lrate*y*recent[j],-1.f,1.f);
 links[k][j]=links[j][k]=u;
 }
 last[j]*=decay;memory[j]*=decay;recent[j]*=trace;
 }
 last[k]=y;memory[k]+=y;recent[k]=y;
 }
};
int play2(Params g,const Scene&z,int mode=0){
 Agent b(g,mode);int energy=12;
 for(int t=0;t<T;t++){
 int k=z.k[t],x=z.x[t],m=b.act(k,x),hit=m==z.right[t];
 b.observe(k,x,m,2*hit-1);energy+=(hit?1:-2)-z.cost[t];if(energy<=0)return t+1;
 }return T;
}
void step(Agent&b,int k,int x,int polarity){int a=b.act(k,x);b.observe(k,x,a,a*x*polarity);}
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char path[64];sprintf(path,"runs/%02d.lat",seed);FILE*f=fopen(path,"w");
 for(int env:{3,1}){
 mt19937 r(1000+seed),world(6000+seed),tie(8000+seed);normal_distribution<float> normal;
 Params pop[P],next[P];for(auto&g:pop)for(auto&v:g.p)v=.55f*normal(r);
 Params orig[8];copy(pop,pop+8,orig);
 for(int gen=0;gen<G;gen++){
 int score[P]={},idx[P];iota(idx,idx+P,0);
 for(int l=0;l<16;l++){Scene z;build(z,env,world);for(int j=0;j<P;j++)score[j]+=play2(pop[j],z);}
 shuffle(idx,idx+P,tie);stable_sort(idx,idx+P,[&](int i,int j){return score[i]>score[j];});
 for(int j=0;j<P;j++){next[j]=pop[idx[j%8]];for(float&v:next[j].p)if(r()%100<15)v+=.35f*normal(r);}
 copy(next,next+P,pop);
 }
 for(int i=0;i<8;i++)for(int mode=0;mode<4;mode++){
 Params g=mode==2?orig[i]:pop[i];mt19937 w(50000+seed);double life=0;
 for(int j=0;j<256;j++){Scene z;build(z,env,w);life+=play2(g,z,mode);}
 for(int regime=0;regime<2;regime++){
 mt19937 eval(80000+seed);double hit[2]={},change=0,agreement=0;
 for(int j=0;j<512;j++){
 int pol[K],state[]={bit(eval),bit(eval)},order[K];for(auto &v:pol)v=bit(eval);
 int a=eval()%K,b=(a+1+eval()%5)%K,x=bit(eval),y=bit(eval);
 Agent h(g,mode);iota(order,order+K,0);
 if(!regime){
 for(int i2=0;i2<18;i2++){if(i2%K==0)shuffle(order,order+K,eval);int k=order[i2%K];step(h,k,bit(eval),pol[k]*state[0]);}
 }else{
 for(int i2=0;i2<32;i2++){if(eval()%10==0)state[0]*=-1;int k=eval()%K;step(h,k,bit(eval),pol[k]*state[0]);}
 }
 if(mode==3)for(auto &row:h.links)for(auto &v:row)v=0;
 agreement+=(h.links[a][b]*pol[a]*pol[b]*h.gain>0)+.5*(h.links[a][b]*h.gain==0);
 int acts[2];for(int rev=0;rev<2;rev++){
 Agent c=h;int s=state[0]*(1-2*rev);step(c,a,x,s*pol[a]);acts[rev]=c.act(b,y);hit[rev]+=acts[rev]==s*pol[b]*y;
 }change+=acts[0]!=acts[1];
 }
 fprintf(f,"%d,%d,%d,%d,%d,%.8f,%.8f,%.8f,%.8f,%.8f",seed,env,i,mode,regime,life/256,hit[0]/512,hit[1]/512,change/512,agreement/512);
 for(auto v:g.p)fprintf(f,",%.9g",v);
 fprintf(f,"\n");
 }
 }
 }
 fclose(f);
}
