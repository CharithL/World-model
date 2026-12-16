#include "revision.hpp"
using namespace revision;
namespace {
constexpr int NAT=45, INJECT=46, UNITTEST=47;
constexpr double PTS=100./D;
const char* methods[]={"locked","recheck","refit","direct"};
const char* faults[]={"clean","omission","intrusion","misplaced"};

double value(const Unit&u,const Law&law,Vec m){
    double total=0;
    for(int k=0;k<K;k++){
        int a=act(m[k]);
        total+=u.freeN[k]*(a?MID+a*law.truth[u.alt][k]:PRICE);
    }
    return total;
}
double reference(const Unit&u,const Law&law,const Law&cal,int cell){
    double total=0;
    for(int k=0;k<K;k++){
        int dir=cal.truth[0][k]>0?1:-1;
        if(cell>=5&&u.alt)dir*=law.altSign;
        total+=u.freeN[k]*max(PRICE,MID+dir*law.truth[u.alt][k]);
    }
    return total;
}
bool actions(const Vec&m,const Law&law){
    for(int k=0;k<K;k++){
        int a=act(m[k]),truth=act(law.truth[1][k]);
        if(law.mask>>k&1){if(!a||a!=truth)return false;}
        else if(a&&a!=truth)return false;
    }
    return true;
}
int choose(int mask,RNG&r){
    int n=__builtin_popcount(unsigned(mask));
    demand(n>0,"empty selection");
    int j=int(r.uniform()*n);
    for(int k=0;k<K;k++)if((mask>>k&1)&&!j--)return k;
    throw runtime_error("bad selection");
}
struct Outcomes{
    int streak=0,bStreak=0,hit=-1,behavior=-1,changed=0,endOK=0;
    int stable=0,exactSteps=0,active=0,n=0;
    double gain=0;
    void see(const Agent&a,const Unit&u,const Law&law,double delta){
        ++n;gain+=delta;
        active+=entered(a);
        bool actOK=u.alt&&actions(a.predict().m,law);
        bool exact=actOK&&entered(a)&&learned(a).mask==law.mask;
        bStreak=actOK?bStreak+1:0;
        streak=exact?streak+1:0;
        exactSteps+=exact;
        if(behavior<0&&bStreak>=REQUIRE)behavior=n;
        if(hit<0&&streak>=REQUIRE)hit=n;
        endOK=learned(a).mask==law.mask;
        stable=hit>0&&endOK;
    }
};
struct Metrics{
    Outcomes post;
    int firstEdit=-1,firstK=-1,firstAdd=0,closer=0,former=-1,after=-1;
    double screen=0,validation=0;
    int early=-1,shortStreak=0,version=0,age=0,anyDur=0;
    double gain=0,split[4]{};
    void score(const Learner&a,int t,const Unit&u,const Law&law,const Law&cal,
               int c,double ref,int birth){
        Vec m=a.core.predict().m;
        double change=value(u,law,m)-ref;gain+=change;
        for(int k=0;k<K;k++){
            int sign=(cal.truth[0][k]>0?1:-1)*(c>=5&&u.alt?law.altSign:1);
            double d=law.truth[u.alt][k];
            int j=2*u.alt+((law.mask>>k)&1),r=act(m[k]);
            split[j]+=u.freeN[k]*((r?MID+r*d:PRICE)-max(PRICE,MID+sign*d));
        }
        if(birth>=0&&t-birth<HORIZON)post.see(a.core,u,law,change);
        if(entered(a.core)){
            if(version!=a.review.edits()){age=0;version=a.review.edits();}
            if(++age>=REQUIRE)anyDur=1;
        }else age=0;
    }
    void discovery(const Vec&before,const Vec&afterForecast,const Law&cal,int mask,int elapsed){
        // 3.45B legacy diagnostic, separate from real multi-update success.
        for(int j=1;j<=4;j++){
            auto&p=j==4?afterForecast:before;
            shortStreak=wrong(p,cal.truth[0])==mask?shortStreak+1:0;
            if(shortStreak>=4&&early<0)early=elapsed*D+256*j;
        }
    }
    void record(int old,int now,int target,int t,const Change&ch){
        if(firstEdit<0){
            firstEdit=t;firstK=ch.k;firstAdd=ch.add;former=old;after=now;
            screen=ch.screen;validation=ch.validation;
            closer=__builtin_popcount(unsigned(now^target))<__builtin_popcount(unsigned(old^target));
        }
        post.changed=1;
    }
    void emit(ostream&o,const Learner&a)const{
        auto&r=a.review;
        o<<','<<gain*PTS/N<<','<<(early>0&&early<=32768)<<','<<early<<','<<anyDur
         <<','<<r.adds<<','<<r.drops<<','<<r.proposals<<','<<r.rejects<<','<<r.expired
         <<','<<a.core.reused<<','<<(a.core.memory?learned(a.core).mask:-1)
         <<','<<post.n<<','<<post.gain*PTS/max(1,post.n)<<','<<post.active
         <<','<<post.hit<<','<<post.behavior<<','<<post.stable<<','<<post.endOK<<','<<post.changed<<','<<post.exactSteps
         <<','<<firstEdit<<','<<firstK<<','<<firstAdd<<','<<former<<','<<after<<','<<closer<<','<<screen<<','<<validation;
        for(double x:split)o<<','<<x*PTS/N;
    }
};
void metricHeader(ostream&o,string s){
    for(string name:{"gain","early","delay","durable","adds","drops","proposals","rejected","expired",
                   "reuse","final_mask","npost","postgain","active","hit","behavior","stable","end_exact",
                   "edited","exact_steps","first_edit","k","first_add","old","new","closer","screen","validation",
                   "ordinary_other","ordinary_pair","altered_other","altered_pair"})o<<','<<s<<'_'<<name;
}
struct Contrast{
    int n=0,matched=0,other=-1;
    double sham=0,random=0,delta=0,deltaR=0;
    void measure(const Learner&l,const Change&event,int t,const Stream&s,const Stats&st,const Cache&ca,RNG&r){
        // The shared core has processed the triggering batch but has not written the edit.
        Agent edited=l.core,unchanged=l.core,redirect=l.core;
        auto&v=learned(l.core);
        unchanged.run=redirect.run=0;
        applyChange(edited,event);
        delta=abs(learned(edited).m[event.k]-v.m[event.k]);
        int pool=0;
        for(int k=0;k<K;k++)if(k!=event.k&&bool(v.mask>>k&1)!=event.add&&
              (!event.add||l.review.history.sum.x[k].size()>=MINROW))pool|=1<<k;
        if(pool){
            other=choose(pool,r);matched=1;
            Change alt=event;alt.k=other;alt.estimate=l.review.history.sum.x[other];
            applyChange(redirect,alt);
            deltaR=abs(learned(redirect).m[other]-v.m[other]);
        }
        for(int j=t;j<min(t+FUTURE,N);j++){
            auto&u=s.u[j];
            double p=value(u,s.law,edited.predict().m);
            sham+=p-value(u,s.law,unchanged.predict().m);
            random+=p-value(u,s.law,redirect.predict().m);
            ++n;
            for(Agent*f:{&edited,&unchanged,&redirect})f->advance(u.audit,st,j+1,ca);
        }
    }
    void emit(ostream&o)const{
        o<<','<<n<<','<<matched<<','<<other<<','<<sham*PTS/max(1,n)<<','<<random*PTS/max(1,n)<<','<<delta<<','<<deltaR;
    }
};
string natural(int c,int id,Parameters par){
    ostringstream o;
    if(id<0){
        o<<"cell,life,target,birth,altered,initial,ref,onset,duration";
        for(auto name:methods)metricHeader(o,name);
        o<<",fork_n,matched,other,fork_sham,fork_random,displacement,other_displacement\n";
        return o.str();
    }
    Stream s(NAT,c,id);Stats stats(s.u);Cache cache(stats,s.b);
    RNG random{seed(NAT,c,id,10)};
    vector<Learner> p;
    for(Policy k:{LOCKED,RECHECK,REFIT,DIRECT})p.emplace_back(s.b,par,k);
    Metrics scores[4];Contrast fork;
    int birth=-1,altered=0,initial=-1,onset=N,end=N;
    double refScore=0;
    for(int t=0;t<N;t++){
        const Unit&u=s.u[t];
        if(u.alt&&onset==N)onset=t;
        if(!u.alt&&t>onset&&end==N)end=t;
        double ref=reference(u,s.law,s.cal,c);refScore+=ref;
        for(int k=0;k<K;k++){
            auto &n=u.audit.x[k].n;double d=s.law.truth[u.alt][k];
            refScore+=(n[0]+n[1])*(MID+d)+(n[2]+n[3])*(MID-d);
        }
        for(int i=0;i<4;i++){
            auto&l=p[i];auto&m=scores[i];
            Vec before=l.core.predict().m;
            m.score(l,t,u,s.law,s.cal,c,ref,birth);
            int edits=l.review.edits();
            int old=l.core.memory?learned(l.core).mask:-1;
            Change change=l.step(u.audit,stats,t+1,cache);
            if(change){
                if(i==1&&!edits&&c>=5)fork.measure(l,change,t+1,s,stats,cache,random);
                l.review.commit(l.core,change);
            }
            if(l.review.edits()!=edits){
                int now=learned(l.core).mask;
                m.record(old,now,s.law.mask,t+1,change);
                if(i==1||i==3)demand(__builtin_popcount(unsigned(old^now))==1,"nonlocal change");
            }
            if(birth>=0&&t-birth<HORIZON){m.post.endOK=learned(l.core).mask==s.law.mask;m.post.stable=m.post.hit>0&&m.post.endOK;}
            if(t>=onset&&t<end)m.discovery(before,l.core.predict().m,s.cal,s.law.mask,t-onset);
            if(l.core.memory)demand(original(l.core).m==s.b,"changed protected table");
        }
        if(birth<0){
            for(int i=1;i<4;i++){
                demand(p[i].core.memory==p[0].core.memory&&p[i].core.predict().m==p[0].core.predict().m&&
                       p[i].core.live.mask==p[0].core.live.mask,"divergence before common promotion");
            }
            if(p[0].core.memory){birth=t+1;altered=u.alt;initial=learned(p[0].core).mask;}
        }
    }
    o<<setprecision(15)<<c<<','<<id<<','<<s.law.mask<<','<<birth<<','<<altered<<','<<initial
     <<','<<refScore*PTS/N-.2<<','<<(onset==N?-1:onset)<<','<<(end-onset);
    for(int i=0;i<4;i++)scores[i].emit(o,p[i]);
    fork.emit(o);o<<'\n';return o.str();
}

// The controlled panel starts with a seeded alternative. No further
// intervention, true membership label or correct answer reaches the policy.
Row priorRow(int sign){
    Row q;
    q.n[0]=sign>0?90:85;q.n[1]=100-q.n[0];
    q.n[2]=sign>0?85:90;q.n[3]=100-q.n[2];
    return q;
}
void populate(const Law&law,int alt,RNG&r,Obs&o,int*freeN,int n){
    U edge[K][2];
    for(int k=0;k<K;k++)for(int a=0;a<2;a++)
        edge[k][a]=U((MID+(1-2*a)*law.truth[alt][k])*0x1p61);
    for(int j=0;j<n;j++){
        int k=law.draw(r.next());U bits=r.next();
        if(freeN&&(bits&3)){freeN[k]++;continue;}
        int a=(bits>>2)&1;
        o.x[k].n[2*a+((bits>>3)>=edge[k][a])]++;
    }
}
Learner initialize(const Law&cal,Vec b,int mask,Parameters p,Policy kind){
    Learner l(b,p,kind);
    auto&a=l.core;
    a.memory=true;a.created=1;a.spare=a.live;a.live.id=1;a.live.mask=mask;
    for(int k=0;k<K;k++)if(mask>>k&1){
        auto&x=a.live.learning.x[k];x=priorRow(cal.truth[0][k]<0?1:-1);
        a.live.m[k]=x.mean();
    }
    return l;
}
string injection(int c,int id,Parameters par){
    ostringstream o;
    if(id<0)return "cell,life,target,missing,intruder,case,method,initial,final_mask,hit,behavior,retained,edited,adds,drops,first_edit,first_closer,active,gain\n";
    Law law(c,{seed(INJECT,c,id,1)}),cal(0,{seed(INJECT,c,id,1)});
    RNG a{seed(INJECT,c,id,2)},x{seed(INJECT,c,id,3)},p{seed(INJECT,c,id,9)};
    Obs ordinary;populate(cal,0,a,ordinary,nullptr,CAL);
    Vec b{};int pool=0;
    for(int k=0;k<K;k++){
        b[k]=clip(ordinary.x[k].mean());
        if(law.mass[k]>=.04&&!(law.mask>>k&1))pool|=1<<k;
    }
    int hole=choose(law.mask,p),extra=choose(pool,p);
    vector<Unit> u(N);
    for(int j=0;j<HORIZON;j++){
        u[j].alt=1;populate(law,1,x,u[j].audit,u[j].freeN,D);
    }
    // In these forks the core is already committed. It cannot query the initial scan.
    Stats stats(u);Cache cache(stats,b);
    o<<setprecision(15);
    for(int error=0;error<4;error++){
        int mask=law.mask;
        if(error&1)mask^=1<<hole;
        if(error&2)mask^=1<<extra;
        for(Policy kind:{LOCKED,RECHECK,REFIT,DIRECT}){
            auto l=initialize(cal,b,mask,par,kind);Outcomes m;
            int first=-1,closer=0;
            for(int t=0;t<HORIZON;t++){
                double delta=value(u[t],law,l.core.predict().m)-reference(u[t],law,cal,c);
                m.see(l.core,u[t],law,delta);
                auto cmd=l.step(u[t].audit,stats,t+1,cache);
                if(cmd)l.review.commit(l.core,cmd);
                if(first<0&&l.review.edits()){
                    first=t+1;
                    closer=__builtin_popcount(unsigned(learned(l.core).mask^law.mask))<
                        __builtin_popcount(unsigned(mask^law.mask));
                }
                demand(original(l.core).m==b,"probe damaged the original");
            }
            int finalMask=learned(l.core).mask;
            o<<c<<','<<id<<','<<law.mask<<','<<hole<<','<<extra<<','<<faults[error]<<','<<methods[kind]
             <<','<<mask<<','<<finalMask<<','<<m.hit<<','<<m.behavior<<','<<(m.hit>0&&finalMask==law.mask)
             <<','<<(first>=0)<<','<<l.review.adds<<','<<l.review.drops<<','<<first<<','<<closer<<','<<m.active<<','<<m.gain*PTS/HORIZON<<'\n';
        }
    }
    return o.str();
}
void checks(Parameters par){
    cout<<"online_bound "<<sizeof(Learner)+65*sizeof(Obs)+sizeof(Family)+sizeof(Look)<<'\n';
    auto check=[](bool ok,string label){demand(ok,label);cout<<label<<" PASS\n";};
    for(int c=5;c<=8;c++){
        Law law(c,{seed(UNITTEST,c,0,1)}),cal(0,{seed(UNITTEST,c,0,1)});
        check(wrong(law.truth[1],cal.truth[0])==law.mask&&law.altSign==1&&law.mass==cal.mass,
              "hidden_pair_"+to_string(c));
    }
    check(abs(priorRow(1).mean()-.025)<1e-12&&abs(priorRow(-1).mean()+.025)<1e-12,"probe_means");
    Row empty;
    check(abs(factor(empty,.034))<1e-12,"no_evidence");
    Evidence e;
    Obs v;v.x[0]=priorRow(1);
    for(int i=0;i<HORIZON+1;i++)e.observe(v);
    check(e.sum.x[0].size()==HORIZON*200,"sliding_window");
    e.clearRow(0);e.observe(v);check(e.sum.x[0].size()==200,"clear_history");
    // Synthetic positive addition and deletion. Zero-audit rows are never eligible.
    for(int which:{0,1}){
        Vec b{};b[3]=-.04;
        Learner l(b,par,RECHECK);
        l.core.memory=true;l.core.spare=l.core.live;l.core.live.id=1;
        if(which){l.core.live.mask=1<<3;l.core.live.m[3]=.04;}
        Obs strong;
        auto&n=strong.x[3].n;
        n[0]=which?83:91;n[1]=100-n[0];n[2]=which?91:83;n[3]=100-n[2];
        for(int i=0;i<8;i++)demand(!l.review.inspect(strong,l.core.live,b),"premature write");
        check(bool(l.review.pending)&&l.review.fresh.size()==0,"fresh_validation_"+to_string(which));
        Change cmd;
        for(int j=0;j<VALIDATE&&!cmd;j++)cmd=l.review.inspect(strong,l.core.live,b);
        check(cmd&&cmd.k==3&&cmd.add==!which,"direction_"+to_string(which));
        l.review.commit(l.core,cmd);
        check(original(l.core).m==b&&l.core.live.mask==(which?0:8),"protected_"+to_string(which));
    }
    // Data that reverse immediately after a proposal must veto the proposed addition.
    Vec b{};b[0]=-.04;Map m;m.m=b;Reviewer rev(RECHECK);
    Obs up,down;
    up.x[0]=priorRow(1);down.x[0]=Row{{83,17,91,9}};
    for(int i=0;i<8;i++)rev.inspect(up,m,b);
    check(bool(rev.pending),"proposal_started");
    for(int j=0;j<VALIDATE&&rev.pending;j++)demand(!rev.inspect(down,m,b),"failed veto");
    check(rev.rejects==1,"contradiction_veto");
    // The shared policy cannot respond to future observations.
    vector<Unit> s(N);for(int t=0;t<16;t++)s[t].audit=up;
    auto t=s;t[15].audit=down;
    Stats first(s),second(t);Cache p(first,b),q(second,b);
    Learner one(b,par,RECHECK),two(b,par,RECHECK);
    for(int i=0;i<15;i++){
        auto a=one.step(s[i].audit,first,i+1,p);if(a)one.review.commit(one.core,a);
        auto d=two.step(t[i].audit,second,i+1,q);if(d)two.review.commit(two.core,d);
        demand(one.core.predict().m==two.core.predict().m&&one.core.live.mask==two.core.live.mask,"future leak");
    }
    cout<<"future_invariance PASS\n";
    cout<<"All synthetic checks passed. No confirmation streams used.\n";
}
} // namespace
int main(int argc,char**argv){
    try{
        auto par=Parameters::read();
        if(argc==2&&string(argv[1])=="verify"){checks(par);return 0;}
        demand(argc==6,"usage: engine natural|probe cell first count threads");
        string panel=argv[1];int c=stoi(argv[2]),start=stoi(argv[3]),n=stoi(argv[4]),workers=stoi(argv[5]);
        demand((panel=="natural"||panel=="probe")&&c>=0&&c<=8&&
            (panel=="natural"||c>=5)&&start>=0&&n>=1&&n<=2048&&workers>0,"invalid inputs");
        auto generate=panel=="natural"?natural:injection;
        vector<string> rows(n),errors(n);
        omp_set_num_threads(workers);
        #pragma omp parallel for schedule(dynamic,1)
        for(int i=0;i<n;i++){
            try{rows[i]=generate(c,start+i,par);}
            catch(const exception&e){errors[i]=e.what();}
        }
        for(int i=0;i<n;i++)if(!errors[i].empty())throw runtime_error("life "+to_string(start+i)+": "+errors[i]);
        cout<<generate(c,-1,par);for(const auto&row:rows)cout<<row;
        return 0;
    }catch(const exception&e){cerr<<e.what()<<'\n';return 1;}
}
