from pathlib import Path
s=Path('brain.hpp').read_text().replace('Output decide(int a,int b','Output decide(float a,float b').replace('void feedback(int a,int b','void feedback(float a,float b').replace('auto o=b.decide(z.a[t],z.b[t],','float gain=test==9?.5f:test==10?1.5f:1.f;auto o=b.decide(gain*z.a[t],gain*z.b[t],').replace('b.feedback(z.a[t],z.b[t],','b.feedback(gain*z.a[t],gain*z.b[t],')
s+='''
int main(int argc,char**argv){
 int seed=atoi(argv[1]);char path[80];sprintf(path,"runs/%02d.bin",seed);FILE*in=fopen(path,"rb");
 Gene pop[3][2][8];if(fread(pop,sizeof(Gene),48,in)!=48)return 1;fclose(in);
 sprintf(path,"runs/%02d.transfer",seed);FILE*f=fopen(path,"w");
 for(int env=0;env<2;env++)for(int test:{0,9,10}){
 mt19937 r(55000+seed);Stat st;double life=0;
 for(int j=0;j<256;j++){Scene z;z.make(r,env);for(auto&g:pop[env][1])life+=play(g,z,env,test,&st);}
 fprintf(f,"%d,%d,%f,%f,%f,%f,%f\\n",env,test,life/2048,st.hit/(2048*T),st.look/(2048*T),st.unaided/(2048*T),st.trust/st.trustn);
 }
 fclose(f);}
'''
Path('appearance.cpp').write_text(s)
