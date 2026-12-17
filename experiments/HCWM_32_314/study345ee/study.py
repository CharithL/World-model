"""HCWM 3.45E-E. Learn repair from the reward of the selected action."""
from itertools import combinations
from pathlib import Path
import csv
import numpy as np
from qnet import rng, initial, fit, forward

I4 = np.eye(4, dtype='f')
WEIGHTS = np.array([.5, 1.5], dtype='f')
COSTS = np.array([.25, .75, 1.25], dtype='f')
SINGLES = [(i,) for i in range(8)]
PAIRS = list(combinations(range(8), 2))
POOL = SINGLES + PAIRS


def tag(mask):
    return ''.join(map(str, mask)) if len(mask) else '-'


def design(seed):
    g = rng(seed, 0)
    slots = g.permutation(8)
    pi = g.permutation(4)
    while np.any(pi == np.arange(4)):
        pi = g.permutation(4)
    return slots, pi


def signals(seed, role, slots, w, m, u):
    s = rng(seed, role).integers(4, size=(len(w), 8))
    s[:, slots[0]], s[:, slots[1]] = u, (m-u)%4
    return s


def outcomes(pi, w, m, goal, bi, ci):
    weight, cost = WEIGHTS[bi], COSTS[ci]
    keep = (m == w) + weight*(pi[m] == goal)
    write = 1 + weight*(pi[w] == goal) - cost
    return np.column_stack((keep, write)).astype('f')


def make_batch(seed, role, slots, pi, mode):
    w, old, m, u, goal, bi, ci, repeat = np.indices(
        (4, 4, 4, 4, 4, 2, 3, 4)).reshape(8, -1)
    valid = old != w
    held = (w + 2*old + m + goal + 2*bi + ci)%4 == 0
    if mode == 'train':
        valid &= ~held
    elif mode == 'held':
        valid &= held
    elif mode == 'aligned':
        valid &= m == w
    elif mode != 'all':
        raise ValueError(mode)
    z = [x[valid] for x in (w, old, m, u, goal, bi, ci, repeat, held)]
    w, old, m, u, goal, bi, ci, repeat, held = z
    s = signals(seed, role, slots, w, m, u)
    truth = outcomes(pi, w, m, goal, bi, ci)
    action = (repeat+w+old+m+goal+bi+ci)%2
    reward = truth[np.arange(len(action)), action]
    order = rng(seed, role+100).permutation(len(w))
    return tuple(x[order] for x in
                 (w, old, m, s, goal, bi, ci, action, reward, truth, held))


def encode(w, old, s, mask):
    x = np.zeros((len(w), 10, 4), 'f')
    x[:, 0], x[:, 1] = I4[w], I4[old]
    for j in mask:
        x[:, j+2] = I4[s[:, j]]
    return x.reshape(len(w), -1)


def late(goal, bi, ci):
    return np.hstack((I4[goal], np.eye(2, dtype='f')[bi],
                      np.eye(3, dtype='f')[ci]))


def means(index, value, n):
    count = np.bincount(index, minlength=n)
    return np.bincount(index, weights=value, minlength=n)/np.maximum(count, 1)


def code(s, mask):
    value = s[:, mask[0]]
    if len(mask) == 2:
        value = 4*value+s[:, mask[1]]
    return value, 4**len(mask)


def centered(data, base):
    w, old, _, s, goal, bi, ci, action, reward = data[:9]
    ctx = (((((w*4+old)*4+goal)*2+bi)*3+ci)*2+action)
    error = reward.astype(float)
    if base is not None:
        estimate = forward(base, encode(w, old, s, ()), late(goal,bi,ci))[2]
        error -= estimate[np.arange(len(action)), action]
    return s, ctx, error-means(ctx, error, 768)[ctx]


def screen(parts, base):
    def rank(model):
        a, b = [centered(x, model) for x in parts[:2]]
        scores, corrections = {}, {}
        for mask in POOL:
            s, ctx, error = a
            c, n = code(s, mask)
            correction = means(ctx*n+c, error, 768*n)
            s, ctx, error = b
            index = ctx*n+code(s, mask)[0]
            scores[mask] = round(float(np.mean(correction[index]*error)), 10)
            corrections[mask] = correction
        return scores, corrections
    scores, corrections = rank(base)
    raw, _ = rank(None)
    one = max(SINGLES, key=scores.get)
    pair = max(PAIRS, key=scores.get)
    top = one if scores[one] >= .005 else pair
    s, ctx, error = centered(parts[2], base)
    c, n = code(s, top)
    delta = corrections[top][ctx*n+c]
    gain = float(np.mean(error**2-(error-delta)**2))
    selected = top if scores[top] >= .005 and gain >= .005 else ()
    return selected, dict(best1=tag(one), score1=scores[one], best2=tag(pair),
                          score2=scores[pair], confirmation=gain,
                          choice=tag(selected), raw_equal=int(scores == raw)), scores


