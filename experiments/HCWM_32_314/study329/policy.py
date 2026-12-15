"""Predict an observation using the state BEFORE receiving that observation."""
import numpy as np
from study328.policy import Selector,command

class Observer(Selector):
    def __init__(self,seed):
        super().__init__(seed)
        rng=np.random.default_rng(seed+89000)
        more=[rng.normal(0,.5,(3,8)).astype('f'),np.zeros(8,'f'),
              rng.normal(0,.4,(8,2)).astype('f'),np.zeros(2,'f')]
        for a in more:
            self.w.append(a)
            self.m.append(np.zeros_like(a))
            self.v.append(np.zeros_like(a))

    def forward(self,x):
        b=len(x)
        pre=self.stream(x[:,:15],trace=True)
        h=np.stack(pre,axis=1).reshape(-1,16)
        cue=command(x[:,:,:2].reshape(-1,2))
        g=np.tanh(((h@self.w[3]+self.w[4])*cue).sum(1))
        s=x[:,:,4:10].reshape(-1,3)
        u=np.tanh(s@self.w[5]+self.w[6])
        v=np.tanh(u@self.w[7]+self.w[8]).reshape(-1,2,2)
        pred=v.mean(1)+.5*g[:,None]*(v[:,0]-v[:,1])
        return pred.reshape(b,16,2),(h,cue,g,s,u,v)

    def gradient(self,x,dense):
        pred,(h,cue,g,s,u,v)=self.forward(x)
        b=len(x)
        e=pred-x[:,:,2:4]
        if not dense:e[:,:15]=0
        n=b*(16 if dense else 1)
        loss=.5*np.sum(e.astype(float)**2)/n
        de=e.reshape(-1,2)/n
        grad=[np.zeros_like(w) for w in self.w]
        dv=(de[:,None,:]*np.stack([.5+.5*g,.5-.5*g],axis=1)[:,:,None]*(1-v*v)).reshape(-1,2)
        grad[7]=u.T@dv
        grad[8]=dv.sum(0)
        du=(dv@self.w[7].T)*(1-u*u)
        grad[5]=s.T@du
        grad[6]=du.sum(0)
        dg=.5*(de*(v[:,0]-v[:,1])).sum(1)*(1-g*g)
        d=dg[:,None]*cue
        grad[3]=h.T@d
        grad[4]=d.sum(0)
        direct=(d@self.w[3].T).reshape(b,16,16)
        h=h.reshape(b,16,16)
        dx=np.empty((b,15,16),dtype=x.dtype)
        dh=direct[:,15]
        for j in range(14,-1,-1):
            dx[:,j]=dh*(1-h[:,j+1]**2)
            dh=direct[:,j]+dx[:,j]@self.w[1].T
        delta=dx.reshape(-1,16)
        grad[0]=x[:,:15].reshape(-1,55).T@delta
        grad[1]=h[:,:15].reshape(-1,16).T@delta
        grad[2]=delta.sum(0)
        return loss,grad

    def train_step(self,x,dense,lr):
        loss,grad=self.gradient(x,dense)
        self.i+=1
        rate=lr*np.sqrt(1-.999**self.i)/(1-.9**self.i)
        for k,d in enumerate(grad):
            self.m[k]=.9*self.m[k]+.1*d
            self.v[k]=.999*self.v[k]+.001*d*d
            self.w[k]-=rate*self.m[k]/(np.sqrt(self.v[k])+1.e-7)
        return loss
