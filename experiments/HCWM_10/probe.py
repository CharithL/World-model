from sim import *
# Linear diagnostic fitted only to earlier sensory frames. No object labels used.
def batch(seed):
    nets=train(seed,True,['plastic','fixed'])
    for m in nets:m.h=0
    r=np.random.default_rng(seed+89000)
    n=1536
    a=Arena(r,n);mask=np.zeros(n,bool)
    out=[]
    for t in range(28):
        frame=a.frame()
        if t==15:old=frame.copy();pair=2*a.tint[:,0,None]*(a.light[:,0]-a.light[:,1])
        x,cmd=sense(a,frame,r,mask|(t>=16))
        for net in nets:net.step(x)
        if t-15 in gaps:
            for net in nets:
                h=net.h.astype(float)
                h=(h-h[:1024].mean(0))/(h[:1024].std(0)+1e-5)
                y=old[:1024,64:]
                b=np.linalg.solve(h[:1024].T@h[:1024]+np.eye(H)*8,h[:1024].T@y)
                pred=h[1024:]@b
                keep=np.sum(pair[1024:]**2,1)>1.
                acc=np.mean(np.sum(pred*pair[1024:],1)[keep]>0)
                out.append([seed,net.mode,t-15,acc,keep.sum()])
        a.advance(cmd,True)
    return out
if __name__=='__main__':
    with Pool(6) as p,open('probe.csv','w') as f:
        w=csv.writer(f);w.writerow('seed mode gap old_binding n'.split())
        for z in p.imap(batch,range(100,220)):w.writerows(z)
