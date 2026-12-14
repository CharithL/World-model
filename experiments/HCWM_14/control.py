from pathlib import Path
s=Path('lag.cpp').read_text().replace('for(int arm:{0,2,3,4})','for(int arm:{3})').replace('score[j]+=play(pop[j],arm,z,4)','score[j]+=play(pop[j],arm,z,0)').replace('runs/lag','runs/now').replace('runs/extra','runs/dup')
Path('now.cpp').write_text(s)
