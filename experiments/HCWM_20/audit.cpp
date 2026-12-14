#include "core.hpp"
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char path[80];sprintf(path,"runs/%02d.bin",seed);FILE*f=fopen(path,"rb");
 Gene pop[2][2][8];if(fread(pop,sizeof(Gene),32,f)!=32)return 1;fclose(f);
 sprintf(path,"runs/%02d.probe",seed);FILE*pr=fopen(path,"wb");
 sprintf(path,"runs/%02d.metrics",seed);f=fopen(path,"w");
 for(int arm=0;arm<2;arm++)for(int i=0;i<8;i++)for(int k=0;k<6;k++){
 mt19937 r(50000+seed+k*100);double life[8]={},inspect[8]={},acc[8]={},fault[6]={},fc=0;
 for(int l=0;l<128;l++){
 Trial z[T];scene(z,k,r);
 for(int test=0;test<(k==5?8:1);test++){
 Net b(pop[arm][test==4?0:1][i],test==3);float energy=22;int end=T;
 for(int t=0;t<T;t++){
 Trial v=z[t];int disagree=0;
 for(int j=1;j<4;j++)disagree+=v.sign[j]!=v.sign[0];
 if(test==5)for(int j=1;j<4;j++)v.sign[j]=z[(t+17)%T].sign[j]*z[(t+17)%T].sign[0]*v.sign[0];
 Net pre=b;float signal=b.decide(v,arm);bool ask=signal>0;
 if(test==1)ask=false;
 if(test==2)ask=disagree>=2;
 if(test==6)ask=true;
 if(test==7)ask=disagree>=(v.price>0?2:1);
 bool wrong=v.sign[0]!=v.truth;
 if(test==0&&l<32){
 float row[7]={float(v.sign[0]),float(v.mag),float(v.price),float(disagree),float(wrong),signal,float(ask)};
 fwrite(row,sizeof(float),7,pr);fwrite(b.h,sizeof(float),H,pr);
 }
 if(test==0&&k==5&&!wrong){
 fc++;fault[0]+=ask;Trial u=v;
 u.sign[0]*=-1;Net one=pre;fault[1]+=one.decide(u,arm)>0;
 for(int j=1;j<4;j++)u.sign[j]*=-1;
 Net all=pre;fault[2]+=all.decide(u,arm)>0;
 u=v;for(int j=1;j<4;j++)u.sign[j]=v.sign[0];
 Net agree=pre;fault[3]+=agree.decide(u,arm)>0;
 for(int j=1;j<4;j++)u.sign[j]=-v.sign[0];
 Net contrary=pre;fault[4]+=contrary.decide(u,arm)>0;
 Net after=b;fault[5]+=ask;
 }
 bool ok=ask||!wrong;inspect[test]+=ask;acc[test]+=ok;
 energy+=(ok?.25f:-3.75f)-(ask?cost(v.price):0.f);b.update(ask,ok?1:-1);
 if(energy<=0&&end==T)end=t+1;
 }
 life[test]+=end;
 }
 }
 for(int test=0;test<(k==5?8:1);test++){
 fprintf(f,"%d,%d,%d,%d,%.8f,%.8f,%.8f",arm,i,k,test,life[test]/128,inspect[test]/8192,acc[test]/8192);
 for(int j=0;j<5;j++)fprintf(f,",%.8f",fc?fault[j]/fc:0);
 fprintf(f,"\n");
 }
 }
 fclose(f);fclose(pr);
}
