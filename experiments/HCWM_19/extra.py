from pathlib import Path
s=Path('audit.cpp').read_text()
i=s.index(' int n=0;for(int a:')
j=s.index('\n }\n }\n }}',i)
s=s[:i]+''' for(int a:{-1,1}){
 Brain tmp=b;auto o=tmp.decide(a,same?a:-a,price,reserve*.7f);
 float v[]={o.go,o.look};fwrite(v,sizeof(float),2,diag);
 }'''+s[j:]
s=s[:s.index(' int activeXXX')] if ' int activeXXX' in s else s
s=s[:s.index(' for(int test=0;test<=8')] + s[s.index(' // Pair 16'):]
s=s.replace('.eco','.temp').replace('.probe','.tmp').replace('.pair','.outputs')
Path('clone.cpp').write_text(s)
