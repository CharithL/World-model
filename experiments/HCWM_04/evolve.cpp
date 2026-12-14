#include <algorithm>
#include <array>
#include <random>
#include <fstream>
#include <cmath>
#include <cassert>
#include <vector>
using namespace std;
unsigned char data0[600][512][14];
using Gene=array<double,5>; // decay, surprise gate, fast decay, fast fraction, exploration
struct Result{double reward,danger,error;};
Result life(Gene g,int id,int env,bool learn=true){
 double sum[10]={},count[10]={},fast[10]={},mass[10]={};
 double score=0,danger=0,error=0;
 bool swap=false;
 for(int t=0;t<512;t++){
  auto d=data0[id][t];
  if(t && ((env==1&&t%64==0)||(env==2&&t%192==0)||(env==3&&d[13]<8)))swap=!swap;
  auto z=d+(swap?4:0);
  int choice=0;double best=-3, pred[4];
  for(int a=0;a<4;a++){
   int j=z[a];
   pred[a]=(1-g[3])*sum[j]/(count[j]+3)+g[3]*fast[j]/(mass[j]+3);
   if(pred[a]>best){best=pred[a];choice=a;}
  }
  if(d[12]<256*g[4])choice=(d[12]%4);
  int j=z[choice],r=int(d[8+choice])-1;
  // Counterbalanced independent reward noise
  if(((d[13]*73+int(data0[id][(t+127)%512][12]))%256)<(env==4?64:26))r=-r;
  score+=r; danger+=r<0;
  double e=abs(r-pred[choice]);error+=e;
  double retain=g[0]*(1-g[1]*max(0.,e-1.));
  for(int i=0;i<10;i++){
   sum[i]*=retain;count[i]*=retain;fast[i]*=g[2];mass[i]*=g[2];
  }
  if(learn){sum[j]+=r;count[j]++;fast[j]+=r;mass[j]++;}
 }
 return {score/512,danger/512,error/512};
}
void clip(Gene&g){
 for(double& x:g)x=clamp(x,0.,1.);
 g[0]=max(.85,g[0]);g[2]=clamp(g[2],.4,.99);g[4]=min(g[4],.32);
}
void run(int job){
 int niche=job/12,rep=job%12;
 mt19937 rng(924+job);
 uniform_real_distribution<double> U;
 normal_distribution<double> N;
 vector<Gene> pop(32);
 for(auto&g:pop)g={.85+.15*U(rng),U(rng),.4+.59*U(rng),U(rng),.32*U(rng)};
 auto drift=pop;
 ofstream f("line"+to_string(job)+".csv");
 auto write=[&](int gen,const char* method,Gene g,int env,int id,Result s){
 f<<job<<','<<niche<<','<<rep<<','<<gen<<','<<method<<','<<env<<','<<id;
 for(double x:g)f<<','<<x;
 f<<','<<s.reward<<','<<s.danger<<','<<s.error<<'\n';};
 auto evaluate=[&](Gene g,int start,int n){
 double v=0;
 for(int k=0;k<n;k++)v+=life(g,start+k,niche==2?k%2:niche).reward;
 return v/n;
 };
 for(int gen=0;gen<60;gen++){
  int start=rng()%353;
  vector<pair<double,int>> rank;
  for(int i=0;i<32;i++)rank.emplace_back(evaluate(pop[i],start,8),i);
  sort(rank.rbegin(),rank.rend());
  if(gen%5==0||gen==59){
   double a=0,b=0;
   for(int i=0;i<32;i++){a+=evaluate(pop[i],360,12);b+=evaluate(drift[i],360,12);}
   write(gen,"validation",pop[rank[0].second],-1,-1,{a/32,b/32,0});
  }
  auto next=pop,neutral=drift;
  for(int i=0;i<32;i++){
    next[i]=pop[rank[i<4?i:rng()%8].second];
    neutral[i]=drift[rng()%32];
    if(i>=4){
     for(int k=0;k<5;k++){
      double delta=N(rng)*array<double,5>{.018,.12,.07,.12,.04}[k];
      next[i][k]+=delta;neutral[i][k]+=delta;
     }
     clip(next[i]);clip(neutral[i]);
    }
  }
  pop=next;drift=neutral;
 }
 auto champion=[&](vector<Gene> &v){
  double best=-2;Gene champ{};
  for(auto g:v){double s=evaluate(g,380,40);if(s>best){best=s;champ=g;}}
  return champ;
 };
 Gene g=champion(pop),d=champion(drift),nogate=g,slow=g;
 nogate[1]=0;slow[3]=0;
 vector<Gene> grid;
 for(double a:{.85,.90,.95,.975,.99,.995,1.})for(double b:{0.,.02,.08,.16})grid.push_back({a,0,.8,0,b});
 auto tuned=champion(grid);
 for(int env=0;env<5;env++)for(int id=420;id<600;id++){
 auto test=[&](const char* name,Gene h){write(60,name,h,env,id,life(h,id,env));};
 test("selected",g);test("neutral",d);test("fixed95",{.95,0,.8,0,0});test("permanent",{1,0,.8,0,0});test("tuned",tuned);test("no_gate",nogate);test("slow_only",slow);
 }
}
int main(){
 ifstream in("worlds.bin",ios::binary);in.read((char*)data0,sizeof(data0));assert(in.gcount()==sizeof(data0));
 #pragma omp parallel for schedule(dynamic)
 for(int j=0;j<36;j++)run(j);
}
