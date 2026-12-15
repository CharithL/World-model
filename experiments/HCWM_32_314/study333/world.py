"""Two axes, sign sensors and a positive drift. Only Sense crosses the policy boundary."""
from dataclasses import dataclass
from itertools import product
import numpy as np

SEEDS = 40
BATCH = 32768
TRIALS = 4096
TRAIN = (.20,.16,.06)
BLOCKS = list(product((0.,.40),(0.,.25),(.025,.125)))
COSTS = (.025,.12)
ETA = .04
# 0 = skip. The other commands select rest or a +2 pulse independently per axis.
PROBES = np.array([[0,0],[0,0],[1,0],[0,1],[1,1]])
BITS = np.arange(4)
STATE = (np.arange(16)[:,None] >> BITS) & 1
GOALS = np.array(list(product(range(2),repeat=2)))


@dataclass(frozen=True)
class Sense:
    history: np.ndarray  # trial, axis, [first recall, second recall, earlier pulse, later pulse]
    goal: np.ndarray     # trial, axis, target direction bit


def draw(rng,n):
    # Reuse uniforms in all evaluation blocks, including motor and report noise.
    return (rng.integers(2,size=(2,n,2)),rng.random((8,n,2)))


def observe(b,p,drive,noise):
    # Delta x_i = 1 + (-1)^b_i u_i. Return the sign bit in the current sensor frame.
    return ((1+(1-2*b)*drive)<0).astype(int)^p^noise


class World:
    def __init__(self,draws,rates,goal):
        (old,self.sensor),u = draws
        h,m,n = rates
        self.change = (u[0]<h)
        self.body = old^self.change
        rest = observe(old,self.sensor,0,u[1]<n)
        self.damage = np.stack([u[2]<m,u[3]<m],axis=2)
        recall = rest[:,:,None]^self.damage
        a = observe(old,self.sensor,2,u[4]<n)
        b = observe(self.body,self.sensor,2,u[5]<n)
        self.sense = Sense(np.concatenate([recall,a[:,:,None],b[:,:,None]],axis=2),goal)
        self.noise = u[6]<n
        self.reward_noise = u[7]<ETA

    def sample(self,action):
        assert ((0<=action)&(action<=4)).all()
        z = PROBES[action]
        measured = observe(self.body,self.sensor,2*z,self.noise)
        # No response when skipping. Otherwise encode each command and the observed bit.
        return np.where((action!=0)[:,None],1+2*z+measured,0)

    def reward(self,command):
        final = 1+(1-2*self.body)*(2-4*command)
        success = (final<0)==self.sense.goal
        return (success^self.reward_noise).astype(int)


def state(sense):
    return sense.history@(1<<BITS)


def joint(code):
    return 16*code[:,0]+code[:,1]


def encode(a,b):
    return 1+a+2*b
