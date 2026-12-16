#pragma once
// The published 3.45B v2 policy and generator are immutable dependencies.
#include "../study345b/learner.hpp"

namespace revision {
constexpr int HORIZON=128, REVIEW=4, MINROW=128, VALIDATE=64;
constexpr int FUTURE=32, REQUIRE=4;
enum Policy {LOCKED, RECHECK, REFIT, DIRECT};
struct Parameters {
    double cutoff, retrieval;
    static Parameters read(){
        ifstream f("../study345b/dev/lock.txt");
        double tau,h; int a,b,c,d,e,j;
        if(!(f>>tau>>h>>a>>b>>c>>d>>e>>j) || j!=4 || h!=5 ||
           abs(tau-6.143772827)>1e-11 || a!=2||b!=4||c!=2||d!=5||e!=0)
            throw runtime_error("3.45B lock mismatch");
        return {tau+1.5*(j/3),h};
    }
};
inline void demand(bool ok,const string&why){
    if(!ok)throw runtime_error(why);
}
inline Map& learned(Agent&a){return a.live.id?a.live:a.spare;}
inline const Map& learned(const Agent&a){return a.live.id?a.live:a.spare;}
inline const Map& original(const Agent&a){return a.live.id?a.spare:a.live;}
inline bool entered(const Agent&a){return a.memory&&a.live.id!=0;}

// Log marginal likelihood for a free row, minus calibrated row likelihood.
// Each likelihood is conditional on the randomized actions actually disclosed.
inline double factor(const Row&x,double b){
    static const array<LogQ,17> atoms=[]{
        array<LogQ,17> a;
        for(int j=0;j<=16;j++)a[j]=LogQ(.005*(j-8));
        return a;
    }();
    double peak=-INF, l[17];
    for(int j=0;j<=16;j++){l[j]=atoms[j](x);peak=max(peak,l[j]);}
    double s=0;
    for(double v:l)s+=exp(v-peak);
    return peak+log(s/17.)-LogQ(b)(x);
}
struct Evidence {
    array<Obs,HORIZON> buf{};
    Obs sum{};
    int used=0;
    void observe(const Obs&x){
        Obs&slot=buf[used%HORIZON];
        sum.add(slot,-1);slot=x;sum.add(slot);++used;
    }
    void clearRow(int k){
        sum.x[k]=Row{};
        for(Obs&o:buf)o.x[k]=Row{};
    }
};
struct Change{
    int k=-1;
    bool add=false;
    double screen=0, validation=0;
    Row estimate{};
    explicit operator bool()const{return k>=0;}
};
// The operation changes one membership flag and only its associated estimate.
// Learned membership is allowed to become empty. There is no known pair size.
inline void applyChange(Agent&a,const Change&c){
    Map&v=learned(a);
    demand(a.memory&&c.k>=0&&c.k<K&&bool(v.mask>>c.k&1)!=c.add,"invalid structural write");
    if(c.add){
        v.mask|=1<<c.k;v.learning.x[c.k]=c.estimate;
        v.m[c.k]=clip(c.estimate.mean());
    }else{
        v.scrub(c.k,original(a).m[c.k]);
    }
    a.run=0;  // An old context likelihood ratio is stale after a map edit.
}
struct Reviewer{
    Policy method;
    Evidence history;
    Change pending;
    Row fresh{};
    int age=0, proposals=0, rejects=0, expired=0, adds=0, drops=0;
    explicit Reviewer(Policy p):method(p){}
    // Called only on observations assigned to the alternative BEFORE feedback.
    // No true regime, target pair, symbol identity, or reward is available.
    Change inspect(const Obs&x,const Map&v,const Vec&b){
        history.observe(x);
        if(pending){
            int k=pending.k;
            fresh.add(x.x[k]);++age;
            double score=factor(fresh,b[k]);
            if(fresh.size()>=MINROW){
                bool accept=pending.add?score>1.5:score<-.75;
                bool reject=pending.add?score<-.75:score>1.5;
                if(accept||reject){
                    Change out=pending;pending=Change{};
                    if(reject){++rejects;return {};}
                    out.validation=score;
                    out.estimate.add(fresh);
                    return out;
                }
            }
            if(age>=VALIDATE){++expired;pending=Change{};}
            return {};
        }
        if(history.used<8||history.used%REVIEW)return {};
        double high=0;Change winner;bool tied=false;
        for(int k=0;k<K;k++){
            auto r=history.sum.x[k];if(r.size()<MINROW)continue;
            bool add=!(v.mask>>k&1);
            double bf=factor(r,b[k]),excess=add?bf-3.:-bf-.90;
            if(excess>high){high=excess;winner={k,add,bf,0,r};tied=false;}
            else if(excess==high&&high>0)tied=true;
        }
        if(tied||!winner)return {};
        ++proposals;
        if(method==DIRECT)return winner;
        pending=winner;fresh=Row{};age=0;
        return {};
    }
    // REFIT estimates all sufficiently sampled memberships afresh. It shares
    // the exposure rule and rolling window but has no pending proposal.
    void refit(Agent&a,const Obs&x){
        history.observe(x);
        if(history.used<8||history.used%REVIEW)return;
        Map&v=learned(a);
        for(int k=0;k<K;k++){
            Row r=history.sum.x[k];if(r.size()<MINROW)continue;
            bool selected=factor(r,original(a).m[k])>log(.85/.15);
            if(selected!=bool(v.mask>>k&1)){
                applyChange(a,Change{k,selected,0,0,r});
                if(selected)adds++;else drops++;
            }
            if(selected){v.m[k]=clip(r.mean());v.learning.x[k]=r;}
        }
    }
    void commit(Agent&a,const Change&c){
        applyChange(a,c);history.clearRow(c.k);
        if(c.add)++adds;else ++drops;
    }
    int edits()const{return adds+drops;}
};
struct Learner{
    Agent core;
    Reviewer review;
    Learner(Vec b,Parameters p,Policy kind):core(b,ARCHIVE,p.cutoff,p.retrieval),review(kind){}
    // The base policy can retrieve on this update. In that event the reviewed
    // table is now inactive. Only its own entries are ever edited.
    Change step(const Obs&x,const Stats&stats,int t,const Cache&cache){
        bool exposed=entered(core);
        core.advance(x,stats,t,cache);
        if(!exposed||review.method==LOCKED)return {};
        if(review.method==REFIT){review.refit(core,x);return {};}
        return review.inspect(x,learned(core),original(core).m);
    }
};
static_assert(sizeof(Learner)+65*sizeof(Obs)+sizeof(Family)+sizeof(Look)<65536,
              "logical per-policy memory cap exceeded");
} // namespace revision
