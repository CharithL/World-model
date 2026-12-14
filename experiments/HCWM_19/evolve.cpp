#include "brain.hpp"
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char path[80];sprintf(path,"runs/%02d.bin",seed);auto f=fopen(path,"wb");
 for(int env=0;env<3;env++){
 mt19937 r(3450+seed),world(4430+seed),tie(5150+seed);normal_distribution<float> n;
 Gene pop[P],next[P];for(auto&g:pop)for(auto&v:g.w)v=.5f*n(r);
 fwrite(pop,sizeof(Gene),8,f);
 for(int gen=0;gen<G;gen++){
 int score[P]={},idx[P];iota(idx,idx+P,0);
 for(int j=0;j<12;j++){Scene z;z.make(world,env);for(int i=0;i<P;i++)score[i]+=play(pop[i],z,env,0);}
 shuffle(idx,idx+P,tie);stable_sort(idx,idx+P,[&](int a,int b){return score[a]>score[b];});
 for(int i=0;i<P;i++){next[i]=pop[idx[i%8]];for(auto&v:next[i].w)if(r()%100<13)v+=.3f*n(r);}
 copy(next,next+P,pop);
 }
 fwrite(pop,sizeof(Gene),8,f);
 }
 fclose(f);
}
