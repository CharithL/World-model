#pragma once
#include "world.hpp"
struct Forecast{
    Vec m{};
    int id=0;
};
struct Candidate{
    double score=-INF,r=1;
    int mask=0,w=0;
    Vec e{};
};
struct Look{
    Candidate best,shortOnly;
    double r=1,raw=1,oracle=-INF;
};
struct Family{
    Vec b;
    LogQ table[41][K];
    explicit Family(Vec v):b(v){
        for(int j=0;j<=40;j++)for(int k=0;k<K;k++)table[j][k]=LogQ((j-20)*.05*b[k]);
    }
    double logp(const Obs&o,int i)const{
        double v=0;for(int k=0;k<K;k++)v+=table[i][k](o.x[k]);return v;
    }
    // Concavity of Bernoulli log likelihood allows binary search for the best grid slope.
    int fit(const Obs&o)const{
        int l=0,h=40;
        while(l<h){
            int u=(l+h)>>1;
            if(logp(o,u+1)>=logp(o,u))l=u+1;
            else h=u;
        }return l;
    }
    Look scan(const Stats&s,int t,int age,const Vec*oracle=nullptr)const{
        Look a;
        for(int w:{4,8,16,32,64}){
            if(age<w)break;
            Obs o=s.last(t,w);
            int j=fit(o);double pure=logp(o,j);
            Candidate c;c.w=w;c.r=.05*(j-20);c.e=b;
            double mix=0;
            for(int k=0;k<K;k++){
                const Row&row=o.x[k];double b0=table[40][k](row);
                double z[5],hi=-INF;
                for(int i=0;i<5;i++){z[i]=knot[i](row);hi=max(hi,z[i]);}
                double sum=0;
                for(double v:z)sum+=exp(v-hi);
                // Prior 85% unchanged, 15% uniform over five row hypotheses.
                double local=hi+log(.03*sum),stay=b0+log(.85);
                mix+=max(local,stay)+log1p(exp(-abs(local-stay)));
                if(local>stay&&row.size()>=32){
                    c.mask|=1<<k;c.e[k]=clip(row.mean());
                }
            }
            c.score=mix-pure;
            if(oracle)a.oracle=max(a.oracle,ll(o,*oracle)-pure);
            if(c.mask&&c.score>a.best.score)a.best=c;
            if(w==8&&c.mask)a.shortOnly=c;
            if(w==4)a.raw=c.r;
            if(w==4||w==16){
                bool global=(pure-logp(o,40)>6&&pure-mix>1);
                // Trust a decisive short reversal over a slower stale estimate.
                if(global&&(w==4||a.r==1))a.r=c.r;
            }
        }return a;
    }
};
struct Cache {
    vector<Look> q;
    Cache(const Stats&s,Vec b,const Vec*oracle=nullptr):q(N+1){
        Family f(b);
        for(int t=4;t<=N;t++)q[t]=f.scan(s,t,t,oracle);
    }
};
Vec scale(Vec v,double r){for(double&x:v)x*=r;return v;}
enum Mode{OVERWRITE,RESET,ARCHIVE};
enum Ablation{FULL,FROZEN,SCALED,SINGLE,RAW};
struct Map{
    Vec m{};
    int id=0,mask=0;
    Obs learning{};
    void refine(const Obs&o){
        for(int k=0;k<K;k++)if(mask&(1<<k)){
            learning.x[k].add(o.x[k]);m[k]=clip(learning.x[k].mean());
        }
    }
    void scrub(int k,double d){
        m[k]=d;learning.x[k]=Row{};mask&=~(1<<k);
    }
};
struct Agent{
    Mode mode;
    double cut,h,fac=1;
    Ablation ab;
    Map live,spare;
    bool memory=false;
    int created=0,reused=0,age=0;
    double run=0;
    Agent(Vec b,Mode a,double c,double threshold,Ablation z=FULL):mode(a),cut(c),h(threshold),ab(z){live.m=b;}
    Forecast predict()const{return {scale(live.m,fac),live.id};}
    void advance(const Obs&o,const Stats&s,int t,const Cache&cache,bool blocked=false){
        ++age;
        if(memory){
            run=max(0.,run+ll(o,spare.m)-ll(o,live.m));
            if(run>=h&&!blocked){
                swap(live,spare);age=0;run=0;fac=1;++reused;
                if(mode==RESET){memory=false;spare=Map{};}
                return;
            }
            if(ab!=FROZEN&&live.id&&run<1.)live.refine(o);
            return;
        }
        if(ab!=FROZEN&&live.id)live.refine(o);
        // In a single-map agent the live shape changes. Never consult a cached baseline after overwrite.
        if(age<4){fac=1;return;}
        Look a=(!live.id&&(age==t||age>=64))?cache.q[t]:Family(live.m).scan(s,t,age);
        fac=ab==RAW?a.raw:a.r;
        Candidate c=ab==SINGLE?a.shortOnly:a.best;
        if(c.score<=cut||!c.mask)return;
        if(mode!=OVERWRITE){spare=live;memory=true;}
        Map v;v.id=++created;v.m=c.e;v.mask=c.mask;v.learning=s.last(t,c.w);
        for(int k=0;k<K;k++)if(!(c.mask&(1<<k))){
            v.learning.x[k]=Row{};
            if(ab==SCALED)v.m[k]*=c.r;
        }
        live=v;run=0;fac=1;age=0;
    }
};
struct Simple{
    int type,w,mask,age=0;
    double lambda,r=1,decay[1025]{};
    Vec m;
    Simple(Vec b,int kind,int length,double L=0,int M=511):type(kind),w(length),mask(M),lambda(L),m(b){
        if(type==2)for(int i=0;i<=1024;i++)decay[i]=exp2(-double(i)/w);
    }
    Vec predict()const{return scale(m,r);}
    void advance(const Obs&o,const Stats&s,int t){
        if(type==1){
            auto a=s.last(t,w);double num=0,den=0;
            for(int k=0;k<K;k++){num+=a.x[k].sum()*m[k];den+=a.x[k].size()*m[k]*m[k];}
            r=den?clamp(num/den,-1.,1.):0;
        }else if(type==2){
            for(int k=0;k<K;k++)if(mask&(1<<k)){
                auto& x=o.x[k];double beta=decay[x.size()];
                m[k]=beta*m[k]+(1-beta)*x.mean();
            }
        }else if(++age==w){
            age=0;auto a=s.last(t,w);
            for(int k=0;k<K;k++){
                auto& x=a.x[k];double d=clip(x.mean());
                if(x.size()>=32&&LogQ(d)(x)-LogQ(m[k])(x)>lambda)m[k]=d;
            }
        }
    }
    Vec clipped()const{Vec v=predict();for(double&x:v)x=clip(x);return v;}
};
static_assert(sizeof(Agent)+65*sizeof(Obs)+sizeof(Family)+sizeof(Look)<65536);
static_assert(sizeof(Simple)+65*sizeof(Obs)<65536);