def shuffled(data, seed, role):
    z = list(data)
    w, old, _, _, goal, bi, ci, action, reward = z[:9]
    ctx = (((((w*4+old)*4+goal)*2+bi)*3+ci)*2+action)
    clean = np.empty_like(reward)
    g = rng(seed, role)
    for c in np.unique(ctx):
        ix = np.flatnonzero(ctx == c)
        clean[ix] = reward[g.permutation(ix)]
        assert clean[ix].sum() == reward[ix].sum()
    z[8] = clean
    return tuple(z)


def factor_fit(data, mask):
    w, _, _, s, goal, bi, ci, action, reward = data[:9]
    c, n = code(s, mask)
    keep = action == 0
    x0 = np.zeros((keep.sum(), 8*n))
    row = np.arange(keep.sum())
    x0[row, w[keep]*n+c[keep]] = 1
    x0[row, 4*n+c[keep]*4+goal[keep]] = WEIGHTS[bi[keep]]
    theta0 = np.linalg.lstsq(x0, reward[keep], rcond=None)[0]
    write = ~keep
    x1 = np.zeros((write.sum(), 16))
    x1[np.arange(write.sum()), w[write]*4+goal[write]] = WEIGHTS[bi[write]]
    theta1 = np.linalg.lstsq(x1, reward[write]-1+COSTS[ci[write]], rcond=None)[0]
    return theta0[:4*n].reshape(4,n), theta0[4*n:].reshape(n,4), theta1.reshape(4,4)


def factor_values(model, w, s, goal, bi, ci, mask):
    alpha, beta, gamma = model
    c, _ = code(s, mask)
    keep = alpha[w,c]+WEIGHTS[bi]*beta[c,goal]
    write = 1-COSTS[ci]+WEIGHTS[bi]*gamma[w,goal]
    return np.column_stack((keep,write))


def table_fit(data, mask):
    w, old, _, s, goal, bi, ci, action, reward = data[:9]
    c, n = code(s, mask)
    state = (((((w*4+old)*n+c)*4+goal)*2+bi)*3+ci)
    full_sum = np.bincount(state*2+action, weights=reward,
                           minlength=4*4*n*4*2*3*2)
    full_n = np.bincount(state*2+action, minlength=len(full_sum))
    public_index = (((((w*4+old)*4+goal)*2+bi)*3+ci)*2+action)
    public = means(public_index, reward, 4*4*4*2*3*2)
    return full_sum/np.maximum(full_n,1), full_n, public, n


def table_values(model, w, old, s, goal, bi, ci, mask):
    full, count, public, n = model
    c, _ = code(s, mask)
    state = (((((w*4+old)*n+c)*4+goal)*2+bi)*3+ci)
    result = np.empty((len(w),2))
    for action in range(2):
        ix = state*2+action
        pix = (((((w*4+old)*4+goal)*2+bi)*3+ci)*2+action)
        result[:,action] = np.where(count[ix] > 0, full[ix], public[pix])
    return result


def metrics(values, truth, held):
    action, ideal = values.argmax(1), truth.argmax(1)
    regret = truth[np.arange(len(action)),ideal]-truth[np.arange(len(action)),action]
    return dict(accuracy=(action==ideal).mean(), regret=regret.mean(),
                held_accuracy=(action[held]==ideal[held]).mean(),
                held_regret=regret[held].mean(),
                seen_accuracy=(action[~held]==ideal[~held]).mean(),
                write_rate=action.mean())


def transformed(data, slots, pi, kind):
    z = [x.copy() for x in data]
    w, old, m, s, goal, bi, ci = z[:7]
    if kind == 'memory':
        s[:,slots[1]] = (s[:,slots[1]]+1)%4
        m = (m+1)%4
        z[2] = m
    elif kind == 'rekey':
        s[:,slots[0]] = (s[:,slots[0]]+1)%4
        s[:,slots[1]] = (s[:,slots[1]]-1)%4
    elif kind == 'noise':
        s[:,slots[2]] = (s[:,slots[2]]+1)%4
    elif kind == 'world':
        w = (w+1)%4
        z[0] = w
    else:
        raise ValueError(kind)
    z[3] = s
    z[9] = outcomes(pi,w,m,goal,bi,ci)
    return tuple(z)


