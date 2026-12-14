"""Sensor-only tracking on a continuous periodic arena. Simulator truth enters score() only."""
import numpy as np,csv
from scipy.ndimage import maximum_filter
from scipy.optimize import linear_sum_assignment as match
from multiprocessing import Pool
L=32
def wrap(x):return (x+L/2)%L-L/2
def dist(x,y):return np.linalg.norm(wrap(x[:,None]-y),axis=-1)
grid=np.moveaxis(np.indices((L,L)),0,-1)
def render(r,xy,color,odor):
    # Sample smooth radiance and chemical plumes. No instance masks delivered.
    field=r.normal(0,.045,(L,L,6))
    offset=np.arange(-4,5)
    pix=(np.rint(xy).astype(int)[:,None]+np.array(np.meshgrid(offset,offset)).reshape(2,-1).T)%L
    dd=(wrap(pix-xy[:,None])**2).sum(2)
    sig=np.concatenate([np.exp(-dd[:,:,None]/1.1)*color[:,None],np.exp(-dd[:,:,None]/4)*odor[:,None]],2)
    np.add.at(field,(pix[:,:,0],pix[:,:,1]),sig)
    return field
def sense(frame):
    bright=frame[:,:,:3].sum(2)
    peaks=np.argwhere((bright==maximum_filter(bright,3,mode='wrap'))&(bright>.68))
    pix=(peaks[:,None]+np.array([[-1,0],[1,0],[0,0],[0,-1],[0,1]]))%L
    patch=frame[pix[:,:,0],pix[:,:,1]]
    weight=patch[:,:,:3].sum(2).clip(0)
    pos=peaks+(weight[:,:,None]*wrap(pix-peaks[:,None])).sum(1)/weight.sum(1,keepdims=True)
    z=patch.sum(1).reshape(-1,2,3).clip(.001)
    return pos,(z/z.sum(2,keepdims=True)).reshape(-1,6)
class Agent:
    def __init__(self,mode):
        self.mode=mode;self.p=np.empty((0,2));self.v=self.p.copy();self.f=np.empty((0,6))
        self.age=np.zeros(0,int);self.tag=np.zeros(0,int);self.next=0
    def step(self,frame,ego):
        m=self.mode
        if m=='reset' and frame is None:
            base=self.next;self.__init__(m);self.next=base
        self.p=self.p+self.v-(ego if m!='no_ego' else 0)
        self.age+=1
        if frame is None:return
        x,z=sense(frame)
        if m=='vision':z[:,3:]=0
        if m=='motion':z[:]=0
        space=dist(self.p,x)
        feat=np.linalg.norm(self.f[:,None]-z,axis=2)
        cost=space+13*feat
        if m=='nearest':cost=space
        gate=(space<2.6+.85*self.age[:,None])&((feat<.68)|(m=='nearest'))
        i,j=match(np.where(gate,cost,1e4))
        ok=gate[i,j];i,j=i[ok],j[ok]
        if m not in ('nearest','snapshot'):self.v[i]+=.48*wrap(x[j]-self.p[i])/self.age[i,None]
        self.p[i]=x[j];self.age[i]=0
        # Local winner-gated normalized prototype update; last uses no averaging.
        self.f[i]+=(1 if m=='last' else .23)*(z[j]-self.f[i])
        keep=self.age<=15
        new=np.setdiff1d(np.arange(len(x)),j)
        self.p=np.vstack([self.p[keep],x[new]])
        self.v=np.vstack([self.v[keep],np.zeros((len(new),2))])
        self.f=np.vstack([self.f[keep],z[new]])
        self.age=np.r_[self.age[keep],np.zeros(len(new),int)]
        self.tag=np.r_[self.tag[keep],np.arange(self.next,self.next+len(new))]
        self.next+=len(new)
def score(agent,truth):
    # Evaluator assigns visible tracks to targets with a one-pixel spatial tolerance.
    a=np.flatnonzero(agent.age==0);d=dist(truth,agent.p[a]);i,j=match(d)
    return {ii:agent.tag[a[jj]] for ii,jj in zip(i,j) if d[ii,jj]<1}
def unit(angle):return np.stack([np.cos(angle),np.sin(angle)],axis=-1)
modes=['full','last','motion','vision','no_ego','nearest','snapshot','reset']
def world(seed,kind):
    r=np.random.default_rng(seed+900)
    n=4+seed%6; xy=r.uniform(0,L,(n,2));angle=r.uniform(0,6.28,n);speed=r.uniform(.45,1.15,(n,1))
    color=r.dirichlet([1]*3,n)*1.8;odor=r.dirichlet([1]*3,n)
    if kind in ('lookalikes','identical'):color[:]=color[0]
    if kind=='identical':odor[:]=odor[0]
    org=np.zeros(2);motor=.0;energy=165.;heading=0.
    agents={m:Agent(m) for m in modes}
    out=[]
    for cycle in range(9):
        gap=[2,6,12][cycle%3]
        for t in range(19+gap):
            hidden=18<=t<18+gap
            heading+=r.normal(0,.29)
            command=unit(heading)*.62
            motor=.65*motor+.35*command
            org=(org+motor)%L
            ego=motor+r.normal(0,.035,2)
            energy-=.4+.52*np.sum(motor**2)+(.08 if not hidden else 0)
            if energy<0:return out
            turns=r.normal(0,.09,n);abrupt=r.uniform(-np.pi,np.pi,n)
            if kind=='replacement' and t==18:
                color[0]=r.dirichlet([1]*3)*1.8;odor[0]=r.dirichlet([1]*3)
            angle+=abrupt if kind=='turn' and t==18 else turns
            xy=(xy+speed*unit(angle))%L
            truth=(xy-org)%L
            frame=None if hidden else render(r,truth,color,odor)
            for a in agents.values():a.step(frame,ego)
            if t==17:before={m:score(a,truth) for m,a in agents.items()}
            if t==17+gap:
                err={}
                for m,a in agents.items():
                    loc=dict(zip(a.tag,a.p))
                    err[m]={k:np.linalg.norm(wrap(loc[tag]-truth[k])) for k,tag in before[m].items() if tag in loc}
            if t==18+gap:
                for m,a in agents.items():
                    after=score(a,truth);b=before[m]
                    replaced=kind=='replacement' and 0 in b and 0 in after
                    false_link=int(replaced and after[0]==b[0])
                    if kind=='replacement':b={k:v for k,v in b.items() if k!=0}
                    correct=sum(after.get(k)==v for k,v in b.items())
                    wrong=sum(v in after.values() and after.get(k)!=v for k,v in b.items())
                    out.append([seed,kind,cycle,gap,m,n,len(b),len(after),correct,wrong,len(err[m]),sum(err[m].values()),energy,int(replaced),false_link])
    return out
def task(s):return [row for k in ['normal','lookalikes','identical','turn','replacement'] for row in world(s,k)]
if __name__=='__main__':
    with Pool(6) as p,open('final.csv','w') as f:
        w=csv.writer(f);w.writerow('seed scene cycle gap mode objects before after correct wrong predicted error_sum energy replacement false_link'.split())
        for rows in p.imap(task,range(60)):w.writerows(rows)
