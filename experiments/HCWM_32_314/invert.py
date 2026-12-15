from collision import *
import audit
def run(seed):
    x,b,t=data(seed,'invert')
    assert set(np.unique(x[:,32:64]))=={0,1} and (x[:,32:64].sum(1)==8).all()
    N=len(x)
    ctrl,k,_,_,_,_=schedule(seed+970000,N)
    z=np.c_[x,ctrl(k)]
    A,C=b[np.arange(N),k].T
    rng=np.random.default_rng(seed+1410000)
    xx=[];qq=[];yy=[]
    for _ in range(4):
        g=coin(rng,N);p=.25+.5*coin(rng,N);o=.125+.25*rng.integers(0,4,N).astype('f')
        idx=np.flatnonzero(coin(rng,32768))
        xx.append(z[idx]);qq.append(query(g,p,o)[idx])
        yy.append((A[idx]==g[idx])-p[idx]*C[idx]-o[idx])
    r=np.vstack(xx);q=np.vstack(qq);y=np.concatenate(yy)
    for model in ['delayed','pref','direct']:
        rng=np.random.default_rng(seed+14910000)
        inp=r.copy()
        if model=='pref':inp[:,:32]=0;inp[:,67:99]=0
        early=model=='direct'
        enc=Net(rng,[108 if early else 105,64,32])
        head=Net(rng,[32 if early else 35,48,1])
        epochs=22
        for it in range(epochs):
            lr=.003*(1-.90*it/epochs)
            order=rng.permutation(len(y))
            for start in range(0,len(y),256):
                i=order[start:start+256]
                z1=enc.f(np.concatenate([inp[i],q[i]],1) if early else inp[i],True)
                v=head.f(z1 if early else np.concatenate([z1,q[i]],1))
                d=head.b((v-y[i,None])/256,lr)
                enc.b(d[:,:32],lr,True)
        save(seed,'invert_'+model,enc,head,nfeedback=np.array([len(y)]))
        if model=='delayed':
            D,c=lin(enc.f(z[V],True),pm(b[np.arange(N)[V],k[V]]))
            save(seed,'invertDirections',enc,D=D,intercept=c)
    audit.run(seed,'invert')
if __name__=='__main__':run(int(sys.argv[1]))
