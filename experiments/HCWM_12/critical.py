from study import *
def conflict(seed):
    # Construct crossing episodes using signed retinal color. Last x before gap = -2 or +2.
    # Query is the object initially on left. At return, candidate sides are balanced.
    r=np.random.default_rng(91000+seed)
    def retina(n,swap):
        cross=r.choice([-1,1],n) # +1 if trajectory carries left source to right
        hue=r.choice([-1,1],n)
        pre=np.zeros((n,3,17));i=np.arange(n)
        for t in range(2):
            p=8-3-(1-t)*cross
            pre[i,t,p]=hue;pre[i,t,16-p]=-hue
        pre[:,2,11]=hue*cross*(-1 if swap else 1);pre[:,2,5]=-pre[:,2,11]
        pre+=r.normal(0,.12,pre.shape)
        # Architectural priors: query left signal, continuity vs same appearance.
        x=np.column_stack([abs(pre[:,0,4])-abs(pre[:,0,6]),pre[:,1,5]*pre[:,2,11]])
        return np.sign(x),cross
    f,y=retina(N,False)
    # Two competing one-input agreement learners (correlate with other cue).
    g=(f[:,0]*f[:,1]).mean()
    out=[]
    for swap in [False,True]:
        x,t=retina(M,swap)
        a,b=np.sign(x*g).T
        out.extend([np.mean(a==t),np.mean(b==t),np.mean(a!=b)])
    return [seed,*out]
def bg(seed):
    r=np.random.default_rng(seed+131313)
    # Two visual strips, one fixed in the world, one moving. No motor input.
    def data(n):
        a,p,o,v,y,last=streams(r,n)
        i=r.integers(31,size=n)
        def view(i):
            return np.exp(-(((np.arange(31)-i[:,None]+15)%31-15)**2)/1.6)+r.normal(0,.17,(n,31))
        b,c=view(i),view((i-a)%31)
        shifts=np.arange(-4,5)
        estimate=shifts[np.column_stack([(np.roll(b,h,1)*c).sum(1) for h in shifts]).argmax(1)]
        return v-estimate,np.c_[o,a]
    x,t=data(N);y,w=data(M)
    return [seed,*r2(x,t,y,w)]
if __name__=='__main__':
    for fn,cols in [(conflict,'seed path_standard color_standard disagree_standard path_swap color_swap disagree_swap'),(bg,'seed object_r2 self_r2')]:
        with open(fn.__name__+'.csv','w') as f:
            w=csv.writer(f);w.writerow(cols.split())
            for i in range(100):w.writerow(fn(i))
