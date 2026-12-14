# Match simulator trajectories. Replay each chunk once with smaller batch for BPTT.
import sim as s
from sim import np,csv,Pool
class Small(s.Net):
 def __init__(self,r,mode):super().__init__(r,'bp');self.raw=[]
 def step(self,x,learn=False):
    if not learn:return super().step(x,False)
    self.raw.append([x])
    return np.zeros((s.B,128),'f')
 def update(self,e):
    self.raw[-1].append(e)
    if len(self.raw)<24:return
    initial=self.h
    last=[]
    for i in range(0,s.B,8):
        self.h=initial[i:i+8] if isinstance(initial,np.ndarray) else 0
        for x,y in self.raw:
            p=super().step(x[i:i+8],True)
            mask=(y[i:i+8,:64].sum(1)>0)
            super().update((y[i:i+8]-p)*mask[:,None])
        last.append(self.h)
    self.h=np.vstack(last);self.raw=[]
original_train=s.train
def extra(seed):
    s.Net=Small
    s.train=lambda seed,bounce,modes:original_train(seed,bounce,["bp"])
    return [[x[0],x[1],{'base':'bp144','T':'pass_bp144'}[x[2]],*x[3:]] for x in s.run(seed) if x[2] in ['base','T']]
if __name__=='__main__':
    with Pool(5) as p,open('extra.csv','w') as f:
        o=csv.writer(f);o.writerow('seed gap mode eligible binding foil mse contacts prefer_bounce ghost_mse energy moved correct_moved'.split())
        for rows in p.imap(extra,range(500,620)):o.writerows(rows);f.flush()