def evaluate_policy(name, value_fn, panels):
    base_values = value_fn(panels['base'])
    base = metrics(base_values, panels['base'][9], panels['base'][10])
    base_action = base_values.argmax(1)
    for kind in ('memory','world'):
        values = value_fn(panels[kind])
        extra = metrics(values, panels[kind][9], panels[kind][10])
        base[kind+'_accuracy'] = extra['accuracy']
        base[kind+'_regret'] = extra['regret']
    for kind in ('rekey','noise'):
        values = value_fn(panels[kind])
        base[kind+'_change'] = (values.argmax(1) != base_action).mean()
    return dict(model=name, **base)


def save_parameters(path, nets, factor, table, mask):
    with path.open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['model','array','shape','row_major'])
        def emit(model,name,value,precision):
            text = ' '.join(format(x,precision) for x in value.ravel())
            if precision == '.9g':
                assert np.array_equal(value.astype('f').ravel(),
                                      np.fromstring(text,dtype='f',sep=' '))
            out.writerow([model,name,'x'.join(map(str,value.shape)),text])
        for model,p in nets.items():
            for name,value in p.items():
                emit(model,name,value,'.9g')
        for name,value in zip(('alpha','beta','gamma'),factor):
            emit('factor',name,value,'.17g')
        for name,value in zip(('full','count','public'),table[:3]):
            emit('table',name,np.asarray(value),'.17g')
        out.writerow(['metadata','mask',str(len(mask)),tag(mask)])


def run_seed(args):
    seed, root = args
    slots, pi = design(seed)
    train = make_batch(seed,10,slots,pi,'train')
    parts = [make_batch(seed,r,slots,pi,'train') for r in (11,12,13)]
    w,old,_,s,goal,bi,ci,action,reward = train[:9]
    base = fit(initial(seed,3),encode(w,old,s,()),late(goal,bi,ci),
               action,reward,800,seed,4)
    selected, audit, candidates = screen(parts,base)
    sh = [shuffled(x,seed,20+j) for j,x in enumerate(parts)]
    _, shuffled_audit, _ = screen(sh,base)
    aligned = [make_batch(seed,30+j,slots,pi,'aligned') for j in range(3)]
    _, aligned_audit, _ = screen(aligned,base)
    random_pair = PAIRS[int(rng(seed,6).integers(len(PAIRS)))]
    masks = dict(locked=(),selected=selected,random=random_pair,full=tuple(range(8)))
    nets = dict(base=base)
    for j,(name,mask) in enumerate(masks.items()):
        nets[name] = fit(base,encode(w,old,s,mask),late(goal,bi,ci),
                         action,reward,2400,seed,50+j)
    factor = factor_fit(train,selected)
    table = table_fit(train,selected)
    save_parameters(Path(root)/'weights'/f'seed{seed}.csv',nets,factor,table,selected)
    panel = make_batch(seed,40,slots,pi,'all')
    panels = {'base':panel}
    for kind in ('memory','world','rekey','noise'):
        panels[kind] = transformed(panel,slots,pi,kind)
    rows = []
    for name,mask in masks.items():
        p = nets[name]
        def values(data,p=p,mask=mask):
            return forward(p,encode(data[0],data[1],data[3],mask),
                           late(data[4],data[5],data[6]))[2]
        rows.append(evaluate_policy(name,values,panels))
    def fv(data):
        return factor_values(factor,data[0],data[3],data[4],data[5],data[6],selected)
    def tv(data):
        return table_values(table,data[0],data[1],data[3],data[4],data[5],data[6],selected)
    rows.append(evaluate_policy('factor',fv,panels))
    rows.append(evaluate_policy('table',tv,panels))
    def copy_values(data):
        m = (data[3][:,slots[0]]+data[3][:,slots[1]])%4
        return outcomes(pi,data[0],m,data[4],data[5],data[6])
    rows.append(evaluate_policy('copy_rule',copy_values,panels))
    def priced(data):
        m = (data[3][:,slots[0]]+data[3][:,slots[1]])%4
        a = ((m != data[0]) & (COSTS[data[6]] < 1)).astype(int)
        value = np.zeros((len(a),2))
        value[np.arange(len(a)),a] = 1
        return value
    rows.append(evaluate_policy('priced_mismatch',priced,panels))
    true_pair = tuple(sorted(map(int,slots[:2])))
    info = dict(seed=seed,slots=tag(slots),permutation=tag(pi),true_pair=tag(true_pair),
                random_pair=tag(random_pair),found=int(selected==true_pair),
                false_shuffle=int(bool(shuffled_audit['choice']!='-')),
                false_aligned=int(bool(aligned_audit['choice']!='-')),
                single=int(audit['score1']>=.005),**audit)
    detail = dict(seed=seed,**{'s'+tag(k):v for k,v in candidates.items()})
    return info, detail, [dict(seed=seed,**r) for r in rows]
