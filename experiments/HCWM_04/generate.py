from simulate import *
# Each world contains 512 fresh four-way choice points sharing the same cue code.
# Learn sensory prototypes on separate unlabeled scenes; no reward used.
def make(i):
    r=np.random.default_rng(i)
    code=np.array([[r.permutation([0.,0.,0.,1.,1.,1.])] for _ in range(2)])
    code=np.concatenate([code,1-code],1)
    x=views(sample(r,80,code)[0],[0,0])
    _,w=prototypes(r,x+r.normal(0,.22,x.shape))
    # Simulate two possible odor mappings for identical object layouts.
    q=100000+i
    a,y,_=sample(np.random.default_rng(q),512,code)
    b=sample(np.random.default_rng(q),512,code,True)[0]
    nr=r.normal(0,.22,(512,4,12))
    def near(x):return x[:,4+D[:,0],4+D[:,1]]
    return np.column_stack([encode(near(a)+nr,w),encode(near(b)+nr,w),near(y)+1,
                            r.integers(0,256,(512,2))]).astype('uint8')
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(5) as p,open('worlds.bin','wb') as f:
        for x in p.imap(make,range(600)):f.write(x.tobytes())
