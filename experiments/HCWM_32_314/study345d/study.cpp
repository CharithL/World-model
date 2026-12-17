// Reuse the exact 3.45C evaluator, probe initializer and synthetic checks.
#define main legacy_runner_345c
#include "../study345c/study.cpp"
#undef main
#include "monitor.hpp"
using namespace monitor;
namespace {
constexpr int TRAIN=48, TEST=49, CONTROL=50;
using Hist=array<Memory,2>;
const char *cols="id,cell,panel,source,method,birth,altered,initial,target,gain,postgain,stable,behavior,endmask,adds,drops,damaging_drop,proposed,decided,redirects,first_t,first_add,first_k,first_old,first_new,first_ll,first_prior,first_write,first_rows,fork_n,fork_delta";
const char *hc="id,episode,cell,source,proposed,decided,redirects,adds,drops,add_n,add_win,drop_n,drop_win,wadd_n,wadd_win,wdrop_n,wdrop_win,add_bias,drop_bias";
Hist practice(int id,Parameters p,ostream&logbook){
    Hist mem{};
    for(int ep=0;ep<PRACTICE;ep++){
        int c=5+ep%2;
        Stream s(TRAIN,c,PRACTICE*id+ep);
        Stats st(s.u);Cache ca(st,s.b);
        for(int q=0;q<2;q++){
            Monitor m(OWN,q,true,Learner(s.b,p,DIRECT),mem[q]);
            for(int t=0;t<N;t++)
                if(m.step(s.u[t].audit,st,t+1,ca))m.commit();
            demand(m.mem.n()-mem[q].n()<=m.decisions,"history duplicates");
            mem[q]=m.mem;
            logbook<<id<<','<<ep<<','<<c<<','<<q<<','<<m.l.review.proposals<<','<<m.decisions
                   <<','<<m.reroutes<<','<<m.l.review.adds<<','<<m.l.review.drops;
            for(Tally z:{m.mem.all[1],m.mem.all[0],m.mem.written[1],m.mem.written[0]})
                logbook<<','<<z.n<<','<<z.win;
            logbook<<','<<m.mem.prior(OWN,true)<<','<<m.mem.prior(OWN,false)<<'\n';
        }
    }
    return mem;
}
struct First{
    int t=-1,n=0;
    Trial trial;
    double delta=0;
    void measure(const Monitor&m,int now,const vector<Unit>&u,int horizon,const Law&law,
                 const Stats&st,const Cache&ca,bool fork){
        t=now;trial=m.trial;
        if(!fork)return;
        Agent yes=m.l.core,no=m.l.core;
        applyChange(yes,trial.proposal);no.run=0;
        for(int j=t;j<min(t+FUTURE,horizon);j++){
            ++n;
            delta+=value(u[j],law,yes.predict().m)-value(u[j],law,no.predict().m);
            yes.advance(u[j].audit,st,j+1,ca);
            no.advance(u[j].audit,st,j+1,ca);
        }
    }
};
void evaluate(int id,int c,string panel,const vector<Unit>&u,const Law&law,const Law&cal,
              const Vec&b,const Stats&st,const Cache&ca,Parameters p,const Hist&mem,int preset,ostream&o){
    bool probe=preset>=0;
    int horizon=probe?HORIZON:N;
    vector<double> ref(horizon);
    for(int t=0;t<horizon;t++)ref[t]=reference(u[t],law,cal,c);
    int commonBirth=-2,commonMask=-2;
    for(int q=0;q<=int(!probe&&c>=5);q++){
        for(auto r:{BASE,OWN,SWAP,POOL,FIXED,KEEP,ACCEPTED,SEVEN,FIT,LOCK}){
            if(q&&r>SWAP)continue;
            Policy kind=r==SEVEN?RECHECK:r==FIT?REFIT:r==LOCK?LOCKED:DIRECT;
            auto start=probe?initialize(cal,b,preset,p,kind):Learner(b,p,kind);
            Monitor m(r,q,false,start,mem[r==SWAP?1-q:q]);
            int birth=probe?0:-1,altered=probe?1:0,initial=preset,damaging=0;
            double gain=0;Outcomes post;First first;
            auto&a=m.l.core;
            auto&v=m.l.review;
            for(int t=0;t<horizon;t++){
                double change=value(u[t],law,a.predict().m)-ref[t];
                gain+=change;
                bool window=birth>=0&&t-birth<HORIZON;
                if(window)post.see(a,u[t],law,change);
                int old=a.memory?learned(a).mask:0;
                if(m.step(u[t].audit,st,t+1,ca)){
                    if(first.t<0)first.measure(m,t+1,u,horizon,law,st,ca,r==BASE);
                    m.commit();
                }
                if(a.memory){
                    demand(original(a).m==b,"protected calibration");
                    if(birth<0){birth=t+1;initial=learned(a).mask;altered=u[t].alt;}
                    else if(old&~learned(a).mask&law.mask)damaging=1;
                }
                if(window){post.endOK=learned(a).mask==law.mask;post.stable=post.hit>0&&post.endOK;}
            }
            if(commonBirth==-2){commonBirth=birth;commonMask=initial;}
            demand(birth==commonBirth&&initial==commonMask,"different initial states");
            demand(m.mem.n()==mem[r==SWAP?1-q:q].n(),"held-out update");
            auto&z=first.trial;
            o<<id<<','<<c<<','<<panel<<','<<q<<','<<names[r]<<','<<birth<<','<<altered
             <<','<<initial<<','<<law.mask<<','<<gain*PTS/horizon<<','<<post.gain*PTS/max(1,post.n)
             <<','<<post.stable<<','<<(post.behavior>0)<<','<<(a.memory?learned(a).mask:-1)
             <<','<<v.adds<<','<<v.drops<<','<<damaging<<','<<v.proposals<<','<<m.decisions
             <<','<<m.reroutes<<','<<first.t<<','<<z.proposal.add<<','<<z.proposal.k
             <<','<<z.old<<','<<z.alt<<','<<z.delta<<','<<z.offset<<','<<z.yes<<','<<z.rows
             <<','<<first.n<<','<<first.delta*PTS/max(1,first.n)<<'\n';
        }
    }
}
void controlled(int id,Parameters p,const Hist&mem,ostream&o){
    int c=7;
    Law law(c,{seed(CONTROL,c,id,1)}),cal(0,{seed(CONTROL,c,id,1)});
    RNG a{seed(CONTROL,c,id,2)},x{seed(CONTROL,c,id,3)},pick{seed(CONTROL,c,id,9)};
    Obs ordinary;populate(cal,0,a,ordinary,nullptr,CAL);
    Vec b{};int pool=0;
    for(int k=0;k<K;k++){
        b[k]=clip(ordinary.x[k].mean());
        if(law.mass[k]>=.04&&!(law.mask>>k&1))pool|=1<<k;
    }
    int hole=choose(law.mask,pick),extra=choose(pool,pick);
    vector<Unit>u(N);
    for(int j=0;j<HORIZON;j++){u[j].alt=1;populate(law,1,x,u[j].audit,u[j].freeN,D);}
    Stats st(u);Cache ca(st,b);
    for(int error=0;error<4;error++){
        int mask=law.mask;
        if(error&1)mask^=1<<hole;
        if(error&2)mask^=1<<extra;
        evaluate(id,c,faults[error],u,law,cal,b,st,ca,p,mem,mask,o);
    }
}
pair<string,string> line(int id,Parameters p){
    ostringstream o,h;o<<setprecision(16);h<<setprecision(16);
    auto mem=practice(id,p,h);
    for(int c:{0,5,7,8}){
        Stream s(TEST,c,id);Stats st(s.u);Cache ca(st,s.b);
        evaluate(id,c,"natural",s.u,s.law,s.cal,s.b,st,ca,p,mem,-1,o);
    }
    controlled(id,p,mem,o);
    return {o.str(),h.str()};
}
void verifyD(Parameters p){
    checks(p);
    Memory a;
    a.record(true,true,true);a.record(false,false,false);
    demand(a.prior(OWN,true)>0&&a.prior(OWN,false)<0&&a.prior(ACCEPTED,false)==0&&
           a.prior(POOL,true)==0&&a.prior(BASE,true)==0,"memory direction");
    Vec b{};b[0]=b[1]=-.04;
    auto l=Learner(b,p,DIRECT);
    l.core.memory=true;l.core.spare=l.core.live;l.core.live.id=1;
    l.review.history.sum.x[1]=priorRow(1);
    Monitor m(OWN,false,true,l,{}),other(OWN,true,true,l,{});
    Change proposal{0,true,5,0,priorRow(1)};
    m.prepare(proposal);other.prepare(proposal);
    demand(m.trial.proposal.k==0&&other.trial.proposal.k==1,"address intervention");
    vector<Unit> u(N);Stats st(u);Cache ca(st,b);
    Obs good;good.x[0]=priorRow(1);
    for(int i=1;i<=WAIT;i++){
        bool done=m.step(good,st,i,ca);
        demand(done==(i==WAIT)&&learned(m.l.core).mask==0,"premature action");
    }
    demand(m.trial.yes&&m.mem.n()==0,"forward test");m.commit();
    demand(learned(m.l.core).mask==1,"write");
    for(int i=1;i<=FOLLOW;i++){
        demand(!m.step(good,st,WAIT+i,ca),"cooldown");
        demand(m.mem.n()==int(i==FOLLOW),"feedback timing");
    }
    demand(m.mem.written[1].win==1,"delayed evidence");
    Monitor v(BASE,false,false,l,{});
    v.prepare(proposal);
    Obs bad;bad.x[0]=priorRow(-1);
    for(int i=1;i<=WAIT;i++)if(v.step(bad,st,i,ca))v.commit();
    demand(!v.trial.yes&&learned(v.l.core).mask==0&&v.decisions==1,"shadow veto");
    cout<<"3.45D memory, routing, validation, cooldown and veto PASS\n";
    cout<<"online_bound_D "<<sizeof(Monitor)+65*sizeof(Obs)+sizeof(Family)+sizeof(Look)<<'\n';
}
} // namespace

int main(int argc,char**argv){
    try{
        Parameters p=Parameters::read();
        if(argc==2&&string(argv[1])=="verify"){verifyD(p);return 0;}
        demand(argc==5,"usage: engine start count threads prefix");
        int start=stoi(argv[1]),n=stoi(argv[2]),threads=stoi(argv[3]);
        demand(start>=0&&n>0&&start+n<=SIZE&&threads>0,"range");
        omp_set_num_threads(threads);
        vector<pair<string,string>> results(n);
        vector<string> errors(n);
        #pragma omp parallel for schedule(dynamic,1)
        for(int i=0;i<n;i++){
            try{results[i]=line(start+i,p);}
            catch(const exception&e){errors[i]=e.what();}
        }
        ofstream o(string(argv[4])+".csv"),h(string(argv[4])+".history.csv");
        o<<cols<<'\n';h<<hc<<'\n';
        for(int i=0;i<n;i++){
            demand(errors[i].empty(),to_string(start+i)+" "+errors[i]);
            o<<results[i].first;h<<results[i].second;
        }
        o.close();h.close();demand(o.good()&&h.good(),"output failure");return 0;
    }catch(const exception&e){cerr<<e.what()<<'\n';return 1;}
}
