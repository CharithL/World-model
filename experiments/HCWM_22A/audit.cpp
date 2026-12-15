// Compile only the portion of HCWM 2.2 before main (see run.sh).
#include "policies.hpp"
#include <array>
#include <cassert>
#include <map>
#include <string>
#include <tuple>

constexpr int K = 12;
using Row = array<int, K>;
struct Record { Row d{}, err{}; };
struct Pair { Record input, memory; };
using RNG = mt19937;

int total(const Row& r) { return accumulate(r.begin(), r.end(), 0); }
int at_most(const Record& h, int threshold) {
  int n = 0;
  for (int t=0; t<K; ++t) n += h.err[t] && h.d[t]<=threshold;
  return n;
}
bool sorted_errors(const Record& h) {
  int low = 4, high = -1;
  for (int t=0; t<K; ++t)
    if (h.err[t]) low = min(low,h.d[t]);
    else high = max(high,h.d[t]);
  return low >= high;
}
bool eligible(const Record& h) {
  return count(h.d.begin(),h.d.end(),0)>=2 &&
    count_if(h.d.begin(),h.d.end(),[](int x){return x>=2;})>=4;
}
Pair legacy(RNG& r) {
  Hist old = history(r);
  Pair p;
  for (int t=0; t<K; ++t) {
    p.memory.d[t] = p.input.d[t] = old.d[t];
    p.input.err[t] = old.errIn[t];
    p.memory.err[t] = old.errMem[t];
  }
  assert(eligible(p.input) && total(p.input.err)==4 && total(p.memory.err)==4);
  assert(sorted_errors(p.memory) && !at_most(p.memory,1));
  return p;
}
void sample_errors(Record& h, int state, RNG& r, const World& w, bool four) {
  uniform_real_distribution<float> u(0,1);
  do {
    for(int t=0;t<K;t++) h.err[t] = w.error({h.d[t],state,u(r),u(r)},0);
  } while(four && total(h.err)!=4);
}
// Given the error sequence and delay counts, input-fault permutations are uniform.
// Leave all short events and the last event intact, including the last delay.
Pair matched(RNG& r, const World& w) {
  for (;;) {
    Record m;
    for (auto& d:m.d) d=r()%D;
    if (!eligible(m)) continue;
    sample_errors(m,2,r,w,true);
    vector<int> high;
    int errors=0;
    for(int j=0;j<K-1;j++) if(m.d[j]>=2) {
      high.push_back(m.d[j]);
      errors+=m.err[j];
    }
    if(!errors || errors==int(high.size()) ||
       *min_element(high.begin(),high.end())==*max_element(high.begin(),high.end())) continue;
    shuffle(high.begin(),high.end(),r);
    Record i=m;
    for(int j=0;j<K-1;j++) if(m.d[j]>=2) {
      i.d[j]=high.back();
      high.pop_back();
    }
    assert(high.empty() && i.err==m.err && i.d.back()==m.d.back());
    for(int d=0;d<D;d++)
      assert(count(i.d.begin(),i.d.end(),d)==count(m.d.begin(),m.d.end(),d));
    return {i,m};
  }
}

enum Method { ZERO, ONE, SHORT, SORTED, LAST, COUNT, SLOPE, LR, MAP2,
              PAYOFF, BLIND, CYCLE, STAY, METHODS };
const char* names[]={"zero","one","short","sorted","last","count","slope","lr",
                     "map2","ideal","blind","cycle","stay"};
using Choices = array<int,METHODS>;
Choices decide(const Record& h, int gap, const World& w) {
  Ideal ideal, blind;
  ideal.W=blind.W=w;
  blind.W.blind=true;
  Cycle cycle; StaySwitch stay;
  double ll=0;
  int sd=0, sde=0;
  for(int t=0;t<K+gap;t++) {
    int d=t<K?h.d[t]:0, e=t<K?h.err[t]:0;
    ideal.learn(0,d,!e); blind.learn(0,d,!e);
    cycle.learn(0,d,!e); stay.learn(0,d,!e);
    double p=w.perr(1,0,d), q=w.perr(2,0,d);
    ll+=e?log(q/p):log((1-q)/(1-p));
    sd+=d; sde+=e*d;
  }
  int n=total(h.err);
  // Gap successes are extra observations. The sorted test still refers to
  // the initial 12. A success at zero cannot break its ordering.
  return {
    at_most(h,0)?1:2, at_most(h,1)>at_most(h,0)?1:2, at_most(h,1)?1:2,
    sorted_errors(h)?2:1, !gap && h.err.back() && h.d.back()<=1?1:2,
    n>=4?1:2, (K+gap)*sde>sd*n?2:1, ll>0?2:1,
    ideal.b[2]>ideal.b[1]?2:1, ideal.choose(3), blind.choose(3),
    cycle.choose(3), stay.choose(3)
  };
}

