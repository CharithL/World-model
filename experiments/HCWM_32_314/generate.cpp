#include "base/contrast/net.hpp"
// Each episode advances under the unedited 3.1 policy. Both branches start from exactly the same state.
int main(int argc,char**argv){
 int seed=atoi(argv[1]);Model m;m.load("base/contrast/main/"+to_string(seed)+".bin");Tape t(m),branch(m);
 for(int split=0;split<3;++split){
  int n=split==0?32768:split==1?8192:16384;
  Env env(seed+1000000*(split+1));RNG g(seed+10000000*(split+1));
  for(int i=0;i<n;i++){
   if(i%32==0){t.reset();env.mode=env.g.draw(3);}
   after=g.bit();int task=split==2?1+i%2:(int[]){0,3,4}[g.draw(3)];
   Trial r=env.gen(0,-1,task);
   t.push(0,r.mask,r.randomBits,8*task+(r.b^r.ext));V orig=t.state();
   t.push(6);float p=t.values()[0];Q q=decide(t);int a=choice(q);
   float x[112]={};copy_n(orig.a,32,x);
   x[32]=p;x[33]=q[2];x[34]=q[3];x[35]=r.answer();x[36]=task;x[37]=after;x[38]=a;x[39]=r.b^r.ext;
   for(int k=0;k<2;k++){
    int u=g.draw(8),v;
    do {v=g.draw(8);}while(u==v||((u/2==v/2)!=(split==2)));
    V alt=orig;float *b=x+40+36*k;
    for(int j:{u,v})for(int l=j;l<32;l+=8){b[l]=1.6f*(2*g.bit()-1);alt[l]+=b[l];}
    branch.reset(alt);branch.push(6);float f=branch.values()[0];int c=choice(decide(branch));
    b[32]=f>0;b[33]=c>1;b[34]=(c>1?revise(branch,r,c):f)>0;b[35]=c;
   }
   play(t,r,p,a);if(fwrite(x,sizeof(float),112,stdout)!=112)return 1;
  }
 }
}
