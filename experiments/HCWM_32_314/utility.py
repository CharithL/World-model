from core import *
def coin(rng,n):return rng.integers(0,2,n).astype('f')
def train(rng,x,ctx,y,epochs=14):
    enc=Net(rng,[67,32]);value=Net(rng,[32+ctx.shape[1],48,1])
    for t in range(epochs):
        lr=.004*(1-.85*t/epochs)
        for i in rng.permutation(len(x)).reshape(-1,256):
            h=enc.f(x[i],True)
            s=value.f(np.concatenate([h,ctx[i]],1))
            e=value.b((s-y[i,None])/len(i),lr)
            enc.b(e[:,:32],lr,True)
    return enc,value
def cost(b,truth,enabled,motor,fee):
    a,c,j=b.T[:3]
    return (np.where(enabled,j,a)!=np.abs(motor-truth)).astype('f')+enabled*c*fee
def run(seed):
    X,B,Y,task=read(seed);S=Stats(task[E])
    A,C,J,_=B[E].transpose(2,0,1)
    match=(C.sum(1)==2)&(J[:,0]==J[:,1])&(A[:,0]!=A[:,1])
    S.count('discard_n',match)
    for v in [35,38,39]:
        for ctrl in (['full','pref'] if v==35 else ['full']):
            rng=np.random.default_rng(seed+v*10000)
            x=pref(X) if ctrl=='pref' else X
            N=len(X);idx=np.arange(N);chosen=coin(rng,N).astype(int)
            fee=rng.choice(np.array([.05,.2,.4],'f'),N)
            fee[E]=.2
            enabled=coin(rng,N) if v>=38 else np.ones(N,'f')
            motor=coin(rng,N) if v==39 else np.zeros(N,'f')
            goal=coin(rng,N) if v==39 else Y
            def context(e,m):
                vals=[(fee-.2)*5]
                if v>=38:vals.append(pm(e)*2)
                if v==39:vals.extend([pm(m)*2,pm(goal)*2])
                return np.column_stack(vals).astype('f')
            y=cost(B[idx,chosen],goal,enabled,motor,fee)
            enc,val=train(rng,x[idx,chosen][T],context(enabled,motor)[T],y[T])
            key=str(v)+ctrl
            save(seed,key,enc,val)
            H=enc.f(x[E].reshape(-1,67),True)
            def score(e,m):
                z=np.repeat(context(e,m)[E],2,axis=0)
                return val.f(np.concatenate([H,z],1)).reshape(-1,2)
            def truecost(e,m):
                return np.column_stack([cost(b,goal[E],e[E],m[E],fee[E]) for b in B[E].transpose(1,0,2)])
            s=score(enabled,motor)
            actual=truecost(enabled,motor)
            policy=actual[np.arange(len(s)),s.argmin(1)]
            S.add(key+'_random',actual.mean(1));S.add(key+'_policy',policy)
            S.add(key+'_saving',actual.mean(1)-policy)
            S.add(key+'_oracle',actual.min(1))
            if v==35:
                h=enc.f(x[V].reshape(-1,67),True)
                b=B[V].reshape(-1,4)
                ix=rng.choice(np.where(b[:,1]==1)[0],4096,replace=True)
                w,c=lin(h[ix],pm(b[ix,0]))
                probe=fit(rng,h[ix],pm(b[ix,:1]),[32],epochs=24)
                save(seed,key+'probe',probe,w=w,c=c)
                for tag,res in [('linear',H@w+c),('nonlinear',probe.f(H)[:,0])]:
                    S.add(ctrl+'_'+tag,rank(res.reshape(-1,2),A),match)
                    S.add(ctrl+'_'+tag+'_absolute',((res.reshape(-1,2)>0)==A).mean(1),match)
            else:
                off=np.zeros(N,'f');on=1-off
                blocked=score(off,motor);open_s=score(on,motor)
                S.add(key+'_blocked',rank(blocked,truecost(off,motor)),match)
                S.add(key+'_open_gap',np.abs(open_s[:,0]-open_s[:,1]),match)
                S.add(key+'_blocked_gap',np.abs(blocked[:,0]-blocked[:,1]),match)
                if v==39:
                    reverse=score(off,1-motor)
                    S.add('motor_both',rank(blocked,truecost(off,motor))*rank(reverse,truecost(off,1-motor)),match)
                    S.add('motor_flip',blocked.argmin(1)!=reverse.argmin(1),match)
                    # Identical observable response table, physically detached, recompute scalar payouts
                    replay=B[E].copy()
                    bits=np.where(enabled[E,None],replay[:,:,2],replay[:,:,0])
                    alt=(np.abs(bits-motor[E,None])!=goal[E,None]).astype('f')+enabled[E,None]*replay[:,:,1]*fee[E,None]
                    assert np.array_equal(actual,alt)
                    S.add('replay_difference',np.max(abs(alt-actual),1))
    dump(f'results/utility_{seed}.json',S.r)
if __name__=='__main__':run(int(sys.argv[1]))
