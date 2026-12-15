// Independent lifespan replay with the original 2.2 life() function.
#include "policies.hpp"

int main() {
  const char* panels[]={"archive","first","confirm"};
  const char* policies[]={"oracle","ideal","stay","cycle","accept","resample","rehearse","blind"};
  puts("panel,seed,scale,policy,member,steps,lives");
  for(int panel=0;panel<3;panel++) for(int seed=0;seed<24;seed++) {
    int n=panel?2048:256;
    int scores[2][8]={};
    mt19937 r((panel?2200700+(panel-1)*100000:9900)+seed);
    for(int k=0;k<n;k++) {
      Trial z[T];
      scene(z,r);
      for(int t=0;t<2;t++) {
        World w; if(t) w.scale=.75f;
        Fixed acc(0), res(1), reh(2);
        Cycle cycle; StaySwitch stay;
        Ideal ideal, blind;
        ideal.W=blind.W=w; blind.W.blind=true;
        Policy* group[]={&acc,&ideal,&stay,&cycle,&acc,&res,&reh,&blind};
        for(int j=0;j<8;j++) scores[t][j]+=life(*group[j],z,w,nullptr,j==0);
      }
    }
    for(int t=0;t<2;t++) for(int j=0;j<8;j++)
      printf("%s,%d,%s,%s,%d,%d,%d\n",panels[panel],seed,t?"weak":"normal",
             policies[j],j,scores[t][j],n);
  }
}
