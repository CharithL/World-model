#define AUDIT
#include "sim.cpp"
double frac(double x,double n){return n?x/n:-1;}
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char path[100];sprintf(path,"runs/%02d.bin",seed);FILE*in=fopen(path,"rb");DNA pop[4][2][6];
 if(fread(pop,sizeof(DNA),48,in)!=48)return 1;fclose(in);
 sprintf(path,"runs/%02d.csv",seed);FILE*out=fopen(path,"w");
 for(int env=0;env<4;env++)for(int test=0;test<9;test++){
 mt19937 r(60000+seed);Stat s;double life=0,again=0,stop=0,follow=0,count=0;
 for(int l=0;l<128;l++){
 World z;z.make(r);
 for(auto&g:pop[env][test==8?0:1]){
 life+=play(g,z,env,test,&s);
 if(test!=0)continue;
 Brain b(g,0);int side=z.z[0].marker,other=z.z[0].other;
 if(b.act(side,0,other)<2){
 Brain failed=b,pos=b,neg=b;
 int m=pos.act(side,1,other),n=neg.act(side,-1,other);
 again+=failed.act(side,0,other)<2;stop+=.5*((m>=2)+(n>=2));follow+=m==3&&n==2;count++;
 }
 }}
 fprintf(out,"%d,%d,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.0f\n",env,test,life/768,s.touch/s.blank,s.known/s.visible,frac(s.right,s.touch),s.hit/s.total,s.timeout/s.total,s.cost/s.total,frac(s.early,s.ne),frac(s.late,s.nl),frac(again,count),frac(stop,count),frac(follow,count),s.right/s.blank,count);
 }
 fclose(out);
}
