from collision import *
def loadnets(file):
    z=np.load(file);models=[]
    for i in (0,1):
        m=Net(np.random.default_rng(i),[1]);m.p=[z[f'n{i}_{j}'] for j in range(sum(k.startswith(f'n{i}_') for k in z.files))]
        models.append(m)
    return models
def run(seed,stage="audit"):
    prefix="collision" if stage=="audit" else "invert"
    directions="directions" if stage=="audit" else "invertDirections"
    X,b,t=data(seed,stage);S=Stats(t[E]);B=b[E];A,C=B.transpose(2,0,1)
    ctrl=schedule(seed+(700000 if stage=="audit" else 970000),len(X))[0]
    maskA=(A[:,0]!=A[:,1])&(C[:,0]==C[:,1])
    maskC=(A[:,0]==A[:,1])&(C[:,0]!=C[:,1])
    for model in ['delayed','pref','direct']:
        z=np.vstack([np.c_[X[E],ctrl(k)[E]] for k in [0,1]])
        if model=='pref':z[:,:32]=0;z[:,67:99]=0
        enc,m=loadnets(f'weights/{seed}_{prefix}_{model}.npz')
        late=model!='direct'
        def out(h,g,p,o):
            x=np.concatenate([h,np.broadcast_to(query(g,p,o),(len(h),3))],1)
            return m.f(x if late else enc.f(x,True))[:,0]
        h=enc.f(z,True) if late else z
        scores=[out(h,1,.25,.375),out(h,np.tile(A[:,0],2),.75,.625)]
        if stage=="invert":
            hidden=z.copy();hidden[:,-1]=0
            noinfo=enc.f(hidden,True) if late else hidden
            no_scores=[out(noinfo,1,.25,.375),out(noinfo,np.tile(A[:,0],2),.75,.625)]
        for j,(name,mask,target) in enumerate([('A',maskA,pm(A)),('C',maskC,-pm(C))]):
            S.count(name+'_n',mask)
            accurate=.5+.5*np.sign(scores[j].reshape(2,-1).T)*target
            S.add(model+'_'+name,accurate.mean(1),mask)
            S.add(model+'_'+name+'_both',accurate.prod(1),mask)
            if stage=="invert":
                null=.5+.5*np.sign(no_scores[j].reshape(2,-1).T)*target
                S.add(model+'_'+name+'_null',null.mean(1),mask)
            if model!='delayed':continue
            D=np.load(f'weights/{seed}_{directions}.npz')['D']
            q=D[:,1-j];d=D[:,j]-q*(q@D[:,j])/(q@q);d/=np.linalg.norm(d)
            R=h.reshape(2,-1,32)[:,mask];hh=R.reshape(-1,32)
            diff=(R[::-1]-R).reshape(-1,32);edit=(diff@d)[:,None]*d[None,:]
            rng=np.random.default_rng(seed+j+821000)
            noise=rng.normal(size=edit.shape).astype('f')
            noise*=np.linalg.norm(edit,axis=1,keepdims=True)/np.linalg.norm(noise,axis=1,keepdims=True)
            ev=B[mask].transpose(1,0,2)
            sign=(ev[::-1]-ev).reshape(-1,2)
            def contrast(h):
                v1=out(h,1,.75,.375);v0=out(h,0,.75,.375)
                return np.c_[(v1-v0)*.5,-(v1+v0)/1.5]
            for tag,e in [('edit',edit),('random',noise)]:
                shift=contrast(hh+e)-contrast(hh)
                for task in [1,2]:
                    pick=t[E][mask]==task
                    for key,v in [('effect',shift[:,j]*sign[:,j]),('leak',abs(shift[:,1-j]))]:
                        S.r[task][name+'_'+tag+'_'+key]=float(v.reshape(2,-1)[:,pick].mean())
    for r in S.r.values():
        for e in ['A','C']:
            r[e+'_net']=r[e+'_edit_effect']-r[e+'_random_effect']
            for model in ['pref','direct']:r[e+'_adv_'+model]=r['delayed_'+e]-r[model+'_'+e]
    dump(f'results/{stage}_{seed}.json',S.r)
if __name__=='__main__':run(int(sys.argv[1]))
