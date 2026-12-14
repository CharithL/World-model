# Generate alternative simulator from the main source with controlled changes.
from pathlib import Path
s=Path("sim.cpp").read_text()
s=s.replace('for(int t=0;t<100;t++){','''mt19937 clock(seed+900000);
 int remain=1+clock()%4; bool visible=clock()%2;
 for(int t=0;t<100;t++){
 if(remain==0){visible=!visible;remain=visible?2+clock()%5:1+clock()%5;}
 remain--;
 if(gap==-2)net=Net(g,plast);
 if(gap==-3)net=Net(g,plast);''').replace('m=net.step(f,p,m,(t+phase)%(4+gap)<4);','m=net.step(f,p,m,(gap==-1||gap==-2)?visible:(t+phase)%7<4);')
s=s.replace('phase=rng()%(4+gap)','phase=rng()%7')
s=s.replace('v=norm(r);','v=norm(r);').replace(' copy(a,a+P,out);',''' mt19937 wiring(seed+997);
 if(arm>=3)for(auto &g:a)for(int j=0;j<N-6;j++)if(wiring()%2)g.w[j]=0;
 copy(a,a+P,out);''')
s=s.replace('arm!=2,3','arm%3!=2,arm>=3?-1:3').replace('if(arm!=1)','if(arm%3!=1)')
s=s.replace('for(auto &v:c[i].w)if(r()%100<12)v+=.32f*norm(r);','''for(int j=0;j<N;j++){
 float &v=c[i].w[j];
 if(arm>=3 && j<N-6){
 if(wiring()%100<2)v=v==0?norm(r):0;
 if(r()%100<12 && v!=0)v+=.32f*norm(r);
 }else if(r()%100<12)v+=.32f*norm(r);
 }''')
Path('variable.cpp').write_text(s)
