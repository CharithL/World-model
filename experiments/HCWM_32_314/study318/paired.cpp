// Common external stimuli, fault timing, and sign inversions for two independent bodies.
#include "base/contrast/net.hpp"
int main(int argc,char **argv){
 if(argc!=2) return 1;
 int seed=stoi(argv[1]); assert(seed>=31101 && seed<=31124);
 int pair=(seed-31101)/2;
 Model m; m.load("base/contrast/main/"+to_string(seed)+".bin");
 Tape t(m),branch(m);
 for(int split=0;split<2;split++){
   Env env(911000000+pair+split*10000);
   RNG g(941000000+pair+split*10000);
   constexpr int n=32768;
   for(int i=0;i<n;i++){
     if(i%32==0){ t.reset(); env.mode=env.g.draw(3); }
     after=g.bit();
     int task=split?1+i%2:(int[]){0,3,4}[g.draw(3)];
     Trial r=env.gen(0,-1,task);
     t.push(0,r.mask,r.randomBits,8*task+(r.b^r.ext));
     V alt=t.state(); float row[72]={}; copy_n(alt.a,32,row);
     int block=g.draw(4);
     for(int l=0;l<32;l++) if((l%8)/2==block){row[32+l]=1;alt[l]=-alt[l];}
     t.push(6);float p=t.values()[0];Q q=decide(t);
     row[64]=p;row[65]=q[2];row[66]=q[3];row[67]=task;
     if(split){branch.reset(alt);branch.push(6);row[68]=branch.values()[0]>0;
     row[69]=choice(decide(branch))>1;}
     row[70]=r.b^r.ext;row[71]=after;
     play(t,r,p,choice(q));
     if(fwrite(row,sizeof(float),72,stdout)!=72)return 2;
   }
 }
}
