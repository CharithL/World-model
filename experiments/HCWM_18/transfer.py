from pathlib import Path
s=Path('adaptive.cpp').read_text().split('int main(')[0]
s=s.replace('int reward=-1;','if(test==5)weak=1-weak;\n int reward=-1;').replace('energy-=.65f;', 'energy-=test==6?2.5f:.65f;')
s+='''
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
 fprintf(f,"%d,%d,%.8f,%.8f,%.8f,%.8f\\n",seed,test,life/1536,d.tch[1]/d.n[1],d.tch[0]/d.n[0],d.hit/(d.hit+d.wrong));
 }
 fclose(f);
}
'''
Path('shift.cpp').write_text(s)
