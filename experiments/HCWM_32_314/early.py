from core import *
seed=int(sys.argv[1]);X,B,Y,task=read(seed);S=Stats(task[E])
A,C,J,_=B[E].transpose(2,0,1)
for j,y in enumerate((A,C)):S.count(['answer_n','check_n'][j],y[:,0]!=y[:,1])
for typ in ['full','pref','bet']:
    rng=np.random.default_rng(420000+seed)
    x=X if typ!='pref' else pref(X)
    y=pm(B[T,:,:2].reshape(-1,2));mask=None
    if typ=='bet':
        y=np.column_stack((y,y[:,0]*y[:,1]))
        j=rng.integers(0,3,len(y));a=pm(rng.integers(0,2,len(y))).astype('f')
        payout=a*y[np.arange(len(y)),j]
        mask=np.eye(3,dtype='f')[j]
        # signed return estimate for the sampled contract, algebraically recovers its event
        y=mask*(a*payout)[:,None]
    m=fit(rng,x[T].reshape(-1,67),y,[64],mask,epochs=14)
    out=m.f(x[E].reshape(-1,67)).reshape(-1,2,y.shape[1])
    for j,z in enumerate((A,C)):
        S.add(typ+['_answer','_check'][j],rank(out[:,:,j],z),z[:,0]!=z[:,1])
    save(seed,typ,m)
    if typ!='bet':continue
    # Calibrate directions only on validation tasks and unit groups
    h=m.inp[-1].reshape(-1,2,64)
    m.f(x[V].reshape(-1,67));v=m.inp[-1]
    y=pm(B[V,:,:2].reshape(-1,2));D,c=lin(v,np.c_[y,y[:,0]*y[:,1]])
    same=(A[:,0]!=A[:,1])&(C[:,0]==C[:,1]);S.count('edit_n',same)
    dh=(h[:,1]-h[:,0])@D
    for name,ids in [('single',[0]),('joint',[0,2])]:
        W=D[:,ids];edit=dh[:,ids]@np.linalg.pinv(W)
        noise=rng.normal(size=edit.shape).astype('f')
        noise*=np.linalg.norm(edit,axis=1,keepdims=True)/np.linalg.norm(noise,axis=1,keepdims=True)
        for key,e in [('edit',edit),('random',noise)]:
            post=out[:,0]+e@m.p[-2]
            for j,target in enumerate([pm(A[:,1]),pm(C[:,0]),pm(A[:,1])*pm(C[:,0])]):
                S.add(name+'_'+key+['_A','_C','_AC'][j],np.sign(post[:,j])==target,same)
            S.add(name+'_'+key+'_Cflip',np.sign(post[:,1])!=np.sign(out[:,0,1]),same)
    save(seed,'edit',m,D=D,c=c)
dump(f'results/early_{seed}.json',S.r)
