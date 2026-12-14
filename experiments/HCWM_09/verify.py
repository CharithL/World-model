from sim import *
r=np.random.default_rng(3)
# Two targets wrap around. Perfect proprioception; no true positions passed to agent.
a=Agent('full'); p=np.array([[31.,2.],[12.,18.]])
c=np.array([[1.8,0,0],[0,1.8,0]])
for t in range(17):
    p=(p+[[.65,.1],[-.2,.18]])%32
    a.step(None if 10<=t<16 else render(r,p,c,c),np.zeros(2))
    if t==9:before=score(a,p)
assert len(before)==2 and before==score(a,p)
assert len(sense(np.zeros((32,32,6)))[0])==0
print('Wrap, sensory gap and empty input checks passed')
