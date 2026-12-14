from study import *
def features(z):
    i,j=np.triu_indices(z.shape[1],1)
    return np.column_stack([z,z[:,i]*z[:,j],np.ones(len(z))])
def predict(w,z,x,d):
    # Marginalize the learned graph; bounded-size diagnostic only.
    s=np.array(list(it.product([-1.,1.],repeat=z.shape[1])))
    m=np.ones((len(d),len(s)))
    for j in range(z.shape[1]):
        v=d[:,j,None]
        m*=np.where(v!=0,s[:,j]==v,(1+s[:,j]*(s@w[j]).clip(-1,1))/2)
    assert np.allclose(m.sum(1),1)
    return m@features(s)@np.linalg.lstsq(features(z),x,rcond=None)[0]
