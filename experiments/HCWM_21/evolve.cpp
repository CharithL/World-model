#include "core.hpp"
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char name[90];sprintf(name,"runs/%02d.bin",seed);auto f=fopen(name,"wb");
 for(int arm=0;arm<3;arm++){
 mt19937 r(1900+seed),tie(3300+seed),w(5300+seed);
 normal_distribution<float> n;
 Gene pop[P],next[P];for(auto&g:pop)for(auto&v:g.w)v=.55*n(r);
 fwrite(pop,sizeof(Gene),8,f);
 for(int gen=0;gen<G;gen++){
 int score[P]={},ix[P];iota(ix,ix+P,0);
 for(int l=0;l<12;l++){Trial z[T];scene(z,w,false);for(int j=0;j<P;j++)score[j]+=run(pop[j],arm,z);}
 shuffle(ix,ix+P,tie);stable_sort(ix,ix+P,[&](int a,int b){return score[a]>score[b];});
 for(int j=0;j<P;j++){next[j]=pop[ix[j%8]];for(auto&v:next[j].w)if(r()%100<13)v+=.3f*n(r);}
 copy(next,next+P,pop);
 }
 fwrite(pop,sizeof(Gene),8,f);
 }
 fclose(f);
}
