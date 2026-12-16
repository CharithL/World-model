#pragma once
#include <bits/stdc++.h>
#include <omp.h>
using namespace std;
using U=uint64_t;
constexpr int K=9, D=1024, N=1072, CAL=262144, LOOK=64;
constexpr double MID=.87, PRICE=.875, INF=1e90;
constexpr int PA[9]={0,0,0,0,0,0,1,2,0}, PB[9]={4,4,4,4,4,4,3,3,5};
using Vec=array<double,K>;
double clip(double x){return clamp(x,-.04,.04);}
int act(double d,double price=PRICE){
    if(MID+abs(d)<=price)return 0;
    return d>=0?1:-1;
}
struct RNG {
    U s;
    U next(){
        U z=(s+=0x9e3779b97f4a7c15ULL);
        z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
        z=(z^(z>>27))*0x94d049bb133111ebULL;
        return z^(z>>31);
    }
    double uniform(){return (next()>>11)*0x1p-53;}
};
U seed(int ph,int cell,int life,int role){
    RNG x{0x6b9423a5c41de917ULL ^ (U(ph)<<52) ^ (U(cell)<<44) ^ (U(life)<<12) ^ U(role)};
    return x.next();
}
struct Row {
    int n[4]{}; // arithmetic wins, misses, source wins, misses
    int size()const{return n[0]+n[1]+n[2]+n[3];}
    double sum()const{return .13*(n[0]-n[2])-.87*(n[1]-n[3]);}
    double mean()const{return sum()/max(1,size());}
    void add(const Row& a,int s=1){for(int j=0;j<4;j++)n[j]+=s*a.n[j];}
};
struct Obs {
    Row x[K];
    Obs& add(const Obs&a,int s=1){for(int k=0;k<K;k++)x[k].add(a.x[k],s);return *this;}
};
struct LogQ{
    double z[4];
    LogQ(double d=0):z{log(MID+d),log(.13-d),log(MID-d),log(.13+d)}{}
    double operator()(const Row&r)const{
        return r.n[0]*z[0]+r.n[1]*z[1]+r.n[2]*z[2]+r.n[3]*z[3];
    }
};
const array<LogQ,5> knot={LogQ(-.04),LogQ(-.02),LogQ(0),LogQ(.02),LogQ(.04)};
double ll(const Obs&o,const Vec&m){
    double v=0;
    for(int k=0;k<K;k++)v+=LogQ(m[k])(o.x[k]);
    return v;
}
struct Law{
    Vec mass{},truth[2]{};
    int mask=0,altSign=1;
    array<int,9> raw{};
    U limit[9]{};
    array<unsigned char,4096> lut{};
    Law(int cell,RNG r){
        iota(raw.begin(),raw.end(),0);
        for(int i=8;i;i--)swap(raw[i],raw[int(r.uniform()*(i+1))]);
        auto bin=[](int k,double p){
            const int co[]={1,8,28,56,70,56,28,8,1};
            return co[k]*pow(p,k)*pow(1-p,8-k);
        };
        int i=0,j=0;
        for(int k=0;k<K;k++){
            int u=raw[k];if(u==PA[cell])i=k;if(u==PB[cell])j=k;
            double h=bin(u,.42),l=bin(u,.18);
            mass[k]=cell==1?bin(u,.4488):(h+l)/2;
            double m=(cell==1||cell==4)?0:.04*(h-l)/(h+l);
            truth[0][k]=m;
            truth[1][k]=cell==2?-m:cell==3?.5*m:m;
        }
        mask=(1<<i)|(1<<j);
        if(cell>=5){
            auto& b=truth[0];double flow=min(mass[i],mass[j])*(b[j]-b[i]);
            truth[1][i]+=flow/mass[i];truth[1][j]-=flow/mass[j];
        }
        double cum=0,delta=0;
        for(int k=0;k<K;k++){
            cum+=mass[k];
            limit[k]=k==8?~U(0):U(cum*0x1p64);
            delta+=mass[k]*(max(0.,act(truth[0][k])*truth[1][k]-.005)-max(0.,-act(truth[0][k])*truth[1][k]-.005));
        }
        if(delta<0)altSign=-1;
        for(int a=0;a<4096;a++){int k=0;while(k<8&&(U(a)<<52)>=limit[k])k++;lut[a]=k;}
    }
    inline int draw(U v)const{int k=lut[v>>52];while(k<8&&v>=limit[k])++k;return k;}
};
struct Unit{
    Obs audit;
    int freeN[K]{};
    int alt=0;
};
struct Stream{
    Law law,cal;
    vector<Unit> u;
    Vec b{};
    int permMask,placebo=0;
    int ca8=0;
    Stream(int ph,int cell,int id):law(cell,{seed(ph,cell,id,1)}),cal(0,{seed(ph,cell,id,1)}),u(N){
        RNG a{seed(ph,cell,id,2)}, x{seed(ph,cell,id,3)}, sw{seed(ph,cell,id,4)}, pl{seed(ph,cell,id,5)};
        Obs base;
        auto sample=[](const Law&g,int alt,RNG&r,Obs&obs,int*f,int total){
            U edge[9][2];
            for(int k=0;k<K;k++)for(int j=0;j<2;j++)edge[k][j]=U((MID+(1-2*j)*g.truth[alt][k])*0x1p61);
            for(int l=0;l<total;l++){
                int k=g.draw(r.next());U v=r.next();
                if(f && (v&3)){++f[k];continue;}
                int j=(v>>2)&1;
                obs.x[k].n[2*j+((v>>3)>=edge[k][j])]++;
            }
        };
        sample(cal,0,a,base,nullptr,CAL);
        permMask=law.mask;
        for(int k=0;k<K;k++){b[k]=clip(base.x[k].mean());if(cal.raw[k]==8)ca8=act(b[k])!=1;}
        while(__builtin_popcount(unsigned(placebo))<2)placebo|=(1<<int(9*pl.uniform()))&~permMask;
        bool moving=cell==2||cell==3||cell>=5;
        int alt=moving&&(sw.uniform()<.5);
        for(int t=0;t<N;t++){
            if(moving&&t&&t%2==0&&sw.uniform()<1./67)alt^=1;
            u[t].alt=alt;sample(law,alt,x,u[t].audit,u[t].freeN,D);
        }
    }
};
// All policies below are functions only of b and the chronological audit counts.
// Truth and free actions are evaluated by a separate scorer.
struct Stats{
    vector<Obs> pre;
    Stats(const vector<Unit>&s):pre(N+1){for(int t=0;t<N;t++){pre[t+1]=pre[t];pre[t+1].add(s[t].audit);}}
    Obs last(int t,int n)const{Obs o=pre[t];return o.add(pre[max(0,t-n)],-1);}
};
int wrong(const Vec&m,const Vec&b){
    int w=0;for(int k=0;k<K;k++)if(act(m[k])*b[k]<0)w|=1<<k;return w;
}
