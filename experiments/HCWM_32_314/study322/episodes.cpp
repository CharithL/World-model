// Every body in a pair receives identical external stimuli and fault draws.
// The only edited state is the copy used for the last, scored step.
#include "base/contrast/net.hpp"
int main(int argc, char** argv){
  if(argc!=2) return 1;
  int seed=stoi(argv[1]); assert(seed>=31101 && seed<=31124);
  int pair=(seed-31101)/2;
  Model model; model.load("base/contrast/main/"+to_string(seed)+".bin");
  Tape t(model);
  Env env(1132000000+pair); RNG g(1142000000+pair);
  int tasks[]={0,3,4};
  for(int ep=0;ep<8192;ep++){
    t.reset(); env.mode=env.g.draw(3);
    for(int step=0;step<=16;step++){
      bool query=step==16;
      after=g.bit();
      int task=(query && pair>=4)?1+ep%2:tasks[g.draw(3)];
      Trial r=env.gen(0,-1,task);
      t.push(0,r.mask,r.randomBits,8*task+(r.b^r.ext));
      int u=-1,v=-1;
      if(query){
        u=g.draw(8);
        do {v=g.draw(8);} while(v==u || ((u/2==v/2)!=(pair>=4)));
        V h=t.state();
        for(int j=0;j<32;j++) if(j%8==u || j%8==v) h[j]=-h[j];
        t.reset(h);
      }
      float row[38]={};copy_n(t.state().a,32,row);
      t.push(6);float p=t.values()[0];int a=choice(decide(t));
      row[32]=p>0;row[33]=a>1;row[34]=task;row[35]=u;row[36]=v;row[37]=r.b^r.ext;
      if(!query) play(t,r,p,a);
      if(fwrite(row,sizeof(float),38,stdout)!=38)return 2;
    }
  }
}
