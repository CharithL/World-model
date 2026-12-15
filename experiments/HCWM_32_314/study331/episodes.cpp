#include "base/contrast/net.hpp"
int main(int argc,char**argv){
  assert(argc==3); std::ofstream trace(argv[2],std::ios::binary); assert(trace);
  int slot=stoi(argv[1]),pair=(slot-31101)/2;
  int seed=slot;
  // Keep the first four training pairs. Rotate held-out even-numbered partners.
  if(pair>=4 && slot%2==0)seed=31110+2*((pair-4+1)%8);
  Model model;model.load("base/contrast/main/"+to_string(seed)+".bin");
  Tape t(model);Env env(1160000000+pair);RNG g(1170000000+pair);
  int tasks[]={0,3,4};
  for(int episode=0;episode<8192;episode++){
    t.reset();env.mode=env.g.draw(3);
    for(int j=0;j<49;j++){
      after=g.bit();bool query=j==48;
      int task=query&&pair>=4?1+episode%2:tasks[g.draw(3)];
      Trial r=env.gen(0,-1,task);
      t.push(0,r.mask,r.randomBits,8*task+(r.b^r.ext));
      V h=t.state();
      if(!query){
        float row[34]={};copy_n(h.a,32,row);
        t.push(6);float p=t.values()[0];auto scores=decide(t); int a=choice(scores);
        float strengths[5]={p,scores[2],scores[3],float(p>0),float(a>1)}; trace.write((char*)strengths,sizeof strengths);assert(trace);
        row[32]=p>0;row[33]=a>1;play(t,r,p,a);
        if(j>=32&&fwrite(row,4,34,stdout)!=34)return 2;
      }else{
        t.push(6);float p=t.values()[0];auto v=decide(t);
        float orig[4]={p,v[2],v[3],float(task)};
        if(fwrite(orig,4,4,stdout)!=4)return 3;
        unsigned last=0;
        for(int k=0;k<2;k++){
          unsigned mask;int a,b;
          do{a=g.draw(8);b=g.draw(8);mask=(1u<<a)|(1u<<b);}
          while(a==b||mask==last||((a/2==b/2)!=(pair>=4)));
          last=mask;
          V q=h;for(int l=0;l<32;l++)if((mask>>(l%8))&1)q[l]=-q[l];
          t.reset(q);
          float row[35]={};copy_n(q.a,32,row);
          t.push(6);row[32]=t.values()[0]>0;row[33]=choice(decide(t))>1;row[34]=mask;
          if(fwrite(row,4,35,stdout)!=35)return 4;
        }
      }
    }
  }
}
