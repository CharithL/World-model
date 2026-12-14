#define main evolve_main
#include "sim.cpp"
#undef main
void observe(Brain&b,int k,int x,int right,bool reset){
 int a=b.act(k,x,reset);b.feedback(a*right,reset);
}
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char name[64];sprintf(name,"runs/%02d.bin",seed);FILE*save=fopen(name,"rb");
 Gene g[4][2][2][8];if(fread(g,sizeof(Gene),128,save)!=128)return 1;fclose(save);
 sprintf(name,"runs/%02d.csv",seed);FILE*f=fopen(name,"w");
 for(int env=0;env<4;env++)for(int arm=0;arm<2;arm++)for(int test=0;test<5;test++){
 if(arm==0&&test==3)continue;
 int active=test==3?0:arm;
 auto&pop=g[env][arm][test==4?0:1];mt19937 w(50000+seed);double life=0;
 for(int j=0;j<256;j++){Scene z;build(z,env,w);for(auto&dna:pop)life+=play(dna,active,z,test);}
 for(int type=0;type<5;type++){
 // same group, two-group linked, two-group unrelated, two distractors, novel polarities
 mt19937 r(80000+seed);
 double hit[2]={},change=0;int n=0;
 for(int j=0;j<512;j++){
 int pol[K],order[K],state[]={bit(r),bit(r)};
 for(int k=0;k<K;k++){int p=bit(r);pol[k]=type==4?p:sign(k);}
 int a=r()%K,b=(a+1+r()%5)%K;
 bool two=type>=1&&type<=3;
 if(two)b=type==2?(a+1+2*(r()%3))%K:(a+2+2*(r()%2))%K;
 int x=bit(r),y=bit(r);int pre[18],prex[18];
 iota(order,order+K,0);
 for(int i=0;i<18;i++){if(i%K==0)shuffle(order,order+K,r);pre[i]=order[i%K];prex[i]=bit(r);}
 int distract[2]={(a+1)%K,(a+3)%K},dx[2]={bit(r),bit(r)};
 for(auto&dna:pop){
 Brain h(dna,active,test);bool reset=test==2;
 for(int i=0;i<18;i++){int k=pre[i];observe(h,k,prex[i],prex[i]*pol[k]*state[two?k%2:0],reset);}
 int acts[2];for(int rev=0;rev<2;rev++){
 Brain copy=h;int v=state[two?a%2:0]*(1-2*rev);
 observe(copy,a,x,v*pol[a]*x,reset);
 if(type==3)for(int t=0;t<2;t++)observe(copy,distract[t],dx[t],state[1-a%2]*pol[distract[t]]*dx[t],reset);
 acts[rev]=copy.act(b,y,reset);hit[rev]+=acts[rev]==y*pol[b]*(type==2?state[b%2]:v);
 }
 change+=acts[0]!=acts[1];n++;
 }
 }
 fprintf(f,"%d,%d,%d,%d,%d,%.8f,%.8f,%.8f,%.8f\n",seed,env,arm,test,type,life/2048,hit[0]/n,hit[1]/n,change/n);
 }
 }
 fclose(f);
}