struct Counts {
  int action[3][3]={};  // state x action
  void add(int s,int a) { ++action[s][a]; }
};
struct HistoryCounts {
  int n=0, zero=0, one=0, low=0, top=0, support=0;
  long long error[4]={}, exposure[4]={};
  void add(const Record& h) {
    n++; zero+=at_most(h,0)>0; one+=at_most(h,1)>at_most(h,0);
    low+=at_most(h,1)>0; top+=sorted_errors(h);
    support+=(eligible(h) && total(h.err)==4);
    for(int t=0;t<K;t++) {
      ++exposure[h.d[t]];
      error[h.d[t]]+=h.err[t];
    }
  }
};
struct Audit {
  map<tuple<string,int,int>,Counts> score;
  map<pair<string,int>, HistoryCounts> hist;
  void add(const string& cell, int s, const Record& h, const World& w, bool gaps=true) {
    hist[{cell,s}].add(h);
    for(int g:{0,3}) {
      if(g && !gaps) break;
      auto a=decide(h,g,w);
      for(int j=0;j<METHODS;j++) score[{cell,g,j}].add(s,a[j]);
    }
  }
  void add(const string& cell, const Pair& p, const World& w) {
    add(cell,1,p.input,w);
    add(cell,2,p.memory,w);
  }
  void save(const char* panel,int seed,FILE* sc,FILE* hs) const {
    for(const auto& [key,c]:score) {
      auto [cell,g,j]=key;
      fprintf(sc,"%s,%d,%s,%d,%s",panel,seed,cell.c_str(),g,names[j]);
      for(auto& row:c.action) for(int x:row) fprintf(sc,",%d",x);
      fprintf(sc,"\n");
    }
    for(const auto& [key,c]:hist) {
      auto [cell,s]=key;
      fprintf(hs,"%s,%d,%s,%d,%d,%d,%d,%d,%d,%d",panel,seed,cell.c_str(),s,
              c.n,c.zero,c.one,c.low,c.top,c.support);
      for(int d=0;d<4;d++) fprintf(hs,",%lld,%lld",c.error[d],c.exposure[d]);
      fprintf(hs,"\n");
    }
  }
};

// Closed loop. The short rule buys a remedy only after an accept error
// in the previous 12 trials. The fallback is accept. No forced warm-up.
struct Window : Policy {
  int cutoff, t=0, last=-100, low=-100;
  explicit Window(int c):cutoff(c){}
  int choose(int) override {return t-last>K?0:t-low<=K?1:2;}
  void learn(int a,int d,int ok) override {
    if(a==0 && !ok) { last=t; if(d<=cutoff) low=t; }
    ++t;
  }
};
struct Play {
  int steps=0, bought=0, healthy=0, needed=0, correct=0, errors=0;
  int queries=0, accepts=0, eligible4=0, sorted4=0;
  void run(Policy& p,const Trial* z,const World& w,bool oracle=false) {
    float energy=START;
    int streak=0;
    Record h;
    for(int t=0;t<T;t++) {
      auto u=z[t];
      int need=NEED[u.state][u.d];
      int a=oracle?need:p.choose(u.d);
      bool err=w.error(u,a);
      if(u.d==3) {
        queries++;
        if(streak>=K) {
          accepts++;
          if(eligible(h) && total(h.err)==4) {
            eligible4++;
            sorted4+=sorted_errors(h);
          }
        }
      }
      ++steps; errors+=err;
      if(!u.state) { ++healthy; bought+=a!=0; }
      if(need) { ++needed; correct+=a==need; }
      if(!oracle) p.learn(a,u.d,!err);
      energy+=(err?-LOSS:GAIN)-(a?PRICE:0);
      if(energy<=0) break;
      if(a) streak=0;
      else { h.d[streak%K]=u.d; h.err[streak%K]=err; ++streak; }
    }
  }
};
void play(const char* panel,int seed,int num,RNG& r,FILE* file) {
  const char* policy[]={"oracle","ideal","blind","accept","cycle","stay",
                        "window0","window01","window_all"};
  Play stats[2][9];
  for(int i=0;i<num;i++) {
    Trial z[T]; scene(z,r);
    for(int k=0;k<2;k++) {
      World w; if(k) w.scale=.75f;
      Ideal ideal, blind;
      ideal.W=blind.W=w; blind.W.blind=true;
      Fixed accept(0); Cycle cycle; StaySwitch stay;
      Window zero(0), low(1), all(3);
      Policy* ps[]={&accept,&ideal,&blind,&accept,&cycle,&stay,&zero,&low,&all};
      for(int j=0;j<9;j++) stats[k][j].run(*ps[j],z,w,j==0);
    }
  }
  for(int k=0;k<2;k++) for(int j=0;j<9;j++) {
    const auto& p=stats[k][j];
    fprintf(file,"%s,%d,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
      panel,seed,k?"weak":"normal",policy[j],num,p.steps,p.errors,p.healthy,p.bought,
      p.needed,p.correct,p.queries,p.accepts,p.eligible4,p.sorted4);
  }
}

