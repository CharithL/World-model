#include "core.hpp"
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char path[80];sprintf(path,"runs/%02d.bin",seed);FILE*f=fopen(path,"wb");
 for(int arm=0;arm<2;arm++){
 mt19937 r(4400+seed),world(8400+seed),tie(9300+seed);normal_distribution<float> n;
 Gene pop[P],next[P];for(auto&g:pop)for(auto&v:g.w)v=.55f*n(r);
 fwrite(pop,sizeof(Gene),8,f);
 for(int gen=0;gen<G;gen++){
 int score[P]={},idx[P];iota(idx,idx+P,0);
 for(int j=0;j<12;j++){Trial z[T];scene(z,-1,world);for(int i=0;i<P;i++)score[i]+=life(pop[i],z,arm);}
 shuffle(idx,idx+P,tie);stable_sort(idx,idx+P,[&](int a,int b){return score[a]>score[b];});
 for(int i=0;i<P;i++){next[i]=pop[idx[i%8]];for(auto&v:next[i].w)if(r()%100<12)v+=.28f*n(r);}
 copy(next,next+P,pop);
 }
 fwrite(pop,sizeof(Gene),8,f);
 }
 fclose(f);
}
