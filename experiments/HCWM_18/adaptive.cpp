#define AUDIT
#include "sim.cpp"
struct Episode{
 int map,good[T],side[T],weak[T],hint[T],noise[T][J],ok[T][J];
 void make(mt19937&r){
 map=sign(r);for(int t=0;t<T;t++){
 good[t]=sign(r);side[t]=sign(r);weak[t]=r()%100<65;
 hint[t]=(r()%100<(weak[t]?55:97))?good[t]:-good[t];
 for(int i=0;i<J;i++){noise[t][i]=sign(r);ok[t][i]=r()%4!=0;}
 }}
};
struct Data{double n[2]={},tch[2]={},right[4]={},tot[4]={},hit=0,wrong=0;};
int game(const DNA&g,const Episode&z,int arm,int test,Data*d=nullptr){
 Brain b(g,1);float energy=18;int end=T;
 auto p=g.w+M-5;float eta=arm==1||test==1?0:2*tanhf(p[0]),keep=.5f+.499f*tanhf(p[1]),lambda=.5f+.49f*tanhf(p[2]),strength=0;
 for(int t=0;t<T;t++){
 int side=z.side[t],good=z.good[t],weak=z.weak[t],cue=z.hint[t],map=z.map*(test==2&&t>=24?-1:1);
 int reward=-1;float trace=0;
 for(int i=0;i<=J;i++){
 // Channel 4 gives the physical contrast of the current signal.
 // Opponent-motor connection added only to the touch actuators.
 float h[H];float x[I]={1.f,float(side),float(cue),weak?-1.f:1.f,float(b.last)};
 float best=-1e8;int m=0;
 for(int j=0;j<H;j++){
 auto a=g.w+j*(H+I);float u=0;
 for(int k=0;k<I;k++)u+=x[k]*a[k];
 for(int k=0;k<H;k++)u+=.35f*b.h[k]*a[I+k];
 h[j]=b.h[j]+b.leak*(u/(1+abs(u))-b.h[j]);
 }
 copy(h,h+H,b.h);
 for(int j=test==3?2:0;j<O;j++){
 float v=j<2?(2*j-1)*side*strength:0;
 for(int k=0;k<H;k++)v+=h[k]*g.w[H*(H+I)+j*H+k];
 for(int k=0;k<I;k++)v+=x[k]*g.w[H*(H+I+O)+k*O+j];
 if(v>best){best=v;m=j;}
 }
 b.last=m<2?m*2-1:0;
 if(!i&&d){
 d->n[weak]++;d->tch[weak]+=m<2;
 if(m<2){d->right[t/12]+=(2*m-1)==map*side;d->tot[t/12]++;}
 }
 if(m>=2){reward=(m==3?1:-1)==good?1:-1;break;}
 if(i==J)break;
 trace=trace*lambda+(2*m-1)*side;
 energy-=.65f;
 bool valid=side*(2*m-1)==map&&test!=4&&arm!=2;
 cue=z.ok[t][i]?(valid?good:z.noise[t][i]):0;weak=cue==0;
 }
 if(d){d->hit+=reward==1;d->wrong+=reward<0;}
 strength=clamp(keep*strength+eta*reward*trace,-4.f,4.f);
 energy+=reward==1?.25f:-3.75f;
 if(energy<=0&&end==T){end=t+1;if(!d)return end;}
 }
 return end;
}
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char name[80];sprintf(name,"runs/%02d.follow",seed);FILE*f=fopen(name,"w");sprintf(name,"runs/%02d.adapt",seed);FILE*s=fopen(name,"wb");
 for(int arm=0;arm<3;arm++){
 mt19937 r(3000+seed),w(7000+seed),tie(10000+seed);normal_distribution<float> n;
 DNA pop[P],next[P];for(auto&g:pop)for(auto&v:g.w)v=.55f*n(r);
 for(int generation=0;generation<100;generation++){
 int score[P]={},idx[P];iota(idx,idx+P,0);
 for(int j=0;j<16;j++){Episode z;z.make(w);for(int i=0;i<P;i++)score[i]+=game(pop[i],z,arm,0);}
 shuffle(idx,idx+P,tie);
 stable_sort(idx,idx+P,[&](int a,int b){return score[a]>score[b];});
 for(int i=0;i<P;i++){next[i]=pop[idx[i%6]];for(auto&v:next[i].w)if(r()%100<12)v+=.3f*n(r);}
 copy(next,next+P,pop);
 }
 fwrite(pop,sizeof(DNA),6,s);
 for(int test=0;test<5;test++){
 Data d;double life=0;mt19937 eval(100000+seed);
 for(int l=0;l<256;l++){Episode z;z.make(eval);for(int i=0;i<6;i++)life+=game(pop[i],z,arm,test,&d);}
 fprintf(f,"%d,%d,%.8f,%.8f,%.8f,%.8f",arm,test,life/1536,d.tch[1]/d.n[1],d.tch[0]/d.n[0],d.hit/(d.hit+d.wrong));
 for(int j=0;j<4;j++)fprintf(f,",%.0f,%.0f",d.right[j],d.tot[j]);
 fprintf(f,"\n");
 }
 }
 fclose(f);fclose(s);
}
