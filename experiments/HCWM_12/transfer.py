from study import *
def run(seed):
    r=np.random.default_rng(seed+14000)
    train,dev,test=streams(r,N,True),streams(r,N),streams(r,M)
    i,j,k=[perm(r,m) for m in (N,N,M)]
    # Training: camera continues, test: camera continues, stops or reverses.
    horizon=8
    def restore(p):
        d=(np.arange(L)-p[:,None]+15)%L-15
        return (np.exp(-d**2/1.6)+r.normal(0,.17,d.shape)).argmax(1)
    observed=restore((dev[5]+horizon*(dev[2]-dev[0]))%L)
    for mode in 'ABCDEL':
        m='B' if mode=='L' else mode
        weights=fit(train,i,m)
        eff=weights[channels(dev,j,m)[0]+2]
        trace=weights[channels(test,k,m)[0]+2] if mode!='L' else np.zeros(M)
        code=np.rint(dev[3]-eff).astype(int)
        state=np.rint(test[3]-trace).astype(int)
        # Compensate estimated global image shift over the gap, then restore in camera frame.
        shift=np.rint(eff)*horizon
        table=bank(code,(observed-dev[4].argmax(1)-shift).astype(int))
        pred=test[4].argmax(1)+table[state+8].argmax(1)
        for name,mult in [('same',1),('stopped',0),('reversed',-1)]:
            motor=mult*test[0]
            if m=='C':motor=motor[k]
            if m in 'AD' or mode=='L':motor=motor*0
            expected=pred+(horizon*np.rint(weights[motor+2]) if mode!='L' else 0)
            target=(test[5]+horizon*(test[2]-mult*test[0]))%L
            yield [seed,mode,name,err(expected,target).mean(),np.mean(expected%L==target)]
with open('transfer.csv','w') as f:
    o=csv.writer(f);o.writerow('seed mode regime error accuracy'.split())
    for i in range(100):o.writerows(run(i))
import pandas as pd
print(pd.read_csv('transfer.csv').groupby(['mode','regime']).mean().round(4))
