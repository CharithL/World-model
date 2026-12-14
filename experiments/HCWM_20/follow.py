from pathlib import Path
s=Path('audit.cpp').read_text().replace('pop[arm][test==4?0:1][i]','pop[arm][0][i]').replace('k==5?8:1','1').replace('.probe','.ancestor').replace('.metrics','.ancstats')
Path('ancestor.cpp').write_text(s)
s=Path('analyze.py').read_text().replace("p+'.probe'","p+'.ancestor'").replace("m,1,m]","m,0,m]").replace("p+'.metrics'","p+'.ancstats'").replace("'probes.csv'","'initial.csv'").replace("'evaluation.csv'","'initial_eval.csv'").replace("print(d.query('task==5').groupby(['arm','test']).mean().round(4).to_string())","")
Path('initial.py').write_text(s)
