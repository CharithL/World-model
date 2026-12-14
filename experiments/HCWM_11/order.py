# Diagnostic: translation-invariant linear readout trained on reopening, using signed images.
from sim import *
def freq(y):
    return np.fft.rfft2(y.reshape(-1,8,8)).reshape(len(y),40)
def fit(seed):
    r=np.random.default_rng(seed+600);train={k:[] for k in gaps}
    for block in range(4):
        a=Arena(r,B);frame=a.frame()
        durations=r.choice(gaps,(3,B))
        for t in range(72):
            if t%24==0:history=[]
            mask=t%24>=24-durations[t//24]
            x,cmd=sense(a,frame,r,mask)
            history.append(freq(x[:,64:128]))
            a.advance(cmd*(a.energy>0)[:,None],True);frame=a.frame()
            if t%24==23:
                for g in gaps:
                    ids=durations[t//24]==g
                    train[g].append((np.stack(history[12-g:24-g],axis=2)[ids],freq(frame[ids,64:])))
    models={}
    for g,pairs in train.items():
        x,y=[np.concatenate(z) for z in zip(*pairs)]
        x=x.transpose(1,0,2);adj=x.conj().transpose(0,2,1)
        models[g]=np.linalg.solve(adj@x+np.eye(12)*2,adj@y.T[:,:,None])
    return models
def run(seed):
    models=fit(seed);r=np.random.default_rng(50000+seed)
    a=Arena(r,S);frame=a.frame();mask=np.zeros(S,bool);history=[]
    for t in range(16):
        x,cmd=sense(a,frame,r,mask)
        history.append(freq(x[:,64:128]))
        if t!=15:a.advance(cmd,True);frame=a.frame()
    start=a.p.copy();out=[]
    for gap in range(13):
        if gap:x,cmd=sense(a,frame,r,~mask)
        a.advance(cmd,True);frame=a.frame()
        if gap not in gaps:continue
        y=(np.stack(history[-12:],axis=2).transpose(1,0,2)@models[gap])[:,:,0].T
        pred=np.fft.irfft2(y.reshape(-1,8,5),s=(8,8),axes=(-2,-1)).reshape(-1,64)
        diff=2*a.tint[:,0,None]*(a.light[:,0]-a.light[:,1])
        ok=(wrap(a.p[:,0]-a.p[:,1])**2).sum(1)>1
        moved=ok&(np.linalg.norm(wrap(a.p[:,:2]-start[:,:2]),axis=2).min(1)>1.5)
        for name,seq in [('ordered',history[-12:]),('reverse',history[-12:][::-1]),('repeat',[history[-1]]*12),('snapshot',None)]:
            y=history[-1] if seq is None else (np.stack(seq,axis=2).transpose(1,0,2)@models[gap])[:,:,0].T
            pred=np.fft.irfft2(y.reshape(-1,8,5),s=(8,8),axes=(-2,-1)).reshape(-1,64)
            score=.5+.5*np.sign((diff*pred).sum(1))
            peak=np.argmax(a.tint[:,0,None]*pred,axis=1)
            xy=np.stack([peak//8,peak%8],1)
            dist=np.linalg.norm(wrap(xy-a.p[:,0]),axis=1)
            out.append([seed,gap,name,ok.sum(),score[ok].mean(),moved.sum(),score[moved].sum(),(dist[ok]<=1).mean(),dist[ok].mean(),((pred-frame[:,64:])**2).mean()])
    return out
if __name__=='__main__':
    with Pool(6) as p,open('order.csv','w') as f:
        o=csv.writer(f);o.writerow('seed gap mode eligible binding moved correct_moved within1 distance mse'.split())
        for rows in p.imap(run,range(500,620)):o.writerows(rows)
