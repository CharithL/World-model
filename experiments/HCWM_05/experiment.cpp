#include <array>
#include <random>
#include <cmath>
#include <fstream>
#include <algorithm>
#include <cassert>
using namespace std;
constexpr int N=12, K=4, H=5, P=32, G=50;
using Gen=array<double,H*5+1>;
struct Task {int x[8][N], y[8];};
Task tasks[5000];
double change(const Gen &g,double x,double y,double w){
 double d=g.back();
 for(int h=0;h<H;h++){auto a=g.data()+h*5;
 d+=a[4]*max(0.,a[0]*x+a[1]*y+a[2]*w+a[3]);}
 return d*.15;
}
double interaction(const Gen& g,double w){
 return (change(g,1,1,w)+change(g,-1,-1,w)-change(g,1,-1,w)-change(g,-1,1,w))/4;
}
// mode 1: delete mixed term at current weight, 2: keep only mixed term,
// 3: classic, 4: remove interaction after clipping, 5: shuffled storage
double run(const Gen &g,int sign,int start,int count,int mode=0,int k=K,double flip=0){
 double result=0;
 for(int id=start;id<start+count;id++){
  const auto &t=tasks[id];double w[N]={};
  for(int a=0;a<k;a++) for(int j=0;j<N;j++){
    int x=t.x[a][j],y=t.y[(a+(mode==5))%k];
    double v=w[j],d=0;
    if(mode==3)d=.2*x*y;
    else if(mode==2)d=interaction(g,v)*x*y;
    else {d=change(g,x,y,v);if(mode==1)d-=interaction(g,v)*x*y;}
    if(mode==4){
     auto next=[&](int b,int c){return clamp(v+change(g,b,c,v),-1.,1.);};
     double m=(next(1,1)+next(-1,-1)-next(1,-1)-next(-1,1))/4;
     w[j]=next(x,y)-m*x*y;
    }else w[j]=clamp(v+d,-1.,1.);
  }
  for(int a=0;a<k;a++){
    double s=0;
    for(int j=0;j<N;j++)s+=w[j]*t.x[a][j]*((j-a+N)%N<flip?-1:1);
    s*=sign*t.y[a];result+=s>1e-10?1:s< -1e-10?0:.5;
  }
 }
 return result/(count*k);
}
void job(int id){
 int sign=id<20?1:-1;
 mt19937 r(1000+id%20);normal_distribution<double> z;
 array<Gen,P> p;for(auto &g:p)for(auto &v:g)v=.45*z(r);
 #ifdef ZERO
 for(auto &g:p)for(int h=0;h<H;h++)g[5*h+1]=0;
 #endif
 auto drift=p;
 ofstream f("run"+to_string(id)+".csv");f.precision(16);
 for(int gen=0;gen<G;gen++){
   int start=r()%2969;
   array<pair<double,int>,P> rank;
   for(int i=0;i<P;i++)rank[i]={run(p[i],sign,start,32),i};
   shuffle(rank.begin(),rank.end(),r);
   stable_sort(rank.begin(),rank.end(),[](auto a,auto b){return a.first>b.first;});
   if(gen%5==0||gen==49){
    for(int b=0;b<2;b++){
     double perf=0,m=0;
     for(auto &g:(b?drift:p)){perf+=run(g,sign,3000,64);m+=interaction(g,0);}
     f<<"history,"<<sign<<','<<id%20<<','<<gen<<','<<b<<','<<perf/P<<','<<m/P<<'\n';
    }
   }
   auto q=p,neutral=drift;
   for(int i=0;i<P;i++){
    q[i]=p[rank[i<4?i:r()%8].second];neutral[i]=drift[r()%P];
    if(i>=4)for(int j=0;j<int(q[i].size());j++){
      double u=(r()%3==0?.18*z(r):0.);
      for(auto v:{&q[i][j],&neutral[i][j]})*v=clamp(*v+u,-3.,3.);
    }
   }
   p=q;drift=neutral;
 }
 for(int b=0;b<2;b++){
  Gen g{};double best=-1;
  for(auto &a:(b?drift:p)){double v=run(a,sign,3100,256);if(v>best){g=a;best=v;}}
  f<<"test,"<<sign<<','<<id%20<<','<<b;
  for(int m=0;m<=5;m++)f<<','<<run(g,sign,3500,1500,m);
  f<<','<<run(g,sign,3500,1500,0,8)<<','<<run(g,sign,3500,1500,0,4,2);
  for(double w:{-.8,-.4,0.,.4,.8})f<<','<<interaction(g,w);
  for(auto &v:g)f<<','<<v;
  f<<'\n';
 }
}
int main(){
 mt19937 r(2525);
 for(auto &t:tasks)for(int a=0;a<8;a++){for(auto &x:t.x[a])x=r()%2?1:-1;t.y[a]=r()%2?1:-1;}
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<40;i++)job(i);
}
