#include "learner.hpp"
constexpr double UNIT=100./(N*D);
struct Context{
    Stream s;
    Stats st;
    Cache ca;
    int cell,start=N,end=N;
    double ref=0;
    vector<double> benchmark;
    Context(int ph,int c,int id):s(ph,c,id),st(s.u),ca(st,s.b,ph==1?&s.law.truth[1]:nullptr),cell(c),benchmark(N){
        for(int i=0;i<N;i++){
            auto& u=s.u[i];
            if(u.alt&&start==N)start=i;
            if(!u.alt&&i>start&&end==N)end=i;
            auto& d=s.law.truth[u.alt];
            double v=0;
            for(int k=0;k<K;k++){
                int dir=(s.cal.truth[0][k]>0?1:-1)*(c>=5&&u.alt?s.law.altSign:1);
                double pay=max(PRICE,MID+dir*d[k]);
                v+=u.freeN[k]*pay;
                auto& n=u.audit.x[k].n;
                ref+=(n[0]+n[1])*(MID+d[k])+(n[2]+n[3])*(MID-d[k]);
            }benchmark[i]=v;ref+=v;
        }ref=ref*UNIT-.2;
    }
};
double value(int a,double d,double price=PRICE){return a?MID+a*d:price;}
double pay(const Context&z,int t,const Vec&m){
    auto& u=z.s.u[t];double v=0;
    for(int k=0;k<K;k++)v+=u.freeN[k]*value(act(m[k]),z.s.law.truth[u.alt][k]);
    return v;
}
struct Score{
    double gain=0,split[4]{},extra[3]{},coverage=0;
    int disc=-1,streak=0,lasting=0,correct=0,activeID=-1,span=0,seen=0,lead=0;
    int atRisk=0,conditional=0,without8=0,omitStreak=0;
    void score(const Context&z,int t,const Forecast&f,const Forecast&next,bool diagnostics=false){
        auto& u=z.s.u[t];auto& law=z.s.law;
        gain+=pay(z,t,f.m)-z.benchmark[t];
        if(diagnostics){
            for(int k=0;k<K;k++){
                int n=u.freeN[k];double d=law.truth[u.alt][k];
                int dir=(z.s.cal.truth[0][k]>0?1:-1)*(z.cell>=5&&u.alt?law.altSign:1);
                double b=max(PRICE,MID+dir*d);
                int a=act(f.m[k]);
                split[2*u.alt+((law.mask>>k)&1)]+=n*(value(a,d)-b);
                coverage+=n*(a!=0);
                int j=0;
                for(double p:{.869,.879,.885}){extra[j++]+=n*(value(act(f.m[k],p),d,p)-max(p,MID+dir*d));}
            }
        }
        if(f.id!=activeID){activeID=f.id;span=0;seen=0;lead=0;conditional=0;}
        ++span;
        if(f.id>0&&span>=4)lasting=1;
        if(t>=z.start&&t<z.end){
            int mask8=0;
            for(int k=0;k<K;k++)if(z.s.cal.raw[k]==8)mask8=1<<k;
            for(int j=1;j<=4;j++){
                auto& now=j==4?next:f;
                int elapsed=1024*(t-z.start)+256*j;
                int pred=wrong(now.m,z.s.cal.truth[0]);
                bool ok=pred==law.mask;
                streak=ok?streak+1:0;
                if(streak>=4&&disc<0)disc=elapsed;
                omitStreak=(pred&~mask8)==law.mask?omitStreak+1:0;
                if(omitStreak>=4&&elapsed<=32768)without8=1;
                if(j==4&&next.id!=f.id){lead=ok;continue;}
                lead=ok?lead+1:0;
                if(lead>=4&&elapsed<=32768)seen=1;
            }
            // In archive mode the first learned version is promoted only once.
            // A creation is eligible only if the promotion itself was inside this period.
            if(f.id>0&&conditional&&span>=4&&seen)correct=1;
        }
        if(next.id!=f.id){
            bool bornHere=t>=z.start&&t<z.end&&next.id>0&&!atRisk;
            if(next.id>0)atRisk=1;
            activeID=next.id;span=0;seen=0;conditional=bornHere;
            lead=(bornHere&&wrong(next.m,z.s.cal.truth[0])==law.mask)?1:0;
        }
    }
    void emit(ostream&out,const string&,bool full=false)const{
        out<<','<<gain*UNIT<<','<<(disc>0&&disc<=32768)<<','<<lasting<<','<<correct;
        if(full){
            out<<','<<disc<<','<<without8;
            for(double v:split)out<<','<<v*UNIT;
            for(double v:extra)out<<','<<v*UNIT;
            out<<','<<coverage;
        }
    }
};
void header(ostream&o,const string&tag,bool full=false){
    for(string k:{"gain","disc","dur","correct"})o<<','<<tag<<'_'<<k;
    if(full)for(string k:{"delay","exc8","ord7","ord2","alt7","alt2","p869","p879","p885","repairs"})o<<','<<tag<<'_'<<k;
}
Score simple(const Context&z,Simple a,bool detail=false){
    Score res;
    auto m=a.clipped();
    for(int t=0;t<N;t++){
        a.advance(z.s.u[t].audit,z.st,t+1);auto next=a.clipped();
        res.score(z,t,{m,0},{next,0},detail);m=next;
    }return res;
}
bool good(const Vec&m,const Law&law,int alt){
    for(int k=0;k<K;k++){
        int a=act(m[k]),b=act(law.truth[alt][k]);
        if((law.mask>>k)&1){if(!a||a!=b)return false;}
        else if(a&&a!=b)return false;
    }return true;
}
struct Fork{
    int events=0,available=0,verified=0,dec=0,audits=0,exactMatch=0;
    double d[8]{},sizeT=0,sizeR=0;
    int hit=0,miss=0,delay=0;
    void run(const Context&z,int t,const Agent&a,const vector<Vec>&over,const vector<Vec>&reset,RNG&r){
        ++events;auto& law=z.s.law;int alt=z.s.u[t].alt;
        Agent copy[6]={a,a,a,a,a,a}; // intact, sham, targeted, random, blocked, closest
        if(a.memory){
            ++available;
            verified+=good(a.spare.m,law,alt);
            int rm=0;while(__builtin_popcount(unsigned(rm))<2)rm|=(1<<int(9*r.uniform()))&~law.mask;
            auto size=[&](int m){double x=0;for(int k=0;k<K;k++)if(m>>k&1)x+=abs(a.spare.m[k]-a.live.m[k]);return x;};
            double target=size(law.mask),best=INF;int which=0;
            for(int i=0;i<K;i++)for(int j=0;j<i;j++){
                int m=(1<<i)|(1<<j);if(m&law.mask)continue;
                if(abs(size(m)-target)<best){best=abs(size(m)-target);which=m;}
            }
            sizeT+=target;sizeR+=size(which);exactMatch+=best<1e-10;
            for(int k=0;k<K;k++){
                copy[1].spare.m[k]=a.spare.m[k];
                if(law.mask>>k&1)copy[2].spare.scrub(k,a.live.m[k]);
                if(rm>>k&1)copy[3].spare.scrub(k,a.live.m[k]);
                if(which>>k&1)copy[5].spare.scrub(k,a.live.m[k]);
            }
        }
        int streak=0;bool got=false;
        for(int v=t;v<min(t+16,N)&&z.s.u[v].alt==alt;v++){
            auto& obs=z.s.u[v].audit;dec+=D;for(auto&row:obs.x)audits+=row.size();
            double rew[6];auto before=copy[0].predict().m;
            d[4]+=ll(obs,copy[1].predict().m)-ll(obs,copy[4].predict().m);
            for(int j=0;j<6;j++){
                rew[j]=pay(z,v,copy[j].predict().m);
                copy[j].advance(obs,z.st,v+1,z.ca,j==4&&a.memory);
            }
            if(copy[0].live.id!=copy[1].live.id||copy[0].predict().m!=copy[1].predict().m||
               copy[0].spare.m!=copy[1].spare.m||copy[0].run!=copy[1].run||rew[0]!=rew[1])
                throw runtime_error("sham mismatch");
            d[0]+=rew[1]-rew[2];d[1]+=rew[3]-rew[2];d[2]+=rew[1]-rew[4];d[3]+=rew[0]-pay(z,v,over[v]);
            d[5]+=rew[5]-rew[2];d[6]+=rew[0]-pay(z,v,reset[v]);d[7]+=rew[1]-rew[3];
            for(int j=1;j<=4&&!got;j++){
                streak=good(j==4?copy[0].predict().m:before,law,alt)?streak+1:0;
                if(streak>=4){got=true;hit++;delay+=(v-t)*D+j*256;}
            }
        }
        miss+=!got;
    }
    void emit(ostream&o)const{
        o<<','<<events<<','<<available<<','<<verified<<','<<dec<<','<<audits;
        for(int i=0;i<8;i++)o<<','<<(i==4?d[i]/max(1,audits):100*d[i]/max(1,dec));
        o<<','<<sizeT<<','<<sizeR<<','<<exactMatch<<','<<hit<<','<<miss<<','<<delay;
    }
};
struct Trail{
    Score res;
    int born=0,reuse=0,first=-1,mask=0;
    Vec last{};
};
Trail runAgent(const Context&z,Agent a,vector<Vec>*record=nullptr,Fork*forks=nullptr,
               const vector<Vec>*over=nullptr,const vector<Vec>*reset=nullptr,U seed0=0,bool detail=false){
    Trail x;RNG r{seed0};bool encountered=false;
    for(int t=0;t<N;t++){
        if(forks&&t&&z.s.u[t-1].alt!=z.s.u[t].alt){
            int alt=z.s.u[t].alt;
            if(!alt||encountered)forks[alt].run(z,t,a,*over,*reset,r);
        }
        encountered|=z.s.u[t].alt;
        auto before=a.predict();if(record)(*record)[t]=before.m;
        a.advance(z.s.u[t].audit,z.st,t+1,z.ca);
        auto after=a.predict();x.res.score(z,t,before,after,detail);
        if(a.created&&x.first<0){x.first=(t+1)*D;x.mask=a.live.mask;}
    }
    x.born=a.created;x.reuse=a.reused;x.last=a.predict().m;
    return x;
}
struct Settings{
    double cut=0,h=4;
    int l1=0,l2=0,l3=0,l4=0,lo=0,li=0;
    void load(const string&p){
        ifstream f(p);
        if(!(f>>cut>>h>>l1>>l2>>l3>>l4>>lo>>li))throw runtime_error("bad settings");
    }
};
constexpr int lengths[]={4,8,16,32};
constexpr int halfs[]={50,100,200,400,800};
constexpr double mult[]={.65,1,1.35};
void line(ostream&o,int ph,int c,int id,const Settings&cfg){
    const bool title=id==-1;
    unique_ptr<Context> ctx;
    if(title)o<<"cell,life,start,len,cal8,ref,aud";
    else{
        ctx=make_unique<Context>(ph,c,id);
        auto&z=*ctx;int audits=0;
        for(auto&r:z.st.pre[N].x)audits+=r.size();
        o<<setprecision(13)<<c<<','<<id<<','<<(z.start==N?-1:z.start*D)<<','<<(z.end-z.start)*D<<','<<z.s.ca8<<','<<z.ref<<','<<audits;
    }
    if(ph==1){
        if(title)o<<",peak,oraclePeak,firstOracle,firstLocal";
        else{
            auto&z=*ctx;double best=-INF,oracle=-INF,first=-INF,local=-INF;
            for(int t=1;t<=N;t++){
                auto&a=z.ca.q[t];best=max(best,a.best.score);oracle=max(oracle,a.oracle);
                if(t>z.start&&t<=min(z.start+31,z.end)){
                    first=max(first,a.oracle);local=max(local,a.best.score);
                }
            }
            o<<','<<best<<','<<oracle<<','<<first<<','<<local;
        }o<<'\n';return;
    }
    auto simp=[&](string name,int kind,int w,double L=0,int mask=511,bool full=false){
        if(title)header(o,name,full);
        else simple(*ctx,Simple(ctx->s.b,kind,w,L,mask),full).emit(o,name,full);
    };
    auto agent=[&](string name,Mode mode,double cut,double h,Ablation ab=FULL){
        if(title)header(o,name);
        else runAgent(*ctx,Agent(ctx->s.b,mode,cut,h,ab)).res.emit(o,name);
    };
    int pm=title?0:ctx->s.permMask;
    if(ph==2){
        int i=0;
        for(auto w:lengths)simp("A"+to_string(i++),1,w);
        i=0;for(auto h:halfs){simp("B"+to_string(i),2,h);simp("C"+to_string(i++),2,h,0,pm);}
        i=0;for(int w:{4,8,16})for(double q:{2.,4.,6.})simp("D"+to_string(i++),4,w,q);
        i=0;for(double v:mult)agent("E"+to_string(i++),OVERWRITE,cfg.cut*v,4);
        i=0;for(double v:{0.,1.5})for(double h:{3.,5.,7.})agent("F"+to_string(i++),ARCHIVE,cfg.cut+v,h);
    }else{
        simp("L1",1,lengths[cfg.l1]);simp("L2",2,halfs[cfg.l2]);simp("L3",2,halfs[cfg.l3],0,pm);
        simp("wrong",2,halfs[cfg.l3],0,title?0:ctx->s.placebo);
        simp("L4",4,4<<(cfg.l4/3),2.*(1+cfg.l4%3),511,true);
        agent("L5",OVERWRITE,cfg.cut*mult[cfg.lo],cfg.h);
        double cut=cfg.cut+(cfg.li/3)*1.5;
        if(title){
            header(o,"L5M");header(o,"L5R");header(o,"L6",true);
            o<<",created,retrieved,born,support";
            for(int k=0;k<9;k++)o<<",last"<<k;
        }else{
            auto&z=*ctx;
            vector<Vec> over(N),reset(N);Fork ff[2];
            runAgent(z,Agent(z.s.b,OVERWRITE,cut,cfg.h),&over).res.emit(o,"L5M");
            runAgent(z,Agent(z.s.b,RESET,cut,cfg.h),&reset).res.emit(o,"L5R");
            auto x=runAgent(z,Agent(z.s.b,ARCHIVE,cut,cfg.h),nullptr,c==5?ff:nullptr,&over,&reset,seed(ph,c,id,6),true);
            x.res.emit(o,"L6",true);
            o<<','<<x.born<<','<<x.reuse<<','<<x.first<<','<<x.mask;
            for(int k=0;k<K;k++)o<<','<<x.last[k];
            if(c==5)for(auto&f:ff)f.emit(o);
        }
        if(c==5){
            if(title)for(string dir:{"base","alt"})for(string k:{"events","avail","good","dec","aud","target","random","block","over","loss","closest","reset","shamRandom","sizeT","sizeR","matched","hit","miss","delaySum"})o<<','<<dir<<'_'<<k;
            agent("freeze",ARCHIVE,cut,cfg.h,FROZEN);
            agent("scale",ARCHIVE,cut,cfg.h,SCALED);
            agent("one",ARCHIVE,cut,cfg.h,SINGLE);
            agent("raw",ARCHIVE,cut,cfg.h,RAW);
        }
    }o<<'\n';
}
void verify(){
    auto require=[](bool x,string name){cout<<name<<" "<<(x?"PASS":"FAIL")<<endl;if(!x)throw runtime_error(name);};
    cout<<"online_agent_bytes "<<sizeof(Agent)+65*sizeof(Obs)+sizeof(Family)+sizeof(Look)<<endl;
    int checks=0;double maxdiff=0;
    for(int c=0;c<9;c++){
        Context z(0,c,0);
        auto&g=z.s.law;
        if(c>=5)require(wrong(g.truth[1],z.s.cal.truth[0])==g.mask&&g.altSign==1,"reversals_"+to_string(c));
        if(c==1||c==4)require(g.truth[0]==Vec{}&&abs(g.mass[0]-z.s.cal.mass[0])>(c==1?.001:-1.)&&(c==1||g.mass==z.s.cal.mass),"flat_"+to_string(c));
        Family f(z.s.b);
        for(int t=1;t<=N;t++){
            auto&u=z.s.u[t-1];int total=0;
            for(int k=0;k<K;k++)total+=u.freeN[k]+u.audit.x[k].size();
            if(total!=D)throw runtime_error("count");
            auto o=z.st.last(t,16);int j=f.fit(o);double best=f.logp(o,j);
            for(int r=0;r<=40;r++)maxdiff=max(maxdiff,f.logp(o,r)-best);
            checks++;
        }
        auto a=runAgent(z,Agent(z.s.b,ARCHIVE,INF,4)),b=runAgent(z,Agent(z.s.b,OVERWRITE,INF,4));
        require(a.last==b.last&&a.res.gain==b.res.gain&&!a.born,"matched_"+to_string(c));
        Vec before=z.s.b;
        Stats alt=z.st;alt.pre[N]=Obs{};
        auto x=f.scan(z.st,16,16),y=f.scan(alt,16,16);
        require(x.best.score==y.best.score&&x.best.e==y.best.e&&x.r==y.r,"causal_"+to_string(c));
        reverse(before.begin(),before.end());Stats rev=z.st;
        for(auto&v:rev.pre)reverse(v.x,v.x+K);
        auto p=Family(before).scan(rev,16,16);
        require(p.r==x.r&&abs(p.best.score-x.best.score)<1e-7,"permutation_"+to_string(c));
        if(c==5){
            Agent live(z.s.b,ARCHIVE,6,3);live.memory=true;live.spare.id=3;live.spare.m=g.truth[1];live.live.m=g.truth[0];
            auto block=live;Obs forced;
            for(int k=0;k<K;k++)if(g.mask>>k&1)forced.x[k].n[g.truth[1][k]>0?3:1]=512;
            live.advance(forced,z.st,1,z.ca);block.advance(forced,z.st,1,z.ca,true);
            require(live.live.id==3&&block.live.id==0&&block.spare.id==3,"retrieval_and_block");
            auto test=Agent(z.s.b,ARCHIVE,2,5);test.live.m=g.truth[0];
            vector<Unit> v(N);
            for(int t=0;t<64;t++)for(int k=0;k<K;k++){
                double e=128*g.mass[k],a=g.truth[1][k];
                auto&n=v[t].audit.x[k].n;
                n[0]=round(e*(MID+a));n[1]=round(e*(.13-a));n[2]=round(e*(MID-a));n[3]=round(e*(.13+a));
            }
            Stats clean(v);Cache cc(clean,g.truth[0]);
            for(int t=0;t<64;t++)test.advance(v[t].audit,clean,t+1,cc);
            require(test.created&&test.live.mask==g.mask,"positive_creation");
        }
    }
    cout<<"slope_checks "<<checks<<" max_gap "<<maxdiff<<endl;
    require(maxdiff<1e-8,"global_grid");
}
int main(int argc,char**argv){
    if(argc==2&&string(argv[1])=="verify"){verify();return 0;}
    if(argc!=7)throw runtime_error("phase cell start count config threads");
    int ph=stoi(argv[1]),c=stoi(argv[2]),start=stoi(argv[3]),n=stoi(argv[4]); Settings cfg;
    if(ph!=1)cfg.load(argv[5]);
    omp_set_num_threads(stoi(argv[6]));vector<string> v(n);
    auto t=omp_get_wtime();
    #pragma omp parallel for schedule(dynamic,1)
    for(int j=0;j<n;j++){ostringstream out;line(out,ph,c,start+j,cfg);v[j]=out.str();}
    line(cout,ph,c,-1,cfg);for(auto&x:v)cout<<x;
    cerr<<"phase "<<ph<<" cell "<<c<<" start "<<start<<" n "<<n<<" seconds "<<omp_get_wtime()-t<<endl;
}
