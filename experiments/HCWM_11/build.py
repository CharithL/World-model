s=open('original.py').read()
s=s[:s.index('class Net:')]+open('models.txt').read()+s[s.index('def train('):]
s=s.replace("for agent in nets:agent.h=0","for agent in nets:agent.reset()").replace("nets=train(seed,True,['plastic','fixed','static'])+train(seed,False,['plastic'])","modes=['base','T','R','H','TR','TH','RH','TRH','frozen','bp']\n    nets=train(seed,True,modes)+train(seed,False,['base','TRH','bp'])").replace("modes=['plastic','fixed','static','pass_train']","modes+=['pass_base','pass_TRH','pass_bp']").replace('range(100,220)','range(500,620)')
open('sim.py','w').write(s)
