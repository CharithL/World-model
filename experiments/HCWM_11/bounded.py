import sim as s
import numpy as np,csv
from multiprocessing import Pool
orig=s.Net
train=s.train
class Center(orig):
 def step(self,x,learn=False):
    old=self.h
    if not hasattr(self,"initial"):self.initial=self.rec.copy()
    # learn input weights with the corresponding T/H settings, apply centered R separately
    use='C' in self.mode
    y=super().step(x,learn)
    if use and learn and isinstance(old,np.ndarray):
        post=old+(self.h-old)/self.rate
        a=old-old.mean(0);b=post-post.mean(0)
        self.rec+=.012*(a.T@b/len(a)-self.rec*(b*b).mean(0))
        self.rec/=np.maximum(1,np.linalg.norm(self.rec,axis=0))
        step=self.rec-self.initial
        self.rec=self.initial+step*min(1,.12/max(1e-8,np.linalg.norm(step)))
    return y
def run(seed):
    s.Net=Center
    models=[]
    def fit(seed,bounce,modes):
        if not bounce:return []
        models.extend(train(seed,True,['base','R','C','TCH']))
        return models
    s.train=fit
    names={'base':'base','T':'R','R':'center','H':'TCH'}
    rows=[[*z[:2],names[z[2]],*z[3:]] for z in s.run(seed) if z[2] in names]
    stat=[]
    for net in models:
        h=net.h
        h=h-h.mean(0)
        e=np.linalg.eigvalsh(h.T@h).clip(0)
        stat.append([seed,net.mode,np.linalg.norm(net.rec,2),np.mean(h*h),e.sum()**2/max(1e-30,(e*e).sum())])
    return rows,stat
if __name__=='__main__':
    with Pool(4) as p,open('bounded.csv','w') as f,open('bounded_activity.csv','w') as g:
        o=csv.writer(f);q=csv.writer(g);q.writerow(['seed','mode','norm','variance','effective_dim'])
        o.writerow('seed gap mode eligible binding foil mse contacts prefer_bounce ghost_mse energy moved correct_moved'.split())
        for rows,stats in p.imap(run,range(800,860)):o.writerows(rows);q.writerows(stats)
