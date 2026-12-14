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
 if(test==5)weak=1-weak;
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
 energy-=test==6?2.5f:.65f;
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
 int seed=atoi(argv[1]);char file[80];sprintf(file,"runs/%02d.adapt",seed);
 FILE*f=fopen(file,"rb");DNA g[3][6];if(fread(g,sizeof(DNA),18,f)!=18)return 1;fclose(f);
 sprintf(file,"runs/%02d.shift",seed);f=fopen(file,"w");
 for(int test:{0,3,5,6}){
 mt19937 eval(100000+seed);Data d;double life=0;
 for(int j=0;j<256;j++){
 Episode z;z.make(eval);
 for(int i=0;i<6;i++)life+=game(g[0][i],z,0,test,&d);
 }
 fprintf(f,"%d,%d,%.8f,%.8f,%.8f,%.8f\n",seed,test,life/1536,d.tch[1]/d.n[1],d.tch[0]/d.n[0],d.hit/(d.hit+d.wrong));
 }
 fclose(f);
}
