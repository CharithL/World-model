#pragma once
#include "../study345c/revision.hpp"
namespace monitor {
using namespace revision;
constexpr int WAIT=12, FOLLOW=12, PRACTICE=12, SIZE=1024;
enum Rule {BASE, OWN, SWAP, POOL, FIXED, KEEP, ACCEPTED, SEVEN, FIT, LOCK};
const char* const names[]={"L8","L9","swap","pool","fixed","keep","accepted","L7","refit","locked"};

struct Tally {
    int n=0, win=0;
    void add(bool w){++n;win+=w;}
    double offset()const{return clamp(log((win+2.)/(n-win+2.)),-2.,2.);}
};
struct Memory {
    Tally all[2],written[2];
    void record(bool add,bool accepted,bool win){
        all[add].add(win);if(accepted)written[add].add(win);
    }
    double prior(Rule m,bool add)const{
        if(m==OWN||m==SWAP)return all[add].offset();
        if(m==ACCEPTED)return written[add].offset();
        if(m==POOL)return Tally{all[0].n+all[1].n,all[0].win+all[1].win}.offset();
        if(m==FIXED)return add?1.:-1.;
        return 0;
    }
    int n()const{return all[0].n+all[1].n;}
};
struct Trial{
    Change proposal;
    double old=0,alt=0,delta=0,offset=0;
    bool yes=false,redirected=false;
    int rows=0;
    double evidence(const Row&x)const{return LogQ(alt)(x)-LogQ(old)(x);}
};
struct Monitor{
    Rule rule;
    bool faulty,practice;
    Learner l;
    Memory mem;
    int waiting=0,cooldown=0,decisions=0,reroutes=0;
    Trial trial{};
    Row validation{},follow{};
    Monitor(Rule r,bool impaired,bool train,const Learner&start,Memory h):
        rule(r),faulty(impaired),practice(train),l(start),mem(h){}
    void prepare(Change ch){
        auto&v=learned(l.core);
        trial={};
        if(faulty){
            // Wrong address within the same operation. No hidden pair or regime access.
            for(int j=1;j<K;j++){
                int k=(ch.k+j)%K;
                Row x=l.review.history.sum.x[k];
                if(bool(v.mask>>k&1)==ch.add||x.size()<MINROW)continue;
                ch.k=k;ch.estimate=x;trial.redirected=true;++reroutes;break;
            }
        }
        trial.proposal=ch;trial.old=v.m[ch.k];
        trial.alt=ch.add?clip(ch.estimate.mean()):original(l.core).m[ch.k];
        trial.offset=mem.prior(rule,ch.add);
        validation=Row{};waiting=WAIT;
    }
    // Returns true once per completed decision, whether accepted or vetoed.
    // The caller commits after the counterfactual copies have branched.
    bool step(const Obs&x,const Stats&s,int t,const Cache&ca){
        if(rule>=SEVEN){
            auto cmd=l.step(x,s,t,ca);
            if(cmd)l.review.commit(l.core,cmd);
            return false;
        }
        bool active=entered(l.core);
        l.core.advance(x,s,t,ca);
        if(cooldown){
            if(active)l.review.history.observe(x);
            follow.add(x.x[trial.proposal.k]);
            if(--cooldown==0&&practice&&follow.size()){
                double z=trial.evidence(follow);
                if(z!=0)mem.record(trial.proposal.add,trial.yes,z>0);
            }
            return false;
        }
        if(!active)return false;
        if(!waiting){
            Change ch=l.review.inspect(x,learned(l.core),original(l.core).m);
            if(ch)prepare(ch);
            return false;
        }
        l.review.history.observe(x);
        validation.add(x.x[trial.proposal.k]);
        if(--waiting)return false;
        trial.delta=trial.evidence(validation);trial.rows=validation.size();
        trial.yes=trial.rows>0&&trial.delta+trial.offset>0&&(rule!=KEEP||trial.proposal.add);
        ++decisions;cooldown=FOLLOW;follow=Row{};
        return true;
    }
    void commit(){if(trial.yes)l.review.commit(l.core,trial.proposal);}
};
static_assert(sizeof(Monitor)+65*sizeof(Obs)+sizeof(Family)+sizeof(Look)<65536,
              "logical per-policy cap");
} // namespace monitor
