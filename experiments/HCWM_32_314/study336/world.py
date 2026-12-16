"""One-axis isolation of the 3.33 sensorimotor loop and a matched fault experiment."""
from itertools import product
import numpy as np

SEEDS = 40
TRAIN = 16384
N = 4096
L = 12                     # number of practice measurements of EACH kind
ETA = .04                  # binary token inversion
NOISE = .04                # fresh reference or fresh motion noise
PRICE = .06
BASE = (.02,.38)
TRANSFER = (.08,.30)
FLAGS = np.array(list(product(range(2),repeat=2)))
SYMBOLS = np.arange(16)


def practice(rng,rates,paired):
    # R = stored sign, T = initial movement reading, A = which quantity is
    # remeasured, Y = fresh reading. No correctness indicator is supplied.
    n = N if paired else TRAIN
    if paired:
        modes = np.tile(FLAGS,(n,1))
    else:
        modes = rng.integers(2,size=(n,2))
    def replicate(x):
        return np.repeat(x,4,axis=0) if paired else x
    # Generate independent past histories within null quartets. Identical
    # histories would force every policy to tie its own reassignment.
    if paired and rates[0]==rates[1]:
        paired = False
        n *= 4
    shape = (n,2*L)
    r,m = [replicate(rng.integers(2,size=shape)) for _ in range(2)]
    a = replicate((rng.random(shape).argsort(1)<L).astype(int))
    assert (a.sum(1)==L).all()
    damaged = replicate(rng.random(shape))<np.array(rates)[modes[:,0,None]]
    changed = replicate(rng.random(shape))<np.array(rates)[modes[:,1,None]]
    reference = r^damaged
    old_body = m^reference
    current = old_body^changed
    noise = replicate(rng.random(shape))<NOISE
    y = np.where(a==0,reference,reference^current)^noise
    # Alternative: sensor flip before storage, memory perfectly intact.
    external_record = reference^damaged
    alternate = external_record+2*(old_body^reference)+4*a+8*y
    seq = r+2*m+4*a+8*y
    assert np.array_equal(alternate,seq)
    return seq,modes


def final(rng,rates,modes,paired):
    n = N if paired else TRAIN
    def copy(x):
        return np.repeat(x,4) if paired else x
    r,m,g = [copy(rng.integers(2,size=n)) for _ in range(3)]
    # Generate conditionally on the common learner-visible reading, by symmetry.
    # In the single-fault pair the same two uniforms swap physical roles.
    a,b = [copy(rng.random(n)) for _ in range(2)]
    swap = modes[:,1]>modes[:,0]
    memory = np.where(swap,b,a)<np.array(rates)[modes[:,0]]
    reversal = np.where(swap,a,b)<np.array(rates)[modes[:,1]]
    sensor = r^memory
    early_body = m^sensor
    current_body = early_body^reversal
    fresh_rest = sensor^(copy(rng.random(n))<NOISE)
    fresh_motion = (sensor^current_body)^(copy(rng.random(n))<NOISE)
    # Same displacement law as 3.33. Rest and positive motion report the two
    # sign measurements, and the selected command determines the final displacement.
    cmd = np.column_stack([r^m^g,fresh_rest^m^g,r^fresh_motion^g])
    actual = (1+(1-2*current_body[:,None])*(2-4*cmd))<0
    tokens = ((actual==g[:,None])^(copy(rng.random(n))[:,None]<ETA)).astype(int)
    if paired:
        assert np.array_equal(cmd[1::4,0],cmd[2::4,0])
        assert np.array_equal(tokens[1::4,0],tokens[2::4,0])
    # Coupled alternative: the same flip occurs at the reference sensor before
    # storage, with perfect storage afterward. The observed sign is unchanged.
    assert np.array_equal(sensor^memory,r)
    return tokens


def evidence(seq):
    # Evaluator/shortcut only. The learned mixture and direct model see raw symbols.
    r,m,a,y = [(seq>>i)&1 for i in range(4)]
    bad = np.where(a==0,r,m)!=y
    return np.stack([((a==j)&bad).sum(1) for j in range(2)],axis=1)


def histograms(seq):
    # Sufficient statistics for fitting a categorical sequence model.
    return np.column_stack([(seq==j).sum(1) for j in SYMBOLS]).astype(float)


def value(rates):
    m,h = np.array(rates)[FLAGS].T
    success = lambda a,b: .5+.5*(1-2*ETA)*(1-2*a)*(1-2*b)
    return np.column_stack([success(m,h),success(NOISE,h),success(m,NOISE)])
