#include <random>
#include <cstdio>
using namespace std;
int bit(mt19937&r){return r()%2?1:-1;}
int main(){
 puts("seed,heuristic,known_relations");
 for(int seed=0;seed<24;seed++){
 mt19937 eval(80000+seed);double ok=0;
 for(int j=0;j<512;j++){
 int state=bit(eval);bit(eval);int pol[6],last[6]={};
 for(int&v:pol)v=bit(eval);
 int a=eval()%6,b=(a+1+eval()%5)%6;bit(eval);bit(eval);
 for(int t=0;t<32;t++){if(eval()%10==0)state*=-1;int k=eval()%6;bit(eval);last[k]=state*pol[k];}
 // Transfer the inferred reversal from source a to b. Missing observations get chance credit.
 if(!last[a]||!last[b])ok+=.5;
 else for(int s:{state,-state})ok+=.5*(last[b]*last[a]*s*pol[a]==s*pol[b]);
 }
 printf("%d,%.9f,1\n",seed,ok/512);
 }}
