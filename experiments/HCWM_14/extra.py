from pathlib import Path
# Reuse the core simulator. Last six added genes are avoided to preserve the original random stream.
s=Path('main.cpp').read_text().split('int main(')[0]
s=s.replace('int last=0','float old[K]={},mix; int last=0').replace('leak=.5f','mix=arm==3?.5f+.5f*tanhf(p[1]):0;leak=.5f').replace('base=(arm==2','base=(arm==3||arm==4||arm==2').replace('mod=(arm!=0','mod=((arm!=0&&arm!=3&&arm!=4)').replace('for(int j=0;j<K;j++)e[j]=','for(int j=0;j<K;j++)old[j]=e[j];for(int j=0;j<K;j++)e[j]=').replace('(base+mod*r)*e[j]','(base+mod*r)*((1-mix)*e[j]+mix*old[j])')
s+=r"""
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char filename[80];
 sprintf(filename,"runs/%02d.bin",seed);FILE*input=fopen(filename,"rb");
 sprintf(filename,"runs/extra%02d.txt",seed);FILE*out=fopen(filename,"w");
 Gene trained[4][3][8];if(fread(trained,sizeof(Gene),96,input)!=96)return 1;fclose(input);
 for(int at:{16,24,32,40,48}){
 Stats u;mt19937 eval(70000+seed);
 for(int j=0;j<256;j++){Scene z;build(z,2,eval);for(int i=at;i<T;i++)z.right[i]*=-1;
 for(auto&g:trained[3][0])u.life+=play(g,0,z,0,&u);}
 for(int t=-8;t<16;t++)fprintf(out,"%d,%d,%d,%.8f,%.8f\n",seed,at,t,u.hits[at+t]/2048,u.life/2048);
 }
 fclose(out);
 sprintf(filename,"runs/lag%02d.txt",seed);out=fopen(filename,"w");
 sprintf(filename,"runs/lag%02d.bin",seed);FILE*save=fopen(filename,"wb");
 for(int arm:{0,2,3,4}){
 mt19937 r(1000+seed),world(6000+seed),tie(8000+seed);normal_distribution<float> normal;
 Gene pop[P],next[P];for(auto&g:pop)for(auto&v:g.v)v=.55f*normal(r);
 for(int gen=0;gen<G;gen++){
 int score[P]={},idx[P];iota(idx,idx+P,0);
 for(int l=0;l<16;l++){Scene z;build(z,2,world);for(int j=0;j<P;j++)score[j]+=play(pop[j],arm,z,4);}
 shuffle(idx,idx+P,tie);stable_sort(idx,idx+P,[&](int i,int j){return score[i]>score[j];});
 for(int j=0;j<P;j++){next[j]=pop[idx[j%8]];for(float&v:next[j].v)if(r()%100<15)v+=.35f*normal(r);}
 copy(next,next+P,pop);
 }
 fwrite(pop,sizeof(Gene),8,save);
 for(int i=0;i<8;i++){
 Stats u;mt19937 eval(50000+seed);double life=0;
 for(int j=0;j<256;j++){Scene z;build(z,2,eval);u.life+=play(pop[i],arm,z,4,&u);life+=play(pop[i],arm,z,0);}
 Brain b(pop[i],arm,4);
 fprintf(out,"%d,%d,%d,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f\n",seed,arm,i,u.life/256,life/256,b.mix,b.trace,b.mod,u.ok[0]/u.seen[0],u.ok[1]/u.seen[1]);
 }
 }
 fclose(out);fclose(save);
}
"""
Path('lag.cpp').write_text(s)