int main() {
  FILE* sc=fopen("scores.csv","w"), *hs=fopen("histories.csv","w"), *pl=fopen("play.csv","w");
  assert(sc && hs && pl);
  fprintf(sc,"panel,seed,cell,gap,policy,h0,h1,h2,i0,i1,i2,m0,m1,m2\n");
  fprintf(hs,"panel,seed,cell,state,n,zero,one,short,sorted,eligible4,e0,n0,e1,n1,e2,n2,e3,n3\n");
  fprintf(pl,"panel,seed,scale,policy,lives,steps,errors,healthy,bought,needed,correct,queries,accept12,eligible4,sorted4\n");
  for(int seed=0;seed<24;seed++) {
    World w;
    RNG archive(12000+seed);
    Audit a;
    for(int j=0;j<512;j++) a.add("original",legacy(archive),w);
    a.save("archive",seed,sc,hs);
    for(int panel=0;panel<2;panel++) {
      const char* name=panel?"confirm":"first";
      unsigned start=2200000+panel*100000+seed;
      RNG orig(start), tie(start+100), conditional(start+200), match(start+300),
          perm(start+400), natural(start+500), sw(start+600), live(start+700);
      Audit b;
      constexpr int num=2048;
      for(int j=0;j<num;j++) {
        Pair p=legacy(orig);
        b.add("original",p,w);
        Pair untied=p;
        Row ix;
        iota(ix.begin(),ix.end(),0);
        shuffle(ix.begin(),ix.end(),tie);
        stable_sort(ix.begin(),ix.end(),[&](int l,int r){return p.memory.d[l]>p.memory.d[r];});
        untied.memory.err.fill(0);
        for(int k=0;k<4;k++) untied.memory.err[ix[k]]=1;
        b.add("retied",untied,w);
        Pair fixed=p;
        sample_errors(fixed.memory,2,conditional,w,true);
        b.add("conditional",fixed,w);
        b.add("matched",matched(match,w),w);
        // Erase association. Symmetrize each pair in both orientations
        // for a second, exact, pipeline null.
        Pair null=fixed;
        shuffle(null.input.err.begin(),null.input.err.end(),perm);
        shuffle(null.memory.err.begin(),null.memory.err.end(),perm);
        b.add("shuffle",null,w);
        b.add("symmetric",fixed,w);
        b.add("symmetric",Pair{fixed.memory,fixed.input},w);
        Pair iid;
        for(int t=0;t<K;t++) iid.memory.d[t]=iid.input.d[t]=natural()%D;
        sample_errors(iid.input,1,natural,w,false);
        sample_errors(iid.memory,2,natural,w,false);
        b.add("stationary",iid,w);
        Trial z[T]; scene(z,sw);
        Record real;
        for(int t=0;t<K;t++) {
          real.d[t]=z[t].d;
          real.err[t]=w.error(z[t],0);
        }
        // Delay is independent of state. Intervene on the query delay only.
        b.add("switching",z[K].state,real,w,false);
      }
      b.save(name,seed,sc,hs);
      play(name,seed,num,live,pl);
    }
  }
  int rc=fclose(sc) | fclose(hs) | fclose(pl);
  return rc!=0;
}
