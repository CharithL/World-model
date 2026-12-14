"""Matched interaction ablation. Each trial randomizes seven of eight variables.
Free output and sign-coded inputs are given. Test on unseen two-variable clamps."""
from experiment import *
pairs=list(itertools.combinations(range(N),2))
def features(x):
    return np.column_stack([x]+[x[:,i]*x[:,j] for i,j in pairs])
def collect(w,r,n):
    x=r.choice([-1.,1.],(n,N)); free=r.integers(N,size=n)
    for j in range(N):
        ix=free==j
        z=x[ix]
        mu=z@w[j] if np.count_nonzero(w[j])<2 else .8*np.prod(z[:,w[j]!=0],1)
        x[ix,j]=np.where(r.random(len(z))<(1+mu)/2,1.,-1.)
    return x,free
def learn(x,free,allow):
    beta=np.zeros((N,N+len(pairs)))
    for j in range(N):
        z=x[free==j]
        b=features(z).T@z[:,j]/len(z)
        b[j]=0
        for a,pair in enumerate(pairs):
            if not allow or j in pair: b[N+a]=0
        # Select strongest term, or abstain. Each generator has at most one term.
        k=abs(b).argmax()
        if abs(b[k])>.30: beta[j,k]=b[k]
    return beta
def predict(beta,d):
    states=np.array(list(itertools.product([-1.,1.],repeat=N)))
    mu=features(states)@beta.T
    mass=np.ones((len(d),len(states)))
    for j in range(N):
        mass*=np.where(d[:,j,None]!=0,d[:,j,None]==states[:,j],(1+mu[:,j]*states[:,j])/2)
    return (mass@states)/mass.sum(1,keepdims=True)
def main():
    d=tests(N);rows=[]
    for seed in range(100):
        w,p=graph(np.random.default_rng(seed))
        target=exact(w,p,d,True)
        x,f=collect(w,np.random.default_rng(20000+seed),4096)
        for allow in [False,True]:
            b=learn(x,f,allow)
            edges=b[:,:N]!=0
            for a,pair in enumerate(pairs): edges[:,pair]|=(b[:,N+a]!=0)[:,None]
            f1=2*np.sum(edges&(w!=0))/(np.sum(edges)+np.sum(w!=0))
            mae=abs(predict(b,d)-target)[d==0].mean()/2
            rows.append([seed,allow,f1,mae,int(np.array_equal(edges,w!=0))])
    with open('interaction.csv','w') as file:
        out=csv.writer(file);out.writerow(['seed','pair_units','directed_F1','MAE','exact']);out.writerows(rows)
    for allow in [0,1]: print('pair features',allow,np.array(rows[allow::2])[:,2:].mean(0))
if __name__=='__main__': main()
